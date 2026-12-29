# 송파바로 · 인투벳 엑셀 자동 저장 시험 (12/29 코드맨 요청)
# 사람이 마우스로 가르쳐 준 "엑셀" 단추를 한 번만 누르고, 저장 창에 파일 이름을 넣어 저장해 봄. 되는지 보는 시험이라 케어 노트·인터넷으로 아무것도 안 보냄
#  · 누르는 것은 딱 둘: 가르쳐 준 단추, 저장 창의 [저장]. 예상과 다른 창이 뜨면 아무것도 안 누르고 멈춤
#  · 사람이 마우스나 키보드를 건드리면 바로 멈춤
#  · 결과 글(결과.txt)에는 창 제목·칸 글자를 그대로 적지 않음(환자·보호자 이름이 있을 수 있어서 아는 말만)
param([switch]$Lib)
$ErrorActionPreference = 'Stop'
$VER = '2026-12-29-a'
$CS = @"
using System; using System.Collections.Generic; using System.Runtime.InteropServices; using System.Text;
public static class SbXt {
  public delegate bool EP(IntPtr h, IntPtr l);
  [StructLayout(LayoutKind.Sequential)] public struct PT { public int X, Y; }
  [StructLayout(LayoutKind.Sequential)] struct LII { public uint cb; public uint t; }
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool GetCursorPos(out PT p);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] static extern IntPtr WindowFromPoint(PT p);
  [DllImport("user32.dll")] static extern IntPtr GetAncestor(IntPtr h, uint f);
  [DllImport("user32.dll")] static extern bool EnumWindows(EP p, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr h, EP p, IntPtr l);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsWindow(IntPtr h);
  [DllImport("user32.dll")] static extern int GetDlgCtrlID(IntPtr h);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode, EntryPoint="SendMessageTimeoutW")] static extern IntPtr SendStr(IntPtr h, uint m, IntPtr w, string l, uint f, uint ms, out IntPtr r);
  [DllImport("user32.dll", CharSet=CharSet.Unicode, EntryPoint="SendMessageTimeoutW")] static extern IntPtr SendBuf(IntPtr h, uint m, IntPtr w, StringBuilder l, uint f, uint ms, out IntPtr r);
  [DllImport("user32.dll")] static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] static extern bool GetLastInputInfo(ref LII p);
  [DllImport("user32.dll")] static extern void mouse_event(uint f, uint x, uint y, uint d, UIntPtr e);
  [DllImport("kernel32.dll")] static extern IntPtr GetConsoleWindow();
  [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h, int c);
  public static uint LastIn() { LII x = new LII(); x.cb = (uint)Marshal.SizeOf(x); GetLastInputInfo(ref x); return x.t; }
  public static uint IdleMs() { return unchecked((uint)Environment.TickCount - LastIn()); }
  public static IntPtr RootAt(int x, int y) { PT p; p.X = x; p.Y = y; return GetAncestor(WindowFromPoint(p), 2); }
  public static string Title(IntPtr h) { StringBuilder s = new StringBuilder(512); GetWindowText(h, s, 512); return s.ToString(); }
  public static string Cls(IntPtr h) { StringBuilder s = new StringBuilder(256); GetClassName(h, s, 256); return s.ToString(); }
  public static uint Pid(IntPtr h) { uint p; GetWindowThreadProcessId(h, out p); return p; }
  public static int Id(IntPtr h) { return GetDlgCtrlID(h); }
  public static List<IntPtr> Tops() { List<IntPtr> L = new List<IntPtr>(); EnumWindows(delegate(IntPtr h, IntPtr l) { if (IsWindowVisible(h)) L.Add(h); return true; }, IntPtr.Zero); return L; }
  public static List<IntPtr> Kids(IntPtr w) { List<IntPtr> L = new List<IntPtr>(); EnumChildWindows(w, delegate(IntPtr h, IntPtr l) { if (IsWindowVisible(h)) L.Add(h); return true; }, IntPtr.Zero); return L; }
  public static bool SetText(IntPtr h, string t) { IntPtr r; return SendStr(h, 0x000C, IntPtr.Zero, t, 2, 5000, out r) != IntPtr.Zero; }
  public static string GetText(IntPtr h) { IntPtr r; StringBuilder s = new StringBuilder(1024); SendBuf(h, 0x000D, new IntPtr(1024), s, 2, 5000, out r); return s.ToString(); }
  public static bool Press(IntPtr h) { return PostMessage(h, 0x00F5, IntPtr.Zero, IntPtr.Zero); }
  public static void Click() { mouse_event(2, 0, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(40); mouse_event(4, 0, 0, 0, UIntPtr.Zero); }
  public static void Con(bool show) { IntPtr c = GetConsoleWindow(); if (c != IntPtr.Zero) ShowWindow(c, show ? 9 : 6); }
}
"@

