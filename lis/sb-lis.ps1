# 송파바로 케어 노트 · 인투벳 LIS 결과 자동 감지 (서버 PC용)  [SB-LIS]
# 하는 일: IntoVET_LIS 창 아래 상태줄의 "자료 수신 Unit[..] ID[동물번호]" 글자만 읽어서
#          케어 노트 검사 오더에 "결과 도착"을 표시하고, 필요한 기계 결과가 다 오면 검사실 완료로 바꿉니다.
# 인투벳·LIS 프로그램과 그 DB에는 아무것도 쓰지 않습니다. (화면 글자 읽기만)
param([switch]$Diag, [switch]$JDiag, [switch]$Reception, [switch]$DbDiag, [switch]$Bg)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
try { $Host.UI.RawUI.WindowTitle = 'SongpaBaro LIS' } catch {}
$KEY  = 'AIzaSyB7SmDVueDq1ghmIbNTjcHGxMM2vpHSvWw'
$DB   = 'https://songpabaro-default-rtdb.asia-southeast1.firebasedatabase.app'
$ROOM = 'songpa-baro-care'
$NAME = if ($Reception) { "인투벳 차트 읽기 · $env:COMPUTERNAME" } else { '서버PC LIS 연동' }
$DIR  = Join-Path $env:APPDATA 'songpabaro-lis'
New-Item -ItemType Directory -Force -Path $DIR | Out-Null
$AUTHF = Join-Path $DIR $(if ($Reception) { 'auth-r.json' } else { 'auth.json' })
$LOGF  = Join-Path $DIR 'log.txt'

