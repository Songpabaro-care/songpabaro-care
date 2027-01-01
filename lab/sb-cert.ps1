# 송파바로 직접 받기용 https 인증서 (Let's Encrypt, Cloudflare DNS 인증) 받기·갱신·묶기
# 처음 한 번: cert-setup.bat 을 관리자 권한으로 실행 (토큰 입력 1번)
# 매일 새벽 자동: -Renew (만료 30일 전부터 갱신 → 새 인증서를 8443에 다시 묶기)
param([switch]$Renew)
$ErrorActionPreference = 'Stop'
$DOMAIN = 'photo.baroah.co.kr'
$IPPORT = '0.0.0.0:8443'
$APPID  = '{d1f6a2c0-5b7e-4c1a-9a55-0c0e4b1a7e21}'
$ROOT   = 'C:\songpabaro-lab'
$env:POSHACME_HOME = Join-Path $ROOT 'acme'
$LOG = Join-Path $ROOT 'cert-log.txt'
if (-not (Test-Path $ROOT)) { New-Item -ItemType Directory -Path $ROOT | Out-Null }
function Log([string]$m) { $l = "$(Get-Date -Format 'MM-dd HH:mm:ss')  $m"; Write-Host $l; try { Add-Content -Path $LOG -Value $l -Encoding UTF8 } catch {} }
function Bound-Hash { try { $o = (netsh http show sslcert ipport=$IPPORT | Out-String); if ($o -match '([0-9a-fA-F]{40})') { return $Matches[1].ToLower() } } catch {}; return '' }
function Bind([string]$thumb) {
  $t = $thumb.ToLower()
  if ((Bound-Hash) -eq $t) { Log "이미 이 인증서가 묶여 있어요 ($t)"; return }
  # 새 인증서를 정말 쓸 수 있는지 먼저 보고 바꿔요 (1/2, 예전엔 옛 것을 먼저 지워서 새 것에 문제가 있으면 사진·처방이 모두 안 됐음)
  $c = Get-Item "Cert:\LocalMachine\My\$t" -ErrorAction SilentlyContinue
  if (-not $c) { throw '새 인증서가 이 PC 저장소에 없어요 · 지금 쓰던 인증서는 그대로 뒀어요' }
  if (-not $c.HasPrivateKey) { throw '새 인증서에 개인 키가 없어요 · 지금 쓰던 인증서는 그대로 뒀어요' }
  if ($c.NotAfter -lt (Get-Date).AddDays(1) -or $c.NotBefore -gt (Get-Date)) { throw "새 인증서 날짜가 맞지 않아요 (만료 $($c.NotAfter)) · 지금 쓰던 인증서는 그대로 뒀어요" }
  $old = Bound-Hash
  netsh http delete sslcert ipport=$IPPORT | Out-Null
  $r = (netsh http add sslcert ipport=$IPPORT certhash=$t appid=$APPID | Out-String)
  if ((Bound-Hash) -eq $t) { Log "✔ 8443에 인증서를 묶었어요 ($t)"; return }
  if ($old) {
    netsh http delete sslcert ipport=$IPPORT | Out-Null
    netsh http add sslcert ipport=$IPPORT certhash=$old appid=$APPID | Out-Null
    if ((Bound-Hash) -eq $old) { Log '↩ 새 인증서를 묶지 못해 쓰던 인증서로 되돌렸어요' } else { Log '⚠ 쓰던 인증서로도 되돌리지 못했어요 · cert-setup.bat 을 다시 실행해 주세요' }
  }
  throw "묶기 실패: $r"
}
try {
  $adm = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
  if (-not $adm) { throw '관리자 권한이 필요해요. cert-setup.bat 을 우클릭 → 관리자 권한으로 실행' }
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  if (-not (Get-Module -ListAvailable -Name Posh-ACME)) {
    Log 'Posh-ACME 설치 중 (PowerShell 갤러리, 처음 한 번)'
    try { Install-PackageProvider -Name NuGet -MinimumVersion 2.8.5.201 -Force -Scope AllUsers | Out-Null } catch {}
    Install-Module -Name Posh-ACME -Scope AllUsers -Force -AllowClobber
  }
  Import-Module Posh-ACME
  Set-PAServer LE_PROD
  if ($Renew) {
    Log '갱신 확인'
    try { Submit-Renewal | Out-Null } catch { Log "갱신 확인 중 오류: $($_.Exception.Message)" }
    $c = Get-PACertificate
    if (-not $c) { throw '받아 둔 인증서가 없어요 (cert-setup.bat 먼저)' }
    try { Install-PACertificate -PACertificate $c | Out-Null } catch { Log "인증서 저장소 넣기 오류: $($_.Exception.Message)" }
    Bind $c.Thumbprint
    Log "만료: $($c.NotAfter)"
  } else {
    Write-Host ''
    Write-Host " 인증서를 받을 주소: $DOMAIN"
    Write-Host ' Cloudflare 에서 만든 API 토큰(baroah.co.kr DNS 편집 권한)을 붙여 넣고 Enter (화면에 안 보여요)'
    $tok = Read-Host -AsSecureString ' 토큰'
    $mail = Read-Host ' 인증서 만료 안내를 받을 이메일'
    if (-not $mail) { throw '이메일이 필요해요' }
    Log "인증서 받는 중 ($DOMAIN)"
    $c = New-PACertificate $DOMAIN -AcceptTOS -Contact $mail -Plugin Cloudflare -PluginArgs @{ CFToken = $tok } -Install
    if (-not $c) { $c = Get-PACertificate }
    if (-not $c) { throw '인증서를 받지 못했어요' }
    try { Set-PAOrder $DOMAIN -Install | Out-Null } catch {}
    Bind $c.Thumbprint
    Log "만료: $($c.NotAfter)"
    $self = Join-Path $ROOT 'sb-cert.ps1'
    if ($PSCommandPath -and ($PSCommandPath -ne $self)) { Copy-Item -Path $PSCommandPath -Destination $self -Force }
    $user = "$env:USERDOMAIN\$env:USERNAME"
    $cmd = 'powershell.exe -NoProfile -ExecutionPolicy Bypass -File "' + $self + '" -Renew'
    $o = (schtasks /create /f /sc daily /st 03:30 /tn "SongpaBaro CERT renew" /tr $cmd /rl HIGHEST /ru $user /it 2>&1 | Out-String)
    if ($LASTEXITCODE -eq 0) { Log '✔ 매일 03:30 자동 갱신 예약 (이 계정이 로그인돼 있을 때 돌아요)' } else { Log "⚠ 자동 갱신 예약 실패: $o" }
    Write-Host ''
    Write-Host ' 끝났어요. 이제 recv-setup.bat 을 관리자 권한으로 실행하고 앱 설정에서 직접 연결 시험을 눌러 보세요.'
  }
} catch {
  Log "⚠ 오류: $($_.Exception.Message)"
  if (-not $Renew) { Write-Host ''; Write-Host ' 이 창 사진을 보내 주세요.' }
  exit 1
}