# ---------- 판단하는 부분 (화면을 안 건드림) ----------
$script:L = New-Object 'System.Collections.Generic.List[string]'
function Say([string]$t) { $script:L.Add($t); Write-Host $t }
# 창 제목: 아는 말만 남기고 나머지는 가림
function Mask-Title([string]$t) {
  $m = @([regex]::Matches($t, '(?i)다른 이름으로 저장|저장|엑셀|excel|intovet|인투벳|확인|알림|오류|경고|완료|열기|내보내기|인쇄') | ForEach-Object { $_.Value } | Select-Object -Unique)
  if ($m.Count) { return ($m -join ' ') + ' …' }
  if ($t) { return '(가린 제목)' }
  return '(제목 없음)'
}
# 마우스 아래 것: 단추·메뉴 종류일 때만 이름을 적음(표의 칸이면 환자 이름일 수 있음)
function Mask-El([string]$type, [string]$name) {
  if ($type -match '^(Button|SplitButton|MenuItem|Hyperlink|TabItem)$') { $n = $name -replace '\d{3,}', '#'; if ($n.Length -gt 30) { $n = $n.Substring(0, 30) }; return $n }
  if ($name -match '(?i)엑셀|excel') { return '엑셀 …' }
  if ($name) { return '(가린 글자)' }
  return ''
}
# 눌러도 되는지: ok=이름에 엑셀 · ask=이름을 몰라 사람에게 한 번 더 · no=안 누름
function Judge([string]$type, [string]$name) {
  if ($name -match '(?i)삭제|퇴원|수납|결제|등록|취소|전송|발송|초기화|닫기|종료|delete|remove|close') { return 'no' }
  if ($name -match '(?i)엑셀|excel|\bxlsx?\b') { return 'ok' }
  if ($type -match '^(DataItem|ListItem|Edit|Document|Header|HeaderItem|TreeItem|CheckBox|RadioButton|TabItem)$') { return 'no' }
  return 'ask'
}
function File-Kind([string]$f) {
  $b = New-Object byte[] 8; $s = [IO.File]::Open($f, 'Open', 'Read', 'ReadWrite'); try { [void]$s.Read($b, 0, 8) } finally { $s.Close() }
  if ($b[0] -eq 0x50 -and $b[1] -eq 0x4B) { return 'xlsx' }
  if ($b[0] -eq 0xD0 -and $b[1] -eq 0xCF) { return 'xls' }
  return 'other'
}
# 입원/호텔 명단인지: 칸 제목이 있는지만 봄(내용은 안 적음)
function Is-Roster([string]$f) {
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  $z = [IO.Compression.ZipFile]::OpenRead($f); $a = $false; $c = $false
  try { foreach ($e in $z.Entries) { if ($e.FullName -notmatch '(?i)sharedStrings\.xml$|worksheets/[^/]+\.xml$' -or $e.Length -gt 30MB) { continue }
      $r = New-Object IO.StreamReader($e.Open(), [Text.Encoding]::UTF8); try { $t = $r.ReadToEnd() } finally { $r.Close() }
      if ($t -match '고객번호') { $a = $true }; if ($t -match '퇴원예정일') { $c = $true } } } finally { $z.Dispose() }
  return ($a -and $c)
}