function Log([string]$m) {
  $l = "$(Get-Date -Format 'MM-dd HH:mm:ss')  $m"
  Write-Host $l
  try { Add-Content -Path $LOGF -Value $l -Encoding UTF8 } catch {}
}
function NowMs { [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() }

# ---------- DB 위치 찾기 (읽기만 · 비밀번호는 화면/파일에 쓰지 않음 · 케어 노트에 아무것도 보내지 않음) ----------
if ($DbDiag) {
  $out = New-Object System.Collections.Generic.List[string]
  $out.Add("== 인투벳 DB 위치 진단 (" + (Get-Date) + ") · 읽기만 함 ==")
  $MASK = '(?i)((pwd|password|passwd|pass|비밀번호)\s*[=:]\s*)[^;"''\s]+'
  $out.Add(""); $out.Add("== 이 PC의 SQL 서비스 ==")
  try { Get-Service | Where-Object { $_.Name -match 'SQL|MSSQL|MySQL|Maria|Postgre|Firebird|Oracle' } | ForEach-Object { $out.Add("$($_.Name)  $($_.Status)  $($_.DisplayName)") } } catch {}
  try { $ins = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Microsoft SQL Server\Instance Names\SQL' -ErrorAction SilentlyContinue; if ($ins) { $ins.PSObject.Properties | Where-Object { $_.Name -notmatch '^PS' } | ForEach-Object { $out.Add("SQL 인스턴스: $($_.Name)") } } } catch {}
  $out.Add(""); $out.Add("== ODBC 연결 ==")
  try { Get-OdbcDsn -ErrorAction SilentlyContinue | ForEach-Object { $out.Add("$($_.Name)  $($_.DriverName)  " + (($_.Attribute.GetEnumerator() | Where-Object { $_.Key -match 'Server|Database' } | ForEach-Object { "$($_.Key)=$($_.Value)" }) -join ' ')) } } catch {}
  $srv = New-Object System.Collections.Generic.List[string]
  foreach ($root in 'C:\IntoCNS', 'D:\IntoCNS', 'E:\IntoCNS', 'C:\IntoVet', 'C:\Program Files\IntoCNS', 'C:\Program Files (x86)\IntoCNS') {
    if (-not (Test-Path $root)) { continue }
    $out.Add(""); $out.Add("== 설정 파일: $root ==")
    Get-ChildItem $root -Recurse -File -Include *.ini, *.config, *.xml, *.udl, *.cfg, *.conf, *.json -ErrorAction SilentlyContinue | Where-Object { $_.Length -lt 300KB -and $_.FullName -notmatch '\\(Logs?|Temp|Backup)\\' } | Select-Object -First 80 | ForEach-Object {
      $f = $_
      try {
        $ls = Get-Content $f.FullName -Encoding Default -ErrorAction Stop | Where-Object { $_ -match '(?i)server|data\s*source|database|catalog|\bdb|host|port|uid|user|provider|connection|ip\s*[=:]' }
        if ($ls) {
          $out.Add("-- " + $f.FullName)
          foreach ($l in ($ls | Select-Object -First 25)) {
            $m = $l -replace $MASK, '$1(가림)'
            $out.Add("   " + $m.Trim())
            $x = [regex]::Match($l, '(?i)(data\s*source|server|addr|address|host)\s*[=:]\s*([^;"''\s]+)'); if ($x.Success) { $v = $x.Groups[2].Value; if (-not $srv.Contains($v)) { $srv.Add($v) } }
          }
        }
      } catch {}
    }
  }
  foreach ($d in 'localhost', '.\SQLEXPRESS', '(local)') { if (-not $srv.Contains($d)) { $srv.Add($d) } }
  $out.Add(""); $out.Add("== 윈도우 로그인으로 접속 시험 (데이터베이스 이름만 읽음) ==")
  foreach ($sv in ($srv | Select-Object -First 8)) {
    try {
      $cn = New-Object System.Data.SqlClient.SqlConnection("Server=$sv;Integrated Security=true;Connect Timeout=3;Application Name=SongpaBaro-ReadOnly")
      $cn.Open()
      $cm = $cn.CreateCommand(); $cm.CommandText = 'SELECT name FROM sys.databases'; $rd = $cm.ExecuteReader(); $names = @(); while ($rd.Read()) { $names += $rd.GetString(0) }; $rd.Close(); $cn.Close()
      $out.Add("✅ $sv · 접속됨 · DB: " + ($names -join ', '))
    } catch { $out.Add("✖ $sv · " + ($_.Exception.Message -split "`n")[0]) }
  }
  $fj = Join-Path $DIR 'dbdump.txt'; $out | Set-Content -Path $fj -Encoding UTF8; Start-Process notepad.exe $fj
  Write-Host "진단 파일을 열었어요: $fj"; Start-Sleep -Seconds 3; exit
}

# ---------- 접수실 진단 (읽기만 · 케어 노트에 아무것도 보내지 않음) ----------
if ($JDiag) {
  $out = New-Object System.Collections.Generic.List[string]
  $out.Add("== 접수실 진단 (" + (Get-Date) + ") ==")
  try {
    Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
    $AEj = [Windows.Automation.AutomationElement]; $TSj = [Windows.Automation.TreeScope]
    $cj = New-Object Windows.Automation.PropertyCondition($AEj::ControlTypeProperty, [Windows.Automation.ControlType]::Window)
    $wins = $AEj::RootElement.FindAll($TSj::Children, $cj)
    foreach ($wj in $wins) { $out.Add("창: " + $wj.Current.Name) }
    $gw = $null; foreach ($wj in $wins) { if ($wj.Current.Name -match 'IntoVet') { $gw = $wj; break } }
    if ($gw) {
      $out.Add(""); $out.Add("== 인투벳 화면에서 읽히는 글자: " + $gw.Current.Name + " ==")
      $i = 0; $all = New-Object System.Collections.Generic.List[string]
      foreach ($e in $gw.FindAll($TSj::Descendants, [Windows.Automation.Condition]::TrueCondition)) {
        try { $n = $e.Current.Name; $ct = $e.Current.ControlType.ProgrammaticName -replace 'ControlType\.', ''; $v = ''
          try { $vp = $e.GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern); if ($vp) { $v = $vp.Current.Value } } catch {}
          if ($n -or $v) { $i++; $all.Add("$i`t$ct`t$n`t$v"); if ($i -ge 5000) { break } } } catch {}
      }
      # 진료대기자 목록(외래 대기 · 입원/호텔) 부분을 맨 위에 따로 모아 보여 줌
      $k = -1; for ($j = 0; $j -lt $all.Count; $j++) { if ($all[$j] -match '진료대기자|외래 대기|고객번호|접수시간') { $k = $j; break } }
      if ($k -ge 0) {
        $out.Add("== [진료대기자 목록 부분] " + $all[$k] + " 부터 =="); 
        for ($j = [Math]::Max(0, $k - 5); $j -lt [Math]::Min($all.Count, $k + 40); $j++) { $out.Add($all[$j]) }
      } else { $out.Add("== [진료대기자 목록]을 못 찾음 · 아래 전체에서 동물 이름을 찾아 주세요 ==") }
      # 2차 시도: 옛 방식(MSAA)으로 표(그리드) 안의 줄까지 읽어 보기 — 읽기만 함
      try {
        if (-not ('SbAcc2' -as [type])) {
          Add-Type -ReferencedAssemblies Accessibility -TypeDefinition @"
using System; using System.Collections.Generic; using System.Runtime.InteropServices; using Accessibility;
public static class SbAcc2 {
  [DllImport("oleacc.dll")] static extern int AccessibleObjectFromWindow(IntPtr h, uint id, ref Guid iid, [MarshalAs(UnmanagedType.Interface)] out object o);
  [DllImport("oleacc.dll")] static extern int AccessibleChildren(IAccessible p, int start, int cnt, [Out] object[] ch, out int got);
  public static List<string> Dump(IntPtr h, int max) {
    var L = new List<string>(); Guid g = new Guid("618736E0-3C3D-11CF-810C-00AA00389B71"); object o;
    if (AccessibleObjectFromWindow(h, 0xFFFFFFFC, ref g, out o) != 0 || o == null) return L;
    Walk((IAccessible)o, 0, L, max); return L;
  }
  static void Walk(IAccessible a, int d, List<string> L, int max) {
    if (L.Count >= max || d > 30) return;
    int n = 0; try { n = a.accChildCount; } catch {} if (n <= 0) return; if (n > 800) n = 800;
    var ch = new object[n]; int got = 0; try { AccessibleChildren(a, 0, n, ch, out got); } catch { return; }
    for (int i = 0; i < got && L.Count < max; i++) {
      var c = ch[i] as IAccessible; string nm = "", v = ""; int r = 0;
      try { nm = c != null ? c.get_accName(0) : a.get_accName(ch[i]); } catch {}
      try { v = c != null ? c.get_accValue(0) : a.get_accValue(ch[i]); } catch {}
      try { r = Convert.ToInt32(c != null ? c.get_accRole(0) : a.get_accRole(ch[i])); } catch {}
      // 제목줄·메뉴·스크롤바 같은 잡음은 건너뜀
      if (r == 1 || r == 2 || r == 3 || r == 11 || r == 12 || r == 13 || r == 43) continue;
      string tag = (r == 24 ? "[표]" : r == 28 ? "[줄]" : r == 29 ? "[칸]" : r == 33 ? "[목록]" : r == 34 ? "[항목]" : r == 35 ? "[트리]" : r == 36 ? "[트리항목]" : r == 25 ? "[열머리]" : r == 26 ? "[줄머리]" : "");
      if (!String.IsNullOrEmpty(nm) || !String.IsNullOrEmpty(v) || tag != "") L.Add(new String(' ', Math.Min(d, 20)) + tag + nm + "\t" + v);
      if (c != null) Walk(c, d + 1, L, max);
    }
  }
}
"@
        }
        $ma = [SbAcc2]::Dump([IntPtr]$gw.Current.NativeWindowHandle, 30000)
        $out.Add(""); $out.Add("== [MSAA] 읽힌 줄 수: $($ma.Count) ==")
        $hit = @(); for ($j = 0; $j -lt $ma.Count; $j++) { if ($ma[$j] -match '\[(표|줄|칸|목록|항목|트리항목|열머리)\]|Feline|입원실|접수시간|고객번호|동물명') { $hit += $j } }
        $out.Add("== [MSAA] 진료대기자 목록 후보 ([표]/[줄]/[칸]/Feline/입원실 근처) ==")
        $shown = @{}
        foreach ($h in ($hit | Select-Object -First 60)) { for ($j = [Math]::Max(0, $h - 6); $j -le [Math]::Min($ma.Count - 1, $h + 6); $j++) { if (-not $shown[$j]) { $shown[$j] = 1; $out.Add("$j`t" + ($ma[$j] -replace '\d{2,3}-\d{3,4}-\d{4}', '***-****-****')) } } ; $out.Add("   ---") }
        $out.Add(""); $out.Add("== [MSAA 전체] ==")
        for ($j = 0; $j -lt $ma.Count; $j++) { $out.Add("$j`t" + ($ma[$j] -replace '\d{2,3}-\d{3,4}-\d{4}', '***-****-****')) }
      } catch { $out.Add("MSAA 읽기 실패: $($_.Exception.Message)") }
      $out.Add(""); $out.Add("== [UIA 전체] ==")
      foreach ($x in $all) { $out.Add($x) }
    } else { $out.Add("IntoVet 창을 못 찾음 (인투벳을 켠 상태에서 실행해 주세요)") }
  } catch { $out.Add("화면 읽기 실패: $($_.Exception.Message)") }
  foreach ($ld in 'C:\IntoCNS\log', 'D:\IntoCNS\log', 'E:\IntoCNS\log') {
    if (-not (Test-Path $ld)) { continue }
    $out.Add(""); $out.Add("== 오늘 기록 파일: $ld ==")
    Get-ChildItem $ld -File | Where-Object { $_.LastWriteTime -gt (Get-Date).Date } | Sort-Object LastWriteTime -Descending | Select-Object -First 8 | ForEach-Object {
      $out.Add("-- $($_.Name)  $($_.Length)B  $($_.LastWriteTime.ToString('HH:mm:ss'))")
      try { $lines = Get-Content $_.FullName -Tail 12 -Encoding Default; foreach ($l in $lines) { $out.Add("   " + ($l -replace '\d{2,3}-\d{3,4}-\d{4}', '***-****-****')) } } catch {}
    }
  }
  $fj = Join-Path $DIR 'jdump.txt'; $out | Set-Content -Path $fj -Encoding UTF8; Start-Process notepad.exe $fj
  Write-Host "진단 파일을 열었어요: $fj"; Start-Sleep -Seconds 3; exit
}

# ---------- 자동 업데이트: 저장소에 새 버전이 올라오면 스스로 바꾸고 다시 시작 ----------
$SELF = $PSCommandPath
# 창 없이 뒤에서 실행: 보통 실행(진단 아님)이면 숨김 모드로 다시 띄우고 이 창은 닫음 → 파워쉘 창이 화면·작업표시줄에 안 보임
function Start-Bg {
  $vb = Join-Path $DIR 'bg.vbs'
  $a = '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""' + $SELF + '"" -Bg' + $(if ($Reception) { ' -Reception' } else { '' })
  Set-Content -Path $vb -Value ('CreateObject("WScript.Shell").Run "powershell.exe ' + $a + '", 0, False') -Encoding Unicode
  Start-Process wscript.exe -ArgumentList ('"' + $vb + '"')
}
if (-not $Diag -and -not $Bg) { try { Start-Bg; exit } catch {} }
$script:MTX = New-Object System.Threading.Mutex($false, ('Global\SongpaBaroLIS' + $(if ($Reception) { 'R' } else { '' })))
$got = $false
try { $got = $script:MTX.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $got = $true }
if (-not $got) {
  Write-Host '이미 실행 중이에요 (창 없이 뒤에서 도는 중일 수 있어요). 진단하려면 작업 관리자에서 Windows PowerShell을 끝낸 뒤 다시 실행해 주세요.'
  Start-Sleep -Seconds 8; exit
}
$UPURL = 'https://songpabaro-care.github.io/songpabaro-care/lis/sb-lis.ps1'
function Try-Update {
  # 기록 파일이 1MB를 넘으면 예전 기록은 log.old.txt로 한 번만 보관하고 새로 시작 (계속 커지지 않게)
  try { if ((Test-Path $LOGF) -and (Get-Item $LOGF).Length -gt 1MB) { Move-Item $LOGF (Join-Path $DIR 'log.old.txt') -Force } } catch {}
  try {
    $tmp = Join-Path $env:TEMP 'sb-lis.new.ps1'
    Invoke-WebRequest -UseBasicParsing -Uri ($UPURL + '?v=' + (NowMs)) -OutFile $tmp -TimeoutSec 30
    $len = (Get-Item $tmp).Length
    if ($len -lt 3000) { return }
    $txt = [IO.File]::ReadAllText($tmp, [Text.Encoding]::UTF8)
    if ($txt -notmatch '\[SB-LIS\]') { return }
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
function Restart-Self {
  try { $script:MTX.ReleaseMutex() } catch {}
  # 업데이트·자동 회복 때는 진단 창이었더라도 창 없는 보통 실행으로 다시 시작 (메모장·파워쉘 창이 다시 뜨지 않게)
  try { Start-Bg } catch {
    $args2 = @('-WindowStyle', 'Minimized', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ('"' + $SELF + '"')); if ($Reception) { $args2 += '-Reception' }
    Start-Process powershell -ArgumentList $args2
  }
  exit
}
# 같은 오류가 계속되면 스스로 회복: 3번째 실패 → 로그인 새로 받기, 약 2분 계속 → 프로그램 다시 시작 (10분에 한 번까지)
$script:FAILS = 0
function On-Ok { if ($script:FAILS -ge 3) { Log "✔ 다시 정상으로 연결됐어요" }; $script:FAILS = 0 }
function On-Fail($er) {
  $script:FAILS++
  Log "오류: $(ErrTxt $er) · 10초 후 다시 시도"
  if ($script:FAILS -eq 3) {
    Log "↻ 계속 실패해서 로그인을 새로 받아요"
    $script:tok = $null; $script:exp = [datetime]::MinValue; $script:A = $null
  }
  if ($script:FAILS -ge 12) {
    $rf = Join-Path $DIR 'restart.txt'; $last = [datetime]::MinValue
    try { if (Test-Path $rf) { $last = [datetime](Get-Content $rf -Raw).Trim() } } catch {}
    if (((Get-Date) - $last).TotalMinutes -ge 10) {
      try { Set-Content -Path $rf -Value (Get-Date -Format 'o') } catch {}
      Log "↻ 2분 넘게 계속 실패해서 프로그램을 다시 시작합니다"
      Restart-Self
    } elseif ($script:FAILS -eq 12) {
      Log "⚠ 다시 시작해도 계속 실패해요 · 이 창 사진을 보내 주세요 (계속 재시도 중)"
      try { Toast "⚠ 송파바로 LIS 연동 오류" "자동 회복이 안 돼요. LIS 창 사진을 보내 주세요" } catch {}
    }
  }
}

# ---------- 로그인 (케어 노트와 같은 기기 승인 방식) ----------
$script:A = $null; $script:tok = $null; $script:exp = [datetime]::MinValue
function Get-Tok {
  if ($script:tok -and (Get-Date) -lt $script:exp) { return $script:tok }
  if (-not $script:A -and (Test-Path $AUTHF)) { $script:A = Get-Content $AUTHF -Raw -Encoding UTF8 | ConvertFrom-Json }
  $script:STEP = '로그인 갱신'
  if ($script:A) {
    $r = $null
    try { $r = Invoke-RestMethod -Method Post -Uri "https://securetoken.googleapis.com/v1/token?key=$KEY" -ContentType 'application/x-www-form-urlencoded' -Body ("grant_type=refresh_token&refresh_token=" + [uri]::EscapeDataString("$($script:A.rt)")) -TimeoutSec 20 }
    catch {
      # 실패 이유(서버 응답)를 기록하고, 저장된 로그인 파일을 다시 읽어 한 번 더 시도
      $why = ''; try { $sr = New-Object IO.StreamReader($_.Exception.Response.GetResponseStream()); $why = $sr.ReadToEnd() -replace '\s+', ' ' } catch {}
      Log "로그인 갱신 실패 · 저장된 로그인으로 다시 시도 · $($why.Substring(0, [Math]::Min(160, $why.Length)))"
      $script:A = $null; if (Test-Path $AUTHF) { $script:A = Get-Content $AUTHF -Raw -Encoding UTF8 | ConvertFrom-Json }
      if (-not $script:A) { throw }
      $r = Invoke-RestMethod -Method Post -Uri "https://securetoken.googleapis.com/v1/token?key=$KEY" -ContentType 'application/x-www-form-urlencoded' -Body ("grant_type=refresh_token&refresh_token=" + [uri]::EscapeDataString("$($script:A.rt)")) -TimeoutSec 20
    }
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
function Fb([string]$method, [string]$path, $body) {
  $u = "$DB/$path.json?auth=$(Get-Tok)"
  $script:STEP = "$method $path"   # 시간 제한(-TimeoutSec): 답이 안 오면 20초 뒤 포기하고 다시 시도 (1/2, 예전엔 그 자리에서 오래 멈출 수 있었음)
  if ($null -ne $body) {
    $j = if ($body -is [string]) { $body } else { $body | ConvertTo-Json -Depth 8 -Compress }
    return Invoke-RestMethod -Method $method -Uri $u -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($j)) -TimeoutSec 20
  }
  return Invoke-RestMethod -Method $method -Uri $u -TimeoutSec 20
}
function ErrTxt($er) {
  $m = "$($er.Exception.Message)"
  if ($script:STEP) { $m = "[$($script:STEP)] $m" }
  $d = "$($er.ErrorDetails.Message)" -replace '\s+', ' '
  if ($d) { $m += " · 서버: " + $d.Substring(0, [Math]::Min(200, $d.Length)) }
  return $m
}
function JsonStr([string]$s) { ($s | ConvertTo-Json -Compress) }

# 2시간마다 케어 노트 전체 백업 (서버 PC · 읽기만 함) · 최근 7일은 파일 그대로, 그 전은 하루 1개씩 30일 보관
$script:lastBk = [datetime]::MinValue
function Try-Backup {
  try {
    $bd = Join-Path $DIR 'backup'; New-Item -ItemType Directory -Force -Path $bd | Out-Null
    $f = Join-Path $bd ('care-' + (Get-Date -Format 'yyyy-MM-dd_HH') + '.json')
    if (Test-Path $f) { return }
    # 2시간에 한 번만 받음 (방 전체를 통째로 받는 요청이라 트래픽이 큼) · 직전 백업이 2시간 안이면 건너뜀
    $lastF = Get-ChildItem $bd -Filter 'care-*.json' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($lastF -and ((Get-Date) - $lastF.LastWriteTime).TotalMinutes -lt 115) { return }
    $tmp = "$f.part"
    Invoke-WebRequest -UseBasicParsing -Uri "$DB/rooms/$ROOM.json?auth=$(Get-Tok)" -OutFile $tmp -TimeoutSec 180
    if ((Get-Item $tmp).Length -lt 100) { Remove-Item $tmp -Force; return }
    Move-Item $tmp $f -Force
    $d7 = (Get-Date).Date.AddDays(-7); $d30 = (Get-Date).Date.AddDays(-30); $keep = @{}
    Get-ChildItem $bd -Filter 'care-*.json' | Sort-Object Name -Descending | ForEach-Object {
      if ($_.Name -notmatch '^care-(\d{4}-\d{2}-\d{2})') { return }
      $day = [datetime]::ParseExact($Matches[1], 'yyyy-MM-dd', $null)
      if ($day -lt $d30) { Remove-Item $_.FullName -Force; return }
      if ($day -lt $d7) { if ($keep.ContainsKey($Matches[1])) { Remove-Item $_.FullName -Force } else { $keep[$Matches[1]] = 1 } }
    }
    Log "💾 케어 노트 백업 저장 · $f ($([Math]::Round((Get-Item $f).Length / 1KB)) KB)"
  } catch { Log "백업 실패: $($_.Exception.Message)" }
}
Get-Tok | Out-Null
$uid = $script:A.uid
$code = $uid.Substring([Math]::Max(0, $uid.Length - 6)).ToUpper()
# 이미 이름이 있으면(전에 승인됐거나 🔐에서 원장님이 바꾼 이름) 덮어쓰지 않음
$curNm = $null; try { $curNm = "$(Fb 'Get' "devices/$uid/name" $null)".Trim() } catch {}
if ($NAME.Length -gt 30) { $NAME = $NAME.Substring(0, 30) }   # Firebase 규칙: 기기 이름 30자까지
if ($curNm -and $curNm -ne 'null') { $NAME = $curNm } else { try { Fb 'Put' "devices/$uid/name" (JsonStr $NAME) | Out-Null } catch { Log "기기 이름 저장 실패: $(ErrTxt $_)" } }
Fb 'Put' "devices/$uid/t" (NowMs) | Out-Null
while ($true) {
  $ok = $false
  try { $ok = (Fb 'Get' "devices/$uid/ok" $null) -eq $true } catch {}
  if ($ok) { break }
  Log "승인 대기 중 · 케어 노트 🔐 기기 관리에서 '$NAME' (코드 $code) 를 승인해 주세요"
  Start-Sleep -Seconds 10
}
Log "승인됨 · $(if ($Reception) { '인투벳 접수 감시' } else { 'LIS 감시' })를 시작합니다 (코드 $code)"
# 바탕화면 'LIS 보기' 아이콘 (한 번만 만듦 · 지우면 다시 안 만듦): 뒤에서 도는 LIS의 기록을 실시간으로 보는 창. 닫아도 LIS는 계속 돔
function Open-View {
  $cmd = "[Console]::OutputEncoding=[Text.Encoding]::UTF8; `$Host.UI.RawUI.WindowTitle='송파바로 LIS 보기 (닫아도 LIS는 계속 돌아요)'; Get-Content -Path '$LOGF' -Tail 40 -Wait -Encoding UTF8"
  Start-Process powershell -ArgumentList ('-NoProfile -ExecutionPolicy Bypass -Command "' + $cmd + '"')
}
try {
  $vf = Join-Path $DIR 'view-lnk.txt'
  if (-not (Test-Path $vf)) {
    $cmd = "[Console]::OutputEncoding=[Text.Encoding]::UTF8; `$Host.UI.RawUI.WindowTitle='송파바로 LIS 보기 (닫아도 LIS는 계속 돌아요)'; Get-Content -Path '$LOGF' -Tail 40 -Wait -Encoding UTF8"
    $sh = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) '송파바로 LIS 보기.lnk'))
    $sh.TargetPath = (Get-Command powershell.exe).Source
    $sh.Arguments = '-NoProfile -ExecutionPolicy Bypass -Command "' + $cmd + '"'
    $sh.Description = '송파바로 LIS가 지금 하는 일을 보여 줘요'
    $sh.Save()
    Set-Content -Path $vf -Value (Get-Date -Format 'o')
    Log "바탕화면에 '송파바로 LIS 보기' 아이콘을 만들었어요"
  }
} catch { Log "바탕화면 아이콘 만들기 실패: $($_.Exception.Message)" }
$script:startToast = $true

# ---------- LIS 화면 글자 읽기 (윈도우 UI Automation) ----------
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$AE = [Windows.Automation.AutomationElement]
$TS = [Windows.Automation.TreeScope]
$script:SE = $null
function Find-Lis {
  $c = New-Object Windows.Automation.PropertyCondition($AE::ControlTypeProperty, [Windows.Automation.ControlType]::Window)
  foreach ($w in $AE::RootElement.FindAll($TS::Children, $c)) { if ($w.Current.Name -like 'IntoVET_LIS*') { return $w } }
  return $null
}
# 다른 프로그램(인투벳 등)보다 항상 뒤로 양보: 낮은 우선순위로 실행
try { (Get-Process -Id $PID).PriorityClass = 'BelowNormal' } catch {}
# 윈도우 기본 방식(WM_GETTEXT)으로 자식 창 글자 읽기 · UI Automation이 글자를 잘라 읽는 경우 대비
Add-Type -TypeDefinition @"
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public static class SbW32 {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr p, EP f, IntPtr l);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, StringBuilder l, uint f, uint t, out IntPtr r);
  [DllImport("user32.dll")] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint t, out IntPtr r);
  public static List<string> Texts(IntPtr top) {
    var res = new List<string>();
    EP cb = (h, l) => {
      IntPtr n; SendMessageTimeout(h, 0x000E, IntPtr.Zero, IntPtr.Zero, 2, 200, out n);
      int len = (int)n;
      if (len > 0 && len < 4000) { var sb = new StringBuilder(len + 2); IntPtr r2; SendMessageTimeout(h, 0x000D, (IntPtr)(len + 1), sb, 2, 200, out r2); res.Add(sb.ToString()); }
      return true;
    };
    EnumChildWindows(top, cb, IntPtr.Zero); GC.KeepAlive(cb);
    return res;
  }
  [StructLayout(LayoutKind.Sequential)] struct LII { public uint cb; public uint t; }
  [DllImport("user32.dll")] static extern bool GetLastInputInfo(ref LII p);
  public static uint IdleMs() { var x = new LII(); x.cb = (uint)Marshal.SizeOf(x); if (!GetLastInputInfo(ref x)) return 99999; return unchecked((uint)Environment.TickCount - x.t); }
}
"@
function Read-Status($w) {
  $t = New-Object System.Collections.Generic.List[string]
  try { foreach ($x in [SbW32]::Texts([IntPtr]$w.Current.NativeWindowHandle)) { if ($x -match '자료\s*수신') { $t.Add($x) } } } catch {}
  if ($t.Count -and (($t -join ' ') -match 'ID\[\d+\]')) { return ($t -join ' | ') }
  try {
    $c = New-Object Windows.Automation.PropertyCondition($AE::ControlTypeProperty, [Windows.Automation.ControlType]::StatusBar)
    $sb = $w.FindFirst($TS::Descendants, $c)
    if ($sb) {
      $t.Add($sb.Current.Name)
      foreach ($e in $sb.FindAll($TS::Descendants, [Windows.Automation.Condition]::TrueCondition)) { $t.Add($e.Current.Name) }
    }
  } catch {}
  if (-not (($t -join ' ') -match '자료\s*수신')) {
    if (-not $script:SE) {
      foreach ($e in $w.FindAll($TS::Descendants, [Windows.Automation.Condition]::TrueCondition)) {
        try { if ($e.Current.Name -match '자료\s*수신') { $script:SE = $e; break } } catch {}
      }
    }
    if ($script:SE) { try { $t.Add($script:SE.Current.Name) } catch { $script:SE = $null } }
  }
  return ($t -join ' | ')
}
function UnitKey([string]$u) {
  if ($u -match 'NX\s*700') { return 'NX700' }
  if ($u -match '2800') { return 'BC2800' }
  if ($u -match 'AU10|IMMUNO') { return 'AU10V' }
  if ($u -match 'Smart') { return 'ISMART' }
  if ($u -match 'AniKo') { return 'ANIKO' }
  if ($u -match 'fluidlab|anvajo') { return 'URINE' }
  if ($u -match 'V\s*-?\s*200|KOIN|SAA') { return 'SAA' }
  return $null
}

