"""A golden retriever, a murdered sofa cushion, total innocence.

Pure standard library: a tiny scanline rasterizer paints the cartoon
into a bytearray and wraps it as a 1024x1024 PNG with zlib/struct.
"""

import math
import os
import struct
import zlib

W = H = 1024
canvas = bytearray(W * H * 3)

# Palette: warm room, teal sofa, golden dog, cream stuffing.
WALL = (243, 226, 196)
WALL_SHADE = (233, 210, 172)
FLOOR = (176, 124, 82)
FLOOR_LINE = (150, 102, 64)
SOFA = (46, 116, 120)
SOFA_DARK = (33, 88, 94)
SOFA_LIGHT = (70, 142, 146)
CUSHION = (224, 122, 74)
CUSHION_DARK = (196, 96, 54)
HOLE = (74, 44, 34)
FLUFF = (252, 246, 232)
FLUFF_SHADE = (232, 218, 192)
GOLD = (232, 170, 84)
GOLD_DARK = (198, 132, 56)
GOLD_LIGHT = (248, 205, 138)
CREAM = (253, 238, 210)
INK = (58, 40, 30)
NOSE = (66, 44, 40)
PINK = (238, 150, 150)
WHITE = (255, 255, 255)


def span(y, x0, x1, color):
    """Fill one horizontal run of pixels, clipped to the canvas."""
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    row = y * W * 3
    canvas[row + x0 * 3: row + (x1 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def outlined_ellipse(cx, cy, rx, ry, fill, line=INK, grow=7):
    ellipse(cx, cy, rx + grow, ry + grow, line)
    ellipse(cx, cy, rx, ry, fill)


def polygon(points, color):
    """Scanline-fill a simple polygon given as (x, y) vertices."""
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        hits = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if y1 == y2:
                continue
            if min(y1, y2) <= y < max(y1, y2):
                hits.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        for i in range(0, len(hits) - 1, 2):
            span(y, hits[i], hits[i + 1], color)


def thick_line(x0, y0, x1, y1, width, color):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)


def arc(cx, cy, rx, ry, start_deg, end_deg, width, color):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            thick_line(prev[0], prev[1], p[0], p[1], width, color)
        prev = p


def fluff_puff(cx, cy, r):
    """One cloud of cushion stuffing: shaded base, bright top."""
    for dx, dy, rr in ((-0.55, 0.18, 0.62), (0.0, 0.3, 0.72),
                       (0.55, 0.18, 0.62), (-0.3, -0.25, 0.6),
                       (0.32, -0.28, 0.62), (0.0, -0.05, 0.78)):
        circle(cx + dx * r, cy + dy * r + 5, rr * r, FLUFF_SHADE)
    for dx, dy, rr in ((-0.55, 0.18, 0.62), (0.0, 0.3, 0.72),
                       (0.55, 0.18, 0.62), (-0.3, -0.25, 0.6),
                       (0.32, -0.28, 0.62), (0.0, -0.05, 0.78)):
        circle(cx + dx * r, cy + dy * r, rr * r, FLUFF)


def paint_room():
    rect(0, 0, W - 1, 726, WALL)
    rect(0, 700, W - 1, 726, WALL_SHADE)          # skirting shadow
    rect(0, 727, W - 1, H - 1, FLOOR)
    for y in (782, 848, 922):                     # floorboards
        rect(0, y, W - 1, y + 5, FLOOR_LINE)
    # A crooked picture frame: even the wall looks suspicious.
    polygon([(120, 92), (330, 78), (338, 238), (128, 252)], INK)
    polygon([(136, 106), (316, 94), (322, 226), (142, 238)], CREAM)
    circle(228, 150, 34, CUSHION)
    polygon([(150, 232), (220, 158), (262, 206), (292, 176), (316, 224)],
            SOFA)


def paint_sofa():
    # Backrest and arms, with a darker outline pass first.
    rect(84, 318, 940, 660, INK)
    rect(96, 330, 928, 648, SOFA)
    rect(96, 330, 928, 372, SOFA_LIGHT)
    for x in (392, 632):                          # backrest seams
        rect(x, 336, x + 8, 560, SOFA_DARK)
    rect(60, 452, 196, 742, INK)                  # left arm
    rect(72, 464, 184, 730, SOFA)
    ellipse(128, 470, 58, 30, SOFA_LIGHT)
    rect(828, 452, 964, 742, INK)                 # right arm
    rect(840, 464, 952, 730, SOFA)
    ellipse(896, 470, 58, 30, SOFA_LIGHT)
    # Seat cushions: left one smug and intact, right one exploded.
    rect(196, 566, 500, 700, INK)
    rect(208, 578, 488, 688, CUSHION)
    rect(208, 578, 488, 606, (238, 146, 96))
    polygon([(524, 578), (816, 566), (828, 688), (512, 700)], INK)
    polygon([(536, 588), (804, 578), (814, 678), (526, 688)], CUSHION)
    # The crime scene: a torn hole with stuffing bursting out.
    ellipse(672, 632, 128, 52, HOLE)
    polygon([(560, 612), (640, 576), (612, 640), (700, 588),
             (706, 656), (792, 606), (760, 672), (620, 684)], HOLE)
    for cx, cy, r in ((600, 618, 38), (680, 600, 44), (750, 622, 38),
                      (646, 652, 34), (722, 656, 32)):
        fluff_puff(cx, cy, r)
    # Shreds of orange fabric still clinging to the tear.
    for tri in (((566, 600), (616, 578), (596, 622)),
                ((736, 584), (788, 600), (752, 628)),
                ((640, 664), (700, 642), (692, 682))):
        polygon(list(tri), CUSHION_DARK)
        polygon([(x, y + 4) for x, y in tri], CUSHION)
    # A flap of cushion fabric hanging by a thread.
    polygon([(782, 640), (846, 676), (820, 748), (764, 700)], CUSHION_DARK)
    thick_line(782, 640, 764, 700, 6, INK)


def paint_scattered_fluff():
    # Evidence everywhere: sofa, floor, mid-air.
    for cx, cy, r in ((238, 540, 40), (330, 612, 34), (452, 548, 30),
                      (150, 812, 62), (300, 884, 74), (470, 936, 66),
                      (660, 920, 78), (836, 856, 70), (922, 948, 58),
                      (96, 936, 52), (560, 830, 44), (780, 768, 40),
                      (880, 300, 30), (760, 210, 24), (150, 330, 26),
                      (918, 150, 20), (420, 180, 18)):
        fluff_puff(cx, cy, r)


def paint_dog():
    cx = 430  # sits left of the wreckage, posing for the portrait
    # Tail curled around the side, tip thumping with pride.
    arc(cx - 168, 806, 96, 62, 95, 300, 44, INK)
    arc(cx - 168, 806, 96, 62, 95, 300, 32, GOLD)
    circle(cx - 238, 742, 30, GOLD_LIGHT)
    # Haunches and proud chest.
    outlined_ellipse(cx - 118, 800, 104, 92, GOLD)
    outlined_ellipse(cx + 118, 800, 104, 92, GOLD)
    outlined_ellipse(cx, 700, 150, 168, GOLD)
    ellipse(cx, 724, 96, 128, GOLD_LIGHT)         # chest blaze
    # Front legs planted straight, paws side by side like a statue.
    for dx in (-58, 58):
        rect(cx + dx - 34, 716, cx + dx + 34, 884, INK)
        rect(cx + dx - 26, 716, cx + dx + 26, 884, GOLD)
        outlined_ellipse(cx + dx, 896, 52, 30, GOLD_LIGHT, grow=6)
        for toe in (-18, 18):
            thick_line(cx + dx + toe, 884, cx + dx + toe, 906, 5, INK)
    # Head held high. Ears first so they tuck behind the skull.
    outlined_ellipse(cx - 138, 430, 56, 118, GOLD_DARK)
    outlined_ellipse(cx + 138, 430, 56, 118, GOLD_DARK)
    outlined_ellipse(cx, 408, 148, 132, GOLD)
    ellipse(cx, 340, 104, 66, GOLD_LIGHT)         # forehead sheen
    # Muzzle, nose and the smallest possible innocent smile.
    outlined_ellipse(cx, 486, 84, 58, CREAM, grow=6)
    outlined_ellipse(cx, 452, 34, 24, NOSE, grow=5)
    ellipse(cx - 11, 444, 11, 7, WHITE)
    thick_line(cx, 476, cx, 500, 6, INK)
    arc(cx - 26, 496, 27, 18, 15, 120, 6, INK)
    arc(cx + 26, 496, 27, 18, 60, 165, 6, INK)
    # Eyes glancing hard toward the cushion: never seen it before.
    for dx in (-62, 62):
        outlined_ellipse(cx + dx, 396, 30, 36, WHITE, grow=5)
        circle(cx + dx + 15, 392, 14, INK)        # pupils slid sideways
        circle(cx + dx + 20, 386, 5, WHITE)
        arc(cx + dx, 344, 34, 16, 200, 335, 9, INK)  # raised brows
    # Rosy cheeks and one incriminating tuft on top of the head.
    ellipse(cx - 112, 472, 26, 16, PINK)
    ellipse(cx + 112, 472, 26, 16, PINK)
    fluff_puff(cx + 34, 272, 34)
    fluff_puff(cx - 150, 852, 30)                 # fluff on the paw, too


def paint():
    paint_room()
    paint_sofa()
    paint_scattered_fluff()
    paint_dog()
    fluff_puff(612, 760, 38)                      # last puff, front row


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += canvas[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    paint()
    data = png_bytes()
    if len(data) > 1024 * 1024:
        raise ValueError(f"PNG is {len(data)} bytes, over 1 MiB")
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(data)
    print(f"wrote /output/entry.png ({len(data)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
