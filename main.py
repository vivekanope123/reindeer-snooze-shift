"""Five more minutes: Santa's reindeer, caught napping.

Gate (kit RULES.txt): /output/entry.png, a whole PNG of
1024x1024 pixels and at most 1 MiB. Judge brief, in order: a
wordless picture of the reindeer napping on Christmas Eve with
the harness half on and the sleigh waiting; the gag lands at a
glance with no written word; specific and fresh; clean
silhouettes that read at small size; warm and festive.

So one big sleeping reindeer fills the foreground, head on a
gift-box pillow, one harness strap buckled and the other
dangling loose in the snow, reins slack to the loaded sleigh
waiting behind. Sleep bubbles, a snoozed alarm clock and one
ornament still hanging from an antler carry the joke. No text.

Standard library only (the grader image has no PIL): shapes are
rasterised into a 2x supersampled buffer, box-downsampled, and
encoded as PNG with zlib and struct.
"""

import math
import os
import struct
import zlib

SIZE = 1024
SS = 2
W = SIZE * SS

SKY_TOP = (18, 32, 72)
SKY_LOW = (74, 104, 156)
SNOW = (244, 248, 255)
SNOW_SHADE = (196, 212, 240)
PINE = (24, 54, 48)
BROWN = (154, 98, 56)
BROWN_DARK = (111, 66, 31)
CREAM = (238, 205, 164)
TAN = (214, 170, 116)
RED = (198, 47, 59)
RED_DARK = (146, 32, 44)
GOLD = (242, 179, 61)
GREEN = (46, 125, 84)
TEAL = (38, 110, 116)
INK = (43, 32, 28)

buf = bytearray(W * W * 3)


def blend(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def span(y, x0, x1, colour):
    if y < 0 or y >= W:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    start = (y * W + x0) * 3
    buf[start:start + (x1 - x0 + 1) * 3] = bytes(colour) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, colour):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        span(y, int(x0 * SS), int(x1 * SS), colour)


def ellipse(cx, cy, rx, ry, colour):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        dy = (yy / SS - cy) / ry
        if abs(dy) > 1:
            continue
        half = rx * math.sqrt(1 - dy * dy)
        span(yy, int((cx - half) * SS), int((cx + half) * SS), colour)


def circle(cx, cy, r, colour):
    ellipse(cx, cy, r, r, colour)


def polygon(points, colour):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        hits = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                hits.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        for i in range(0, len(hits) - 1, 2):
            span(yy, int(hits[i] * SS), int(hits[i + 1] * SS), colour)


def thick_line(p1, p2, width, colour):
    steps = max(2, int(math.dist(p1, p2) * SS / 2))
    for i in range(steps + 1):
        t = i / steps
        circle(p1[0] + (p2[0] - p1[0]) * t,
               p1[1] + (p2[1] - p1[1]) * t, width / 2, colour)


def curve(p0, p1, p2, width, colour):
    prev = p0
    for i in range(1, 41):
        t = i / 40
        point = ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0]
                 + t * t * p2[0],
                 (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1]
                 + t * t * p2[1])
        thick_line(prev, point, width, colour)
        prev = point


def arc(cx, cy, rx, ry, start, end, width, colour):
    steps = 48
    prev = None
    for i in range(steps + 1):
        a = start + (end - start) * i / steps
        point = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev is not None:
            thick_line(prev, point, width, colour)
        prev = point


def sky_and_snow():
    for y in range(W):
        t = min(1.0, y / W * 1.5)
        span(y, 0, W - 1, blend(SKY_TOP, SKY_LOW, t))
    seed = 20261224
    for _ in range(150):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % 1000 + 12
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % 430 + 16
        circle(x, y, 2.4 if seed % 5 else 3.6, (255, 246, 214))
    circle(138, 132, 60, (250, 240, 200))
    circle(116, 112, 11, (232, 218, 172))
    circle(158, 152, 8, (232, 218, 172))
    circle(140, 96, 6, (232, 218, 172))
    for x, h in ((36, 210), (96, 160), (880, 190), (950, 240),
                 (790, 140), (250, 120)):
        base = 600
        polygon([(x - h * 0.30, base), (x + h * 0.30, base),
                  (x, base - h)], PINE)
        polygon([(x - h * 0.22, base - h * 0.38),
                  (x + h * 0.22, base - h * 0.38),
                  (x, base - h * 1.18)], PINE)
        rect(x - 7, base - 6, x + 7, base + 26, BROWN_DARK)
    ellipse(512, 1120, 780, 540, SNOW)
    ellipse(210, 900, 300, 70, SNOW_SHADE)
    ellipse(830, 930, 320, 80, SNOW_SHADE)
    ellipse(520, 1010, 560, 90, (255, 255, 255))