# ---------- 윈도우 우측 아래 알림 ----------
$script:NI = $null
function Toast([string]$title, [string]$body) {
  try {
    [void][Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]
    [void][Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime]
    $t = [Security.SecurityElement]::Escape($title); $b = [Security.SecurityElement]::Escape($body)
    $x = New-Object Windows.Data.Xml.Dom.XmlDocument
    $x.LoadXml("<toast duration='long'><visual><binding template='ToastGeneric'><text>$t</text><text>$b</text></binding></visual><audio silent='true'/></toast>")
    $n = [Windows.UI.Notifications.ToastNotification]::new($x)
    [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe').Show($n)
  } catch {
    try {
      if (-not $script:NI) {
        Add-Type -AssemblyName System.Windows.Forms, System.Drawing
        $script:NI = New-Object System.Windows.Forms.NotifyIcon
        $script:NI.Icon = [System.Drawing.SystemIcons]::Information
        $script:NI.Visible = $true
      }
      $script:NI.ShowBalloonTip(20000, $title, $body, [System.Windows.Forms.ToolTipIcon]::Info)
    } catch { Log "알림 표시 실패: $($_.Exception.Message)" }
  }
}
# 케어 노트로 알림 보내기 (모든 PC에 알림 문구, 소리는 소리 켠 PC만)
function Ev([string]$kind, [string]$title, [string]$body) {
  try { Fb 'Put' "rooms/$ROOM/lis/ev" (@{ t = @{ '.sv' = 'timestamp' }; kind = $kind; title = $title; body = $body }) | Out-Null } catch { Log "알림 전송 실패: $($_.Exception.Message)" }
}
function NoKey([string]$v) { $d = ($v -replace '\D', '').TrimStart('0'); return $d }
# 번호로 이름 찾기: 그 번호 카드만 찾아보고(색인), 없을 때만 전체 목록을 봐요 · 찾은 이름은 10분, 못 찾은 번호는 1분 기억(방금 만든 카드를 바로 찾게) (1/2, 예전엔 결과 하나에 입원·검진 목록 전체를 두세 번씩 받았음)
$script:PNM = @{}; $script:PNI = @{}; $script:PNL = @{}
function PetName([string]$id) {
  $n = NoKey $id; if (-not $n) { return $null }
  if (-not $script:PNM) { $script:PNM = @{}; $script:PNI = @{}; $script:PNL = @{} }
  if ($script:PNM.ContainsKey($n) -and ((Get-Date) - $script:PNM[$n].at).TotalMinutes -lt $(if ($script:PNM[$n].nm) { 10 } else { 1 })) { return $script:PNM[$n].nm }
  $nm = $null; $bad = $false
  foreach ($r in 'care_patients', 'checkup_patients') {
    if (-not $script:PNI.ContainsKey($r)) {
      try {
        $q = Invoke-RestMethod -Method Get -Uri "$DB/rooms/$ROOM/$r.json?orderBy=%22chartNo%22&equalTo=%22$n%22&auth=$(Get-Tok)" -TimeoutSec 20
        if ($q) { foreach ($p in $q.PSObject.Properties) { $v = $p.Value; if ($v -and $v.name -and (NoKey ("" + $v.chartNo)) -eq $n) { $nm = $v.name; break } } }
      } catch {
        $why = "$($_.ErrorDetails.Message)"; if (-not $why) { try { $sr = New-Object IO.StreamReader($_.Exception.Response.GetResponseStream()); $why = $sr.ReadToEnd() } catch {} }
        if ($why -match 'Index not defined|indexOn') { $script:PNI[$r] = 1 } else { $bad = $true }
      }
      if ($nm) { break }; if ($bad) { break }
    }
  }
  # 앞자리 0이 붙었거나 숫자로 저장된 번호일 수 있어 전체 목록도 봄 (목록은 2분에 한 번만 받음)
  if (-not $nm -and -not $bad) {
    foreach ($r in 'care_patients', 'checkup_patients') {
      try {
        $l = $script:PNL[$r]
        if (-not $l -or ((Get-Date) - $l.at).TotalMinutes -ge 2) {
          $m = @{}; $ps = Fb 'Get' "rooms/$ROOM/$r" $null
          if ($ps) { foreach ($p in $ps.PSObject.Properties) { $v = $p.Value; if ($v) { $k = NoKey ("" + $v.chartNo); if ($k -and $v.name -and -not $m.ContainsKey($k)) { $m[$k] = $v.name } } } }
          $l = @{ at = (Get-Date); m = $m }; $script:PNL[$r] = $l
        }
        if ($l.m.ContainsKey($n)) { $nm = $l.m[$n]; break }
      } catch { $bad = $true; break }
    }
  }
  if (-not $bad) { $script:PNM[$n] = @{ at = (Get-Date); nm = $nm } }
  return $nm
}
$UN = @{ NX700 = 'NX700 혈청화학'; BC2800 = 'BC-2800 CBC'; AU10V = 'AU10V 면역'; ISMART = 'i-Smart 전해질·가스'; ANIKO = 'AniKo 키트'; URINE = 'fluidlab 요검사'; SAA = 'V200·KOIN SAA' }
# LIS 목록에서 "기계 · 날짜 · 시간 · ID[번호]" 줄 찾기
function Get-Names($w) {
  $l = New-Object System.Collections.Generic.List[string]
  try { foreach ($e in $w.FindAll($TS::Descendants, [Windows.Automation.Condition]::TrueCondition)) { try { $n = $e.Current.Name; if ($n) { $l.Add($n) } } catch {} } } catch {}
  return $l
}
$URX = '^(FDC|BC-|TTAni|i-Smart|I-Smart|IMMUNO)'
function Get-Rows($names) {
  $rows = @(); $cur = $null
  foreach ($n in $names) {
    $full = [regex]::Match($n, '(?<u>(FDC[_ ][^\s]+|BC-\S+|TTAni\S+|[iI]-Smart\S+|FDC IMMUNO \S+)).*?(?<d>\d{4}-\d{2}-\d{2}).*?(?<tm>\d{1,2}:\d{2}:\d{2}).*?ID\[(?<id>\d+)\]')
    if ($full.Success) { $rows += [pscustomobject]@{ u = $full.Groups['u'].Value; d = $full.Groups['d'].Value; tm = $full.Groups['tm'].Value; id = $full.Groups['id'].Value }; $cur = $null; continue }
    if ($n -match $URX -and $n.Length -lt 40) { if ($cur -and $cur.id) { $rows += $cur }; $cur = [pscustomobject]@{ u = $n.Trim(); d = ''; tm = ''; id = '' }; continue }
    if ($cur) {
      if (-not $cur.d -and $n -match '^\s*(\d{4}-\d{2}-\d{2})\s*$') { $cur.d = $Matches[1]; continue }
      if (-not $cur.tm -and $n -match '^\s*(\d{1,2}:\d{2}:\d{2})\s*$') { $cur.tm = $Matches[1]; continue }
      if (-not $cur.id -and $n -match 'ID\[(\d+)\]') { $cur.id = $Matches[1]; $rows += $cur; $cur = $null; continue }
    }
  }
  if ($cur -and $cur.id) { $rows += $cur }
  return $rows
}
function Dump-Lis($w, $names) {
  try {
    $f = Join-Path $DIR 'dump.txt'
    $out = New-Object System.Collections.Generic.List[string]
    $out.Add("== LIS 화면 글자 (" + (Get-Date) + ") ==")
    $i = 0; foreach ($n in $names) { $i++; if ($i -gt 600) { break }; $out.Add("$i`t$n") }
    $roots = New-Object System.Collections.Generic.List[string]
    try {
      $pidv = $w.Current.ProcessId
      $exe = (Get-Process -Id $pidv).Path
      if (-not $exe) { $exe = (Get-CimInstance Win32_Process -Filter "ProcessId=$pidv").ExecutablePath }
      if ($exe) { $roots.Add((Split-Path $exe)); $out.Add(""); $out.Add("LIS 프로그램: $exe") } else { $out.Add("LIS 프로그램 위치를 못 찾음") }
    } catch { $out.Add("LIS 위치 확인 실패: $($_.Exception.Message)") }
    foreach ($d in 'C', 'D', 'E') { foreach ($n in 'IntoCNS', 'IntoCNS2', 'IntoVet', 'IntoVET_LIS') { $roots.Add("${d}:\$n") } }
    foreach ($r in ($roots | Select-Object -Unique)) {
      if (-not (Test-Path $r)) { continue }
      $out.Add(""); $out.Add("== 최근 바뀐 파일: $r ==")
      try {
        Get-ChildItem -Path $r -Recurse -Depth 3 -File -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -gt (Get-Date).AddDays(-1) } | Sort-Object LastWriteTime -Descending | Select-Object -First 25 | ForEach-Object { $out.Add("$($_.LastWriteTime.ToString('HH:mm:ss'))  $($_.Length)B  $($_.FullName)") }
      } catch { $out.Add("읽기 실패: $($_.Exception.Message)") }
    }
    $out | Set-Content -Path $f -Encoding UTF8
    Start-Process notepad.exe $f -WindowStyle Minimized
    Log "[진단] 화면 글자 목록을 저장했어요: $f"
  } catch { Log "진단 저장 실패: $($_.Exception.Message)" }
}
$RX = '자료\s*수신\s*Unit\[(?<u>[^\]]+)\].*?Date\[(?<d>[^\]]*)\](?:\[(?<tm>[^\]]*)\])?.*?ID\[(?<id>\d+)\]'

