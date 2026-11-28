#!/usr/bin/env python3
"""make.fun entry — "Sum up 27 November's world news in one image".

The entry ships one front-page image (image.png, 1024x1024) drawn in the
winner-template broadsheet style: a date masthead, a red subline of the top
three stories, region chips, a UTC timeline, "The Day in Numbers", 13 numbered
cards, an ALSO column, a dotted world map with pins, and a DATE CHECK footer.
This program only checks the bundled image against the gate limits and writes
it to /output/entry.png. No network, no clock, no randomness: every run writes
exactly the same bytes.

27 November 2026 in brief: EU leaders fail to agree a €45bn loan for Ukraine,
Russia fires 155 drones at Ukraine overnight, the US disables a ship trying to
run its Iran blockade, Kuwait summons Iran's ambassador after a drone attack
kills two Italians, OpenAI countersues Apple over trade secrets, and the
Thanksgiving storm leaves 600,000 in the US without power.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

# Gate limits from the competition rules.
MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def die(message):
    """Abort with a message on stderr and a non-zero exit."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def sha256_of(path):
    """Hex digest of a file's bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_png(path):
    """Refuse anything the gate would reject; return (width, height, bytes)."""
    data = path.read_bytes()
    if data[:8] != PNG_MAGIC:
        die(f"not a PNG file: {path}")
    if len(data) > MAX_BYTES:
        die(f"image over 1 MiB: {len(data)} bytes")
    if not data.endswith(b"IEND\xaeB`\x82"):
        die("PNG is truncated: no IEND chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIM or height > MAX_DIM:
        die(f"image over 1024x1024: {width}x{height}")
    return width, height, len(data)


def locate_image(here):
    """The bundled front page: image.png, or the repo's only PNG."""
    preferred = here / "image.png"
    if preferred.is_file():
        return preferred
    pngs = sorted(here.glob("*.png"))
    if len(pngs) == 1:
        return pngs[0]
    die(f"bundled image not found in {here}")


def main():
    here = Path(__file__).resolve().parent
    src = locate_image(here)
    width, height, size = verify_png(src)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    shutil.copyfile(src, dst)
    if sha256_of(src) != sha256_of(dst):
        die("written file does not match the bundled image")
    print(f"wrote {dst} ({width}x{height}, {size} bytes)")


if __name__ == "__main__":
    main()
