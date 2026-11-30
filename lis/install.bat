@echo off
title SongpaBaro LIS setup
set D=C:\songpabaro-lis
if not exist "%D%" mkdir "%D%"
taskkill /f /fi "WINDOWTITLE eq SongpaBaro LIS*" >nul 2>&1
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*sb-lis.ps1*' -and $_.ProcessId -ne $PID } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }" >nul 2>&1
copy /y "%~dp0sb-lis.ps1" "%D%\" >nul
copy /y "%~dp0run.bat" "%D%\" >nul
copy /y "%~dp0diag.bat" "%D%\" >nul
copy /y "%~dp0*.txt" "%D%\" >nul
copy /y "%~dp0watch.vbs" "%D%\" >nul
copy /y "%~dp0stop.bat" "%D%\" >nul
powershell -NoProfile -Command "Get-ChildItem 'C:\songpabaro-lis' | Unblock-File" >nul 2>&1
schtasks /create /f /sc minute /mo 10 /tn "SongpaBaro LIS watch" /tr "wscript.exe \"C:\songpabaro-lis\watch.vbs\"" >nul 2>&1
if errorlevel 1 (echo  [!] Auto-restart task not created) else (echo  [OK] Auto-restart check every 10 min)
powershell -NoProfile -ExecutionPolicy Bypass -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Startup')+'\SongpaBaro LIS.lnk');$s.TargetPath='C:\songpabaro-lis\run.bat';$s.WorkingDirectory='C:\songpabaro-lis';$s.WindowStyle=7;$s.Save()"
echo.
echo  [OK] Installed to C:\songpabaro-lis  (auto start on login, hidden in background)
echo  Starting diagnostic window...
start "" "C:\songpabaro-lis\diag.bat"
timeout /t 5 >nul
