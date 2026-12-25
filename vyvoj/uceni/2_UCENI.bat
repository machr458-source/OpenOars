@echo off
title OpenOars - uceni doplnku
cd /d "%~dp0"
set "HF_HOME=%~dp0..\..\engine\modely"
set "PYTHONUTF8=1"
set "PYTHONUNBUFFERED=1"
"..\..\engine\env\Scripts\python.exe" uc.py %*
echo.
pause
