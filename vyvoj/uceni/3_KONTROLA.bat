@echo off
title OpenOars - uceni kontroly obrazu
cd /d "%~dp0"
set "HF_HOME=%~dp0..\..\engine\modely"
set "PYTHONUTF8=1"
set "PYTHONUNBUFFERED=1"
"..\..\engine\env\Scripts\python.exe" -c "import pyarrow" 2>nul || "..\..\engine\uv.exe" pip install --python "..\..\engine\env\Scripts\python.exe" pyarrow
"..\..\engine\env\Scripts\python.exe" kontrola.py %*
echo.
pause
