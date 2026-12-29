@echo off
title SongpaBaro IntoVet Excel test
echo  Downloading test program (needs internet)...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; try { [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; $f=Join-Path $env:TEMP 'sbxltest.ps1'; Invoke-WebRequest -UseBasicParsing -Uri ('https://songpabaro-care.github.io/songpabaro-care/intovet/sbxltest.ps1?t='+[DateTime]::Now.Ticks) -OutFile $f } catch { Write-Host ' ERROR:' $_.Exception.Message; exit 1 }"
if errorlevel 1 (pause & exit /b 1)
powershell -NoProfile -ExecutionPolicy Bypass -File "%TEMP%\sbxltest.ps1"
del "%TEMP%\sbxltest.ps1" >nul 2>&1