# ---------- LIS 기록 파일(C:\IntoCNS\INTOVET_LIS\Logs\일.Log) 이어 읽기 ----------
$LOGDIRS = @('C:\IntoCNS\INTOVET_LIS\Logs', 'D:\IntoCNS\INTOVET_LIS\Logs', 'E:\IntoCNS\INTOVET_LIS\Logs')
$script:LPOS = @{}
$LRX = 'Unit\[(?<u>[^\]]+)\][^\r\n]*?(?:Date\[(?<d>[^\]]*)\])?(?:\[(?<tm>[^\]]*)\])?[^\r\n]*?ID\[(?<id>\d+)\]'
function Decode([byte[]]$b) {
  $t = [Text.Encoding]::UTF8.GetString($b)
  if ($t.Contains([char]0xFFFD)) { try { $t = [Text.Encoding]::GetEncoding(949).GetString($b) } catch {} }
  return $t
}
# 기록 줄 해석: "[시각] [기계이름]" 다음 줄에 장비 원문이 16진수로 남음 → 풀어서 동물번호 찾기
$script:LUNIT = @{}
$IDRX = @(
  'R,[^,]*,\d{4}-\d{2}-\d{2},\d{1,2}:\d{2},[^,]*,\s*(?<id>\d+)\s*,',   # 후지 FDC (NX700·AU10V)
  'O\|\d*\|(?<id>\d+)\|',                                               # ASTM
  'OBR\|\d*\|(?<id>\d+)\|',                                             # HL7
  'PID\|\d*\|(?<id>\d+)\|'
)
# ---------- 🧪 혈액 수치 수집 (실험) ----------
# 원문은 이 PC에만 날짜별로 남김(lab-raw, 14일 보관) · 케어 노트 설정이 '수집' 또는 '사용'일 때만 뽑은 수치를 올림(환축번호별 최신, 3일 뒤 삭제)
$RAWD = Join-Path $DIR 'lab-raw'; New-Item -ItemType Directory -Force -Path $RAWD | Out-Null
$script:LPEND = @{}; $script:LABM = $null; $script:LABMT = [datetime]::MinValue; $script:LPRUNE = [datetime]::MinValue
function Lab-Mode {
  if (((Get-Date) - $script:LABMT).TotalMinutes -lt 5 -and $null -ne $script:LABM) { return $script:LABM }
  $script:LABMT = Get-Date
  try { $c = Fb 'Get' "rooms/$ROOM/config/lab" $null; $script:LABM = $(if ($c -and $c.mode) { "" + $c.mode } else { 'off' }) } catch { if ($null -eq $script:LABM) { $script:LABM = 'off' } }
  return $script:LABM
}
function Raw-Save([string]$u, [string]$asc) {
  try {
    $f = Join-Path $RAWD ((Get-Date -Format 'yyyy-MM-dd') + '.txt')
    Add-Content -Path $f -Value ("$(Get-Date -Format 'HH:mm:ss') [$u] " + ($asc -replace '[\x00-\x1F]', '·')) -Encoding UTF8
    if (((Get-Date) - $script:LPRUNE).TotalHours -ge 6) { $script:LPRUNE = Get-Date; Get-ChildItem $RAWD -Filter *.txt | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-14) } | Remove-Item -Force -ErrorAction SilentlyContinue; Lab-Prune }
  } catch {}
}
# 항목 칸 원문(ASTM ^^^WBC · HL7 6690-2^WBC^LN · 10027^Gran#^99MRC)에서 이름 고르기: 숫자 코드(6690-2·10027)는 건너뜀
function Pick-Name([string]$raw) {
  foreach ($c in ($raw -split '\^')) { $c = $c.Trim(); if ($c -and $c -notmatch '^[\d\-\.]+$' -and $c -match '[A-Za-z]' -and $c -notmatch '^(LN|99MRC|L)$') { return $c } }
  return ''
}
# 참고범위 글자 정리: '3.5-5.5' · '3.5 to 5.5' · '3.5^5.5' · '<10' → '3.5-5.5' (못 읽으면 '')
function Norm-Range([string]$r) {
  $r = "$r".Trim(); if (-not $r) { return '' }
  $m = [regex]::Match($r, '^(?<a>-?\d+(?:\.\d+)?)\s*(?:-|~|to|\^|,)\s*(?<b>-?\d+(?:\.\d+)?)$', 'IgnoreCase'); if ($m.Success) { return "$($m.Groups['a'].Value)-$($m.Groups['b'].Value)" }
  $m = [regex]::Match($r, '^<=?\s*(?<b>\d+(?:\.\d+)?)$'); if ($m.Success) { return "-$($m.Groups['b'].Value)" }
  $m = [regex]::Match($r, '^>=?\s*(?<a>\d+(?:\.\d+)?)$'); if ($m.Success) { return "$($m.Groups['a'].Value)-" }
  return ''
}
function Parse-Vals([string]$asc) {
  $h = [ordered]@{}; $script:PDIL = [ordered]@{}; $script:PRG = [ordered]@{}; $MAXN = 60
  $pats = @(
    '(?<![A-Za-z])R\|\d+\|(?<id>[^|]{1,60})\|(?<v>[<>]?-?\d+(?:\.\d+)?)\|(?<u>[^|]{0,12})(?:\|(?<r>[^|]{0,30}))?(?:\|(?<f>[HL]{1,2})?)?',   # ASTM R: 번호|^^^이름|값|단위|참고범위|H/L
    'OBX\|\d+\|[A-Z]{1,3}\|(?<id>[^|]{1,60})\|[^|]*\|(?<v>[<>]?-?\d+(?:\.\d+)?)\|(?<u>[^|]{0,12})(?:\|(?<r>[^|]{0,30}))?(?:\|(?<f>[HL]{1,2})?)?',   # HL7 OBX: 번호|형식|코드^이름|부번호|값|단위|참고범위|H/L
    '(?<![A-Za-z0-9])(?<n>[A-Za-z][A-Za-z0-9\-\./]{0,11})\s*,(?<q>[=<>]),\s*(?<v>-?\d+(?:\.\d+)?)\s*(?<u>[A-Za-z%µ][A-Za-z0-9/%µ]{0,9})?\s*(?:,\s*(?<d>\d+)\s*,\s*(?<lo>-?[\d\.]*)\s*,\s*(?<hi>-?[\d\.]*)\s*,(?<f>[HL])?)?'  # 후지 FDC 실측: 이름 ,=,값 단위 ,희석,하한,상한,H/L
  )
  foreach ($rx in $pats) {
    foreach ($m in [regex]::Matches($asc, $rx)) {
      $n0 = $(if ($m.Groups['id'].Success) { Pick-Name $m.Groups['id'].Value } else { $m.Groups['n'].Value })
      $n = ($n0.Trim() -replace '[\.\#\$\[\]/]', '_'); if (-not $n -or $n -match '^\d+$' -or $n.Length -gt 20) { continue }
      if ($h.Contains($n) -or $h.Count -ge $MAXN) { continue }
      $q = $(if ($m.Groups['q'].Success -and $m.Groups['q'].Value -ne '=') { $m.Groups['q'].Value } else { '' })
      $f = $(if ($m.Groups['f'].Success -and $m.Groups['f'].Value) { ' ' + $m.Groups['f'].Value.Substring(0, 1) } else { '' })
      if ($m.Groups['d'].Success) { $script:PDIL[$n] = $m.Groups['d'].Value }   # 희석 칸(추정) · 확인 후 표시
      # 기계가 보낸 참고범위 (후지 하한·상한 / ASTM·HL7 범위 칸) → 케어 노트 결과지가 병원 기준이 없는 항목에 씀
      $rg = $(if ($m.Groups['lo'].Success -and ($m.Groups['lo'].Value -or $m.Groups['hi'].Value)) { "$($m.Groups['lo'].Value)-$($m.Groups['hi'].Value)" } elseif ($m.Groups['r'].Success) { Norm-Range $m.Groups['r'].Value } else { '' })
      if ($rg -and $rg -ne '-') { $script:PRG[$n] = $rg }
      $h[$n] = ($q + $m.Groups['v'].Value + ' ' + $m.Groups['u'].Value.Trim()).Trim() + $f
    }
  }
  return $h
}
function Lab-Flush([string]$p) {
  $x = $script:LPEND[$p]; $script:LPEND.Remove($p)
  if ($x -and $x.raw) { $vals = Parse-Vals $x.raw; foreach ($k in $vals.Keys) { if (-not $x.items.Contains($k) -and $x.items.Count -lt 60) { $x.items[$k] = $vals[$k] } }; $x.dil = $script:PDIL; $x.rg = $script:PRG }
  if (-not $x -or -not $x.id) { return }
  $uk = UnitKey $x.u; if (-not $uk) { $uk = 'ETC' }
  # 어느 기계로 와도 SAA·fSAA 수치가 있으면 SAA 칸으로 (V200·KOIN)
  $saaHit = @($x.items.Keys | Where-Object { $_ -match '^(v-?)?f?SAA$' }).Count -gt 0
  if ($uk -eq 'ETC' -and $saaHit) { $uk = 'SAA' }
  if ($x.items.Count -eq 0) { return }
  $mode = Lab-Mode; if ($mode -ne 'collect' -and $mode -ne 'use') { return }
  $body = @{ t = @{ '.sv' = 'timestamp' }; u = $x.u; items = $x.items }
  if ($x.dil -and $x.dil.Count) { $body.dil = $x.dil }
  if ($x.rg -and $x.rg.Count) { $body.rg = $x.rg }   # 기계 참고범위 {항목: '하한-상한'}
  try { Fb 'Put' "rooms/$ROOM/labv/$(NoKey $x.id)/$uk" $body | Out-Null; Log "🧪 수치 $($x.items.Count)개 저장$(if ($body.rg) { " (참고범위 $($body.rg.Count)개)" }) · $uk #$($x.id)" } catch { Log "수치 저장 실패: $($_.Exception.Message)" }
  if ($saaHit) { try { Handle 'SAA' $x.id } catch {} }   # SAA 오더 도착 표시 (3분 안 같은 번호는 한 번만)
}
function Lab-Prune {
  try {
    $v = Fb 'Get' "rooms/$ROOM/labv" $null; if (-not $v) { return }
    $cut = (NowMs) - 3 * 86400000
    foreach ($a in $v.PSObject.Properties) { $keep = $false; foreach ($b in $a.Value.PSObject.Properties) { if ($b.Value.t -and [int64]$b.Value.t -ge $cut) { $keep = $true } }; if (-not $keep) { Fb 'Delete' "rooms/$ROOM/labv/$($a.Name)" $null | Out-Null } }
  } catch {}
}
function Lab-Feed([string]$p, [string]$u, [string]$asc, [string]$id) {
  Raw-Save $u $asc
  if ($id) { Lab-Flush $p; $script:LPEND[$p] = @{ id = $id; u = $u; items = [ordered]@{}; raw = ''; t = Get-Date } }
  $x = $script:LPEND[$p]; if (-not $x) { return }
  $x.raw = "$($x.raw)$asc"; $x.t = Get-Date   # 줄이 나뉘어 와도 이어 붙였다가 끝날 때 한 번에 뽑음
  if ($asc -match '(^|[\r\n\x02])\d?L\|' -or $asc -match '\x04') { Lab-Flush $p }
}
function Lab-Tick { foreach ($p in @($script:LPEND.Keys)) { if (((Get-Date) - $script:LPEND[$p].t).TotalSeconds -ge 20) { Lab-Flush $p } }; try { Stk-Drain } catch {} }
# ---------- 검사 시약·키트 재고 자동 차감 (재고 앱 expiry-app 연결) ----------
# 켜는 법: 이 PC의 %APPDATA%\songpabaro-lis\stock.json 파일에  {"room":"재고 앱 병원 코드"}  를 넣으면 켜져요.
#          처음엔  {"room":"병원코드","dry":true}  로 두면 실제로 빼지 않고 기록(log.txt)에만 "이렇게 뺄 거예요"를 남겨요.
#          파일이 없으면 이 기능은 아무것도 하지 않아요. (그래서 새 버전을 받아도 기존 동작은 그대로예요)
# 하는 일: 장비가 보낸 원문 한 줄마다 쓴 시약을 세서, "기계|항목" 이름으로 재고 앱의 키트(LIS 항목이 연결된 것)를 찾아 개수를 빼요(유통기한 빠른 것부터).
#          동물번호를 안 넣은 결과도 세요. 계산으로 나오는 값(BUN/CRE·GLOB 등)은 시약을 안 쓰니 안 세요.
#          연결된 키트가 없는 처음 보는 항목은 재고 앱에 "새 키트 알림"으로 올려요. 케어 노트 DB·인투벳·LIS에는 아무것도 쓰지 않아요.
# 한계: QC·재검·버린 슬라이드는 LIS에 안 떠서 못 빼요 (재고 앱의 실사 조정으로 맞춰요).
$STKF   = Join-Path $DIR 'stock.json'
$STKAF  = Join-Path $DIR 'stock-auth.json'
$STKSF  = Join-Path $DIR 'stock-seen.json'
$STKQF  = Join-Path $DIR 'stock-queue.json'   # 아직 못 뺀 것(인터넷이 끊겨도, 껐다 켜도 이어서)
$STKPF  = Join-Path $DIR 'stock-pack.json'    # i-Smart 카트리지마다 마지막으로 본 검사 번호
$STKKEY = 'AIzaSyDHY7Qdry-lY-dBFAx2MlW4MBxA48_jitg'
$STKDB  = 'https://handoff-7772b-default-rtdb.asia-southeast1.firebasedatabase.app'
$script:STKROOM = $null; $script:STKDRY = $false; $script:STKCFGT = [datetime]::MinValue
$script:STKA = $null; $script:STKTOK = $null; $script:STKEXP = [datetime]::MinValue
$script:STKMAP = $null; $script:STKMAPT = [datetime]::MinValue
$script:STKLOTS = $null; $script:STKLOTT = [datetime]::MinValue
$script:STKSEEN = $null; $script:STKPK = $null; $script:STKH = ''
$script:STKQ = New-Object System.Collections.ArrayList; $script:STKQL = $false
function Stk-Room {
  if (((Get-Date) - $script:STKCFGT).TotalSeconds -lt 60) { return $script:STKROOM }
  $script:STKCFGT = Get-Date; $script:STKROOM = $null; $script:STKDRY = $false
  try {
    if (Test-Path $STKF) {
      $c = Get-Content $STKF -Raw -Encoding UTF8 | ConvertFrom-Json
      $r = ("" + $c.room) -replace '[^A-Za-z0-9_-]', ''
      if ($r -and $c.on -ne $false) { $script:STKROOM = $r; $script:STKDRY = ($c.dry -eq $true) }
    }
  } catch { Log "재고 설정 파일을 읽지 못했어요: $($_.Exception.Message)" }
  return $script:STKROOM
}
function Stk-Tok {
  if ($script:STKTOK -and (Get-Date) -lt $script:STKEXP) { return $script:STKTOK }
  if (-not $script:STKA -and (Test-Path $STKAF)) { try { $script:STKA = Get-Content $STKAF -Raw -Encoding UTF8 | ConvertFrom-Json } catch { $script:STKA = $null } }
  $r = $null
  if ($script:STKA -and $script:STKA.rt) {
    try { $r = Invoke-RestMethod -Method Post -Uri "https://securetoken.googleapis.com/v1/token?key=$STKKEY" -ContentType 'application/x-www-form-urlencoded' -Body ("grant_type=refresh_token&refresh_token=" + [uri]::EscapeDataString("$($script:STKA.rt)")) -TimeoutSec 20 } catch { $r = $null }
  }
  if ($r -and $r.id_token) {
    $script:STKA = [pscustomobject]@{ uid = $r.user_id; rt = $r.refresh_token }
    $script:STKTOK = $r.id_token; $script:STKEXP = (Get-Date).AddSeconds([int]$r.expires_in - 120)
  } else {
    $r = Invoke-RestMethod -Method Post -Uri "https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=$STKKEY" -ContentType 'application/json' -Body '{"returnSecureToken":true}' -TimeoutSec 20
    $script:STKA = [pscustomobject]@{ uid = $r.localId; rt = $r.refreshToken }
    $script:STKTOK = $r.idToken; $script:STKEXP = (Get-Date).AddSeconds([int]$r.expiresIn - 120)
  }
  $script:STKA | ConvertTo-Json | Set-Content -Path $STKAF -Encoding UTF8
  return $script:STKTOK
}
function Stk-Api([string]$method, [string]$path, $body) {
  $room = Stk-Room; if (-not $room) { throw '재고 연결이 꺼져 있어요' }
  $u = "$STKDB/expiry/$room/$path.json?auth=$(Stk-Tok)"
  if ($null -ne $body) {
    $j = if ($body -is [string]) { $body } else { $body | ConvertTo-Json -Depth 8 -Compress }
    return Invoke-RestMethod -Method $method -Uri $u -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($j)) -TimeoutSec 20
  }
  return Invoke-RestMethod -Method $method -Uri $u -TimeoutSec 20
}
# 재고 앱이 쓰는 이름 규칙과 같아야 해요: . $ # [ ] / 는 _ 로 바꿈
function Stk-Key([string]$s) { return (("" + $s).Trim() -replace '[.$#\[\]/]', '_') }
function Stk-Map {
  if ($script:STKMAP -and ((Get-Date) - $script:STKMAPT).TotalSeconds -lt 120) { return $script:STKMAP }
  $m = New-Object System.Collections.Hashtable   # 대소문자 구분
  $ps = Stk-Api 'Get' 'core/products' $null
  if ($ps) {
    foreach ($a in $ps.PSObject.Properties) {
      $p = $a.Value
      if ($p -and $p.name -and $p.lis) { foreach ($k in $p.lis.PSObject.Properties) { if ($k.Value -and -not $m.ContainsKey($k.Name)) { $m[$k.Name] = [pscustomobject]@{ pid = $a.Name; name = "$($p.name)" } } } }
    }
  }
  $script:STKMAP = $m; $script:STKMAPT = Get-Date
  return $m
}
# 검사 한 번에 항목이 20개씩 오니까, 로트 목록은 잠깐(15초) 기억해 두고 다시 써요(트래픽)
function Stk-Lots([string]$prod) {
  if (-not $script:STKLOTS -or ((Get-Date) - $script:STKLOTT).TotalSeconds -ge 15) { $script:STKLOTS = Stk-Api 'Get' 'core/lots' $null; $script:STKLOTT = Get-Date }
  $today = (Get-Date).ToString('yyyy-MM-dd'); $mine = @()
  if ($script:STKLOTS) { foreach ($a in $script:STKLOTS.PSObject.Properties) { $l = $a.Value; if ($l -and "$($l.pid)" -ceq $prod -and [int]$l.qty -gt 0 -and "$($l.exp)" -ge $today) { $mine += [pscustomobject]@{ id = $a.Name; exp = "$($l.exp)"; qty = [int]$l.qty; o = $l } } } }
  return @($mine | Sort-Object exp)
}
# 기한이 남은 것 중 빠른 것부터 $e.n 개를 빼요. 뺀 만큼 $e.n 을 바로 줄여서, 중간에 끊겨 다시 해도 두 번 빠지지 않아요
function Stk-Take($hit, $e, [string]$type) {
  foreach ($l in @(Stk-Lots $hit.pid)) {
    if ([int]$e.n -le 0) { break }
    $take = [Math]::Min([int]$e.n, $l.qty)
    Stk-Api 'Patch' "core/lots/$($l.id)" @{ qty = @{ '.sv' = @{ increment = -$take } } } | Out-Null
    $e.n = [int]$e.n - $take; $l.o.qty = $l.qty - $take
    try {
      $gid = 'gL' + (NowMs) + (Get-Random -Maximum 9999)
      Stk-Api 'Put' "logs/$gid" @{ t = (NowMs); type = $type; pid = $hit.pid; lid = $l.id; d = -$take; from = $l.qty; to = ($l.qty - $take); name = $hit.name; exp = $l.exp; grp = $gid; by = 'LIS 자동' } | Out-Null
    } catch {}
  }
}
# 기계에 새 카트리지가 들어옴: 앞 팩에 남은 것은 폐기로 적고, 개봉 후 유효일(21일) 계산을 지금부터. 재고 앱에서 이미 '새 팩 열기'를 했으면(12시간 안) 그대로 둬요
function Stk-NewPack($hit, $e) {
  $p = Stk-Api 'Get' "core/products/$($hit.pid)" $null
  if (-not $p -or -not $p.packDays) { return }
  if ($p.openAt -and ((NowMs) - [int64]$p.openAt) -lt 43200000) { return }
  $per = 1; if ($p.per) { $per = [int]$p.per }
  $tot = 0; foreach ($l in @(Stk-Lots $hit.pid)) { $tot += $l.qty }
  $rest = 0; if ($per -gt 1) { $rest = $tot % $per }
  if ($script:STKDRY) { Log "🧪 (시험 중) 새 카트리지 $($e.pk) → 실제로는 앞 팩에 남은 ${rest}개를 폐기로 적고 $($p.packDays)일 계산을 시작해요: $($hit.name)"; return }
  if ($rest -gt 0) { Stk-Take $hit ([pscustomobject]@{ n = $rest }) 'dis' }
  Stk-Api 'Patch' "core/products/$($hit.pid)" @{ openAt = @{ '.sv' = 'timestamp' }; openLot = "$($e.pk)"; openExp = $null } | Out-Null
  Log "🆕 $($hit.name): 새 카트리지 $($e.pk) · 앞 팩에 남은 ${rest}개 폐기 · $($p.packDays)일 계산 시작"
}
# 키트 하나(항목 $e.key)가 $e.n 개 쓰였다: 연결된 키트에서 빼고, 없으면 새 키트 알림으로 올린다
function Stk-Use($e) {
  $key = "$($e.key)"; $hit = (Stk-Map)[$key]; $n0 = [int]$e.n
  $x = ''; if ($e.pk) { $x = " · 카트리지 $($e.pk) $($e.s)" }
  if (-not $hit) {
    if ($script:STKDRY) { Log "🧪 (시험 중) 재고 앱에 연결 안 된 항목이에요 → 실제로는 새 키트 알림으로 올라가요: $key$x"; return }
    Stk-Api 'Patch' ("core/kitunk/" + [uri]::EscapeDataString($key)) @{ n = @{ '.sv' = @{ increment = $n0 } }; t = @{ '.sv' = 'timestamp' } } | Out-Null
    Log "🧪 재고 앱에 연결 안 된 항목 → 새 키트 알림으로 올렸어요: $key$x"
    return
  }
  if ($e.nw) { Stk-NewPack $hit $e; $e.nw = $false }
  if ($script:STKDRY) { Log "🧪 (시험 중) 빼려던 것: $($hit.name) −$n0 ($key$x)"; return }
  Stk-Take $hit $e 'open'
  if ([int]$e.n -gt 0) { Log "⚠ 재고 부족: $($hit.name) ($key) · $($e.n)개는 뺄 재고가 없어요" } else { Log "📦 $($hit.name) −$n0 ($key$x)" }
}
# 같은 원문이 또 들어와도(기계에서 다시 보내기 등) 한 번만. 24시간, 껐다 켜도 이어지게 파일에 보관
function Stk-Seen([string]$k) {
  if ($null -eq $script:STKSEEN) {
    $script:STKSEEN = @{}
    try { if (Test-Path $STKSF) { $o = Get-Content $STKSF -Raw -Encoding UTF8 | ConvertFrom-Json; foreach ($p in $o.PSObject.Properties) { $script:STKSEEN[$p.Name] = [int64]$p.Value } } } catch {}
  }
  $now = NowMs
  if ($script:STKSEEN.ContainsKey($k) -and ($now - $script:STKSEEN[$k]) -lt 86400000) { return $true }
  $script:STKSEEN[$k] = $now
  foreach ($x in @($script:STKSEEN.Keys)) { if (($now - $script:STKSEEN[$x]) -gt 90000000) { $script:STKSEEN.Remove($x) } }
  try { $script:STKSEEN | ConvertTo-Json -Compress | Set-Content -Path $STKSF -Encoding UTF8 } catch {}
  return $false
}
function Stk-Hash([string]$s) {
  $h = [Security.Cryptography.SHA1]::Create()
  try { return ([BitConverter]::ToString($h.ComputeHash([Text.Encoding]::UTF8.GetBytes($s))) -replace '-', '').Substring(0, 20) } finally { $h.Dispose() }
}
# 원문 한 줄에서 쓴 시약·키트 이름들 (2026-12 실제 기록으로 확인한 모양)
#   NX700·AU10V: 'R,'로 시작하는 결과 줄의 항목마다 1 (빗금이 든 것·GLOB·GLB·OSM 은 계산값이라 제외, Na·K·Cl 은 슬라이드 한 장이라 Na 하나로)
#   i-Smart: 'O|' 줄마다 실행 1회 · CBC(BC-2800): 결과 한 줄이 1회 · AniKo: 한 줄에 한 검사
function Stk-FromRaw([string]$uk, [string]$asc) {
  $out = @()
  if ($uk -eq 'NX700' -or $uk -eq 'AU10V') {
    if ($asc -notmatch '^[\x00-\x1F]*R,') { return $out }
    $ns = @()
    foreach ($m in [regex]::Matches($asc, ',\s*(?<n>[A-Za-z][A-Za-z0-9\-\./]{0,11})\s*,[^,A-Za-z0-9]{0,2},')) {
      $n = $m.Groups['n'].Value.Trim()
      if ($n -match '/' -or $n -match '^(v-?)?(GLOB|GLB|OSM)' -or $ns -ccontains $n) { continue }
      $ns += $n
    }
    foreach ($n in $ns) { if ($ns -ccontains 'Na-PS' -and ($n -ceq 'K-PS' -or $n -ceq 'Cl-PS')) { continue }; $out += (Stk-Key "$uk|$n") }
  }
  elseif ($uk -eq 'ISMART') { foreach ($m in [regex]::Matches($asc, '(?:^|[\x02\r\n])\d?O\|\d+\|')) { $out += 'ISMART|run' } }
  elseif ($uk -eq 'BC2800') { if ($asc -match '^\x02?A\d{8}[\d\* ]{60,}') { $out += 'BC2800|run' } }
  elseif ($uk -eq 'ANIKO') {
    $m = [regex]::Match($asc, '^\x02?\s*,\s*\d*\s*,\s*\d{8}\s\d{1,2}:\d{2}:\d{2}\s*,(?<s>canine|feline),(?<i>[A-Za-z][A-Za-z0-9\-\+ ]{0,24}),', 'IgnoreCase')
    if ($m.Success) { $out += (Stk-Key "$uk|$($m.Groups['s'].Value)_$($m.Groups['i'].Value.Trim())") }
  }
  return $out
}
# i-Smart 는 카트리지 번호와 그 카트리지의 몇 번째 검사인지를 함께 보내요(예: 260824-2-104-S32).
# 앞 번호와의 차이만큼 빼서 놓친 실행까지 맞추고, 처음 보는 카트리지면 새 팩이 들어간 것으로 봐요. (번호 뜻은 2026-12-06~23 기록에서 짐작한 것 · 시험 중 확인)
function Stk-Cart([string]$f) {
  $m = [regex]::Match($f.Trim(), '^(?<p>.{3,40})-(?<k>[A-Za-z])(?<n>\d{1,4})$')
  if (-not $m.Success) { return [pscustomobject]@{ n = 1; pk = ''; s = ''; nw = $false } }   # 모르는 모양이면 실행 1회로만
  if ($null -eq $script:STKPK) {
    $script:STKPK = @{}
    try { if (Test-Path $STKPF) { $o = Get-Content $STKPF -Raw -Encoding UTF8 | ConvertFrom-Json; foreach ($a in $o.PSObject.Properties) { $h0 = @{}; foreach ($b in $a.Value.PSObject.Properties) { $h0[$b.Name] = [int64]$b.Value }; $script:STKPK[$a.Name] = $h0 } } } catch {}
  }
  $pk = $m.Groups['p'].Value; $k = $m.Groups['k'].Value.ToUpper(); $no = [int]$m.Groups['n'].Value; $n = 1; $nw = $false
  $other = $script:STKPK.Count -gt 0
  if (-not $script:STKPK.ContainsKey($pk)) {
    $script:STKPK[$pk] = @{}
    if ($other -and $no -le 10) { $nw = $true; $n = $no }   # 뒤 번호부터 처음 보이면(옛 결과 다시 보내기 등) 새 팩으로 보지 않고 1번만
  } elseif ($script:STKPK[$pk].ContainsKey($k)) { $n = [Math]::Max(0, $no - [int]$script:STKPK[$pk][$k]) }
  $h = $script:STKPK[$pk]
  if ($n -gt 30) { Log "⚠ i-Smart 검사 번호가 갑자기 크게 늘었어요 ($pk $k$no) · 1번만 뺄게요"; $n = 1 }
  if (-not $h.ContainsKey($k) -or $no -gt [int]$h[$k]) { $h[$k] = [int64]$no }
  $h['_t'] = [int64](NowMs)
  if ($script:STKPK.Count -gt 10) { $o1 = @($script:STKPK.Keys | Sort-Object { $script:STKPK[$_]['_t'] })[0]; $script:STKPK.Remove($o1) }
  try { $script:STKPK | ConvertTo-Json -Depth 4 -Compress | Set-Content -Path $STKPF -Encoding UTF8 } catch {}
  return [pscustomobject]@{ n = $n; pk = $pk; s = "$k$no"; nw = $nw }
}
function Stk-QSave {
  try {
    if ($script:STKQ.Count) { ConvertTo-Json -InputObject @($script:STKQ.ToArray()) -Depth 4 -Compress | Set-Content -Path $STKQF -Encoding UTF8 }
    elseif (Test-Path $STKQF) { Remove-Item $STKQF -Force }
  } catch {}
}
function Stk-QLoad {
  if ($script:STKQL) { return }; $script:STKQL = $true
  try {
    if (Test-Path $STKQF) {
      $a = Get-Content $STKQF -Raw -Encoding UTF8 | ConvertFrom-Json
      foreach ($q in $a) { if ($q -and $q.key) { [void]$script:STKQ.Add([pscustomobject]@{ key = "$($q.key)"; n = [int]$q.n; pk = "$($q.pk)"; s = "$($q.s)"; nw = [bool]$q.nw; t = [int64]$q.t; tries = 0; nt = [int64]0 }) } }
      if ($script:STKQ.Count) { Log "재고 차감 $($script:STKQ.Count)건을 이어서 해요" }
    }
  } catch {}
}
function Stk-Drain {
  Stk-QLoad
  if (-not $script:STKQ.Count) { return }
  if (-not (Stk-Room)) { $script:STKQ.Clear(); Stk-QSave; return }
  foreach ($e in @($script:STKQ.ToArray())) {
    if ([int64]$e.nt -gt (NowMs)) { break }
    try { Stk-Use $e; $script:STKQ.Remove($e); Stk-QSave }
    catch {
      # 실패하면 5초·10초·20초… 최대 5분 간격으로 다시(예전엔 1~2분 만에 포기해서, 인터넷이 잠깐 끊기면 그 검사가 재고에서 안 빠졌어요)
      $script:STKLOTT = [datetime]::MinValue; $e.tries = [int]$e.tries + 1
      if (((NowMs) - [int64]$e.t) -gt 86400000) { $script:STKQ.Remove($e); Log "재고 차감을 포기했어요(하루 넘게 실패): $($e.key)" }
      else {
        $e.nt = [int64]((NowMs) + [Math]::Min(300000, 5000 * [Math]::Pow(2, [Math]::Min(7, $e.tries - 1))))
        if ($e.tries -eq 1 -or $e.tries % 10 -eq 0) { Log "재고 차감 실패, 나중에 다시 시도해요: $($e.key) · $(ErrTxt $_)" }
      }
      Stk-QSave; break
    }
  }
}
# 장비 원문 한 줄이 들어올 때마다: 쓴 시약을 세어 대기열에 넣기만 하고, 실제로 빼는 건 Lab-Tick 이 이어서 해요
function Stk-Raw([string]$u, [string]$asc) {
  if ($asc.Length -lt 10 -or -not (Stk-Room)) { return }
  $uk = UnitKey $u; if (-not $uk) { return }
  if ($uk -eq 'ISMART' -and $asc -match '(?:^|[\x02\r\n])\d?H\|') { $script:STKH = $asc }   # 보낸 시각이 든 머리줄 → 검사 번호 줄이 같아도 다른 실행으로 구분
  $ks = @(Stk-FromRaw $uk $asc); if (-not $ks.Count) { return }
  $hd = ''; if ($uk -eq 'ISMART') { $hd = $script:STKH }
  if (Stk-Seen (Stk-Hash "$uk|$hd|$asc")) { return }
  Stk-QLoad
  foreach ($k in $ks) {
    $e = [pscustomobject]@{ key = $k; n = 1; pk = ''; s = ''; nw = $false; t = [int64](NowMs); tries = 0; nt = [int64]0 }
    if ($uk -eq 'ISMART') {
      $c = Stk-Cart ([regex]::Match($asc, 'O\|\d+\|[^|]*\|(?<f>[^|]*)').Groups['f'].Value)
      $e.n = $c.n; $e.pk = $c.pk; $e.s = $c.s; $e.nw = $c.nw
      if ($e.n -le 0) { Log "ℹ i-Smart 같은 검사 번호가 또 왔어요 ($($e.pk) $($e.s)) · 빼지 않아요"; continue }
    }
    [void]$script:STKQ.Add($e)
  }
  Stk-QSave
}

