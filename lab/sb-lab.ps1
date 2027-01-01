# 송파바로 케어 노트 · 검사 기록 보관소 (서버 PC용)  [SB-LAB]
# 하는 일
#  1) 케어 노트에 올라온 혈액 수치(LIS)를 동물번호별로 이 PC에 오래 보관합니다. (C:\songpabaro-lab\data)
#  2) 처음 한 번, LIS 프로그램이 이 PC에 남긴 케어 노트 백업(최근 30일)에서 수치를 찾아 채웁니다.
#  3) 케어 노트에서 '📈 이전 기록 불러오기'를 누르면, 그 동물번호 기록만 올려 줍니다. (누른 기기만 받음, 하루 뒤 정리)
#  4) 건강검진 기록: 케어 노트가 검진을 복사·안내문 저장할 때 잠깐 올린 기록(rooms/방/ckq)을 가져와
#     C:\songpabaro-lab\checkup\동물번호\날짜.json 으로 보관하고 올린 칸은 지웁니다. (추세: 같은 폴더 index.json · 추세.csv)
#  4-3) 휴지통 큰 항목: 케어 노트가 지운 환축 카드 등을 잠깐 올린 곳(rooms/방/trq)을 C:\songpabaro-lab\trash 에 14일 보관하고 방에서 지웁니다. (되살릴 때 요청하면 올려 줌) · 방에 남아 있던 옛 큰 항목도 1시간마다 옮겨요.
#  4-2) 퇴원 기록 전체: 케어 노트가 퇴원 때 잠깐 올린 기록(rooms/방/disq)을 C:\songpabaro-lab\discharge 에 14일 보관하고 방에서 지웁니다. (복원할 때 요청하면 올려 줌)
#  4-3) 환축 사진: 폰·태블릿이 줄여서 올린 사진(labx/방/dpu 또는 rooms/방/dpq)을 C:\songpabaro-lab\photo\번호\ID.jpg 로 24시간만 임시 보관하고 올린 칸은 지웁니다. (다른 PC가 요청하면 labx 로 올려 줌)
#  4-4) 📚 처방 스캐너 학습 자료: 앱이 '저장'을 눌렀을 때 올린 처방 표 사진+결과(labx/방/rxtu 또는 rooms/방/rxtq)를 C:\songpabaro-lab\rxtrain\날짜\TR-날짜-번호.jpg + .json 으로 보관(기본 60일 뒤 삭제)하고 올린 칸은 지웁니다. 폴더·보관일은 %APPDATA%\songpabaro-lab\rxtrain.txt (dir=경로 / days=숫자, 0이면 안 지움)
#  5) 한 시간마다 새 버전이 있으면 스스로 받아 다시 시작합니다.
# 인투벳·LIS 프로그램과 그 DB에는 아무것도 하지 않습니다. 지금 돌고 있는 LIS 프로그램(sb-lis.ps1)과도 따로 돕니다.
param([switch]$Diag, [switch]$Bg)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
try { $Host.UI.RawUI.WindowTitle = 'SongpaBaro LAB' } catch {}
$KEY  = 'AIzaSyB7SmDVueDq1ghmIbNTjcHGxMM2vpHSvWw'
$DB   = 'https://songpabaro-default-rtdb.asia-southeast1.firebasedatabase.app'
$ROOM = 'songpa-baro-care'
$NAME = '서버PC 검사 기록 보관소'
$HOME_DIR = 'C:\songpabaro-lab'
$DATA = Join-Path $HOME_DIR 'data'
$BKD  = Join-Path $HOME_DIR 'data-backup'
$RXHD = Join-Path $HOME_DIR 'rx-history'   # 📒 약 처방 이력(sb-recv.ps1 이 적음 · 여기서는 백업만)
$CHD  = Join-Path $HOME_DIR 'chronic'      # 📈 만성 관리에 손으로 넣은 기록(sb-recv.ps1 이 적음 · 여기서는 백업만)
$IVD  = Join-Path $HOME_DIR 'iv-import'   # 📥 인투벳 엑셀로 넣은 지난 기록(sb-recv.ps1 이 적음 · 여기서는 백업만)
$FED  = Join-Path $HOME_DIR 'fee'         # 💰 원장님이 확인한 수가표(sb-recv.ps1 이 적음 · 여기서는 백업만)
$CKD  = Join-Path $HOME_DIR 'checkup'
$DISD = Join-Path $HOME_DIR 'discharge'
$TRD  = Join-Path $HOME_DIR 'trash'       # 🗑 앱 휴지통의 큰 항목(지운 환축 카드 등) 14일 보관
$PHD  = Join-Path $HOME_DIR 'photo'
$VHD  = Join-Path $HOME_DIR 'vhs'   # 📏 VHS·VLAS 측정 학습 자료(영상+점·값) · 계속 보관
# 병원 PC들이 공유 드라이브로 열어 보게 하려면 %APPDATA%\songpabaro-lab\photo-dir.txt 에 사진 폴더 경로 한 줄을 적어요 (예: 공유 폴더 안의 새 폴더). 이 폴더 안의 .jpg 만 24시간 뒤 지워요.
try { $pdf = Join-Path $env:APPDATA 'songpabaro-lab\photo-dir.txt'; if (Test-Path $pdf) { $pl = ([IO.File]::ReadAllText($pdf, [Text.Encoding]::UTF8) -split "`r?`n" | Where-Object { $_.Trim() } | Select-Object -First 1); if ($pl) { $PHD = $pl.Trim() } } } catch {}
$RTD = Join-Path $HOME_DIR 'rxtrain'; $RT_DAYS = 60   # 📚 학습 자료 폴더·보관 일수 (rxtrain.txt 로 바꿈 · days=0 이면 안 지움)
try { $rtf = Join-Path $env:APPDATA 'songpabaro-lab\rxtrain.txt'; if (Test-Path $rtf) { foreach ($ln in ([IO.File]::ReadAllText($rtf, [Text.Encoding]::UTF8) -split "`r?`n")) { if ($ln -match '^\s*dir\s*=\s*(.+?)\s*$') { $RTD = $Matches[1] } elseif ($ln -match '^\s*days\s*=\s*(\d+)\s*$') { $RT_DAYS = [int]$Matches[1] } } } } catch {}
$PH_HOURS = 24   # 사진 임시 보관 시간
$PH_MAX   = 8    # 한 번에 올려 줄 최대 장수 (더 있으면 앱이 sk 를 올려 가며 다시 요청)
$PH_SHARE = '\\192.168.0.200\Public\환축사진'   # 병원 공용 폴더(인투벳 이미지 추가에서 바로 열기용) · 사진을 여기에도 복사하고 24시간 뒤 지움 · 안 쓰려면 빈 글자('')로
$PH_ARCH  = 'X:\환축사진백업'   # 📦 사진 영구 사본(서버 PC 탐색기의 X: 사진 백업 네트워크 드라이브) · 올라올 때마다 복사하고 자동으로 안 지움 · 안 쓰려면 빈 글자('') · %APPDATA%\songpabaro-lab\photo-arch.txt 첫 줄로 경로 변경
try { $paf = Join-Path $env:APPDATA 'songpabaro-lab\photo-arch.txt'; if (Test-Path $paf) { $pa = ([IO.File]::ReadAllText($paf, [Text.Encoding]::UTF8) -split "`r?`n" | Select-Object -First 1); $PH_ARCH = "$pa".Trim() } } catch {}
$script:AERR = [datetime]::MinValue
# 백업 위치가 연결돼 있는지 · X: 처럼 드라이브 문자면 그 드라이브 루트, \\서버\공유 처럼 UNC 면 공유 루트를 확인 (안 열리면 지우지 않고 기다림)
function Arch-Ready { if (-not $PH_ARCH) { return $false }; try { if ($PH_ARCH -match '^[A-Za-z]:') { return (Test-Path ($PH_ARCH.Substring(0, 2) + '\')) } elseif ($PH_ARCH -match '^\\\\[^\\]+\\[^\\]+') { return (Test-Path $Matches[0]) } } catch {}; return $false }
$DIR  = Join-Path $env:APPDATA 'songpabaro-lab'
$LISBK = Join-Path $env:APPDATA 'songpabaro-lis\backup'
New-Item -ItemType Directory -Force -Path $DIR | Out-Null
New-Item -ItemType Directory -Force -Path $DATA | Out-Null
New-Item -ItemType Directory -Force -Path $BKD | Out-Null
New-Item -ItemType Directory -Force -Path $CKD | Out-Null
New-Item -ItemType Directory -Force -Path $DISD | Out-Null
New-Item -ItemType Directory -Force -Path $TRD | Out-Null
New-Item -ItemType Directory -Force -Path $PHD | Out-Null
$AUTHF = Join-Path $DIR 'auth.json'
$LOGF  = Join-Path $DIR 'log.txt'
$SELF  = $MyInvocation.MyCommand.Path
$KEEP_DAYS = 365     # 케어 노트로 올려 줄 기간
$MAX_SEND  = 150     # 한 번에 올려 줄 최대 회차 수

Add-Type -AssemblyName System.Web.Extensions
$JS = New-Object System.Web.Script.Serialization.JavaScriptSerializer
$JS.MaxJsonLength = [int]::MaxValue

function Log([string]$m) {
  $l = "$(Get-Date -Format 'MM-dd HH:mm:ss')  $m"
  Write-Host $l
  try { Add-Content -Path $LOGF -Value $l -Encoding UTF8 } catch {}
}
function NowMs { [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() }

# ---------- 한 번만 실행 ----------
function Start-Bg {
  $vb = Join-Path $DIR 'bg.vbs'
  $a = '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""' + $SELF + '"" -Bg'
  Set-Content -Path $vb -Value ('CreateObject("WScript.Shell").Run "powershell.exe ' + $a + '", 0, False') -Encoding Unicode
  Start-Process wscript.exe -ArgumentList ('"' + $vb + '"')
}
if (-not $Diag -and -not $Bg) { try { Start-Bg; exit } catch {} }
$script:MTX = New-Object System.Threading.Mutex($false, 'Global\SongpaBaroLAB')
$got = $false
try { $got = $script:MTX.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $got = $true }
if (-not $got) {
  Write-Host '이미 실행 중이에요 (창 없이 뒤에서 도는 중일 수 있어요). 진단하려면 C:\songpabaro-lab\stop.bat 으로 끈 뒤 diag.bat 을 다시 실행해 주세요.'
  Start-Sleep -Seconds 8; exit
}
try { if ((Test-Path $LOGF) -and (Get-Item $LOGF).Length -gt 1MB) { Move-Item $LOGF (Join-Path $DIR 'log.old.txt') -Force } } catch {}

# ---------- 자동 업데이트 (LIS 프로그램과 같은 방식) ----------
$UPURL = 'https://songpabaro-care.github.io/songpabaro-care/lab/sb-lab.ps1'
function Restart-Self {
  try { $script:MTX.ReleaseMutex() } catch {}
  try { Start-Bg } catch { Start-Process powershell -ArgumentList @('-WindowStyle', 'Hidden', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ('"' + $SELF + '"'), '-Bg') }
  exit
}
function Try-Update {
  try {
    $tmp = Join-Path $env:TEMP 'sb-lab.new.ps1'
    Invoke-WebRequest -UseBasicParsing -Uri ($UPURL + '?v=' + (NowMs)) -OutFile $tmp -TimeoutSec 30
    if ((Get-Item $tmp).Length -lt 3000) { return }
    $txt = [IO.File]::ReadAllText($tmp, [Text.Encoding]::UTF8)
    if ($txt -notmatch '\[SB-LAB\]') { return }
    if ((Get-FileHash $tmp -Algorithm SHA256).Hash -eq (Get-FileHash $SELF -Algorithm SHA256).Hash) { return }
    # 받은 파일에 문법 오류가 있으면 덮어쓰지 않음 (깨진 파일로 바뀌면 프로그램이 다시 못 켜지므로)
    $perr = $null; $ptok = $null
    [void][System.Management.Automation.Language.Parser]::ParseFile($tmp, [ref]$ptok, [ref]$perr)
    if ($perr -and $perr.Count -gt 0) { Log "⚠ 새 버전에 문법 오류가 있어 업데이트를 건너뛰어요: $($perr[0].Message)"; return }
    Copy-Item $tmp $SELF -Force
    Log '새 버전을 받았어요 · 다시 시작합니다'
    Restart-Self
  } catch { Log "업데이트 확인 실패: $($_.Exception.Message)" }
}
Try-Update

# ---------- 로그인 (케어 노트와 같은 기기 승인 방식 · LIS 프로그램과 같은 방식) ----------
$script:A = $null; $script:tok = $null; $script:exp = [datetime]::MinValue; $script:STEP = ''
function Get-Tok {
  if ($script:tok -and (Get-Date) -lt $script:exp) { return $script:tok }
  if (-not $script:A -and (Test-Path $AUTHF)) { $script:A = Get-Content $AUTHF -Raw -Encoding UTF8 | ConvertFrom-Json }
  $script:STEP = '로그인 갱신'
  if ($script:A) {
    $r = Invoke-RestMethod -Method Post -Uri "https://securetoken.googleapis.com/v1/token?key=$KEY" -ContentType 'application/x-www-form-urlencoded' -Body ("grant_type=refresh_token&refresh_token=" + [uri]::EscapeDataString("$($script:A.rt)")) -TimeoutSec 20
    if (-not $r.refresh_token -or -not $r.id_token) { throw '로그인 갱신 응답이 비어 있어요' }
    $script:A.rt = $r.refresh_token; $script:tok = $r.id_token; $script:exp = (Get-Date).AddSeconds([int]$r.expires_in - 120)
  } else {
    $r = Invoke-RestMethod -Method Post -Uri "https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=$KEY" -ContentType 'application/json' -Body '{"returnSecureToken":true}' -TimeoutSec 20
    $script:A = [pscustomobject]@{ uid = $r.localId; rt = $r.refreshToken }
    $script:tok = $r.idToken; $script:exp = (Get-Date).AddSeconds([int]$r.expiresIn - 120)
  }
  $script:A | ConvertTo-Json | Set-Content -Path $AUTHF -Encoding UTF8
  return $script:tok
}
# 읽기: 큰 응답도 읽을 수 있게 직접 해석 (결과는 Dictionary)
function Get-J([string]$path, [string]$q = '') {
  $script:STEP = "GET $path"
  $u = "$DB/$path.json?auth=$(Get-Tok)"; if ($q) { $u += "&$q" }
  $r = Invoke-WebRequest -UseBasicParsing -Uri $u -TimeoutSec 30
  $s = [Text.Encoding]::UTF8.GetString($r.RawContentStream.ToArray())
  if (-not $s -or $s -eq 'null') { return $null }
  return $JS.DeserializeObject($s)
}
# 쓰기: 문자열(JSON)을 그대로 보냄
function Send-J([string]$method, [string]$path, [string]$json) {
  $script:STEP = "$method $path"
  $u = "$DB/$path.json?auth=$(Get-Tok)"
  if ($method -eq 'Delete') { return Invoke-RestMethod -Method Delete -Uri $u -TimeoutSec 30 }
  return Invoke-RestMethod -Method $method -Uri $u -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($json)) -TimeoutSec 30
}
function ErrTxt($er) {
  $m = "$($er.Exception.Message)"
  if ($script:STEP) { $m = "[$($script:STEP)] $m" }
  $d = "$($er.ErrorDetails.Message)" -replace '\s+', ' '
  if ($d) { $m += " · 서버: " + $d.Substring(0, [Math]::Min(200, $d.Length)) }
  return $m
}

# ---------- 보관소 (동물번호별 파일 1개: { "NX700@시각": {t,u,items} }) ----------
function NoKey($v) { return ("$v" -replace '\D', '').TrimStart('0') }
function PetFile([string]$no) { return (Join-Path $DATA ($no + '.json')) }
function Load-Pet([string]$no) {
  $f = PetFile $no
  $h = @{}
  if (Test-Path $f) {
    try {
      $o = $JS.DeserializeObject([IO.File]::ReadAllText($f, [Text.Encoding]::UTF8))
      if ($o) { foreach ($k in $o.Keys) { $h[$k] = $o[$k] } }
    } catch { Log "⚠ $no 기록 파일을 읽지 못했어요 (그대로 둠): $($_.Exception.Message)" ; throw }
  }
  return $h
}
function Save-Pet([string]$no, $h) {
  $f = PetFile $no; $tmp = "$f.tmp"
  [IO.File]::WriteAllText($tmp, $JS.Serialize($h), (New-Object Text.UTF8Encoding($false)))
  Move-Item -Path $tmp -Destination $f -Force
}
# 케어 노트 labv/번호 한 묶음을 보관소에 합침 · 같은 기계·같은 시각이면 새 값으로 · 반환: 새로 들어간 회차 수
function Merge-Pet([string]$no, $node) {
  if (-not $no -or $null -eq $node -or -not ($node -is [System.Collections.IDictionary])) { return 0 }
  $add = @{}
  foreach ($k in $node.Keys) {
    $x = $node[$k]
    if ("$k".StartsWith('_') -or -not ($x -is [System.Collections.IDictionary])) { continue }
    if (-not $x.ContainsKey('t') -or -not $x.ContainsKey('items')) { continue }
    $t = 0L; try { $t = [int64]$x['t'] } catch { continue }
    if ($t -le 0) { continue }
    $uk = ("$k" -split '@')[0]
    $add["$uk@$t"] = @{ t = $t; u = "$($x['u'])"; items = $x['items'] }
    if ($x.ContainsKey('rg') -and $x['rg'] -is [System.Collections.IDictionary]) { $add["$uk@$t"].rg = $x['rg'] }   # 기계 참고범위도 같이 보관
  }
  if ($add.Count -eq 0) { return 0 }
  $h = Load-Pet $no
  $n = 0; $ch = $false
  foreach ($k in $add.Keys) {
    $new = $JS.Serialize($add[$k])
    if ($h.ContainsKey($k)) { if ($JS.Serialize($h[$k]) -eq $new) { continue } } else { $n++ }
    $h[$k] = $add[$k]; $ch = $true
  }
  if ($ch) { Save-Pet $no $h }
  return $n
}
function Merge-Labv($labv, [string]$why) {
  if (-not ($labv -is [System.Collections.IDictionary])) { return 0 }
  $tot = 0
  foreach ($no in $labv.Keys) {
    $k = NoKey $no; if (-not $k) { continue }
    try { $tot += (Merge-Pet $k $labv[$no]) } catch { Log "⚠ #$k 합치기 실패: $($_.Exception.Message)" }
  }
  if ($tot -gt 0) { Log "🗄 새 회차 $tot 개 보관 ($why)" }
  return $tot
}

# ---------- 처음 한 번: LIS 프로그램의 케어 노트 백업(최근 30일)에서 채우기 ----------
function Backfill {
  $mk = Join-Path $DATA '.backfill-done'
  if (Test-Path $mk) { return }
  if (-not (Test-Path $LISBK)) { Log "ℹ LIS 백업 폴더가 없어 지난 기록 채우기는 건너뛰어요 ($LISBK)"; Set-Content $mk (Get-Date -Format 'o'); return }
  $files = Get-ChildItem $LISBK -Filter 'care-*.json' | Sort-Object Name
  # 하루에 1개(그날 마지막 백업)만 읽음
  $byDay = @{}; foreach ($f in $files) { if ($f.Name -match '^care-(\d{4}-\d{2}-\d{2})') { $byDay[$Matches[1]] = $f } }
  Log "⏳ 지난 기록 채우기 시작 · 백업 $($byDay.Count)일치"
  $tot = 0
  foreach ($d in ($byDay.Keys | Sort-Object)) {
    try {
      $o = $JS.DeserializeObject([IO.File]::ReadAllText($byDay[$d].FullName, [Text.Encoding]::UTF8))
      if ($o -is [System.Collections.IDictionary] -and $o.ContainsKey('labv')) { $tot += (Merge-Labv $o['labv'] "백업 $d") }
    } catch { Log "⚠ 백업 $d 읽기 실패 (건너뜀): $($_.Exception.Message)" }
    Start-Sleep -Milliseconds 200
  }
  Set-Content $mk (Get-Date -Format 'o')
  Log "✔ 지난 기록 채우기 끝 · 새 회차 $tot 개 · 환축 $((Get-ChildItem $DATA -Filter '*.json').Count) 마리"
}

# ---------- 건강검진 기록: rooms/방/ckq/번호_날짜 → checkup\번호\날짜.json (+ index.json · 추세.csv) ----------
$CKCOLS = @('wt','bcs','mcs','crea','bun','sdma','phos','alt','ast','alp','ggt','tbil','alb','tp','glu','t4','saa','sg','bp','hr','rr','bt','vhs','vlas','e_laao','e_lvn','e_lvidd','e_fs','e_ea','e_tr','dx','ddx','p')
function Ck-Dir([string]$no) { $d = Join-Path $CKD $no; New-Item -ItemType Directory -Force -Path $d | Out-Null; return $d }
function Ck-Index([string]$no) {
  $f = Join-Path (Ck-Dir $no) 'index.json'; $h = @{}
  if (Test-Path $f) { try { $o = $JS.DeserializeObject([IO.File]::ReadAllText($f, [Text.Encoding]::UTF8)); if ($o) { foreach ($k in $o.Keys) { $h[$k] = $o[$k] } } } catch { Log "⚠ #$no 검진 목록을 읽지 못했어요: $($_.Exception.Message)" } }
  return $h
}
function Write-Atomic([string]$f, [string]$txt, [bool]$bom = $false) {
  $tmp = "$f.tmp"; [IO.File]::WriteAllText($tmp, $txt, (New-Object Text.UTF8Encoding($bom))); Move-Item -Path $tmp -Destination $f -Force
}
function Ck-Csv([string]$no, $idx) {
  $lines = New-Object System.Collections.Generic.List[string]
  $lines.Add('date,name,' + ($CKCOLS -join ','))
  foreach ($d in ($idx.Keys | Sort-Object)) {
    $x = $idx[$d]; $row = @($d, ('"' + ("$($x['nm'])" -replace '"', '""') + '"'))
    foreach ($c in $CKCOLS) { $v = ''; if ($x.ContainsKey($c)) { $v = "$($x[$c])" }; if ($v -match '[,"\r\n]') { $v = '"' + ($v -replace '"', '""') + '"' }; $row += $v }
    $lines.Add($row -join ',')
  }
  Write-Atomic (Join-Path (Ck-Dir $no) '추세.csv') ($lines -join "`r`n") $true
}
function Handle-Checkups {
  $q = Get-J "rooms/$ROOM/ckq"
  if (-not ($q -is [System.Collections.IDictionary])) { return }
  foreach ($k in @($q.Keys)) {
    $x = $q[$k]; $keep = $true
    try {
      $no = NoKey ("$k" -split '_')[0]
      $d = if ($x -is [System.Collections.IDictionary]) { "$($x['d'])" } else { '' }
      if (-not $no -or $d -notmatch '^\d{4}-\d{2}-\d{2}$') { Log "⚠ 검진 기록 $k 형식이 맞지 않아 지워요"; $keep = $false }
      else {
        Write-Atomic (Join-Path (Ck-Dir $no) ($d + '.json')) ($JS.Serialize($x))
        $idx = Ck-Index $no
        $sum = @{}; if ($x.ContainsKey('sum') -and $x['sum'] -is [System.Collections.IDictionary]) { foreach ($sk in $x['sum'].Keys) { $sum[$sk] = $x['sum'][$sk] } }
        $sum['nm'] = "$($x['nm'])"; $idx[$d] = $sum
        Write-Atomic (Join-Path (Ck-Dir $no) 'index.json') ($JS.Serialize($idx))
        try { Ck-Csv $no $idx } catch { Log "⚠ #$no 추세.csv 쓰기 실패(열려 있으면 닫아 주세요): $($_.Exception.Message)" }
        Log "🩺 #$no 검진 $d 보관 ($($x['nm']))"; $keep = $false
      }
    } catch { Log "⚠ 검진 기록 $k 보관 실패 (다음에 다시): $(ErrTxt $_)" }
    if (-not $keep) { try { Send-J 'Delete' "rooms/$ROOM/ckq/$k" '' | Out-Null } catch { Log "⚠ 검진 칸 지우기 실패: $(ErrTxt $_)" } }
  }
}

# ---------- 방에 남은 옛 지난 검진 요약(rooms/방/ckh) → 보관소 index.json 으로 옮기고 방에서 지움 · 재검 작은 목록(rcl)으로 ----------
function Migrate-Ckh {
  $sh = Get-J "rooms/$ROOM/ckh" 'shallow=true'
  if (-not ($sh -is [System.Collections.IDictionary]) -or $sh.Count -eq 0) { return }
  $all = Get-J "rooms/$ROOM/ckh"
  if (-not ($all -is [System.Collections.IDictionary])) { return }
  $today = (Get-Date).ToString('yyyy-MM-dd'); $minRc = (Get-Date).AddDays(-60).ToString('yyyy-MM-dd')
  $rcl = Get-J "rooms/$ROOM/rcl"; if (-not ($rcl -is [System.Collections.IDictionary])) { $rcl = @{} }
  $moved = 0
  foreach ($k in @($all.Keys)) {
    try {
      $x = $all[$k]; $no = NoKey $k
      if (-not $no -or -not ($x -is [System.Collections.IDictionary])) { Send-J 'Delete' "rooms/$ROOM/ckh/$k" '' | Out-Null; continue }
      $idx = Ck-Index $no; $ch = $false
      $items = @(@{ d = "$($x['d'])"; src = $x })
      if ($x.ContainsKey('prev') -and $x['prev'] -is [System.Collections.IDictionary]) { $items += @{ d = "$($x['prev']['d'])"; src = $x['prev'] } }
      foreach ($it in $items) {
        if ($it.d -notmatch '^\d{4}-\d{2}-\d{2}$' -or $idx.ContainsKey($it.d)) { continue }
        $e = @{ nm = "$($x['nm'])" }
        $w = 0.0; if ([double]::TryParse("$($it.src['wt'])", [ref]$w) -and $w -gt 0) { $e['wt'] = $w }
        if ($it.src.ContainsKey('a') -and "$($it.src['a'])") { $e['a'] = "$($it.src['a'])" }
        if ($it.src.ContainsKey('p') -and "$($it.src['p'])") { $e['p'] = "$($it.src['p'])" }
        if ($it.src -eq $x -and $x.ContainsKey('rc') -and "$($x['rc'])") { $e['rc'] = "$($x['rc'])" }
        $idx[$it.d] = $e; $ch = $true
      }
      if ($ch) { Write-Atomic (Join-Path (Ck-Dir $no) 'index.json') ($JS.Serialize($idx)); try { Ck-Csv $no $idx } catch {} }
      $rc = if ($x.ContainsKey('rc')) { "$($x['rc'])" } else { '' }
      if ($rc -match '^\d{4}-\d{2}-\d{2}$' -and $rc -ge $minRc -and -not $rcl.ContainsKey($no)) {
        Send-J 'Put' "rooms/$ROOM/rcl/$no" ($JS.Serialize(@{ nm = "$($x['nm'])"; rc = $rc; d = "$($x['d'])"; t = (NowMs) })) | Out-Null
      }
      Send-J 'Delete' "rooms/$ROOM/ckh/$k" '' | Out-Null; $moved++
    } catch { Log "⚠ #$k 옛 검진 요약 옮기기 실패 (다음에 다시): $(ErrTxt $_)" }
  }
  if ($moved) { Log "🗂 방에 있던 옛 지난 검진 요약 $moved 마리를 보관소로 옮기고 방에서 지웠어요" }
}

# ---------- 💉 완료한 주사 이력: shot-history\번호.jsonl (한 줄에 하나 · 지우지 않음 · 동물·보호자·직원 이름 없음) ----------
#  케어 앱에서 ✓ 완료한 주사(이름에 IV·SC·IM·SQ·IP 또는 '주사' · 피하수액과 조혈 주사는 안 적혀도)만 날짜와 함께 남겨요. 맞다 틀리다는 따지지 않아요. 수액·CRI 확인(💧🧪)과 생략한 것은 빼요.
#  어디서: ① LIS 프로그램이 2시간마다 받아 두는 방 백업(care-*.json · 이미 이 PC에 있어서 트래픽이 안 늘어요) ② 퇴원할 때 받는 전체 기록 ③ 지운 카드(휴지통)
#  한 줄: {"id":완료 기록 번호,"c":카드,"n":처치 이름(용량 포함),"rt","t":준 시각,"bw","s":이 자료를 본 시각,"src":"care"}
#  같은 id 가 또 나오면 아래 줄이 맞아요(시각을 고친 것). {"undo":1} 줄 = 앱에서 완료를 취소한 것
$SHD = Join-Path $HOME_DIR 'shot-history'
function Sh-Q([string]$v, [int]$n) { $t = ("$v" -replace '[\x00-\x1f"\\]', '').Trim(); if ($t.Length -gt $n) { $t = $t.Substring(0, $n) }; return '"' + $t + '"' }
function Sh-Vals($x) { if ($x -is [System.Collections.IDictionary]) { return @($x.Values) }; return @($x) }   # Firebase 는 목록을 배열로도, 번호 붙은 묶음으로도 줘요
function Sh-Fl([string]$n) { return ($n -match '피하\s*(수액|주입)' -or $n -match '(^|\s)(SC|SQ)\s*수액' -or $n -match '수액\s*\(?(SC|SQ|피하)(?![a-z가-힣])') }   # 피하수액인지
function Sh-Is([string]$n) {
  if ($n -match '확인|카테터|플러싱|라인|측정') { return $false }
  # 피하수액·조혈 주사는 SC 를 안 적어도 주사예요(12/28 코드맨) · 교육·준비 같은 일은 빼요
  if ((Sh-Fl $n) -or $n -match '다베포|다베(?![가-힣])|darb[aeo]|aranesp|(?<![a-z])nesp(?![a-z])|네스프|[에어]리[스쓰]로포|erythropo|(?<![a-z])epo(?![a-z])|에포(?![가-힣])|에포(젠|카인|에틴)|epoi?etin|epogen|epokine') { return ($n -notmatch '교육|설명|준비|챙기|예약|주문|안내|세트') }
  if ($n -match '^\s*(💧|🧪)') { return $false }
  return ($n -match '주사' -or $n -match '\S\s+(IV|SC|SQ|IM|IP)(?=\s|$|\()' )
}
# 카드 하나에서 완료한 주사 모으기: 처치 이력(h)이 먼저, 처치를 뺐으면 기록 글(logs)에서
function Sh-Of($p) {
  $o = @{}
  foreach ($l in (Sh-Vals $p['logs'])) {
    if (-not ($l -is [System.Collections.IDictionary]) -or "$($l['id'])" -notmatch '^l\d{13}' -or -not $l['at']) { continue }
    if ("$($l['text'])" -notmatch '^✓ (.+?)(?: \((?:\d+/\d+ )?\d{1,2}:\d{2} (?:체크|실제)\))? · 처치: ') { continue }
    $n = $Matches[1]; if (Sh-Is $n) { $o["$($l['id'])"] = @{ n = $n; t = [int64]$l['at']; lg = 1 } }
  }
  foreach ($t in (Sh-Vals $p['tasks'])) {
    if (-not ($t -is [System.Collections.IDictionary]) -or -not (Sh-Is "$($t['name'])") -or $t['fl']) { continue }
    foreach ($h in (Sh-Vals $t['h'])) {
      if (-not ($h -is [System.Collections.IDictionary]) -or $h['skip'] -or "$($h['lid'])" -notmatch '^l\d{13}' -or -not $h['t']) { continue }
      # 이름은 그때 기록 글에 적힌 것이 먼저(나중에 처치 용량을 고쳐도 지난 기록은 안 바뀌게), 시각은 처치 이력이 먼저(고친 시각)
      $lid = "$($h['lid'])"; $n = if ($o.ContainsKey($lid)) { $o[$lid].n } else { "$($t['name'])" }
      $o[$lid] = @{ n = $n; t = [int64]$h['t'] }
    }
  }
  return $o
}
# 카드 하나를 이력에 합침 · $seen = 이 자료를 본 시각(ms) · 반환: 새로 적은 주사 수
function Sh-Merge($p, [int64]$seen) {
  if (-not ($p -is [System.Collections.IDictionary])) { return 0 }
  $no = NoKey $p['chartNo']; if (-not $no) { return 0 }
  $f = Join-Path $SHD ($no + '.jsonl'); $o = Sh-Of $p
  if ($o.Count -eq 0 -and -not (Test-Path $f)) { return 0 }
  $h = @{}
  if (Test-Path $f) { foreach ($ln in [IO.File]::ReadAllLines($f, [Text.Encoding]::UTF8)) { if ($ln.Trim()) { try { $x = $JS.DeserializeObject($ln); $h["$($x['id'])"] = $x } catch {} } } }
  $c = Sh-Q "$($p['id'])" 60; $w = @(); $new = 0
  foreach ($k in @($o.Keys | Sort-Object { $o[$_].t })) {
    $e = $o[$k]; $q = $h[$k]
    if ($q -and $e.lg -and -not $q['undo']) { continue }   # 기록 글에는 누른 시각만 있어서, 이미 적어 둔(고친) 시각을 덮지 않아요
    if ($q -and ([int64]$q['s'] -ge $seen -or (-not $q['undo'] -and [int64]$q['t'] -eq $e.t -and "$($q['n'])" -eq (Sh-Q $e.n 160).Trim('"')))) { continue }
    $rt = if ($e.n -cmatch '\s(IV|SC|SQ|IM|IP)(?=\s|$|\()') { $Matches[1] } elseif (Sh-Fl $e.n) { 'SC' } else { '' }
    $bw = "$($p['bw'])"; if ($bw -notmatch '^\d+(\.\d+)?$') { $bw = '""' }
    $w += '{"id":' + (Sh-Q $k 40) + ',"c":' + $c + ',"n":' + (Sh-Q $e.n 160) + ',"rt":"' + $rt + '","t":' + $e.t + ',"bw":' + $bw + ',"s":' + $seen + ',"src":"care"}'
    if (-not $q) { $new++ }
  }
  # 앱에서 완료를 취소하면 처치 이력과 기록 글에서 모두 사라져요 → 취소 줄. 오래된 것(이틀 넘음)은 목록이 짧아져 빠졌을 수 있어 건드리지 않아요
  foreach ($k in @($h.Keys)) {
    $q = $h[$k]; if ($q['undo'] -or $o.ContainsKey($k) -or (Sh-Q "$($q['c'])" 60) -ne $c -or [int64]$q['s'] -ge $seen) { continue }
    if ($k -notmatch '^l(\d{13})') { continue }
    $made = [int64]$Matches[1]; if ($made -gt ($seen - 600000) -or $made -lt ($seen - 172800000)) { continue }
    $w += '{"id":' + (Sh-Q $k 40) + ',"c":' + $c + ',"undo":1,"s":' + $seen + '}'
  }
  if ($w.Count) {
    if (-not (Test-Path $SHD)) { New-Item -ItemType Directory -Force -Path $SHD | Out-Null }
    [IO.File]::AppendAllText($f, (($w -join "`r`n") + "`r`n"), (New-Object Text.UTF8Encoding($false)))
  }
  return $new
}
function Sh-Card($p, [int64]$seen, [string]$why) {
  try { $n = Sh-Merge $p $seen; if ($n -gt 0) { Log "💉 완료한 주사 $n건 이력에 저장 ($why)" } } catch { Log "⚠ 주사 이력 저장 실패 ($why): $($_.Exception.Message)" }
}
# 방 백업에서 모으기: 아직 안 본 파일을 오래된 것부터 한 번에 하나씩(처음엔 최근 30일치를 천천히 따라잡아요 · 사진·요청 처리가 안 멈추게)
function Sh-Snap {
  if (-not (Test-Path $LISBK)) { return }
  $mk = Join-Path $SHD '.last'; $last = ''; if (Test-Path $mk) { $last = ([IO.File]::ReadAllText($mk)).Trim() }
  $f = Get-ChildItem $LISBK -Filter 'care-*.json' | Where-Object { $_.Name -gt $last } | Sort-Object Name | Select-Object -First 1
  if (-not $f) { return }
  $n = 0; $seen = ([DateTimeOffset]$f.LastWriteTime).ToUnixTimeMilliseconds()
  try {
    $o = $JS.DeserializeObject([IO.File]::ReadAllText($f.FullName, [Text.Encoding]::UTF8))
    foreach ($p in (Sh-Vals $o['care_patients'])) { try { $n += (Sh-Merge $p $seen) } catch { Log "⚠ 주사 이력 합치기 실패: $($_.Exception.Message)" } }
  } catch { Log "⚠ 백업 $($f.Name) 읽기 실패 (주사 이력 건너뜀): $($_.Exception.Message)" }
  if (-not (Test-Path $SHD)) { New-Item -ItemType Directory -Force -Path $SHD | Out-Null }
  [IO.File]::WriteAllText($mk, $f.Name)
  if ($n -gt 0) { Log "💉 완료한 주사 $n건 이력에 저장 (백업 $($f.Name))" }
}
# 처음 한 번(고르는 규칙을 넓히면 표시 이름의 숫자를 올려 한 번 더 · 백업도 처음부터 다시 읽음 · 이미 적은 것은 두 번 안 적음): 이미 갖고 있는 퇴원 기록·지운 카드(14일치)에서도 채움
function Sh-First {
  $mk = Join-Path $SHD '.first-done3'; if (Test-Path $mk) { return }
  New-Item -ItemType Directory -Force -Path $SHD | Out-Null
  $la = Join-Path $SHD '.last'; if (Test-Path $la) { Remove-Item $la -Force }
  foreach ($d in @($DISD, $TRD)) {
    foreach ($f in @(Get-ChildItem $d -Filter '*.json' -ErrorAction SilentlyContinue)) {
      try { $x = $JS.DeserializeObject([IO.File]::ReadAllText($f.FullName, [Text.Encoding]::UTF8)) } catch { continue }
      $seen = ([DateTimeOffset]$f.LastWriteTime).ToUnixTimeMilliseconds()
      if ($d -eq $TRD) { Sh-Trash $x $seen } else { Sh-Card $x $seen '지난 퇴원 기록' }
    }
  }
  [IO.File]::WriteAllText($mk, (Get-Date -Format 'o'))
}
function Sh-Trash($x, [int64]$seen) {
  if (-not ($x -is [System.Collections.IDictionary]) -or "$($x['kind'])" -ne 'patient') { return }
  $d = $x['data']; if (-not ($d -is [System.Collections.IDictionary])) { return }
  if ($d['chartNo']) { Sh-Card $d $seen '지운 카드'; return }
  foreach ($v in @($d.Values)) { if ($v -is [System.Collections.IDictionary] -and $v['chartNo']) { Sh-Card $v $seen '지운 카드' } }
}

# ---------- 퇴원 기록 전체: rooms/방/disq/ID → discharge\ID.json (방에는 요약만 남김 · 복원 때 labreq dis-ID 로 올려 줌 · 14일 보관) ----------
function SafeId([string]$v) { return ($v -replace '[^\w-]', '') }
function Handle-Discharges {
  $q = Get-J "rooms/$ROOM/disq"
  if (-not ($q -is [System.Collections.IDictionary])) { return }
  foreach ($k in @($q.Keys)) {
    try {
      $x = $q[$k]; $id = SafeId "$k"
      if (-not $id -or -not ($x -is [System.Collections.IDictionary])) { Send-J 'Delete' "rooms/$ROOM/disq/$k" '' | Out-Null; continue }
      Write-Atomic (Join-Path $DISD ($id + '.json')) ($JS.Serialize($x))
      Sh-Card $x (NowMs) '퇴원'
      Send-J 'Delete' "rooms/$ROOM/disq/$k" '' | Out-Null
      Log "🏥 퇴원 기록 보관 · $($x['name']) ($id)"
    } catch { Log "⚠ 퇴원 기록 $k 보관 실패 (다음에 다시): $(ErrTxt $_)" }
  }
}
function Clean-Discharges {
  try { Get-ChildItem $DISD -Filter '*.json' | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-14) } | Remove-Item -Force -ErrorAction SilentlyContinue } catch {}
}

# ---------- 🗑 휴지통 큰 항목: rooms/방/trq/키 → trash\키.json (방 휴지통에는 요약만 · 되살릴 때 labreq tr-키 로 올려 줌 · 14일 보관) ----------
function Handle-TrashQ {
  $q = Get-J "rooms/$ROOM/trq"
  if (-not ($q -is [System.Collections.IDictionary])) { return }
  foreach ($k in @($q.Keys)) {
    try {
      $x = $q[$k]; $id = SafeId "$k"
      if (-not $id -or -not ($x -is [System.Collections.IDictionary])) { Send-J 'Delete' "rooms/$ROOM/trq/$k" '' | Out-Null; continue }
      Write-Atomic (Join-Path $TRD ($id + '.json')) ($JS.Serialize($x))
      try { Sh-Trash $x (NowMs) } catch { Log "⚠ 주사 이력(지운 카드) 실패: $($_.Exception.Message)" }
      Send-J 'Delete' "rooms/$ROOM/trq/$k" '' | Out-Null
      Log "🗑 휴지통 큰 항목 보관 ($id · $("$($x['kind'])"))"
    } catch { Log "⚠ 휴지통 항목 $k 보관 실패 (다음에 다시): $(ErrTxt $_)" }
  }
}
function Clean-Trash {
  try { Get-ChildItem $TRD -Filter '*.json' | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-14) } | Remove-Item -Force -ErrorAction SilentlyContinue } catch {}
}
# 방 휴지통(rooms/방/trash)에 전체가 그대로 들어 있는 큰 항목을 보관소로 옮기고 방에는 요약만 남김 (1시간마다 · 보관소에 쓴 뒤에만 방을 줄임)
function Migrate-Trash {
  $tr = Get-J "rooms/$ROOM/trash"
  if (-not ($tr -is [System.Collections.IDictionary])) { return }
  $moved = 0
  foreach ($k in @($tr.Keys)) {
    try {
      $x = $tr[$k]; $id = SafeId "$k"
      if (-not $id -or -not ($x -is [System.Collections.IDictionary]) -or -not $x.ContainsKey('data')) { continue }
      $dj = $JS.Serialize($x['data'])
      if ($dj.Length -le 600) { continue }
      $f = Join-Path $TRD ($id + '.json')
      if (-not (Test-Path $f)) { Write-Atomic $f ($JS.Serialize(@{ t = $x['t']; kind = $x['kind']; data = $x['data'] })) }
      Send-J 'Patch' "rooms/$ROOM/trash/$k" '{"data":null,"slim":1}' | Out-Null; $moved++
    } catch { Log "⚠ 휴지통 $k 옮기기 실패 (다음에 다시): $(ErrTxt $_)" }
  }
  if ($moved) { Log "🗂 방 휴지통의 큰 항목 $moved개를 보관소로 옮기고 방에는 요약만 남겼어요" }
}

# ---------- 환축 사진: labx/방/dpu/ID (방 밖) 또는 rooms/방/dpq/ID → photo\번호\ID.jpg · 24시간 뒤 자동 삭제 (환자 사진이라 백업·zip에는 넣지 않음) ----------
$script:PHERR = [datetime]::MinValue; $script:SHERR = [datetime]::MinValue
# 사진 폴더 이름: 이름_번호 (이름이 없으면 번호만) · 파일 이름: 날짜_시각_순번_ID.jpg → 파일 목록에서 이름·시간 순으로 정렬됨
function PhName([string]$v) { $t = ("$v" -replace '[\\/:*?"<>|_\s\.]', ''); if ($t.Length -gt 20) { $t = $t.Substring(0, 20) }; return $t }
function PhDirs([string]$no) {
  if (-not $no -or -not (Test-Path $PHD)) { return @() }
  return @(Get-ChildItem $PHD -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -eq $no -or $_.Name -match ('_' + [regex]::Escape($no) + '$') })
}
function PhId([string]$base) { $p = $base -split '_', 4; if ($p.Count -eq 4) { return $p[3] }; return $base }
$script:PHLAST = $null; $script:PHLASTERR = ''; $script:WATCH = ''; $script:STARTED = Get-Date
# 자동 재시작 예약 작업(10분마다 꺼졌는지 확인)이 없으면 만들어 봐요 · 결과 글자는 점검 화면에 보여요 (이 컴퓨터 권한으로 못 만들면 install.bat 을 관리자로 실행)
function Ensure-Watch {
  $ep = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
  try {
    $o = (& schtasks /query /tn 'SongpaBaro LAB watch' 2>&1 | Out-String)
    if ($LASTEXITCODE -eq 0) { return 'ok' }
    $vb = Join-Path $HOME_DIR 'watch.vbs'
    if (-not (Test-Path $vb)) { return 'fail: watch.vbs 없음 (install.bat 다시 실행)' }
    $o = (& schtasks /create /f /sc minute /mo 10 /tn 'SongpaBaro LAB watch' /tr ('wscript.exe "' + $vb + '"') 2>&1 | Out-String)
    if ($LASTEXITCODE -eq 0) { return 'created' }
    $o = ($o -replace '\s+', ' ').Trim(); if ($o.Length -gt 120) { $o = $o.Substring(0, 120) }
    return 'fail: ' + $o
  } catch { return 'fail: ' + $_.Exception.Message } finally { $ErrorActionPreference = $ep }
}
function Check-Watch {
  $w = Ensure-Watch
  if ($w -ne $script:WATCH) { if ($w -eq 'created') { Log '🛡 자동 재시작 예약 작업을 만들었어요' } elseif ($w -ne 'ok') { Log "⚠ 자동 재시작 예약 작업이 없어요 ($w) · install.bat 을 마우스 오른쪽 → 관리자 권한으로 실행" } }
  $script:WATCH = $w
}
# 사진 보관 점검 응답: 글자(JSON)를 직접 이어 붙여 만듦 (PowerShell 5.1 의 객체 직렬화 문제를 피하려고)
function St-Q([string]$v) { return $JS.Serialize([string]$v) }
function Handle-StatusReq {
  $n = 0; $nl = ''; $sz = 0
  try { $fs = @(Get-ChildItem $PHD -Recurse -File -Filter '*.jpg' -ErrorAction SilentlyContinue); $n = $fs.Count; $sz = [int](($fs | Measure-Object Length -Sum).Sum / 1MB); if ($n -gt 0) { $nl = ($fs | Sort-Object LastWriteTime | Select-Object -Last 1).LastWriteTime.ToString('MM-dd HH:mm') } } catch {}
  $sh = 'off'
  if ($PH_SHARE) {
    try {
      New-Item -ItemType Directory -Force -Path $PH_SHARE | Out-Null
      $tf = Join-Path $PH_SHARE '.sb-test.tmp'; [IO.File]::WriteAllText($tf, 'x'); Remove-Item $tf -Force
      $sh = 'ok'
    } catch { $sh = 'fail: ' + $_.Exception.Message; if ($sh.Length -gt 120) { $sh = $sh.Substring(0, 120) } }
  }
  $fg = -1; try { $fg = [int]((Get-PSDrive -Name ($PHD.Substring(0, 1))).Free / 1GB) } catch {}
  $last = if ($script:PHLAST) { $script:PHLAST.ToString('MM-dd HH:mm') } else { '' }
  $up = [int]((Get-Date) - $script:STARTED).TotalMinutes
  $vr = ''; try { $vr = (Get-Item $SELF).LastWriteTime.ToString('MM-dd HH:mm') } catch {}
  $hw = Hw-Info; $vn = 0; $vm = 0
  try { $vf = @(Get-ChildItem $VHD -Recurse -File -Filter '*.jpg' -ErrorAction SilentlyContinue); $vn = $vf.Count; $vm = [int](($vf | Measure-Object Length -Sum).Sum / 1MB) } catch {}
  return '{"t":{".sv":"timestamp"},"n":' + $n + ',"mb":' + $sz + ',"newest":' + (St-Q $nl) + ',"last":' + (St-Q $last) + ',"lerr":' + (St-Q $script:PHLASTERR) + ',"share":' + (St-Q $sh) + ',"shp":' + (St-Q $PH_SHARE) + ',"free":' + $fg + ',"watch":' + (St-Q $script:WATCH) + ',"up":' + $up + ',"ver":' + (St-Q $vr) + ',"hrs":' + $PH_HOURS + ',"cpu":' + (St-Q $hw.cpu) + ',"ram":' + [int]$hw.ram + ',"gpu":' + (St-Q $hw.gpu) + ',"py":' + (St-Q $hw.py) + ',"vn":' + $vn + ',"vmb":' + $vm + '}'
}
function Handle-Photos {
  foreach ($src in @("labx/$ROOM/dpu", "rooms/$ROOM/dpq")) {
    $q = $null
    try { $q = Get-J $src } catch { if (((Get-Date) - $script:PHERR).TotalMinutes -ge 10) { $script:PHERR = Get-Date; Log "⚠ 사진 칸 확인 실패 ($src): $(ErrTxt $_)" }; continue }
    if (-not ($q -is [System.Collections.IDictionary])) { continue }
    foreach ($k in @($q.Keys)) {
      $keep = $false
      try {
        $x = $q[$k]; $id = SafeId "$k"; $no = ''; $b = $null
        if ($x -is [System.Collections.IDictionary]) {
          $no = NoKey "$($x['no'])"
          if ($id -and $no -and ($x['j'] -is [string]) -and $x['j'].Length -lt 6000000) { try { $b = [Convert]::FromBase64String($x['j']) } catch {} }
        }
        if ($b -and $b.Length -gt 3 -and $b[0] -eq 0xFF -and $b[1] -eq 0xD8) {
          $nm = PhName "$($x['nm'])"; $dn = if ($nm) { $nm + '_' + $no } else { $no }
          $old = @(PhDirs $no | Select-Object -First 1)
          $d = if ($old.Count -gt 0 -and $old[0].Name -eq $dn) { $old[0].FullName } else { Join-Path $PHD $dn }
          New-Item -ItemType Directory -Force -Path $d | Out-Null
          $tt = Get-Date; try { $tms = [int64]$x['t']; if ($tms -gt 1000000000000) { $tt = [DateTimeOffset]::FromUnixTimeMilliseconds($tms).LocalDateTime } } catch {}
          $sq = 0; try { $sq = [int]$x['s'] } catch {}
          $f = Join-Path $d ($tt.ToString('yyyyMMdd_HHmmss') + '_' + $sq.ToString('00') + '_' + $id + '.jpg'); $tmp = "$f.tmp"
          [IO.File]::WriteAllBytes($tmp, $b); Move-Item -Path $tmp -Destination $f -Force
          Log "📷 #$no 사진 보관 ($([int]($b.Length / 1024))KB)"; $script:PHLAST = Get-Date; $script:PHLASTERR = ''
          if ($PH_ARCH) {
            try {
              if (-not (Arch-Ready)) { throw "백업 드라이브가 안 보여요" }
              $ad = Join-Path $PH_ARCH $tt.ToString('yyyyMMdd'); New-Item -ItemType Directory -Force -Path $ad | Out-Null
              Copy-Item -Path $f -Destination (Join-Path $ad ($dn + '_' + (Split-Path $f -Leaf))) -Force
            } catch { if (((Get-Date) - $script:AERR).TotalMinutes -ge 30) { $script:AERR = Get-Date; Log "⚠ 사진 백업 복사 실패 ($PH_ARCH): $($_.Exception.Message)" } }
          }
          if ($PH_SHARE) {
            try {
              New-Item -ItemType Directory -Force -Path $PH_SHARE | Out-Null
              Copy-Item -Path $f -Destination (Join-Path $PH_SHARE ($dn + '_' + $tt.ToString('yyyyMMdd_HHmmss') + '_' + $sq.ToString('00') + '_' + $id + '.jpg')) -Force
            } catch { if (((Get-Date) - $script:SHERR).TotalMinutes -ge 30) { $script:SHERR = Get-Date; Log "⚠ 공용 폴더에 사진 복사 실패 ($PH_SHARE): $($_.Exception.Message)" } }
          }
        } else { Log "⚠ 사진 $k 형식이 맞지 않아 지워요" }
      } catch { $script:PHLASTERR = "$(Get-Date -Format 'MM-dd HH:mm') $(ErrTxt $_)"; Log "⚠ 사진 $k 보관 실패 (다음에 다시): $(ErrTxt $_)"; $keep = $true }
      if (-not $keep) { try { Send-J 'Delete' "$src/$k" '' | Out-Null } catch { Log "⚠ 사진 칸 지우기 실패: $(ErrTxt $_)" } }
    }
  }
}
function Clean-Photos {
  if ($PH_SHARE) { try { if (Test-Path $PH_SHARE) { Get-ChildItem $PH_SHARE -File -ErrorAction SilentlyContinue | Where-Object { ($_.Extension -eq '.jpg' -or $_.Extension -eq '.mp4' -or $_.Extension -eq '.webm') -and $_.LastWriteTime -lt (Get-Date).AddHours(-$PH_HOURS) } | Remove-Item -Force -ErrorAction SilentlyContinue } } catch {} }
  try {
    # 지우기 전에 백업 사본이 없으면 먼저 복사 · 복사 못 하면(백업 드라이브 꺼짐 등) 그 사진은 지우지 않고 다음에 다시
    $ArchOk = Arch-Ready
    Get-ChildItem $PHD -Directory -ErrorAction SilentlyContinue | ForEach-Object { $dd = $_; Get-ChildItem $dd.FullName -File -ErrorAction SilentlyContinue | Where-Object { ($_.Extension -eq '.jpg' -or $_.Extension -eq '.tmp' -or $_.Extension -eq '.mp4' -or $_.Extension -eq '.webm') -and $_.LastWriteTime -lt (Get-Date).AddHours(-$PH_HOURS) } | ForEach-Object {
      $ok = $true
      if ($PH_ARCH -and $_.Extension -ne '.tmp') {
        $ok = $false
        if ($ArchOk) { try { $dk = if ($_.Name -match '^(\d{8})_') { $Matches[1] } else { $_.LastWriteTime.ToString('yyyyMMdd') }; $ad = Join-Path $PH_ARCH $dk; $af = Join-Path $ad ($dd.Name + '_' + $_.Name); if (-not (Test-Path $af)) { New-Item -ItemType Directory -Force -Path $ad | Out-Null; Copy-Item -Path $_.FullName -Destination $af -Force -ErrorAction Stop }; $ok = $true } catch {} }
      }
      if ($ok) { Remove-Item $_.FullName -Force -ErrorAction SilentlyContinue }
    } }
    Get-ChildItem $PHD -Directory -ErrorAction SilentlyContinue | Where-Object { -not (Get-ChildItem $_.FullName -Force -ErrorAction SilentlyContinue) } | Remove-Item -Force -ErrorAction SilentlyContinue
  } catch {}
}

