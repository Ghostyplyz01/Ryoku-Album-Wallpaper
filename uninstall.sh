#!/usr/bin/env bash
set -euo pipefail

systemctl --user disable --now ryoku-album-wallpaper.service 2>/dev/null || true
rm -f "${HOME}/.config/systemd/user/ryoku-album-wallpaper.service"
rm -f "${HOME}/.local/bin/ryoku-album-wallpaper"
systemctl --user daemon-reload

echo "Uninstalled. Artwork cache remains at ~/.cache/ryoku-album-wallpaper"
