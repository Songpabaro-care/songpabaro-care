# [SB-RX] 처방전 읽기
# 인투벳이 단말기(KIS-1410)로 보내는 처방전 글자를 "엿보기 전용 포트"에서 받아, 약 이름·용량으로 나눠 이 PC 에 기록해요.
#  - 읽기만 해요: 인투벳이 쓰는 COM 포트(COM3)는 절대 열지 않아요. 엿보기용 변환기의 포트(예: COM4)만 열어요.
#  - 보호자 이름은 읽자마자 가운데를 가려요(김철수→김○수). 전체 보호자 이름·고객 번호·담당의는 기록하지 않아요.
#    남기는 것: 동물 번호(화면에서 환자를 찾는 용)·동물 이름(처방 화면 카드·사진 파일 이름용)·가린 보호자 이름·처방 시각·종·성별·나이·체중·처방 일수·약·같은 처방 묶음용 id.
#    화면에 뜨는 처방은 [다 지었어요]/삭제를 누르면 지우고, 안 눌러도 하루 뒤 지워요. 서버 PC에는 이름을 뺀 약 처방 이력이 따로 계속 남아요(rx-history).
#  - 기록: %APPDATA%\songpabaro-rx\rx-log.jsonl (한 줄에 처방전 하나)
# 쓰는 법:  powershell -NoProfile -ExecutionPolicy Bypass -File sb-rx.ps1            (포트는 알아서 찾아요 · 못 찾으면 send.txt 에 port=COM4)
#          powershell -NoProfile -ExecutionPolicy Bypass -File sb-rx.ps1 -Port COM4
# 시험(파일에서 읽기):  ... -File sb-rx.ps1 -File 샘플.bin -Out 결과.jsonl
param([string]$Port = '', [int]$Baud = 9600, [string]$File = '', [string]$Out = '', [string]$Send = '', [string]$Key = '', [switch]$NoUpdate)
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$VER = '2027-01-02-a'
$SELF = $MyInvocation.MyCommand.Path
$UPURL = 'https://songpabaro-care.github.io/songpabaro-care/rx/sb-rx.ps1'
try { [Text.Encoding]::RegisterProvider([Text.CodePagesEncodingProvider]::Instance) } catch {}
# github.io 에서 새 버전을 받으려면 TLS 1.2 가 있어야 해요(옛 윈도우 기본값엔 없을 수 있어요). 이미 되던 방식은 그대로 두고 더하기만 해요
try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch {}
$ENC = [Text.Encoding]::GetEncoding(949)
# 서버 PC로 보내기 설정: -Send 주소 -Key 비밀글자, 또는 %APPDATA%\songpabaro-rx\send.txt 에  url=https://photo.baroah.co.kr:8443/rx  /  key=비밀글자
$SENDF = if ($env:APPDATA) { Join-Path $env:APPDATA 'songpabaro-rx\send.txt' } else { '' }
try { if ($SENDF -and (Test-Path $SENDF)) { foreach ($ln in ([IO.File]::ReadAllText($SENDF, [Text.Encoding]::UTF8) -split "`r?`n")) {
  if (-not $Send -and $ln -match '^\s*url\s*=\s*(\S+)') { $Send = $Matches[1] }
  if (-not $Key -and $ln -match '^\s*key\s*=\s*(\S+)') { $Key = $Matches[1] }
  if (-not $Port -and $ln -match '^\s*port\s*=\s*(COM\d+)') { $Port = $Matches[1] } } } } catch {}
# 서버 PC로 보내는 설정이 있으면 이 PC에는 기록 파일을 남기지 않아요(번호·가린 이름이 디스크에 안 남게). -Out 을 직접 주면 파일도 남겨요.
$KEEPFILE = [bool]$Out -or -not $Send
if (-not $Out) { $Out = Join-Path $env:APPDATA 'songpabaro-rx\rx-log.jsonl' }
$od = Split-Path -Parent $Out
if ($od -and -not (Test-Path $od)) { New-Item -ItemType Directory -Force -Path $od | Out-Null }

