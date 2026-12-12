# Ryoku Album Wallpaper

**Turn your currently playing music into a matching desktop wallpaper.**

Ryoku Album Wallpaper is a lightweight Linux background service that watches MPRIS-compatible music players, detects the active track's artwork, and applies a polished 16:9 wallpaper for you automatically.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Platform: Linux](https://img.shields.io/badge/Platform-Linux-green.svg)](#requirements)

---

## Highlights

- Works with Spotify, Ryotunes, and other MPRIS-compatible players
- Detects the currently playing track through `playerctl`
- Supports remote (`HTTP`/`HTTPS`) and local (`file://`) artwork
- Produces a full-HD **1920 × 1080** wallpaper with a **16:9** aspect ratio
- Uses Lanczos resampling, a blurred widescreen background, and a sharp, undistorted cover
- Caches downloaded artwork and rendered wallpapers
- Runs unattended through a systemd user service
- Provides environment variables for polling, cache, logging, and wallpaper commands

## How It Works

1. The service polls active MPRIS players every 3 seconds.
2. It reads the track title, artist, and artwork URI.
3. When the track or artwork changes, it downloads or resolves the artwork.
4. Pillow renders it into a high-quality 1920 × 1080 JPEG.
5. Ryogami applies the rendered wallpaper.

The original cover is preserved at the center without stretching or cropping, while a blurred and darkened copy fills the surrounding widescreen canvas.

## Requirements

- Linux with systemd user services
- Hyprland or Ryoku, with [Ryogami](https://github.com/Ghostyplyz01/Ryogami) available as `ryogami`
- Python 3.10 or newer
- [Playerctl](https://github.com/altdesktop/playerctl)
- [Pillow](https://python-pillow.org/)

### Arch / CachyOS

```bash
sudo pacman -S playerctl python-pillow
```

Install Ryogami separately and verify that this command is available:

```bash
command -v ryogami
```

## Installation

```bash
git clone https://github.com/Ghostyplyz01/Ryoku-Album-Wallpaper.git
cd Ryoku-Album-Wallpaper
chmod +x install.sh
./install.sh
```

The installer:

- Copies the executable to `~/.local/bin/ryoku-album-wallpaper`
- Installs the systemd unit at `~/.config/systemd/user/ryoku-album-wallpaper.service`
- Reloads systemd, then enables and starts the service

## Service Management

```bash
# Check status
systemctl --user status ryoku-album-wallpaper

# Follow live logs
journalctl --user -u ryoku-album-wallpaper -f

# Restart after configuration changes
systemctl --user restart ryoku-album-wallpaper

# Stop without uninstalling
systemctl --user stop ryoku-album-wallpaper

# Start again
systemctl --user start ryoku-album-wallpaper
```

## Configuration

Configuration is currently provided through environment variables. The defaults are listed below.

| Variable | Default | Description |
| --- | --- | --- |
| `RAW_POLL_SECONDS` | `3` | Seconds between MPRIS checks |
| `RAW_CACHE_DIR` | `~/.cache/ryoku-album-wallpaper` | Artwork and rendered wallpaper cache |
| `RAW_WALLPAPER_CMD` | `ryogami wallpaper set` | Wallpaper command |
| `RAW_LOG_LEVEL` | `INFO` | Python logging level |

To override a setting for the systemd service:

```bash
mkdir -p ~/.config/systemd/user/ryoku-album-wallpaper.service.d
cat > ~/.config/systemd/user/ryoku-album-wallpaper.service.d/override.conf <<'EOF'
[Service]
Environment="RAW_POLL_SECONDS=2"
Environment="RAW_CACHE_DIR=/home/your-user/.cache/ryoku-album-wallpaper"
Environment="RAW_WALLPAPER_CMD=ryogami wallpaper set"
Environment="RAW_LOG_LEVEL=INFO"
EOF

systemctl --user daemon-reload
systemctl --user restart ryoku-album-wallpaper
```

Replace `your-user` with your Linux username when setting the cache path.

## Troubleshooting

### No artwork is detected

Confirm that an MPRIS-compatible player is running and exposing its metadata:

```bash
playerctl -l
playerctl status
playerctl metadata mpris:artUrl
```

The MPRIS player must provide an `mpris:artUrl` value. Some players expose local artwork as a `file://` URI; others expose it through an HTTP or HTTPS URL.

### The wallpaper does not change

Verify that Ryogami is installed and test it manually:

```bash
command -v ryogami
ryogami wallpaper set /path/to/wallpaper.jpg
```

Then inspect the service logs:

```bash
journalctl --user -u ryoku-album-wallpaper -n 50 --no-pager
```

### Reset generated files

Downloaded and rendered wallpapers are cached separately from the service files:

```bash
rm -rf ~/.cache/ryoku-album-wallpaper
systemctl --user restart ryoku-album-wallpaper
```

## Uninstallation

```bash
chmod +x uninstall.sh
./uninstall.sh
```

The uninstaller removes the executable and systemd service. It intentionally leaves the artwork cache in place.

To remove the cache as well:

```bash
rm -rf ~/.cache/ryoku-album-wallpaper
```

## Project Structure

```text
.
├── src/
│   └── ryoku_album_wallpaper.py  # MPRIS polling and wallpaper rendering
├── systemd/
│   └── ryoku-album-wallpaper.service
├── install.sh
├── uninstall.sh
├── CHANGELOG.md
└── LICENSE
```

## Contributing

Contributions are welcome. For bug reports or feature proposals, open an issue and include:

- Your Linux distribution and desktop environment
- The music player and its MPRIS implementation
- Relevant journal output
- Steps to reproduce the behavior

## License

Released under the [MIT License](LICENSE).