function Parse-LogText([string]$p, [string]$txt) {
  $out = @()
  foreach ($line in ($txt -split "`r?`n")) {
    if ($line -match '\]\s*\[(?<u>(FDC|BC-|TTAni|[iI]-Smart|V\s*-?\s*200|KOIN)[^\]]*)\]\s*$') { $script:LUNIT[$p] = $Matches['u'].Trim(); continue }
    $m = [regex]::Match($line, '\]\s*\[\s*(?<h>(?:[0-9A-Fa-f]{2}\s+)+[0-9A-Fa-f]{2})\s*\]')
    if ($m.Success) {
      $bytes = [byte[]]($m.Groups['h'].Value.Trim() -split '\s+' | ForEach-Object { [Convert]::ToByte($_, 16) })
      $asc = [Text.Encoding]::ASCII.GetString($bytes)
      if ($Diag) { Log "[진단] 풀어 쓴 원문 ($($script:LUNIT[$p])): $($asc -replace '[\x00-\x1F]', '·')" }
      try { Stk-Raw ("" + $script:LUNIT[$p]) $asc } catch { Log "재고 계산 오류: $($_.Exception.Message)" }   # 동물번호가 없는 결과도 시약은 썼으니 셈
      $fid = ''
      foreach ($rx in $IDRX) { $mm = [regex]::Match($asc, $rx); if ($mm.Success -and $script:LUNIT[$p]) { $fid = $mm.Groups['id'].Value.TrimStart('0'); $out += [pscustomobject]@{ u = $script:LUNIT[$p]; d = ''; tm = ''; id = $fid }; break } }
      try { Lab-Feed $p ("" + $script:LUNIT[$p]) $asc $fid } catch {}
      continue
    }
    $m2 = [regex]::Match($line, $LRX)
    if ($m2.Success) { $out += [pscustomobject]@{ u = $m2.Groups['u'].Value; d = $m2.Groups['d'].Value; tm = $m2.Groups['tm'].Value; id = $m2.Groups['id'].Value } }
  }
  return $out
}
function LogFiles {
  $day = (Get-Date).Day.ToString(); $dd = (Get-Date).ToString('dd')   # 6.Log / 06.Log 둘 다 (1~9일에 못 찾던 문제)
  $fs = @()
  foreach ($d in $LOGDIRS) { if (Test-Path $d) { foreach ($n in (@("$day.Log", "$dd.Log") | Select-Object -Unique)) { $p = Join-Path $d $n; if (Test-Path $p) { $fs += $p } } } }
  return $fs
}
function Tail-Logs([switch]$init) {
  $found = @()
  foreach ($p in (LogFiles)) {
    try {
      $len = (Get-Item $p).Length
      # 날짜가 바뀌어 방금 새로 생긴 기록 파일은 처음부터 읽음 (1/2, 예전엔 그날 첫 결과를 건너뛸 수 있었음) · 오래된 파일이 이제야 보인 것이면 지금처럼 끝부터
      if (-not $init -and -not $script:LPOS.ContainsKey($p) -and [Math]::Abs(((Get-Date) - (Get-Item $p).CreationTime).TotalMinutes) -lt 10) { $script:LPOS[$p] = 0 }
      if ($init -or -not $script:LPOS.ContainsKey($p)) {
        $script:LPOS[$p] = $len
        if ($Diag -and $false) {
          $fsx = [IO.File]::Open($p, 'Open', 'Read', 'ReadWrite'); $st0 = [Math]::Max(0, $len - 1500); $fsx.Seek($st0, 'Begin') | Out-Null
          $buf = New-Object byte[] ($len - $st0); [void]$fsx.Read($buf, 0, $buf.Length); $fsx.Close()
          $lines = (Decode $buf) -split "`r?`n" | Where-Object { $_.Trim() } | Select-Object -Last 4
          Log "[진단] $p 마지막 줄:"; foreach ($l in $lines) { Log "   $l" }
        }
        continue
      }
      $pos = $script:LPOS[$p]
      if ($len -lt $pos) { $pos = 0 }
      if ($len -eq $pos) { continue }
      $fs2 = [IO.File]::Open($p, 'Open', 'Read', 'ReadWrite'); $fs2.Seek($pos, 'Begin') | Out-Null
      $buf = New-Object byte[] ($len - $pos); [void]$fs2.Read($buf, 0, $buf.Length); $fs2.Close()
      $script:LPOS[$p] = $len
      $txt = Decode $buf
      if ($Diag) { foreach ($l in ($txt -split "`r?`n" | Where-Object { $_.Trim() } | Select-Object -First 6)) { Log "[진단] 기록: $l" } }
      $found += @(Parse-LogText $p $txt)
    } catch { Log "기록 파일 읽기 실패: $p · $($_.Exception.Message)" }
  }
  return $found
}

