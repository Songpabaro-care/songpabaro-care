# 📷 어제·사흘 전에 찍어 둔 사진을 지금 보내도 서버 PC가 바로 지우지 않는지: 24시간은 '찍은 시각'이 아니라 '도착한 시각'부터 세어야 해요
# (📸 케어 사진 앱이 환축을 못 고른 사진을 폰에 최대 3일 두기 때문 · tests/camkeep_t.py) · 직접 길 sb-recv.ps1 의 Save-Photo, 예비 길 sb-lab.ps1 의 Handle-Photos, 청소 Clean-Photos, 다른 PC에 올려 줄 목록을 진짜 코드에서 꺼내 돌려요
# 서버·크롬 불필요. pwsh 7 이 없으면 건너뛰어요 (서버 PC 의 윈도우 PowerShell 5.1 에서는 확인하지 못해요)
import os,re,shutil,subprocess,sys,tempfile
pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
if not pw: print('SKIP (pwsh 없음)');sys.exit(0)
PS=r'''
param([string]$Lab, [string]$Recv, [string]$Dir)
$ErrorActionPreference = 'Stop'; $script:BAD = 0
function Check([string]$n, $c) { if ($c) { Write-Output "PASS $n" } else { Write-Output "FAIL $n"; $script:BAD++ } }
function Take([string]$file, [string[]]$names) {
  $e = $null; $t = $null; $ast = [System.Management.Automation.Language.Parser]::ParseFile($file, [ref]$t, [ref]$e)
  $f = @($ast.FindAll({ $args[0] -is [System.Management.Automation.Language.FunctionDefinitionAst] }, $true) | Where-Object { $names -contains $_.Name })
  if ($f.Count -ne $names.Count) { throw "함수를 못 찾았어요: $($names -join ', ')" }
  return (($f | ForEach-Object { $_.Extent.Text }) -join "`n")
}
# 바깥 것(로그·Firebase)은 가짜로
function Log([string]$m) { $script:LOGS += "$m`n" }
function ErrTxt($e) { "$e" }
function Get-J([string]$p) { if ($p -like 'labx/*') { return $script:Q }; return $null }
function Send-J([string]$m, [string]$p, [string]$b) { $script:SENDS += "$m $p`n" }
$script:LOGS = ''; $script:SENDS = ''; $script:Q = $null
$never = [datetime]::MinValue; $script:PHERR = $never; $script:SHERR = $never; $script:AERR = $never; $script:PHLAST = $null; $script:PHLASTERR = ''
$ROOM = 'test'; $PH_ARCH = ''; $PHD = Join-Path $Dir 'photo'; $PH_SHARE = Join-Path $Dir 'share'; New-Item -ItemType Directory -Force -Path $PHD | Out-Null
$src = [IO.File]::ReadAllText($Lab)
if ($src -match '(?m)^\$PH_HOURS\s*=\s*(\d+)') { $PH_HOURS = [int]$Matches[1] } else { throw 'PH_HOURS 없음' }
. ([scriptblock]::Create((Take $Lab @('NoKey', 'SafeId', 'PhName', 'PhDirs', 'PhId', 'Arch-Ready', 'Handle-Photos', 'Clean-Photos'))))
. ([scriptblock]::Create((Take $Recv @('Save-Photo', 'Bk-Add', 'Bk-Tick'))))
$script:BKQ = New-Object System.Collections.ArrayList; $script:BKPS = $null; $script:BKJ = $null; $script:BKN = ''
$jpg = [byte[]]@(0xFF, 0xD8, 0xFF, 0xE0) + [byte[]](1..200); $ms = { param($h) [DateTimeOffset]::UtcNow.AddHours(-$h).ToUnixTimeMilliseconds() }
# ① 직접 길: 23시간 전 · 70시간 전에 찍은 사진
foreach ($h in 23, 70) { Save-Photo $jpg ([pscustomobject]@{ no = '00123'; nm = '초코'; id = "direct$h"; t = (& $ms $h); s = 1 }) }
for ($i = 0; $i -lt 200 -and ($script:BKPS -or $script:BKQ.Count); $i++) { Bk-Tick; Start-Sleep -Milliseconds 50 }   # 공용 폴더 복사는 뒤에서 한 줄로
# ② 예비 길(Firebase 임시 칸)
$script:Q = @{}; foreach ($h in 23, 70) { $script:Q["spare$h"] = @{ no = '00123'; nm = '초코'; id = "spare$h"; t = (& $ms $h); s = 2; j = [Convert]::ToBase64String($jpg) } }
Handle-Photos
function Names([string]$d) { return @(Get-ChildItem $d -Recurse -File | ForEach-Object { $_.Name }) }
$want = 'direct23', 'direct70', 'spare23', 'spare70'
$all = { param($d) $n = Names $d; @($want | Where-Object { $w = $_; -not ($n | Where-Object { $_ -like "*_$w.jpg" }) }).Count -eq 0 }
Check '오래전에 찍은 사진 4장이 모두 들어옴 (보관 폴더)' (& $all $PHD)
Check '오래전에 찍은 사진 4장이 모두 들어옴 (병원 공용 폴더)' (& $all $PH_SHARE)
Check '예비 길은 다 받은 뒤 임시 칸을 지움' (@($script:SENDS -split "`n" | Where-Object { $_ -like 'Delete labx/test/dpu/spare*' }).Count -eq 2)
$d70 = [DateTimeOffset]::UtcNow.AddHours(-70).LocalDateTime.ToString('yyyyMMdd')
Check '파일 이름에는 찍은 날짜가 들어감' (@(Names $PHD | Where-Object { $_ -like "${d70}_*70.jpg" }).Count -eq 2)
Clean-Photos
Check '청소해도 그대로 남음 (보관 폴더)' (& $all $PHD)
Check '청소해도 그대로 남음 (병원 공용 폴더)' (& $all $PH_SHARE)
# ③ 다른 PC가 '서버 PC에서 받기'를 할 때 올려 줄 목록: 진짜 코드의 그 한 줄을 그대로 돌림
$line = [regex]::Match($src, '(?m)^\s*(\$fs = @\(\$dirs \| ForEach-Object .*Sort-Object Name\))\s*$').Groups[1].Value
if (-not $line) { throw '올려 줄 목록 줄을 못 찾았어요' }
$dirs = @(PhDirs '123'); . ([scriptblock]::Create($line))
Check '다른 PC에서 받기 목록에도 4장 모두 나옴' ($fs.Count -eq 4)
# ④ 반대로, 도착한 지 24시간이 지나면 지금처럼 지워짐
Get-ChildItem $Dir -Recurse -File | Where-Object { $_.Name -like '*direct*' } | ForEach-Object { $_.LastWriteTime = (Get-Date).AddHours(-$PH_HOURS - 1) }
Clean-Photos
$n = @(Names $PHD) + @(Names $PH_SHARE)
Check '도착한 지 24시간이 지난 것만 지워짐' ((@($n | Where-Object { $_ -like '*direct*' }).Count -eq 0) -and (@($n | Where-Object { $_ -like '*spare*' }).Count -eq 4))
# ⑤ 백업 드라이브가 꺼져 있으면 동영상도 안 지우고, 켜지면 복사한 뒤에 지움 (1/2)
$vd = Join-Path $PHD '초코_123'; $v = Join-Path $vd '20260101_010101_01_vid1.mp4'; [IO.File]::WriteAllBytes($v, $jpg); (Get-Item $v).LastWriteTime = (Get-Date).AddHours(-$PH_HOURS - 1)
$PH_ARCH = Join-Path $Dir 'arch'; $AR = $false; function Arch-Ready { return $AR }
Clean-Photos; Check '백업이 없으면 하루 지난 동영상도 안 지움' (Test-Path $v)
$AR = $true; Clean-Photos; Check '백업에 복사한 뒤에 지움' ((-not (Test-Path $v)) -and @(Names $PH_ARCH | Where-Object { $_ -like '*vid1.mp4' }).Count -eq 1)
if ($script:LOGS -match '⚠') { Write-Output "FAIL 경고 로그: $($script:LOGS)"; $script:BAD++ }
exit $script:BAD
'''
d=tempfile.mkdtemp(prefix='sbold')
try:
    f=os.path.join(d,'t.ps1');open(f,'w',encoding='utf-8-sig').write(PS)
    r=subprocess.run([pw,'-NoProfile','-File',f,'-Lab',os.path.abspath('lab/sb-lab.ps1'),'-Recv',os.path.abspath('lab/sb-recv.ps1'),'-Dir',d],capture_output=True,text=True,timeout=90)
finally: shutil.rmtree(d,ignore_errors=True)
print(r.stdout.strip());good=r.returncode==0 and r.stdout.count('PASS ')==10
if not good: print(r.stderr.strip()[:900])
print('ALL PASS' if good else 'SOME FAILED');sys.exit(0 if good else 1)