# ---------- 📚 처방 스캐너 학습 자료: labx/방/rxtu/TR-번호 (또는 rooms/방/rxtq/TR-번호) → rxtrain\날짜\TR-번호.jpg + .json · 기본 60일 뒤 삭제 · 환자 이름·번호·체중은 앱이 보내지 않음 ----------
$script:RTERR = [datetime]::MinValue; $script:RTLAST = $null
function Handle-Rxt {
  foreach ($src in @("labx/$ROOM/rxtu", "rooms/$ROOM/rxtq")) {
    $q = $null
    try { $q = Get-J $src } catch { if (((Get-Date) - $script:RTERR).TotalMinutes -ge 10) { $script:RTERR = Get-Date; Log "⚠ 학습 자료 칸 확인 실패 ($src): $(ErrTxt $_)" }; continue }
    if (-not ($q -is [System.Collections.IDictionary])) { continue }
    foreach ($k in @($q.Keys)) {
      $keep = $false
      try {
        $x = $q[$k]; $b = $null; $mj = ''; $u = ''
        if ($x -is [System.Collections.IDictionary]) {
          if (($x['j'] -is [string]) -and $x['j'].Length -lt 8000000) { try { $b = [Convert]::FromBase64String($x['j']) } catch {} }
          if (($x['m'] -is [string]) -and $x['m'].Length -lt 300000) { $mj = $x['m'] }
          $u = SafeId "$($x['u'])"
        }
        $m = $null; if ($mj) { try { $m = $JS.DeserializeObject($mj) } catch {} }
        $id = "$k"
        if ($b -and $b.Length -gt 3 -and $b[0] -eq 0xFF -and $b[1] -eq 0xD8 -and ($m -is [System.Collections.IDictionary]) -and ($id -match '^TR-(\d{8})-(\d{3,4})$')) {
          $ymd = $Matches[1]; $seq = [int]$Matches[2]
          $d = Join-Path $RTD $ymd; New-Item -ItemType Directory -Force -Path $d | Out-Null
          # 같은 번호가 이미 있는데 다른 올림(u)이면 번호가 겹친 거라 다음 빈 번호로 저장 (같은 올림을 다시 받은 거면 덮어씀)
          $fid = $id
          for ($g = 0; $g -lt 500; $g++) {
            $fj0 = Join-Path $d ($fid + '.json')
            if (-not (Test-Path $fj0)) { break }
            $ex = ''; try { $ex = [IO.File]::ReadAllText($fj0, [Text.Encoding]::UTF8) } catch {}
            if ($u -and $ex.Contains('"u":"' + $u + '"')) { break }
            $seq++; $fid = 'TR-' + $ymd + '-' + $seq.ToString('000')
          }
          if ($fid -ne $id) { $mj = $mj.Replace('"id":"' + $id + '"', '"id":"' + $fid + '"'); Log "ℹ 학습 자료 번호가 겹쳐 $id → $fid 로 저장해요" }
          $f = Join-Path $d ($fid + '.jpg'); $fj = Join-Path $d ($fid + '.json')
          $tmp = "$f.tmp"; [IO.File]::WriteAllBytes($tmp, $b); Move-Item -Path $tmp -Destination $f -Force
          $tmj = "$fj.tmp"; [IO.File]::WriteAllText($tmj, $mj, (New-Object Text.UTF8Encoding($false))); Move-Item -Path $tmj -Destination $fj -Force
          Log "📚 학습 자료 보관 $fid ($([int]($b.Length / 1024))KB · 줄 $(@($m['rows']).Count)개)"; $script:RTLAST = Get-Date
        } else { Log "⚠ 학습 자료 $k 형식이 맞지 않아 지워요" }
      } catch { Log "⚠ 학습 자료 $k 보관 실패 (다음에 다시): $(ErrTxt $_)"; $keep = $true }
      if (-not $keep) { try { Send-J 'Delete' "$src/$k" '' | Out-Null } catch { Log "⚠ 학습 자료 칸 지우기 실패: $(ErrTxt $_)" } }
    }
  }
}
# 보관 기간(기본 60일)이 지난 학습 자료 지우기 · 날짜 폴더(8자리 숫자) 안의 jpg·json·tmp 만 · days=0 이면 안 지움
function Clean-Rxt {
  if ($RT_DAYS -le 0) { return }
  try {
    $lim = (Get-Date).AddDays(-$RT_DAYS)
    Get-ChildItem $RTD -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^\d{8}$' } | ForEach-Object {
      Get-ChildItem $_.FullName -File -ErrorAction SilentlyContinue | Where-Object { ($_.Extension -eq '.jpg' -or $_.Extension -eq '.json' -or $_.Extension -eq '.tmp') -and $_.LastWriteTime -lt $lim } | Remove-Item -Force -ErrorAction SilentlyContinue
      if (-not (Get-ChildItem $_.FullName -Force -ErrorAction SilentlyContinue)) { Remove-Item $_.FullName -Force -ErrorAction SilentlyContinue }
    }
  } catch {}
}

