@echo off
title SongpaBaro LIS stop
schtasks /delete /f /tn "SongpaBaro LIS watch" >nul 2>&1
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*sb-lis.ps1*' -and $_.ProcessId -ne $PID } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
echo.
echo  [OK] LIS stopped. Auto restart removed. (run install.bat again to turn it back on)
pause
