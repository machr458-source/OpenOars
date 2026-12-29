@echo off
title OpenOars
setlocal
cd /d "%~dp0"
set "E=%~dp0engine"
set "UV_CACHE_DIR=%E%\cache"
set "UV_PYTHON_INSTALL_DIR=%E%\python"
set "UV_LINK_MODE=copy"
set "HF_HOME=%E%\modely"
set "PYTHONUTF8=1"
if exist "%E%\env\hotovo.txt" goto run
echo.
echo  OPENOARS - AI Video Creator
echo  First start: downloading Python and libraries (about 5 GB).
echo  Models (about 20 GB) are downloaded with the first video, the window shows the progress.
echo  Everything stays in this folder. Delete the folder to uninstall.
echo.
where nvidia-smi >nul 2>nul && nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
if errorlevel 1 echo No NVIDIA graphics card found. OpenOars will run on the processor, which is very slow.
if not exist "%E%\uv.exe" (
  curl.exe -L --fail -o "%E%\uv.zip" https://github.com/astral-sh/uv/releases/download/0.14.0/uv-x86_64-pc-windows-msvc.zip || goto failed
  tar.exe -xf "%E%\uv.zip" -C "%E%" || goto failed
  del "%E%\uv.zip"
)
echo [1/3] Python
"%E%\uv.exe" venv --managed-python --python 3.12 --allow-existing "%E%\env" || goto failed
echo [2/3] PyTorch, about 3 GB. This is the longest step.
"%E%\uv.exe" pip install --python "%E%\env\Scripts\python.exe" torch==2.14.1 --index-url https://download.pytorch.org/whl/cu126 || goto failed
echo [3/3] Other libraries
"%E%\uv.exe" pip install --python "%E%\env\Scripts\python.exe" -r "%E%\requirements.txt" -c "%E%\zvuk\pins.txt" || goto failed
echo ok> "%E%\env\hotovo.txt"
:run
if not exist "%~dp0OpenOars.lnk" if exist "%E%\zvuk\ikona.ico" powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:E+'\..\OpenOars.lnk');$s.TargetPath=$env:E+'\env\Scripts\pythonw.exe';$s.Arguments=[char]34+$env:E+'\vlastni.py'+[char]34;$s.WorkingDirectory=$env:E;$s.IconLocation=$env:E+'\zvuk\ikona.ico';$s.Save()" >nul 2>nul
start "" "%E%\env\Scripts\pythonw.exe" "%E%\vlastni.py"
exit /b 0
:failed
echo.
echo Something went wrong. Please copy the text of this window into a GitHub issue.
pause