# ---------- 📏 VHS·VLAS 측정 학습 자료: labx/방/vhsu/ID → vhs\월\ID.jpg + ID.json (+ vhs\index.csv) · 계속 보관 · 환자 이름·번호는 받지 않음 ----------
$script:VHERR = [datetime]::MinValue; $script:VHLAST = $null
# 환자 가명 키: 환축번호 → HMAC-SHA256(비밀 소금) 앞 20자리. 번호는 저장하지 않고, 같은 환자끼리 묶기(학습/평가 분리·심초음파 맞추기)에만 써요.
# 소금 파일(%APPDATA%\songpabaro-lab\vhs-salt.txt)은 처음에 한 번 저절로 만들어지고, 잃어버리면 키가 바뀌어 옛 자료와 이어지지 않으니 백업해 두세요 (저장소·채팅에 올리지 마세요)
function Vh-Salt {
  $f = Join-Path $env:APPDATA 'songpabaro-lab\vhs-salt.txt'
  try {
    if (Test-Path $f) { $s = ([IO.File]::ReadAllText($f)).Trim(); if ($s.Length -ge 16) { return $s } }
    $b = New-Object byte[] 24; $g = [Security.Cryptography.RandomNumberGenerator]::Create(); $g.GetBytes($b); $s = [Convert]::ToBase64String($b)
    New-Item -ItemType Directory -Force -Path (Split-Path $f) | Out-Null; [IO.File]::WriteAllText($f, $s); Log '🔑 측정 자료용 가명 키 소금 파일을 새로 만들었어요 (백업해 두세요)' | Out-Null
    return $s
  } catch { Log "⚠ 가명 키 소금 파일 오류: $($_.Exception.Message)" | Out-Null; return '' }
}
function Vh-Key([string]$no) {
  $salt = Vh-Salt; if (-not $no -or -not $salt) { return '' }
  try { $h = [Security.Cryptography.HMACSHA256]::new([Text.Encoding]::UTF8.GetBytes($salt)); $d = $h.ComputeHash([Text.Encoding]::UTF8.GetBytes($no)); return (($d[0..9] | ForEach-Object { $_.ToString('x2') }) -join '') } catch { return '' }
}
# 서버 PC 사양·Python 여부 (점검 화면용 · 한 번만 읽어 둠)
$script:HW = $null
function Hw-Info {
  if ($script:HW) { return $script:HW }
  $cpu = ''; $ram = 0; $gpu = ''; $py = ''
  try { $cpu = (@(Get-CimInstance Win32_Processor -ErrorAction Stop | Select-Object -First 1 -ExpandProperty Name) -join '').Trim() } catch {}
  try { $ram = [int]((Get-CimInstance Win32_ComputerSystem -ErrorAction Stop).TotalPhysicalMemory / 1GB) } catch {}
  try { $gpu = ((@(Get-CimInstance Win32_VideoController -ErrorAction Stop | ForEach-Object { $_.Name }) -join ' / ')).Trim() } catch {}
  try {
    $pc = @(Get-Command python, py -ErrorAction SilentlyContinue | Where-Object { $_.Source -and $_.Source -notmatch 'WindowsApps' } | Select-Object -First 1)
    if ($pc.Count -gt 0) { $py = ((& $pc[0].Source --version 2>&1 | Out-String) -replace '\s+', ' ').Trim(); if ($py.Length -gt 40) { $py = $py.Substring(0, 40) } }
  } catch {}
  $o = @{ cpu = $cpu; ram = $ram; gpu = $gpu; py = $py }
  if ($cpu -or $ram) { $script:HW = $o }
  return $o
}
function Vh-Csv([string]$v) { return ("$v" -replace '[",\r\n]', ' ').Trim() }
function Handle-Vhs {
  $src = "labx/$ROOM/vhsu"
  $q = $null
  try { $q = Get-J $src } catch { if (((Get-Date) - $script:VHERR).TotalMinutes -ge 10) { $script:VHERR = Get-Date; Log "⚠ 측정 자료 칸 확인 실패 ($src): $(ErrTxt $_)" }; return }
  if (-not ($q -is [System.Collections.IDictionary])) { return }
  foreach ($k in @($q.Keys)) {
    $keep = $false
    try {
      $x = $q[$k]; $id = SafeId "$k"; $b = $null; $mj = ''
      if ($x -is [System.Collections.IDictionary]) {
        if ($id -and ($x['j'] -is [string]) -and $x['j'].Length -lt 12000000) { try { $b = [Convert]::FromBase64String($x['j']) } catch {} }
        if (($x['m'] -is [string]) -and $x['m'].Length -lt 300000) { $mj = $x['m'] }
      }
      $pk = ''; $no0 = ''; if ($x -is [System.Collections.IDictionary]) { $no0 = NoKey "$($x['no'])" }; if ($no0) { $pk = Vh-Key $no0 }
      if ($pk -and $mj) { $tj = $mj.TrimEnd(); if ($tj.EndsWith('}')) { $mj = $tj.Substring(0, $tj.Length - 1) + ',"pk":"' + $pk + '"}' } }
      $m = $null; if ($mj) { try { $m = $JS.DeserializeObject($mj) } catch {} }
      if ($b -and $b.Length -gt 3 -and $b[0] -eq 0xFF -and $b[1] -eq 0xD8 -and ($m -is [System.Collections.IDictionary])) {
        $d = Join-Path $VHD (Get-Date).ToString('yyyyMM')
        New-Item -ItemType Directory -Force -Path $d | Out-Null
        $f = Join-Path $d ($id + '.jpg'); $fj = Join-Path $d ($id + '.json'); $isNew = -not (Test-Path $fj)
        $tmp = "$f.tmp"; [IO.File]::WriteAllBytes($tmp, $b); Move-Item -Path $tmp -Destination $f -Force
        [IO.File]::WriteAllText($fj, $mj, (New-Object Text.UTF8Encoding($false)))
        if ($isNew) {
          $ix = Join-Path $VHD 'index.csv'
          $pt = $m['pt']; $wk = $m['work']; $pb = ''; $pw = ''; $pa = ''; $sc = ''
          if ($pt -is [System.Collections.IDictionary]) { $pb = "$($pt['breed'])"; $pw = "$($pt['bw'])"; $pa = "$($pt['age'])" }
          if ($wk -is [System.Collections.IDictionary]) { $sc = "$($wk['sec'])" }
          $ec = $m['echo']; $ed = ''; $el = ''; $es = ''
          if ($ec -is [System.Collections.IDictionary]) { $ed = "$($ec['dx'])"; $el = "$($ec['laao'])"; $es = "$($ec['sameVisit'])" }
          $line = (Vh-Csv $id) + ',' + (Vh-Csv "$($m['ts'])") + ',' + (Vh-Csv "$($m['by'])") + ',' + (Vh-Csv "$($m['species'])") + ',' + (Vh-Csv "$($m['view'])") + ',' + (Vh-Csv "$($m['vhs'])") + ',' + (Vh-Csv "$($m['vlas'])") + ',' + (Vh-Csv $pb) + ',' + (Vh-Csv $pw) + ',' + (Vh-Csv $pa) + ',' + (Vh-Csv "$($m['conf'])") + ',' + (Vh-Csv $sc) + ',' + (Vh-Csv $ed) + ',' + (Vh-Csv $el) + ',' + (Vh-Csv $es) + ',' + (Vh-Csv $pk) + "`r`n"
          if (-not (Test-Path $ix)) { [IO.File]::WriteAllText($ix, ('id,time,by,species,view,vhs,vlas,breed,bw,age,conf,sec,echo_dx,echo_laao,echo_same,pk' + "`r`n"), (New-Object Text.UTF8Encoding($true))) }
          [IO.File]::AppendAllText($ix, $line, (New-Object Text.UTF8Encoding($false)))
        }
        Log "📏 측정 자료 보관 $id ($([int]($b.Length / 1024))KB · $("$($m['by'])"))"; $script:VHLAST = Get-Date
      } else { Log "⚠ 측정 자료 $k 형식이 맞지 않아 지워요" }
    } catch { Log "⚠ 측정 자료 $k 보관 실패 (다음에 다시): $(ErrTxt $_)"; $keep = $true }
    if (-not $keep) { try { Send-J 'Delete' "$src/$k" '' | Out-Null } catch { Log "⚠ 측정 자료 칸 지우기 실패: $(ErrTxt $_)" } }
  }
}

