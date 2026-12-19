# [SB-RECV] 송파바로 서버 PC 직접 받기 문 (1차: 연결 시험 /ping 만)
# 폰이 Firebase를 거치지 않고 병원 안에서 서버 PC로 바로 보내는 길의 문이에요. sb-lab.ps1 과 따로 돌아요(한쪽이 멈춰도 서로 영향 없음).
# 설정 파일 %APPDATA%\songpabaro-lab\recv.txt (없으면 기본값): prefix=https://+:8443/  origin=https://songpabaro-care.github.io
param([string]$Prefix = '', [string]$Origin = '', [int]$MaxSec = 0, [switch]$NoUpdate)
$ErrorActionPreference = 'Continue'
$VER = '2026-12-19-a'
$SELF = $MyInvocation.MyCommand.Path
$DIR = if ($env:APPDATA) { Join-Path $env:APPDATA 'songpabaro-lab' } else { Join-Path $HOME '.songpabaro-lab' }
New-Item -ItemType Directory -Force -Path $DIR | Out-Null
$LOGF = Join-Path $DIR 'recv-log.txt'
$UPURL = 'https://songpabaro-care.github.io/songpabaro-care/lab/sb-recv.ps1'
function Log([string]$m) { $l = "$(Get-Date -Format 'MM-dd HH:mm:ss')  $m"; Write-Host $l; try { Add-Content -Path $LOGF -Value $l -Encoding UTF8 } catch {} }
try { if ((Test-Path $LOGF) -and (Get-Item $LOGF).Length -gt 1MB) { Move-Item $LOGF (Join-Path $DIR 'recv-log.old.txt') -Force } } catch {}

# 설정: 매개변수 > recv.txt > 기본값
$cfg = @{ prefix = 'https://+:8443/'; origin = 'https://songpabaro-care.github.io' }
try { $cf = Join-Path $DIR 'recv.txt'; if (Test-Path $cf) { foreach ($ln in ([IO.File]::ReadAllText($cf, [Text.Encoding]::UTF8) -split "`r?`n")) { if ($ln -match '^\s*(prefix|origin)\s*=\s*(\S+)\s*$') { $cfg[$Matches[1]] = $Matches[2] } } } } catch {}
if ($Prefix) { $cfg.prefix = $Prefix }; if ($Origin) { $cfg.origin = $Origin }
if (-not $cfg.prefix.EndsWith('/')) { $cfg.prefix += '/' }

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
      $r.Headers['Access-Control-Allow-Headers'] = 'Content-Type, X-SB-Token, X-SB-Meta'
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
function Handle-Ctx($ctx) {
  $req = $ctx.Request; $path = $req.Url.AbsolutePath.TrimEnd('/')
  if ($req.HttpMethod -eq 'OPTIONS') { Send-Resp $ctx 204 ''; return }
  if ($req.HttpMethod -eq 'GET' -and $path -eq '/ping') {
    Send-Resp $ctx 200 ('{"ok":1,"v":"' + $VER + '","t":' + [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() + '}'); return
  }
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