function Log([string]$m) { Write-Host ((Get-Date).ToString('MM-dd HH:mm:ss') + '  ' + $m) }

# 프린터 명령(ESC/POS)을 빼고 글자만 남겨요. 용지 자르기 명령은 처방전 사이 구분(0x03)으로 바꿔요.
function Strip-Esc([byte[]]$b) {
  $o = New-Object System.Collections.Generic.List[byte]
  $i = 0; $n = $b.Length
  $esc3 = @(0x21,0x2D,0x33,0x45,0x4D,0x4A,0x61,0x64,0x74,0x7B,0x20,0x47,0x56,0x52,0x55)
  while ($i -lt $n) {
    $c = $b[$i]
    if ($c -eq 0x1B) {
      $k = 0; if ($i + 1 -lt $n) { $k = $b[$i + 1] }
      if ($k -eq 0x69 -or $k -eq 0x6D) { $o.Add(3); $i += 2; continue }
      if ($k -eq 0x24 -or $k -eq 0x5C) { $i += 4; continue }
      if ($esc3 -contains $k) { $i += 3; continue }
      $i += 2; continue
    }
    if ($c -eq 0x1D) {
      $k = 0; if ($i + 1 -lt $n) { $k = $b[$i + 1] }
      if ($k -eq 0x56) {
        $m = 0; if ($i + 2 -lt $n) { $m = $b[$i + 2] }
        $o.Add(3)
        if ($m -eq 65 -or $m -eq 66) { $i += 4 } else { $i += 3 }
        continue
      }
      if ($k -eq 0x4C) { $i += 4; continue }
      $i += 3; continue
    }
    if ($c -eq 0x0A -or $c -ge 0x20) { $o.Add($c) }
    $i++
  }
  return $o.ToArray()
}

function Js([string]$s) { return '"' + ($s -replace '\\', '\\' -replace '"', '\"') + '"' }
function Num([string]$s) { if ($s -match '^[0-9]+(\.[0-9]+)?$') { return $s } else { return '"' + $s + '"' } }