# ---------- 케어 노트 요청 처리: rooms/방/labreq/번호 → labx/방/번호 ----------
$script:SENT = @{}
function Handle-Requests {
  $req = Get-J "rooms/$ROOM/labreq"
  if (-not ($req -is [System.Collections.IDictionary])) { return }
  foreach ($rk in @($req.Keys)) {
    if ("$rk" -like 'dis-*') {
      try {
        $id = SafeId ("$rk".Substring(4)); $f = Join-Path $DISD ($id + '.json'); $body = @{ t = @{ '.sv' = 'timestamp' } }
        if ($id -and (Test-Path $f)) { $body['rec'] = $JS.DeserializeObject([IO.File]::ReadAllText($f, [Text.Encoding]::UTF8)) }
        $body['n'] = $(if ($body.ContainsKey('rec')) { 1 } else { 0 })  # Firebase 규칙 labx/방/번호 는 자식 n 이 있어야 쓸 수 있어서 같이 보냄 (앱은 t·rec 만 읽음)
        Send-J 'Put' "labx/$ROOM/$rk" ($JS.Serialize($body)) | Out-Null; $script:SENT["$rk"] = Get-Date
        Log "📤 퇴원 기록 $id $(if ($body.ContainsKey('rec')) { '올림' } else { '없음' })"
      } catch { Log "⚠ 퇴원 기록 요청 처리 실패: $(ErrTxt $_)" }
      try { Send-J 'Delete' "rooms/$ROOM/labreq/$rk" '' | Out-Null } catch { Log "⚠ 요청 지우기 실패: $(ErrTxt $_)" }
      continue
    }
    if ("$rk" -like 'tr-*') {
      try {
        $id = SafeId ("$rk".Substring(3)); $f = Join-Path $TRD ($id + '.json'); $body = @{ t = @{ '.sv' = 'timestamp' } }
        if ($id -and (Test-Path $f)) { $body['rec'] = $JS.DeserializeObject([IO.File]::ReadAllText($f, [Text.Encoding]::UTF8)) }
        $body['n'] = $(if ($body.ContainsKey('rec')) { 1 } else { 0 })  # Firebase 규칙 labx/방/번호 는 자식 n 이 있어야 쓸 수 있어서 같이 보냄 (앱은 t·rec 만 읽음)
        Send-J 'Put' "labx/$ROOM/$rk" ($JS.Serialize($body)) | Out-Null; $script:SENT["$rk"] = Get-Date
        Log "📤 휴지통 항목 $id $(if ($body.ContainsKey('rec')) { '올림' } else { '없음' })"
      } catch { Log "⚠ 휴지통 요청 처리 실패: $(ErrTxt $_)" }
      try { Send-J 'Delete' "rooms/$ROOM/labreq/$rk" '' | Out-Null } catch { Log "⚠ 요청 지우기 실패: $(ErrTxt $_)" }
      continue
    }
    if ("$rk" -like 'st-*') {
      try {
        $sj = Handle-StatusReq
        Send-J 'Put' "labx/$ROOM/$rk" $sj | Out-Null; $script:SENT["$rk"] = Get-Date
      } catch { Log "⚠ 사진 점검 요청 처리 실패: $(ErrTxt $_)" }
      try { Send-J 'Delete' "rooms/$ROOM/labreq/$rk" '' | Out-Null } catch { Log "⚠ 요청 지우기 실패: $(ErrTxt $_)" }
      continue
    }
    if ("$rk" -like 'dp-*') {
      try {
        $no = NoKey ("$rk".Substring(3)); $parts = New-Object 'System.Collections.Generic.List[string]'; $ptot = 0
        if ($no) {
          $dirs = @(PhDirs $no)
          if ($dirs.Count -gt 0) {
            $fs = @($dirs | ForEach-Object { Get-ChildItem $_.FullName -File -ErrorAction SilentlyContinue | Where-Object { $_.Extension -eq '.jpg' -and $_.LastWriteTime -ge (Get-Date).AddHours(-$PH_HOURS) } } | Sort-Object Name)
            $ptot = $fs.Count; $psk = 0; try { $rv = $req[$rk]; if ($rv -is [System.Collections.IDictionary] -and $rv.ContainsKey('sk')) { $psk = [int]$rv['sk'] } } catch {}
            if ($psk -lt 0) { $psk = 0 }
            $fs = @($fs | Select-Object -Skip $psk -First $PH_MAX)
            # JavaScriptSerializer 는 PowerShell 이 감싼 객체를 만나면 'PSParameterizedProperty 순환 참조'로 실패해서, 이 응답은 JSON 글자를 직접 이어 붙여 만듦 (id 는 영문·숫자·-_ 만, 값은 base64 라 따옴표 처리가 필요 없음)
            foreach ($pf in $fs) {
              $pid3 = SafeId (PhId "$($pf.BaseName)")
              $pt = ([DateTimeOffset]$pf.LastWriteTime).ToUnixTimeMilliseconds().ToString([Globalization.CultureInfo]::InvariantCulture)
              $pj = [Convert]::ToBase64String([IO.File]::ReadAllBytes($pf.FullName))
              $parts.Add('{"id":"' + $pid3 + '","t":' + $pt + ',"j":"' + $pj + '"}')
            }
          }
        }
        $pjson = '{"t":{".sv":"timestamp"},"n":' + $parts.Count.ToString([Globalization.CultureInfo]::InvariantCulture) + ',"tot":' + $ptot.ToString([Globalization.CultureInfo]::InvariantCulture)
        if ($parts.Count -gt 0) { $pjson += ',"p":[' + ($parts -join ',') + ']' }
        $pjson += '}'
        Send-J 'Put' "labx/$ROOM/$rk" $pjson | Out-Null; $script:SENT["$rk"] = Get-Date
        Log "📤 #$no 사진 $($parts.Count)장 올림"
      } catch { Log "⚠ 사진 요청 처리 실패: $(ErrTxt $_)" }
      try { Send-J 'Delete' "rooms/$ROOM/labreq/$rk" '' | Out-Null } catch { Log "⚠ 요청 지우기 실패: $(ErrTxt $_)" }
      continue
    }
    if ("$rk" -like 'dpd-*') {
      try {
        $pid2 = SafeId ("$rk".Substring(4))
        if ($pid2) { Get-ChildItem $PHD -Directory -ErrorAction SilentlyContinue | ForEach-Object { Get-ChildItem $_.FullName -File -ErrorAction SilentlyContinue | Where-Object { $_.Extension -eq '.jpg' -and (PhId $_.BaseName) -eq $pid2 } | Remove-Item -Force -ErrorAction SilentlyContinue }; if ($PH_SHARE -and (Test-Path $PH_SHARE)) { Get-ChildItem $PH_SHARE -File -Filter ('*_' + $pid2 + '.jpg') -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue }; Log "🗑 사진 $pid2 지움" }
      } catch { Log "⚠ 사진 지우기 실패: $(ErrTxt $_)" }
      try { Send-J 'Delete' "rooms/$ROOM/labreq/$rk" '' | Out-Null } catch { Log "⚠ 요청 지우기 실패: $(ErrTxt $_)" }
      continue
    }
    $no = NoKey $rk
    try {
      $out = @{}
      $ckOnly = ($req[$rk] -is [System.Collections.IDictionary]) -and $req[$rk].ContainsKey('ck') -and $req[$rk]['ck']
      if ($no -and -not $ckOnly) {
        $h = Load-Pet $no
        $cut = (NowMs) - [int64]$KEEP_DAYS * 86400000
        $keys = @($h.Keys | Where-Object { [int64]$h[$_]['t'] -ge $cut } | Sort-Object { [int64]$h[$_]['t'] } -Descending | Select-Object -First $MAX_SEND)
        foreach ($k in $keys) { $out[$k] = $h[$k] }
      }
      $body = @{ t = @{ '.sv' = 'timestamp' }; n = $out.Count }
      if ($out.Count -gt 0) { $body['h'] = $out }
      if ($no) {
        $ci = Join-Path (Join-Path $CKD $no) 'index.json'
        if (Test-Path $ci) {
          $idx = Ck-Index $no; $ck = @{}
          foreach ($d in @($idx.Keys | Sort-Object -Descending | Select-Object -First 40)) { $ck[$d] = $idx[$d] }
          if ($ck.Count -gt 0) { $body['ck'] = $ck }
          # 마지막 검진의 서식 값(pe)도 같이: 케어 노트 "📂 지난 값" (빈 칸을 지난 검진 값으로 채우기)
          $ld = @($idx.Keys | Sort-Object -Descending | Select-Object -First 1)
          if ($ld.Count -gt 0) {
            $lf = Join-Path (Join-Path $CKD $no) ("$($ld[0])" + '.json')
            if (Test-Path $lf) {
              try { $lo = $JS.DeserializeObject([IO.File]::ReadAllText($lf, [Text.Encoding]::UTF8)); if ($lo -and ($lo -is [System.Collections.IDictionary]) -and $lo.ContainsKey('pe')) { $body['ckpe'] = @{ d = "$($ld[0])"; pe = $lo['pe'] } } } catch { Log "⚠ #$no 지난 검진 서식 값을 읽지 못했어요: $($_.Exception.Message)" }
            }
          }
        }
      }
      if ($no) { Send-J 'Put' "labx/$ROOM/$no" ($JS.Serialize($body)) | Out-Null; $script:SENT[$no] = Get-Date }
      Log "📤 #$no 이전 기록 $($out.Count)회$(if ($body.ContainsKey('ck')) { ' · 검진 ' + $body['ck'].Count + '회' }) 올림"
    } catch { Log "⚠ #$no 요청 처리 실패: $(ErrTxt $_)" }
    try { Send-J 'Delete' "rooms/$ROOM/labreq/$rk" '' | Out-Null } catch { Log "⚠ 요청 지우기 실패: $(ErrTxt $_)" }
  }
}
function Clean-Sent {
  foreach ($no in @($script:SENT.Keys)) {
    if (((Get-Date) - $script:SENT[$no]).TotalHours -ge 24) {
      try { Send-J 'Delete' "labx/$ROOM/$no" '' | Out-Null; $script:SENT.Remove($no) } catch { Log "⚠ 올린 기록 정리 실패: $(ErrTxt $_)" }
    }
  }
}

