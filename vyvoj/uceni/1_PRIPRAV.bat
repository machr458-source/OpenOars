@echo off
title OpenOars - priprava videi
cd /d "%~dp0"
set "HF_HOME=%~dp0..\..\engine\modely"
set "PYTHONUTF8=1"
"..\..\engine\env\Scripts\python.exe" priprav.py %*
echo.
pause
