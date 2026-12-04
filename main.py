#!/usr/bin/env python3
"""Entry program for the make.fun bounty
"Sum up 4 December's world news in one image" (news-image-20261204).

It writes one image summing up the world news of Friday 4 December
2026 to /output/entry.png.

The picture itself is a fixed asset shipped in this repository,
assets/news-20261204.png, painted by tools/build_image.py from that
day's reporting: three tankers hit in the Strait of Hormuz, a Houthi
missile intercepted over Riyadh, the Kremlin airing a disputed
Macron-Burnham call, Russian strikes killing eight in Kyiv, Gonz\u00e1lez
returning to Venezuela, Serbia's ruling party boycotting the election,
the OECD lifting its 2026 growth forecast to 3.2%, and the Nvidia chief
facing the US Senate.

All this program does is copy that asset, byte for byte, so repeated
runs write identical bytes. No network, no clock, no randomness, and
nothing beyond the Python standard library.
"""

import hashlib
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSET = HERE / "assets" / "news-20261204.png"

MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


class EntryError(Exception):
    """Raised when the asset fails a gate check."""


def read_png_size(path):
    """Return (width, height) from a PNG file's IHDR chunk."""
    with path.open("rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != PNG_MAGIC:
        raise EntryError(f"{path} is not a PNG file")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def resolve_destination():
    """The grader reads /output/entry.png; locally use ./output/."""
    system_out = Path("/output")
    if system_out.is_dir():
        return system_out / "entry.png"
    local_out = HERE / "output"
    local_out.mkdir(parents=True, exist_ok=True)
    return local_out / "entry.png"


def check_asset():
    """Refuse an asset that breaks the competition's size limits."""
    if not ASSET.is_file():
        raise EntryError(f"missing asset: {ASSET}")
    size = ASSET.stat().st_size
    if size > MAX_BYTES:
        raise EntryError(f"asset is {size} bytes, over the 1 MiB limit")
    width, height = read_png_size(ASSET)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise EntryError(f"asset is {width}x{height}, over 1024x1024")
    return size


def main():
    try:
        size = check_asset()
    except EntryError as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 1
    destination = resolve_destination()
    destination.write_bytes(ASSET.read_bytes())
    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    written = destination.stat().st_size
    print(f"wrote {destination} ({written} bytes, sha256 {digest})")
    assert written == size, "copy changed size"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