# 처방전 글자 한 장 → 기록 한 줄(JSON). 처방전이 아니거나 약이 없으면 $null
# 보호자 이름은 읽자마자 가운데를 가려요: 김철수→김○수 · 김철→김○ (전체 이름은 어디에도 남기지 않아요)
function Mask-Name([string]$n) {
  $n = ($n -replace '\s', '')
  if ($n.Length -le 1) { return $n }
  if ($n.Length -eq 2) { return $n.Substring(0, 1) + '○' }
  return $n.Substring(0, 1) + ('○' * ($n.Length - 2)) + $n.Substring($n.Length - 1)
}
# 동물 이름: 앞뒤·가운데 공백 정리, 20자까지만
function Pet-Name([string]$n) { $n = ($n -replace '\s', ''); if ($n.Length -gt 20) { $n = $n.Substring(0, 20) }; return $n }
# 약 표의 값 줄(단위 · 숫자 5칸 · 경로)을 나눠요: 단위,Qty,Qty_T,EA,Dy,Tt,RT · 값 줄이 아니면 $null
# 단위가 'mg/kg sid' 처럼 두 단어인 약이 있어서(2026-12-26 진짜 처방), 몇 번째 칸인지 세지 않고 "숫자가 이어지는 자리"를 찾아 그 앞을 모두 단위로 봐요.
function Rx-Row([string]$line) {
  $tok = @(($line.Trim() -replace '(?<=\d),(?=\d{3}(\D|$))', '') -split '\s+')
  $need = 5; if ($line -match '^\s') { $need = 3 }   # 들여쓰지 않은 줄은 약 이름일 수 있어서, 숫자 5칸이 다 이어질 때만 값 줄이에요
  for ($k = 0; $k -lt $tok.Count; $k++) {
    $n = 0
    while ($n -lt 5 -and ($k + $n) -lt $tok.Count -and $tok[$k + $n] -match '^[0-9.]+$') { $n++ }
    if ($n -lt $need) { continue }
    $r = @('', '', '', '', '', '', '')
    if ($k -gt 0) { $r[0] = $tok[0..($k - 1)] -join ' ' }
    for ($i = 0; $i -lt $n; $i++) { $r[1 + $i] = $tok[$k + $i] }
    if (($k + $n) -lt $tok.Count) { $r[6] = $tok[$k + $n] }
    return , $r
  }
  return $null
}
function Parse-Rx([string]$txt) {
  if ($txt -notmatch '처\s*방\s*전') { return $null }
  $F = @{}; $items = @(); $name = ''; $inTab = $false
  foreach ($raw in ($txt -split "`n")) {
    $line = $raw.TrimEnd("`r")
    if ($line -match '^\s*-{5,}\s*$' -or $line -match '^\s*={5,}\s*$') { continue }
    if ($line -match '^\s*Unit\s+Qty') { $inTab = $true; continue }
    if ($line -match '^\s*처\s*방\s*일\s*:') { $inTab = $false }
    if ($inTab) {
      $v = Rx-Row $line
      if ($v -and ($name -or $line -match '^\s')) {
        $items += , (@($name.Trim()) + $v)
        $name = ''
      } elseif ($name -and ($line -match '(?i)^\s*(mg|mcg|ug|g|ml|iu|u)\s*/\s*[a-z]' -or ($line -match '^\s' -and [regex]::Matches($line, '(?<!\S)[0-9][0-9.,/~-]*(?!\S)').Count -ge 2))) {
        # 값 줄 같은데 숫자를 못 나눈 줄: 다음 약 이름에 붙이거나 버리지 않고, 읽은 글자 그대로(raw) 이 약에 남겨요 → 처방 화면이 "읽기 의심"으로 알려요
        $items += , @($name.Trim(), '', '', '', '', '', '', '', ($line.Trim() -replace '\s+', ' '))
        $name = ''
      } elseif ($line.Trim()) { if ($name) { $name += ' ' }; $name += $line.Trim() }
      continue
    }
    if ($line -match '^\s*(.+?)\s*:\s*(.*)$') {
      $k = ($Matches[1] -replace '\s', ''); $F[$k] = $Matches[2].Trim()
    }
  }
  if ($items.Count -eq 0) { return $null }
  $t = ''
  if ($F['처방일'] -match '(\d{4})\D+(\d{1,2})\D+(\d{1,2})\D+(\d{1,2})\D+(\d{1,2})\D+(\d{1,2})') {
    $t = ('{0}-{1:00}-{2:00}T{3:00}:{4:00}:{5:00}' -f [int]$Matches[1], [int]$Matches[2], [int]$Matches[3], [int]$Matches[4], [int]$Matches[5], [int]$Matches[6])
  }
  $bw = ''; if ($F['몸무게'] -match '([0-9.]+)') { $bw = $Matches[1] }
  $days = ''; if ($F['처방일수'] -match '([0-9]+)') { $days = $Matches[1] }
  $sig = $t + '|' + "$($F['축종'])" + '|' + $bw + '|' + $days
  foreach ($it in $items) { $sig += '|' + ($it -join '~') }
  $sha = [Security.Cryptography.SHA1]::Create()
  $hb = $sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($sig))
  $id = (($hb | ForEach-Object { $_.ToString('x2') }) -join '').Substring(0, 12)
  $no = ''; if ($F['동물번호'] -match '([0-9]+)') { $no = $Matches[1] }
  $j = '{"id":' + (Js $id) + ',"no":' + (Js $no) + ',"nm":' + (Js (Pet-Name "$($F['동물이름'])")) + ',"ow":' + (Js (Mask-Name "$($F['고객이름'])")) + ',"t":' + (Js $t) + ',"sp":' + (Js "$($F['축종'])") + ',"sx":' + (Js "$($F['성별'])") + ',"age":' + (Js "$($F['나이'])")
  if ($bw) { $j += ',"bw":' + (Num $bw) }
  if ($days) { $j += ',"days":' + (Num $days) }
  $j += ',"items":['
  $first = $true
  foreach ($it in $items) {
    if (-not $first) { $j += ',' }; $first = $false
    # 단위 뒤의 횟수 말(sid·bid…)은 따로 떼요(uf). u 가 'mg/kg' 그대로여야 처방 화면의 용량 경고와 서버 PC의 알 수 확인이 알아봐요
    $u = $it[1]; $uf = ''
    if ($u -match '(?i)^(.*?\w)\W+(sid|bid|tid|qid|eod|qd|qod)\W*$') { $u = $Matches[1]; $uf = $Matches[2] }
    $j += '{"n":' + (Js $it[0]) + ',"u":' + (Js $u) + ',"q":' + (Num $it[2]) + ',"qt":' + (Num $it[3]) + ',"ea":' + (Num $it[4]) + ',"dy":' + (Num $it[5]) + ',"tt":' + (Num $it[6]) + ',"rt":' + (Js $it[7])
    if ($uf) { $j += ',"uf":' + (Js $uf) }
    if ($it[8]) { $j += ',"raw":' + (Js $it[8]) }
    $j += '}'
  }
  # v = 읽은 프로그램 버전. 처방 화면이 옛 버전으로 읽은 처방이면 "약 개수를 종이와 맞춰 보세요"를 띄워요(index.html 의 RXV_RD)
  return $j + '],"v":' + (Js $VER) + '}'
}