# ---------- 하루 1번 보관소 백업 (30일 보관) ----------
function Daily-Backup {
  $z = Join-Path $BKD ('lab-' + (Get-Date -Format 'yyyy-MM-dd') + '.zip')
  if (Test-Path $z) { return }
  try {
    $fs = @(Get-ChildItem $DATA -Filter '*.json')
    $cs = @(Get-ChildItem $CKD -Directory -ErrorAction SilentlyContinue)
    $hs = @(Get-ChildItem $SHD -Filter '*.jsonl' -ErrorAction SilentlyContinue)
    $rs = @(Get-ChildItem $RXHD -Filter '*.jsonl' -ErrorAction SilentlyContinue)
    $ms = @(Get-ChildItem $CHD -Filter '*.jsonl' -ErrorAction SilentlyContinue)
    $vs = @(Get-ChildItem $IVD -Filter '*.jsonl' -ErrorAction SilentlyContinue)
    $es = @(Get-ChildItem $FED -Filter '*.jsonl' -ErrorAction SilentlyContinue)
    if ($fs.Count -eq 0 -and $es.Count -eq 0 -and $cs.Count -eq 0 -and $rs.Count -eq 0 -and $hs.Count -eq 0 -and $ms.Count -eq 0 -and $vs.Count -eq 0) { return }
    $src = @(); if ($fs.Count) { $src += (Join-Path $DATA '*.json') }; if ($cs.Count) { $src += $CKD }; if ($rs.Count) { $src += $RXHD }; if ($hs.Count) { $src += $SHD }; if ($ms.Count) { $src += $CHD }; if ($vs.Count) { $src += $IVD }; if ($es.Count) { $src += $FED }
    Compress-Archive -Path $src -DestinationPath $z -Force
    Get-ChildItem $BKD -Filter 'lab-*.zip' | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-30) } | Remove-Item -Force -ErrorAction SilentlyContinue
    Log "💾 보관소 백업 · $z (혈액 $($fs.Count) 마리 · 검진 $($cs.Count) 마리 · 약 처방 $($rs.Count) 마리 · 주사 $($hs.Count) 마리 · 만성 관리 $($ms.Count) 마리 · 인투벳 엑셀 $($vs.Count) 개)"
  } catch { Log "⚠ 보관소 백업 실패: $($_.Exception.Message)" }
}

