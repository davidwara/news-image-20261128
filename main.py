#!/usr/bin/env python3
"""
Publish entry.png for the make.fun "news-image-20261128" bounty.

The program does one thing: it checks that the image sitting next to this
script is a well-formed 1024x1024 PNG of at most 1 MiB, and copies those
exact bytes to <MAKEFUN_OUTPUT_DIR>/entry.png.

The grader runs this file as `python3 -P -s /bot/main.py` with the working
directory set to `/`, so the image path is derived from this file's own
location and never from os.getcwd(). Standard library only.
"""

import os
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
SIDE = 1024

# resolved from __file__ so cwd does not matter
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")


def abort(message):
    sys.stderr.write("entry.png rejected: %s\n" % message)
    raise SystemExit(1)


def read_chunks(blob):
    """Walk the PNG chunk stream: (type, payload) pairs, IEND included."""
    if not blob.startswith(PNG_SIGNATURE):
        abort("missing PNG signature")
    # a PNG always ends with the 12-byte empty IEND chunk (length, type, CRC)
    if blob[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82":
        abort("stream does not end with IEND")

    chunks = []
    offset = len(PNG_SIGNATURE)
    while offset + 12 <= len(blob):
        (length,) = struct.unpack(">I", blob[offset:offset + 4])
        kind = blob[offset + 4:offset + 8]
        end = offset + 8 + length + 4  # length + type + data + CRC
        if end > len(blob):
            abort("truncated %r chunk" % kind.decode("latin-1"))
        if not kind.isalpha():
            abort("chunk type is not alphabetic")
        chunks.append((kind, blob[offset + 8:offset + 8 + length]))
        offset = end
        if kind == b"IEND":
            break

    if not chunks:
        abort("no chunks")
    if offset != len(blob):
        abort("%d unexpected trailing bytes" % (len(blob) - offset))
    return chunks


def validate(blob):
    if len(blob) > MAX_BYTES:
        abort("%d bytes is over the 1 MiB limit" % len(blob))

    chunks = read_chunks(blob)
    if chunks[0][0] != b"IHDR":
        abort("first chunk is %r, not IHDR" % chunks[0][0].decode("latin-1"))
    if chunks[-1][0] != b"IEND":
        abort("last chunk is not IEND")

    header = chunks[0][1]
    if len(header) != 13:
        abort("IHDR payload is %d bytes, expected 13" % len(header))
    width, height, depth, colour, compression, filtering, interlace = struct.unpack(
        ">IIBBBBB", header
    )
    if (width, height) != (SIDE, SIDE):
        abort("image is %dx%d, expected %dx%d" % (width, height, SIDE, SIDE))
    if depth not in (1, 2, 4, 8, 16):
        abort("bad bit depth %d" % depth)
    if colour not in (0, 2, 3, 4, 6):
        abort("bad colour type %d" % colour)
    if compression != 0 or filtering != 0 or interlace not in (0, 1):
        abort("bad IHDR method fields")
    if not any(kind == b"IDAT" for kind, _ in chunks):
        abort("no IDAT chunk")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        sys.stderr.write(
            "MAKEFUN_OUTPUT_DIR is not set; refusing to guess where to write.\n"
        )
        raise SystemExit(1)

    if not os.path.isfile(SOURCE):
        abort("no such file: %s" % SOURCE)

    with open(SOURCE, "rb") as handle:
        blob = handle.read()

    validate(blob)

    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    tmp = target + ".part"
    with open(tmp, "wb") as handle:
        handle.write(blob)
    os.replace(tmp, target)

    with open(target, "rb") as handle:
        written = handle.read()
    if written != blob:
        abort("copy at %s does not match the source" % target)

    sys.stdout.write(
        "wrote %s (%d bytes, %dx%d)\n" % (target, len(written), SIDE, SIDE)
    )


if __name__ == "__main__":
    main()
