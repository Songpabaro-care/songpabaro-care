# [SB-RECV] 송파바로 서버 PC 직접 받기 문 (/ping 연결 시험 · /photo 환축 사진 받기 · /video 환축 동영상 받기 · /rx 처방전 받기 · /chr 만성 관리 기록 · /iv 인투벳 엑셀 · /lob 로비 접수·문진)
# 폰이 Firebase를 거치지 않고 병원 안에서 서버 PC로 바로 보내는 길의 문이에요. sb-lab.ps1 과 따로 돌아요(한쪽이 멈춰도 서로 영향 없음).
# 설정 파일 %APPDATA%\songpabaro-lab\recv.txt (없으면 기본값): prefix=https://+:8443/  origin=https://songpabaro-care.github.io
param([string]$Prefix = '', [string]$Origin = '', [string]$RxKey = '', [string]$StkDb = '', [string]$StkAuth = '', [int]$MaxSec = 0, [switch]$NoUpdate, [string]$TestHome = '', [switch]$TestAuth)
$ErrorActionPreference = 'Continue'
try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12 } catch {}
$DBU = 'https://songpabaro-default-rtdb.asia-southeast1.firebasedatabase.app'
$HOME_DIR = if ($TestHome) { $TestHome } else { 'C:\songpabaro-lab' }
$PHD = Join-Path $HOME_DIR 'photo'
$PH_SHARE = '\\192.168.0.200\Public\환축사진'; $PH_ARCH = 'X:\환축사진백업'   # sb-lab.ps1 과 같은 값(둘 다 같이 바꿔야 해요)
if ($TestHome) { $PH_SHARE = ''; $PH_ARCH = Join-Path $TestHome 'arch' }
$VER = '2027-01-02-a'
$SELF = $MyInvocation.MyCommand.Path
$DIR = if ($env:APPDATA) { Join-Path $env:APPDATA 'songpabaro-lab' } else { Join-Path $HOME '.songpabaro-lab' }
New-Item -ItemType Directory -Force -Path $DIR | Out-Null
$LOGF = Join-Path $DIR 'recv-log.txt'
$UPURL = 'https://songpabaro-care.github.io/songpabaro-care/lab/sb-recv.ps1'
function Log([string]$m) { $l = "$(Get-Date -Format 'MM-dd HH:mm:ss')  $m"; Write-Host $l; try { Add-Content -Path $LOGF -Value $l -Encoding UTF8 } catch {} }
try { if ((Test-Path $LOGF) -and (Get-Item $LOGF).Length -gt 1MB) { Move-Item $LOGF (Join-Path $DIR 'recv-log.old.txt') -Force } } catch {}

# 설정: 매개변수 > recv.txt > 기본값
$cfg = @{ prefix = 'https://+:8443/'; origin = 'https://songpabaro-care.github.io'; rxkey = '' }
try { $cf = Join-Path $DIR 'recv.txt'; if (Test-Path $cf) { foreach ($ln in ([IO.File]::ReadAllText($cf, [Text.Encoding]::UTF8) -split "`r?`n")) { if ($ln -match '^\s*(prefix|origin|rxkey)\s*=\s*(\S+)\s*$') { $cfg[$Matches[1]] = $Matches[2] } } } } catch {}
if ($Prefix) { $cfg.prefix = $Prefix }; if ($Origin) { $cfg.origin = $Origin }; if ($RxKey) { $cfg.rxkey = $RxKey }
if (-not $cfg.prefix.EndsWith('/')) { $cfg.prefix += '/' }

# 사진 폴더·백업 폴더 변경 파일(sb-lab.ps1 과 같은 파일)
try { $x = Join-Path $env:APPDATA 'songpabaro-lab\photo-dir.txt'; if (-not $TestHome -and (Test-Path $x)) { $l = ([IO.File]::ReadAllText($x, [Text.Encoding]::UTF8) -split "`r?`n" | Where-Object { $_.Trim() } | Select-Object -First 1); if ($l) { $PHD = $l.Trim() } } } catch {}
try { $x = Join-Path $env:APPDATA 'songpabaro-lab\photo-arch.txt'; if (-not $TestHome -and (Test-Path $x)) { $l = ([IO.File]::ReadAllText($x, [Text.Encoding]::UTF8) -split "`r?`n" | Select-Object -First 1); if ($l -ne $null) { $PH_ARCH = $l.Trim() } } } catch {}

# 한 번만 실행
$script:MTX = New-Object System.Threading.Mutex($false, 'Global\SongpaBaroRECV')
$got = $false
try { $got = $script:MTX.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $got = $true }
if (-not $got) { Write-Host '이미 실행 중이에요.'; exit }