def sleigh():
    ellipse(800, 688, 220, 30, SNOW_SHADE)
    # Loaded sack and gift boxes waiting behind the hull.
    ellipse(852, 462, 92, 78, (122, 52, 66))
    thick_line((838, 392), (866, 392), 12, GOLD)
    rect(700, 438, 782, 528, GREEN)
    rect(732, 438, 750, 528, GOLD)
    rect(700, 474, 782, 490, GOLD)
    rect(786, 404, 862, 478, TEAL)
    rect(816, 404, 832, 478, (255, 240, 200))
    rect(786, 434, 862, 448, (255, 240, 200))
    # Hull with a curled front facing the reindeer.
    polygon([(648, 528), (900, 512), (958, 452), (976, 466),
             (946, 560), (896, 630), (800, 652), (700, 646),
             (640, 596)], RED)
    polygon([(648, 528), (900, 512), (912, 540), (660, 560)],
             RED_DARK)
    arc(646, 522, 44, 44, math.pi * 0.55, math.pi * 1.95, 17, GOLD)
    circle(612, 486, 13, GOLD)
    thick_line((656, 556), (940, 534), 9, GOLD)
    # Runners and struts.
    thick_line((636, 664), (962, 664), 13, GOLD)
    arc(636, 632, 34, 32, math.pi * 0.5, math.pi * 1.05, 13, GOLD)
    for x in (700, 800, 900):
        thick_line((x, 640), (x - 8, 662), 11, BROWN_DARK)
    # Lantern glowing at the front, still lit for the shift.
    thick_line((630, 512), (612, 556), 6, INK)
    circle(610, 592, 30, (255, 214, 120))
    circle(610, 592, 19, (255, 238, 180))
    rect(596, 558, 624, 570, INK)
    rect(596, 616, 624, 626, INK)


