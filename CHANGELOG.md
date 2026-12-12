# Changelog

## v1.1.0

- Render album artwork as 1920×1080 (16:9) wallpapers.
- Preserve the complete album cover without stretching or cropping.
- Fill the widescreen canvas with a blurred, darkened version of the artwork.
- Use high-quality Lanczos resampling and high-quality JPEG output.
- Cache generated wallpapers.
- Document the Pillow dependency.

## v1.0.0

- Initial MPRIS-based album artwork wallpaper updater.
- Support remote and local artwork URIs.
- Add Playerctl polling and Ryogami wallpaper integration.
- Add a systemd user service and install/uninstall scripts.
