#!/usr/bin/env python3
"""Generate minimal gray placeholder icons for UncivGray mod."""
import os
import struct
import zlib

BASE = os.path.dirname(os.path.abspath(__file__))
IMAGES = os.path.join(BASE, "Images")


def write_png(path: str, width: int, height: int, r: int, g: int, b: int, a: int = 255) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    row = bytes([r, g, b, a] * width)
    raw = b"".join(b"\x00" + row for _ in range(height))
    compressed = zlib.compress(raw, 9)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", compressed) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def ring_icon(path: str, outer=(64, 64, 64), inner=(192, 192, 192)) -> None:
    size = 100
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pixels = []
    cx, cy, r_outer, r_inner = size / 2, size / 2, size / 2 - 2, size / 2 - 18
    for y in range(size):
        row = b"\x00"
        for x in range(size):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d <= r_inner:
                row += bytes(inner + (255,))
            elif d <= r_outer:
                row += bytes(outer + (255,))
            else:
                row += b"\x00\x00\x00\x00"
        pixels.append(row)
    raw = b"".join(pixels)
    compressed = zlib.compress(raw, 9)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", compressed) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


icons = {
    "UnitIcons/Gray Guard.png": (140, 140, 140),
    "BuildingIcons/Gray Hall.png": (110, 110, 110),
    "ImprovementIcons/Farm.png": (100, 130, 100),
    "ImprovementIcons/Road.png": (90, 90, 90),
    "ResourceIcons/Gray Ore.png": (80, 80, 100),
    "TechIcons/Gray Science.png": (120, 120, 160),
    "PolicyIcons/Gray Unity.png": (150, 150, 150),
    "PolicyIcons/Gray Code.png": (130, 130, 130),
    "ReligionIcons/Grayism.png": (160, 160, 180),
    "SpecialistIcons/Gray Worker.png": (115, 115, 115),
    "UnitPromotionIcons/Gray Discipline.png": (125, 125, 125),
    "StatIcons/Faith.png": (170, 170, 190),
}

for rel, color in icons.items():
    write_png(os.path.join(IMAGES, rel), 200, 200, *color)

ring_icon(os.path.join(IMAGES, "NationIcons/Gray Republic.png"))
print("Generated", len(icons) + 1, "icons in", IMAGES)
