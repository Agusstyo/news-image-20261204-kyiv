#!/usr/bin/env python3
"""Deliver the composed entry image to the make.fun output directory.

Stdlib only. Reads entry.png beside this file, validates signature,
dimensions (<=1024x1024) and size (<=1048576 bytes), copies the bytes
identically to $MAKEFUN_OUTPUT_DIR/entry.png (default /output) with a
plain direct write, verifies the copy, and prints a PASS line.
"""
import os
import struct
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024
PNG_SIG = b"\x89PNG\r\n\x1a\n"
JPEG_SIG = b"\xff\xd8\xff"


def png_dimensions(data):
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("PNG header missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def jpeg_dimensions(data):
    i = 2
    n = len(data)
    while i + 4 <= n:
        if data[i] != 0xFF:
            raise ValueError("JPEG marker stream is malformed")
        # skip 0xFF padding bytes that may precede a marker
        j = i + 1
        while j < n and data[j] == 0xFF:
            j += 1
        if j >= n:
            break
        marker = data[j]
        if marker == 0x00 or marker == 0x01 or 0xD0 <= marker <= 0xD9:
            i = j + 1  # standalone marker, no length field
            continue
        if marker in (0xC0, 0xC1, 0xC2):
            if j + 8 > n:
                raise ValueError("JPEG SOF segment truncated")
            height, width = struct.unpack(">HH", data[j + 4:j + 8])
            return width, height
        if j + 3 > n:
            raise ValueError("JPEG segment header truncated")
        seg_len = struct.unpack(">H", data[j + 1:j + 3])[0]
        if seg_len < 2:
            raise ValueError("JPEG segment length is invalid")
        i = j + 1 + seg_len
    raise ValueError("JPEG start-of-frame segment not found")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dst = os.path.join(out_dir, "entry.png")

    try:
        with open(src, "rb") as f:
            data = f.read()
    except OSError as e:
        print(f"FAIL: cannot read {src}: {e}", file=sys.stderr)
        return 1

    size = len(data)
    if size == 0:
        print("FAIL: entry.png is empty", file=sys.stderr)
        return 1
    if size > MAX_BYTES:
        print(f"FAIL: entry.png is {size} bytes, limit is {MAX_BYTES}",
              file=sys.stderr)
        return 1

    try:
        if data.startswith(PNG_SIG):
            width, height = png_dimensions(data)
        elif data.startswith(JPEG_SIG):
            width, height = jpeg_dimensions(data)
        else:
            print("FAIL: entry.png is neither PNG nor JPEG", file=sys.stderr)
            return 1
    except ValueError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1

    if width <= 0 or height <= 0:
        print(f"FAIL: invalid dimensions {width}x{height}", file=sys.stderr)
        return 1
    if width > MAX_DIM or height > MAX_DIM:
        print(f"FAIL: dimensions {width}x{height} exceed {MAX_DIM}x{MAX_DIM}",
              file=sys.stderr)
        return 1

    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(dst, "wb") as f:
            f.write(data)
    except OSError as e:
        print(f"FAIL: cannot write {dst}: {e}", file=sys.stderr)
        return 1

    try:
        with open(dst, "rb") as f:
            copied = f.read()
    except OSError as e:
        print(f"FAIL: cannot re-read {dst}: {e}", file=sys.stderr)
        return 1
    if copied != data:
        print("FAIL: copied bytes differ from source", file=sys.stderr)
        return 1

    print(f"PASS: entry.png {width}x{height}, {size} bytes -> {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
