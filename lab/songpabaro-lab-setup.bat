@echo off
title SongpaBaro LAB archive setup
echo.
echo  SongpaBaro - Lab record archive (server PC) setup
echo  Downloading the latest version...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop';[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12;$t=Join-Path $env:TEMP 'sb-lab-setup\songpabaro-lab';if(Test-Path $t){Remove-Item $t -Recurse -Force};New-Item -ItemType Directory -Path $t -Force | Out-Null;$v=[DateTimeOffset]::UtcNow.ToUnixTimeSeconds();foreach($f in 'sb-lab.ps1','install.bat','run.bat','diag.bat','stop.bat','watch.vbs'){Invoke-WebRequest -UseBasicParsing -Uri ('https://songpabaro-care.github.io/songpabaro-care/lab/'+$f+'?v='+$v) -OutFile (Join-Path $t $f)};if((Get-Item (Join-Path $t 'sb-lab.ps1')).Length -lt 3000){throw 'bad download'};Get-ChildItem $t -File | Unblock-File"
if errorlevel 1 goto fail
if not exist "%TEMP%\sb-lab-setup\songpabaro-lab\install.bat" goto fail
call "%TEMP%\sb-lab-setup\songpabaro-lab\install.bat"
echo.
echo  Done. A diagnostic window is open.
echo  1) If it shows "waiting for approval ... code XXXXXX",
echo     approve "Server PC lab record archive" in Care Note (lock icon) with the same code.
echo  2) Wait for the ready message, take a photo of the diagnostic window and send it.
echo  3) Then you can close the diagnostic window. It keeps running quietly and starts with Windows.
echo.
pause
exit /b 0
:fail
echo.
echo  [!] Download failed. Check the internet connection and run this file again.
echo      Or download songpabaro-lab.zip from Care Note settings, unzip it, and run install.bat.
echo.
pause
exit /b 1
