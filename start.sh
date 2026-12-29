#!/usr/bin/env bash
# OpenOars for Linux: same as START.bat. Everything stays in this folder.
cd "$(dirname "$(readlink -f "$0")")" || exit 1
E="$PWD/engine"
export UV_CACHE_DIR="$E/cache" UV_PYTHON_INSTALL_DIR="$E/python" UV_LINK_MODE=copy HF_HOME="$E/modely" PYTHONUTF8=1
# AMD cards: memory of the biggest one in MB, and the RX 6000 family runs with the libraries of its biggest member.
SYS="${OO_SYS:-/sys}"; amd=0
for d in "$SYS"/class/drm/card*/device; do
  [ "$(cat "$d/vendor" 2>/dev/null)" = 0x1002 ] || continue
  m=$(( $(cat "$d/mem_info_vram_total" 2>/dev/null || echo 0) / 1000000 )); [ "$m" -gt "$amd" ] && amd=$m
done
if [ -z "$HSA_OVERRIDE_GFX_VERSION" ] && grep -qs '^gfx_target_version 1003' "$SYS"/class/kfd/kfd/topology/nodes/*/properties; then export HSA_OVERRIDE_GFX_VERSION=10.3.0; fi
# Started by a click there is no window with text: the first start opens one, so the download can be seen. Later starts write to engine/start.log.
if [ ! -t 1 ] && [ -z "$OO_TERM" ]; then
  if [ ! -f "$E/env/hotovo.txt" ] && [ -n "$DISPLAY$WAYLAND_DISPLAY" ]; then
    export OO_TERM=1; me="$PWD/start.sh"
    for t in konsole gnome-terminal kgx ptyxis xfce4-terminal mate-terminal kitty alacritty xterm; do
      command -v "$t" >/dev/null || continue
      case "$t" in
        gnome-terminal|kgx|ptyxis|mate-terminal) "$t" -- bash "$me" ;;
        xfce4-terminal) "$t" -x bash "$me" ;;
        *) "$t" -e bash "$me" ;;
      esac && exit 0
    done
  fi
  exec >"$E/start.log" 2>&1
fi
failed() { echo; echo "Something went wrong. Please copy the text of this window into a GitHub issue."; [ -t 0 ] && read -r -p "Press Enter to close. "; exit 1; }
if [ ! -f "$E/env/hotovo.txt" ]; then
  echo; echo " OPENOARS - AI Video Creator"
  echo " First start: downloading Python and libraries (up to 7 GB)."
  echo " Models (about 20 GB) are downloaded with the first video, the window shows the progress."
  echo " Everything stays in this folder. Delete the folder to uninstall."; echo
  [ "$(uname -m)" = x86_64 ] || { echo "Only x86-64 computers are supported."; failed; }
  if command -v nvidia-smi >/dev/null && nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader; then T=cu126; N="3 GB"; V===2.14.1
  elif [ "$amd" -ge 5500 ]; then T=rocm6.4; N="5 GB"; echo "AMD graphics card, $amd MB."
  else T=cpu; N="0.2 GB"; echo "No NVIDIA or AMD graphics card with 6 GB or more found. OpenOars will run on the processor, which is very slow."; fi
  if [ ! -x "$E/uv" ]; then
    U=https://github.com/astral-sh/uv/releases/download/0.14.0/uv-x86_64-unknown-linux-gnu.tar.gz
    if command -v curl >/dev/null; then curl -L --fail -o "$E/uv.tar.gz" "$U" || failed; else wget -O "$E/uv.tar.gz" "$U" || failed; fi
    tar -xzf "$E/uv.tar.gz" -C "$E" --strip-components=1 || failed
    rm -f "$E/uv.tar.gz"
  fi
  echo "[1/3] Python"
  "$E/uv" venv --managed-python --python 3.12 --allow-existing "$E/env" || failed
  echo "[2/3] PyTorch, about $N"
  "$E/uv" pip install --python "$E/env/bin/python" "torch${V:-}" --index-url https://download.pytorch.org/whl/$T || failed
  echo "[3/3] Other libraries"
  "$E/uv" pip install --python "$E/env/bin/python" -r "$E/requirements.txt" -c "$E/zvuk/pins.txt" || failed
  echo ok > "$E/env/hotovo.txt"
fi
if [ ! -f OpenOars.desktop ]; then                    # an icon for clicking; it can be copied to the desktop
  printf '[Desktop Entry]\nType=Application\nName=OpenOars\nExec=bash "%s/start.sh"\nIcon=%s/engine/zvuk/ikona.png\nTerminal=false\nCategories=AudioVideo;Video;\nStartupWMClass=openoars\n' "$PWD" "$PWD" > OpenOars.desktop && chmod +x OpenOars.desktop
fi
if [ -n "$OO_TERM" ]; then echo " Starting OpenOars, this window can be closed."; setsid "$E/env/bin/python" "$E/vlastni.py" >"$E/start.log" 2>&1 </dev/null & sleep 4; exit 0; fi
exec "$E/env/bin/python" "$E/vlastni.py"