# 서버 PC 받는 문(/rx)으로 보내요. 못 보내면 10분 동안 모아 두고 다시 시도해요(메모리에만 · 디스크에 안 남김)
$script:UPQ = New-Object System.Collections.ArrayList
function Flush-Up {
  foreach ($e in @($script:UPQ.ToArray())) {
    if (((Get-Date) - $e.at).TotalMinutes -gt 10) { [void]$script:UPQ.Remove($e); Log '⚠️ 서버 PC로 못 보낸 처방전 1장을 버렸어요(10분 넘게 실패)'; continue }
    try {
      [void](Invoke-WebRequest -UseBasicParsing -Method Post -Uri $Send -Headers @{ 'X-SB-Key' = $Key } -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($e.r)) -TimeoutSec 30)
      [void]$script:UPQ.Remove($e); Log '📤 서버 PC로 보냈어요'
    } catch { $e.tries++; if ($e.tries -le 1) { Log ('⚠️ 서버 PC로 못 보냈어요 · 다시 시도해요: ' + $_.Exception.Message) }; break }
  }
}
function Handle-Bytes([byte[]]$raw) {
  $txt = $ENC.GetString((Strip-Esc $raw))
  foreach ($part in ($txt -split [string][char]3)) {
    $r = $null
    try { $r = Parse-Rx $part } catch { Log ('읽기 실패: ' + $_.Exception.Message) }
    if (-not $r) { continue }
    if ($KEEPFILE) { [IO.File]::AppendAllText($Out, $r + "`r`n", (New-Object Text.UTF8Encoding($false))) }
    if ($Send) { [void]$script:UPQ.Add(@{ r = $r; at = Get-Date; tries = 0 }); Flush-Up }
    $cnt = ([regex]::Matches($r, '"n":')).Count
    Log ('📄 처방전 1장 기록 · 약 ' + $cnt + '개')
  }
}

