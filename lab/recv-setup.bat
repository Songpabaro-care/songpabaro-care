@echo off
title SongpaBaro RECV setup
rem  Run as administrator (right-click). Opens the direct-receive door on this server PC. Needs a certificate: see docs/server-pc.md
set D=C:\songpabaro-lab
if not exist "%D%" mkdir "%D%"
copy /y "%~dp0sb-recv.ps1" "%D%\" >nul
powershell -NoProfile -Command "Get-ChildItem 'C:\songpabaro-lab' -File | Unblock-File" >nul 2>&1
netsh http add urlacl url=https://+:8443/ user=Everyone >nul 2>&1
netsh advfirewall firewall delete rule name="SongpaBaro RECV 8443" >nul 2>&1
netsh advfirewall firewall add rule name="SongpaBaro RECV 8443" dir=in action=allow protocol=TCP localport=8443 profile=private,domain >nul
if errorlevel 1 (echo  [!] Firewall rule failed - run as administrator) else (echo  [OK] Firewall: TCP 8443 allowed on private/domain networks)
> "%D%\recv.vbs" echo CreateObject("WScript.Shell").Run "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""C:\songpabaro-lab\sb-recv.ps1""", 0, False
schtasks /delete /f /tn "SongpaBaro RECV watch" >nul 2>&1
schtasks /create /f /sc minute /mo 10 /tn "SongpaBaro RECV watch" /tr "wscript.exe \"C:\songpabaro-lab\recv.vbs\"" >"%TEMP%\sbr.txt" 2>&1
if errorlevel 1 (
  echo  [!] Auto-restart task failed - using the Startup folder instead
  type "%TEMP%\sbr.txt"
  copy /y "%D%\recv.vbs" "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\SongpaBaro-RECV.vbs" >nul
  if errorlevel 1 (echo  [!] Startup folder copy failed) else (echo  [OK] Starts at every Windows login ^(no 10-min restart check^))
) else (echo  [OK] Auto-restart check every 10 min)
rem  start it now (a second copy exits by itself)
start "" wscript.exe "%D%\recv.vbs"
echo  [OK] Started now
echo.
echo  Next: bind the https certificate once, e.g.
echo    netsh http add sslcert ipport=0.0.0.0:8443 certhash=THUMBPRINT appid={d1f6a2c0-5b7e-4c1a-9a55-0c0e4b1a7e21}
echo  Log: %%APPDATA%%\songpabaro-lab\recv-log.txt
pause
