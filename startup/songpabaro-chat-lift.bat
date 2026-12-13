@echo off
title SongpaBaro chat window lifter
rem Keeps the always-on-top chat window above the bottom icon bar. Run once on the PC that needs it.
rem Undo: run this file again with the word  remove   (or delete the shortcut in shell:startup)
set "SBD=%APPDATA%\songpabaro-chat-lift"
set "SBS=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\SongpaBaro Chat Lift.lnk"
if /i "%~1"=="remove" goto rm
set "MG=%~1"
if not defined MG set "MG=60"
if not exist "%SBD%" mkdir "%SBD%"
powershell -NoProfile -Command "$t=[IO.File]::ReadAllText('%~f0'); $a=$t.LastIndexOf('#PS-BEGIN'); $b=$t.LastIndexOf('#PS-END'); $s=$t.Substring($a+9,$b-$a-9); [IO.File]::WriteAllText($env:SBD+'\lift.ps1',$s,(New-Object Text.UTF8Encoding($true)))"
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:SBS); $s.TargetPath='powershell.exe'; $s.Arguments='-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File \"'+$env:SBD+'\lift.ps1\" -Margin '+$env:MG; $s.WindowStyle=7; $s.Save()"
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='powershell.exe'\" | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -like '*songpabaro-chat-lift*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
start "" powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "%SBD%\lift.ps1" -Margin %MG%
echo.
if exist "%SBD%\lift.ps1" (echo  Installed. Margin = %MG% px from the bottom.) else (echo  FAILED - take a photo of this window)
echo  Open the chat window (pin icon). It moves up once. After that you can drag it freely.
echo  Log: %SBD%\lift.log
echo  To change the margin: run this file from a command window:  songpabaro-chat-lift.bat 100
echo  To undo: run with the word remove.
echo.
pause
exit /b
:rm
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='powershell.exe'\" | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -like '*songpabaro-chat-lift*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
del "%SBS%" >nul 2>&1
echo  Removed.
pause
exit /b
#PS-BEGIN
# SongpaBaro chat window lifter: moves the always-on-top chat window up once, so it does not cover the bottom icon bar.
param([int]$Margin = 60)
$ErrorActionPreference = 'SilentlyContinue'
$log = Join-Path $env:APPDATA 'songpabaro-chat-lift\lift.log'
function Log($m) { try { Add-Content -Path $log -Value ((Get-Date -Format 'MM-dd HH:mm:ss') + ' ' + $m) } catch {} }
try { if ((Get-Item $log).Length -gt 200000) { Remove-Item $log } } catch {}
Add-Type @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public class SbWin {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc p, IntPtr l);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int hh, uint f);
  [DllImport("user32.dll")] public static extern IntPtr MonitorFromWindow(IntPtr h, uint f);
  [DllImport("user32.dll")] public static extern bool GetMonitorInfo(IntPtr m, ref MONITORINFO i);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern int GetWindowLong(IntPtr h, int i);
  [DllImport("user32.dll")] public static extern short GetAsyncKeyState(int k);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [StructLayout(LayoutKind.Sequential)] public struct MONITORINFO { public int size; public RECT mon; public RECT work; public uint flags; }
  public static List<IntPtr> Find(List<string> info) {
    List<IntPtr> res = new List<IntPtr>();
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(64); GetClassName(h, c, 64);
      if (c.ToString() != "Chrome_WidgetWin_1") return true;
      StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256);
      string s = t.ToString();
      RECT r; GetWindowRect(h, out r);
      bool top = (GetWindowLong(h, -20) & 8) != 0;
      int w = r.R - r.L, hh = r.B - r.T;
      bool byTitle = s.IndexOf("\uc1a1\ud30c\ubc14\ub85c \ucc44\ud305") >= 0;
      bool byShape = top && w > 150 && w < 900 && hh > 60 && hh < 1000;
      if (info != null) info.Add("chrome win: titleLen=" + s.Length + " chatTitle=" + byTitle + " topmost=" + top + " size=" + w + "x" + hh + " bottom=" + r.B);
      if (byTitle || byShape) res.Add(h);
      return true;
    }, IntPtr.Zero);
    return res;
  }
}
"@
[void][SbWin]::SetProcessDPIAware()
$lastSig = ''
$seen = @{}
Log ('start margin=' + $Margin + ' v3')
while ($true) {
  try {
    $info = New-Object 'System.Collections.Generic.List[string]'
    $found = [SbWin]::Find($info)
    $sig = ($info -join '|')
    if ($sig -ne $lastSig) { $lastSig = $sig; foreach ($i in $info) { Log $i } }
    foreach ($h in $found) {
      $k = $h.ToInt64()
      if (-not $seen.ContainsKey($k)) { $seen[$k] = @{ t0 = Get-Date; n = 0; fin = $false } }
      $s = $seen[$k]
      if ($s.fin) { continue }
      $age = ((Get-Date) - $s.t0).TotalSeconds
      if ($age -gt 20 -or $s.n -ge 30) { $s.fin = $true; $rr = New-Object SbWin+RECT; [void][SbWin]::GetWindowRect($h, [ref]$rr); Log ('final bottom=' + $rr.B + ' tries=' + $s.n); continue }
      if (([SbWin]::GetAsyncKeyState(1) -band 0x8000) -ne 0) { continue }   # mouse button down: the user may be dragging
      $r = New-Object SbWin+RECT
      if (-not [SbWin]::GetWindowRect($h, [ref]$r)) { continue }
      $mi = New-Object SbWin+MONITORINFO
      $mi.size = [Runtime.InteropServices.Marshal]::SizeOf($mi)
      $m = [SbWin]::MonitorFromWindow($h, 2)
      if (-not [SbWin]::GetMonitorInfo($m, [ref]$mi)) { continue }
      $limit = $mi.work.B - $Margin
      $height = $r.B - $r.T
      if ($r.B -gt ($limit + 2)) {
        $newTop = $limit - $height
        if ($newTop -lt $mi.work.T) { $newTop = $mi.work.T }
        $ok = [SbWin]::SetWindowPos($h, [IntPtr]::Zero, $r.L, $newTop, 0, 0, 0x15)   # NOSIZE | NOZORDER | NOACTIVATE
        $s.n = $s.n + 1
        Start-Sleep -Milliseconds 150
        $r2 = New-Object SbWin+RECT
        [void][SbWin]::GetWindowRect($h, [ref]$r2)
        Log ('try ' + $s.n + ' ok=' + $ok + ' bottom ' + $r.B + ' -> ' + $r2.B + ' (limit ' + $limit + ')')
      }
    }
  } catch { Log ('err ' + $_) }
  Start-Sleep -Milliseconds 400
}
#PS-END'); $s=$t.Substring($a+9,$b-$a-9); [IO.File]::WriteAllText($env:SBD+'\lift.ps1',$s,(New-Object Text.UTF8Encoding($true)))"
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:SBS); $s.TargetPath='powershell.exe'; $s.Arguments='-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File \"'+$env:SBD+'\lift.ps1\" -Margin '+$env:MG; $s.WindowStyle=7; $s.Save()"
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='powershell.exe'\" | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -like '*songpabaro-chat-lift*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
start "" powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "%SBD%\lift.ps1" -Margin %MG%
echo.
if exist "%SBD%\lift.ps1" (echo  Installed. Margin = %MG% px from the bottom.) else (echo  FAILED - take a photo of this window)
echo  Open the chat window (pin icon). It moves up once. After that you can drag it freely.
echo  Log: %SBD%\lift.log
echo  To change the margin: run this file from a command window:  songpabaro-chat-lift.bat 100
echo  To undo: run with the word remove.
echo.
pause
exit /b
:rm
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='powershell.exe'\" | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -like '*songpabaro-chat-lift*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
del "%SBS%" >nul 2>&1
echo  Removed.
pause
exit /b
#PS-BEGIN
# SongpaBaro chat window lifter: moves the always-on-top chat window up once, so it does not cover the bottom icon bar.
param([int]$Margin = 60)
$ErrorActionPreference = 'SilentlyContinue'
$log = Join-Path $env:APPDATA 'songpabaro-chat-lift\lift.log'
function Log($m) { try { Add-Content -Path $log -Value ((Get-Date -Format 'MM-dd HH:mm:ss') + ' ' + $m) } catch {} }
try { if ((Get-Item $log).Length -gt 200000) { Remove-Item $log } } catch {}
Add-Type @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public class SbWin {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc p, IntPtr l);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int hh, uint f);
  [DllImport("user32.dll")] public static extern IntPtr MonitorFromWindow(IntPtr h, uint f);
  [DllImport("user32.dll")] public static extern bool GetMonitorInfo(IntPtr m, ref MONITORINFO i);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern int GetWindowLong(IntPtr h, int i);
  [DllImport("user32.dll")] public static extern short GetAsyncKeyState(int k);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [StructLayout(LayoutKind.Sequential)] public struct MONITORINFO { public int size; public RECT mon; public RECT work; public uint flags; }
  public static List<IntPtr> Find(List<string> info) {
    List<IntPtr> res = new List<IntPtr>();
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(64); GetClassName(h, c, 64);
      if (c.ToString() != "Chrome_WidgetWin_1") return true;
      StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256);
      string s = t.ToString();
      RECT r; GetWindowRect(h, out r);
      bool top = (GetWindowLong(h, -20) & 8) != 0;
      int w = r.R - r.L, hh = r.B - r.T;
      bool byTitle = s.IndexOf("\uc1a1\ud30c\ubc14\ub85c \ucc44\ud305") >= 0;
      bool byShape = top && w > 150 && w < 900 && hh > 60 && hh < 1000;
      if (info != null) info.Add("chrome win: titleLen=" + s.Length + " chatTitle=" + byTitle + " topmost=" + top + " size=" + w + "x" + hh + " bottom=" + r.B);
      if (byTitle || byShape) res.Add(h);
      return true;
    }, IntPtr.Zero);
    return res;
  }
}
"@
[void][SbWin]::SetProcessDPIAware()
$lastSig = ''
$done = New-Object 'System.Collections.Generic.HashSet[long]'
Log ('start margin=' + $Margin)
while ($true) {
  try {
    $info = New-Object 'System.Collections.Generic.List[string]'
    $found = [SbWin]::Find($info)
    $sig = ($info -join '|')
    if ($sig -ne $lastSig) { $lastSig = $sig; foreach ($i in $info) { Log $i } }
    foreach ($h in $found) {
      $k = $h.ToInt64()
      if ($done.Contains($k)) { continue }
      $r = New-Object SbWin+RECT
      if (-not [SbWin]::GetWindowRect($h, [ref]$r)) { continue }
      $mi = New-Object SbWin+MONITORINFO
      $mi.size = [Runtime.InteropServices.Marshal]::SizeOf($mi)
      $m = [SbWin]::MonitorFromWindow($h, 2)
      if (-not [SbWin]::GetMonitorInfo($m, [ref]$mi)) { continue }
      $limit = $mi.work.B - $Margin
      $height = $r.B - $r.T
      if ($r.B -gt ($limit + 2)) {
        $newTop = $limit - $height
        if ($newTop -lt $mi.work.T) { $newTop = $mi.work.T }
        # SWP_NOSIZE(1) | SWP_NOZORDER(4) | SWP_NOACTIVATE(0x10)
        [void][SbWin]::SetWindowPos($h, [IntPtr]::Zero, $r.L, $newTop, 0, 0, 0x15)
        Log ('moved ' + $r.B + ' -> ' + ($newTop + $height) + ' (limit ' + $limit + ')')
      } else { Log ('ok bottom=' + $r.B + ' limit=' + $limit) }
      [void]$done.Add($k)   # once per window: after that you can drag it anywhere
    }
  } catch { Log ('err ' + $_) }
  Start-Sleep -Milliseconds 700
}
#PS-END
