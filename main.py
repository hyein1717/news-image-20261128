"""Entrypoint: copy the pre-rendered front page to the output directory.

Standard library only. Reads entry.png from this repository (resolved
from __file__), validates it against the competition's limits, and writes
it to MAKEFUN_OUTPUT_DIR (default /output). Deterministic: the same bytes
are written on every run, and nothing is written anywhere else.
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"
MAX_BYTES = 1048576
EXPECT_W = 1024
EXPECT_H = 1024


def fail(msg):
    print("main.py: " + msg, file=sys.stderr)
    raise SystemExit(1)


def main():
    data = SRC.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        fail("entry.png is not a PNG file")
    if len(data) > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB limit" % len(data))
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECT_W, EXPECT_H):
        fail("entry.png is %dx%d, expected 1024x1024" % (width, height))
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, out / "entry.png")
    print("wrote %s (%d bytes, %dx%d)"
          % (out / "entry.png", len(data), width, height))


if __name__ == "__main__":
    main()
