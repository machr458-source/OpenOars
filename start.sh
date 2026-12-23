#!/usr/bin/env bash
# OpenOars for Linux: same as START.bat. Everything stays in this folder.
cd "$(dirname "$(readlink -f "$0")")" || exit 1
E="$PWD/engine"
export UV_CACHE_DIR="$E/cache" UV_PYTHON_INSTALL_DIR="$E/python" UV_LINK_MODE=copy HF_HOME="$E/modely" PYTHONUTF8=1
failed() { echo; echo "Something went wrong. Please copy the text of this window into a GitHub issue."; [ -t 0 ] && read -r -p "Press Enter to close. "; exit 1; }
if [ ! -f "$E/env/hotovo.txt" ]; then
  echo; echo " OPENOARS - AI Video Creator"
  echo " First start: downloading Python and libraries (about 5 GB)."
  echo " Models (about 20 GB) are downloaded with the first video, the window shows the progress."
  echo " Everything stays in this folder. Delete the folder to uninstall."; echo
  [ "$(uname -m)" = x86_64 ] || { echo "Only x86-64 computers are supported."; failed; }
  command -v nvidia-smi >/dev/null || { echo "No NVIDIA graphics driver found. OpenOars needs an NVIDIA card and the driver from NVIDIA."; failed; }
  nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader || failed
  if [ ! -x "$E/uv" ]; then
    U=https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-unknown-linux-gnu.tar.gz
    if command -v curl >/dev/null; then curl -L --fail -o "$E/uv.tar.gz" "$U" || failed; else wget -O "$E/uv.tar.gz" "$U" || failed; fi
    tar -xzf "$E/uv.tar.gz" -C "$E" --strip-components=1 || failed
    rm -f "$E/uv.tar.gz"
  fi
  echo "[1/3] Python"
  "$E/uv" venv --managed-python --python 3.12 --allow-existing "$E/env" || failed
  echo "[2/3] PyTorch, about 3 GB. This is the longest step."
  "$E/uv" pip install --python "$E/env/bin/python" torch --index-url https://download.pytorch.org/whl/cu126 || failed
  echo "[3/3] Other libraries"
  "$E/uv" pip install --python "$E/env/bin/python" -r "$E/requirements.txt" || failed
  echo ok > "$E/env/hotovo.txt"
fi
exec "$E/env/bin/python" "$E/vlastni.py"
