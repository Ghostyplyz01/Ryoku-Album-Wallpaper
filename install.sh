#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="${HOME}/.local/bin"
UNIT_DIR="${HOME}/.config/systemd/user"

command -v playerctl >/dev/null || {
  echo "Missing dependency: playerctl"
  echo "On Arch/CachyOS: sudo pacman -S playerctl python-pillow"
  exit 1
}

python -c "from PIL import Image" 2>/dev/null || {
  echo "Missing Python Pillow dependency."
  echo "On Arch/CachyOS: sudo pacman -S python-pillow"
  exit 1
}

if ! command -v ryogami >/dev/null; then
  echo "Warning: ryogami was not found. Install it before starting the service."
fi

mkdir -p "$BIN_DIR" "$UNIT_DIR"
install -m 755 "$PROJECT_DIR/src/ryoku_album_wallpaper.py" "$BIN_DIR/ryoku-album-wallpaper"
install -m 644 "$PROJECT_DIR/systemd/ryoku-album-wallpaper.service" "$UNIT_DIR/"

systemctl --user daemon-reload
systemctl --user enable --now ryoku-album-wallpaper.service

echo
echo "Installed and started."
echo "Status:  systemctl --user status ryoku-album-wallpaper"
echo "Logs:    journalctl --user -u ryoku-album-wallpaper -f"
echo "Stop:    systemctl --user disable --now ryoku-album-wallpaper"
