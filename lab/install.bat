@echo off
title SongpaBaro LAB setup
set D=C:\songpabaro-lab
if not exist "%D%" mkdir "%D%"
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*sb-lab.ps1*' -and $_.ProcessId -ne $PID } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }" >nul 2>&1
copy /y "%~dp0sb-lab.ps1" "%D%\" >nul
copy /y "%~dp0run.bat" "%D%\" >nul
copy /y "%~dp0diag.bat" "%D%\" >nul
copy /y "%~dp0stop.bat" "%D%\" >nul
copy /y "%~dp0watch.vbs" "%D%\" >nul
copy /y "%~dp0*.txt" "%D%\" >nul
powershell -NoProfile -Command "Get-ChildItem 'C:\songpabaro-lab' -File | Unblock-File" >nul 2>&1
schtasks /create /f /sc minute /mo 10 /tn "SongpaBaro LAB watch" /tr "wscript.exe \"C:\songpabaro-lab\watch.vbs\"" >"%TEMP%\sbw.txt" 2>&1
if errorlevel 1 (echo  [!] Auto-restart task not created - right-click install.bat and choose Run as administrator & type "%TEMP%\sbw.txt") else (echo  [OK] Auto-restart check every 10 min)
powershell -NoProfile -ExecutionPolicy Bypass -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Startup')+'\SongpaBaro LAB.lnk');$s.TargetPath='C:\songpabaro-lab\run.bat';$s.WorkingDirectory='C:\songpabaro-lab';$s.WindowStyle=7;$s.Save()"
echo.
echo  [OK] Installed to C:\songpabaro-lab  (auto start on login, hidden in background)
echo  Starting diagnostic window...
start "" "C:\songpabaro-lab\diag.bat"
timeout /t 5 >nul
