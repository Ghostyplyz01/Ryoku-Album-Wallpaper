#!/usr/bin/env python3
"""Set the desktop wallpaper to the currently playing MPRIS track's artwork."""
from __future__ import annotations

import hashlib
import logging
import os
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

POLL_SECONDS = float(os.environ.get("RAW_POLL_SECONDS", "3"))
CACHE_DIR = Path(os.environ.get("RAW_CACHE_DIR", Path.home() / ".cache/ryoku-album-wallpaper"))
WALLPAPER_CMD = os.environ.get("RAW_WALLPAPER_CMD", "ryogami wallpaper set")
LOG_LEVEL = os.environ.get("RAW_LOG_LEVEL", "INFO").upper()

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("ryoku-album-wallpaper")


def run(args: list[str], timeout: int = 8) -> str:
    result = subprocess.run(args, text=True, capture_output=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"Command failed: {args}")
    return result.stdout.strip()


def players() -> list[str]:
    try:
        return [player for player in run(["playerctl", "-l"]).splitlines() if player]
    except Exception:
        return []


def active_player() -> str | None:
    """Return the first MPRIS player that is currently playing."""
    for player in players():
        try:
            if run(["playerctl", "--player", player, "status"]) == "Playing":
                return player
        except Exception:
            continue
    return None


def metadata(player: str, key: str) -> str:
    return run(["playerctl", "--player", player, "metadata", key])


def local_artwork(uri: str) -> Path:
    """Resolve a local artwork URI or download and cache a remote one."""
    parsed = urllib.parse.urlparse(uri)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    if parsed.scheme == "file":
        path = Path(urllib.request.url2pathname(parsed.path)).expanduser()
        if not path.is_file():
            raise FileNotFoundError(path)
        return path

    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"Unsupported artwork URI scheme: {parsed.scheme!r}")

    suffix = Path(parsed.path).suffix.lower()
    if suffix not in (".jpg", ".jpeg", ".png", ".webp", ".avif"):
        suffix = ".img"

    digest = hashlib.sha256(uri.encode("utf-8")).hexdigest()
    destination = CACHE_DIR / f"{digest}{suffix}"

    if not destination.exists():
        request = urllib.request.Request(
            uri, headers={"User-Agent": "RyokuAlbumWallpaper/1.1"}
        )
        with urllib.request.urlopen(request, timeout=20) as response:
            content_type = response.headers.get_content_type()
            data = response.read(20 * 1024 * 1024 + 1)

        if len(data) > 20 * 1024 * 1024:
            raise ValueError("Artwork exceeds the 20 MiB safety limit")

        if suffix == ".img":
            suffix = {
                "image/jpeg": ".jpg",
                "image/png": ".png",
                "image/webp": ".webp",
                "image/avif": ".avif",
            }.get(content_type, ".jpg")
            destination = CACHE_DIR / f"{digest}{suffix}"

        temporary = destination.with_suffix(destination.suffix + ".part")
        temporary.write_bytes(data)
        temporary.replace(destination)

    return destination


def make_wallpaper(source: Path, cache_key: str) -> Path:
    """Render album art as a high-quality 1920x1080 wallpaper."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    output = CACHE_DIR / f"{cache_key}-1920x1080.jpg"
    if output.exists():
        return output

    target_size = (1920, 1080)
    with Image.open(source) as original:
        art = ImageOps.exif_transpose(original).convert("RGB")

        # A blurred, darkened copy fills the widescreen canvas.
        background = ImageOps.fit(
            art,
            target_size,
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )
        background = background.filter(ImageFilter.GaussianBlur(radius=32))
        background = ImageEnhance.Brightness(background).enhance(0.52)

        # Keep the full cover sharp and undistorted in the centre.
        foreground = ImageOps.contain(
            art, (1080, 1080), method=Image.Resampling.LANCZOS
        )
        x = (target_size[0] - foreground.width) // 2
        y = (target_size[1] - foreground.height) // 2
        background.paste(foreground, (x, y))

        temporary = output.with_suffix(".jpg.part")
        background.save(
            temporary,
            format="JPEG",
            quality=95,
            subsampling=0,
            optimize=True,
            progressive=True,
        )
        temporary.replace(output)

    return output


def set_wallpaper(path: Path) -> None:
    command = WALLPAPER_CMD.split()
    run(command + [str(path)], timeout=30)


def main() -> None:
    log.info("Started; watching MPRIS players via playerctl.")
    last_key = None

    while True:
        try:
            player = active_player()
            if player:
                art = metadata(player, "mpris:artUrl")
                title = metadata(player, "xesam:title")
                artist = metadata(player, "xesam:artist")
                key = (player, title, artist, art)

                if art and key != last_key:
                    image = local_artwork(art)
                    cache_key = hashlib.sha256(
                        (player + "|" + title + "|" + artist + "|" + art).encode("utf-8")
                    ).hexdigest()
                    wallpaper = make_wallpaper(image, cache_key)
                    set_wallpaper(wallpaper)
                    last_key = key
                    log.info("Wallpaper updated for %s — %s", artist, title)
        except subprocess.TimeoutExpired:
            log.warning("A media or wallpaper command timed out.")
        except Exception as exc:
            log.warning("Could not update wallpaper: %s", exc)

        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
