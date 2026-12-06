@echo off
title SongpaBaro LAB stop
schtasks /delete /f /tn "SongpaBaro LAB watch" >nul 2>&1
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*sb-lab.ps1*' -and $_.ProcessId -ne $PID } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
echo.
echo  [OK] LAB stopped. Auto restart removed. (run install.bat again to turn it back on)
pause
