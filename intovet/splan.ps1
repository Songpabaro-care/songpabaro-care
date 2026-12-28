# 송파바로 · 📋 인투벳 Plan → 검사 의뢰 (케어 노트 버튼 sbplan:// 로 실행)
# 인투벳 Plan 표를 화면 캡처 → 윈도우 OCR(이 PC 안에서만) → 글자 줄을 클립보드로 케어 노트에 넘김 → 케어 노트 창을 앞으로
# 읽기만 함: 인투벳에 아무것도 입력하지 않음 · 그림은 저장하지 않음
# 🧾 차트 버튼(클립보드 SBMODE:id…): 차트 번호·이름만 읽음 · 뒤에 붙는 말: +u 로그인한 사람(창 맨 아래 줄 글자)도 · +ocr 그 줄은 글자 인식으로 · +copy 케어 노트가 복사까지 마치면 인투벳을 앞으로
$ErrorActionPreference = 'Stop'
$D = Split-Path -Parent $MyInvocation.MyCommand.Path
$res = @{ v = 3; t = [DateTimeOffset]::Now.ToUnixTimeMilliseconds(); rows = @(); pet = ''; nums = @(); err = '' }
$idm = $false; $opt = ''
try { $pv = Get-Clipboard -Raw -ErrorAction SilentlyContinue; if ($pv -and $pv.StartsWith('SBMODE:id')) { $idm = $true; $opt = $pv.Substring(9) } elseif ($pv -and $pv.Length -lt 5000 -and -not $pv.StartsWith('SBPLAN:')) { $res.prev = $pv } } catch {}
# 창을 앞으로 (이미 맨 앞이면 그대로 · Alt 를 눌렀다 떼면 윈도우가 다른 프로그램에 자리를 내줌)
function Show-Win([IntPtr]$w) {
  if ($w -eq [IntPtr]::Zero) { return }
  if ([SbPl]::IsIconic($w)) { [void][SbPl]::ShowWindow($w, 9) }
  if ([SbPl]::GetForegroundWindow() -eq $w) { return }
  [SbPl]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero); [SbPl]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero); [void][SbPl]::SetForegroundWindow($w)
}
# 작은 채팅창(항상 위)이 있으면 그 창, 없으면 케어 노트 큰 창 · 작은 창만 앞에 와도 케어 노트가 결과를 읽을 수 있어서, 인투벳을 가리는 큰 창은 마지막에만
function Show-Care([bool]$small) {
  $c = [IntPtr]::Zero; if ($small) { try { $c = [SbPl]::Pip() } catch {} }
  if ($c -eq [IntPtr]::Zero) { $c = [SbPl]::Find('케어 노트', 'Picture'); $script:bigUp = $true }
  Show-Win $c
}
# 🔔 인투벳 위에 잠깐 뜨는 알림 (12/28 코드맨 요청): 초점을 안 뺏어서 떠 있는 동안에도 바로 Ctrl+V · 누르면 닫힘 · 잘못돼도 복사는 그대로 되게 모두 try 안에서
function Show-Note([string]$t, [string]$d, [bool]$good) {
  try {
    if (-not ('SbNote' -as [type])) { Add-Type -AssemblyName System.Windows.Forms; Add-Type -ReferencedAssemblies System.Windows.Forms, System.Drawing -TypeDefinition $NOTE }
    $a = @(0, 0, 0, 0); if ($wr -and -not [SbPl]::IsIconic($h)) { $a = $wr }
    [SbNote]::Pop($t, $d, $good, $a[0], $a[1], $a[2], $a[3])
  } catch {}
}
$NOTE = @'
using System; using System.Drawing; using System.Windows.Forms; using System.Runtime.InteropServices;
public class SbNote : Form {
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr FindWindow(string c, string t);
  [DllImport("user32.dll")] static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int cx, int cy, uint f);
  string a, b; bool ok; Font f1 = new Font("Malgun Gothic", 14f, FontStyle.Bold), f2 = new Font("Malgun Gothic", 11f); int pad, bar, h1;
  const TextFormatFlags TF = TextFormatFlags.NoPrefix | TextFormatFlags.WordBreak;
  protected override bool ShowWithoutActivation { get { return true; } }
  // 초점을 안 받음(NOACTIVATE) · 항상 위 · 작업표시줄에 안 나옴
  protected override CreateParams CreateParams { get { CreateParams p = base.CreateParams; p.ExStyle |= 0x08000000 | 0x8 | 0x80; return p; } }
  protected override void WndProc(ref Message m) { if (m.Msg == 0x21) { m.Result = (IntPtr)3; return; } base.WndProc(ref m); }
  public static void Pop(string t, string d, bool good, int l, int top, int r, int bot) {
    for (int i = 0; i < 5; i++) { IntPtr o = FindWindow(null, "SBNOTE"); if (o == IntPtr.Zero) break; PostMessage(o, 0x10, IntPtr.Zero, IntPtr.Zero); System.Threading.Thread.Sleep(40); }
    Rectangle w = r - l > 200 ? Rectangle.Intersect(new Rectangle(l, top, r - l, bot - top), Screen.FromRectangle(new Rectangle(l, top, r - l, bot - top)).WorkingArea) : Screen.PrimaryScreen.WorkingArea;
    Application.Run(new SbNote(t, d, good, w));
  }
  SbNote(string t, string d, bool good, Rectangle w) {
    a = (good ? "\u2714  " : "\u26A0  ") + t; b = d ?? ""; ok = good; Text = "SBNOTE"; FormBorderStyle = FormBorderStyle.None; ShowInTaskbar = false; StartPosition = FormStartPosition.Manual; AutoScaleMode = AutoScaleMode.None; DoubleBuffered = true;
    BackColor = ok ? Color.FromArgb(12, 74, 58) : Color.FromArgb(122, 62, 0); ForeColor = Color.White;
    pad = f2.Height; bar = Math.Max(6, pad / 3); int mw = Math.Max(200, Math.Min(w.Width - pad * 4, f2.Height * 30));
    Size s1 = TextRenderer.MeasureText(a, f1, new Size(mw, 0), TF), s2 = b == "" ? Size.Empty : TextRenderer.MeasureText(b, f2, new Size(mw, 0), TF); h1 = s1.Height;
    Size = new Size(Math.Max(s1.Width, s2.Width) + pad * 2 + bar, h1 + s2.Height + pad + (b == "" ? 0 : 4));
    Location = new Point(w.Left + (w.Width - Width) / 2, w.Top + w.Height / 8);
    Click += delegate { Close(); };
    Timer tm = new Timer(); tm.Interval = ok ? 2800 : 7000; tm.Tick += delegate { tm.Stop(); Close(); }; tm.Start();
  }
  protected override void OnShown(EventArgs e) { base.OnShown(e); SetWindowPos(Handle, new IntPtr(-1), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010 | 0x0040); }
  protected override void OnPaint(PaintEventArgs e) {
    using (SolidBrush br = new SolidBrush(ok ? Color.FromArgb(61, 220, 151) : Color.FromArgb(255, 179, 71))) e.Graphics.FillRectangle(br, 0, 0, bar, Height);
    int x = bar + pad, y = pad / 2, cw = Width - x;
    TextRenderer.DrawText(e.Graphics, a, f1, new Rectangle(x, y, cw, h1), Color.White, TF);
    if (b != "") TextRenderer.DrawText(e.Graphics, b, f2, new Rectangle(x, y + h1 + 4, cw, Height - y - h1), Color.FromArgb(235, 240, 238), TF);
  }
}
'@
# 🔑 인투벳에 로그인한 사람: 창 맨 아래 줄의 글자만 읽어 넘김 (누구인지 고르는 건 케어 노트가 함 · 읽기만, 이 PC 안에서만)
#   ① 그 줄에 있는 칸들의 글자 값 → ② 이름 같은 말이 없으면 그 줄만 잘라 글자 인식 · 무엇이 잘못돼도 차트 번호 읽기는 그대로 되게 모두 try 안에서
$NOTNAME = '^(사용자|사용|로그인|접속|접속자|작성자|담당|담당자|병원|서버|버전|날짜|시간|오전|오후|.요일|정상|연결|연결됨|온라인|대기|완료|준비|알림|공지|메시지|쪽지|문자|한글|영문|인투벳)$'
function Read-Bottom([IntPtr]$hw, [bool]$force) {
  $k = 1.0; try { $g0 = [System.Drawing.Graphics]::FromHwnd([IntPtr]::Zero); $k = $g0.DpiY / 96; $g0.Dispose() } catch {}
  $L = New-Object 'System.Collections.Generic.List[string]'; $low = @(); $hh = 0
  try { $low = @([SbPl]::Low($hw, [int](48 * $k))) } catch {}
  $tops = @(); $sw = [Diagnostics.Stopwatch]::StartNew()
  foreach ($c in $low) {
    if ($sw.ElapsedMilliseconds -gt 1500) { break }   # 칸이 많은 화면에서도 오래 안 걸리게
    $nm = @(); try { $nm += [SbPl]::Txt($c) } catch {}
    # 칸 안의 칸은 바깥 칸을 읽을 때 같이 읽히므로 바깥 칸만 자세히
    $in = $false; foreach ($t in $tops) { if ([SbPl]::IsChild($t, $c)) { $in = $true } }
    if (-not $in) { $tops += $c
      try { $el = $AE::FromHandle($c); $nm += $el.Current.Name
        foreach ($x in $el.FindAll($TS::Descendants, [Windows.Automation.Condition]::TrueCondition)) { try { $nm += $x.Current.Name } catch {} } } catch {} }
    foreach ($s in $nm) { $s = ("$s" -replace '\s+', ' ').Trim(); if ($s -and $s.Length -le 80 -and $L.Count -lt 40 -and -not $L.Contains($s)) { $L.Add($s) } }
    try { $r = [SbPl]::Rect($c); if (($r[2] - $r[0]) * 2 -gt ($wr[2] - $wr[0])) { $hh = [Math]::Max($hh, $r[3] - $r[1]) } } catch {}
  }
  $has = $false
  foreach ($s in $L) { foreach ($w in ($s -split '[^가-힣]+')) { if ($w.Length -ge 2 -and $w.Length -le 4 -and $w -notmatch $NOTNAME) { $has = $true } } }
  $res.bn = $L.Count   # 앞의 bn개 = 칸의 글자 값, 그 뒤 = 글자 인식
  if ($force -or -not $has) {
    if ($hh -lt 14) { $hh = [int](28 * $k) }
    try { $o = @(Read-BottomOcr $hw $hh); if ($o.Count) { $res.bo = 1; foreach ($s in $o) { if ($L.Count -lt 60 -and -not $L.Contains($s)) { $L.Add($s) } } } } catch { $res.boe = $_.Exception.Message }
  }
  $res.bot = $L.ToArray()
}
# 맨 아래 줄 글자 인식: 글씨가 작아 3배로 키우고, 한 번에 볼 수 있는 폭(약 2600px)을 넘지 않게 800px씩 잘라 위아래로 붙인 한 장을 읽음 (100px씩 겹쳐서 잘린 이름이 없게)
function Read-BottomOcr([IntPtr]$hw, [int]$hh) {
  $full = [SbPl]::Cap($hw); $pp = Join-Path $env:TEMP ('sbbot-' + [guid]::NewGuid().ToString('N') + '.png')
  try {
    $y1 = [Math]::Min($full.Height, [SbPl]::Foot($hw) - $wr[1]); $y0 = [Math]::Max(0, $y1 - $hh); $hh = $y1 - $y0; if ($hh -lt 8) { return }
    $n = [Math]::Max(1, [int][Math]::Ceiling(($full.Width - 100) / 700)); $rh = $hh * 3 + 30
    $big = New-Object System.Drawing.Bitmap(2400, ($rh * $n)); $g = [System.Drawing.Graphics]::FromImage($big)
    $g.Clear([System.Drawing.Color]::White); $g.InterpolationMode = 'HighQualityBicubic'
    for ($i = 0; $i -lt $n; $i++) { $w = [Math]::Min(800, $full.Width - $i * 700); if ($w -lt 20) { continue }
      $g.DrawImage($full, (New-Object System.Drawing.Rectangle(0, ($i * $rh + 15), ($w * 3), ($hh * 3))), (New-Object System.Drawing.Rectangle(($i * 700), $y0, $w, $hh)), [System.Drawing.GraphicsUnit]::Pixel) }
    $g.Dispose(); $big.Save($pp, [System.Drawing.Imaging.ImageFormat]::Png); $big.Dispose()
    Add-Type -AssemblyName System.Runtime.WindowsRuntime
    $m = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
    $aw = { param($op, [Type]$t) $tk = $m.MakeGenericMethod($t).Invoke($null, @($op)); $tk.Wait(-1) | Out-Null; $tk.Result }
    [Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime] | Out-Null
    [Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime] | Out-Null
    [Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics,ContentType=WindowsRuntime] | Out-Null
    [Windows.Storage.Streams.IRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime] | Out-Null
    [Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime] | Out-Null
    $eng = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage((New-Object Windows.Globalization.Language 'ko')); if (-not $eng) { throw 'noocr' }
    $file = & $aw ([Windows.Storage.StorageFile]::GetFileFromPathAsync($pp)) ([Windows.Storage.StorageFile])
    $st = & $aw ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $dec = & $aw ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($st)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bm = & $aw ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $rs = & $aw ($eng.RecognizeAsync($bm)) ([Windows.Media.Ocr.OcrResult]); $st.Dispose()
    foreach ($ln in $rs.Lines) { $s = ("$($ln.Text)" -replace '\s+', ' ').Trim(); if ($s) { $s } }
  } finally { $full.Dispose(); Remove-Item $pp -Force -ErrorAction SilentlyContinue }
}
try {
  Add-Type -AssemblyName System.Drawing, UIAutomationClient, UIAutomationTypes
  Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @"
using System; using System.Text; using System.Runtime.InteropServices; using System.Drawing;
public static class SbPl {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EP f, IntPtr l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern void keybd_event(byte v, byte s, uint f, UIntPtr e);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out RECT r);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [StructLayout(LayoutKind.Sequential)] public struct PT { public int X, Y; }
  [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr p, EP f, IntPtr l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, StringBuilder l, uint f, uint t, out IntPtr r);
  [DllImport("user32.dll")] static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] static extern bool ClientToScreen(IntPtr h, ref PT p);
  [DllImport("user32.dll")] public static extern bool IsChild(IntPtr p, IntPtr c);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern uint GetClipboardSequenceNumber();
  // 창 안쪽 맨 아래 y · 맨 아래 줄에 붙은 칸들(높이 hi 이하) · 칸의 글자 값
  public static int Foot(IntPtr h) { RECT r; GetClientRect(h, out r); PT p = new PT(); p.Y = r.B; ClientToScreen(h, ref p); return p.Y; }
  public static IntPtr[] Low(IntPtr h, int hi) { int f = Foot(h); var a = new System.Collections.Generic.List<IntPtr>();
    EnumChildWindows(h, delegate(IntPtr c, IntPtr l) { if (!IsWindowVisible(c)) return true; RECT r; GetWindowRect(c, out r); int t = r.B - r.T;
      if (t >= 10 && t <= hi && r.R - r.L >= 24 && r.B >= f - 12 && r.B <= f + 12) a.Add(c); return a.Count < 60; }, IntPtr.Zero);
    return a.ToArray(); }
  public static string Txt(IntPtr h) { var sb = new StringBuilder(256); IntPtr r; return SendMessageTimeout(h, 0x000D, (IntPtr)255, sb, 2, 120, out r) == IntPtr.Zero ? "" : sb.ToString(); }
  // 항상 위에 떠 있는 작은 채팅창 (자리 비키기 sbdock과 같은 찾는 법)
  [DllImport("user32.dll")] static extern int GetWindowLong(IntPtr h, int i);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  public static IntPtr Pip() { IntPtr hit = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) { if (!IsWindowVisible(h) || (GetWindowLong(h, -20) & 0x8) == 0) return true; StringBuilder c = new StringBuilder(256), t = new StringBuilder(512); GetClassName(h, c, 256); GetWindowText(h, t, 512);
      string s = t.ToString(); if (c.ToString().StartsWith("Chrome_WidgetWin") && (s.IndexOf("송파바로 채팅", StringComparison.Ordinal) >= 0 || s.IndexOf("케어 노트", StringComparison.Ordinal) >= 0)) { hit = h; return false; } return true; }, IntPtr.Zero);
    return hit; }
  public static int[] Rect(IntPtr h) { RECT r; GetWindowRect(h, out r); return new int[] { r.L, r.T, r.R, r.B }; }
  public static Bitmap Cap(IntPtr h) { RECT r; GetWindowRect(h, out r); var b = new Bitmap(r.R - r.L, r.B - r.T);
    using (var g = Graphics.FromImage(b)) { IntPtr dc = g.GetHdc(); PrintWindow(h, dc, 2); g.ReleaseHdc(dc); } return b; }
  public static IntPtr Find(string part, string not) { IntPtr hit = IntPtr.Zero; long best = 0;
    EnumWindows(delegate(IntPtr h, IntPtr l) { if (!IsWindowVisible(h)) return true; StringBuilder sb = new StringBuilder(512); GetWindowText(h, sb, 512); string t = sb.ToString();
      if (t.IndexOf(part, StringComparison.OrdinalIgnoreCase) >= 0 && (not == "" || t.IndexOf(not, StringComparison.OrdinalIgnoreCase) < 0)) { RECT r; GetWindowRect(h, out r); long a = (long)(r.R - r.L) * (r.B - r.T); if (IsIconic(h)) a = 1; if (a > best) { best = a; hit = h; } } return true; }, IntPtr.Zero);
    return hit; }
}
"@
  [SbPl]::SetProcessDPIAware() | Out-Null
  $AE = [Windows.Automation.AutomationElement]; $TS = [Windows.Automation.TreeScope]
  $cw = New-Object Windows.Automation.PropertyCondition($AE::ControlTypeProperty, [Windows.Automation.ControlType]::Window)
  $gw = $null; foreach ($w in $AE::RootElement.FindAll($TS::Children, $cw)) { if ($w.Current.Name -match 'IntoVet' -and $w.Current.Name -notmatch 'IntoVET_LIS') { $gw = $w; break } }
  if (-not $gw) { throw 'novet' }
  $h = [IntPtr]$gw.Current.NativeWindowHandle
  if ([SbPl]::IsIconic($h)) { throw 'min' }
  $wr = [SbPl]::Rect($h)
  $prs = @(); $i = 0
  foreach ($e in $gw.FindAll($TS::Descendants, [Windows.Automation.Condition]::TrueCondition)) {
    $i++
    try { $n = $e.Current.Name } catch { continue }
    if (-not $n) { continue }
    if (-not $res.pet -and $n -match '^\s*SOAP\s*\(\s*[^:()]*:\s*([^()]+?)\s*\)') { $res.pet = $Matches[1].Trim() }
    if ($i -le 120 -and $n -match '^\s*\d{2,7}\s*$' -and $res.nums.Count -lt 12) { $res.nums += $n.Trim() }
    if ($n -match 'Plan') { try { $r = $e.Current.BoundingRectangle; if (-not $r.IsEmpty -and $r.Width -gt 200 -and $r.Height -gt 60) { $prs += $r } } catch {} }
  }
  # 🧾 차트 번호만 (케어 노트 채팅창 버튼): 창의 글자 값으로 읽은 번호·이름만 넘기고 Plan OCR은 안 함
  if ($idm) { if ($opt -match '\+u') { try { Read-Bottom $h ($opt -match '\+ocr') } catch { $res.boe = $_.Exception.Message } }; $res.id = 1; throw 'IDONLY' }
  if (-not $prs.Count) { throw 'noplan' }
  $full = [SbPl]::Cap($h)
  # Plan 칸 중 인투벳 창 안에 실제로 보이는 부분이 가장 큰 것 · 창 밖으로 나간 부분은 잘라냄 (예전: 창 밖 좌표로 잘라서 '메모리 부족' 오류)
  $best = $null; $ba = 0
  foreach ($r in $prs) { try {
    $x1 = [Math]::Max(0, [int]($r.X - $wr[0])); $y1 = [Math]::Max(0, [int]($r.Y - $wr[1]))
    $x2 = [Math]::Min($full.Width, [int]($r.X - $wr[0] + $r.Width)); $y2 = [Math]::Min($full.Height, [int]($r.Y - $wr[1] + $r.Height))
    $a = ($x2 - $x1) * ($y2 - $y1); if ($x2 - $x1 -ge 150 -and $y2 - $y1 -ge 50 -and $a -gt $ba) { $ba = $a; $best = @($x1, $y1, ($x2 - $x1), ($y2 - $y1)) }
  } catch {} }
  if (-not $best) { $best = @(0, 0, $full.Width, $full.Height); $res.whole = 1 }
  $crop = New-Object System.Drawing.Bitmap($best[2], $best[3])
  $gc = [System.Drawing.Graphics]::FromImage($crop)
  $gc.DrawImage($full, (New-Object System.Drawing.Rectangle(0, 0, $best[2], $best[3])), (New-Object System.Drawing.Rectangle($best[0], $best[1], $best[2], $best[3])), [System.Drawing.GraphicsUnit]::Pixel); $gc.Dispose()
  Add-Type -AssemblyName System.Runtime.WindowsRuntime
  $asT = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
  function Await($op, [Type]$t) { $task = $asT.MakeGenericMethod($t).Invoke($null, @($op)); $task.Wait(-1) | Out-Null; return $task.Result }
  [Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime] | Out-Null
  [Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime] | Out-Null
  [Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics,ContentType=WindowsRuntime] | Out-Null
  [Windows.Storage.Streams.IRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime] | Out-Null
  [Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime] | Out-Null
  $eng = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage((New-Object Windows.Globalization.Language 'ko'))
  if (-not $eng) { throw 'noocr' }
  $mx = [Windows.Media.Ocr.OcrEngine]::MaxImageDimension
  $sc = [Math]::Min(2.5, ($mx - 10) / [Math]::Max($crop.Width, $crop.Height))
  $bw = [int]($crop.Width * $sc); $bh = [int]($crop.Height * $sc)
  $big = New-Object System.Drawing.Bitmap($bw, $bh); $g = [System.Drawing.Graphics]::FromImage($big); $g.InterpolationMode = 'HighQualityBicubic'; $g.DrawImage($crop, 0, 0, $bw, $bh); $g.Dispose()
  $pp = Join-Path $env:TEMP ('sbplan-' + [guid]::NewGuid().ToString('N') + '.png'); $big.Save($pp, [System.Drawing.Imaging.ImageFormat]::Png); $big.Dispose(); $crop.Dispose(); $full.Dispose()
  try {
    $file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($pp)) ([Windows.Storage.StorageFile])
    $st = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $dec = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($st)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $sb = Await ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $ocr = Await ($eng.RecognizeAsync($sb)) ([Windows.Media.Ocr.OcrResult])
    $st.Dispose()
  } finally { Remove-Item $pp -Force -ErrorAction SilentlyContinue }
  # 칸 하나하나가 따로 읽히므로 같은 높이(y)끼리 한 줄로 묶음 · Qty 칸 x 위치도 같이 보냄
  $cells = @(); $qx = -1
  foreach ($ln in $ocr.Lines) { $ws = @($ln.Words); if (-not $ws.Count) { continue }
    $cx = [int](($ws[0].BoundingRect.X + $ws[$ws.Count - 1].BoundingRect.X + $ws[$ws.Count - 1].BoundingRect.Width) / 2 / $sc)
    $cells += [pscustomobject]@{ y = [int]($ws[0].BoundingRect.Y / $sc); x = $cx; t = $ln.Text }
    if ($ln.Text -match '^\s*Qty\s*$') { $qx = $cx } }
  $res.qx = $qx
  $rows = @(); foreach ($c in ($cells | Sort-Object y, x)) { $last = $(if ($rows.Count) { $rows[$rows.Count - 1] } else { $null })
    if ($last -and [Math]::Abs($c.y - $last.y) -le 6) { $last.c += @(@{ x = $c.x; t = $c.t }) } else { $rows += [pscustomobject]@{ y = $c.y; c = @(@{ x = $c.x; t = $c.t }) } } }
  $res.rows = @($rows | ForEach-Object { @{ y = $_.y; c = @($_.c) } })
} catch { $res.err = $_.Exception.Message }
# 케어 노트로 넘기기: 클립보드 (케어 노트가 읽고 원래 클립보드 내용을 되돌려 놓음)
$js = $res | ConvertTo-Json -Depth 6 -Compress
try { Set-Clipboard -Value ('SBPLAN:' + $js) } catch {}
if ($res.id -and $opt -match '\+copy') {
  # 🧾 바로 복사: 케어 노트가 결과를 읽고 클립보드를 '붙여 넣을 글'로 바꾸면 인투벳을 앞으로 → 바로 Ctrl+V
  #   케어 노트의 답: SBMODE:show|원래 내용 = 케어 노트 창을 보여 주세요 · SBMODE:stay|원래 내용 = 창은 그대로 (둘 다 클립보드는 원래 내용으로 되돌림) · 그 밖의 글 = 복사 끝
  #   SBMODE:stay;제목¶설명|원래 내용 = 창은 그대로 두고 인투벳 위 알림으로 이유를 알려 주세요 (v3)
  #   1.5초 안에 답이 없으면(작은 채팅창을 누른 뒤 다른 곳을 눌러 못 읽음) 작은 채팅창을 앞으로 → 1.5초 더 없으면 케어 노트 큰 창
  $n1 = ''; $n2 = ''; $nok = $false; $done = $false; $bigUp = $false; $pipUp = $false
  try {
    $q = [SbPl]::GetClipboardSequenceNumber()
    for ($i = 0; $i -lt 70; $i++) {
      Start-Sleep -Milliseconds 100
      if ([SbPl]::GetClipboardSequenceNumber() -ne $q -or $i -eq 2) {
        $c = ''; for ($j = 0; $j -lt 5 -and -not $c; $j++) { if ($j) { Start-Sleep -Milliseconds 40 }; try { $c = "$(Get-Clipboard -Raw -ErrorAction SilentlyContinue)" } catch {} }
        $q = [SbPl]::GetClipboardSequenceNumber()
        if (-not $c.StartsWith('SBPLAN:')) {
          $done = $true
          if ($c.StartsWith('SBMODE:')) {
            $p0 = $c.IndexOf('|') + 1; try { if ($p0 -gt 0 -and $c.Length -gt $p0) { Set-Clipboard -Value $c.Substring($p0) } else { Set-Clipboard -Value $null } } catch {}
            if ($c.StartsWith('SBMODE:show')) { if (-not $bigUp) { Show-Care $false } }
            else { if ($pipUp -or $bigUp) { Show-Win $h }
              if ($c.StartsWith('SBMODE:stay;') -and $p0 -gt 13) { $m = @($c.Substring(12, $p0 - 13) -split '¶'); $n1 = $m[0]; if ($m.Count -gt 1) { $n2 = $m[1] } } }
          } else { Show-Win $h
            # '복사됨'은 클립보드에 케어 노트가 만든 차트 글이 정말 들어 있을 때만 (그 사이 다른 글을 복사했을 수도 있음)
            if ($c -match '^\[IntoVet ([^\]\r\n]+)\]( 이어서)?') { $nok = $true; $w = $Matches[1]; $ct = $Matches[2]
              $nm = ''; if ($w -match '^(.*?) - (.+)$') { $w = $Matches[1]; $nm = $Matches[2] }; $w = $w -replace '^.*/', ''
              $n1 = $(if ($nm) { "$nm · $w 복사됨" } else { "$w 복사됨" }); $n2 = $(if ($ct) { '앞에 붙인 글은 두고 그 아래에 Ctrl+V' } else { '차트 칸을 누르고 Ctrl+V' })
            } else { $n1 = '차트 글이 복사됐는지 확인하지 못했어요'; $n2 = '붙이기 전에 케어 노트의 🧾를 다시 눌러 주세요' }
          }
          break
        }
      }
      if (-not $pipUp -and $i -ge 14) { $pipUp = $true; Show-Care $true } elseif ($pipUp -and -not $bigUp -and $i -ge 29) { Show-Care $false }
    }
  } catch {}
  if (-not $done) { $n1 = '복사하지 못했어요'; $n2 = '케어 노트가 답하지 않았어요 · 🧾를 다시 눌러 주세요' }
  if ($n1) { Show-Note $n1 $n2 $nok }
} elseif ($idm -and $opt -match '\+copy') {
  # 인투벳 창을 못 찾음·최소화: 큰 창 대신 작은 채팅창만 앞으로(결과를 읽고 원래 클립보드를 되돌리게) + 알림
  try { Show-Care $true } catch {}
  $n1 = $(if ($res.err -eq 'novet') { '인투벳 창을 못 찾았어요' } elseif ($res.err -eq 'min') { '인투벳 창이 최소화돼 있어요' } else { '인투벳 차트를 읽지 못했어요' })
  Show-Note $n1 '복사하지 않았어요 · 차트를 띄운 채로 🧾를 다시 눌러 주세요' $false
} else {
# 케어 노트 창을 앞으로 (작은 채팅창 말고 큰 창)
try { Show-Care $false } catch {}
}
# 최신 버전 받아 두기 (결과를 넘긴 뒤라 기다림 없음 · 다음 실행부터 적용)
try { $me = $MyInvocation.MyCommand.Path; if (((Get-Date) - (Get-Item $me).LastWriteTime).TotalMinutes -gt 5) {
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  $tmp = Join-Path $env:TEMP 'splan-new.ps1'; Invoke-WebRequest -UseBasicParsing -TimeoutSec 6 -Uri ('https://songpabaro-care.github.io/songpabaro-care/intovet/splan.ps1?v=' + [DateTime]::Now.Ticks) -OutFile $tmp
  # 이 PC의 PowerShell로 문법을 먼저 봐서, 깨진 파일이면 지금 것을 그대로 씀 (덮어쓰면 다음부터 아예 안 켜져서 새로 받을 수도 없음)
  $ptok = $null; $perr = $null; [void][System.Management.Automation.Language.Parser]::ParseFile($tmp, [ref]$ptok, [ref]$perr); if ($perr -and $perr.Count) { throw 'syntax' }
  if ((Get-Item $tmp).Length -gt 2000 -and (Get-Content $tmp -Raw) -match 'SBPLAN:') { Copy-Item $tmp $me -Force } else { (Get-Item $me).LastWriteTime = Get-Date } } } catch {}
