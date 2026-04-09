#!/usr/bin/env python3
"""Embed arbitrary text into PNG so zsteg can detect it easily.

Design choice:
- 1 bit per pixel
- Red channel LSB
- Row-major order (x then y)

This maps well to common zsteg scans such as:
    zsteg out.png
    zsteg out.png -E b1,r,lsb,xy
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image

MAGIC = b"ZSTG"


def _bytes_to_bits(data: bytes) -> list[int]:
    bits: list[int] = []
    for byte in data:
        for shift in range(7, -1, -1):
            bits.append((byte >> shift) & 1)
    return bits


def _build_payload(text: str, encoding: str) -> bytes:
    body = text.encode(encoding)
    length = len(body).to_bytes(4, "little")
    return MAGIC + length + body


def _new_carrier(min_pixels: int) -> Image.Image:
    side = max(64, math.ceil(math.sqrt(min_pixels)))
    return Image.new("RGBA", (side, side), (120, 170, 210, 255))


def embed_text(input_png: Path | None, output_png: Path, text: str, encoding: str) -> None:
    payload = _build_payload(text, encoding)
    bits = _bytes_to_bits(payload)

    if input_png is None:
        img = _new_carrier(len(bits))
    else:
        img = Image.open(input_png).convert("RGBA")

    w, h = img.size
    capacity = w * h
    if len(bits) > capacity:
        raise ValueError(
            f"carrier too small: need {len(bits)} pixels (bits), have {capacity}."
        )

    pixels = img.load()
    idx = 0
    for y in range(h):
        for x in range(w):
            if idx >= len(bits):
                break
            r, g, b, a = pixels[x, y]
            r = (r & 0xFE) | bits[idx]
            pixels[x, y] = (r, g, b, a)
            idx += 1
        if idx >= len(bits):
            break

    img.save(output_png, format="PNG")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Embed text into PNG red-channel LSB for easy zsteg detection"
    )
    parser.add_argument("text", help="text to embed")
    parser.add_argument("-i", "--input", type=Path, default=None, help="input PNG carrier")
    parser.add_argument("-o", "--output", type=Path, required=True, help="output PNG path")
    parser.add_argument("--encoding", default="utf-8", help="text encoding (default: utf-8)")
    args = parser.parse_args()

    if args.input is not None and not args.input.exists():
        raise SystemExit(f"input png not found: {args.input}")

    try:
        embed_text(args.input, args.output, args.text, args.encoding)
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(f"embed failed: {exc}") from exc

    print(f"ok: wrote {args.output}")
    print("try: zsteg <output.png>")
    print("or : zsteg <output.png> -E b1,r,lsb,xy")


if __name__ == "__main__":
    main()
