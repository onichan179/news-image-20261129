#!/usr/bin/env python3
"""make.fun news-image bounty entry.

Writes one image — a one-page newspaper summary of the day's world news —
to /output/entry.png.

The image (entry.png, next to this file) was drawn entirely in code by
generate.py (Pillow + DejaVu fonts, no network, no downloaded images, no
photographs). This program only copies that bundled image to /output, so it
is deterministic, offline, and dependency-free: Python 3.13 standard library
only. Running it twice writes byte-identical output.
"""
import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1024 * 1024
MAX_DIM = 1024


def png_dimensions(path):
    """Read width/height from a PNG IHDR chunk without any image library."""
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("missing PNG IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(src):
        print("error: entry.png not found next to main.py", file=sys.stderr)
        return 1

    size = os.path.getsize(src)
    if size > MAX_BYTES:
        print(f"error: entry.png is {size} bytes, over the 1 MiB limit",
              file=sys.stderr)
        return 1
    width, height = png_dimensions(src)
    if width > MAX_DIM or height > MAX_DIM:
        print(f"error: entry.png is {width}x{height}, over the 1024x1024 limit",
              file=sys.stderr)
        return 1

    shutil.copyfile(src, dst)
    digest = hashlib.sha256(open(dst, "rb").read()).hexdigest()
    print(f"wrote {dst}: {width}x{height} PNG, {size} bytes, sha256={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
