#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

One caption-free gag: an enormous orange cat has fallen asleep draped
right over the top of the alarm clock, squashing its ringing bells
flat under its belly. The clock is in meltdown -- bulging eyes rolled
up at the cat, gritted teeth, sweat flying, one arm shoving futilely
at the cat's belly, the other swinging a tiny mallet at its own
muffled bell, legs buckling under the weight. The cat, meanwhile,
is bliss: closed happy eyes, a dangling paw, sleep bubbles drifting
from its nose.

Pure Python standard library (the grader image is bare python3.13):
a small scanline rasterizer draws bold flat shapes at 2x, box-
downsamples to 1024x1024, and encodes the PNG by hand with zlib and
struct. No randomness, no fonts, no text, no network, no assets:
byte-identical output on every run.
"""

import math
import os
import struct
import zlib

S = 2                 # supersampling factor
W = H = 1024          # final size
CW, CH = W * S, H * S

# palette (r, g, b)
INK = (38, 32, 54)        # outline navy
WALL = (43, 48, 84)
WALL_D = (35, 39, 70)
FLOOR = (28, 30, 56)
RUG = (84, 62, 110)
RUG_D = (68, 50, 92)
MOON = (250, 231, 160)
RED = (226, 72, 72)
RED_D = (188, 52, 58)
CREAM = (255, 243, 214)
GOLD = (245, 183, 49)
GOLD_D = (214, 148, 32)
CAT = (244, 141, 44)
CAT_D = (214, 106, 28)
CAT_CREAM = (255, 220, 170)
PINK = (248, 150, 160)
WHITE = (255, 255, 255)
SWEAT = (140, 210, 250)
BUBBLE = (190, 220, 255)

canvas = bytearray(CW * CH * 3)


def put(x, y, col):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        canvas[i:i + 3] = bytes(col)


def span(y, x0, x1, col):
    """Fill a horizontal run on row y (canvas coords)."""
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, int(x * S), int((x + w) * S) - 1, col)


def ellipse(cx, cy, rx, ry, col, ang=0.0):
    """Filled (optionally rotated) ellipse, coords in final pixels."""
    ca, sa = math.cos(ang), math.sin(ang)
    ext = math.hypot(rx, ry) + 2
    y0, y1 = int((cy - ext) * S), int((cy + ext) * S)
    for yy in range(y0, y1 + 1):
        py = yy / S - cy
        # solve for x extent of the rotated ellipse on this row
        # ((x ca + py sa)/rx)^2 + ((-x sa + py ca)/ry)^2 = 1
        A = (ca / rx) ** 2 + (sa / ry) ** 2
        B = 2 * py * ca * sa * (1 / rx ** 2 - 1 / ry ** 2)
        C = (py * sa / rx) ** 2 + (py * ca / ry) ** 2 - 1
        disc = B * B - 4 * A * C
        if disc < 0:
            continue
        sq = math.sqrt(disc)
        xa = (-B - sq) / (2 * A)
        xb = (-B + sq) / (2 * A)
        span(yy, int((cx + xa) * S), int((cx + xb) * S), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def poly(pts, col):
    """Filled polygon via scanline even-odd."""
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys) * S), int(max(ys) * S)
    n = len(pts)
    for yy in range(y0, y1 + 1):
        py = yy / S
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= py < y2p) or (y2p <= py < y1p):
                xs.append(x1 + (py - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, int(xs[i] * S), int(xs[i + 1] * S), col)


def line(x1, y1, x2, y2, w, col):
    """Thick line with round caps."""
    dx, dy = x2 - x1, y2 - y1
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w / 2, dx / ln * w / 2
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], col)
    circle(x1, y1, w / 2, col)
    circle(x2, y2, w / 2, col)


def arc(cx, cy, r, a0, a1, w, col):
    """Thick arc stroke; angles in radians, y down."""
    steps = max(8, int(abs(a1 - a0) * r / 6))
    px = py = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if px is not None:
            line(px, py, x, y, w, col)
        px, py = x, y


def blob(cx, cy, rx, ry, col, ang=0.0, outline=9):
    """Ellipse with a dark cartoon outline."""
    ellipse(cx, cy, rx + outline, ry + outline, INK, ang)
    ellipse(cx, cy, rx, ry, col, ang)


def tri(p1, p2, p3, col, outline=8):
    cx = (p1[0] + p2[0] + p3[0]) / 3
    cy = (p1[1] + p2[1] + p3[1]) / 3
    big = []
    for x, y in (p1, p2, p3):
        dx, dy = x - cx, y - cy
        ln = math.hypot(dx, dy) or 1
        big.append((x + dx / ln * outline, y + dy / ln * outline))
    poly(big, INK)
    poly([p1, p2, p3], col)


def draw():
    # ---- room: night wall, floor, rug, moon window -------------------
    rect(0, 0, W, H, WALL)
    rect(0, 812, W, H - 812, FLOOR)
    rect(0, 800, W, 14, WALL_D)
    ellipse(512, 905, 430, 92, RUG)
    ellipse(512, 905, 350, 68, RUG_D)
    ellipse(512, 905, 268, 46, RUG)
    # round window with crescent moon, top-left
    circle(138, 138, 86, INK)
    circle(138, 138, 76, (24, 28, 58))
    circle(162, 122, 40, MOON)
    circle(182, 108, 36, (24, 28, 58))
    for sx, sy, sr in ((96, 96, 5), (104, 176, 4), (196, 178, 5), (84, 140, 3)):
        circle(sx, sy, sr, WHITE)

    # ---- clock legs (buckling under the cat) --------------------------
    line(392, 770, 330, 862, 34, INK)
    line(392, 770, 330, 862, 22, RED_D)
    line(632, 770, 700, 862, 34, INK)
    line(632, 770, 700, 862, 22, RED_D)
    ellipse(318, 876, 52, 20, INK)
    ellipse(318, 872, 46, 16, RED)
    ellipse(714, 876, 52, 20, INK)
    ellipse(714, 872, 46, 16, RED)
    # strain marks at the knees
    for kx, ky in ((352, 824), (678, 824)):
        line(kx - 26, ky - 14, kx - 40, ky - 30, 7, SWEAT)
        line(kx + 26, ky - 14, kx + 40, ky - 30, 7, SWEAT)

    # ---- clock body ------------------------------------------------------
    blob(512, 592, 272, 244, RED)
    ellipse(512, 592, 224, 198, INK)
    ellipse(512, 592, 214, 188, CREAM)
    # hour dots (no numerals: no text in the picture)
    for i in range(12):
        a = i * math.pi / 6
        r = 168
        circle(512 + r * math.sin(a), 592 - r * math.cos(a),
               13 if i % 3 == 0 else 8, INK)
    # drooping clock hands, pointing down in defeat
    line(512, 592, 452, 656, 16, INK)
    line(512, 592, 586, 648, 12, RED_D)
    circle(512, 592, 16, INK)
    circle(512, 592, 9, GOLD)

    # ---- clock face: panic ----------------------------------------------
    # bulging eyes rolled up at the cat
    for ex in (436, 588):
        circle(ex, 492, 47, INK)
        circle(ex, 492, 40, WHITE)
        circle(ex, 468, 17, INK)          # pupil jammed to the top
        circle(ex + 6, 462, 6, WHITE)
    # angled brows
    line(394, 460, 474, 434, 15, INK)
    line(630, 460, 550, 434, 15, INK)
    # gritted teeth
    blob(512, 716, 74, 34, WHITE)
    for tx in (472, 498, 524, 550):
        line(tx, 690, tx, 742, 6, INK)
    line(442, 716, 582, 716, 6, INK)
    # stress cracks creeping up the rim under the cat's weight
    for cx0, cy0, sgn in ((300, 742, -1), (724, 742, 1)):
        line(cx0, cy0, cx0 + 22 * sgn, cy0 - 34, 7, INK)
        line(cx0 + 22 * sgn, cy0 - 34, cx0 + 8 * sgn, cy0 - 62, 7, INK)
        line(cx0 + 22 * sgn, cy0 - 34, cx0 + 44 * sgn, cy0 - 52, 6, INK)
    # sweat drops flying off
    for sx, sy, sa in ((222, 500, -0.8), (802, 500, 0.8),
                       (238, 668, -1.2), (786, 668, 1.2)):
        ex = sx + 40 * math.sin(sa)
        ey = sy - 40 * math.cos(sa)
        tri((ex, ey), (sx - 17, sy + 14), (sx + 17, sy + 14), SWEAT, 5)
        circle(sx, sy + 14, 18, SWEAT)

    # ---- clock arms, drawn over the body so they read -------------------
    # left arm shoving up at the cat's belly
    line(282, 640, 196, 540, 42, INK)
    line(282, 640, 196, 540, 28, RED)
    line(196, 540, 268, 448, 42, INK)
    line(196, 540, 268, 448, 28, RED)
    circle(282, 434, 31, INK)
    circle(282, 434, 24, CREAM)
    for fx in (258, 282, 306):           # splayed fingers straining
        line(fx, 420, fx + (fx - 282) // 2, 388, 11, INK)
    # right arm swinging a tiny mallet at its own muffled bell
    line(742, 640, 872, 576, 42, INK)
    line(742, 640, 872, 576, 28, RED)
    line(872, 576, 928, 478, 42, INK)
    line(872, 576, 928, 478, 28, RED)
    circle(932, 468, 29, INK)
    circle(932, 468, 22, CREAM)
    # ---- THE CAT, draped over everything --------------------------------
    # tail hanging down the far left, tip curled
    line(232, 316, 152, 500, 62, INK)
    line(232, 316, 152, 500, 48, CAT)
    arc(198, 534, 48, math.pi * 0.45, math.pi * 1.5, 62, INK)
    arc(198, 534, 48, math.pi * 0.45, math.pi * 1.5, 48, CAT)
    for tx, ty in ((188, 408), (168, 470)):
        line(tx - 22, ty - 6, tx + 22, ty + 8, 13, CAT_D)
    line(128, 486, 176, 500, 13, CAT_D)
    # body: one huge melted loaf across the top of the clock
    blob(496, 292, 330, 132, CAT, ang=-0.045)
    # shaded underside where the body sags over the clock
    _pts = [(496 + 300 * math.cos(a), 292 + 116 * math.sin(a))
            for a in [math.pi * (0.18 + 0.64 * i / 24) for i in range(25)]]
    for _a, _b in zip(_pts, _pts[1:]):
        line(_a[0], _a[1], _b[0], _b[1], 26, CAT_D)
    # back stripes: short markings following the curve of the back
    for sx, sy in ((372, 196), (472, 176), (572, 182)):
        line(sx, sy, sx - 14, sy + 52, 17, CAT_D)
    # squashed gold bells peeking out from under the cat's weight
    blob(252, 428, 96, 46, GOLD, ang=0.55)
    blob(820, 446, 88, 44, GOLD, ang=-0.55)
    ellipse(252, 428, 96, 20, GOLD_D, ang=0.55)
    ellipse(820, 446, 88, 19, GOLD_D, ang=-0.55)
    # muffled vibration arcs hugging the bells
    arc(236, 420, 122, math.pi * 0.72, math.pi * 1.28, 11, GOLD)
    arc(820, 440, 118, -math.pi * 0.30, math.pi * 0.30, 11, GOLD)
    # the clock's left hand, in front, shoving futilely at the pouch
    line(216, 548, 348, 466, 42, INK)
    line(216, 548, 348, 466, 28, RED)
    circle(362, 452, 31, INK)
    circle(362, 452, 24, CREAM)
    for fx in (338, 362, 386):
        line(fx, 438, fx + (fx - 362) // 2, 406, 11, INK)
    # dangling front paw over the clock face
    line(716, 372, 706, 520, 66, INK)
    line(716, 372, 706, 520, 52, CAT)
    circle(706, 540, 40, INK)
    circle(706, 540, 33, CAT)
    for px in (682, 706, 730):
        circle(px, 556, 10, PINK)       # toe beans
    circle(706, 532, 14, PINK)
    # head resting on the right bell, utterly blissful
    tri((688, 268), (712, 168), (776, 240), CAT)
    tri((806, 232), (872, 156), (892, 262), CAT)
    tri((706, 252), (720, 196), (756, 238), PINK, 0)
    tri((822, 228), (862, 184), (874, 246), PINK, 0)
    blob(792, 318, 118, 104, CAT)
    ellipse(792, 366, 66, 46, CAT_CREAM)          # muzzle
    for sx in (742, 792, 842):                    # forehead stripes
        line(sx, 222, sx, 256, 13, CAT_D)
    # closed happy eyes (upside-down U arcs)
    arc(738, 322, 27, math.pi * 1.08, math.pi * 1.92, 11, INK)
    arc(848, 322, 27, math.pi * 1.08, math.pi * 1.92, 11, INK)
    # tiny nose and contented mouth
    tri((776, 356), (808, 356), (792, 374), PINK, 4)
    arc(776, 378, 17, math.pi * 0.1, math.pi * 0.95, 8, INK)
    arc(808, 378, 17, math.pi * 0.05, math.pi * 0.9, 8, INK)
    # whiskers, drooping with sleep
    for wy, tilt in ((356, 14), (378, 30)):
        line(716, wy, 636, wy + tilt, 6, INK)
        line(868, wy, 948, wy + tilt, 6, INK)
    # sleep bubbles drifting from the nose
    for bx, by, br in ((918, 300, 15), (952, 252, 22), (902, 196, 30)):
        circle(bx, by, br, BUBBLE)
        circle(bx - br // 3, by - br // 3, max(4, br // 3), WHITE)
    # the mallet, cocked back in front, about to whack the right bell
    line(932, 468, 900, 384, 15, INK)
    line(932, 468, 900, 384, 8, (160, 104, 60))
    blob(892, 362, 44, 30, GOLD, ang=-0.65)
    arc(900, 384, 88, -math.pi * 0.40, math.pi * 0.16, 9, GOLD)
    arc(900, 384, 116, -math.pi * 0.34, math.pi * 0.10, 9, GOLD)


def encode_png():
    """Box-downsample 2x and write a deterministic PNG."""
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        r0 = (2 * y) * CW * 3
        r1 = (2 * y + 1) * CW * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for c in range(3):
                raw.append((canvas[i0 + c] + canvas[i0 + 3 + c] +
                            canvas[i1 + c] + canvas[i1 + 3 + c] + 2) // 4)

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    draw()
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(encode_png())


if __name__ == "__main__":
    main()
