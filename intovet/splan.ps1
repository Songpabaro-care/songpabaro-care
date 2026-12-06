# 송파바로 · 📋 인투벳 Plan → 검사 의뢰 (케어 노트 버튼 sbplan:// 로 실행)
# 인투벳 Plan 표를 화면 캡처 → 윈도우 OCR(이 PC 안에서만) → 글자 줄을 클립보드로 케어 노트에 넘김 → 케어 노트 창을 앞으로
# 읽기만 함: 인투벳에 아무것도 입력하지 않음 · 그림은 저장하지 않음
$ErrorActionPreference = 'Stop'
$D = Split-Path -Parent $MyInvocation.MyCommand.Path
$res = @{ v = 1; t = [DateTimeOffset]::Now.ToUnixTimeMilliseconds(); rows = @(); pet = ''; nums = @(); err = '' }
$idm = $false
try { $pv = Get-Clipboard -Raw -ErrorAction SilentlyContinue; if ($pv -and $pv.StartsWith('SBMODE:id')) { $idm = $true } elseif ($pv -and $pv.Length -lt 5000 -and -not $pv.StartsWith('SBPLAN:')) { $res.prev = $pv } } catch {}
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
  $gw = $null; foreach ($w in $AE::RootElement.FindAll($TS::Children, $cw)) { if ($w.Current.Name -match 'IntoVet') { $gw = $w; break } }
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
  # 🧾 차트 번호만 (케어 노트 채팅창 버튼): 창의 글자 값으로 읽은 번호·이름만 넘기고 OCR은 안 함
  if ($idm) { $res.id = 1; throw 'IDONLY' }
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
# 케어 노트 창을 앞으로 (작은 채팅창 말고 큰 창)
try {
  $k = [SbPl]::Find('케어 노트', 'Picture'); if ($k -ne [IntPtr]::Zero) { if ([SbPl]::IsIconic($k)) { [void][SbPl]::ShowWindow($k, 9) }
    [SbPl]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero); [SbPl]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero); [void][SbPl]::SetForegroundWindow($k) }
} catch {}
# 최신 버전 받아 두기 (결과를 넘긴 뒤라 기다림 없음 · 다음 실행부터 적용)
try { $me = $MyInvocation.MyCommand.Path; if (((Get-Date) - (Get-Item $me).LastWriteTime).TotalMinutes -gt 5) {
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  $tmp = Join-Path $env:TEMP 'splan-new.ps1'; Invoke-WebRequest -UseBasicParsing -TimeoutSec 6 -Uri ('https://songpabaro-care.github.io/songpabaro-care/intovet/splan.ps1?v=' + [DateTime]::Now.Ticks) -OutFile $tmp
  if ((Get-Item $tmp).Length -gt 2000 -and (Get-Content $tmp -Raw) -match 'SBPLAN:') { Copy-Item $tmp $me -Force } else { (Get-Item $me).LastWriteTime = Get-Date } } } catch {}