# ---------- 🧫 요검사기(anvajo fluidlab 1 vet) 엑셀 결과 읽기 ----------
# 진료실·처치실 datalab에서 Export(엑셀 체크) → 서버 PC 공유 폴더의 urine 폴더에 xlsx가 생기면 읽어서
# Patient ID(동물번호)로 케어 노트에 수치를 올리고(🧪 설정이 수집·사용일 때), 진행 중 오더에 '결과 도착'을 표시합니다.
# 폴더는 읽기만 합니다. 감시 폴더를 직접 정하려면 %APPDATA%\songpabaro-lis\urine-dir.txt 에 경로 한 줄.
$URINEF = Join-Path $DIR 'urine-dir.txt'
$URSEEN = Join-Path $DIR 'urine-seen.txt'
$script:UDIR = $null; $script:UDIRT = [datetime]::MinValue; $script:UNEXT = [datetime]::MinValue; $script:UFAIL = @{}
$script:USEEN = @{}; $script:UCUT = (Get-Date).AddDays(-2)
if (Test-Path $URSEEN) { try { foreach ($l in (Get-Content $URSEEN -Encoding UTF8)) { if ($l) { $script:USEEN[$l] = 1 } } } catch {} }
else { $script:UCUT = (Get-Date).AddHours(-3) }   # 처음 켤 때는 최근 3시간 파일만 (예전 결과가 한꺼번에 알림으로 뜨지 않게)
try { Add-Type -AssemblyName System.IO.Compression -ErrorAction SilentlyContinue } catch {}
function Urine-Seen([string]$k) {
  $script:USEEN[$k] = 1
  try {
    Add-Content -Path $URSEEN -Value $k -Encoding UTF8
    if ($script:USEEN.Count -gt 3000) { $keep = @(Get-Content $URSEEN -Encoding UTF8 | Select-Object -Last 1500); $keep | Set-Content -Path $URSEEN -Encoding UTF8; $script:USEEN = @{}; foreach ($l in $keep) { if ($l) { $script:USEEN[$l] = 1 } } }
  } catch {}
}
function Urine-Dir {
  if ($script:UDIR -and (Test-Path $script:UDIR -PathType Container)) { return $script:UDIR }
  if (((Get-Date) - $script:UDIRT).TotalMinutes -lt 10) { return $null }
  $script:UDIRT = Get-Date; $script:UDIR = $null
  $c = New-Object System.Collections.Generic.List[string]
  try { if (Test-Path $URINEF) { $c.Add((Get-Content $URINEF -Raw -Encoding UTF8).Trim()) } } catch {}
  try {
    foreach ($s in @(Get-SmbShare -ErrorAction SilentlyContinue | Where-Object { $_.Name -notmatch '\$$' -and $_.Path })) {
      if ((Split-Path $s.Path -Leaf) -match '^urine$') { $c.Add($s.Path) } else { $c.Add((Join-Path $s.Path 'urine')) }
    }
  } catch {}
  foreach ($d in 'C', 'D', 'E') { $c.Add("${d}:\public\urine"); $c.Add("${d}:\Users\Public\urine"); $c.Add("${d}:\urine") }
  foreach ($p in $c) { if ($p -and (Test-Path $p -PathType Container)) { $script:UDIR = $p; Log "🧫 요검사 폴더 감시: $p"; return $p } }
  if ($Diag) { Log "[진단] 요검사 폴더를 못 찾았어요 · 찾아본 곳: $(($c | Select-Object -Unique) -join ' , ')" }
  return $null
}
# xlsx(압축 파일) 안의 첫 시트를 표(행 배열)로 읽기 · 엑셀 프로그램 없이
function Xlsx-Rows([string]$f) {
  $fs = [IO.File]::Open($f, 'Open', 'Read', 'ReadWrite')
  $z = $null
  try {
    $z = New-Object System.IO.Compression.ZipArchive($fs, [System.IO.Compression.ZipArchiveMode]::Read)
    $rd = { param($n) $e = $z.GetEntry($n); if (-not $e) { return $null }; $sr = New-Object IO.StreamReader($e.Open(), [Text.Encoding]::UTF8); try { $sr.ReadToEnd() } finally { $sr.Close() } }
    $ss = New-Object System.Collections.Generic.List[string]
    $sx = & $rd 'xl/sharedStrings.xml'
    if ($sx) { foreach ($si in ([xml]$sx).SelectNodes("//*[local-name()='si']")) { $ss.Add($si.InnerText) } }
    $sn = 'xl/worksheets/sheet1.xml'
    if (-not $z.GetEntry($sn)) { $sn = (@($z.Entries | Where-Object { $_.FullName -like 'xl/worksheets/*.xml' }) | Select-Object -First 1).FullName }
    if (-not $sn) { return ,@() }
    $wx = [xml](& $rd $sn)
    $rows = New-Object System.Collections.Generic.List[object]
    foreach ($r in $wx.SelectNodes("//*[local-name()='sheetData']/*[local-name()='row']")) {
      $cells = @{}; $max = -1; $col = -1
      foreach ($c in $r.SelectNodes("*[local-name()='c']")) {
        $ref = [regex]::Match($c.GetAttribute('r'), '^[A-Za-z]+').Value.ToUpper()
        if ($ref) { $col = 0; foreach ($ch in $ref.ToCharArray()) { $col = $col * 26 + ([int]$ch - 64) }; $col-- } else { $col++ }
        $t = $c.GetAttribute('t'); $vn = $c.SelectSingleNode("*[local-name()='v']"); $v = $(if ($vn) { $vn.InnerText } else { '' })
        if ($t -eq 's' -and $v -ne '') { $v = $ss[[int]$v] } elseif ($t -eq 'inlineStr') { $v = $c.InnerText }
        $cells[$col] = ("" + $v).Trim(); if ($col -gt $max) { $max = $col }
      }
      $arr = New-Object string[] ($max + 1); for ($i = 0; $i -le $max; $i++) { $arr[$i] = $(if ($cells.ContainsKey($i)) { $cells[$i] } else { '' }) }
      $rows.Add($arr)
    }
    return ,$rows.ToArray()
  } finally { if ($z) { $z.Dispose() }; $fs.Close() }
}
# 엑셀 칸 이름 → 케어 노트 항목 이름 (혈액 RBC·WBC와 섞이지 않게 U- 붙임) · 세포·결정·원주는 /µL
$UCOL = [ordered]@{ 'SG' = @('USG', ''); 'RBC' = @('U-RBC', '/µL'); 'WBC' = @('U-WBC', '/µL'); 'Squamous EC' = @('U-SEC', '/µL'); 'Non-Squamous EC' = @('U-nSEC', '/µL')
  'CaOx - dihydrates' = @('U-CaOx', '/µL'); 'Struvites' = @('U-STR', '/µL'); 'Crystals - unclassified' = @('U-결정기타', '/µL'); 'Casts - hyaline' = @('U-HYC', '/µL'); 'Casts - non-hyaline' = @('U-nHYC', '/µL')
  'Bacteria' = @('U-세균', ''); 'Urine color' = @('U-색', ''); 'Urine clarity' = @('U-투명도', ''); 'Sample source' = @('U-채뇨', ''); 'Dilution' = @('U-희석', '') }
function Urine-File($fi) {
  $rows = Xlsx-Rows $fi.FullName
  if ($rows.Count -lt 2) { Log "🧫 요검사 파일에 결과 줄이 없어요: $($fi.Name)"; return }
  $hd = $rows[0]; $ix = @{}; for ($i = 0; $i -lt $hd.Count; $i++) { if ($hd[$i] -and -not $ix.ContainsKey($hd[$i])) { $ix[$hd[$i]] = $i } }
  if (-not $ix.ContainsKey('Patient ID')) { Log "🧫 요검사 파일 형식이 달라요 (Patient ID 칸 없음): $($fi.Name)"; return }
  $mode = Lab-Mode
  for ($r = 1; $r -lt $rows.Count; $r++) {
    $row = $rows[$r]; $get = { param($n) if ($ix.ContainsKey($n) -and $ix[$n] -lt $row.Count) { $row[$ix[$n]] } else { '' } }
    $pid0 = (& $get 'Patient ID'); $dt = (& $get 'Date'); $dev = (& $get 'Device')
    if (-not $pid0 -and -not $dt) { continue }
    $no = NoKey $pid0
    $rk = "R|$(if ($no -and $pid0 -match '^\s*\d+\s*$') { $no } else { $pid0 })|$dt"
    if ($script:USEEN.ContainsKey($rk)) { continue }   # 여러 PC에서 같은 결과를 또 내보내도 한 번만
    $items = [ordered]@{}
    foreach ($k in $UCOL.Keys) { $v = (& $get $k); if ($v -and $v -notmatch '^(unspecified|n/?a|-)$') { $items[$UCOL[$k][0]] = ($v + $(if ($UCOL[$k][1] -and $v -match '\d') { ' ' + $UCOL[$k][1] } else { '' })).Trim() } }
    if ($Diag) { Log "[진단] 요검사 줄: ID '$pid0' · $dt · $(($items.Keys | ForEach-Object { "$_ $($items[$_])" }) -join ', ')" }
    if (-not ($pid0 -match '^\s*\d+\s*$') -or -not $no) {
      Log "🧫 요검사 결과 · Patient ID '$pid0' 는 동물번호가 아니라 카드에 연결 못 했어요 ($dt)"
      Ev "recv" "🧫 요검사 결과 · 번호 확인 필요" "Patient ID '$pid0' ($dt) · datalab에 동물번호로 넣어야 카드에 연결돼요"
      Urine-Seen $rk; continue
    }
    if ($items.Count -and ($mode -eq 'collect' -or $mode -eq 'use')) {
      $u = ("fluidlab $(if ($dev) { $dev -replace '^fluidlab1vet-', '#' }) · $dt").Trim()
      Fb 'Put' "rooms/$ROOM/labv/$no/URINE" (@{ t = @{ '.sv' = 'timestamp' }; u = $u.Substring(0, [Math]::Min(60, $u.Length)); items = $items }) | Out-Null
      Log "🧫 요검사 수치 $($items.Count)개 저장 · #$no ($dt)"
    } elseif ($items.Count) { Log "🧫 요검사 #$no 결과 확인 · 🧪 설정이 '끔'이라 수치는 올리지 않았어요" }
    if ($mode -eq 'collect' -or $mode -eq 'use') { try { Urine-Img $fi $no $pid0 $dt ($rows.Count - 1) } catch { Log "🧫 요검사 사진 처리 실패: $($_.Exception.Message)" } }
    Handle 'fluidlab' $no
    Urine-Seen $rk
  }
}
# 🧫 현미경 사진: 같은 폴더에 함께 내보낸 사진(박스 표시)을 찾아 작게 줄여 uaimg/방/번호/측정시각 에 올림
# 케어 노트는 🧫 요검사 화면을 연 기기만 이 사진을 받음 (방 전체 실시간 연결에는 안 들어감) · 48시간 뒤 지움
$URIMG = Join-Path $DIR 'urine-img.txt'
$script:UIMGT = [datetime]::MinValue
try { Add-Type -AssemblyName System.Drawing -ErrorAction SilentlyContinue } catch {}
function Urine-ImgFind($fi, [string]$pid0, [string]$dt, [int]$nrows) {
  $d14 = ($dt -replace '\D', ''); $d8 = $(if ($d14.Length -ge 8) { $d14.Substring(0, 8) } else { '' }); $t6 = $(if ($d14.Length -ge 14) { $d14.Substring(8, 6) } else { '' })
  $cands = @(Get-ChildItem -Path $fi.DirectoryName -File -Recurse -Depth 1 -ErrorAction SilentlyContinue | Where-Object { $_.Extension -match '^\.(jpe?g|png|bmp|tiff?)$' -and [Math]::Abs(($_.LastWriteTime - $fi.LastWriteTime).TotalMinutes) -le 10 })
  $best = $null; $bs = -99
  foreach ($c in $cands) {
    $n = $c.Name.ToLower(); $sc = 0
    if ($pid0 -and $n -match [regex]::Escape($pid0.ToLower())) { $sc += 4 }
    if ($t6 -and ($n -replace '\D', '') -match $t6) { $sc += 4 } elseif ($d8 -and ($n -replace '\D', '') -match $d8) { $sc += 1 }
    if ($n -match 'holo') { $sc -= 9 }
    if ($n -match 'without|no_?box|nobox|raw') { $sc -= 2 } elseif ($n -match 'box') { $sc += 2 }
    if ($sc -gt $bs) { $bs = $sc; $best = $c }
  }
  if ($Diag) { Log "[진단] 요검사 사진 후보 $($cands.Count)개 · 고른 것: $(if ($best) { "$($best.Name) (점수 $bs)" } else { '없음' }) · $(($cands | Select-Object -First 8 | ForEach-Object { $_.Name }) -join ', ')" }
  if (-not $best) { return $null }
  if ($bs -lt 4 -and $nrows -gt 1) { return $null }   # 여러 마리 결과가 한 파일이면 번호·시각이 맞는 사진만
  return $best
}
function Urine-ImgData($f) {
  $img = [System.Drawing.Image]::FromFile($f.FullName)
  try {
    foreach ($mw in 1000, 800, 640) {
      $w = [Math]::Min($mw, $img.Width); $h = [int]($img.Height * $w / $img.Width)
      $bmp = New-Object System.Drawing.Bitmap($w, $h)
      $g = [System.Drawing.Graphics]::FromImage($bmp); $g.InterpolationMode = 'HighQualityBicubic'; $g.DrawImage($img, 0, 0, $w, $h); $g.Dispose()
      $enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
      $ep = New-Object System.Drawing.Imaging.EncoderParameters(1); $ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality, [long]70)
      $ms = New-Object IO.MemoryStream; $bmp.Save($ms, $enc, $ep); $bmp.Dispose()
      $b = $ms.ToArray(); $ms.Dispose()
      if ($b.Length -le 300KB -or $mw -eq 640) { return 'data:image/jpeg;base64,' + [Convert]::ToBase64String($b) }
    }
  } finally { $img.Dispose() }
}
function Urine-Img($fi, [string]$no, [string]$pid0, [string]$dt, [int]$nrows) {
  $key = ($dt -replace '\D', ''); if (-not $key) { return }
  $f = Urine-ImgFind $fi $pid0 $dt $nrows; if (-not $f) { return }
  try {
    $data = Urine-ImgData $f
    Fb 'Put' "uaimg/$ROOM/$no/$key" (@{ d = $data; t = @{ '.sv' = 'timestamp' }; n = $f.Name.Substring(0, [Math]::Min(80, $f.Name.Length)) }) | Out-Null
    Add-Content -Path $URIMG -Value "$no|$key|$((Get-Date).Ticks)" -Encoding UTF8
    Log "🧫 요검사 사진 올림 · #$no ($([int]($data.Length / 1365)) KB · $($f.Name))"
  } catch { Log "🧫 요검사 사진 올리기 실패 · #$no · $($_.Exception.Message) (Firebase 규칙에 uaimg 허용 필요할 수 있음)" }
}
function Urine-ImgPrune {
  if (((Get-Date) - $script:UIMGT).TotalMinutes -lt 60) { return }; $script:UIMGT = Get-Date
  if (-not (Test-Path $URIMG)) { return }
  $keep = New-Object System.Collections.Generic.List[string]; $cut = (Get-Date).AddHours(-48).Ticks
  foreach ($l in (Get-Content $URIMG -Encoding UTF8)) { $a = $l -split '\|'; if ($a.Count -lt 3) { continue }
    if ([long]$a[2] -lt $cut) { try { Fb 'Delete' "uaimg/$ROOM/$($a[0])/$($a[1])" $null | Out-Null } catch { $keep.Add($l) } } else { $keep.Add($l) } }
  try { $keep | Set-Content -Path $URIMG -Encoding UTF8 } catch {}
}
function Urine-Scan {
  if ((Get-Date) -lt $script:UNEXT) { return }
  $script:UNEXT = (Get-Date).AddSeconds(10)
  try { Urine-ImgPrune } catch {}
  $d = Urine-Dir; if (-not $d) { return }
  $now = Get-Date
  $fs = @(Get-ChildItem -Path $d -Filter '*.xlsx' -File -Recurse -Depth 2 -ErrorAction SilentlyContinue | Where-Object { $_.Name -notlike '~$*' -and $_.LastWriteTime -gt $script:UCUT -and $_.LastWriteTime -gt $now.AddDays(-2) -and $_.LastWriteTime -lt $now.AddSeconds(-3) } | Sort-Object LastWriteTime)
  foreach ($fi in $fs) {
    $fk = "F|$($fi.FullName)|$($fi.Length)|$($fi.LastWriteTime.Ticks)"
    if ($script:USEEN.ContainsKey($fk)) { continue }
    try { Urine-File $fi; Urine-Seen $fk; $script:UFAIL.Remove($fk) }
    catch {
      $n = 1 + [int]$script:UFAIL[$fk]; $script:UFAIL[$fk] = $n
      Log "🧫 요검사 파일 읽기 실패 ($n/3): $($fi.Name) · $($_.Exception.Message)"
      if ($n -ge 3) { Urine-Seen $fk; Ev "recv" "⚠ 요검사 파일을 못 읽었어요" "$($fi.Name) · 서버 PC 기록을 확인해 주세요" }
    }
  }
}

