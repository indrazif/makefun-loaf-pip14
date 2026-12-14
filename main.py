#!/usr/bin/env python3
"""Loaf Achieved -- make.fun entry.
Writes ONE image to /output/entry.png: a tiny flour-dusted kitchen robot
on a stool, one glowing eye wide and the other squinting with pride,
both arms hoisting a lopsided sourdough loaf that leans off its board.
Gate: PNG/JPEG, at most 1 MiB and 1024x1024 pixels.
"""
import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = HERE / "art.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def output_dir() -> Path:
    override = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTDIR")
    return Path(override) if override else Path("/output")


def png_size(data: bytes) -> tuple[int, int]:
    if not data.startswith(PNG_SIG) or data[12:16] != b"IHDR":
        sys.exit("art.png is not a PNG with an IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> None:
    data = ART.read_bytes()
    if len(data) > MAX_BYTES:
        sys.exit(f"image must be at most {MAX_BYTES} bytes, got {len(data)}")
    width, height = png_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        sys.exit(f"image must fit {MAX_SIDE}x{MAX_SIDE}, got {width}x{height}")
    out = output_dir()
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(data)
    print(f"loaf achieved: entry.png ({width}x{height}, {len(data)} bytes) -> {out}")


if __name__ == "__main__":
    main()