# 서버 PC에 "읽기 프로그램이 살아 있어요"를 30초마다 알려요(처방 화면이 꺼짐을 알려 주려고) · st: ok=선 연결됨 / noport=변환기를 못 찾음
$script:PORTST = 'noport'
function Send-Hb {
  if (-not $Send) { return }
  try {
    [void](Invoke-WebRequest -UseBasicParsing -Method Post -Uri ($Send.TrimEnd('/') + '/hb') -Headers @{ 'X-SB-Key' = $Key } -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes('{"st":"' + $script:PORTST + '","v":"' + $VER + '"}')) -TimeoutSec 10)
  } catch {}
}
function Restart-Self {
  try { (Get-Item $SELF).LastWriteTime = Get-Date } catch {}   # 새로 켜진 쪽이 '방금 받은 새 버전'인 걸 알게
  try { $script:MTX.ReleaseMutex() } catch {}
  try { Start-Process powershell -ArgumentList @('-WindowStyle', 'Hidden', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ('"' + $SELF + '"')) } catch {}
  exit
}
# 자동 업데이트(서버 PC 프로그램과 같은 방식 · 문법 오류면 건너뜀). -Later: 새 파일로 바꿔만 두고, 다시 켜기는 처방이 안 오는 때에 해요
$script:NEWVER = $false; $script:NEWAT = Get-Date
function Try-Update([switch]$Later) {
  if ($script:NEWVER) { return }
  try {
    $tmp = Join-Path ([IO.Path]::GetTempPath()) 'sb-rx.new.ps1'
    Invoke-WebRequest -UseBasicParsing -Uri ($UPURL + '?v=' + [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()) -OutFile $tmp -TimeoutSec 30
    if ((Get-Item $tmp).Length -lt 3000) { return }
    if ([IO.File]::ReadAllText($tmp, [Text.Encoding]::UTF8) -notmatch '\[SB-RX\]') { return }
    if ((Get-FileHash $tmp -Algorithm SHA256).Hash -eq (Get-FileHash $SELF -Algorithm SHA256).Hash) { return }
    $perr = $null; $ptok = $null
    [void][System.Management.Automation.Language.Parser]::ParseFile($tmp, [ref]$ptok, [ref]$perr)
    if ($perr -and $perr.Count -gt 0) { Log ('⚠️ 새 버전에 문법 오류가 있어 업데이트를 건너뛰어요: ' + $perr[0].Message); return }
    Copy-Item $tmp $SELF -Force
    if ($Later) { $script:NEWVER = $true; $script:NEWAT = Get-Date; Log '새 버전을 받았어요 · 처방이 안 오는 때에 다시 시작해요'; return }
    Log '새 버전을 받았어요 · 다시 시작합니다'; Restart-Self
  } catch { Log ('업데이트 확인 실패: ' + $_.Exception.Message) }
}
# 엿보기용 변환기 포트 찾기: COM3(인투벳)을 뺀 나머지가 딱 하나면 그걸 써요. 여러 개면 send.txt 에 port=COM4 처럼 적어야 해요.
function Pick-Port {
  $c = @([IO.Ports.SerialPort]::GetPortNames() | Where-Object { $_ -ne 'COM3' } | Sort-Object)
  if ($c.Count -eq 1) { return $c[0] }
  if ($c.Count -gt 1 -and -not $script:WARNMULTI) { $script:WARNMULTI = $true; Log ('⚠️ 포트가 여러 개예요: ' + ($c -join ', ') + ' · send.txt 에 port=COM4 처럼 엿보기용 포트를 적어 주세요') }
  return $null
}

Log ('📖 처방전 읽기 시작 ' + $VER + ' · 기록 파일 ' + $Out)
if ($File) {
  Handle-Bytes ([IO.File]::ReadAllBytes($File))
  return
}
if ($Port -eq 'COM3') { Log '⚠️ COM3은 인투벳이 쓰는 포트예요. 엿보기용 변환기 포트(COM4 등)를 쓰세요.'; exit 2 }
# 한 번에 하나만 실행
$script:MTX = New-Object System.Threading.Mutex($false, 'Global\SongpaBaroRX')
$got = $false
try { $got = $script:MTX.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $got = $true }
if (-not $got) { Write-Host '이미 실행 중이에요.'; exit }
# 방금 새 버전을 받고 다시 켜진 것이면 또 확인하지 않고 바로 포트를 열어요(그 사이 나온 처방을 안 놓치게)
$fresh = $false; try { $fresh = ((Get-Date) - (Get-Item $SELF).LastWriteTime).TotalMinutes -lt 5 } catch {}
if (-not $NoUpdate -and -not $fresh) { Try-Update }
$script:LASTUP = Get-Date; $script:LASTHB = [datetime]::MinValue; $script:LASTUPD = Get-Date; $script:WARNMULTI = $false
# 선이 빠지거나 변환기가 뽑혀도 죽지 않고 5초마다 다시 찾아요
while ($true) {
  $pn = if ($Port) { $Port } else { Pick-Port }
  if (-not $pn) {
    $script:PORTST = 'noport'
    if (((Get-Date) - $script:LASTHB).TotalSeconds -gt 30) { $script:LASTHB = Get-Date; Send-Hb }
    if ($script:UPQ.Count -gt 0) { Flush-Up }
    if ($script:NEWVER -and $script:UPQ.Count -eq 0) { Restart-Self }
    if (-not $NoUpdate -and ((Get-Date) - $script:LASTUPD).TotalMinutes -ge 60) { $script:LASTUPD = Get-Date; Try-Update }
    Start-Sleep -Seconds 5; continue
  }
  $sp = $null
  try {
    $sp = New-Object IO.Ports.SerialPort $pn, $Baud, 'None', 8, 'One'
    $sp.DtrEnable = $false; $sp.RtsEnable = $false
    $sp.ReadBufferSize = 65536   # 보내거나 업데이트를 확인하는 동안 온 글자를 윈도우가 넉넉히 모아 두게 (기본 4096은 처방 한두 장이면 넘침)
    $sp.Open()
    $script:PORTST = 'ok'; Send-Hb; $script:LASTHB = Get-Date
    Log ('📡 ' + $pn + ' 듣는 중 (' + $Baud + ') · 읽기만 해요')
    $buf = New-Object IO.MemoryStream; $last = Get-Date
    while ($true) {
      $n = $sp.BytesToRead
      if ($n -gt 0) {
        $a = New-Object byte[] $n; [void]$sp.Read($a, 0, $n); $buf.Write($a, 0, $n); $last = Get-Date
      } elseif ($buf.Length -gt 0 -and ((Get-Date) - $last).TotalMilliseconds -gt 1500) {
        $bytes = $buf.ToArray(); $buf.SetLength(0)
        try { Handle-Bytes $bytes } catch { Log ('처리 실패: ' + $_.Exception.Message) }
      } elseif ($script:UPQ.Count -gt 0 -and ((Get-Date) - $script:LASTUP).TotalSeconds -gt 10) {
        $script:LASTUP = Get-Date; Flush-Up
      }
      if (((Get-Date) - $script:LASTHB).TotalSeconds -gt 30) { $script:LASTHB = Get-Date; Send-Hb }
      if (-not $NoUpdate -and $buf.Length -eq 0 -and ((Get-Date) - $script:LASTUPD).TotalMinutes -ge 60) { $script:LASTUPD = Get-Date; Try-Update -Later }   # 포트는 열어 둔 채로 확인해요 (1/2, 예전엔 닫고 확인해서 그 사이 나온 처방을 놓쳤음)
      # 새 버전으로 다시 켜기: 20초 동안 아무것도 안 오고 못 보낸 처방도 없을 때 (못 보낸 처방이 30분 넘게 남으면 그냥 켜요)
      if ($script:NEWVER -and $buf.Length -eq 0 -and $sp.BytesToRead -eq 0 -and ((Get-Date) - $last).TotalSeconds -gt 20 -and ($script:UPQ.Count -eq 0 -or ((Get-Date) - $script:NEWAT).TotalMinutes -gt 30)) { Log '다시 시작합니다'; try { $sp.Close() } catch {}; Restart-Self }
      Start-Sleep -Milliseconds 50
    }
  } catch {
    Log ('⚠️ ' + $pn + ' 연결이 끊겼어요 · 5초 뒤 다시 찾아요: ' + $_.Exception.Message)
    $script:PORTST = 'noport'
  } finally { try { if ($sp) { $sp.Close() } } catch {} }
  Start-Sleep -Seconds 5
}