function Handle([string]$unit, [string]$id, [string]$tm = '') {
  $uk = UnitKey $unit
  # 같은 결과가 기록 파일·LIS 창 두 곳에서 잡혀도 한 번만 (AU10V 한 검체는 몇 분 걸려서 3분 안 같은 번호는 같은 결과)
  $rk = "$uk|$(NoKey $id)"; if (-not $script:RECENT) { $script:RECENT = @{} }
  if ($script:RECENT.ContainsKey($rk) -and ((Get-Date) - $script:RECENT[$rk]).TotalSeconds -lt 180) { return }
  $script:RECENT[$rk] = Get-Date
  if (-not $uk) { Log "알 수 없는 기계 $unit · ID $id"; $nm0 = PetName $id; Ev "done" "✅ 검사 완료 · $(if ($nm0) { "$nm0 " })#$id" "$unit 결과 도착"; return }
  # 오더를 못 받으면 아직 아무것도 안 적은 것이라 줄에 남겨 두고 다시 해요(Hq-Run)
  try { $ords = Fb 'Get' "rooms/$ROOM/orders" $null } catch { $script:RECENT.Remove($rk); $script:HAGAIN = $true; throw }
  $hit = 0; $now = NowMs
  if (-not $ords) { $ords = [pscustomobject]@{} }
  # 번호 비교: 숫자만 남기고 앞자리 0 무시 (기계에 0003420 / 3420 어느 쪽으로 넣어도 같은 환축)
  $nid = NoKey $id
  $open = @($ords.PSObject.Properties | Where-Object { $o = $_.Value; $o -and $o.parts.lab -and $o.parts.lab.s -ne 'done' -and -not ($o.t -and ($now - [int64]$o.t) -gt 86400000) })
  $cand = @($open | Where-Object { $nid -and (NoKey ("" + $_.Value.chart)) -eq $nid })
  # 번호 없이 보낸 오더: 그 번호의 환축 이름과 같은 이름의 오더가 딱 하나면 그 오더로 (번호도 채워 둠)
  if (-not $cand.Count) {
    $nm1 = PetName $id
    if ($nm1) {
      $byName = @($open | Where-Object { -not (NoKey ("" + $_.Value.chart)) -and ("" + $_.Value.pname).Trim() -eq $nm1.Trim() })
      if ($byName.Count -eq 1) { $cand = $byName; try { Fb 'Put' "rooms/$ROOM/orders/$($byName[0].Name)/chart" ('"' + $id + '"') | Out-Null; Log "ℹ 번호 없던 오더 '$nm1'에 #$id 연결" } catch {} }
    }
  }
  foreach ($p in $cand) {
    $k = $p.Name; $o = $p.Value
    $hit++
    if (-not $o.pname) { $o | Add-Member -NotePropertyName pname -NotePropertyValue ((PetName $id) + "") -Force }
    Fb 'Put' "rooms/$ROOM/orders/$k/recv/$uk" '{".sv":"timestamp"}' | Out-Null
    # 결과 횟수 세기 (ACTH pre·post 2회, LDDST 3회처럼 코르티솔이 여러 번 와야 끝나는 검사)
    $cnt = 1; if ($o.rcnt -and $o.rcnt.$uk) { $cnt = [int]$o.rcnt.$uk + 1 }
    Fb 'Put' "rooms/$ROOM/orders/$k/rcnt/$uk" "$cnt" | Out-Null
    $an = @($o.an | Where-Object { $_ })
    $got = @(); if ($o.recv) { $got = @($o.recv.PSObject.Properties.Name) }; $got += $uk
    $need = @{}; if ($o.need) { foreach ($q in $o.need.PSObject.Properties) { $need[$q.Name] = [int]$q.Value } }
    $cntOf = @{}; if ($o.rcnt) { foreach ($q in $o.rcnt.PSObject.Properties) { $cntOf[$q.Name] = [int]$q.Value } }; $cntOf[$uk] = $cnt
    $got = @($got | Where-Object { -not $need.ContainsKey($_) -or $cntOf[$_] -ge $need[$_] })
    $left = @($an | Where-Object { $got -notcontains $_ })
    if ($an.Count -gt 0 -and -not $o.man -and $left.Count -eq 0) {
      Fb 'Put' "rooms/$ROOM/orders/$k/parts/lab" '{"s":"done","by":"LIS 자동","auto":true,"t":{".sv":"timestamp"}}' | Out-Null
      Log "✅ $($o.pname) #$id · $uk 결과 도착 → 검사실 자동 완료"
      $tests = (@($o.tests) | Where-Object { $_ -notmatch '방사선|초음파' }) -join ', '
      Ev "done" "✅ 검사 완료 · $($o.pname) #$id" "$tests ($($UN[$uk]) 결과 도착 · 자동 완료)"
    } else {
      $why = if ($o.man) { '수기 항목 있음' } elseif ($need.ContainsKey($uk) -and $cnt -lt $need[$uk]) { "코르티솔 $cnt/$($need[$uk])회 도착" } elseif ($left.Count) { "남은 기계: $($left -join ', ')" } else { '기계 정보 없는 오더' }
      Log "📥 $($o.pname) #$id · $uk 결과 도착 표시 ($why)"
      Ev "recv" "📥 결과 도착 · $($o.pname) #$id" "$($UN[$uk]) 결과 도착 · $why"
    }
  }
  if (-not $hit) {
    $nm = PetName $id
    Log "$uk · ID $id ($nm) 결과 도착 · 맞는 진행 중 오더 없음"
    $who = if ($nm) { "$nm #$id" } else { "#$id" }
    Ev "done" "✅ 검사 완료 · $who" "$($UN[$uk]) 결과 도착 (케어 노트 오더 없음)"
    # 오더를 못 찾은 결과는 케어 노트 검사실 화면에 모아 두고, 한 번 눌러 오더에 붙일 수 있게
    try { Fb 'Post' "rooms/$ROOM/lis/un" (@{ t = @{ '.sv' = 'timestamp' }; uk = $uk; id = $id; nm = $(if ($nm) { $nm } else { '' }) }) | Out-Null } catch {}
  }
}

# ---------- 처리할 결과 줄 세우기 (1/2): 인터넷이 잠깐 끊긴 사이 온 결과도 안 잃어버리게. 예전엔 실패한 결과가 다시 안 왔음 ----------
#  줄은 파일(hq.txt)에도 적어 둬서 프로그램이 스스로 다시 켜져도 이어서 해요 · 2시간 지난 것은 버려요
$HQF = Join-Path $DIR 'hq.txt'; $script:HQ = New-Object System.Collections.ArrayList; $script:HAGAIN = $false; $script:QUIET = @{}
function Hq-Save { try { if ($script:HQ.Count -eq 0) { if (Test-Path $HQF) { Remove-Item $HQF -Force } } else { [IO.File]::WriteAllText($HQF, (@($script:HQ.ToArray() | ForEach-Object { "$($_.t)`t$($_.u)`t$($_.id)`t$($_.tm)" }) -join "`n"), (New-Object Text.UTF8Encoding($false))) } } catch {} }
function Hq-Load { try { if (Test-Path $HQF) { foreach ($l in ([IO.File]::ReadAllText($HQF, [Text.Encoding]::UTF8) -split "`r?`n")) { $a = $l -split "`t"; if ($a.Count -ge 4 -and $a[0] -match '^\d+$') { [void]$script:HQ.Add(@{ t = [int64]$a[0]; u = $a[1]; id = $a[2]; tm = $a[3] }) } } } } catch {} }
function Hq-Add([string]$u, [string]$id, [string]$tm) { [void]$script:HQ.Add(@{ t = [int64](NowMs); u = $u; id = $id; tm = $tm }); Hq-Save }
function Hq-Run {
  while ($script:HQ.Count -gt 0) {
    $e = $script:HQ[0]
    if ((NowMs) - $e.t -gt 7200000) { Log "⚠ 2시간 동안 못 보낸 결과 알림을 버려요 · $($e.u) #$($e.id)"; $script:HQ.RemoveAt(0); Hq-Save; continue }
    $script:HAGAIN = $false
    try { Handle $e.u $e.id $e.tm } catch { if (-not $script:HAGAIN) { $script:HQ.RemoveAt(0); Hq-Save }; throw }
    $script:HQ.RemoveAt(0); Hq-Save
  }
}
# 장비 원문에는 시각이 없어서, 예전엔 같은 아이·같은 기계의 재검이 프로그램을 다시 켤 때까지 무시됐음 → 20분 동안 조용했다가 다시 오면 새 결과로 봐요
function Is-New([string]$u, [string]$d, [string]$tm, [string]$id) {
  $k = "$u|$d|$tm|$id"
  if ($tm) { if ($seen.ContainsKey($k)) { return $false }; $seen[$k] = 1; return $true }
  $was = $script:QUIET[$k]; $script:QUIET[$k] = Get-Date
  return (-not $was -or ((Get-Date) - $was).TotalMinutes -ge 20)
}

Try-Update
$lastUp = Get-Date