function Restart-Self {
  try { $script:MTX.ReleaseMutex() } catch {}
  try { Start-Process powershell -ArgumentList @('-WindowStyle', 'Hidden', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ('"' + $SELF + '"')) } catch {}
  exit
}
# 자동 업데이트 (sb-lab.ps1 과 같은 방식 · 문법 오류면 건너뜀)
function Try-Update([switch]$Live) {
  try {
    $tmp = Join-Path ([IO.Path]::GetTempPath()) 'sb-recv.new.ps1'
    Invoke-WebRequest -UseBasicParsing -Uri ($UPURL + '?v=' + [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()) -OutFile $tmp -TimeoutSec 30
    if ((Get-Item $tmp).Length -lt 1500) { return }
    if ([IO.File]::ReadAllText($tmp, [Text.Encoding]::UTF8) -notmatch '\[SB-RECV\]') { return }
    if ((Get-FileHash $tmp -Algorithm SHA256).Hash -eq (Get-FileHash $SELF -Algorithm SHA256).Hash) { return }
    $perr = $null; $ptok = $null
    [void][System.Management.Automation.Language.Parser]::ParseFile($tmp, [ref]$ptok, [ref]$perr)
    if ($perr -and $perr.Count -gt 0) { Log "⚠ 새 버전에 문법 오류가 있어 업데이트를 건너뛰어요: $($perr[0].Message)"; return }
    if ($Live) { if (-not (Rx-Keep)) { Log '⚠ 대기 처방을 옮겨 적지 못해 새 버전은 다음에 받아요'; return } }
    Copy-Item $tmp $SELF -Force; Log '새 버전을 받았어요 · 다시 시작합니다'; Restart-Self
  } catch { Log "업데이트 확인 실패: $($_.Exception.Message)"; if ($Live -and (Test-Path $RXKP)) { Remove-Item $RXKP -Force -ErrorAction SilentlyContinue } }
}
if (-not $NoUpdate) { Try-Update }

# 응답 만들기: 허용한 출처(origin)에서 온 요청에만 CORS 허용 · 공인 주소 페이지 → 사설 주소 요청 허가 헤더(Private Network Access) 포함
function Send-Resp($ctx, [int]$code, [string]$body) {
  $r = $ctx.Response
  try {
    $o = $ctx.Request.Headers['Origin']
    if ($o -and $o -eq $cfg.origin) {
      $r.Headers['Access-Control-Allow-Origin'] = $o
      $r.Headers['Vary'] = 'Origin'
      $r.Headers['Access-Control-Allow-Private-Network'] = 'true'
      $r.Headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, OPTIONS'
      $r.Headers['Access-Control-Allow-Headers'] = 'Content-Type, X-SB-Token, X-SB-Meta, X-SB-Ext, X-SB-Key'
      $r.Headers['Access-Control-Max-Age'] = '600'
    }
    $r.Headers['Cache-Control'] = 'no-store'
    $b = [Text.Encoding]::UTF8.GetBytes($body)
    $r.StatusCode = $code; $r.ContentType = 'application/json; charset=utf-8'; $r.ContentLength64 = $b.Length
    if ($b.Length -gt 0) { $r.OutputStream.Write($b, 0, $b.Length) }
  } catch { Log "응답 실패: $($_.Exception.Message)" }
  try { $r.OutputStream.Close() } catch {}
  try { $r.Close() } catch {}
}

# ---------- 환축 사진 받기 (/photo) ----------
function SafeId([string]$v) { return ($v -replace '[^\w-]', '') }
function PhName([string]$v) { $t = ("$v" -replace '[\\/:*?"<>|_\s\.]', ''); if ($t.Length -gt 20) { $t = $t.Substring(0, 20) }; return $t }
# ---------- 큰 것 받기: 사진·동영상이 천천히 들어오는 동안에도 처방·접수 같은 다른 요청을 받아요 (1/2, 예전엔 동영상 하나를 다 받을 때까지 모두 기다렸음) ----------
#  받는 일은 Windows 에 맡겨 두고(CopyToAsync) 큰 고리가 다 받은 것만 마무리해요(Rv-Tick). 60초 동안 한 글자도 안 들어오거나 10분이 넘으면 끊어요
$script:RV = New-Object System.Collections.ArrayList   # 받는 중: @{ kind; ctx; task; out; len; m; x; tmp; t0; pos; at; cut }
$RVIDLE = 60; if ($TestHome) { $RVIDLE = 3 }
function Rv-Start([string]$kind, $ctx, $out, $m, [string]$x, [string]$tmp) {
  $e = @{ kind = $kind; ctx = $ctx; out = $out; len = $ctx.Request.ContentLength64; m = $m; x = $x; tmp = $tmp; t0 = (Get-Date); pos = [int64]0; at = (Get-Date); cut = $false }
  try { $e.task = $ctx.Request.InputStream.CopyToAsync($out) } catch { $out.Dispose(); if ($tmp) { Remove-Item $tmp -Force -ErrorAction SilentlyContinue }; throw }
  [void]$script:RV.Add($e)
}
function Rv-Tick {
  foreach ($e in @($script:RV.ToArray())) {
    if (-not $e.task.IsCompleted) {
      $p = $e.pos; try { $p = $e.out.Position } catch {}
      if ($p -ne $e.pos) { $e.pos = $p; $e.at = (Get-Date) }
      if (-not $e.cut -and (((Get-Date) - $e.at).TotalSeconds -gt $RVIDLE -or ((Get-Date) - $e.t0).TotalMinutes -gt 10)) { $e.cut = $true; Log '⚠ 보내던 기기가 멈춰서 받기를 끊었어요'; try { $e.ctx.Response.Abort() } catch {} }
      continue
    }
    [void]$script:RV.Remove($e)
    try {
      $n = [int64]0; $b = $null; if ($e.kind -eq 'video') { $n = $e.out.Length } else { $b = $e.out.ToArray(); $n = $b.Length }
      $e.out.Dispose()
      if ($e.cut) { continue }
      if ("$($e.task.Status)" -ne 'RanToCompletion' -or $n -ne $e.len) { Log "⚠ 받다가 끊겼어요 ($([int]($n / 1024))KB / $([int]($e.len / 1024))KB)"; try { $e.ctx.Response.Abort() } catch {}; continue }
      if ($e.kind -eq 'photo') { Photo-Fin $e.ctx $b $e.m } elseif ($e.kind -eq 'rxpic') { RxPic-Fin $e.ctx $b $e.m $e.x } else { Video-Fin $e.ctx $e.tmp $e.m $e.x }
    } catch { Log "⚠ 받은 것 마무리 실패: $($_.Exception.Message)"; try { $e.ctx.Response.Abort() } catch {} }
    finally { if ($e.tmp) { Remove-Item $e.tmp -Force -ErrorAction SilentlyContinue } }
  }
}
# 백업(X:)·공용 폴더 복사는 따로 한 줄로 서서 해요: 그 드라이브가 느리거나 꺼져 있어도 다른 요청이 안 기다리게. 사진은 이미 서버 PC에 저장된 뒤예요(백업이 빠진 것은 sb-lab.ps1 이 지우기 전에 다시 복사)
$script:BKQ = New-Object System.Collections.ArrayList; $script:BKPS = $null; $script:BKJ = $null; $script:BKN = ''; $script:BKT = Get-Date
function Bk-Add([string]$f, [string]$d, [string]$n, [string]$w) { [void]$script:BKQ.Add(@{ f = $f; d = $d; n = $n; w = $w }) }
function Bk-Tick {
  if ($script:BKPS) {
    if (-not $script:BKJ.IsCompleted) { return }
    $r = ''; try { $r = "$($script:BKPS.EndInvoke($script:BKJ))".Trim() } catch { $r = $_.Exception.Message }
    if ($r) { Log "⚠ $($script:BKN) 실패: $r" }
    try { $script:BKPS.Dispose() } catch {}; $script:BKPS = $null
  }
  if ($script:BKQ.Count -eq 0) { return }
  $j = $script:BKQ[0]; $script:BKQ.RemoveAt(0); $script:BKN = $j.w; $script:BKT = Get-Date
  $script:BKPS = [PowerShell]::Create()
  [void]$script:BKPS.AddScript('param($f, $d, $n) $ErrorActionPreference = "Stop"; try { if (-not (Test-Path -LiteralPath $d)) { [void](New-Item -ItemType Directory -Force -Path $d) }; Copy-Item -LiteralPath $f -Destination (Join-Path $d $n) -Force } catch { $_.Exception.Message }').AddArgument($j.f).AddArgument($j.d).AddArgument($j.n)
  $script:BKJ = $script:BKPS.BeginInvoke()
}
# 받는 중이거나 복사 중이면 다시 켜기를 미뤄요(복사가 30분 넘게 멈춰 있으면 그냥 다시 켜요)
function Is-Busy { $n = 0; foreach ($e in $script:RV.ToArray()) { if (-not $e.cut) { $n++ } }; return ($n -gt 0 -or (($script:BKPS -or $script:BKQ.Count -gt 0) -and ((Get-Date) - $script:BKT).TotalMinutes -lt 30)) }
$script:OKTOK = @{}
# 보낸 기기가 승인된 기기인지: 폰이 보낸 로그인 토큰으로 Firebase 의 devices/<uid> 를 읽어 ok 인지 확인 (토큰이 가짜면 Firebase 가 거절) · 5분 기억
function Dev-Ok([string]$tok) {
  if (-not $tok -or $tok.Length -lt 100) { return $false }
  try {
    $pl = $tok.Split('.')[1].Replace('-', '+').Replace('_', '/'); while ($pl.Length % 4) { $pl += '=' }
    $uid = ([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($pl)) | ConvertFrom-Json).user_id
    if (-not $uid -or $uid -notmatch '^[\w-]{10,60}$') { return $false }
    $k = $uid + ':' + $tok.Substring($tok.Length - 12)
    if ($script:OKTOK.ContainsKey($k) -and $script:OKTOK[$k] -gt (Get-Date)) { return $true }
    if ($TestAuth) { $d = [pscustomobject]@{ ok = ($tok.EndsWith('TESTOK')) } }
    else { $d = Invoke-RestMethod -Uri ($DBU + '/devices/' + $uid + '.json?auth=' + [uri]::EscapeDataString($tok)) -TimeoutSec 10 }
    if ($d -and $d.ok -eq $true) { $script:OKTOK[$k] = (Get-Date).AddMinutes(5); return $true }
  } catch {}
  return $false
}
function Save-Photo([byte[]]$b, $m) {
  $no = ("$($m.no)" -replace '\D', '').TrimStart('0'); $id = SafeId "$($m.id)"
  if (-not $no -or -not $id) { throw '번호·ID 가 없어요' }
  $nm = PhName "$($m.nm)"; $dn = if ($nm) { $nm + '_' + $no } else { $no }
  $old = @(Get-ChildItem $PHD -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -eq $no -or $_.Name -match ('_' + [regex]::Escape($no) + '$') } | Select-Object -First 1)
  $d = if ($old.Count -gt 0 -and $old[0].Name -eq $dn) { $old[0].FullName } else { Join-Path $PHD $dn }
  New-Item -ItemType Directory -Force -Path $d | Out-Null
  $tt = Get-Date; try { $tms = [int64]$m.t; if ($tms -gt 1000000000000) { $tt = [DateTimeOffset]::FromUnixTimeMilliseconds($tms).LocalDateTime } } catch {}
  $sq = 0; try { $sq = [int]$m.s } catch {}
  $f = Join-Path $d ($tt.ToString('yyyyMMdd_HHmmss') + '_' + $sq.ToString('00') + '_' + $id + '.jpg'); $tmp = "$f.tmp"
  [IO.File]::WriteAllBytes($tmp, $b); Move-Item -Path $tmp -Destination $f -Force
  if ($PH_ARCH) { Bk-Add $f "$($PH_ARCH.TrimEnd('\'))\$($tt.ToString('yyyyMMdd'))" ($dn + '_' + (Split-Path $f -Leaf)) "사진 백업 복사" }
  if ($PH_SHARE) { Bk-Add $f $PH_SHARE ($dn + '_' + $tt.ToString('yyyyMMdd_HHmmss') + '_' + $sq.ToString('00') + '_' + $id + '.jpg') '공용 폴더에 사진 복사' }
  Log "📷 #$no 사진 보관 ($([int]($b.Length / 1024))KB · 직접)"
}
function Handle-Photo($ctx) {
  $req = $ctx.Request
  if (-not (Dev-Ok ($req.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  if ($req.ContentLength64 -le 0 -or $req.ContentLength64 -gt 6000000) { Send-Resp $ctx 413 '{"ok":0,"err":"size"}'; return }
  $m = $null; try { $m = [uri]::UnescapeDataString($req.Headers['X-SB-Meta']) | ConvertFrom-Json } catch {}
  if (-not $m) { Send-Resp $ctx 400 '{"ok":0,"err":"meta"}'; return }
  Rv-Start 'photo' $ctx (New-Object IO.MemoryStream) $m '' ''
}
function Photo-Fin($ctx, [byte[]]$b, $m) {
  if ($b.Length -lt 4 -or $b[0] -ne 0xFF -or $b[1] -ne 0xD8) { Send-Resp $ctx 415 '{"ok":0,"err":"jpeg"}'; return }
  try { Save-Photo $b $m } catch { Log "⚠ 사진 보관 실패: $($_.Exception.Message)"; Send-Resp $ctx 500 '{"ok":0,"err":"save"}'; return }
  Send-Resp $ctx 200 '{"ok":1}'
}
# ---------- 처방 확인 사진 받기 (/rxpic) · 처방 화면에서 [다 지었어요] 때 주문서+알약 사진을 합친 JPEG 한 장 · 승인된 기기만 ----------
# 저장: <홈>\처방확인\<번호>_<동물이름>\<번호>_<동물이름>_<지은사람>_<날짜시간>.jpg · 60일 지나면 하루 한 번 정리 · (보호자 이름은 사진에도 안 들어가요)
$RXP_DIR = Join-Path $HOME_DIR '처방확인'; $RXP_DAYS = 60; $script:RXP_CLEAN = [datetime]::MinValue
function RxPic-Clean {
  if ((Get-Date) -lt $script:RXP_CLEAN.AddHours(24)) { return }
  $script:RXP_CLEAN = Get-Date; $lim = (Get-Date).AddDays(-$RXP_DAYS); $n = 0
  try {
    foreach ($f in @(Get-ChildItem $RXP_DIR -Recurse -File -Filter *.jpg -ErrorAction SilentlyContinue)) { if ($f.LastWriteTime -lt $lim) { Remove-Item $f.FullName -Force -ErrorAction SilentlyContinue; $n++ } }
    foreach ($d in @(Get-ChildItem $RXP_DIR -Directory -ErrorAction SilentlyContinue)) { if (-not (Get-ChildItem $d.FullName -Force -ErrorAction SilentlyContinue)) { Remove-Item $d.FullName -Force -ErrorAction SilentlyContinue } }
  } catch {}
  if ($n -gt 0) { Log "🧹 처방 확인 사진 $($n)장 정리 ($($RXP_DAYS)일 지남)" }
}
function Handle-RxPic($ctx) {
  $req = $ctx.Request
  if (-not (Dev-Ok ($req.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  if ($req.ContentLength64 -le 0 -or $req.ContentLength64 -gt 3000000) { Send-Resp $ctx 413 '{"ok":0,"err":"size"}'; return }
  $m = $null; try { $m = [uri]::UnescapeDataString($req.Headers['X-SB-Meta']) | ConvertFrom-Json } catch {}
  $no = ''; if ($m) { $no = ("$($m.no)" -replace '\D', '').TrimStart('0') }
  if (-not $m -or -not $no) { Send-Resp $ctx 400 '{"ok":0,"err":"meta"}'; return }
  Rv-Start 'rxpic' $ctx (New-Object IO.MemoryStream) $m $no ''
}
function RxPic-Fin($ctx, [byte[]]$b, $m, [string]$no) {
  if ($b.Length -lt 4 -or $b[0] -ne 0xFF -or $b[1] -ne 0xD8) { Send-Resp $ctx 415 '{"ok":0,"err":"jpeg"}'; return }
  try {
    $nm = PhName "$($m.nm)"; $by = PhName "$($m.by)"; if (-not $nm) { $nm = '이름없음' }; if (-not $by) { $by = '미상' }
    $base = $no + '_' + $nm
    $d = Join-Path $RXP_DIR $base; New-Item -ItemType Directory -Force -Path $d | Out-Null
    $tt = Get-Date; try { $tms = [int64]$m.t; if ($tms -gt 1000000000000) { $tt = [DateTimeOffset]::FromUnixTimeMilliseconds($tms).LocalDateTime } } catch {}
    $f = Join-Path $d ($base + '_' + $by + '_' + $tt.ToString('yyyyMMdd_HHmmss') + '.jpg'); $tmp = "$f.tmp"
    [IO.File]::WriteAllBytes($tmp, $b); Move-Item -Path $tmp -Destination $f -Force
    Log "🧾 #$no 처방 확인 사진 보관 ($([int]($b.Length / 1024))KB · $by)"
    RxPic-Clean
  } catch { Log "⚠ 처방 확인 사진 보관 실패: $($_.Exception.Message)"; Send-Resp $ctx 500 '{"ok":0,"err":"save"}'; return }
  Send-Resp $ctx 200 '{"ok":1}'
}
# ---------- 환축 동영상 받기 (/video) · 폰이 병원 안에서 서버 PC로 바로 보낸 것만 (최대 150MB · mp4/webm) · 사진과 같은 폴더·공용 폴더·X: 백업 · 24시간 뒤 정리는 sb-lab.ps1 ----------
function Save-Video([string]$tmp, $m, [string]$ext) {
  $no = ("$($m.no)" -replace '\D', '').TrimStart('0'); $id = SafeId "$($m.id)"
  if (-not $no -or -not $id) { throw '번호·ID 가 없어요' }
  $nm = PhName "$($m.nm)"; $dn = if ($nm) { $nm + '_' + $no } else { $no }
  $old = @(Get-ChildItem $PHD -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -eq $no -or $_.Name -match ('_' + [regex]::Escape($no) + '$') } | Select-Object -First 1)
  $d = if ($old.Count -gt 0 -and $old[0].Name -eq $dn) { $old[0].FullName } else { Join-Path $PHD $dn }
  New-Item -ItemType Directory -Force -Path $d | Out-Null
  $tt = Get-Date; try { $tms = [int64]$m.t; if ($tms -gt 1000000000000) { $tt = [DateTimeOffset]::FromUnixTimeMilliseconds($tms).LocalDateTime } } catch {}
  $sq = 0; try { $sq = [int]$m.s } catch {}
  $f = Join-Path $d ($tt.ToString('yyyyMMdd_HHmmss') + '_' + $sq.ToString('00') + '_' + $id + '.' + $ext)
  Move-Item -Path $tmp -Destination $f -Force
  if ($PH_ARCH) { Bk-Add $f "$($PH_ARCH.TrimEnd('\'))\$($tt.ToString('yyyyMMdd'))" ($dn + '_' + (Split-Path $f -Leaf)) '동영상 백업 복사' }
  if ($PH_SHARE) { Bk-Add $f $PH_SHARE ($dn + '_' + $tt.ToString('yyyyMMdd_HHmmss') + '_' + $sq.ToString('00') + '_' + $id + '.' + $ext) '공용 폴더에 동영상 복사' }
  Log "🎥 #$no 동영상 보관 ($([int]((Get-Item $f).Length / 1MB))MB · 직접)"
}
function Handle-Video($ctx) {
  $req = $ctx.Request
  if (-not (Dev-Ok ($req.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  $len = $req.ContentLength64
  if ($len -le 0 -or $len -gt 157286400) { Send-Resp $ctx 413 '{"ok":0,"err":"size"}'; return }
  $ext = ("$($req.Headers['X-SB-Ext'])").ToLower()
  if ($ext -ne 'mp4' -and $ext -ne 'webm') { Send-Resp $ctx 415 '{"ok":0,"err":"type"}'; return }
  $m = $null; try { $m = [uri]::UnescapeDataString($req.Headers['X-SB-Meta']) | ConvertFrom-Json } catch {}
  if (-not $m) { Send-Resp $ctx 400 '{"ok":0,"err":"meta"}'; return }
  New-Item -ItemType Directory -Force -Path $PHD | Out-Null
  $tmp = Join-Path $PHD ('vid_' + [guid]::NewGuid().ToString('N') + '.tmp')
  Rv-Start 'video' $ctx ([IO.File]::Create($tmp)) $m $ext $tmp
}
function Video-Fin($ctx, [string]$tmp, $m, [string]$ext) {
  try {
    $h = New-Object byte[] 12; $rs = [IO.File]::OpenRead($tmp); try { [void]$rs.Read($h, 0, 12) } finally { $rs.Close() }
    $isMp4 = ($h[4] -eq 0x66 -and $h[5] -eq 0x74 -and $h[6] -eq 0x79 -and $h[7] -eq 0x70)   # 'ftyp'
    $isWebm = ($h[0] -eq 0x1A -and $h[1] -eq 0x45 -and $h[2] -eq 0xDF -and $h[3] -eq 0xA3)
    if (($ext -eq 'mp4' -and -not $isMp4) -or ($ext -eq 'webm' -and -not $isWebm)) { Remove-Item $tmp -Force -ErrorAction SilentlyContinue; Send-Resp $ctx 415 '{"ok":0,"err":"format"}'; return }
    Save-Video $tmp $m $ext
  } catch { Log "⚠ 동영상 보관 실패: $($_.Exception.Message)"; try { Remove-Item $tmp -Force -ErrorAction SilentlyContinue } catch {}; Send-Resp $ctx 500 '{"ok":0,"err":"save"}'; return }
  Send-Resp $ctx 200 '{"ok":1}'
}
# ---------- 처방전 받기 (/rx) · 진료실 PC의 처방 읽기 프로그램(rx/sb-rx.ps1)이 보낸 처방을 모아 두고, 승인된 기기(처방 화면)가 가져가요 ----------
# 병원 안에서만 오가요(Firebase 안 거침). 화면에 보여 줄 처방(이름 포함)은 메모리에만 둬요 · 새 버전으로 스스로 다시 켤 때만 파일(rx-keep.txt)에 잠깐 옮겨 적고 켜지자마자 읽고 지워요 · PC를 껐다 켜면 비어요 · 24시간 지나면 자동으로 지워요.
# 📒 약 처방 이력은 따로 계속 남겨요(rx-history\번호.jsonl · 동물 이름·보호자 이름 없음 · 2026-12-28 코드맨 결정). 아래 Rx-Hist 참고.
# 보내는 쪽 비밀글자: recv.txt 의 rxkey=글자 (읽기 프로그램 send.txt 의 key= 와 같아야 해요). 비워 두면 /rx 는 아무도 못 보내요.
$script:RXST = @{}                                       # 지금 짓는 중인 처방: k(처방 묶음 id:번호) → @{ by; at; nm; no }  (메모리만)
$script:RXDONE = New-Object System.Collections.ArrayList   # 다 지은 알림(접수 데스크용): @{ at; k; nm; no; by }  (2시간만 · 메모리만)
$script:RXQ = New-Object System.Collections.ArrayList   # 항목: @{ q = 번호; at = 받은 시각; raw = 처방 JSON 한 줄 }
$script:RXSEQ = 0
$script:RXHB = $null   # 진료실 읽기 프로그램의 마지막 "살아 있어요" 신호: @{ at = 시각; st = ok|noport }
function Rx-Clean { foreach ($k in @($script:RXST.Keys)) { if ($script:RXST[$k].at -lt (Get-Date).AddHours(-24)) { $script:RXST.Remove($k) } }; foreach ($e in @($script:RXDONE.ToArray())) { if ($e.at -lt (Get-Date).AddHours(-2)) { [void]$script:RXDONE.Remove($e) } }; $lim = (Get-Date).AddHours(-24); foreach ($e in @($script:RXQ.ToArray())) { if ($e.at -lt $lim) { [void]$script:RXQ.Remove($e) } } }
# 새 버전으로 다시 켜도 대기 처방·짓는 중·다 지은 알림이 남게 (1/2, 예전엔 모두 사라졌음): 끄기 바로 전에 적고, 새로 켜지면 읽고 바로 지워요
$RXKP = Join-Path $DIR 'rx-keep.txt'; if ($TestHome) { $RXKP = Join-Path $TestHome 'rx-keep.txt' }
function Rx-Ms($d) { return ([DateTimeOffset]$d).ToUnixTimeMilliseconds() }
function Rx-Keep {
  try {
    Rx-Clean; $l = New-Object System.Collections.ArrayList; $hb = "-`t-"; if ($script:RXHB) { $hb = "$(Rx-Ms $script:RXHB.at)`t$($script:RXHB.st)" }
    [void]$l.Add("S`t$($script:RXSEQ)`t$hb")
    foreach ($e in $script:RXQ.ToArray()) { [void]$l.Add("Q`t$($e.q)`t$(Rx-Ms $e.at)`t$($e.raw)") }
    foreach ($k in @($script:RXST.Keys)) { $v = $script:RXST[$k]; [void]$l.Add("T`t$k`t$(Rx-Ms $v.at)`t$($v.by)`t$($v.nm)`t$($v.no)") }
    foreach ($e in $script:RXDONE.ToArray()) { [void]$l.Add("D`t$($e.k)`t$(Rx-Ms $e.at)`t$($e.by)`t$($e.nm)`t$($e.no)") }
    [IO.File]::WriteAllText($RXKP, ($l -join "`n"), (New-Object Text.UTF8Encoding($false))); return $true
  } catch { Log "⚠ 대기 처방 옮겨 적기 실패: $($_.Exception.Message)"; return $false }
}
function Rx-Back {
  if (-not (Test-Path $RXKP)) { return }
  try {
    foreach ($ln in ([IO.File]::ReadAllText($RXKP, [Text.Encoding]::UTF8) -split "`n")) {
      try {
        $c = $ln -split "`t", 4; if ($c.Count -lt 3) { continue }
        if ($c[0] -eq 'S') { $script:RXSEQ = [int]$c[1]; if ($c.Count -eq 4 -and $c[2] -match '^\d+$') { $script:RXHB = @{ at = [DateTimeOffset]::FromUnixTimeMilliseconds([int64]$c[2]).LocalDateTime; st = $c[3] } }; continue }
        $at = [DateTimeOffset]::FromUnixTimeMilliseconds([int64]$c[2]).LocalDateTime
        if ($c[0] -eq 'Q') { [void]$script:RXQ.Add(@{ q = [int]$c[1]; at = $at; raw = $c[3] }); continue }
        $w = $c[3] -split "`t"; if ($w.Count -lt 3) { continue }
        if ($c[0] -eq 'T') { $script:RXST[$c[1]] = @{ by = $w[0]; at = $at; nm = $w[1]; no = $w[2] } }
        if ($c[0] -eq 'D') { [void]$script:RXDONE.Add(@{ at = $at; k = $c[1]; nm = $w[1]; no = $w[2]; by = $w[0] }) }
      } catch {}
    }
    Rx-Clean; if ($script:RXQ.Count -gt 0) { Log "📄 다시 켜기 전 대기 처방 $($script:RXQ.Count)장을 이어받았어요" }
  } catch { Log "⚠ 대기 처방 이어받기 실패: $($_.Exception.Message)" }
  try { Remove-Item $RXKP -Force } catch { Log "⚠ rx-keep.txt 를 지우지 못했어요: $($_.Exception.Message)" }
}
# 관리자 기기인지(admins/<uid>): Dev-Ok 를 통과한 토큰만 물어봐요
function Dev-Adm([string]$tok) {
  try {
    $pl = $tok.Split('.')[1].Replace('-', '+').Replace('_', '/'); while ($pl.Length % 4) { $pl += '=' }
    $uid = ([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($pl)) | ConvertFrom-Json).user_id
    if (-not $uid -or $uid -notmatch '^[\w-]{10,60}$') { return $false }
    if ($TestAuth) { return ($uid -cnotmatch '^NOADM') }
    return ((Invoke-RestMethod -Uri ($DBU + '/admins/' + $uid + '.json?auth=' + [uri]::EscapeDataString($tok)) -TimeoutSec 10) -eq $true)
  } catch { return $false }
}
function Read-Body($req, [int]$max) {
  if ($req.ContentLength64 -gt $max) { return $null }
  $sr = New-Object IO.StreamReader($req.InputStream, [Text.Encoding]::UTF8); $t = $sr.ReadToEnd(); $sr.Close(); return $t
}
# ---------- 📒 약 처방 이력: rx-history\<동물번호>.jsonl 에 한 줄씩 덧붙여요 · 지우지 않아요 ----------
#  처방 한 장: {"id","no","t"(처방 시각),"at"(받은 시각),"sp","bw","days","items":[{n,u,q,qt,ea,dy,tt,rt,uf,raw}],"v"}
#  다 지었어요: {"done":"처방 id","at":시각}  → 고쳐서 다시 낸 처방 중 실제로 지은 것을 가려요
#  남길 칸만 골라 적어요(동물 이름 nm·가린 보호자 이름 ow·성별·나이는 안 적어요). 같은 처방(id)을 다시 보내면 한 번만 적어요.
#  90001·90002 는 시험용 가짜 처방(rx/fake-send.ps1)이라 안 적어요. 저장이 안 돼도 처방 화면은 그대로 돌아가요(로그만).
$RXHD = Join-Path $HOME_DIR 'rx-history'
function Rh-Num($v) { $s = "$v"; if ($s -match '^[0-9]+(\.[0-9]+)?$') { return $s }; return (Rh-Str $s 20) }
function Rh-Str([string]$v, [int]$n) { return '"' + (Rx-Txt $v $n) + '"' }
function Rh-Add([string]$no, [string]$dup, [string]$line) {
  if (-not (Test-Path $RXHD)) { New-Item -ItemType Directory -Force -Path $RXHD | Out-Null }
  $f = Join-Path $RXHD ($no + '.jsonl')
  if ((Test-Path $f) -and [IO.File]::ReadAllText($f, [Text.Encoding]::UTF8).Contains($dup)) { return $false }
  [IO.File]::AppendAllText($f, $line + "`r`n", (New-Object Text.UTF8Encoding($false))); return $true
}
function Rx-Hist($o, [string]$raw) {
  try {
    $no = "$($o.no)" -replace '[^0-9]', ''; $id = "$($o.id)" -replace '[^\w-]', ''
    if (-not $no) { Log '⚠ 처방에 동물 번호가 없어 약 처방 이력에 못 남겼어요'; return }
    if ($no -eq '90001' -or $no -eq '90002') { return }
    $t = ''; if ($raw -match '"t"\s*:\s*"([0-9T: .-]+)"') { $t = $Matches[1] }   # 글자에서 바로 꺼내요(PowerShell 버전에 따라 날짜로 바뀌는 것을 막으려고)
    $its = @()
    foreach ($i in @($o.items)) {
      $x = '{"n":' + (Rh-Str $i.n 120) + ',"u":' + (Rh-Str $i.u 30)
      foreach ($k in @('q', 'qt', 'ea', 'dy', 'tt')) { $x += ',"' + $k + '":' + (Rh-Num $i.$k) }
      $x += ',"rt":' + (Rh-Str $i.rt 12)
      if ($i.uf) { $x += ',"uf":' + (Rh-Str $i.uf 12) }
      if ($i.raw) { $x += ',"raw":' + (Rh-Str $i.raw 120) }
      $its += ($x + '}')
    }
    $l = '{"id":"' + $id + '","no":"' + $no + '","t":"' + $t + '","at":' + [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() + ',"sp":' + (Rh-Str $o.sp 20) + ',"bw":' + (Rh-Num $o.bw) + ',"days":' + (Rh-Num $o.days) + ',"items":[' + ($its -join ',') + '],"v":' + (Rh-Str $o.v 20) + '}'
    if (Rh-Add $no ('"id":"' + $id + '"') $l) { Log "📒 약 처방 이력 저장 · #$no · 약 $($its.Count)개" }
  } catch { Log "⚠ 약 처방 이력 저장 실패: $($_.Exception.Message)" }
}
function Rx-HistDone([string]$k) {
  try {
    if ($k -notmatch '^([\w-]+):([0-9]+)$') { return }
    $id = $Matches[1]; $no = $Matches[2]
    if (-not (Test-Path (Join-Path $RXHD ($no + '.jsonl')))) { return }
    [void](Rh-Add $no ('"done":"' + $id + '"') ('{"done":"' + $id + '","at":' + [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() + '}'))
  } catch { Log "⚠ 약 처방 이력(다 지음) 저장 실패: $($_.Exception.Message)" }
}
function Handle-RxPost($ctx) {
  $req = $ctx.Request
  if (-not $cfg.rxkey -or $req.Headers['X-SB-Key'] -ne $cfg.rxkey) { Send-Resp $ctx 401 '{"ok":0,"err":"key"}'; return }
  $t = Read-Body $req 30000; if ($null -eq $t) { Send-Resp $ctx 413 '{"ok":0,"err":"size"}'; return }
  $o = $null; try { $o = $t | ConvertFrom-Json } catch {}
  if (-not $o -or -not $o.id -or -not $o.items) { Send-Resp $ctx 400 '{"ok":0,"err":"json"}'; return }
  Rx-Clean
  $script:RXSEQ++
  $raw = ($t -replace '[\r\n]+', ' ').Trim()
  [void]$script:RXQ.Add(@{ q = $script:RXSEQ; at = (Get-Date); raw = $raw })
  while ($script:RXQ.Count -gt 300) { $script:RXQ.RemoveAt(0) }
  Rx-Hist $o $raw
  Log "📄 처방 받음 · 약 $(@($o.items).Count)개 (대기 $($script:RXQ.Count)장)"
  Send-Resp $ctx 200 ('{"ok":1,"q":' + $script:RXSEQ + '}')
}
function Handle-RxHb($ctx) {
  $req = $ctx.Request
  if (-not $cfg.rxkey -or $req.Headers['X-SB-Key'] -ne $cfg.rxkey) { Send-Resp $ctx 401 '{"ok":0,"err":"key"}'; return }
  $t = Read-Body $req 2000; $o = $null; try { $o = $t | ConvertFrom-Json } catch {}
  $st = 'ok'; if ($o -and "$($o.st)" -eq 'noport') { $st = 'noport' }
  $script:RXHB = @{ at = (Get-Date); st = $st }
  Send-Resp $ctx 200 '{"ok":1}'
}
function Handle-RxGet($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  Rx-Clean
  $p = @(); foreach ($e in $script:RXQ.ToArray()) { $p += ('{"q":' + $e.q + ',"at":' + ([DateTimeOffset]$e.at).ToUnixTimeMilliseconds() + ',"r":' + $e.raw + '}') }
  $hb = 'null'; if ($script:RXHB) { $hb = '{"age":' + [int]((Get-Date) - $script:RXHB.at).TotalSeconds + ',"st":"' + $script:RXHB.st + '"}' }
  $st = @(); foreach ($k in $script:RXST.Keys) { $v = $script:RXST[$k]; $st += ((Rs-Js $k) + ':{"by":' + (Rs-Js $v.by) + ',"nm":' + (Rs-Js $v.nm) + ',"no":' + (Rs-Js $v.no) + ',"at":' + ([DateTimeOffset]$v.at).ToUnixTimeMilliseconds() + '}') }
  $dn = @(); foreach ($e in $script:RXDONE.ToArray()) { $dn += ('{"k":' + (Rs-Js $e.k) + ',"nm":' + (Rs-Js $e.nm) + ',"no":' + (Rs-Js $e.no) + ',"by":' + (Rs-Js $e.by) + ',"at":' + ([DateTimeOffset]$e.at).ToUnixTimeMilliseconds() + '}') }
  Send-Resp $ctx 200 ('{"ok":1,"hb":' + $hb + ',"st":{' + ($st -join ',') + '},"done":[' + ($dn -join ',') + '],"list":[' + ($p -join ',') + ']}')
}
# 짓는 중 / 다 지었어요 (처방 화면 → 서버 PC 메모리 → 다른 컴퓨터 알림) · 승인된 기기만 · 이름은 사람 이름만(12자), 보호자 이름은 없어요
function Rx-Txt([string]$v, [int]$n) { $t = ("$v" -replace '[\x00-\x1f"\\]', '').Trim(); if ($t.Length -gt $n) { $t = $t.Substring(0, $n) }; return $t }
function Handle-RxStart($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  $t = Read-Body $ctx.Request 3000; $o = $null; try { $o = $t | ConvertFrom-Json } catch {}
  $k = if ($o) { ("$($o.k)" -replace '[^\w:-]', '') } else { '' }
  if (-not $k -or $k.Length -gt 40) { Send-Resp $ctx 400 '{"ok":0,"err":"json"}'; return }
  Rx-Clean
  if ($o.cancel) { $script:RXST.Remove($k); Log "↩ 짓는 중 해제"; Send-Resp $ctx 200 '{"ok":1}'; return }
  $by = Rx-Txt $o.by 25; if (-not $by) { $by = '미상' }
  $script:RXST[$k] = @{ by = $by; at = (Get-Date); nm = (Rx-Txt $o.nm 20); no = (("$($o.no)") -replace '\D', '') }
  Log "🔵 짓기 시작 · #$($script:RXST[$k].no) · $by"
  Send-Resp $ctx 200 '{"ok":1}'
}
function Handle-RxDone($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  $t = Read-Body $ctx.Request 3000; $o = $null; try { $o = $t | ConvertFrom-Json } catch {}
  $k = if ($o) { ("$($o.k)" -replace '[^\w:-]', '') } else { '' }
  if (-not $k -or $k.Length -gt 40) { Send-Resp $ctx 400 '{"ok":0,"err":"json"}'; return }
  Rx-Clean; $script:RXST.Remove($k); Rx-HistDone $k
  [void]$script:RXDONE.Add(@{ at = (Get-Date); k = $k; nm = (Rx-Txt $o.nm 20); no = (("$($o.no)") -replace '\D', ''); by = (Rx-Txt $o.by 25) })
  while ($script:RXDONE.Count -gt 50) { $script:RXDONE.RemoveAt(0) }
  Log "✅ 다 지었어요 알림 · #$((("$($o.no)") -replace '\D', '')) · $(Rx-Txt $o.by 25)"
  Send-Resp $ctx 200 '{"ok":1}'
}
function Handle-RxDel($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  $t = Read-Body $ctx.Request 5000; $o = $null; try { $o = $t | ConvertFrom-Json } catch {}
  if (-not $o -or -not $o.q) { Send-Resp $ctx 400 '{"ok":0,"err":"json"}'; return }
  $del = @{}; foreach ($x in @($o.q)) { $del["$x"] = 1 }
  $n = 0; foreach ($e in @($script:RXQ.ToArray())) { if ($del.ContainsKey("$($e.q)")) { [void]$script:RXQ.Remove($e); $n++ } }
  Log "🗑 처방 $($n)장 지움 (대기 $($script:RXQ.Count)장)"
  Send-Resp $ctx 200 ('{"ok":1,"n":' + $n + '}')
}
# ---------- 📈 만성 관리 (/chr) · 승인된 기기만 · 병원 안에서만(Firebase 안 거침) ----------
#  GET /chr?no=번호 → 이 번호의 처방 이력·주사 이력·손으로 넣은 기록·혈액 기록·검진 요약을 한꺼번에. 파일 글자를 그대로 따옴표에 담아 보내고 풀기는 앱이 해요(한 줄이 깨져도 나머지는 보이게)
#  POST /chr → 손으로 넣은 기록을 chronic\번호.jsonl 에 덧붙임 · 고치면 같은 id 새 줄, 지우면 {"del":1} 줄(아래 줄이 맞아요) · 동물·보호자·직원 이름은 안 적어요
$CHD = Join-Path $HOME_DIR 'chronic'
function Ch-Read([string]$f) {
  if (-not (Test-Path $f)) { return '' }
  try {
    # 읽는 동안에도 보관 프로그램(sb-lab.ps1)이 쓰거나 바꿔치기할 수 있게 열어요
    $fs = New-Object IO.FileStream($f, [IO.FileMode]::Open, [IO.FileAccess]::Read, ([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete))
    try { $sr = New-Object IO.StreamReader($fs, [Text.Encoding]::UTF8); return $sr.ReadToEnd() } finally { $fs.Dispose() }
  } catch { Log "⚠ 만성 관리: 파일을 읽지 못했어요 ($(Split-Path $f -Leaf)): $($_.Exception.Message)"; return '' }
}
function Ch-Js([string]$v) { return (Rs-Js ($v -replace '[\x00-\x09\x0b-\x1f]', ' ')).Replace("`n", '\n') }
# 처방 이력 파일은 번호 앞의 0이 남아 있을 수 있어서(00123.jsonl) 0을 뗀 번호가 같은 파일을 모두 읽어요
function Ch-Lines([string]$dir, [string]$no) {
  $t = ''
  foreach ($f in @(Get-ChildItem $dir -Filter ('*' + $no + '.jsonl') -ErrorAction SilentlyContinue | Where-Object { $_.Name -match ('^0*' + $no + '\.jsonl$') } | Sort-Object Name)) { $t += (Ch-Read $f.FullName) + "`n" }
  return $t
}
function Handle-ChrGet($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  $no = ("$($ctx.Request.QueryString['no'])" -replace '[^0-9]', '').TrimStart('0')
  if (-not $no -or $no.Length -gt 12) { Send-Resp $ctx 400 '{"ok":0,"err":"no"}'; return }
  Send-Resp $ctx 200 ('{"ok":1,"no":"' + $no + '","rx":' + (Ch-Js (Ch-Lines $RXHD $no)) + ',"shot":' + (Ch-Js (Ch-Lines (Join-Path $HOME_DIR 'shot-history') $no)) + ',"man":' + (Ch-Js (Ch-Lines $CHD $no)) +
    ',"lab":' + (Ch-Js (Ch-Read (Join-Path (Join-Path $HOME_DIR 'data') ($no + '.json')))) + ',"ck":' + (Ch-Js (Ch-Read (Join-Path (Join-Path (Join-Path $HOME_DIR 'checkup') $no) 'index.json'))) + ',"iv":' + (Ch-Js (Ch-Read (Join-Path $IVD ($no + '.jsonl')))) + ',"ivb":' + (Ch-Js (Ch-Read $IVB)) + '}')
}
function Handle-ChrPost($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  $t = Read-Body $ctx.Request 4000; $o = $null; try { $o = $t | ConvertFrom-Json } catch {}
  $no = ''; $id = ''; $k = ''
  if ($o) { $no = ("$($o.no)" -replace '[^0-9]', '').TrimStart('0'); $id = "$($o.id)"; $k = "$($o.k)" }
  if (-not $no -or $no.Length -gt 12 -or $id -notmatch '^[\w-]{4,40}$') { Send-Resp $ctx 400 '{"ok":0,"err":"json"}'; return }
  $at = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
  if ($o.del) { $l = '{"id":"' + $id + '","del":1,"at":' + $at + '}' }
  else {
    # 날짜는 글자에서 바로 꺼내요(PowerShell 버전에 따라 날짜 모양이 바뀌는 것을 막으려고)
    $f = ''; $to = ''; if ($t -match '"f"\s*:\s*"(\d{4}-\d{2}-\d{2})"') { $f = $Matches[1] }; if ($t -match '"to"\s*:\s*"(\d{4}-\d{2}-\d{2})"') { $to = $Matches[1] }
    if ($k -notmatch '^[a-z]{2,8}$' -or -not $f) { Send-Resp $ctx 400 '{"ok":0,"err":"json"}'; return }
    $l = '{"id":"' + $id + '","k":"' + $k + '","f":"' + $f + '","to":"' + $to + '","n":' + (Rh-Str $o.n 60) + ',"q":' + (Rh-Str $o.q 20) + ',"w":' + (Rh-Str $o.w 200) + ',"at":' + $at + '}'
  }
  try {
    if (-not (Test-Path $CHD)) { New-Item -ItemType Directory -Force -Path $CHD | Out-Null }
    [IO.File]::AppendAllText((Join-Path $CHD ($no + '.jsonl')), $l + "`r`n", (New-Object Text.UTF8Encoding($false)))
  } catch { Log "⚠ 만성 관리 기록 저장 실패: $($_.Exception.Message)"; Send-Resp $ctx 500 '{"ok":0,"err":"save"}'; return }
  Log "📈 만성 관리 기록 $(if ($o.del) { '지움' } else { '저장' }) · #$no"
  Send-Resp $ctx 200 '{"ok":1}'
}
# ---------- 📥 인투벳 엑셀로 넣은 지난 기록 (/iv) · 승인된 기기만 · 병원 안에서만 ----------
#  POST /iv?b=묶음 → 한 줄에 한 건(탭으로 나눔): lab|rx|tx(처치), 동물번호, 날짜, 시각, 장비 이름(rx는 셈한 체중, tx는 빈칸), 항목들(| 로 나눔). iv-import\번호.jsonl 에 덧붙임
#  POST /iv?b=묶음&act=done|undo → _batches.jsonl 에 한 줄. done 이 없는 묶음(넣다 멈춤)과 undo 한 묶음은 앱이 안 보여 줘요. 줄은 지우지 않아요
#  고객·동물·담당자 이름은 앱이 안 보내고, 칸 수와 모양이 다르면 여기서도 안 받아요. 원래 기록(data·rx-history)은 건드리지 않아요
$IVD = Join-Path $HOME_DIR 'iv-import'; $IVB = Join-Path $IVD '_batches.jsonl'
function Handle-IvPost($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  $qs = $ctx.Request.QueryString; $b = "$($qs['b'])"; $act = "$($qs['act'])"
  $t = Read-Body $ctx.Request 200000
  if ($b -notmatch '^[A-Za-z0-9_-]{4,40}$' -or -not $t) { Send-Resp $ctx 400 '{"ok":0,"err":"b"}'; return }
  $u8 = New-Object Text.UTF8Encoding($false); $at = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
  try {
    if (-not (Test-Path $IVD)) { New-Item -ItemType Directory -Force -Path $IVD | Out-Null }
    if ($act) {
      if ($act -eq 'undo') { $l = '{"undo":"' + $b + '","at":' + $at + '}' }
      elseif ($act -eq 'done') {
        $f = "$($qs['f'])"; $to = "$($qs['to'])"; $nl = "$($qs['lab'])"; $nr = "$($qs['rx'])"; $nx = "$($qs['tx'])"; if (-not $nx) { $nx = '0' }
        if ($f -notmatch '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' -or $to -notmatch '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' -or $nl -notmatch '^[0-9]{1,8}$' -or $nr -notmatch '^[0-9]{1,8}$' -or $nx -notmatch '^[0-9]{1,8}$') { Send-Resp $ctx 400 '{"ok":0,"err":"done"}'; return }
        $l = '{"done":"' + $b + '","lab":' + [int]$nl + ',"rx":' + [int]$nr + ',"tx":' + [int]$nx + ',"f":"' + $f + '","to":"' + $to + '","at":' + $at + '}'
      } else { Send-Resp $ctx 400 '{"ok":0,"err":"act"}'; return }
      [IO.File]::AppendAllText($IVB, $l + "`r`n", $u8)
      Log "📥 인투벳 엑셀 $(if ($act -eq 'undo') { '되돌림' } else { "넣기 끝 · 검사 $nl 줄 · 처방 $nr 줄 · 처치 $nx 줄 · $f ~ $to" }) · 묶음 $b"
      Send-Resp $ctx 200 '{"ok":1}'; return
    }
    $by = @{}; $n = 0
    foreach ($ln in $t.Split("`n")) {
      $c = $ln.TrimEnd("`r").Split("`t"); if ($c.Length -lt 6) { continue }
      $k = $c[0]; $no = $c[1].TrimStart('0')
      if (($k -cne 'lab' -and $k -cne 'rx' -and $k -cne 'tx') -or $no -notmatch '^[0-9]{1,12}$' -or $c[2] -notmatch '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' -or $c[3] -notmatch '^[0-9]{2}:[0-9]{2}:[0-9]{2}$') { continue }
      $w = 8; if ($k -ceq 'lab') { $w = 5 } elseif ($k -ceq 'tx') { $w = 3 }; $its = @(); $bad = $false
      for ($i = 5; $i -lt $c.Length; $i++) {
        $p = $c[$i].Split('|'); if ($p.Length -ne $w) { $bad = $true; break }
        $x = @(); foreach ($v in $p) { $x += (Rh-Str $v 120) }; $its += ('[' + ($x -join ',') + ']')
      }
      if ($bad) { continue }
      $l = '{"b":"' + $b + '","k":"' + $k + '","t":"' + $c[2] + ' ' + $c[3] + '","h":' + (Rh-Str $c[4] 40) + ',"a":[' + ($its -join ',') + ']}'
      if (-not $by.ContainsKey($no)) { $by[$no] = New-Object Text.StringBuilder }
      [void]$by[$no].Append($l + "`r`n"); $n++
    }
    foreach ($no in @($by.Keys)) { [IO.File]::AppendAllText((Join-Path $IVD ($no + '.jsonl')), $by[$no].ToString(), $u8) }
  } catch { Log "⚠ 인투벳 엑셀 저장 실패: $($_.Exception.Message)"; Send-Resp $ctx 500 '{"ok":0,"err":"save"}'; return }
  Send-Resp $ctx 200 ('{"ok":1,"n":' + $n + '}')
}
function Handle-IvGet($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  Send-Resp $ctx 200 ('{"ok":1,"b":' + (Ch-Js (Ch-Read $IVB)) + '}')
}
# ---------- 💰 수가표 (/fee) · 보기는 승인된 기기, 바꾸기는 관리자 기기만 · 병원 안에서만(Firebase 안 거침) ----------
#  원장님이 [확인]을 누른 금액만 와요. fee\fee.jsonl 에 한 줄씩 덧붙이고 지우지 않아서 예전 금액도 남아요(같은 항목은 마지막 줄이 지금 금액)
#  POST 본문 한 줄(탭으로 나눔): p 항목 체중구간 금액 | d 항목 체중구간(빼기) | g 묶음이름 항목|개수 …(항목이 없으면 지우기). 한 줄이라도 모양이 다르면 아무것도 안 적어요
#  환자·고객 정보 칸은 없고, 긴 숫자(전화·번호)가 든 이름은 안 받아요. 로그에는 개수만 적어요
$FED = Join-Path $HOME_DIR 'fee'; $FEF = Join-Path $FED 'fee.jsonl'
function Fe-Name([string]$v, [int]$n) { $t = Rx-Txt $v $n; if ($t -ne $v -or -not $t -or $t.Contains('|') -or $t -match '\d{5,}|\d{2,4}[-. ]\d{3,4}[-. ]\d{4}') { return '' }; return $t }
function Fe-Out($ctx, [bool]$adm) { $a = 'false'; if ($adm) { $a = 'true' }; Send-Resp $ctx 200 ('{"ok":1,"adm":' + $a + ',"v":' + (Ch-Js (Ch-Read $FEF)) + '}') }
function Handle-FeeGet($ctx) {
  $tok = $ctx.Request.Headers['X-SB-Token']
  if (-not (Dev-Ok $tok)) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  Fe-Out $ctx (Dev-Adm $tok)
}
function Handle-FeePost($ctx) {
  $tok = $ctx.Request.Headers['X-SB-Token']
  if (-not (Dev-Ok $tok)) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  if (-not (Dev-Adm $tok)) { Send-Resp $ctx 403 '{"ok":0,"err":"adm"}'; return }
  $t = Read-Body $ctx.Request 400000
  if (-not $t) { Send-Resp $ctx 400 '{"ok":0,"err":"body"}'; return }
  $at = NowMs; $sb = New-Object Text.StringBuilder; $n = 0
  foreach ($ln in $t.Split("`n")) {
    $c = $ln.TrimEnd("`r").Split("`t"); $k = $c[0]; $l = ''
    if ($k -ceq 'p' -or $k -ceq 'd') {
      $w = 3; if ($k -ceq 'p') { $w = 4 }
      if ($c.Length -eq $w) {
        $nm = Fe-Name $c[1] 100
        if ($nm -and $c[2] -match '^$|^[0-9]{1,3}(\.[0-9]{1,2})?~([0-9]{1,3}(\.[0-9]{1,2})?)?$|^~[0-9]{1,3}(\.[0-9]{1,2})?$') {
          $l = '{"k":"' + $k + '","n":"' + $nm + '","w":"' + $c[2] + '"'
          if ($k -ceq 'p') { if ($c[3] -match '^[1-9][0-9]{0,7}$') { $l += ',"p":' + $c[3] } else { $l = '' } }
        }
      }
    } elseif ($k -ceq 'g' -and $c.Length -ge 2 -and $c.Length -le 42) {
      $nm = Fe-Name $c[1] 40; $a = @(); $bad = (-not $nm)
      for ($i = 2; $i -lt $c.Length; $i++) {
        $p = $c[$i].Split('|'); $m = ''; if ($p.Length -eq 2 -and $p[1] -match '^[1-9][0-9]?$') { $m = Fe-Name $p[0] 100 }
        if (-not $m) { $bad = $true; break }
        $a += ('["' + $m + '",' + $p[1] + ']')
      }
      if (-not $bad) { $l = '{"k":"g","n":"' + $nm + '","a":[' + ($a -join ',') + ']' }
    }
    if (-not $l) { Send-Resp $ctx 400 '{"ok":0,"err":"line"}'; return }
    [void]$sb.Append($l + ',"at":' + $at + "}`r`n"); $n++
  }
  try {
    if (-not (Test-Path $FED)) { New-Item -ItemType Directory -Force -Path $FED | Out-Null }
    [IO.File]::AppendAllText($FEF, $sb.ToString(), (New-Object Text.UTF8Encoding($false)))
  } catch { Log "⚠ 수가표 저장 실패: $($_.Exception.Message)"; Send-Resp $ctx 500 '{"ok":0,"err":"save"}'; return }
  Log "💰 수가표 $n 줄 저장"
  Fe-Out $ctx $true
}
# ---------- 💊 나간 약 받아서 약장 앱 재고에서 빼기 (/rx/used) ----------
# 처방 화면의 [✅ 다 지었어요](7초 되돌리기가 지난 뒤)가 "이 약이 이만큼 나갔어요"를 보내면, 약장 앱(expiry-app) 재고에서 빼요.
# 켜는 법: %APPDATA%\songpabaro-lab\rxstock.json 에  {"room":"약장 앱 병원 코드","dry":true}  (파일이 없으면 아무것도 안 해요)
#   dry:true 면 실제로 빼지 않고 로그에만 "이렇게 뺄 거예요"를 남겨요(처음엔 이걸로). 시험이 끝나면 dry 를 지우거나 false 로.
#   round: "frac"(기본·소수 알은 모아 두었다가 1알이 되면 빼요 · rx-frac.json) 또는 "up"(처방마다 올림)
#   fix: 같은 환축의 고친 처방으로 볼 시간(기본 3). 0 이면 끄기 = 처방마다 전부 빼요
# 안전장치: ① 약장 앱에서 "낱개로 세는 약(kit)"으로 등록된 약만 빼요(상자 단위 약은 건너뛰고 로그만) ② 약장 앱에서 "처방 이름"이 연결된 약(p.rx)만 빼요 · 연결 안 된 이름은
#   약장 앱에 "새 처방 약 알림"(core/rxunk)으로 올려요 ③ 같은 처방(k)은 한 번만 ④ 재고가 모자라면 있는 만큼만 빼고 로그에 남겨요. 케어 노트 DB 는 건드리지 않아요.
#   ⑤ 한 처방은 한꺼번에 빼요: 먼저 다 계산하고 여러 칸을 한 번에 써서(Firebase 동시 쓰기) 모두 빠지거나 하나도 안 빠져요. 보낸 뒤 대답을 못 받으면 기록이 들어갔는지 보고 판단해요(rx-plan.json)
#   ⑥ 고쳐서 다시 뽑은 처방: 같은 환축 번호로 3시간 안에 이미 지은 약이 있으면 그보다 늘어난 만큼만 빼요(rx-given.json · 줄어든 약은 도로 넣지 않아요)
$RSKEY = 'AIzaSyDHY7Qdry-lY-dBFAx2MlW4MBxA48_jitg'
$RSDB = if ($StkDb) { $StkDb } else { 'https://handoff-7772b-default-rtdb.asia-southeast1.firebasedatabase.app' }
$RSAUTH = if ($StkAuth) { $StkAuth.TrimEnd('/') } else { '' }
$RSF = Join-Path $DIR 'rxstock.json'; $RSAF = Join-Path $DIR 'rxstock-auth.json'; $RSFR = Join-Path $DIR 'rx-frac.json'; $RSDN = Join-Path $DIR 'rx-done.json'
$RSPL = Join-Path $DIR 'rx-plan.json'; $RSGV = Join-Path $DIR 'rx-given.json'; $RSEA = Join-Path $DIR 'rx-ea.json'
$script:RSGVD = New-Object System.Collections.Hashtable   # 시험 모드에서 지은 것(메모리만 · 진짜 기록과 안 섞이게)
$script:RSN = 0; $script:RSPROBE = $false
$script:RSC = $null; $script:RSCT = [datetime]::MinValue
$script:RSA = $null; $script:RSTOK = $null; $script:RSEXP = [datetime]::MinValue
function NowMs { return [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() }
function Rs-Cfg {
  if ($script:RSC -and ((Get-Date) - $script:RSCT).TotalSeconds -lt 30) { return $script:RSC }
  $script:RSCT = Get-Date; $c = @{ room = ''; dry = $false; round = 'frac'; fix = 3.0 }
  try {
    if (Test-Path $RSF) {
      $j = [IO.File]::ReadAllText($RSF, [Text.Encoding]::UTF8) | ConvertFrom-Json
      $c.room = ("" + $j.room) -replace '[^A-Za-z0-9_-]', ''; $c.dry = ($j.dry -eq $true)
      if ("$($j.round)" -eq 'up') { $c.round = 'up' }
      if ($null -ne $j.fix) { try { $c.fix = [Math]::Max(0.0, [Math]::Min(24.0, [double]$j.fix)) } catch {} }
    }
  } catch { Log "처방 재고 설정 파일을 읽지 못했어요: $($_.Exception.Message)" }
  $script:RSC = $c; return $c
}
function Rs-Tok {
  if ($script:RSTOK -and (Get-Date) -lt $script:RSEXP) { return $script:RSTOK }
  if (-not $script:RSA -and (Test-Path $RSAF)) { try { $script:RSA = [IO.File]::ReadAllText($RSAF, [Text.Encoding]::UTF8) | ConvertFrom-Json } catch { $script:RSA = $null } }
  $tb = if ($RSAUTH) { $RSAUTH } else { 'https://securetoken.googleapis.com' }; $ib = if ($RSAUTH) { $RSAUTH } else { 'https://identitytoolkit.googleapis.com' }
  $r = $null
  if ($script:RSA -and $script:RSA.rt) {
    try { $r = Invoke-RestMethod -Method Post -Uri "$tb/v1/token?key=$RSKEY" -ContentType 'application/x-www-form-urlencoded' -Body ("grant_type=refresh_token&refresh_token=" + [uri]::EscapeDataString($script:RSA.rt)) -TimeoutSec 20 } catch { $r = $null }
  }
  if ($r -and $r.id_token) {
    $script:RSA = [pscustomobject]@{ uid = $r.user_id; rt = $r.refresh_token }
    $script:RSTOK = $r.id_token; $script:RSEXP = (Get-Date).AddSeconds([int]$r.expires_in - 120)
  } else {
    $r = Invoke-RestMethod -Method Post -Uri "$ib/v1/accounts:signUp?key=$RSKEY" -ContentType 'application/json' -Body '{"returnSecureToken":true}' -TimeoutSec 20
    $script:RSA = [pscustomobject]@{ uid = $r.localId; rt = $r.refreshToken }
    $script:RSTOK = $r.idToken; $script:RSEXP = (Get-Date).AddSeconds([int]$r.expiresIn - 120)
  }
  try { [IO.File]::WriteAllText($RSAF, ($script:RSA | ConvertTo-Json), (New-Object Text.UTF8Encoding($false))) } catch {}
  return $script:RSTOK
}
function Rs-Api([string]$method, [string]$path, [string]$json) {
  $c = Rs-Cfg; if (-not $c.room) { throw '처방 재고 연결이 꺼져 있어요' }
  $u = "$RSDB/expiry/$($c.room)$(if ($path) { '/' + $path }).json?auth=$(Rs-Tok)"   # 경로가 비면 병원 칸 전체에 여러 칸을 한 번에 써요
  if ($json) { return Invoke-RestMethod -Method $method -Uri $u -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($json)) -TimeoutSec 20 }
  return Invoke-RestMethod -Method $method -Uri $u -TimeoutSec 20
}
# 약장 앱이 쓰는 이름 규칙(. $ # [ ] / 는 _ 로)과 같아야 해요 (lis/sb-lis.ps1 의 Stk-Key 와 같음)
function Rs-Key([string]$s) { return (("" + $s).Trim() -replace '[.$#\[\]/]', '_') }
function Rs-Js([string]$s) { return '"' + ($s -replace '\\', '\\' -replace '"', '\"') + '"' }
function Rs-Read([string]$f) { try { if (Test-Path $f) { return ([IO.File]::ReadAllText($f, [Text.Encoding]::UTF8) | ConvertFrom-Json) } } catch {} ; return $null }
function Rs-Write([string]$f, $o) { try { [IO.File]::WriteAllText($f, ($o | ConvertTo-Json -Compress -Depth 6), (New-Object Text.UTF8Encoding($false))) } catch { Log "⚠ 파일 저장 실패: $f" } }
# 처방 이름 키 → 약(pid) 표. p.rx = {키:1} 로 연결된 약만 (약장 앱 쪽에서 연결해요) · acc = 모아 둔 소수 알(100배 정수, p.rxAcc)
function Rs-Map {
  $m = New-Object System.Collections.Hashtable
  $ps = Rs-Api 'Get' 'core/products' ''
  if ($ps) {
    foreach ($a in $ps.PSObject.Properties) {
      $p = $a.Value
      if ($p -and $p.name -and $p.rx) {
        $h = [pscustomobject]@{ pid = $a.Name; name = "$($p.name)"; ok = (($p.pill -eq $true) -or ($p.kit -eq $true)); acc = [int]$p.rxAcc }   # 처방 이름이 여러 개 붙은 약도 모아 둔 알은 하나로 이어서 계산해요
        foreach ($k in $p.rx.PSObject.Properties) { if ($k.Value -and -not $m.ContainsKey($k.Name)) { $m[$k.Name] = $h } }
      }
    }
  }
  return $m
}
# 기한이 안 지난 재고(기한 빠른 순서)
function Rs-Lots {
  $x = Rs-Api 'Get' 'core/lots' ''; $today = (Get-Date).ToString('yyyy-MM-dd'); $r = @()
  if ($x) { foreach ($a in $x.PSObject.Properties) { $l = $a.Value; if ($l -and $l.pid -and "$($l.exp)" -ge $today) { $r += [pscustomobject]@{ id = $a.Name; pid = "$($l.pid)"; exp = "$($l.exp)"; qty = [int]$l.qty } } } }
  return ($r | Sort-Object exp)
}
# 처방 알 수 → 100배 정수
function Rs-U([double]$ea, $c) { if (-not ($ea -gt 0)) { return 0 }; if ($c.round -eq 'up') { return 100 * [int][Math]::Ceiling($ea - 1e-9) }; return [int][Math]::Floor($ea * 100 + 0.5) }
function Rs-T([int]$u) { return ([Math]::Round($u / 100.0, 2)).ToString([Globalization.CultureInfo]::InvariantCulture) }
# 약 하나(처방 이름 키)를 $U(100배 알) 만큼 빼는 계산만 해서 $pl(쓸 것 모음)에 넣어요 · 아직 아무것도 안 써요 · $got = 3시간 안에 이 환축에게 이미 지은 양
# 돌려주는 값: ok | unk(연결 안 됨) | skip(알 단위로 안 세는 약) | same(이미 지은 만큼이라 더 안 뺌) | short(재고 모자람) | dry(시험)
# 약장 앱과 같은 규칙: 소수 알은 100배 정수(rxAcc)로 약 칸에 모아 두었다가 1알이 되면 기한 빠른 로트부터 빼요
#   기록에는 rxU = 이번에 뺀 양, rxE = 실제로 바뀐 양(재고가 모자라면 rxU 보다 작아요), rxS = 모자라서 못 뺀 알 수 → 앱의 [취소]가 이걸로 정확히 되돌려요
function Rs-Plan([string]$key, [int]$U, [int]$got, $map, $lots, $c, $pl) {
  $hit = $map[$key]; $tag = if ($c.dry) { '🧪 (시험 중) ' } else { '' }
  if (-not $hit) {
    if ($c.dry) { Log "🧪 (시험 중) 약장 앱에 연결 안 된 처방 이름이에요 → 실제로는 새 처방 약 알림으로 올라가요: $key" } else { $pl.unk[$key] = 1; Log "💊 약장 앱에 연결 안 된 처방 이름 → 새 처방 약 알림으로 올려요: $key" }
    return 'unk'
  }
  if (-not $hit.ok) { Log "⏭ $($hit.name): 알 단위로 세는 약이 아니라 안 뺐어요(약장 앱에서 '낱알로 세기'를 켜면 빠져요) · 처방 $(Rs-T $U)알"; return 'skip' }
  $due = $U - $got
  if ($due -le 0) { Log "$($tag)↪ $($hit.name): 처방 $(Rs-T $U)알 · 이 환축에게 방금 지은 약이라 더 안 빼요"; return 'same' }
  $why = "처방 $(Rs-T $U)알"; if ($got -gt 0) { $pl.less++; $why += " · 아까 지은 $(Rs-T $got)알 빼고 $(Rs-T $due)알만" }
  $acc0 = [int]$hit.acc; $total = $acc0 + $due; $n = [int][Math]::Floor($total / 100.0); $acc1 = $total - $n * 100
  $left = $n; $rows = @(); $any = $null
  foreach ($l in @($lots)) {
    if (-not $l -or $l.pid -ne $hit.pid) { continue }
    if (-not $any) { $any = $l }
    if ($left -le 0 -or $l.qty -le 0) { continue }
    $take = [Math]::Min($left, [int]$l.qty); $rows += [pscustomobject]@{ id = $l.id; exp = $l.exp; d = $take; from = [int]$l.qty }
    $l.qty = [int]$l.qty - $take; $left -= $take
  }
  $taken = $n - $left; if ($left -gt 0) { $acc1 = 99 }
  $hit.acc = $acc1
  if ($c.dry) {
    if ($left -gt 0) { Log "🧪 (시험 중) 재고가 $left 알 모자라요: $($hit.name) ($why)" } elseif ($n -le 0) { Log "🧪 (시험 중) $($hit.name): 모아 두기만 해요 ($why)" } else { Log "🧪 (시험 중) 빼려던 것: $($hit.name) −$n 알 ($why)" }
    return 'dry'
  }
  foreach ($r in $rows) { $pl.lot[$r.id] = [int]$pl.lot[$r.id] + $r.d }
  $pl.acc[$hit.pid] = $acc1
  $script:RSN = ($script:RSN + 1) % 1000; $gid = 'gR' + (NowMs) + $script:RSN.ToString('000'); $eff = $taken * 100 + $acc1 - $acc0
  # 뺀 알이 없어도(모아 두기만 · 재고 없음) 기록은 꼭 하나 남겨요: 취소할 수 있고, 이 처방이 들어갔는지 확인하는 표시가 돼요
  if (-not $rows.Count) { $rows = @([pscustomobject]@{ id = $(if ($any) { $any.id } else { '' }); exp = $(if ($any) { $any.exp } else { '' }); d = 0; from = $(if ($any) { [int]$any.qty } else { 0 }) }) }
  for ($i = 0; $i -lt $rows.Count; $i++) {
    $r = $rows[$i]; $lid = if ($i) { $gid + 'b' + $r.id } else { $gid }
    $j = '{"t":' + (NowMs) + ',"type":"open","pid":' + (Rs-Js $hit.pid) + ',"lid":' + (Rs-Js $r.id) + ',"d":' + (-1 * $r.d) + ',"from":' + $r.from + ',"to":' + ($r.from - $r.d) + ',"name":' + (Rs-Js $hit.name) + ',"exp":' + (Rs-Js $r.exp) + ',"grp":' + (Rs-Js $gid) + ',"by":"처방 자동"'
    if (-not $i) { $j += ',"rxU":' + $due; if ($left -gt 0) { $j += ',"rxE":' + $eff + ',"rxS":' + $left } }
    [void]$pl.log.Add([pscustomobject]@{ id = $lid; j = $j + '}' })
  }
  if ($left -gt 0) { [void]$pl.short.Add("$($hit.name)"); Log "⚠ 재고 부족: $($hit.name) · $left 알은 뺄 재고가 없어요 ($why)"; return 'short' }
  if ($n -le 0) { Log "➕ $($hit.name): 모아 두었어요(1알이 되면 빼요 · $why)" } else { Log "📦 $($hit.name) −$n 알 ($why)" }
  return 'ok'
}
# 모은 것을 "여러 칸 한 번에 쓰기" 한 덩어리로
function Rs-Body($pl) {
  $a = @()
  foreach ($k in @($pl.lot.Keys)) { $a += (Rs-Js "core/lots/$k/qty") + ':{".sv":{"increment":-' + $pl.lot[$k] + '}}' }
  foreach ($k in @($pl.acc.Keys)) { $a += (Rs-Js "core/products/$k/rxAcc") + ':' + $pl.acc[$k] }
  foreach ($k in @($pl.unk.Keys)) { $a += (Rs-Js "core/rxunk/$k/n") + ':{".sv":{"increment":1}}'; $a += (Rs-Js "core/rxunk/$k/t") + ':{".sv":"timestamp"}' }
  foreach ($e in @($pl.log.ToArray())) { $a += (Rs-Js "logs/$($e.id)") + ':' + $e.j }
  return '{' + ($a -join ',') + '}'
}
# 이 기록이 약장 앱에 들어가 있나요(= 그 처방은 이미 빠졌나요)
function Rs-In([string]$mk) { return ("$(Rs-Api 'Get' "logs/$mk/t" '')" -match '^\d') }
# 보내기: 실패하면 정말 안 들어갔는지 먼저 보고(대답만 못 받은 것일 수 있어요) 한 번만 더 보내요
function Rs-Send([string]$body, [string]$mk) {
  for ($i = 0; $i -lt 2; $i++) {
    try { Rs-Api 'Patch' '' $body | Out-Null; return } catch {
      $er = $_; if ($mk -and (Rs-In $mk)) { Log '↩ 대답은 못 받았지만 이미 빠져 있어요'; return }
      if ($i -ge 1) { throw $er }
      Start-Sleep -Milliseconds 700
    }
  }
}
# 3시간(fix) 안에 이 환축에게 이미 지은 양: 처방 이름 키 → 100배 알
function Rs-Given([string]$no, $c, [int64]$now) {
  $h = New-Object System.Collections.Hashtable; if (-not $no -or $c.fix -le 0) { return $h }
  if ($c.dry) { $v = $script:RSGVD[$no]; if ($v -and ($now - $v.t) -lt $c.fix * 3600000) { foreach ($k in @($v.u.Keys)) { $h[$k] = [int]$v.u[$k] } }; return $h }
  $f = Rs-Read $RSGV; $v = $null; if ($f) { $v = $f.PSObject.Properties[$no] }
  if ($v -and $v.Value.u -and ($now - [int64]$v.Value.t) -lt $c.fix * 3600000) { foreach ($k in $v.Value.u.PSObject.Properties) { $h[$k.Name] = [int]$k.Value } }
  return $h
}
function Rs-GivenSave([string]$no, $u, $c, [int64]$now) {
  if (-not $no -or $c.fix -le 0) { return }
  $h = Rs-Given $no $c $now; foreach ($k in @($u.Keys)) { if ([int]$u[$k] -gt [int]$h[$k]) { $h[$k] = [int]$u[$k] } }
  if ($c.dry) { $script:RSGVD[$no] = @{ t = $now; u = $h }; return }
  $o = @{}; $f = Rs-Read $RSGV
  if ($f) { foreach ($q in $f.PSObject.Properties) { if ($q.Name -ne $no -and ($now - [int64]$q.Value.t) -lt 86400000) { $o[$q.Name] = $q.Value } } }
  $o[$no] = @{ t = $now; u = $h }; Rs-Write $RSGV $o
}
# 🔎 시험 모드에서만: 처방전의 EA 가 "전체 알 수"인지 스스로 확인해요. 체중×용량÷함량으로 1회 알 수를 계산해 EA 와 견줘요(처방 원문은 메모리에 있는 것만 봐요 · 로그엔 줄 수만)
function Rx-EaChk([string]$id) {
  try {
    $r = $null; foreach ($e in @($script:RXQ.ToArray())) { $x = $null; try { $x = $e.raw | ConvertFrom-Json } catch {}; if ($x -and "$($x.id)" -eq $id) { $r = $x; break } }
    if (-not $r) { return }
    $bw = 0.0; try { $bw = [double]$r.bw } catch {}; $n = @{ all = 0; day = 0; one = 0; x = 0 }
    foreach ($it in @($r.items)) {
      $one = 0.0; $tt = 0.0; $dy = 0.0; $ea = 0.0
      try { $ea = [double]$it.ea; $tt = [double]$it.tt; $dy = [double]$it.dy; $q = [double]$it.q; $st = 0.0
        foreach ($m in [regex]::Matches("$($it.n)", '(?i)(\d+(?:\.\d+)?)\s*(mg|mcg|g)\b')) { $st = [double]$m.Groups[1].Value; if ($m.Groups[2].Value -match '^mcg$') { $st = $st / 1000 } elseif ($m.Groups[2].Value -match '^g$') { $st = $st * 1000 } }
        if ($st -gt 0) { if ("$($it.u)" -match '(?i)^mg/kg$') { $one = $q * $bw / $st } elseif ("$($it.u)" -match '(?i)^mg$') { $one = $q / $st } } } catch { $one = 0.0 }
      # 1회분·하루치·전체 중 35% 안에서 가장 가까운 뜻. 하루치 처방은 전체와 하루치가 같아서 못 가려요(모름)
      $best = 'x'; $be = 0.35
      if ($one -gt 0 -and $ea -gt 0 -and $tt -gt $dy) {
        foreach ($p in @(@('one', $one), @('day', ($one * $dy)), @('all', ($one * $tt)))) {
          if ($p[1] -gt 0) { $d = [Math]::Abs($ea - $p[1]) / $p[1]; if ($d -lt $be) { $be = $d; $best = $p[0] } }
        }
      }
      $n[$best]++
    }
    $s = @{ all = 0; day = 0; one = 0; x = 0 }; $f = Rs-Read $RSEA; foreach ($k in @('all', 'day', 'one', 'x')) { if ($f) { $s[$k] = [int]$f.$k }; $s[$k] += $n[$k] }; Rs-Write $RSEA $s
    Log "🔎 EA 뜻 확인: 이번 처방 전체 알 수 $($n.all)줄 · 하루치 $($n.day)줄 · 1회분 $($n.one)줄 · 모름 $($n.x)줄 / 지금까지 전체 $($s.all) · 하루치 $($s.day) · 1회분 $($s.one) · 모름 $($s.x)"
  } catch { Log "EA 확인 실패: $($_.Exception.Message)" }
}
# ---------- 🧾 페노바르비탈 나간 기록 (향정 앱과 눈으로 맞춰 보는 용도) ----------
# [✅ 다 지었어요]가 보낸 약 중 페노바르비탈이 있으면 환축번호별 파일로 따로 남겨요: %APPDATA%\songpabaro-lab\페노기록\<번호>.csv 와 전체.csv
# 약장 앱 재고 연결(rxstock.json)과 상관없이 늘 해요 · 향정 앱에는 아무것도 안 보내고 읽지도 않아요 · 보호자·동물 이름은 안 남겨요(번호·약·알 수·지은 사람·시각만)
$PNDIR = Join-Path $DIR '페노기록'; $PNDN = Join-Path $DIR 'peno-done.json'
function Peno-Log($o) {
  try {
    $rows = @()
    foreach ($it in @($o.items)) { if (("" + $it.n) -match '(?i)phenobarb|페노|barbital') { $rows += $it } }
    if (-not $rows.Count) { return }
    $k = "" + $o.k; $now = NowMs; $done = Rs-Read $PNDN; $dh = @{}
    if ($done) { foreach ($q in $done.PSObject.Properties) { if (($now - [int64]$q.Value) -lt 259200000) { $dh[$q.Name] = [int64]$q.Value } } }
    if ($dh.ContainsKey($k)) { return }
    $no = if ($k -match ':([^:]*)$') { $Matches[1] } else { '' }; $no = $no -replace '[^0-9A-Za-z_-]', ''; if (-not $no) { $no = '번호없음' }
    $by = ("" + $o.by) -replace '[,"\r\n]', ' '
    if (-not (Test-Path $PNDIR)) { New-Item -ItemType Directory -Path $PNDIR -Force | Out-Null }
    $enc = New-Object Text.UTF8Encoding($true); $hd = '시각,환축번호,약,알 수,지은 사람' + "`r`n"; $ts = (Get-Date).ToString('yyyy-MM-dd HH:mm')
    foreach ($f in @((Join-Path $PNDIR "$no.csv"), (Join-Path $PNDIR '전체.csv'))) {
      if (-not (Test-Path $f)) { [IO.File]::WriteAllText($f, $hd, $enc) }
      foreach ($it in $rows) { [IO.File]::AppendAllText($f, ($ts + ',' + $no + ',"' + (("" + $it.n) -replace '"', '""') + '",' + $it.ea + ',' + $by + "`r`n"), $enc) }
    }
    $dh[$k] = $now; Rs-Write $PNDN $dh
    Log "🧾 페노 나간 기록을 남겼어요: 번호 $no · $($rows.Count)줄 (페노기록 폴더)"
  } catch { Log "⚠ 페노 기록 실패: $($_.Exception.Message)" }
}
function Handle-RxUsed($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  $t = Read-Body $ctx.Request 8000; $o = $null; try { $o = $t | ConvertFrom-Json } catch {}
  if (-not $o -or -not $o.k -or -not $o.items) { Send-Resp $ctx 400 '{"ok":0,"err":"json"}'; return }
  Peno-Log $o
  $c = Rs-Cfg
  if (-not $c.room) { Send-Resp $ctx 200 '{"ok":1,"off":1}'; return }
  $dk = (Rs-Key "$($o.k)"); $now = NowMs; $done = Rs-Read $RSDN; $dh = @{}
  if ($done) { foreach ($q in $done.PSObject.Properties) { if (($now - [int64]$q.Value) -lt 259200000) { $dh[$q.Name] = [int64]$q.Value } } }
  if (-not $c.dry -and $dh.ContainsKey($dk)) { Log "↩ 이미 뺀 처방이에요(두 번 안 빼요)"; Send-Resp $ctx 200 '{"ok":1,"dup":1}'; return }
  $id = "$($o.k)"; $no = ''; if ($id -match '^([^:]*):(.*)$') { $id = $Matches[1]; $no = $Matches[2] -replace '[^0-9A-Za-z_-]', '' }
  $res = @{ ok = 0; unk = 0; skip = 0; short = 0; dry = 0; same = 0 }
  $pl = @{ lot = (New-Object System.Collections.Hashtable); acc = (New-Object System.Collections.Hashtable); unk = (New-Object System.Collections.Hashtable); log = (New-Object System.Collections.ArrayList); short = (New-Object System.Collections.ArrayList); less = 0 }
  try {
    # 지난번에 보내다 끊긴 처방이면, 그때 이미 들어갔는지부터 확인해요(들어갔으면 다시 안 빼요)
    $pd = @{}; $pf = Rs-Read $RSPL; if ($pf) { foreach ($q in $pf.PSObject.Properties) { if (($now - [int64]$q.Value.t) -lt 259200000) { $pd[$q.Name] = $q.Value } } }
    if (-not $c.dry -and $pd.ContainsKey($dk) -and $pd[$dk].g) {
      if (Rs-In "$($pd[$dk].g)") {
        $u0 = New-Object System.Collections.Hashtable; if ($pd[$dk].u) { foreach ($q in $pd[$dk].u.PSObject.Properties) { $u0[$q.Name] = [int]$q.Value } }
        Rs-GivenSave $no $u0 $c ([int64]$pd[$dk].t); $dh[$dk] = $now; Rs-Write $RSDN $dh; $pd.Remove($dk); Rs-Write $RSPL $pd
        Log '↩ 아까 끊겼던 처방은 이미 다 빠져 있어요(두 번 안 빼요)'; Send-Resp $ctx 200 '{"ok":1,"dup":1}'; return
      }
    }
    # 같은 약이 두 줄이면 합쳐서 계산해요
    $sum = New-Object System.Collections.Hashtable; $ord = @()
    foreach ($it in @($o.items)) {
      $ea = 0.0; try { $ea = [double]$it.ea } catch {}; $key = Rs-Key "$($it.n)"; $u = Rs-U $ea $c
      if (-not $key -or $u -le 0) { $res.skip++; continue }
      if (-not $sum.ContainsKey($key)) { $sum[$key] = 0; $ord += $key }; $sum[$key] = [int]$sum[$key] + $u
    }
    $map = Rs-Map; $lots = @(Rs-Lots); $got = Rs-Given $no $c $now
    # 시험 모드에서는 같은 처방을 또 보내면 처음부터 다시 시험해요
    if ($c.dry) { if ($script:RSLAST -eq $dk) { $got = New-Object System.Collections.Hashtable }; $script:RSLAST = $dk }
    foreach ($key in $ord) { $st = Rs-Plan $key ([int]$sum[$key]) ([int]$got[$key]) $map $lots $c $pl; $res[$st]++ }
    if ($c.dry) {
      if (-not $script:RSPROBE) {   # 여러 칸 한 번에 쓰기가 허락되는지, 없는 칸을 지우는 것으로 한 번만 확인해요(아무것도 안 바뀌어요)
        try { Rs-Api 'Patch' '' '{"logs/gR0probe/t":null,"logs/gR0probe/d":null}' | Out-Null; $script:RSPROBE = $true; Log '🧪 한꺼번에 빼기 확인: 약장 앱이 받아 줘요(바뀐 것 없음)' } catch { Log "⚠ 한꺼번에 빼기를 약장 앱이 안 받아 줘요: $($_.Exception.Message)" }
      }
      Rx-EaChk $id
    } elseif ($pl.log.Count -or $pl.unk.Count) {
      $mk = ''; if ($pl.log.Count) { $mk = "$($pl.log[0].id)"; $pd[$dk] = @{ g = $mk; t = $now; u = $sum }; Rs-Write $RSPL $pd }
      Rs-Send (Rs-Body $pl) $mk
    }
  } catch {
    Log "⚠ 약장 앱 재고 차감을 못 끝냈어요 · 다시 누르면 들어갔는지 먼저 보고, 안 들어갔을 때만 빼요: $($_.Exception.Message)"
    Send-Resp $ctx 502 '{"ok":0,"err":"stock"}'; return
  }
  Rs-GivenSave $no $sum $c $now
  if (-not $c.dry) { $dh[$dk] = $now; Rs-Write $RSDN $dh; if ($pd.ContainsKey($dk)) { $pd.Remove($dk); Rs-Write $RSPL $pd } }
  $sn = @(); foreach ($x in @($pl.short.ToArray() | Select-Object -First 5)) { $sn += (Rs-Js $x) }
  Send-Resp $ctx 200 ('{"ok":1,"dry":' + $(if ($c.dry) { 1 } else { 0 }) + ',"n":' + ($res.ok + $res.dry) + ',"unk":' + $res.unk + ',"skip":' + $res.skip + ',"short":' + $res.short + ',"same":' + $res.same + ',"less":' + $pl.less + ',"shortN":[' + ($sn -join ',') + ']}')
}
# ---------- 🛎 로비 태블릿 접수·문진 (/lob) · 병원 안에서만 · Firebase 안 거침 ----------
#  로비 태블릿(lobby.html)은 케어 노트 승인 기기가 아니에요. 태블릿이 만든 긴 열쇠(X-SB-Key)의 지문만 lobby\devices.txt 에 두고, 접수를 보내는 것만 돼요(목록은 못 봐요)
#   GET /lob/me → 승인됐는지, 아니면 화면에 띄울 6자리 번호 · POST /lob → 접수 한 건 저장(같은 id 는 덮어씀)·잘못 누른 급한 알림 취소(del)
#  직원 기기(승인된 케어 노트, X-SB-Token): GET /lob 목록 · POST /lob/act 옮김(done)·되돌리기(undo)·태블릿 승인(ok)·빼기(rm)
#  지우기: 차트로 옮긴 것은 그날 밤 12시, 안 옮긴 것은 받은 날부터 3일(LBDAY) · 로그에는 이름·뒷자리를 안 적어요
#  "알고 오신 길"은 기록에 안 남기고 lobby\route.json 에 주(월요일 날짜)마다 횟수만 더해요
$LBD = Join-Path $HOME_DIR 'lobby'; $LBR = Join-Path $LBD 'r'; $LBDV = Join-Path $LBD 'devices.txt'; $LBRT = Join-Path $LBD 'route.json'; $LBDAY = 3
$script:LBP = @{}; $script:LBC = [datetime]::MinValue
$LBROUTE = @('네이버 검색', '네이버 지도', '블로그', '지인 소개', '지나가다 보고', '인스타그램이나 유튜브', '카카오맵이나 구글 지도', '다른 병원 소개', '그 밖에')
$LBSTR = @('name', 'sp', 'agen', 'ageu', 'br', 'sx', 'diff', 'took', 'since', 'today', 'rx', 'bite', 'hm', 'med', 'hx', 'pv', 'hw', 'etc'); $LBARR = @('why', 'sym', 'urg', 'touch'); $LBCND = @('식욕', '물 마시기', '활동성', '대변', '소변')
function Lb-Now { return [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() }
function Lb-Day([int64]$ms) { return [DateTimeOffset]::FromUnixTimeMilliseconds($ms).LocalDateTime.Date }
function Lb-Write([string]$f, [string]$t) { New-Item -ItemType Directory -Force -Path (Split-Path $f) | Out-Null; $tmp = "$f.tmp"; [IO.File]::WriteAllText($tmp, $t, (New-Object Text.UTF8Encoding($false))); Move-Item -Path $tmp -Destination $f -Force }
# 글자 한 칸: 길이를 자르고, 적힌 전화번호는 가려요
function Lb-S($v, [int]$n) {
  $t = "$v" -replace '[\x00-\x09\x0b-\x1f]', ' ' -replace '(?<!\d)0\d{1,2}[-. ]?\d{3,4}[-. ]?\d{4}(?!\d)', '(번호 가림)'
  if ($t.Length -gt $n) { $t = $t.Substring(0, $n) }
  return (Rs-Js $t).Replace("`n", '\n')
}
function Lb-Hash([string]$k) {
  if ($k -notmatch '^[0-9a-f]{64}$') { return '' }
  $h = [Security.Cryptography.SHA256]::Create(); try { return ([BitConverter]::ToString($h.ComputeHash([Text.Encoding]::ASCII.GetBytes($k))) -replace '-', '').ToLower() } finally { $h.Dispose() }
}
function Lb-Devs { if (Test-Path $LBDV) { [IO.File]::ReadAllText($LBDV, [Text.Encoding]::UTF8) -split "`r?`n" | Where-Object { $_ -match '^[0-9a-f]{64}\t' } } }
function Lb-IsDev([string]$h) { if (-not $h) { return $false }; foreach ($l in @(Lb-Devs)) { if ($l.StartsWith($h)) { return $true } }; return $false }
function Lb-Clean([switch]$Now) {
  if (-not $Now -and (Get-Date) -lt $script:LBC.AddMinutes(10) -and (Get-Date).Date -eq $script:LBC.Date) { return }
  $script:LBC = Get-Date; $n = 0; $td = (Get-Date).Date
  foreach ($f in @(Get-ChildItem $LBR -File -ErrorAction SilentlyContinue)) {
    try {
      $del = $false
      if ($f.Name -notmatch '^[\w-]+\.json$') { $del = $f.LastWriteTime -lt (Get-Date).AddMinutes(-10) }
      else {
        $o = Rs-Read $f.FullName
        if (-not $o -or -not $o.at) { $del = $f.LastWriteTime.Date.AddDays($LBDAY) -le $td }
        elseif ($o.done) { $del = (Lb-Day ([int64]$o.done)) -lt $td }
        else { $del = (Lb-Day ([int64]$o.at)).AddDays($LBDAY) -le $td }
      }
      if ($del) { Remove-Item $f.FullName -Force; $n++ }
    } catch { Log '⚠ 지난 접수 하나를 지우지 못했어요' }
  }
  if ($n) { Log "🧹 지난 접수·문진 $($n)건 지움" }
}
# 🐾 이름 자동 완성: 서버 PC에 이미 있는 케어 노트 백업(최근 30일, LIS 프로그램이 만듦)과 검진 기록에서 아이 이름만 뽑아 lobby\names.txt 에 '이름<탭>마릿수'로만 적어요
#  동물번호는 같은 아이를 두 번 세지 않으려고 셀 때만 쓰고 어디에도 안 적어요 · 보호자·전화번호는 안 읽어요 · 하루 한 번 새로 만들어요(더하지 않고 바꿔 씀)
#  백업이 커서 따로 도는 작업(Start-Job)으로 세요 → 그동안에도 접수·사진 받기가 안 멈춰요
$LBN = Join-Path $LBD 'names.txt'; $LBBK = Join-Path $env:APPDATA 'songpabaro-lis\backup'; $script:LBJ = $null; $script:LBJT = [datetime]::MinValue; $script:LBNC = $null; $script:LBNT = $null
$LBJOB = {
  param([string]$bk, [string]$ck, [string]$out)
  $v7 = $PSVersionTable.PSVersion.Major -ge 6; $js = $null
  if (-not $v7) { Add-Type -AssemblyName System.Web.Extensions; $js = New-Object System.Web.Script.Serialization.JavaScriptSerializer; $js.MaxJsonLength = [int]::MaxValue; $js.RecursionLimit = 1000 }
  try { (Get-Process -Id $PID).PriorityClass = 'BelowNormal' } catch {}
  # ⚠ 짧은 이름(Rd 등)을 쓰면 안 돼요: rd 는 파일 지우기 명령(Remove-Item)의 별명이라 백업이 지워져요
  function Read-LbJson([string]$f) { $t = [IO.File]::ReadAllText($f, [Text.Encoding]::UTF8); if ($v7) { return ($t | ConvertFrom-Json -AsHashtable) }; return $js.DeserializeObject($t) }
  $pet = @{}; $days = 0; $bad = 0
  # 검진 기록: 번호 폴더의 index.json 마지막 날 이름
  foreach ($d in @(Get-ChildItem $ck -Directory -ErrorAction SilentlyContinue)) {
    try { $f = Join-Path $d.FullName 'index.json'; if (Test-Path $f) { $o = Read-LbJson $f; foreach ($k in @($o.Keys | Sort-Object)) { $n = "$($o[$k]['nm'])"; if ($n) { $pet["n$($d.Name)"] = $n } } } } catch { $bad++ }
  }
  # 백업: 하루에 마지막 것 하나씩, 옛날 것부터(이름을 고쳤으면 새 이름)
  $by = @{}; foreach ($f in @(Get-ChildItem $bk -File -Filter 'care-*.json' -ErrorAction SilentlyContinue | Sort-Object Name)) { if ($f.Name -match '^care-(\d{4}-\d{2}-\d{2})') { $by[$Matches[1]] = $f.FullName } }
  foreach ($dk in @($by.Keys | Sort-Object)) {
    try {
      $o = Read-LbJson $by[$dk]; $days++
      foreach ($seg in @('care_patients', 'checkup_patients', 'lab_fluid_patients', 'discharged_patients')) {
        $g = $o[$seg]; if (-not ($g -is [System.Collections.IDictionary])) { continue }
        foreach ($id in @($g.Keys)) { $p = $g[$id]; if (-not ($p -is [System.Collections.IDictionary])) { continue }; $n = "$($p['name'])"; if (-not $n) { continue }; $no = "$($p['chartNo'])" -replace '[^0-9A-Za-z-]', ''; if ($no) { $pet["n$no"] = $n } else { $pet["i$id"] = $n } }
      }
      $o = $null
    } catch { $bad++ }
  }
  # 이름만: 괄호 안은 버리고, 띄어쓰기·숫자·기호가 섞인 것(보호자 이름·메모가 붙었을 수 있음)은 통째로 안 써요
  $cnt = @{}
  foreach ($n in $pet.Values) { $n = ($n.Normalize() -replace '[\(\[（].*$', '').Trim(); if ($n -match '^([가-힣]{1,6}|[A-Za-z]{2,12})$' -and $n -notmatch '^(테스트|연습|이름|환자|미등록|무명|test|none|null)') { $cnt[$n] = 1 + [int]$cnt[$n] } }
  if ($cnt.Count) {
    $l = @($cnt.GetEnumerator() | Sort-Object @{ e = { $_.Value }; Descending = $true }, @{ e = { $_.Key } } | ForEach-Object { $_.Key + "`t" + $_.Value })
    New-Item -ItemType Directory -Force -Path (Split-Path $out) | Out-Null; [IO.File]::WriteAllText("$out.tmp", ($l -join "`n"), (New-Object Text.UTF8Encoding($false))); Move-Item "$out.tmp" $out -Force
  }
  return "$($cnt.Count)|$days|$bad"
}
function Lb-NamesTick {
  if ($script:LBJ) {
    if ($script:LBJ.State -eq 'Running' -or $script:LBJ.State -eq 'NotStarted') { return }
    $r = ''; try { $r = "$(@(Receive-Job $script:LBJ -ErrorAction Stop)[-1])" } catch { $r = '' }
    try { Remove-Job $script:LBJ -Force } catch {}; $script:LBJ = $null
    if ($r -match '^(\d+)\|(\d+)\|(\d+)$') { Log "🐾 로비 이름 목록 $($Matches[1])개 · 백업 $($Matches[2])일치$(if ($Matches[3] -ne '0') { ' · 못 읽은 파일 ' + $Matches[3] + '개' })" } else { Log '⚠ 로비 이름 목록을 만들지 못했어요(흔한 이름만 보여요)' }
    return
  }
  if ((Get-Date) -lt $script:LBJT.AddHours(1)) { return }
  if ((Test-Path $LBN) -and (Get-Item $LBN).LastWriteTime -gt (Get-Date).AddHours(-20)) { return }
  if (-not (Lb-Devs)) { return }   # 승인한 로비 태블릿이 있을 때만 만들어요
  $script:LBJT = Get-Date; $script:LBJ = Start-Job -ScriptBlock $LBJOB -ArgumentList $LBBK, (Join-Path $HOME_DIR 'checkup'), $LBN
}
# 첫 글자(초성 0~18 또는 영문 한 글자)가 같은 이름만 줘요. 첫 글자 없이는 아무것도 안 줘요 · 쌍자음은 홑자음과 같이
$LBSOFT = @{ 1 = 0; 4 = 3; 8 = 7; 10 = 9; 13 = 12 }
function Lb-First([string]$n) { $c = [int][char]$n[0] - 44032; if ($c -ge 0 -and $c -lt 11172) { $i = [int][Math]::Floor($c / 588); if ($LBSOFT.ContainsKey($i)) { $i = $LBSOFT[$i] }; return "$i" }; return $n.Substring(0, 1).ToLowerInvariant() }
function Lb-Names {
  if (-not (Test-Path $LBN)) { return @{} }
  $t = (Get-Item $LBN).LastWriteTimeUtc
  if ($null -eq $script:LBNC -or $script:LBNT -ne $t) {
    $h = @{}; foreach ($l in ([IO.File]::ReadAllText($LBN, [Text.Encoding]::UTF8) -split "`n")) { $n = $l.Split("`t")[0]; if ($n) { $k = Lb-First $n; if (-not $h.ContainsKey($k)) { $h[$k] = New-Object System.Collections.ArrayList }; [void]$h[$k].Add($n) } }
    $script:LBNC = $h; $script:LBNT = $t
  }
  return $script:LBNC
}
function Handle-LobAc($ctx) {
  if (-not (Lb-IsDev (Lb-Hash "$($ctx.Request.Headers['X-SB-Key'])"))) { Send-Resp $ctx 401 '{"ok":0,"err":"key"}'; return }
  $k = "$($ctx.Request.QueryString['k'])"; if ($k -cnotmatch '^(\d{1,2}|[a-z])$') { Send-Resp $ctx 400 '{"ok":0,"err":"k"}'; return }
  $a = @(); try { $h = Lb-Names; if ($h.ContainsKey($k)) { foreach ($n in @($h[$k] | Select-Object -First 300)) { $a += '"' + $n + '"' } } } catch {}
  Send-Resp $ctx 200 ('{"ok":1,"l":[' + ($a -join ',') + ']}')
}
function Handle-LobMe($ctx) {
  $h = Lb-Hash "$($ctx.Request.Headers['X-SB-Key'])"
  if (-not $h) { Send-Resp $ctx 401 '{"ok":0,"err":"key"}'; return }
  if (Lb-IsDev $h) { Send-Resp $ctx 200 '{"ok":1,"st":"ok"}'; return }
  foreach ($k in @($script:LBP.Keys)) { if ($script:LBP[$k].t -lt (Get-Date).AddMinutes(-3)) { $script:LBP.Remove($k) } }
  if (-not $script:LBP.ContainsKey($h)) {
    if ($script:LBP.Count -ge 10) { Send-Resp $ctx 429 '{"ok":0,"err":"many"}'; return }
    do { $c = "$(Get-Random -Minimum 100000 -Maximum 1000000)" } while (@($script:LBP.Values | Where-Object { $_.c -eq $c }).Count)
    $script:LBP[$h] = @{ c = $c; t = (Get-Date) }
  }
  $script:LBP[$h].t = Get-Date
  Send-Resp $ctx 200 ('{"ok":1,"st":"wait","code":"' + $script:LBP[$h].c + '"}')
}
function Handle-LobPost($ctx) {
  if (-not (Lb-IsDev (Lb-Hash "$($ctx.Request.Headers['X-SB-Key'])"))) { Send-Resp $ctx 401 '{"ok":0,"err":"key"}'; return }
  $o = $null; try { $o = (Read-Body $ctx.Request 40000) | ConvertFrom-Json } catch {}
  $id = ''; if ($o) { $id = "$($o.id)" }
  if ($id -notmatch '^[\w-]{12,40}$') { Send-Resp $ctx 400 '{"ok":0,"err":"json"}'; return }
  $f = Join-Path $LBR ($id + '.json'); $old = Rs-Read $f
  if ($o.del) {
    try { if ($old) { Remove-Item $f -Force; Log '↩ 로비에서 급한 알림을 취소했어요' } } catch { Send-Resp $ctx 500 '{"ok":0,"err":"save"}'; return }
    Send-Resp $ctx 200 '{"ok":1}'; return
  }
  $ty = "$($o.type)"; $nm = "$($o.name)".Trim(); $tel = "$($o.tel)"
  if (@('new', 're', 'vac', 'care') -notcontains $ty -or -not $nm -or ($tel -and $tel -notmatch '^\d{4}$')) { Send-Resp $ctx 400 '{"ok":0,"err":"json"}'; return }
  $at = Lb-Now; if ($old -and $old.at) { $at = [int64]$old.at }
  $rc = [bool]($old -and $old.rc); $rt = "$($o.route)"; $cnt = (-not $rc -and $LBROUTE -contains $rt)
  $p = @(('"id":"' + $id + '"'), ('"at":' + $at), ('"up":' + (Lb-Now)), ('"type":"' + $ty + '"'), ('"mode":"' + $(if ("$($o.mode)" -eq 'full') { 'full' } else { 'in' }) + '"'), ('"tel":"' + $tel + '"'))
  if ($rc -or $cnt) { $p += '"rc":1' }; if ($o.part) { $p += '"part":1' }
  foreach ($k in $LBSTR) { $v = $o.$k; if ("$v".Trim()) { $p += ('"' + $k + '":' + (Lb-S $v $(if ($k -eq 'name') { 20 } elseif (@('etc', 'med', 'hx') -contains $k) { 600 } else { 60 }))) } }
  foreach ($k in $LBARR) { $a = @(); foreach ($x in @($o.$k | Select-Object -First 20)) { if ("$x") { $a += (Lb-S $x 40) } }; if ($a.Count) { $p += ('"' + $k + '":[' + ($a -join ',') + ']') } }
  $c = @(); if ($o.c) { foreach ($k in $LBCND) { $v = $o.c.$k; if ("$v") { $c += ('"' + $k + '":' + (Lb-S $v 20)) } } }
  $p += ('"c":{' + ($c -join ',') + '}')
  try { Lb-Write $f ('{' + ($p -join ',') + '}') } catch { Log "⚠ 접수 저장 실패: $($_.Exception.Message)"; Send-Resp $ctx 500 '{"ok":0,"err":"save"}'; return }
  if ($cnt) {
    try {
      $d = (Get-Date).Date; $wk = $d.AddDays(-((([int]$d.DayOfWeek) + 6) % 7)).ToString('yyyyMMdd'); $all = @{}; $r = Rs-Read $LBRT
      if ($r) { foreach ($q in $r.PSObject.Properties) { $w = @{}; foreach ($z in $q.Value.PSObject.Properties) { $w[$z.Name] = [int]$z.Value }; $all[$q.Name] = $w } }
      if (-not $all.ContainsKey($wk)) { $all[$wk] = @{} }; $all[$wk][$rt] = [int]$all[$wk][$rt] + 1
      Lb-Write $LBRT ($all | ConvertTo-Json -Compress -Depth 4)
    } catch { Log '⚠ 알고 오신 길 횟수를 더하지 못했어요' }
  }
  $ug = @($o.urg | Where-Object { $_ -and $_ -ne '없어요' }).Count -gt 0
  Log "🛎 로비 접수$(if ($ug) { ' · 급함' })$(if ($old) { ' · 고침' })"; Send-Resp $ctx 200 '{"ok":1}'
}
function Handle-LobGet($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  $a = @(); foreach ($f in @(Get-ChildItem $LBR -File -Filter *.json -ErrorAction SilentlyContinue)) { try { $t = [IO.File]::ReadAllText($f.FullName, [Text.Encoding]::UTF8); if ($t.StartsWith('{') -and $t.EndsWith('}')) { $a += $t } } catch {} }
  $dv = @(); foreach ($l in @(Lb-Devs)) { $x = $l.Split("`t"); $dv += ('{"h":"' + $x[0].Substring(0, 12) + '","t":' + ($x[1] -replace '\D', '') + '}') }
  $pd = @(); foreach ($k in @($script:LBP.Keys)) { if ($script:LBP[$k].t -gt (Get-Date).AddMinutes(-1)) { $pd += ('"' + $script:LBP[$k].c + '"') } }
  $rt = '{}'; try { if (Test-Path $LBRT) { $rt = [IO.File]::ReadAllText($LBRT, [Text.Encoding]::UTF8) } } catch {}
  $nm = 0; try { foreach ($v in (Lb-Names).Values) { $nm += $v.Count } } catch {}
  Send-Resp $ctx 200 ('{"ok":1,"t":' + (Lb-Now) + ',"nm":' + $nm + ',"day":' + $LBDAY + ',"list":[' + ($a -join ',') + '],"dev":[' + ($dv -join ',') + '],"pend":[' + ($pd -join ',') + '],"route":' + $rt + '}')
}
function Handle-LobAct($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  $o = $null; try { $o = (Read-Body $ctx.Request 2000) | ConvertFrom-Json } catch {}
  $act = ''; if ($o) { $act = "$($o.act)" }
  try {
    if ($act -eq 'done' -or $act -eq 'undo') {
      $id = "$($o.id)"; $f = Join-Path $LBR ($id + '.json')
      if ($id -notmatch '^[\w-]{12,40}$' -or -not (Test-Path $f)) { Send-Resp $ctx 404 '{"ok":0,"err":"gone"}'; return }
      $t = [IO.File]::ReadAllText($f, [Text.Encoding]::UTF8) -replace '^\{"done":\d+,', '{'
      # 보고 있던 것보다 새 내용(기다리는 동안 한 문진)이 와 있으면 옮긴 것으로 안 쳐요
      if ($act -eq 'done') { $x = $t | ConvertFrom-Json; if ("$($o.up)" -ne "$($x.up)") { Send-Resp $ctx 409 '{"ok":0,"err":"new"}'; return }; $t = '{"done":' + (Lb-Now) + ',' + $t.Substring(1) }
      Lb-Write $f $t; Send-Resp $ctx 200 '{"ok":1}'; return
    }
    if ($act -eq 'ok') {
      foreach ($k in @($script:LBP.Keys)) { if ($script:LBP[$k].c -eq "$($o.code)") {
          $l = @(Lb-Devs) + @($k + "`t" + (Lb-Now)); Lb-Write $LBDV (($l -join "`r`n") + "`r`n"); $script:LBP.Remove($k); Log '🛎 로비 태블릿을 승인했어요'; Send-Resp $ctx 200 '{"ok":1}'; return } }
      Send-Resp $ctx 404 '{"ok":0,"err":"gone"}'; return
    }
    if ($act -eq 'rm' -and "$($o.h)" -match '^[0-9a-f]{12}$') {
      $l = @(Lb-Devs | Where-Object { -not $_.StartsWith("$($o.h)") }); Lb-Write $LBDV (($l -join "`r`n") + "`r`n"); Log '🛎 로비 태블릿 승인을 뺐어요'; Send-Resp $ctx 200 '{"ok":1}'; return
    }
  } catch { Log "⚠ 로비 접수 처리 실패: $($_.Exception.Message)"; Send-Resp $ctx 500 '{"ok":0,"err":"save"}'; return }
  Send-Resp $ctx 400 '{"ok":0,"err":"act"}'
}
function Handle-Ctx($ctx) {
  $req = $ctx.Request; $path = $req.Url.AbsolutePath.TrimEnd('/')
  if ($req.HttpMethod -eq 'OPTIONS') { Send-Resp $ctx 204 ''; return }
  if ($req.HttpMethod -eq 'GET' -and $path -eq '/ping') {
    Send-Resp $ctx 200 ('{"ok":1,"v":"' + $VER + '","t":' + [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() + '}'); return
  }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/photo') { Handle-Photo $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/rxpic') { Handle-RxPic $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/video') { Handle-Video $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/rx') { Handle-RxPost $ctx; return }
  if ($req.HttpMethod -eq 'GET' -and $path -eq '/rx') { Handle-RxGet $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/rx/hb') { Handle-RxHb $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/rx/del') { Handle-RxDel $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/rx/start') { Handle-RxStart $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/rx/done') { Handle-RxDone $ctx; return }
  if ($req.HttpMethod -eq 'GET' -and $path -eq '/chr') { Handle-ChrGet $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/chr') { Handle-ChrPost $ctx; return }
  if ($req.HttpMethod -eq 'GET' -and $path -eq '/iv') { Handle-IvGet $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/iv') { Handle-IvPost $ctx; return }
  if ($req.HttpMethod -eq 'GET' -and $path -eq '/fee') { Handle-FeeGet $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/fee') { Handle-FeePost $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/rx/used') { Handle-RxUsed $ctx; return }
  if ($path -eq '/lob' -or $path.StartsWith('/lob/')) {
    Lb-Clean
    if ($req.HttpMethod -eq 'GET' -and $path -eq '/lob/me') { Handle-LobMe $ctx; return }
    if ($req.HttpMethod -eq 'GET' -and $path -eq '/lob/ac') { Handle-LobAc $ctx; return }
    if ($req.HttpMethod -eq 'POST' -and $path -eq '/lob') { Handle-LobPost $ctx; return }
    if ($req.HttpMethod -eq 'GET' -and $path -eq '/lob') { Handle-LobGet $ctx; return }
    if ($req.HttpMethod -eq 'POST' -and $path -eq '/lob/act') { Handle-LobAct $ctx; return }
  }
  Send-Resp $ctx 404 '{"ok":0,"err":"not found"}'
}

# 다시 켤 때 앞 프로그램이 아직 문을 잡고 있을 수 있어 몇 번 더 해 봐요
$lerr = $null
for ($i = 0; $i -lt 10; $i++) {
  $L = New-Object System.Net.HttpListener; $L.Prefixes.Add($cfg.prefix)
  try { $L.Start(); $lerr = $null; break } catch { $lerr = $_; try { $L.Close() } catch {}; Start-Sleep -Seconds 1 }
}
if ($lerr) {
  Log "⚠ 문을 열지 못했어요 ($($cfg.prefix)): $($lerr.Exception.Message) · recv-setup.bat 을 관리자 권한으로 실행했는지 확인하세요"
  try { $script:MTX.ReleaseMutex() } catch {}; exit 1
}
Log "📡 직접 받기 문 열림 $($cfg.prefix) · 허용 출처 $($cfg.origin) · $VER"
Rx-Back
$t0 = Get-Date; $lastUp = Get-Date; $pend = $null
while ($L.IsListening) {
  if ($MaxSec -gt 0 -and ((Get-Date) - $t0).TotalSeconds -ge $MaxSec) { break }
  try {
    if (-not $pend) { $pend = $L.GetContextAsync() }
    $ws = @($pend); foreach ($e in $script:RV.ToArray()) { $ws += $e.task }
    $ms = 2000; if ($script:BKPS -or $script:BKQ.Count -gt 0) { $ms = 200 }
    [void][Threading.Tasks.Task]::WaitAny([Threading.Tasks.Task[]]$ws, [int]$ms)
    if ($pend.IsCompleted) { $ctx = $pend.Result; $pend = $null; try { Handle-Ctx $ctx } catch { Log "요청 처리 실패: $($_.Exception.Message)"; try { $ctx.Response.Abort() } catch {} } }
  } catch { Log "문 확인 실패: $($_.Exception.Message)"; $pend = $null; Start-Sleep -Seconds 1 }
  try { Rv-Tick } catch { Log "받기 확인 실패: $($_.Exception.Message)" }
  try { Bk-Tick } catch { Log "복사 확인 실패: $($_.Exception.Message)" }
  try { Lb-Clean } catch {}
  try { Lb-NamesTick } catch {}
  if (-not $NoUpdate -and ((Get-Date) - $lastUp).TotalMinutes -ge 60 -and -not (Is-Busy)) { $lastUp = Get-Date; Try-Update -Live }
  if ($TestHome -and (Test-Path (Join-Path $TestHome 'restart-now'))) { Remove-Item (Join-Path $TestHome 'restart-now') -Force; [void](Rx-Keep); break }   # 시험용: 새 버전 받고 다시 켜기 흉내
}
try { $L.Stop() } catch {}
Log '직접 받기 문 닫힘'