# ---------- 화면을 건드리는 부분 ----------
function Nap([int]$ms) { Start-Sleep -Milliseconds $ms }
function Mark { Nap 80; $script:mk = [SbXt]::LastIn() }
function Moved { return ([SbXt]::LastIn() -ne $script:mk) }
function Get-Tops { return ,@([SbXt]::Tops()) }
function Win-Info($h) { return [pscustomobject]@{ h = $h; cls = [SbXt]::Cls($h); title = [SbXt]::Title($h); procId = [SbXt]::Pid($h) } }
function Get-Kids($h) { return ,@([SbXt]::Kids($h) | ForEach-Object { [pscustomobject]@{ h = $_; cls = [SbXt]::Cls($_); id = [SbXt]::Id($_); text = [SbXt]::Title($_) } }) }
function Look([int]$x, [int]$y) {
  $r = [pscustomobject]@{ x = $x; y = $y; root = [IntPtr]::Zero; procId = 0; type = ''; name = '' }
  $r.root = [SbXt]::RootAt($x, $y); $r.procId = [SbXt]::Pid($r.root)
  try { $e = [Windows.Automation.AutomationElement]::FromPoint((New-Object Windows.Point($x, $y))); $r.type = $e.Current.ControlType.ProgrammaticName -replace '^ControlType\.', ''; $r.name = "$($e.Current.Name)" } catch {}
  return $r
}
function Click-At([int]$x, [int]$y) { [void][SbXt]::SetCursorPos($x, $y); Nap 120; $p = New-Object SbXt+PT; [void][SbXt]::GetCursorPos([ref]$p); if ($p.X -ne $x -or $p.Y -ne $y) { return $false }; [SbXt]::Click(); return $true }
function Set-Name($h, [string]$t) { return ([SbXt]::SetText($h, $t) -and [SbXt]::GetText($h) -eq $t) }
function Press-Btn($h) { return [SbXt]::Press($h) }
function Find-File([string]$dir, [string]$base) { return Get-ChildItem -LiteralPath $dir -File | Where-Object { $_.Name.StartsWith($base) } | Select-Object -First 1 }
function Can-Open([string]$f) { try { $s = [IO.File]::Open($f, 'Open', 'Read', 'None'); $s.Close(); return $true } catch { return $false } }

