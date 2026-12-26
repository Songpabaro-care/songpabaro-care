@echo off
title SongpaBaro RX setup
rem  Run on the clinic-room PC (the one with the IntoVet serial peek adapter). Right-click is NOT required.
rem  Installs the prescription reader so it starts by itself and updates itself every hour.
set D=C:\songpabaro-rx
if not exist "%D%" mkdir "%D%"
copy /y "%~dp0sb-rx.ps1" "%D%\" >nul
copy /y "%~dp0fake-send.ps1" "%D%\" >nul
powershell -NoProfile -Command "Get-ChildItem 'C:\songpabaro-rx' -File | Unblock-File" >nul 2>&1
set A=%APPDATA%\songpabaro-rx
if not exist "%A%" mkdir "%A%"
if not exist "%A%\send.txt" (
  > "%A%\send.txt" echo url=https://photo.baroah.co.kr:8443/rx
  >> "%A%\send.txt" echo key=PUT-THE-SECRET-HERE
  >> "%A%\send.txt" echo #port=COM4 ^(only if the reader cannot find the peek adapter by itself^)
  echo  [OK] Created %A%\send.txt - open it and put the same secret as rxkey= in the server PC recv.txt
) else (echo  [OK] send.txt already exists - left as is)
> "%D%\rx.vbs" echo CreateObject("WScript.Shell").Run "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""C:\songpabaro-rx\sb-rx.ps1""", 0, False
schtasks /delete /f /tn "SongpaBaro RX watch" >nul 2>&1
schtasks /create /f /sc minute /mo 10 /tn "SongpaBaro RX watch" /tr "wscript.exe \"C:\songpabaro-rx\rx.vbs\"" >"%TEMP%\sbrx.txt" 2>&1
if errorlevel 1 (
  echo  [!] Auto-restart task failed - using the Startup folder instead
  copy /y "%D%\rx.vbs" "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\SongpaBaro-RX.vbs" >nul
  if errorlevel 1 (echo  [!] Startup folder copy failed) else (echo  [OK] Starts at every Windows login)
) else (echo  [OK] Auto-restart check every 10 min)
start "" wscript.exe "%D%\rx.vbs"
echo  [OK] Started now. It never opens COM3 (IntoVet). It only reads the peek adapter port.
echo  Log: this reader prints to its own window only when run by hand. Test without hardware:
echo    powershell -NoProfile -ExecutionPolicy Bypass -File C:\songpabaro-rx\fake-send.ps1 -Case all
pause
