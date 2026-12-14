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
ENTRY_NAME = "entry.png"
MIN_SIDE = 64


def log(message: str) -> None:
    """Print one progress line, prefixed so harness logs stay readable."""
    print(f"[loaf] {message}", flush=True)


def fail(message: str) -> None:
    """Abort with a clear, single-line reason instead of a traceback."""
    log(f"error: {message}")
    sys.exit(message)


def human_bytes(count: int) -> str:
    """Render a byte count the way a human would say it out loud."""
    if count < 1024:
        return f"{count} B"
    if count < 1024 * 1024:
        return f"{count / 1024:.1f} KiB"
    return f"{count / (1024 * 1024):.2f} MiB"


def describe(width: int, height: int, count: int) -> str:
    """One-line summary of the artwork, used in the final log line."""
    ratio = width / height if height else 0.0
    return f"{width}x{height}px, aspect {ratio:.2f}, {human_bytes(count)}"


def output_dir() -> Path:
    override = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTDIR")
    return Path(override) if override else Path("/output")


def png_size(data: bytes) -> tuple[int, int]:
    if not data.startswith(PNG_SIG) or data[12:16] != b"IHDR":
        sys.exit("art.png is not a PNG with an IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def load_art() -> bytes:
    """Read the bundled artwork, failing loudly if it went missing."""
    if not ART.is_file():
        fail(f"bundled artwork not found next to main.py: {ART.name}")
    data = ART.read_bytes()
    if not data:
        fail("bundled artwork is empty; nothing to submit")
    log(f"loaded {ART.name} ({human_bytes(len(data))})")
    return data


def validate_image(data: bytes) -> tuple[int, int]:
    """Check every gate rule and return the image dimensions.

    The contest gate accepts PNG/JPEG up to 1 MiB and 1024x1024 px.
    We ship a PNG, so we verify the signature, the byte budget, and
    that both sides sit inside the allowed range -- neither a postage
    stamp nor an oversized poster the gate would reject.
    """
    if len(data) > MAX_BYTES:
        fail(f"image must be at most {MAX_BYTES} bytes, got {len(data)}")
    width, height = png_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        fail(f"image must fit {MAX_SIDE}x{MAX_SIDE}, got {width}x{height}")
    if width < MIN_SIDE or height < MIN_SIDE:
        fail(f"image looks too small to judge, got {width}x{height}")
    log(f"gate checks passed: {describe(width, height, len(data))}")
    return width, height


def write_entry(data: bytes) -> Path:
    """Write the validated artwork to the harness output directory."""
    out = output_dir()
    out.mkdir(parents=True, exist_ok=True)
    target = out / ENTRY_NAME
    target.write_bytes(data)
    if target.stat().st_size != len(data):
        fail("written entry size does not match the artwork size")
    return target


def main() -> None:
    log("loaf achieved: preparing the robot's proudest bake")
    data = load_art()
    width, height = validate_image(data)
    target = write_entry(data)
    log(f"wrote {target} ({describe(width, height, len(data))})")
    print(f"loaf achieved: entry.png ({width}x{height}, {len(data)} bytes) -> {target.parent}")


if __name__ == "__main__":
    main()