# 인투벳 창이거나, 인투벳과 같은 프로그램의 창인지
function Is-Into($root, $procId) {
  if ((Win-Info $root).title -match '(?i)intovet' -and (Win-Info $root).title -notmatch '(?i)intovet_lis|케어 노트|chrome|edge') { return $true }
  foreach ($h in (Get-Tops)) { $w = Win-Info $h; if ($w.procId -eq $procId -and $w.title -match '(?i)^\s*intovet(?!_lis)') { return $true } }
  return $false
}
# 저장 창이면 { 파일 이름 칸, 저장 단추 }, 아니면 $null
function Save-Parts($w, $procId) {
  if ($w.cls -ne '#32770' -or $w.procId -ne $procId) { return $null }
  $k = Get-Kids $w.h
  $ed = @($k | Where-Object { $_.cls -eq 'Edit' -and ($_.id -eq 1001 -or $_.id -eq 1148) })
  $ok = @($k | Where-Object { $_.cls -eq 'Button' -and $_.id -eq 1 -and $_.text -match '(?i)저장|save' })
  if ($ed.Count -ne 1 -or $ok.Count -ne 1) { return $null }
  return [pscustomobject]@{ ed = $ed[0].h; ok = $ok[0].h }
}
# 한 번 해 보기. 돌려주는 값: ok · human · other(다른 창) · nodlg · name · nofile · moved(단추가 달라짐)
function Try-Save($t, [string]$dir, [string]$base, [int]$waitDlg = 20, [int]$waitFile = 90) {
  $script:got = $null
  if (Moved) { return 'human' }
  $n = Look $t.x $t.y
  if ($n.root -ne $t.root -or $n.type -ne $t.type -or $n.name -ne $t.name) { return 'moved' }
  $before = @{}; foreach ($h in (Get-Tops)) { $before["$h"] = 1 }
  if (Moved) { return 'human' }
  if (-not (Click-At $t.x $t.y)) { return 'human' }
  Mark; Say '  1) 엑셀 단추를 눌렀어요'
  $part = $null; $seen = @{}
  for ($i = 0; $i -lt $waitDlg * 4 -and -not $part; $i++) {
    Nap 250; if (Moved) { return 'human' }
    foreach ($h in (Get-Tops)) {
      if ($before["$h"]) { continue }
      $w = Win-Info $h; $part = Save-Parts $w $t.procId; if ($part) { break }
      if (-not $seen["$h"]) { $seen["$h"] = 1; Say "  · 새 창: $(Mask-Title $w.title) / 종류 $($w.cls) / 인투벳 창 $(if ($w.procId -eq $t.procId) { '맞음' } else { '아님' })" }
    }
  }
  if (-not $part) { if ($seen.Count) { return 'other' }; return 'nodlg' }
  Say '  2) 저장 창이 떴어요'; Nap 400
  if (Moved) { return 'human' }
  if (-not (Set-Name $part.ed (Join-Path $dir $base))) { return 'name' }
  Say '  3) 파일 이름을 넣었어요'; Nap 300
  if (Moved) { return 'human' }
  [void](Press-Btn $part.ok); Say '  4) [저장]을 눌렀어요'
  $sz = -1; $same = 0
  for ($i = 0; $i -lt $waitFile * 2; $i++) {
    Nap 500; $f = Find-File $dir $base; if (-not $f) { continue }
    if ($f.Length -gt 0 -and $f.Length -eq $sz) { $same++ } else { $same = 0 }; $sz = $f.Length
    if ($same -ge 4 -and (Can-Open $f.FullName)) { $script:got = $f.FullName; return 'ok' }
  }
  return 'nofile'
}
$MSG = @{
  human = '✋ 사람이 마우스나 키보드를 써서 바로 멈췄어요. (멈춤 기능은 잘 되는 거예요)'
  moved = '⚠ 가르쳐 준 자리에 다른 것이 있어서 누르지 않았어요. 인투벳 화면을 그대로 두고 다시 해 주세요.'
  other = '⚠ 저장 창이 아닌 다른 창이 떠서 아무것도 더 누르지 않았어요. 위의 "새 창" 줄이 다음에 고칠 단서예요.'
  nodlg = '⚠ 단추를 눌렀는데 저장 창이 안 떴어요. 메뉴가 뜨거나, 바로 저장되는 방식일 수 있어요.'
  name = '⚠ 저장 창에 파일 이름을 넣지 못했어요. 인투벳이 관리자 권한으로 켜져 있으면 그럴 수 있어요.'
  nofile = '⚠ [저장]은 눌렀는데 다 저장된 파일을 못 찾았어요. 엑셀이 저절로 열렸다면 그것도 알려 주세요.'
}
if ($Lib) { return }

