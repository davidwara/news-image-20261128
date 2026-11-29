#!/usr/bin/env python3
"""Validate entry.png and publish it to $MAKEFUN_OUTPUT_DIR/entry.png.

Standard library only: this file must never import Pillow.
Checks: PNG signature, IHDR first, IEND last, 1024x1024, <= 1 MiB.
"""

import hashlib
import os
import shutil
import struct
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
# NOTE: absolute path — the grader runs main.py from cwd / (never the repo
# dir), so a relative "entry.png" would not be found.
MAX_BYTES = 1048576
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def fail(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def read_chunks(data):
    pos = len(PNG_SIG)
    chunks = []
    while pos < len(data):
        if pos + 8 > len(data):
            fail("truncated chunk header at offset %d" % pos)
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            fail("truncated chunk %r" % ctype)
        chunks.append((ctype, pos, end))
        pos = end
    return chunks


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        fail("MAKEFUN_OUTPUT_DIR is not set")
    if not os.path.isfile(SRC):
        fail("%s not found — run render.py first" % SRC)

    with open(SRC, "rb") as fh:
        data = fh.read()

    if not data.startswith(PNG_SIG):
        fail("not a PNG (bad signature)")

    size = len(data)
    if size > MAX_BYTES:
        fail("file is %d bytes, over the %d-byte limit" % (size, MAX_BYTES))

    chunks = read_chunks(data)
    if not chunks:
        fail("no chunks")
    if chunks[0][0] != b"IHDR":
        fail("IHDR is not the first chunk (found %r)" % chunks[0][0])
    if chunks[-1][0] != b"IEND":
        fail("IEND is not the last chunk (found %r)" % chunks[-1][0])

    width, height, depth, colour, comp, filt, interlace = struct.unpack(
        ">IIBBBBB", data[16:29])
    if (width, height) != (1024, 1024):
        fail("expected 1024x1024, got %dx%d" % (width, height))
    if depth != 8 or colour not in (2, 6):
        fail("expected 8-bit RGB/RGBA, got depth %d colour type %d" % (depth, colour))

    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)

    with open(dst, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()

    print("OK entry.png: %dx%d, %d bytes (limit %d)" % (width, height, size, MAX_BYTES))
    print("chunks: %d, first %s, last %s" % (
        len(chunks), chunks[0][0].decode(), chunks[-1][0].decode()))
    print("sha256 %s" % digest)
    print("wrote %s" % dst)


if __name__ == "__main__":
    main()
