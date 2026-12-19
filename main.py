#!/usr/bin/env python3
"""Write the robot-bread picture to the make.fun output directory.

The picture is a square 1024x1024 JPEG of a tiny flour-dusted kitchen
robot surfing dough overflowing its bowl, rolling pin in hand. The gate accepts a
whole PNG or JPEG of at most 1 MiB at exactly 1024 by 1024 pixels, so
this entrypoint copies the shipped asset byte for byte and refuses to
write anything that breaks those bounds.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSET = ROOT / "assets" / "entry.jpg"
MAX_BYTES = 1024 * 1024
EXPECTED = (1024, 1024)


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from a JPEG's start-of-frame marker."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("asset is not a JPEG")
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[pos + 1]
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no start-of-frame marker found")


def main() -> int:
    data = ASSET.read_bytes()
    if len(data) > MAX_BYTES:
        print(f"asset is {len(data)} bytes, over the 1 MiB gate", file=sys.stderr)
        return 1
    size = jpeg_size(data)
    if size != EXPECTED:
        print(f"asset is {size[0]}x{size[1]}, gate wants 1024x1024", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(ASSET, target)
    print(f"wrote {target} ({len(data)} bytes, {size[0]}x{size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