# ---------- 시험 순서 ----------
$dir = Join-Path ([Environment]::GetFolderPath('Desktop')) '인투벳 엑셀 시험'
try {
  Add-Type -TypeDefinition $CS
  [void][SbXt]::SetProcessDPIAware()
  Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, WindowsBase
  if (-not (Test-Path -LiteralPath $dir)) { [void](New-Item -ItemType Directory -Path $dir) }
  Say "인투벳 엑셀 자동 저장 시험 · $VER"
  Write-Host ''
  Write-Host ' 케어 노트나 인터넷으로 아무것도 보내지 않아요.'
  Write-Host ' 1. 인투벳에서 쓰던 차트를 저장하고 [입원/호텔] 목록을 열어 주세요.'
  Write-Host ' 2. Enter 를 누르면 이 창이 내려가요. 10초 안에 마우스를 [엑셀] 단추 위에 올려 두세요. 누르지는 마세요.'
  [void](Read-Host ' 준비되면 Enter')
  [SbXt]::Con($false); for ($i = 0; $i -lt 10; $i++) { try { [Console]::Beep($(if ($i -eq 9) { 1200 } else { 700 }), 90) } catch {}; Nap 910 }
  $p = New-Object SbXt+PT; [void][SbXt]::GetCursorPos([ref]$p); $t = Look $p.X $p.Y; [SbXt]::Con($true)
  $j = Judge $t.type $t.name; $nm = Mask-El $t.type $t.name
  Say "찾은 것: 종류 [$($t.type)] 이름 [$nm]"
  if (-not (Is-Into $t.root $t.procId)) { Say '⚠ 인투벳 창이 아니에요. 누르지 않았어요. 다시 실행해 주세요.' }
  elseif ($j -eq 'no') { Say '⚠ 엑셀 단추가 아닌 것 같아서 누르지 않았어요. 다시 실행해 주세요.' }
  else {
    if ($j -eq 'ask') { Write-Host ' 단추 이름을 읽지 못했어요. 마우스를 정말 [엑셀] 단추 위에 두셨나요?' }
    $a = Read-Host ' 프로그램이 이 단추를 한 번 눌러 볼까요? 누르려면 Y 를 치고 Enter'
    if ($a -notmatch '^\s*[Yyㅛ]') { Say '누르지 않고 끝냈어요.' }
    else {
      Write-Host ' 이제 마우스와 키보드에서 손을 떼 주세요. 5초 뒤 시작해요. 움직이면 바로 멈춰요.'
      Nap 2000; [SbXt]::Con($false); Nap 3000
      for ($i = 0; $i -lt 40 -and [SbXt]::IdleMs() -lt 2500; $i++) { Nap 250 }
      if ([SbXt]::IdleMs() -lt 2500) { $r = 'human' } else { Mark; $r = Try-Save $t $dir ('sbtest_' + (Get-Date -Format 'yyyyMMdd_HHmmss')) }
      Nap 500; [SbXt]::Con($true)
      if ($r -ne 'ok') { Say $MSG[$r]; if ($r -ne 'moved') { Say '   인투벳에 저장 창이 남아 있으면 [취소]로 닫아 주세요.' } }
      else {
        $k = File-Kind $script:got; Say "✅ 자동 저장이 됐어요 · $([Math]::Ceiling((Get-Item -LiteralPath $script:got).Length / 1KB)) KB · 파일 종류 $k"
        if ($k -eq 'xlsx') { $ro = $false; try { $ro = Is-Roster $script:got } catch {}; Say $(if ($ro) { '✅ 입원/호텔 명단이 맞아요. 케어 노트가 읽을 수 있는 모양이에요.' } else { '⚠ 엑셀은 맞는데 입원/호텔 명단의 칸 제목이 없어요.' }) }
        else { Say '⚠ 케어 노트가 아직 못 읽는 종류예요. 이 줄을 알려 주시면 읽게 고칠게요.' }
        Write-Host ''; Write-Host ' 시험 파일에는 환자 명단이 들어 있어요. 케어 노트에 넣어 보려면 남겨 두고, 다 쓰면 꼭 지워 주세요.'
        $a = Read-Host ' 지금 지우려면 D 를 치고 Enter, 남기려면 그냥 Enter'
        if ($a -match '^\s*[Ddㅇ]') { Remove-Item -LiteralPath $script:got; Say '시험 파일을 지웠어요.' } else { Say '시험 파일을 바탕 화면 [인투벳 엑셀 시험] 폴더에 남겼어요.' }
      }
    }
  }
} catch { try { [SbXt]::Con($true) } catch {}; Say "⚠ 시험이 멈췄어요: $($_.Exception.Message)" }
try { [IO.File]::WriteAllLines((Join-Path $dir '결과.txt'), $script:L, (New-Object Text.UTF8Encoding($true))) } catch {}
Write-Host ''; Write-Host ' 이 창을 사진으로 찍어 보내 주세요. 환자 이름은 안 나와요.'
[void](Read-Host ' 끝내려면 Enter')
