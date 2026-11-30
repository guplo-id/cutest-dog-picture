"""Cutest Dog Picture Showdown — entry program.

Delivers our AI-generated puppy portrait as /output/entry.png.

The portrait (puppy.png, shipped beside this file) was generated for
this bounty: a tiny golden retriever puppy in warm window light, gazing
cross-eyed at one iridescent soap bubble balanced on its nose. One
subject, centred, nothing else in the frame but soft cream bokeh.

This program is deliberately boring: it reads the shipped PNG once,
checks it against the gate caps from RULES.txt (whole PNG, exactly
1024 x 1024, at most 1,048,576 bytes), then writes those exact bytes
to entry.png inside the output directory. After writing, it reads the
output back and compares SHA-256 digests, so a short write or a
filesystem hiccup fails loudly instead of shipping a corrupt portrait.
No network, no clock, no randomness — the same bytes come out on
every run.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
REQUIRED_SIZE = 1024
BYTE_CAP = 1_048_576

REPO_DIR = Path(__file__).resolve().parent
IMAGE_PATH = REPO_DIR / "puppy.png"


def output_dir() -> Path:
    """Where the grader wants entry.png: $MAKEFUN_OUTPUT_DIR, else /output."""
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR")
    return Path(raw) if raw else Path("/output")


def png_dimensions(blob: bytes) -> tuple[int, int]:
    """Pull (width, height) out of a PNG blob's IHDR, or raise ValueError."""
    if not blob.startswith(PNG_SIGNATURE):
        raise ValueError("image does not start with the PNG signature")
    if blob[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not IHDR")
    return struct.unpack(">II", blob[16:24])


def main() -> int:
    blob = IMAGE_PATH.read_bytes()
    if len(blob) > BYTE_CAP:
        print(f"puppy.png is {len(blob)} bytes, over the {BYTE_CAP} cap", file=sys.stderr)
        return 1
    try:
        width, height = png_dimensions(blob)
    except ValueError as exc:
        print(f"puppy.png is not a usable PNG: {exc}", file=sys.stderr)
        return 1
    if (width, height) != (REQUIRED_SIZE, REQUIRED_SIZE):
        print(f"puppy.png is {width}x{height}, the gate wants 1024x1024", file=sys.stderr)
        return 1

    target_dir = output_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.png"
    target.write_bytes(blob)
    # The grader reads the output back as a different user.
    target.chmod(0o644)
    # Prove the bytes on disk are the bytes we meant to ship.
    digest = hashlib.sha256(blob).hexdigest()
    if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
        print("entry.png does not match puppy.png after writing", file=sys.stderr)
        return 1
    print(f"entry.png written: {len(blob)} bytes, {width}x{height}, sha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