def reindeer():
    ellipse(410, 862, 330, 42, SNOW_SHADE)
    # Slack reins from the sleigh to the collar.
    curve((640, 548), (540, 668), (408, 632), 7, BROWN_DARK)
    curve((646, 570), (548, 700), (420, 664), 7, BROWN_DARK)
    # Gift-box pillow under the head.
    rect(52, 768, 268, 866, GREEN)
    rect(146, 768, 174, 866, RED)
    rect(52, 806, 268, 828, RED)
    ellipse(160, 768, 112, 18, (62, 145, 98))
    # Folded legs on the snow.
    thick_line((300, 826), (520, 838), 44, BROWN_DARK)
    thick_line((520, 838), (596, 830), 40, BROWN_DARK)
    ellipse(612, 828, 34, 22, INK)
    thick_line((560, 800), (700, 822), 46, BROWN)
    ellipse(722, 820, 36, 23, INK)
    # Body, haunch and cream belly.
    ellipse(430, 718, 258, 138, BROWN)
    circle(578, 706, 112, BROWN)
    ellipse(440, 782, 205, 76, CREAM)
    ellipse(592, 742, 72, 58, (170, 116, 70))
    # Tail with a white tip.
    ellipse(684, 612, 34, 22, BROWN_DARK)
    ellipse(706, 600, 20, 15, SNOW)
    # Neck down to the resting head.
    polygon([(300, 624), (392, 668), (330, 790), (214, 742)],
             BROWN)
    # Antlers, one ornament still hanging from a tine.
    for base, tip, flip in (((196, 612), (128, 448), -1),
                            ((252, 600), (300, 436), 1)):
        thick_line(base, tip, 17, TAN)
        for t, length in ((0.34, 74), (0.58, 92), (0.82, 70)):
            x = base[0] + (tip[0] - base[0]) * t
            y = base[1] + (tip[1] - base[1]) * t
            thick_line((x, y), (x + flip * length * 0.72,
                                y - length * 0.70), 12, TAN)
    thick_line((238, 520), (238, 562), 4, GOLD)
    circle(238, 580, 19, RED)
    circle(231, 573, 6, (255, 180, 180))
    # Head resting sideways on the pillow.
    ellipse(196, 696, 112, 84, BROWN)
    ellipse(282, 640, 46, 24, BROWN_DARK)
    ellipse(282, 642, 28, 13, CREAM)
    ellipse(112, 730, 62, 44, CREAM)
    circle(56, 720, 27, RED)
    circle(47, 711, 9, (255, 176, 176))
    arc(196, 692, 30, 20, math.pi * 0.12, math.pi * 0.88, 8, INK)
    arc(104, 756, 26, 14, math.pi * 0.15, math.pi * 0.8, 6,
        BROWN_DARK)
    ellipse(238, 742, 30, 18, (214, 140, 110))
    # Harness half on: collar and one buckled strap with bells,
    # the second strap unbuckled and trailing in the snow.
    thick_line((330, 618), (274, 758), 38, RED_DARK)
    thick_line((330, 618), (274, 758), 30, RED)
    circle(292, 724, 16, GOLD)
    circle(287, 719, 5, (255, 240, 190))
    # Folded front leg resting over the belly.
    thick_line((348, 796), (512, 826), 42, BROWN_DARK)
    ellipse(540, 828, 32, 21, INK)
    polygon([(386, 596), (428, 584), (566, 790), (518, 812)], RED)
    for x, y in ((438, 640), (478, 700), (516, 758)):
        circle(x, y, 17, GOLD)
        circle(x - 5, y - 5, 5, (255, 240, 190))
    # Slack reins over the back, sleigh to collar: the shift
    # is hitched, the reindeer is not cooperating.
    curve((646, 556), (520, 606), (336, 630), 7, INK)
    curve((650, 584), (528, 648), (344, 662), 7, INK)
    curve((470, 812), (560, 902), (668, 884), 26, RED_DARK)
    rect(652, 862, 700, 902, GOLD)
    rect(664, 874, 688, 890, SNOW)
    circle(560, 884, 15, GOLD)
    # Sleep bubbles drifting up from the nose.
    for x, y, r in ((96, 636, 15), (72, 572, 21), (58, 492, 29)):
        circle(x, y, r, (214, 230, 255))
        circle(x - r // 3, y - r // 3, max(4, r // 3),
               (255, 255, 255))
    # The alarm clock, snoozed face-down in the snow.
    circle(330, 872, 42, RED)
    circle(330, 872, 33, (255, 252, 240))
    thick_line((330, 872), (330, 848), 6, INK)
    thick_line((330, 872), (350, 882), 6, INK)
    circle(300, 828, 15, GOLD)
    circle(362, 828, 15, GOLD)
    thick_line((306, 908), (292, 928), 8, INK)
    thick_line((354, 908), (368, 928), 8, INK)


def downsample():
    rows = []
    for y in range(SIZE):
        row = bytearray(SIZE * 3)
        top = (2 * y) * W * 3
        bottom = (2 * y + 1) * W * 3
        for x in range(SIZE):
            i = top + x * 6
            j = bottom + x * 6
            o = x * 3
            row[o] = (buf[i] + buf[i + 3] + buf[j] + buf[j + 3]) // 4
            row[o + 1] = (buf[i + 1] + buf[i + 4] + buf[j + 1]
                          + buf[j + 4]) // 4
            row[o + 2] = (buf[i + 2] + buf[i + 5] + buf[j + 2]
                          + buf[j + 5]) // 4
        rows.append(b"\x00" + bytes(row))
    return b"".join(rows)


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def main():
    sky_and_snow()
    sleigh()
    reindeer()
    header = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
           + chunk(b"IDAT", zlib.compress(downsample(), 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1048576, len(png)
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "entry.png"), "wb") as out:
        out.write(png)


if __name__ == "__main__":
    main()
