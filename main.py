#!/usr/bin/env python3
"""Moonmist Car Perfume, No. 11 - a program-drawn shopfront.

The shop building is itself a giant car-perfume diffuser: a teal glass
vessel with a gold cap, a glowing amber ring, a ribbed base, scent mist
curling from the top, little cars and perfume bottles in the windows,
and the shop name on the sign with its number beside the door.
Pure standard library, deterministic, 600x800 portrait PNG.
"""
import math
import os
import struct
import zlib

W, H, SS = 600, 800, 2
PW, PH = W * SS, H * SS
px = bytearray(PW * PH * 3)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def put(x, y, c, alpha=1.0):
    x, y = int(x * SS), int(y * SS)
    if 0 <= x < PW and 0 <= y < PH:
        i = (y * PW + x) * 3
        if alpha >= 1.0:
            px[i:i + 3] = bytes(c)
        else:
            for k in range(3):
                px[i + k] = int(px[i + k] * (1 - alpha) + c[k] * alpha)


def rect(x0, y0, x1, y1, c, alpha=1.0):
    for y in range(int(y0 * SS), int(y1 * SS)):
        if not 0 <= y < PH:
            continue
        for x in range(int(x0 * SS), int(x1 * SS)):
            if 0 <= x < PW:
                i = (y * PW + x) * 3
                if alpha >= 1.0:
                    px[i:i + 3] = bytes(c)
                else:
                    for k in range(3):
                        px[i + k] = int(px[i + k] * (1 - alpha) + c[k] * alpha)


def ellipse(cx, cy, rx, ry, c, alpha=1.0):
    for y in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        if not 0 <= y < PH:
            continue
        dy = (y / SS - cy) / ry
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        for x in range(int((cx - dx) * SS), int((cx + dx) * SS) + 1):
            if 0 <= x < PW:
                i = (y * PW + x) * 3
                if alpha >= 1.0:
                    px[i:i + 3] = bytes(c)
                else:
                    for k in range(3):
                        px[i + k] = int(px[i + k] * (1 - alpha) + c[k] * alpha)


def circle(cx, cy, r, c, alpha=1.0):
    ellipse(cx, cy, r, r, c, alpha)


def poly(pts, c, alpha=1.0):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(nodes[i], y, nodes[i + 1], y + 1 / SS, c, alpha)


def line(x0, y0, x1, y1, w, c, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c, alpha)


def rrect(x0, y0, x1, y1, r, c, alpha=1.0):
    rect(x0 + r, y0, x1 - r, y1, c, alpha)
    rect(x0, y0 + r, x1, y1 - r, c, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c, alpha)


def arch(x0, y0, x1, y1, c, alpha=1.0):
    """Rectangle with a semicircular top."""
    r = (x1 - x0) / 2
    ellipse((x0 + x1) / 2, y0 + r, r, r, c, alpha)
    rect(x0, y0 + r, x1, y1, c, alpha)


FONT = {
    'A': ".###.#...##...#######...##...##...#", 'B': "####.#...##...#####.#...##...#####.",
    'C': ".####" "#...." "#...." "#...." "#...." "#...." ".####",
    'D': "####.#...##...##...##...##...#####.",
    'E': "#####" "#...." "#...." "####." "#...." "#...." "#####",
    'F': "#####" "#...." "#...." "####." "#...." "#...." "#....",
    'G': ".####....#....#.###.#...##...#.###.", 'H': "#...##...##...#######...##...##...#",
    'I': "#####..#....#....#....#....#..#####", 'J': "..###...#....#....#....#.#..#..##..",
    'K': "#...#" "#..#." "#.#.." "##..." "#.#.." "#..#." "#...#",
    'L': "#....#....#....#....#....#....#####",
    'M': "#...###.###.#.##.#.##...##...##...#",
    'N': "#...#" "##..#" "#.#.#" "#..##" "#...#" "#...#" "#...#",
    'O': ".###.#...##...##...##...##...#.###.", 'P': "####.#...##...#####.#....#....#....",
    'Q': ".###.#...##...##...##.#.##..#..##.#", 'R': "####.#...##...#####.#.#..#..#.#...#",
    'S': ".####" "#...." "#...." ".###." "....#" "....#" "####.",
    'T': "#####..#....#....#....#....#....#..",
    'U': "#...##...##...##...##...##...#.###.", 'V': "#...##...##...##...#.#.#..#.#...#..",
    'W': "#...##...##...##.#.##.#.###.###...#", 'X': "#...#.#.#..#.#...#...#.#..#.#.#...#",
    'Y': "#...##...#.#.#...#....#....#....#..", 'Z': "#####....#...#...#...#...#....#####",
    '0': ".###.#..###.#.###..##...##...#.###.", '1': "..#...##....#....#....#....#..#####",
    '2': ".###." "#...#" "....#" "...#." "..#.." ".#..." "#####",
    '3': "#####" "....#" "...#." "..##." "....#" "#...#" ".###.",
    '4': "...#...##..#.#.#..#.#####...#....#.",
    '5': "#####" "#...." "####." "....#" "....#" "#...#" ".###.",
    '6': ".###." "#...." "#...." "####." "#...#" "#...#" ".###.",
    '7': "#####....#...#....#...#....#....#..",
    '8': ".###.#...##...#.###.#...##...#.###.", '9': ".###.#...##...#.####....#....#.###.",
    '&': ".##..#..#.#.#...#...#.#.#.#..#.##.#",
    '-': "....." "....." "....." "#####" "....." "....." ".....",
    '.': "....." "....." "....." "....." "....." ".##.." ".##..",
    ' ': "...................................",
}