# ================= 접수실 모드: 인투벳 접수 → 케어 노트 외래 자동 등록 / 수납 완료 → 자동 정리 =================
if ($Reception) {
  try { $Host.UI.RawUI.WindowTitle = 'SongpaBaro Reception' } catch {}
  function Find-GE {
    $c = New-Object Windows.Automation.PropertyCondition($AE::ControlTypeProperty, [Windows.Automation.ControlType]::Window)
    foreach ($w in $AE::RootElement.FindAll($TS::Children, $c)) { $n = $w.Current.Name; if ($n -match 'IntoVet' -and $n -notmatch 'LIS') { return $w } }
    return $null
  }
  function Parse-GE($names) {
    $L = New-Object System.Collections.Generic.List[string]
    foreach ($n in $names) { $t = $n.Trim(); if ($t -and ($L.Count -eq 0 -or $L[$L.Count - 1] -ne $t)) { $L.Add($t) } }
    $wi = -1; for ($i = 0; $i -lt $L.Count; $i++) { if ($L[$i] -match '^\d+(\.\d+)?\s*kg') { $wi = $i; break } }
    if ($wi -lt 0) { return $null }
    $r = [ordered]@{ bw = ([regex]::Match($L[$wi], '^\d+(\.\d+)?')).Value; no = ''; cust = ''; st = ''; birth = ''; sex = ''; breed = ''; sp = ''; name = '' }
    $si = -1
    for ($i = $wi + 1; $i -lt [Math]::Min($L.Count, $wi + 30); $i++) {
      $v = $L[$i]
      if ($v -match '^\d{2,7}$') { if (-not $r.no) { $r.no = $v } elseif (-not $r.cust) { $r.cust = $v }; continue }
      if ($r.cust -and -not $r.st -and $v -notmatch '\d' -and $v.Length -le 8) { $r.st = $v; continue }
      if (-not $r.birth -and $v -match '^\d{4}-\d{2}-\d{2}') { $r.birth = ($v -replace '\s+', ' '); continue }
      if (-not $r.sex -and $v -match 'Male|Female|수컷|암컷|중성') { $r.sex = $v; continue }
      if (-not $r.sp -and $v -match '^(Canine|Feline|Exotic|Avian|Rabbit|Other|Others|기타)$') { $r.sp = $v; $si = $i; continue }
      if (-not $r.breed -and $v -match '\(' -and $v -notmatch '^\d') { $r.breed = $v; continue }
    }
    if ($si -ge 0) {
      for ($i = $si + 1; $i -lt [Math]::Min($L.Count, $si + 12); $i++) {
        $v = $L[$i]
        if ($v -match '\d{2,4}-\d{3,4}-\d{3,4}' -or $v -match '^[\d\-\s]+$') { continue }          # 전화번호
        if ($v.Length -gt 12 -or $v -match '(시|구|동|로|길|읍|면)\s|\d+-\d+|아파트|빌라') { continue }   # 주소
        $r.name = $v; break
      }
    }
    if (-not $r.no) { return $null }
    return [pscustomobject]$r
  }
  # 트래픽 절약: 전체 목록은 필요할 때만(최소 15분 간격) 받고, 나머지는 환축 1마리만 확인
  $script:CI = @{}; $script:CT = [datetime]::MinValue; $script:DONE = @{}
  function Load-Idx([int]$minAge) {
    if (((Get-Date) - $script:CT).TotalMinutes -lt $minAge) { return }
    $script:CT = Get-Date; $m = @{}
    $ps = Fb 'Get' "rooms/$ROOM/care_patients" $null
    if ($ps) { foreach ($p in $ps.PSObject.Properties) { $v = $p.Value; $n = (("" + $v.chartNo) -replace '\D', ''); if ($v -and $n) { $m[$n] = $p.Name } } }
    $script:CI = $m
  }
  function Care-One($no) {
    if (-not $script:CI.ContainsKey($no)) { return $null }
    $x = Fb 'Get' "rooms/$ROOM/care_patients/$($script:CI[$no])" $null
    if (-not $x) { $script:CI.Remove($no); return $null }
    return $x
  }
  # 동물번호로 케어 노트 카드 1장만 찾기 (Firebase 규칙에 chartNo 색인이 있으면 목록 전체를 받지 않음 · 없으면 예전처럼 전체 목록)
  $script:NOIDX = $false
  function Find-Card($no, [int]$fullAge = 0) {
    if (-not $script:NOIDX) {
      try {
        $script:STEP = "GET 동물번호 $no 찾기"
        $u = "$DB/rooms/$ROOM/care_patients.json?orderBy=%22chartNo%22&equalTo=%22$no%22&auth=$(Get-Tok)"
        $q = Invoke-RestMethod -Method Get -Uri $u -TimeoutSec 20
        $hit = $null
        if ($q) { foreach ($pp in $q.PSObject.Properties) { if ($pp.Value -and $pp.Value.id) { $hit = $pp.Value; break } } }
        if ($hit) { $script:CI[$no] = $hit.id; return $hit }
        # 색인 검색에서 못 찾으면, 숫자로 저장된 번호일 수 있어 한 번 더
        $u2 = "$DB/rooms/$ROOM/care_patients.json?orderBy=%22chartNo%22&equalTo=$([int64]$no)&auth=$(Get-Tok)"
        try { $q2 = Invoke-RestMethod -Method Get -Uri $u2 -TimeoutSec 20; if ($q2) { foreach ($pp in $q2.PSObject.Properties) { if ($pp.Value -and $pp.Value.id) { $script:CI[$no] = $pp.Value.id; return $pp.Value } } } } catch {}
        $script:CI.Remove($no) | Out-Null
        return $null
      } catch {
        $why = ''; try { $sr = New-Object IO.StreamReader($_.Exception.Response.GetResponseStream()); $why = $sr.ReadToEnd() } catch {}
        if ($why -match 'Index not defined|indexOn') { $script:NOIDX = $true; Log "ℹ Firebase 규칙에 chartNo 색인이 없어 전체 목록으로 확인해요 (규칙에 색인을 넣으면 트래픽이 줄어요)" }
        else { throw }
      }
    }
    Load-Idx $fullAge
    $x = Care-One $no
    if (-not $x -and $fullAge -gt 2) { Load-Idx 2; $x = Care-One $no }
    return $x
  }
  # 인투링크 맞추기로 이름·번호만 들어온 카드: 차트를 열면 비어 있는 품종·성별·체중·생일·종을 채움 (있는 값은 안 건드림)
  function Fill-Missing($x, $g) {
    $pt = @{}
    if (-not $x.breed -and $g.breed) { $pt.breed = $g.breed }
    if (-not $x.sex -and $g.sex) { $pt.sex = $g.sex }
    if (-not $x.bw -and $g.bw) { $pt.bw = $g.bw }
    if (-not $x.birth -and $g.birth) { $pt.birth = $g.birth }
    # 고객번호(숫자만): 화면에는 안 보여 주고, 동물번호가 없는 입원/호텔 엑셀과 카드를 맞출 때만 씀 · 로그에도 번호는 안 적음 (12/29)
    if ($g.cust -and ("" + $x.cust) -ne ("" + $g.cust)) { $pt.cust = "$($g.cust)" }
    if ($x.spUnk -and $g.sp) { $pt.species = $(if ($g.sp -eq 'Feline') { 'cat' } else { 'dog' }); $pt.spUnk = $null }
    if ((("" + $x.name) -match '^#\d+$') -and $g.name) { $pt.name = $g.name }
    if ($pt.Count) { try { Fb 'Patch' "rooms/$ROOM/care_patients/$($x.id)" $pt | Out-Null; Log "✏ 빈 정보 채움 · #$($g.no) $($g.name) ($($pt.Keys -join ', '))" } catch { Log "빈 정보 채우기 실패: $(ErrTxt $_)" } }
  }
  function Recent($k) { $script:DONE.ContainsKey($k) -and ((Get-Date) - $script:DONE[$k]).TotalMinutes -lt 30 }
  function Opd-Register($g, $c = '외래') {
    $k = "$($g.no)|R"; if (Recent $k) { return }; $script:DONE[$k] = Get-Date
    # 등록 전엔 항상 새로 확인 (다른 PC·인투링크가 방금 등록했을 수 있음 → 중복 카드 방지)
    $ex = Find-Card $g.no 0
    if ($ex -and $ex.paid) { Fb 'Patch' "rooms/$ROOM/care_patients/$($ex.id)" (@{ paid = $null }) | Out-Null; $script:DONE.Remove("$($g.no)|O"); Log "🔁 다시 접수 · 수납 끝남 표시 지움 · #$($g.no)" }
    if ($ex) { Fill-Missing $ex $g; Log "이미 케어 노트에 있음 · #$($g.no) $($g.name)"; return }
    $id = "p-care-$(NowMs)"; $today = Get-Date -Format 'yyyy-MM-dd'
    $sp = if ($g.sp -eq 'Feline') { 'cat' } else { 'dog' }
    $info = (@($g.sex, $(if ($g.bw) { "$($g.bw)kg" }), $g.birth) | Where-Object { $_ }) -join ' · '
    $p = [ordered]@{ id = $id; name = $(if ($g.name) { $g.name } else { "#$($g.no)" }); room = ''; chartNo = $g.no; species = $sp; breed = $g.breed; owner = ''; dx = ''; category = $c; adm = $today; auto = 'intovet'; sex = $g.sex; bw = $g.bw; birth = $g.birth }
    if ($g.cust) { $p.cust = "$($g.cust)" }
    Fb 'Put' "rooms/$ROOM/care_patients/$id" $p | Out-Null
    $script:CI[$g.no] = $id; $script:DONE.Remove("$($g.no)|O")
    Log "✅ $c 등록 · #$($g.no) $($p.name) ($($g.breed), $info)"
  }
  # 인투벳 상태가 입원·호텔이면 케어 노트 구분을 자동으로 바꿈 (없으면 그 구분으로 등록)
  function Opd-Cat($g, $c) {
    $k = "$($g.no)|C$c"; if (Recent $k) { return }; $script:DONE[$k] = Get-Date
    $x = Find-Card $g.no 15
    if ($x) {
      Fill-Missing $x $g
      if ($x.category -ne $c) { Fb 'Patch' "rooms/$ROOM/care_patients/$($x.id)" (@{ category = $c; catBy = 'intovet'; catAt = @{ '.sv' = 'timestamp' }; paid = $null }) | Out-Null; Log "🏥 $c(으)로 바꿈 · #$($g.no) $($x.name)" }
      return
    }
    Opd-Register $g $c
  }
  function Opd-Out($g) {
    $k = "$($g.no)|O"; if (Recent $k) { return }; $script:DONE[$k] = Get-Date
    $x = Find-Card $g.no 15
    if (-not $x) { return }
    Fill-Missing $x $g
    if ($x.category -ne '외래') { Log "입원·호텔 환축이라 자동 정리 안 함 · #$($g.no)"; return }
    # 카드는 옮기지 않고 '수납 끝남' 표시만 (12/28: 호텔 중인데 카드가 외래로 남은 아이가 차트만 열어도 사라졌음) · 정리는 앱에서 사람이 눌러요
    # 직원이 [아직 진료 중]을 누른 카드는 3시간 동안 다시 묻지 않음
    $okd = $x.paid -and $x.paid.ok -and (((NowMs) - [int64]$x.paid.ok) -lt 10800000)
    if (-not $okd -and -not $x.paid.t) { Fb 'Patch' "rooms/$ROOM/care_patients/$($x.id)" (@{ paid = @{ st = "$($g.st)"; t = @{ '.sv' = 'timestamp' } } }) | Out-Null; Log "🧾 $($g.st) 표시 · 카드는 그대로 · #$($g.no) $($x.name)" }
    $script:DONE.Remove("$($g.no)|R")
  }
  # PC 부담 줄이기: 처음 한 번만 화면 전체를 훑고, 환축 정보가 있는 칸만 기억해 그 부분만 읽음
  $script:GEC = $null; $script:GECt = [datetime]::MinValue; $script:nextFull = [datetime]::MinValue
  function Read-GE($w) {
    if ($script:GEC -and ((Get-Date) - $script:GECt).TotalMinutes -lt 10) {
      try { $g = Parse-GE (Get-Names $script:GEC); if ($g) { return $g } } catch {}
      $script:GEC = $null
    }
    if ((Get-Date) -lt $script:nextFull) { return $null }   # 환축 정보가 안 보일 땐 전체 읽기를 15초에 한 번만
    $nm = New-Object System.Collections.Generic.List[string]; $kg = $null
    try { foreach ($e in $w.FindAll($TS::Descendants, [Windows.Automation.Condition]::TrueCondition)) { try { $n = $e.Current.Name; if ($n) { $nm.Add($n); if (-not $kg -and $n -match '^\s*\d+(\.\d+)?\s*kg') { $kg = $e } } } catch {} } } catch {}
    $g = Parse-GE $nm
    if (-not $g) { $script:nextFull = (Get-Date).AddSeconds(15) }
    if ($g -and $kg) {
      $wk = [Windows.Automation.TreeWalker]::RawViewWalker; $p = $kg
      for ($i = 0; $i -lt 8; $i++) {
        try { $p = $wk.GetParent($p) } catch { break }
        if (-not $p) { break }
        try { $g2 = Parse-GE (Get-Names $p); if ($g2 -and $g2.no -eq $g.no -and $g2.st -eq $g.st -and $g2.name -eq $g.name -and $g2.sex -eq $g.sex) { $script:GEC = $p; $script:GECt = Get-Date; break } } catch {}
      }
    }
    return $g
  }
  $last = ''
  $script:rHb = [datetime]::MinValue; $script:readMs = $null; $script:geSeen = $null; $script:nmAt = [datetime]::MinValue; $script:DNM = $NAME; $script:rHbFail = 0; $script:rHbW = [datetime]::MinValue; $script:geLast = $null; $script:nmLast = $null
  while ($true) {
    try {
      # 키보드·마우스를 쓰는 중이면(1초 안) 이번 차례는 쉬고 다음에 읽음 → 입력할 때 버벅임 없음
      $busy = $false; try { $busy = [SbW32]::IdleMs() -lt 1000 } catch {}
      $w = if ($busy) { $null } else { Find-GE }
      if ($w) {
        $script:geSeen = Get-Date
        $g = Read-GE $w
        if ($g) {
          $script:readMs = NowMs
          $evKey = "$($g.no)|$($g.st)"
          if ($evKey -ne $last) {
            $last = $evKey
            if ($Diag) { Log "[진단] 읽음 · 번호 $($g.no) / 이름 $($g.name) / 상태 $($g.st) / $($g.sp) $($g.breed) $($g.sex) $($g.bw)kg" }
            if ($g.st -match '수납\s*완료|진료\s*완료|귀가') { Opd-Out $g }
            elseif ($g.st -match '약\s*처방|전화\s*문의|수납\s*대기|면회') { if ($Diag) { Log "[진단] 외래 제외 항목($($g.st)) · #$($g.no) · 등록 안 함" } }
            elseif ($g.st -match '입원') { Opd-Cat $g '입원' }
            elseif ($g.st -match '호텔') { Opd-Cat $g '호텔' }
            elseif ($g.st -match '접수') { Opd-Register $g }
          }
        }
      }
      if (((Get-Date) - $lastUp).TotalMinutes -ge 60) { $lastUp = Get-Date; Try-Update }
      # 상태 신호: 5분마다 또는 인투벳 창 상태가 바뀔 때만 씀 (쓰기는 켜져 있는 모든 기기로 퍼져서 트래픽 절약)
      # 케어 노트에서 보낸 요청(창 띄우기·다시 시작)은 1분마다 확인 (읽기만이라 다른 기기로 퍼지지 않음)
      if (((Get-Date) - $script:rHb).TotalSeconds -ge 60) {
        $script:rHb = Get-Date
        $geNow = $(if ($script:geSeen -and ((Get-Date) - $script:geSeen).TotalMinutes -lt 5) { 'ok' } else { 'noge' })
        if (((Get-Date) - $script:nmAt).TotalMinutes -ge 30) { $script:nmAt = Get-Date; try { $n2 = "$(Fb 'Get' "devices/$uid/name" $null)".Trim(); if ($n2 -and $n2 -ne 'null') { $script:DNM = $n2 } } catch {} }
        $script:rHbFail++
        if (((Get-Date) - $script:rHbW).TotalMinutes -ge 5 -or $geNow -ne $script:geLast -or $script:DNM -ne $script:nmLast) {
          $hb = [ordered]@{ hb = @{ '.sv' = 'timestamp' }; pc = "$env:COMPUTERNAME"; ge = $geNow }
          if ($script:readMs) { $hb.read = $script:readMs }
          if ($script:DNM) { $hb.nm = $script:DNM }
          Fb 'Patch' "rooms/$ROOM/rcp/$code" $hb | Out-Null
          $script:rHbW = Get-Date; $script:geLast = $geNow; $script:nmLast = $script:DNM
        }
        # 케어 노트 ⚙ 설정에서 보낸 요청: 창 띄우기 / 다시 시작
        $cm = Fb 'Get' "rooms/$ROOM/rcp/$code/cmd" $null
        $script:rHbFail = 0
        if ($cm -and $cm.c) {
          Fb 'Delete' "rooms/$ROOM/rcp/$code/cmd" $null | Out-Null
          if ($cm.c -eq 'show') { Log "🪟 케어 노트에서 창 띄우기 요청 ($($cm.by))"; Open-View }
          elseif ($cm.c -eq 'restart') { Log "↻ 케어 노트에서 다시 시작 요청 ($($cm.by))"; Restart-Self }
        }
      }
    } catch {
      Log "오류: $(ErrTxt $_)"; $script:GEC = $null
      # 상태 신호가 3번(약 3분) 연속 실패하면 스스로 다시 시작 (로그인 갱신이 꼬였을 때 다시 시작하면 풀림) · 10분에 한 번까지
      if ($script:rHbFail -ge 3) {
        $rf = Join-Path $DIR 'restart-r.txt'; $lastR = [datetime]::MinValue
        try { if (Test-Path $rf) { $lastR = [datetime](Get-Content $rf -Raw).Trim() } } catch {}
        if (((Get-Date) - $lastR).TotalMinutes -ge 10) { try { Set-Content -Path $rf -Value (Get-Date -Format 'o') } catch {}; Log "↻ 연결이 계속 실패해서 다시 시작합니다"; Restart-Self }
      }
      Start-Sleep -Seconds 7
    }
    if ($script:GEC) { Start-Sleep -Milliseconds 1500 } else { Start-Sleep -Seconds 4 }
  }
}
if ($script:startToast) { Toast "송파바로 LIS 연동 시작" "검사 결과가 들어오면 이 자리에 알림이 떠요" }
$script:lastScan = [datetime]::MinValue; $script:dumped = $false
Tail-Logs -init | Out-Null
Hq-Load; if ($script:HQ.Count) { Log "📥 다시 켜기 전에 못 보낸 결과 $($script:HQ.Count)건을 이어서 보내요" }
$script:lastUia = [datetime]::MinValue
$seen = @{}; $first = $true; $lastHb = [datetime]::MinValue; $st = 'nolis'; $lastTxt = ''
while ($true) {
  try {
    $script:STEP = $null
    # 1순위: LIS 기록 파일
    try { Lab-Tick } catch {}
    try { Urine-Scan } catch { Log "🧫 요검사 확인 실패: $($_.Exception.Message)" }
    foreach ($r in (Tail-Logs)) { if (Is-New $r.u $r.d $r.tm $r.id) { Hq-Add $r.u $r.id $r.tm } }
    $hqe = $null; try { Hq-Run } catch { $hqe = $_ }   # 못 보냈어도 LIS 창은 계속 봐서, 끊긴 동안 지나가는 글자도 줄에 세움
    if (((Get-Date) - $script:lastUia).TotalSeconds -ge 8) {
    $script:lastUia = Get-Date
    $w = Find-Lis
    if (-not $w) { $st = 'nolis'; $script:SE = $null }
    else {
      $st = 'ok'
      $txt = Read-Status $w
      $chg = $txt -ne $lastTxt
      if ($Diag -and $chg) { Log "[진단] 읽은 글자: $txt" }
      $lastTxt = $txt
      foreach ($m in [regex]::Matches($txt, $RX)) {
        $evKey = "$($m.Groups['u'].Value)|$($m.Groups['d'].Value)|$($m.Groups['tm'].Value)|$($m.Groups['id'].Value)"
        if ($seen.ContainsKey($evKey)) { continue }
        $seen[$evKey] = 1
        if ($first) { continue }   # 시작 전에 이미 떠 있던 줄은 처리하지 않음
        Hq-Add $m.Groups['u'].Value $m.Groups['id'].Value $m.Groups['tm'].Value
      }
      # 상태줄에 번호가 안 나오는 경우: 목록에서 기계·시간·ID 줄을 찾아 처리
      if (-not ([regex]::IsMatch($txt, $RX)) -and ($chg -or $first -or ((Get-Date) - $script:lastScan).TotalSeconds -ge 15)) {
        $script:lastScan = Get-Date
        $names = Get-Names $w
        if ($Diag -and -not $script:dumped) { $script:dumped = $true; Dump-Lis $w $names }
        $today = Get-Date -Format 'yyyy-MM-dd'
        foreach ($r in (Get-Rows $names)) {
          if ($r.d -and $r.d -ne $today) { continue }
          $evKey = "$($r.u)|$($r.d)|$($r.tm)|$($r.id)"
          if ($seen.ContainsKey($evKey)) { continue }
          $seen[$evKey] = 1
          if ($first) { continue }
          Hq-Add $r.u $r.id $r.tm
        }
      }
      $first = $false
    }
    if (-not $hqe) { Hq-Run }
    }
    if ($hqe) { throw $hqe }
    if (((Get-Date) - $lastUp).TotalMinutes -ge 60) { $lastUp = Get-Date; Try-Update }
    if (((Get-Date) - $script:lastBk).TotalMinutes -ge 5) { $script:lastBk = Get-Date; Try-Backup }
    if (((Get-Date) - $lastHb).TotalSeconds -ge 60) {
      Fb 'Patch' "rooms/$ROOM/lis" (@{ hb = @{ '.sv' = 'timestamp' }; st = $st; dev = $code }) | Out-Null
      $lastHb = Get-Date
    }
    On-Ok
  } catch {
    On-Fail $_
    Start-Sleep -Seconds 7
  }
  Start-Sleep -Milliseconds 1500
}
