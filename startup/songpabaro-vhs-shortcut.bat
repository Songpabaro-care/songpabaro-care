@echo off
title SongpaBaro VHS VLAS shortcut
rem  Desktop shortcut + hotkey (Ctrl+Alt+V) that opens the VHS/VLAS measuring window (Chrome app window).
rem  Use: take a Windows screen capture (Win+Shift+S) of the X-ray, then press Ctrl+Alt+V.
rem  Remove: run this file with the word  remove
set "SBL=%USERPROFILE%\Desktop\SongpaBaro VHS.lnk"
if /i "%~1"=="remove" goto rm
set "CH="
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" set "CH=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if not defined CH if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" set "CH=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
if not defined CH if exist "%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe" set "CH=%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
if not defined CH goto nochrome
del "%SBL%" >nul 2>&1
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:SBL); $s.TargetPath=$env:CH; $s.Arguments='--app=https://songpabaro-care.github.io/songpabaro-care/vhs.html'; $s.Hotkey='CTRL+ALT+V'; $s.Description='SongpaBaro VHS VLAS'; $s.Save()"
echo.
if exist "%SBL%" (echo  OK: Desktop shortcut "SongpaBaro VHS" made. Hotkey = Ctrl+Alt+V) else (echo  FAILED - take a photo of this window)
echo  1) Win+Shift+S  : capture only the X-ray picture (not the patient name)
echo  2) Ctrl+Alt+V   : the measuring window opens and loads the capture
echo  3) First time Chrome asks to read the clipboard - choose Allow.
echo  Use the same Chrome as the Care Note (so it is already approved).
echo  To undo: run this file with the word  remove
echo.
pause
exit /b
:nochrome
echo  Chrome not found.
pause
exit /b
:rm
del "%SBL%" >nul 2>&1
echo  Shortcut removed.
pause
exit /b
