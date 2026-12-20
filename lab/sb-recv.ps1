# [SB-RECV] 송파바로 서버 PC 직접 받기 문 (/ping 연결 시험 · /photo 환축 사진 받기 · /video 환축 동영상 받기 · /rx 처방전 받기)
# 폰이 Firebase를 거치지 않고 병원 안에서 서버 PC로 바로 보내는 길의 문이에요. sb-lab.ps1 과 따로 돌아요(한쪽이 멈춰도 서로 영향 없음).
# 설정 파일 %APPDATA%\songpabaro-lab\recv.txt (없으면 기본값): prefix=https://+:8443/  origin=https://songpabaro-care.github.io
param([string]$Prefix = '', [string]$Origin = '', [string]$RxKey = '', [int]$MaxSec = 0, [switch]$NoUpdate, [string]$TestHome = '', [switch]$TestAuth)
$ErrorActionPreference = 'Continue'
try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12 } catch {}
$DBU = 'https://songpabaro-default-rtdb.asia-southeast1.firebasedatabase.app'
$HOME_DIR = if ($TestHome) { $TestHome } else { 'C:\songpabaro-lab' }
$PHD = Join-Path $HOME_DIR 'photo'
$PH_SHARE = '\\192.168.0.200\Public\환축사진'; $PH_ARCH = 'X:\환축사진백업'   # sb-lab.ps1 과 같은 값(둘 다 같이 바꿔야 해요)
if ($TestHome) { $PH_SHARE = ''; $PH_ARCH = Join-Path $TestHome 'arch' }
$VER = '2026-12-20-b'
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
function Try-Update {
  try {
    $tmp = Join-Path ([IO.Path]::GetTempPath()) 'sb-recv.new.ps1'
    Invoke-WebRequest -UseBasicParsing -Uri ($UPURL + '?v=' + [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()) -OutFile $tmp -TimeoutSec 30
    if ((Get-Item $tmp).Length -lt 1500) { return }
    if ([IO.File]::ReadAllText($tmp, [Text.Encoding]::UTF8) -notmatch '\[SB-RECV\]') { return }
    if ((Get-FileHash $tmp -Algorithm SHA256).Hash -eq (Get-FileHash $SELF -Algorithm SHA256).Hash) { return }
    $perr = $null; $ptok = $null
    [void][System.Management.Automation.Language.Parser]::ParseFile($tmp, [ref]$ptok, [ref]$perr)
    if ($perr -and $perr.Count -gt 0) { Log "⚠ 새 버전에 문법 오류가 있어 업데이트를 건너뛰어요: $($perr[0].Message)"; return }
    Copy-Item $tmp $SELF -Force; Log '새 버전을 받았어요 · 다시 시작합니다'; Restart-Self
  } catch { Log "업데이트 확인 실패: $($_.Exception.Message)" }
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
  if ($PH_ARCH) { try { $ad = Join-Path $PH_ARCH $tt.ToString('yyyyMMdd'); New-Item -ItemType Directory -Force -Path $ad | Out-Null; Copy-Item -Path $f -Destination (Join-Path $ad ($dn + '_' + (Split-Path $f -Leaf))) -Force } catch { Log "⚠ 사진 백업 복사 실패 ($PH_ARCH): $($_.Exception.Message)" } }
  if ($PH_SHARE) { try { New-Item -ItemType Directory -Force -Path $PH_SHARE | Out-Null; Copy-Item -Path $f -Destination (Join-Path $PH_SHARE ($dn + '_' + $tt.ToString('yyyyMMdd_HHmmss') + '_' + $sq.ToString('00') + '_' + $id + '.jpg')) -Force } catch { Log "⚠ 공용 폴더에 사진 복사 실패 ($PH_SHARE): $($_.Exception.Message)" } }
  Log "📷 #$no 사진 보관 ($([int]($b.Length / 1024))KB · 직접)"
}
function Handle-Photo($ctx) {
  $req = $ctx.Request
  if (-not (Dev-Ok ($req.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  if ($req.ContentLength64 -le 0 -or $req.ContentLength64 -gt 6000000) { Send-Resp $ctx 413 '{"ok":0,"err":"size"}'; return }
  $m = $null; try { $m = [uri]::UnescapeDataString($req.Headers['X-SB-Meta']) | ConvertFrom-Json } catch {}
  if (-not $m) { Send-Resp $ctx 400 '{"ok":0,"err":"meta"}'; return }
  $ms = New-Object IO.MemoryStream; $req.InputStream.CopyTo($ms); $b = $ms.ToArray()
  if ($b.Length -lt 4 -or $b[0] -ne 0xFF -or $b[1] -ne 0xD8) { Send-Resp $ctx 415 '{"ok":0,"err":"jpeg"}'; return }
  try { Save-Photo $b $m } catch { Log "⚠ 사진 보관 실패: $($_.Exception.Message)"; Send-Resp $ctx 500 '{"ok":0,"err":"save"}'; return }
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
  if ($PH_ARCH) { try { $ad = Join-Path $PH_ARCH $tt.ToString('yyyyMMdd'); New-Item -ItemType Directory -Force -Path $ad | Out-Null; Copy-Item -Path $f -Destination (Join-Path $ad ($dn + '_' + (Split-Path $f -Leaf))) -Force } catch { Log "⚠ 동영상 백업 복사 실패: $($_.Exception.Message)" } }
  if ($PH_SHARE) { try { New-Item -ItemType Directory -Force -Path $PH_SHARE | Out-Null; Copy-Item -Path $f -Destination (Join-Path $PH_SHARE ($dn + '_' + $tt.ToString('yyyyMMdd_HHmmss') + '_' + $sq.ToString('00') + '_' + $id + '.' + $ext)) -Force } catch { Log "⚠ 공용 폴더에 동영상 복사 실패: $($_.Exception.Message)" } }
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
  try {
    $fs = [IO.File]::Create($tmp); try { $req.InputStream.CopyTo($fs) } finally { $fs.Close() }
    $h = New-Object byte[] 12; $rs = [IO.File]::OpenRead($tmp); try { [void]$rs.Read($h, 0, 12) } finally { $rs.Close() }
    $isMp4 = ($h[4] -eq 0x66 -and $h[5] -eq 0x74 -and $h[6] -eq 0x79 -and $h[7] -eq 0x70)   # 'ftyp'
    $isWebm = ($h[0] -eq 0x1A -and $h[1] -eq 0x45 -and $h[2] -eq 0xDF -and $h[3] -eq 0xA3)
    if (($ext -eq 'mp4' -and -not $isMp4) -or ($ext -eq 'webm' -and -not $isWebm)) { Remove-Item $tmp -Force -ErrorAction SilentlyContinue; Send-Resp $ctx 415 '{"ok":0,"err":"format"}'; return }
    Save-Video $tmp $m $ext
  } catch { Log "⚠ 동영상 보관 실패: $($_.Exception.Message)"; try { Remove-Item $tmp -Force -ErrorAction SilentlyContinue } catch {}; Send-Resp $ctx 500 '{"ok":0,"err":"save"}'; return }
  Send-Resp $ctx 200 '{"ok":1}'
}
# ---------- 처방전 받기 (/rx) · 진료실 PC의 처방 읽기 프로그램(rx/sb-rx.ps1)이 보낸 처방을 모아 두고, 승인된 기기(처방 화면)가 가져가요 ----------
# 병원 안에서만 오가요(Firebase 안 거침). 메모리에만 두고 디스크에 안 써요 · 이 프로그램을 껐다 켜면 비어요 · 24시간 지나면 자동으로 지워요.
# 보내는 쪽 비밀글자: recv.txt 의 rxkey=글자 (읽기 프로그램 send.txt 의 key= 와 같아야 해요). 비워 두면 /rx 는 아무도 못 보내요.
$script:RXQ = New-Object System.Collections.ArrayList   # 항목: @{ q = 번호; at = 받은 시각; raw = 처방 JSON 한 줄 }
$script:RXSEQ = 0
function Rx-Clean { $lim = (Get-Date).AddHours(-24); foreach ($e in @($script:RXQ.ToArray())) { if ($e.at -lt $lim) { [void]$script:RXQ.Remove($e) } } }
function Read-Body($req, [int]$max) {
  if ($req.ContentLength64 -gt $max) { return $null }
  $sr = New-Object IO.StreamReader($req.InputStream, [Text.Encoding]::UTF8); $t = $sr.ReadToEnd(); $sr.Close(); return $t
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
  Log "📄 처방 받음 · 약 $(@($o.items).Count)개 (대기 $($script:RXQ.Count)장)"
  Send-Resp $ctx 200 ('{"ok":1,"q":' + $script:RXSEQ + '}')
}
function Handle-RxGet($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  Rx-Clean
  $p = @(); foreach ($e in $script:RXQ.ToArray()) { $p += ('{"q":' + $e.q + ',"at":' + ([DateTimeOffset]$e.at).ToUnixTimeMilliseconds() + ',"r":' + $e.raw + '}') }
  Send-Resp $ctx 200 ('{"ok":1,"list":[' + ($p -join ',') + ']}')
}
function Handle-RxDel($ctx) {
  if (-not (Dev-Ok ($ctx.Request.Headers['X-SB-Token']))) { Send-Resp $ctx 401 '{"ok":0,"err":"auth"}'; return }
  $t = Read-Body $ctx.Request 5000; $o = $null; try { $o = $t | ConvertFrom-Json } catch {}
  if (-not $o -or -not $o.q) { Send-Resp $ctx 400 '{"ok":0,"err":"json"}'; return }
  $del = @{}; foreach ($x in @($o.q)) { $del["$x"] = 1 }
  $n = 0; foreach ($e in @($script:RXQ.ToArray())) { if ($del.ContainsKey("$($e.q)")) { [void]$script:RXQ.Remove($e); $n++ } }
  Log "🗑 처방 $n장 지움 (대기 $($script:RXQ.Count)장)"
  Send-Resp $ctx 200 ('{"ok":1,"n":' + $n + '}')
}
function Handle-Ctx($ctx) {
  $req = $ctx.Request; $path = $req.Url.AbsolutePath.TrimEnd('/')
  if ($req.HttpMethod -eq 'OPTIONS') { Send-Resp $ctx 204 ''; return }
  if ($req.HttpMethod -eq 'GET' -and $path -eq '/ping') {
    Send-Resp $ctx 200 ('{"ok":1,"v":"' + $VER + '","t":' + [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() + '}'); return
  }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/photo') { Handle-Photo $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/video') { Handle-Video $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/rx') { Handle-RxPost $ctx; return }
  if ($req.HttpMethod -eq 'GET' -and $path -eq '/rx') { Handle-RxGet $ctx; return }
  if ($req.HttpMethod -eq 'POST' -and $path -eq '/rx/del') { Handle-RxDel $ctx; return }
  Send-Resp $ctx 404 '{"ok":0,"err":"not found"}'
}

$L = New-Object System.Net.HttpListener
$L.Prefixes.Add($cfg.prefix)
try { $L.Start() } catch {
  Log "⚠ 문을 열지 못했어요 ($($cfg.prefix)): $($_.Exception.Message) · recv-setup.bat 을 관리자 권한으로 실행했는지 확인하세요"
  try { $script:MTX.ReleaseMutex() } catch {}; exit 1
}
Log "📡 직접 받기 문 열림 $($cfg.prefix) · 허용 출처 $($cfg.origin) · $VER"
$t0 = Get-Date; $lastUp = Get-Date; $pend = $null
while ($L.IsListening) {
  if ($MaxSec -gt 0 -and ((Get-Date) - $t0).TotalSeconds -ge $MaxSec) { break }
  try {
    if (-not $pend) { $pend = $L.GetContextAsync() }
    if ($pend.Wait(2000)) { $ctx = $pend.Result; $pend = $null; try { Handle-Ctx $ctx } catch { Log "요청 처리 실패: $($_.Exception.Message)"; try { $ctx.Response.Abort() } catch {} } }
  } catch { Log "문 확인 실패: $($_.Exception.Message)"; $pend = $null; Start-Sleep -Seconds 1 }
  if (-not $NoUpdate -and ((Get-Date) - $lastUp).TotalMinutes -ge 60) { $lastUp = Get-Date; Try-Update }
}
try { $L.Stop() } catch {}
Log '직접 받기 문 닫힘'
