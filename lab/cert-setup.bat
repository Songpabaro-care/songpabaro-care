@echo off
title SongpaBaro CERT setup
rem  Run as administrator (right-click). Gets the https certificate for photo.baroah.co.kr and binds it to 8443. Needs a Cloudflare API token (DNS edit, baroah.co.kr only).
set D=C:\songpabaro-lab
if not exist "%D%" mkdir "%D%"
copy /y "%~dp0sb-cert.ps1" "%D%\" >nul
powershell -NoProfile -Command "Get-ChildItem 'C:\songpabaro-lab' -File | Unblock-File" >nul 2>&1
powershell -NoProfile -ExecutionPolicy Bypass -File "%D%\sb-cert.ps1"
echo.
echo  Log: %D%\cert-log.txt
pause
