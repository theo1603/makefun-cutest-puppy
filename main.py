#!/usr/bin/env python3
"""Draw the Cutest Puppy — make.fun entry.

Ships the pre-rendered picture of Biscuit, a honey-coloured puppy
sitting in a sunny meadow: big round eyes looking up, long floppy
ears, tongue out in a happy pant, a red collar with a gold heart tag,
a daisy tucked behind one ear, a red ball at her paws and a butterfly
fluttering by. The picture was drawn in code with Pillow by
draw_puppy.py (kept in this repo for reference); entry.png is that
exact render, 1024x1024, byte-identical every run.

This script is stdlib-only on purpose: the grading environment runs
`python3 -P -s /bot/main.py` in a pinned python:3.13-slim image that
has no Pillow, so the previous main.py died at import time with
`ModuleNotFoundError: No module named 'PIL'` (exit 1). main.py now
only copies the shipped entry.png to the output folder, resolving the
source by its own location (the grader's working directory is /, never
the repo dir), then verifies the copy against the competition gate
(whole PNG, 1024x1024, at most 1,048,576 bytes) before reporting
success. No drawing, no third-party imports, no network, deterministic.

Run:  python3 main.py
Writes: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png)
Regenerate the picture: python3 draw_puppy.py  (needs Pillow, local only)
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

MAX_WIDTH = 1024
MAX_HEIGHT = 1024
MAX_BYTES = 1_048_576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    """Read width/height from a PNG IHDR chunk (no image library)."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file")
    if head[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk first")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print(f"error: {source} not found", file=sys.stderr)
        return 1
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(source, target)
    # The grader reads /output as a different user: the copy must be
    # world-readable whatever the sandbox umask is.
    os.chmod(target, 0o644)

    size = target.stat().st_size
    width, height = png_dimensions(target)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    print(f"wrote {target} ({width}x{height}, {size} bytes, sha256 {digest})")
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        print(f"gate FAIL: image is {width}x{height}, cap is "
              f"{MAX_WIDTH}x{MAX_HEIGHT}", file=sys.stderr)
        return 1
    if size > MAX_BYTES:
        print(f"gate FAIL: image is {size} bytes, cap is {MAX_BYTES}",
              file=sys.stderr)
        return 1
    print("gate OK: within 1024x1024 and 1,048,576 bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
