#!/usr/bin/env python3
"""Wordless Christmas Eve gag, drawn with pure-stdlib raster shapes.

Santa's reindeer is sprawled asleep in the snow, head on a gift, one
harness strap on and the other slipped off, reins sagging to the waiting
sleigh where Santa sits arms-crossed. No words anywhere.
Writes /output/entry.png (1024x1024).
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

NAVY = (24, 32, 72)
INK = (38, 28, 48)
BROWN = (146, 92, 56)
BROWN_D = (112, 66, 38)
CREAM = (246, 224, 188)
RED = (196, 38, 48)
RED_D = (150, 26, 38)
GOLD = (244, 183, 64)
GREEN = (34, 96, 66)
GREEN_D = (22, 70, 50)
SNOW = (238, 244, 252)
SNOW_SH = (196, 214, 240)
PINK = (242, 150, 160)
SKIN = (248, 196, 158)
WHITE = (252, 252, 250)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, c)


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                set_px(x, y, c)


def disc(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, r, wdt, c):
    for y in range(int(cy - r - wdt), int(cy + r + wdt) + 1):
        for x in range(int(cx - r - wdt), int(cx + r + wdt) + 1):
            if abs(math.hypot(x - cx, y - cy) - r) <= wdt / 2:
                set_px(x, y, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], c)


def line(x0, y0, x1, y1, wdt, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
    for i in range(steps + 1):
        t = i / steps
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, wdt / 2, c)


def curve(p0, p1, p2, wdt, c):
    prev = p0
    for i in range(1, 81):
        t = i / 80
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        line(prev[0], prev[1], x, y, wdt, c)
        prev = (x, y)


def outlined_ellipse(cx, cy, rx, ry, c, rot=0.0, ow=7):
    ellipse(cx, cy, rx + ow, ry + ow, INK, rot)
    ellipse(cx, cy, rx, ry, c, rot)


def outlined_poly(pts, c, ow=7):
    poly(pts, c)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        line(a[0], a[1], b[0], b[1], ow, INK)


def sky():
    top, bot = (16, 22, 62), (72, 84, 150)
    for y in range(720):
        t = y / 720
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        span(y, 0, W - 1, c)
    # deterministic stars
    seed = 1234567
    for _ in range(170):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % W
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % 560
        r = 2 if seed % 5 else 3
        disc(x, y, r, (255, 246, 200))
    # crescent moon, top left
    disc(128, 118, 58, (252, 238, 180))
    disc(162, 98, 52, (26, 34, 82))
    # distant hills + snow field
    ellipse(180, 760, 520, 150, (150, 172, 220))
    ellipse(860, 745, 520, 145, (164, 186, 228))
    rect(0, 720, W - 1, H - 1, SNOW)
    ellipse(512, 760, 720, 130, SNOW)
    ellipse(300, 930, 420, 90, SNOW_SH)
    ellipse(820, 960, 380, 80, SNOW_SH)
    ellipse(512, 880, 560, 110, SNOW)


def pine(x, base, s):
    rect(x - 9 * s, base - 85 * s, x + 9 * s, base - 6 * s, (92, 58, 36))
    for i, (wdt, y) in enumerate([(120, 70), (95, 150), (68, 225)]):
        poly([(x - wdt * s, base - y * s), (x + wdt * s, base - y * s),
              (x, base - (y + 130) * s)], GREEN_D if i % 2 else GREEN)
        line(x - wdt * s * 0.7, base - (y + 18) * s,
             x, base - (y + 105) * s, 7 * s, SNOW)
    disc(x, base - 365 * s, 10 * s, GOLD)


def background():
    sky()
    pine(52, 760, 1.05)
    pine(972, 745, 0.95)
    pine(905, 720, 0.62)
    # string of warm bulbs between the edge pines
    cols = [RED, GOLD, (90, 200, 140), (110, 170, 255), PINK]
    for i in range(15):
        t = i / 14
        x = 70 + t * 880
        y = 205 + math.sin(t * math.pi) * 95
        if i:
            pt = (i - 1) / 14
            line(70 + pt * 880, 205 + math.sin(pt * math.pi) * 95, x, y, 4, INK)
        disc(x, y + 14, 11, cols[i % len(cols)])
        disc(x - 3, y + 10, 4, WHITE)


def gift(x, y, wdt, hgt, box, ribbon):
    outlined_poly([(x, y), (x + wdt, y), (x + wdt, y + hgt), (x, y + hgt)], box, 6)
    rect(x + wdt / 2 - 10, y, x + wdt / 2 + 10, y + hgt, ribbon)
    rect(x, y + hgt / 2 - 9, x + wdt, y + hgt / 2 + 9, ribbon)
    ring(x + wdt / 2 - 24, y - 16, 20, 9, ribbon)
    ring(x + wdt / 2 + 24, y - 16, 20, 9, ribbon)


def sleigh_and_santa():
    # gift sack behind Santa
    outlined_ellipse(905, 520, 88, 105, GREEN, 0.25)
    gift(845, 405, 78, 66, (90, 140, 220), GOLD)
    gift(920, 430, 66, 56, PINK, RED)
    # Santa torso rising from the sleigh
    outlined_poly([(752, 640), (762, 478), (862, 452), (905, 640)], RED, 7)
    rect(802, 478, 832, 640, WHITE)          # fur trim
    # beard, face, hat (beard kept above the crossed arms)
    outlined_ellipse(822, 438, 66, 74, WHITE)
    disc(822, 398, 50, SKIN)
    ellipse(822, 452, 52, 52, WHITE)
    # crossed arms over the belly: the waiting tell
    line(768, 528, 882, 572, 36, RED_D)
    line(886, 522, 774, 578, 36, RED)
    disc(770, 580, 18, SKIN); disc(888, 520, 18, SKIN)
    disc(800, 414, 8, INK); disc(838, 414, 8, INK)      # eyes on reindeer
    disc(819, 434, 13, (238, 150, 140))                 # nose
    line(802, 458, 838, 458, 7, INK)                    # flat mouth
    disc(776, 436, 13, PINK); disc(864, 436, 13, PINK)
    # pocket watch dangling from his hand: still waiting
    curve((888, 528), (912, 552), (904, 580), 5, GOLD)
    disc(904, 602, 24, GOLD); disc(904, 602, 18, WHITE)
    line(904, 602, 904, 588, 5, INK); line(904, 602, 915, 608, 5, INK)
    poly([(768, 382), (876, 382), (905, 300), (838, 338), (790, 330)], RED)
    rect(760, 366, 884, 396, WHITE)
    disc(908, 296, 24, WHITE)
    # sleigh body over his legs
    outlined_poly([(665, 610), (975, 585), (945, 720), (720, 745),
                   (665, 685)], RED, 8)
    curve((665, 610), (820, 560), (975, 585), 16, GOLD)
    curve((700, 690), (820, 650), (940, 665), 10, GOLD)
    disc(720, 648, 13, GOLD); disc(820, 632, 13, GOLD); disc(918, 640, 13, GOLD)
    # runners
    curve((640, 800), (800, 838), (985, 800), 14, GOLD)
    curve((640, 800), (612, 762), (640, 728), 14, GOLD)
    line(730, 742, 720, 812, 12, GOLD)
    line(905, 725, 915, 805, 12, GOLD)
    # tapping boot poking out the front, motion arcs
    line(700, 742, 668, 800, 30, INK)
    ellipse(656, 812, 44, 20, INK, -0.25)
    for r in (36, 58):
        for a in range(115, 235, 7):
            t = math.radians(a)
            disc(668 + r * math.cos(t), 800 + r * math.sin(t), 5, GOLD)


def reindeer():
    # soft shadow
    ellipse(430, 845, 340, 52, SNOW_SH)
    # gift used as a pillow
    gift(92, 700, 196, 126, (90, 140, 220), RED)
    # sprawled legs (behind body first)
    line(560, 770, 700, 838, 46, BROWN_D)               # hind leg stretched
    ellipse(722, 846, 40, 22, INK, 0.25)                # hoof
    line(330, 790, 205, 862, 44, BROWN_D)               # front leg stretched
    ellipse(182, 868, 40, 21, INK, -0.2)
    # body, belly-up sprawl
    outlined_ellipse(465, 705, 255, 138, BROWN, -0.06)
    ellipse(465, 748, 185, 88, CREAM, -0.06)
    # raised hind leg, hoof flopped, tangled in a rein loop
    line(605, 645, 648, 505, 48, BROWN)
    line(648, 505, 572, 452, 42, BROWN)
    ellipse(552, 446, 38, 24, INK, -0.5)
    ring(612, 478, 44, 13, RED_D)
    # front leg draped over the belly
    line(360, 700, 300, 800, 44, BROWN)
    ellipse(292, 822, 38, 22, INK, 0.4)
    # tail
    ellipse(688, 612, 28, 17, CREAM, 0.6)
    # antlers behind head
    for sx, lean in [(268, -38), (318, 26)]:
        line(sx, 545, sx + lean, 408, 17, (196, 152, 96))
        line(sx + lean * 0.45, 478, sx + lean - 52, 438, 13, (196, 152, 96))
        line(sx + lean * 0.75, 440, sx + lean + 44, 398, 13, (196, 152, 96))
        line(sx + lean, 408, sx + lean - 30, 362, 12, (196, 152, 96))
    # ear flopped
    ellipse(330, 575, 52, 24, BROWN_D, 0.7)
    ellipse(330, 575, 32, 13, PINK, 0.7)
    # head resting sideways on the gift
    outlined_ellipse(255, 635, 122, 92, BROWN, -0.28)
    ellipse(178, 678, 78, 54, CREAM, -0.28)             # muzzle
    disc(108, 662, 30, RED)                             # the nose
    disc(98, 650, 10, (255, 170, 170))
    curve((238, 612), (268, 632), (300, 610), 9, INK)   # closed eye
    line(292, 636, 306, 646, 6, INK)                    # lash
    disc(292, 662, 20, PINK)                            # blush
    curve((150, 712), (182, 728), (214, 712), 8, INK)   # sleepy smile
    poly([(176, 720), (206, 724), (198, 762), (182, 758)], PINK)  # tongue out
    # harness strap that stayed on: across the chest, bells on it
    poly([(392, 580), (448, 568), (478, 820), (420, 832)], RED)
    line(392, 580, 420, 832, 7, INK); line(448, 568, 478, 820, 7, INK)
    for bx, by in [(424, 640), (436, 712), (448, 782)]:
        disc(bx, by, 19, GOLD); disc(bx - 5, by - 6, 6, WHITE)
    # the strap that slipped off: dangling loop in the snow
    curve((360, 600), (300, 760), (392, 852), 15, RED_D)
    curve((392, 852), (470, 872), (452, 792), 15, RED_D)
    disc(398, 856, 18, GOLD); disc(392, 850, 6, WHITE)
    # slack reins sagging from harness to the sleigh
    curve((452, 610), (580, 790), (688, 648), 11, RED_D)
    curve((452, 650), (565, 845), (692, 690), 11, (120, 30, 40))
    # sleep bubbles rising from the nose (no letters)
    for cx, cy, r in [(150, 560, 20), (196, 486, 30), (262, 392, 44)]:
        ring(cx, cy, r, 7, (190, 220, 255))
        disc(cx - r // 3, cy - r // 3, max(4, r // 5), WHITE)
    # tipped-over alarm clock, ignored
    ring(120, 884, 52, 8, INK)
    disc(120, 884, 48, WHITE)
    disc(120, 884, 7, INK)
    line(120, 884, 120, 850, 8, INK)
    line(120, 884, 146, 896, 8, INK)
    disc(76, 838, 20, GOLD); disc(164, 838, 20, GOLD)
    for r in (66, 84):
        for a in range(222, 322, 16):
            t = math.radians(a)
            disc(120 + r * math.cos(t), 884 + r * math.sin(t), 5, GOLD)


def foreground():
    # falling snow, a few soft drifts
    seed = 987654
    for _ in range(130):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % W
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % H
        disc(x, y, 4 if seed % 4 else 6, WHITE)
    ellipse(120, 1040, 320, 70, SNOW)
    ellipse(910, 1046, 340, 72, SNOW)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def main():
    background()
    sleigh_and_santa()
    reindeer()
    foreground()
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