# ---------- 시작: 기기 승인 ----------
Log "검사 기록 보관소 시작 · 혈액 $DATA · 검진 $CKD"
$okAuth = $false
while (-not $okAuth) { try { Get-Tok | Out-Null; $okAuth = $true } catch { Log "로그인 실패 · 30초 뒤 다시: $(ErrTxt $_)"; Start-Sleep -Seconds 30 } }
$uid = $script:A.uid
$code = $uid.Substring([Math]::Max(0, $uid.Length - 6)).ToUpper()
try {
  $curNm = "$(Get-J "devices/$uid/name")".Trim()
  if (-not $curNm) { Send-J 'Put' "devices/$uid/name" ($JS.Serialize($NAME)) | Out-Null } else { $NAME = $curNm }
  Send-J 'Put' "devices/$uid/t" ("$(NowMs)") | Out-Null
} catch { Log "기기 등록 실패: $(ErrTxt $_)" }
while ($true) {
  $ok = $false
  try { $ok = ((Get-J "devices/$uid/ok") -eq $true) } catch {}
  if ($ok) { break }
  Log "승인 대기 중 · 케어 노트 🔐 기기 관리에서 '$NAME' (코드 $code) 를 승인해 주세요"
  Start-Sleep -Seconds 10
}
Log "승인됨 (코드 $code)"
# 예전에 올린 기록만 지움 · 사진 올린 칸(dpu)은 아직 안 가져간 사진이 있을 수 있어 남겨 둠 (다시 시작하는 순간 올린 사진이 사라지지 않게)
try {
  $lx = Get-J "labx/$ROOM" 'shallow=true'
  if ($lx -is [System.Collections.IDictionary]) { foreach ($lk in @($lx.Keys)) { if ("$lk" -ne 'dpu' -and "$lk" -ne 'vhsu' -and "$lk" -ne 'rxtu') { Send-J 'Delete' "labx/$ROOM/$lk" '' | Out-Null } } }
} catch { Log "ℹ 예전에 올린 기록 정리 실패(규칙 확인 필요할 수 있음): $(ErrTxt $_)" }
try { Backfill } catch { Log "⚠ 지난 기록 채우기 실패: $($_.Exception.Message)" }
try { Migrate-Ckh } catch { Log "⚠ 옛 검진 요약 옮기기 실패: $(ErrTxt $_)" }
try { Sh-First } catch { Log "⚠ 지난 주사 채우기 실패: $($_.Exception.Message)" }
Clean-Photos; Clean-Rxt; Check-Watch
Log "📚 학습 자료 폴더: $RTD · 보관 $(if ($RT_DAYS -gt 0) { "$RT_DAYS일" } else { '안 지움' })"

