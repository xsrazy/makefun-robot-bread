#!/usr/bin/env python3
"""Perfectly Imperfect Sourdough: write the entry image to /output/entry.png.

The entry is a single original 1024x1024 image of a tiny flour-dusted
kitchen robot proudly counterbalancing a hilariously lopsided sourdough
loaf. The image ships in this repository as entry.jpg (JPEG bytes); this
program copies it to /output/entry.png, which the bounty gate accepts as
a whole PNG or JPEG image.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.jpg")
DESTINATION = "/output/entry.png"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1_048_576


def jpeg_size(data):
    """Return (width, height) parsed from JPEG SOF markers, or None."""
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = struct.unpack(">H", data[i + 5 : i + 7])[0]
            width = struct.unpack(">H", data[i + 7 : i + 9])[0]
            return (width, height)
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    return None


def main():
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        sys.exit(f"entry image is {len(data)} bytes, over the {MAX_BYTES} limit")
    size = jpeg_size(data)
    if size != EXPECTED_SIZE:
        sys.exit(f"entry image is {size}, expected {EXPECTED_SIZE}")
    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    # Write the validated bytes directly so the output is byte-identical
    # to the checked source image, then make it readable by every user
    # (the collector runs as a different user than this program).
    with open(DESTINATION, "wb") as fh:
        fh.write(data)
    os.chmod(DESTINATION, 0o644)
    print(f"wrote {DESTINATION}: {size[0]}x{size[1]}, {len(data)} bytes")


if __name__ == "__main__":
    main()
