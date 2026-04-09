#!/usr/bin/env python3
"""Extract payload written by png_lsb_embed.py from PNG red-channel LSB."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

MAGIC = b"ZSTG"


def _bits_to_bytes(bits: list[int]) -> bytes:
    out = bytearray()
    for i in range(0, len(bits), 8):
        b = 0
        chunk = bits[i : i + 8]
        if len(chunk) < 8:
            break
        for bit in chunk:
            b = (b << 1) | bit
        out.append(b)
    return bytes(out)


def extract_text(path: Path, encoding: str) -> str:
    img = Image.open(path).convert("RGBA")
    w, h = img.size
    px = img.load()

    bits: list[int] = []
    for y in range(h):
        for x in range(w):
            r, _, _, _ = px[x, y]
            bits.append(r & 1)

    raw = _bits_to_bytes(bits)
    if len(raw) < 8 or raw[:4] != MAGIC:
        raise ValueError("magic not found in red-channel LSB")

    n = int.from_bytes(raw[4:8], "little")
    end = 8 + n
    if end > len(raw):
        raise ValueError("payload length exceeds available data")

    return raw[8:end].decode(encoding)


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract text from PNG red-channel LSB")
    parser.add_argument("image", type=Path, help="PNG image path")
    parser.add_argument("--encoding", default="utf-8", help="text encoding (default: utf-8)")
    args = parser.parse_args()

    text = extract_text(args.image, args.encoding)
    print(text)


if __name__ == "__main__":
    main()