# ---------- 반복 ----------
$lastPh = [datetime]::MinValue; $lastVh = [datetime]::MinValue; $lastRt = [datetime]::MinValue; $lastEv = $null; $lastFull = [datetime]::MinValue; $lastEvChk = [datetime]::MinValue; $lastHr = Get-Date; $pendAt = $null
try { Merge-Labv (Get-J "rooms/$ROOM/labv") '시작' | Out-Null; $lastFull = Get-Date } catch { Log "⚠ 수치 받기 실패: $(ErrTxt $_)" }
Log "✔ 준비 완료 · 결과가 들어오면 자동으로 보관하고, 케어 노트 요청을 기다려요"
while ($true) {
  # 요청(받기)은 2초마다, 사진 올린 칸은 4초마다 확인 (빈 칸이면 응답이 몇 글자라 트래픽은 거의 안 늘어요)
  if (((Get-Date) - $lastPh).TotalSeconds -ge 4) { $lastPh = Get-Date; try { Handle-Photos } catch { Log "⚠ 사진 확인 실패: $(ErrTxt $_)" } }
  if (((Get-Date) - $lastVh).TotalSeconds -ge 4) { $lastVh = Get-Date; try { Handle-Vhs } catch { Log "⚠ 측정 자료 확인 실패: $(ErrTxt $_)" } }
  if (((Get-Date) - $lastRt).TotalSeconds -ge 10) { $lastRt = Get-Date; try { Handle-Rxt } catch { Log "⚠ 학습 자료 확인 실패: $(ErrTxt $_)" } }
  try { Handle-Requests } catch { Log "⚠ 요청 확인 실패: $(ErrTxt $_)" }
  if (((Get-Date) - $lastEvChk).TotalSeconds -ge 30) {
    $lastEvChk = Get-Date
    try { Handle-Discharges } catch { Log "⚠ 퇴원 기록 확인 실패: $(ErrTxt $_)" }
    try { Handle-TrashQ } catch { Log "⚠ 휴지통 확인 실패: $(ErrTxt $_)" }
    try { Handle-Checkups } catch { Log "⚠ 검진 기록 확인 실패: $(ErrTxt $_)" }
    try { Sh-Snap } catch { Log "⚠ 주사 이력 확인 실패: $($_.Exception.Message)" }
    try {
      $ev = Get-J "rooms/$ROOM/lis/ev/t"
      # 결과가 막 들어오면 LIS 프로그램이 수치를 올리기까지 조금 걸려서 30초 뒤에 받음 (그동안 요청 처리는 계속)
      if ($null -ne $ev -and "$ev" -ne "$lastEv") { if ($null -ne $lastEv -and $null -eq $pendAt) { $pendAt = (Get-Date).AddSeconds(30) }; $lastEv = $ev }
      $due = (((Get-Date) - $lastFull).TotalMinutes -ge 30) -or ($null -ne $pendAt -and (Get-Date) -ge $pendAt)
      if ($due) { Merge-Labv (Get-J "rooms/$ROOM/labv") '케어 노트' | Out-Null; $lastFull = Get-Date; $pendAt = $null }
    } catch { Log "⚠ 수치 확인 실패: $(ErrTxt $_)" }
  }
  if (((Get-Date) - $lastHr).TotalMinutes -ge 60) { $lastHr = Get-Date; Clean-Sent; Clean-Discharges; Clean-Trash; Clean-Photos; Clean-Rxt; Check-Watch; Daily-Backup; try { Migrate-Ckh } catch { Log "⚠ 옛 검진 요약 옮기기 실패: $(ErrTxt $_)" }; try { Migrate-Trash } catch { Log "⚠ 휴지통 옮기기 실패: $(ErrTxt $_)" }; Try-Update }
  Start-Sleep -Seconds 2
}
