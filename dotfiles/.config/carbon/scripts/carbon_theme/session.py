"""Native configuration values and a technical fallback for Carbon session previews."""

import re
import struct
import zlib

from .schema import ThemeError


def lock_values(theme, target):
    family = theme["typography"]["family"]
    if re.fullmatch(r"[\w .-]+", family) is None:
        raise ThemeError("typography.family: caracteres incompatibles con la configuración Hyprlock")
    identity = target == "session-identity"
    return {
        "lockTitle": "Identity" if identity else "Focus",
        "lockFont": family,
        "lockClockSize": 64 if identity else 100,
        "lockClockPosition": "-232, 38" if identity else "0, 111",
        "lockDatePosition": "-232, -24" if identity else "0, 23",
        "lockInputPosition": "224, -63" if identity else "0, -91",
        **{f"lock{key[0].upper()}{key[1:]}": str(theme["geometry"][key])
           for key in ("radius", "borderStrong")},
    }


def fallback_png(color):
    """A small plain RGB fixture, shared by all layouts in the wallpaper bundle."""
    width = height = 16
    pixel = bytes.fromhex(color[1:])
    scanlines = (b"\0" + pixel * width) * height

    def chunk(name, data):
        checksum = zlib.crc32(name + data)
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", checksum)

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(scanlines)) + chunk(b"IEND", b""))
