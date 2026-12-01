#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy Art Jam — procedural PNG generator.

Draws one square 1024x1024 picture of the cutest tiny robot buddy holding
a cup of coffee, using only the Python standard library (zlib + struct).

Usage:  python3 main.py            # writes /output/entry.png
        OUTPUT_PATH=entry.png python3 main.py

Design: warm cream background with a soft sun glow, a mint-teal robot with
a big expressive face (big glossy eyes, smile, blush), antenna with a
glowing ball, one arm waving, the other hand holding a steaming cup of
coffee up beside its face, floating hearts / coffee beans / sparkles.
Bold flat shapes with a darker sticker outline so the silhouette reads
as a game icon at small size.
"""

import math
import os
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- canvas

# RGB float buffer, 0..255
buf = bytearray(W * H * 3)


def blend(px, py, r, g, b, a):
    """Blend colour (r,g,b) with coverage/alpha a (0..1) onto pixel (px,py)."""
    if a <= 0.0:
        return
    if px < 0 or py < 0 or px >= W or py >= H:
        return
    i = (py * W + px) * 3
    if a >= 1.0:
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b
    else:
        buf[i] = int(r * a + buf[i] * (1.0 - a) + 0.5)
        buf[i + 1] = int(g * a + buf[i + 1] * (1.0 - a) + 0.5)
        buf[i + 2] = int(b * a + buf[i + 2] * (1.0 - a) + 0.5)


def clamp01(v):
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


def cov(d):
    """1px smooth edge coverage from a signed distance d (px)."""
    return clamp01(0.5 - d)


# ---------------------------------------------------------------- shapes

def circle(cx, cy, rad, col, alpha=1.0):
    r, g, b = col
    x0 = max(0, int(cx - rad - 1))
    x1 = min(W - 1, int(cx + rad + 1))
    y0 = max(0, int(cy - rad - 1))
    y1 = min(H - 1, int(cy + rad + 1))
    for y in range(y0, y1 + 1):
        dy = y - cy
        for x in range(x0, x1 + 1):
            dx = x - cx
            d = math.sqrt(dx * dx + dy * dy) - rad
            if d < 0.5:
                blend(x, y, r, g, b, alpha * cov(d))


def ellipse(cx, cy, rx, ry, col, alpha=1.0):
    r, g, b = col
    x0 = max(0, int(cx - rx - 1))
    x1 = min(W - 1, int(cx + rx + 1))
    y0 = max(0, int(cy - ry - 1))
    y1 = min(H - 1, int(cy + ry + 1))
    m = min(rx, ry)
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            q = math.sqrt(dx * dx + dy * dy)
            if q < 1.02:
                blend(x, y, r, g, b, alpha * cov((q - 1.0) * m))


def rrect(x, y, w, h, rad, col, alpha=1.0):
    """Rounded rectangle, top-left (x,y), size w x h, corner radius rad."""
    r, g, b = col
    cx, cy = x + w / 2.0, y + h / 2.0
    hx, hy = w / 2.0, h / 2.0
    x0 = max(0, int(x - 1))
    x1 = min(W - 1, int(x + w + 1))
    y0 = max(0, int(y - 1))
    y1 = min(H - 1, int(y + h + 1))
    for yy in range(y0, y1 + 1):
        qy = abs(yy - cy) - (hy - rad)
        for xx in range(x0, x1 + 1):
            qx = abs(xx - cx) - (hx - rad)
            ax, ay = max(qx, 0.0), max(qy, 0.0)
            d = math.sqrt(ax * ax + ay * ay) + min(max(qx, qy), 0.0) - rad
            if d < 0.5:
                blend(xx, yy, r, g, b, alpha * cov(d))


def capsule(x1, y1, x2, y2, rad, col, alpha=1.0):
    """Thick line segment (round caps)."""
    r, g, b = col
    vx, vy = x2 - x1, y2 - y1
    L2 = vx * vx + vy * vy
    x0 = max(0, int(min(x1, x2) - rad - 1))
    x1b = min(W - 1, int(max(x1, x2) + rad + 1))
    y0 = max(0, int(min(y1, y2) - rad - 1))
    y1b = min(H - 1, int(max(y1, y2) + rad + 1))
    for y in range(y0, y1b + 1):
        for x in range(x0, x1b + 1):
            t = ((x - x1) * vx + (y - y1) * vy) / L2 if L2 else 0.0
            t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
            px, py = x1 + t * vx, y1 + t * vy
            d = math.hypot(x - px, y - py) - rad
            if d < 0.5:
                blend(x, y, r, g, b, alpha * cov(d))


def ring(cx, cy, rad, thick, col, alpha=1.0, a0=0.0, a1=6.283185307):
    """Arc of a circle outline, angles in radians (0 = east, ccw positive
    in screen coords where +y is down)."""
    r, g, b = col
    x0 = max(0, int(cx - rad - thick - 1))
    x1 = min(W - 1, int(cx + rad + thick + 1))
    y0 = max(0, int(cy - rad - thick - 1))
    y1 = min(H - 1, int(cy + rad + thick + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            ang = math.atan2(y - cy, x - cx)
            if ang < 0:
                ang += 2 * math.pi
            if a0 <= ang <= a1:
                d = abs(math.hypot(x - cx, y - cy) - rad) - thick / 2.0
                if d < 0.5:
                    blend(x, y, r, g, b, alpha * cov(d))


def poly(points, col, alpha=1.0):
    """Filled polygon (even-odd scanline, no AA — used for small shapes)."""
    r, g, b = col
    ys = [p[1] for p in points]
    y0 = max(0, int(min(ys)))
    y1 = min(H - 1, int(max(ys)) + 1)
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1p = points[i]
            x2, y2p = points[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[i])), min(W - 1, int(xs[i + 1])) + 1):
                blend(x, y, r, g, b, alpha)


def heart(cx, cy, s, col, alpha=1.0):
    """Little heart centred at (cx, cy), size s (half-width)."""
    circle(cx - s * 0.45, cy - s * 0.25, s * 0.55, col, alpha)
    circle(cx + s * 0.45, cy - s * 0.25, s * 0.55, col, alpha)
    poly([(cx - s * 0.95, cy - s * 0.05), (cx + s * 0.95, cy - s * 0.05),
          (cx, cy + s * 1.05)], col, alpha)


def sparkle(cx, cy, s, col, alpha=1.0):
    """Four-point star sparkle."""
    poly([(cx, cy - s), (cx + s * 0.28, cy - s * 0.28), (cx + s, cy),
          (cx + s * 0.28, cy + s * 0.28), (cx, cy + s),
          (cx - s * 0.28, cy + s * 0.28), (cx - s, cy),
          (cx - s * 0.28, cy - s * 0.28)], col, alpha)


def steam(x, y0, y1, amp, col, alpha=0.75):
    """Wavy steam trail rising from (x, y0) up to y1."""
    steps = 26
    pts = []
    for i in range(steps + 1):
        t = i / steps
        y = y0 + (y1 - y0) * t
        xx = x + math.sin(t * math.pi * 2.2) * amp * (0.4 + 0.6 * t)
        pts.append((xx, y))
    for i in range(len(pts) - 1):
        capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                7.0, col, alpha)


# ---------------------------------------------------------------- palette

CREAM_TOP = (255, 233, 201)
CREAM_BOT = (255, 214, 164)
GLOW = (255, 246, 227)
OUTLINE = (62, 110, 96)        # deep teal outline (sticker look)
BODY = (127, 200, 181)         # mint teal robot
BODY_DARK = (94, 168, 148)
BELLY = (255, 248, 236)
FACE = (255, 248, 236)
DARK = (38, 50, 56)            # eyes / pupils
CORAL = (255, 122, 89)
CORAL_DARK = (232, 90, 60)
COFFEE = (107, 66, 38)
CUP = (255, 246, 232)
CUP_BAND = (255, 170, 120)
WHITE = (255, 255, 255)
BLUSH = (255, 150, 130)
SHADOW = (120, 70, 30)

# ---------------------------------------------------------------- background


def background():
    # vertical warm gradient, row by row
    for y in range(H):
        t = y / (H - 1)
        r = int(CREAM_TOP[0] + (CREAM_BOT[0] - CREAM_TOP[0]) * t)
        g = int(CREAM_TOP[1] + (CREAM_BOT[1] - CREAM_TOP[1]) * t)
        b = int(CREAM_TOP[2] + (CREAM_BOT[2] - CREAM_TOP[2]) * t)
        i = y * W * 3
        buf[i:i + W * 3] = bytes((r, g, b)) * W
    # soft sun glow behind the robot
    gx, gy, gr = 512, 540, 470
    x0 = max(0, int(gx - gr))
    x1 = min(W - 1, int(gx + gr))
    y0 = max(0, int(gy - gr))
    y1 = min(H - 1, int(gy + gr))
    for y in range(y0, y1 + 1):
        dy = y - gy
        for x in range(x0, x1 + 1):
            dx = x - gx
            d = math.sqrt(dx * dx + dy * dy) / gr
            if d < 1.0:
                a = (1.0 - d * d) * 0.55
                blend(x, y, GLOW[0], GLOW[1], GLOW[2], a)
    # floor shadow
    ellipse(512, 862, 250, 36, SHADOW, alpha=0.16)
    ellipse(512, 858, 210, 28, SHADOW, alpha=0.14)


# ---------------------------------------------------------------- robot

def robot():
    # --- antenna (behind head) ---
    capsule(512, 262, 512, 208, 9, OUTLINE)
    capsule(512, 262, 512, 208, 6, BODY_DARK)
    circle(512, 188, 30, OUTLINE)
    circle(512, 188, 24, CORAL)
    circle(504, 180, 8, WHITE, 0.9)

    # --- waving arm (viewer left, behind body) ---
    capsule(402, 620, 330, 512, 26, OUTLINE)
    capsule(402, 620, 330, 512, 19, BODY)
    circle(324, 498, 30, OUTLINE)          # open hand
    circle(324, 498, 23, BODY)
    capsule(306, 478, 292, 452, 8, OUTLINE)  # fingers
    capsule(306, 478, 292, 452, 5, BODY)
    capsule(324, 472, 320, 442, 8, OUTLINE)
    capsule(324, 472, 320, 442, 5, BODY)
    capsule(342, 478, 354, 452, 8, OUTLINE)
    capsule(342, 478, 354, 452, 5, BODY)

    # --- head ---
    rrect(326, 244, 372, 316, 96, OUTLINE)   # sticker outline
    rrect(336, 254, 352, 296, 88, BODY)      # head
    # face screen
    rrect(366, 288, 292, 232, 66, FACE)
    # ears / bolts
    circle(330, 402, 30, OUTLINE)
    circle(330, 402, 22, BODY_DARK)
    circle(330, 402, 9, (255, 220, 130))
    circle(694, 402, 30, OUTLINE)
    circle(694, 402, 22, BODY_DARK)
    circle(694, 402, 9, (255, 220, 130))

    # eyes — big, glossy, happy
    ellipse(452, 402, 36, 48, DARK)
    ellipse(572, 402, 36, 48, DARK)
    circle(440, 384, 13, WHITE, 0.95)
    circle(560, 384, 13, WHITE, 0.95)
    circle(464, 420, 6, WHITE, 0.7)
    circle(584, 420, 6, WHITE, 0.7)
    # blush
    ellipse(408, 472, 28, 16, BLUSH, 0.6)
    ellipse(616, 472, 28, 16, BLUSH, 0.6)
    # smile — open happy arc
    ring(512, 452, 42, 11, DARK, a0=0.35, a1=math.pi - 0.35)
    # little tongue peeking under the smile
    ellipse(512, 498, 16, 9, CORAL, 0.95)

    # --- body ---
    rrect(392, 566, 240, 216, 62, OUTLINE)
    rrect(402, 576, 220, 196, 54, BODY)
    # belly panel
    rrect(432, 606, 160, 140, 40, BELLY)
    # tiny heart emblem on the belly
    heart(512, 668, 26, CORAL)
    # belly buttons
    circle(468, 716, 7, BODY_DARK)
    circle(512, 716, 7, BODY_DARK)
    circle(556, 716, 7, BODY_DARK)

    # --- feet ---
    ellipse(462, 800, 46, 26, OUTLINE)
    ellipse(462, 800, 38, 19, BODY_DARK)
    ellipse(562, 800, 46, 26, OUTLINE)
    ellipse(562, 800, 38, 19, BODY_DARK)

    # --- cup arm (viewer right, in front of body) ---
    capsule(622, 626, 692, 566, 26, OUTLINE)
    capsule(622, 626, 692, 566, 19, BODY)
    # hand gripping the cup
    circle(700, 556, 28, OUTLINE)
    circle(700, 556, 21, BODY)

    # --- coffee cup, held up beside the face ---
    # steam first (behind cup rim)
    steam(742, 448, 356, 14, WHITE, 0.8)
    steam(772, 448, 372, 12, WHITE, 0.65)
    # cup body
    rrect(700, 452, 108, 104, 20, OUTLINE)
    rrect(708, 460, 92, 88, 16, CUP)
    # coral band + heart on the cup
    rrect(708, 496, 92, 26, 10, CUP_BAND)
    heart(754, 509, 9, WHITE, 0.95)
    # handle (right side)
    ring(812, 506, 24, 13, OUTLINE)
    ring(812, 506, 24, 8, CUP)
    # coffee surface
    ellipse(754, 462, 44, 11, COFFEE)
    ellipse(754, 462, 30, 7, (140, 90, 52))


def decorations():
    # floating hearts, beans and sparkles — kept to the edges, uncluttered
    heart(196, 300, 22, CORAL, 0.9)
    heart(856, 250, 18, CORAL, 0.85)
    heart(872, 700, 24, CORAL, 0.8)
    heart(150, 640, 16, CORAL, 0.8)
    sparkle(236, 470, 20, (255, 200, 90), 0.95)
    sparkle(812, 830, 18, (255, 200, 90), 0.95)
    sparkle(884, 420, 14, (255, 200, 90), 0.9)
    sparkle(140, 830, 16, (255, 200, 90), 0.9)
    # coffee beans
    ellipse(238, 760, 20, 13, COFFEE, 0.9)
    capsule(228, 752, 248, 768, 3, (60, 35, 18), 0.9)
    ellipse(830, 120, 20, 13, COFFEE, 0.85)
    capsule(820, 112, 840, 128, 3, (60, 35, 18), 0.85)
    # soft dots
    for (x, y, r) in [(300, 180, 7), (720, 180, 6), (920, 560, 7),
                      (110, 480, 6), (640, 120, 7), (380, 880, 6)]:
        circle(x, y, r, (255, 190, 120), 0.7)


# ---------------------------------------------------------------- png

def write_png(path):
    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)  # 8-bit RGB
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * W * 3:(y + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    background()
    decorations()
    robot()
    n = write_png(out)
    print(f"wrote {out}: {W}x{H}, {n} bytes")


if __name__ == "__main__":
    main()