def text(s, cx, y, scale, c, spacing=1.35):
    w = len(s) * 5 * scale * spacing - 5 * scale * (spacing - 1)
    x = cx - w / 2
    for ch in s.upper():
        g = FONT.get(ch, FONT[' '])
        for row in range(7):
            for col in range(5):
                if g[row * 5 + col] == '#':
                    rect(x + col * scale, y + row * scale,
                         x + (col + 1) * scale, y + (row + 1) * scale, c)
        x += 5 * scale * spacing
    return w


def star(cx, cy, r, c, alpha=1.0):
    poly([(cx, cy - r), (cx + r * .22, cy - r * .22), (cx + r, cy),
          (cx + r * .22, cy + r * .22), (cx, cy + r),
          (cx - r * .22, cy + r * .22), (cx - r, cy),
          (cx - r * .22, cy - r * .22)], c, alpha)


def bottle(cx, base, s, body, cap):
    """A little perfume bottle standing on `base`."""
    rrect(cx - 11 * s, base - 30 * s, cx + 11 * s, base, 6 * s, body)
    rect(cx - 4 * s, base - 38 * s, cx + 4 * s, base - 30 * s, cap)
    circle(cx, base - 42 * s, 6 * s, cap)
    rect(cx - 7 * s, base - 22 * s, cx - 4 * s, base - 6 * s, (255, 255, 255), .55)
    circle(cx, base - 15 * s, 4.5 * s, (255, 244, 214))


def little_car(cx, base, s, body):
    """A tiny car in profile, wheels on `base`."""
    poly([(cx - 52 * s, base - 12 * s), (cx - 46 * s, base - 26 * s),
          (cx - 24 * s, base - 30 * s), (cx - 14 * s, base - 46 * s),
          (cx + 16 * s, base - 46 * s), (cx + 30 * s, base - 30 * s),
          (cx + 50 * s, base - 24 * s), (cx + 54 * s, base - 12 * s)], body)
    poly([(cx - 10 * s, base - 42 * s), (cx + 12 * s, base - 42 * s),
          (cx + 22 * s, base - 31 * s), (cx - 18 * s, base - 31 * s)],
         (190, 235, 245))
    line(cx + 1 * s, base - 42 * s, cx + 1 * s, base - 31 * s, 3 * s, body)
    for wx in (cx - 32 * s, cx + 34 * s):
        circle(wx, base - 9 * s, 10 * s, (38, 30, 52))
        circle(wx, base - 9 * s, 4.5 * s, (240, 220, 180))
    circle(cx + 50 * s, base - 19 * s, 4 * s, (255, 226, 140))
    circle(cx - 49 * s, base - 19 * s, 3.5 * s, (255, 120, 110))


