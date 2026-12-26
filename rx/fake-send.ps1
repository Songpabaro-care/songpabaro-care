# [SB-RX-FAKE] 가짜 처방 보내기 (시험용) — 진짜 처방전·환자 정보가 하나도 없는 가짜 처방을 서버 PC로 보내요.
# 부품(엿보기 선)이 오기 전에 약장 앞 PC·태블릿의 💊 처방 화면에서 화면·소리·경고·묶기·삭제를 눈으로 확인하는 용도예요.
# 쓰는 법 (진료실 PC나 아무 PC에서):
#   powershell -NoProfile -ExecutionPolicy Bypass -File fake-send.ps1 -Case normal
#   Case:  normal = 정상 처방 1장 · warn = 용량이 너무 많은 약이 든 처방 · again = normal 을 한 번 더 출력(같은 처방 묶음 "2번 출력됨")
#          fix = warn 을 고쳐서 다시 출력(같은 환자의 다른 장 → 탭 2개) · cat = 고양이 처방 · all = 위 순서로 전부(2초 간격)
#   주소·비밀글자는 %APPDATA%\songpabaro-rx\send.txt (url=, key=) 에서 읽어요. 직접 주려면 -Url https://photo.baroah.co.kr:8443/rx -Key 글자
#   -Hb 를 붙이면 "읽기 프로그램이 살아 있어요" 신호도 한 번 보내요(처방 화면의 빨간 안내가 사라져요)
param([string]$Case = 'normal', [string]$Url = '', [string]$Key = '', [switch]$Hb)
$ErrorActionPreference = 'Stop'
$SENDF = if ($env:APPDATA) { Join-Path $env:APPDATA 'songpabaro-rx\send.txt' } else { '' }
try { if ($SENDF -and (Test-Path $SENDF)) { foreach ($ln in ([IO.File]::ReadAllText($SENDF, [Text.Encoding]::UTF8) -split "`r?`n")) {
  if (-not $Url -and $ln -match '^\s*url\s*=\s*(\S+)') { $Url = $Matches[1] }
  if (-not $Key -and $ln -match '^\s*key\s*=\s*(\S+)') { $Key = $Matches[1] } } } } catch {}
if (-not $Url -or -not $Key) { Write-Host '주소(url)와 비밀글자(key)가 없어요. send.txt 에 적거나 -Url -Key 로 알려 주세요.'; exit 2 }
function Js([string]$s) { return '"' + ($s -replace '\\', '\\' -replace '"', '\"') + '"' }
function Post([string]$u, [string]$json) {
  $wc = New-Object Net.WebClient
  $wc.Headers['Content-Type'] = 'application/json; charset=utf-8'; $wc.Headers['X-SB-Key'] = $Key
  [void]$wc.UploadData($u, 'POST', [Text.Encoding]::UTF8.GetBytes($json))
}
# 약 한 줄: 이름, 단위, 용량(mg/kg), 총량(mg), 알 수, 하루 횟수, 총 횟수, 경로
function Rx([string]$no, [string]$ow, [string]$t, [string]$sp, [string]$bw, [string]$days, $items) {
  $sig = "$t|$sp|$bw|$days"; foreach ($it in $items) { $sig += '|' + ($it -join '~') }
  $hb = [Security.Cryptography.SHA1]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($sig))
  $id = (($hb | ForEach-Object { $_.ToString('x2') }) -join '').Substring(0, 12)
  $j = '{"id":' + (Js $id) + ',"no":' + (Js $no) + ',"nm":' + (Js $(if ($no -eq '90001') { '초코' } else { '나비' })) + ',"ow":' + (Js $ow) + ',"t":' + (Js $t) + ',"sp":' + (Js $sp) + ',"sx":"Castrated Male","age":"7Y","bw":' + $bw + ',"days":' + $days + ',"items":['
  $first = $true
  foreach ($it in $items) {
    if (-not $first) { $j += ',' }; $first = $false
    $j += '{"n":' + (Js $it[0]) + ',"u":' + (Js $it[1]) + ',"q":' + $it[2] + ',"qt":' + $it[3] + ',"ea":' + $it[4] + ',"dy":' + $it[5] + ',"tt":' + $it[6] + ',"rt":' + (Js $it[7]) + '}'
  }
  return $j + '],"v":"fake"}'
}
$now = Get-Date; $T1 = $now.ToString('yyyy-MM-ddTHH:mm:ss'); $T2 = $now.AddMinutes(2).ToString('yyyy-MM-ddTHH:mm:ss')
$ceph = @('Cephalexin 500mg', 'mg/kg', '20', '520', '1.04', '2', '10', 'PO')
$pred = @('Prednisolone 5mg', 'mg/kg', '0.5', '13', '2.6', '1', '5', 'PO')
$famoBad = @('Famotidine 20mg', 'mg/kg', '3', '156', '7.8', '2', '10', 'PO')
$famoOk = @('Famotidine 20mg', 'mg/kg', '0.5', '26', '1.3', '2', '10', 'PO')
$cases = @{
  normal = { Rx '90001' '김○수' $T1 'Canine' '5.2' '5' @($ceph, $pred) }
  warn   = { Rx '90001' '김○수' $T1 'Canine' '5.2' '5' @($ceph, $famoBad) }
  again  = { Rx '90001' '김○수' $T1 'Canine' '5.2' '5' @($ceph, $pred) }
  fix    = { Rx '90001' '김○수' $T2 'Canine' '5.2' '5' @($ceph, $famoOk) }
  cat    = { Rx '90002' '이○' $T1 'Feline' '3.4' '3' @(, @('Cephalexin 500mg', 'mg/kg', '20', '204', '0.41', '2', '6', 'PO')) }   # 약이 하나뿐이면 앞에 쉼표가 있어야 해요(없으면 글자들로 흩어져 서버 PC가 400 으로 거절)
}
if ($Hb -or $Case -eq 'all') { Post ($Url.TrimEnd('/') + '/hb') '{"st":"ok","v":"fake"}'; Write-Host '신호(hb) 보냄' }
$run = if ($Case -eq 'all') { @('normal', 'again', 'warn', 'fix', 'cat') } else { @($Case) }
foreach ($c in $run) {
  if (-not $cases.ContainsKey($c)) { Write-Host "모르는 Case 예요: $c (normal warn again fix cat all)"; exit 2 }
  Post $Url (& $cases[$c]); Write-Host "보냄: $c"
  if ($run.Count -gt 1) { Start-Sleep -Seconds 2 }
}
