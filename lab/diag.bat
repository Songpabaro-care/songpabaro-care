@echo off
title SongpaBaro LAB (diag)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0sb-lab.ps1" -Diag
pause
