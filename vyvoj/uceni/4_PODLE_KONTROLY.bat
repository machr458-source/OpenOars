@echo off
title OpenOars - uceni podle kontroly
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PYTHONUNBUFFERED=1"
"%~dp0..\..\engine\env\Scripts\python.exe" rozhodci.py %*
echo.
pause