def draw():
    # ---- dusk sky -------------------------------------------------------
    top, mid, low = (27, 18, 64), (92, 44, 116), (255, 154, 122)
    for y in range(0, 700):
        c = mix(top, mid, y / 420) if y < 420 else mix(mid, low, (y - 420) / 280)
        rect(0, y, W, y + 1, c)
    for i in range(90):  # deterministic stars
        x = (i * 173 + 41) % 600
        y = (i * 97 + 23) % 360
        star(x, y, 2.2 if i % 5 else 3.6, (255, 240, 200), .85)
    circle(84, 92, 34, (255, 238, 190))          # moon
    circle(102, 80, 30, (34, 22, 72))
    for cx, cy, rx in ((120, 210, 90), (500, 170, 105), (455, 300, 80)):
        ellipse(cx, cy, rx, 20, (255, 183, 168), .35)
        ellipse(cx + 30, cy - 14, rx * .6, 16, (255, 205, 190), .3)

    # ---- scent mist curling from the cap --------------------------------
    for i in range(26):
        t = i / 25
        cx = 300 + math.sin(t * 5.2) * 62 * t
        cy = 128 - t * 92
        r = 13 + t * 30
        circle(cx, cy, r, mix((255, 214, 170), (255, 170, 205), t), .16 + .2 * (1 - t))
    for cx, cy, r in ((238, 58, 9), (372, 44, 11), (322, 96, 7), (262, 118, 6)):
        star(cx, cy, r, (255, 226, 140))

    # ---- the diffuser building ------------------------------------------
    ink = (42, 28, 62)
    # gold cap / roof
    poly([(228, 196), (252, 138), (348, 138), (372, 196)], (232, 164, 62))
    poly([(228, 196), (252, 138), (300, 138), (300, 196)], (248, 190, 86))
    for x in range(248, 356, 18):
        line(x, 146, x - 6, 192, 4, (196, 124, 44), .7)
    rrect(216, 188, 384, 208, 9, (176, 108, 40))
    circle(300, 128, 13, (255, 205, 96))
    circle(300, 128, 6, (255, 240, 190))

    # glass vessel body
    for y in range(252, 572):
        t = (y - 252) / 320
        wdt = 196 - 26 * math.sin(min(1, t * 1.6) * math.pi / 2) if t < .62 else 170 + (t - .62) * 40
        rect(300 - wdt, y, 300 + wdt, y + 1,
             mix((38, 150, 158), (16, 92, 118), t))
    ellipse(300, 262, 196, 26, (64, 178, 178))
    rect(140, 300, 166, 540, (255, 255, 255), .20)     # glass highlight
    rect(448, 320, 462, 520, (255, 255, 255), .12)

    # sign board across the shoulders
    rrect(96, 196, 504, 286, 26, ink)
    rrect(106, 206, 494, 276, 20, (255, 243, 214))
    text("MOONMIST", 300, 210, 6.1, (70, 34, 92))
    text("CAR PERFUME", 300, 256, 2.3, (176, 72, 44), spacing=1.8)
    star(128, 241, 11, (232, 164, 62))
    star(472, 241, 11, (232, 164, 62))

    # glowing amber ring at the seam
    for i in range(5):
        rrect(112 - i * 3, 560 - i * 2, 488 + i * 3, 588 + i * 2, 14,
              (255, 166, 66), .16)
    rrect(112, 560, 488, 588, 13, (255, 176, 72))
    rrect(112, 566, 488, 578, 6, (255, 224, 150))

    # ribbed base
    rrect(104, 588, 496, 702, 16, (74, 42, 96))
    for x in range(122, 486, 22):
        line(x, 596, x, 694, 7, (104, 64, 132))
        line(x + 8, 596, x + 8, 694, 2.5, (52, 30, 76))

    # ---- windows with cars and bottles ----------------------------------
    for wx0 in (132, 356):
        arch(wx0, 316, wx0 + 112, 548, ink)
        arch(wx0 + 8, 324, wx0 + 104, 540, (255, 196, 110))
        arch(wx0 + 8, 324, wx0 + 104, 430, (255, 216, 140))
        # shelf of bottles
        rect(wx0 + 14, 452, wx0 + 98, 458, (140, 84, 58))
        bottle(wx0 + 32, 452, .62, (226, 92, 120), (255, 205, 96))
        bottle(wx0 + 58, 452, .78, (64, 170, 170), (255, 205, 96))
        bottle(wx0 + 84, 452, .58, (150, 104, 220), (255, 205, 96))
        # display platform + car
        ellipse(wx0 + 56, 532, 48, 9, (196, 124, 74))
        little_car(wx0 + 56, 530, .82, (214, 64, 84) if wx0 < 300 else (52, 116, 196))
        # scent curls above the car
        for i in range(7):
            t = i / 6
            circle(wx0 + 56 + math.sin(t * 6) * 16, 478 - t * 34,
                   5 + t * 6, (255, 255, 255), .35)
        line(wx0 + 56, 330, wx0 + 56, 540, 5, ink)

    # ---- arched door, awning, number ------------------------------------
    arch(252, 372, 348, 702, ink)
    arch(261, 381, 339, 702, (122, 52, 92))
    arch(272, 394, 328, 560, (255, 204, 120))
    little_car(300, 548, .52, (255, 170, 60))
    for i in range(6):
        t = i / 5
        circle(300 + math.sin(t * 6) * 12, 512 - t * 52, 4 + t * 6,
               (255, 255, 255), .4)
    line(300, 394, 300, 560, 5, ink)
    rect(261, 560, 339, 702, (96, 40, 76))
    rect(261, 560, 339, 572, (255, 176, 72))
    circle(326, 628, 7, (255, 205, 96))                # knob
    rrect(272, 584, 328, 612, 8, (255, 243, 214))
    text("OPEN", 300, 590, 2.2, (160, 60, 80), spacing=1.5)
    # striped scalloped awning
    for i in range(8):
        x0 = 236 + i * 16
        c = (226, 84, 96) if i % 2 == 0 else (255, 243, 214)
        poly([(x0, 404), (x0 + 16, 404), (x0 + 20, 438), (x0 - 4, 438)], c)
        circle(x0 + 8, 438, 8, c)
    line(232, 404, 368, 404, 7, ink)
    # big number plaque beside the door
    circle(392, 640, 34, ink)
    circle(392, 640, 28, (255, 243, 214))
    text("11", 392, 616, 4.2, (160, 60, 80), spacing=1.25)
    text("NO", 392, 650, 1.6, (120, 70, 90), spacing=1.4)
    # hanging bottle sign on the left of the door
    line(196, 600, 232, 600, 6, ink)
    line(214, 600, 214, 618, 4, ink)
    bottle(214, 676, 1.15, (64, 170, 170), (255, 205, 96))

    # bunting from sign to base corners
    for side in (-1, 1):
        for i in range(9):
            t = i / 8
            x = 300 + side * (196 - t * 8)
            y = 292 + t * 250 + math.sin(t * math.pi) * 16
            c = [(226, 84, 96), (255, 196, 92), (84, 190, 180),
                 (168, 124, 232)][i % 4]
            poly([(x - 11, y), (x + 11, y), (x, y + 24)], c)

    # ---- pavement ---------------------------------------------------------
    rect(0, 702, W, 800, (88, 70, 104))
    rect(0, 702, W, 716, (168, 138, 158))
    for i in range(7):
        line(i * 100 - 60, 800, 300 + (i - 3) * 62, 716, 4, (66, 52, 84))
    for y, wdt in ((738, 4), (768, 5)):
        line(0, y, W, y, wdt, (66, 52, 84))
    ellipse(300, 714, 235, 16, (40, 26, 58), .45)      # building shadow
    # warm light spilling from the door
    poly([(262, 702), (338, 702), (392, 792), (208, 792)], (255, 196, 110), .30)
    # planters and bottle crates
    for cx in (92, 508):
        poly([(cx - 30, 716), (cx + 30, 716), (cx + 22, 756), (cx - 22, 756)],
             (190, 96, 70))
        rect(cx - 32, 706, cx + 32, 720, (214, 118, 84))
        for dx, dy, r in ((-18, 692, 17), (0, 680, 20), (18, 692, 17)):
            circle(cx + dx, dy, r, (52, 150, 104))
        for dx, dy in ((-14, 684), (8, 674), (20, 694)):
            circle(cx + dx, dy, 5, (255, 150, 180))
    rect(452, 726, 524, 766, (150, 104, 66))
    line(452, 746, 524, 746, 4, (110, 72, 44))
    bottle(472, 728, .8, (226, 92, 120), (255, 205, 96))
    bottle(500, 728, .95, (64, 170, 170), (255, 205, 96))
    # stepping stones to the door
    for cy, rx in ((730, 44), (758, 58), (788, 74)):
        ellipse(300, cy, rx, 10, (196, 168, 178), .8)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * PW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += px[i]; g += px[i + 1]; b += px[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    try:
        os.makedirs("/output", exist_ok=True)
        out = "/output/entry.png"
        size = write_png(out)
    except OSError:
        out = "entry.png"
        size = write_png(out)
    print(f"wrote {out}: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
