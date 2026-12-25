#!/usr/bin/env python3
"""One wordless editorial cartoon: a proud golden retriever amid sofa fluff.

Concepts considered (novelty/specificity/legibility/twist/feasibility):
fluff-crown throne, oath paw, zen meditation, chef-hat fluff, halo portrait,
fluff crater, king of fluff mountain, pinata burst, mugshot chart,
intact-vs-exploded cushions, Santa beard, whistling look-away, untouched
circle in a radial blast, fluff on nose. Best two: crown-throne and oath
paw. Chosen: crown-throne merged with a sideways innocent glance and one
paw still resting on the torn cushion.

Pure standard library: a small supersampled rasterizer writes the PNG, so
the entry runs anywhere Python 3 does, with no image library to install.
"""
import math
import os
import struct
import zlib

S = 2            # supersample factor; final image is 1024x1024
W = 1024 * S
H = 1024 * S

# palette
WALL = (246, 231, 205)
WALL_D = (238, 216, 182)
FLOOR = (196, 138, 96)
FLOOR_D = (172, 114, 74)
RUG = (168, 62, 62)
RUG_D = (140, 48, 52)
SOFA = (38, 122, 128)
SOFA_D = (28, 96, 104)
SOFA_L = (62, 148, 152)
CUSH = (232, 116, 72)
CUSH_D = (196, 88, 52)
FLUFF = (255, 252, 244)
FLUFF_S = (228, 222, 206)
GOLD = (232, 164, 66)
GOLD_D = (198, 124, 42)
GOLD_L = (248, 196, 104)
CREAM = (255, 238, 205)
EAR = (176, 104, 38)
INK = (58, 38, 28)
NOSE = (44, 32, 34)
PINK = (238, 130, 140)
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def span(self, y, x0, x1, color):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        n = x1 - x0 + 1
        self.px[i:i + n * 3] = bytes(color) * n

    def rect(self, x, y, w, h, color):
        for yy in range(int(y * S), int((y + h) * S)):
            self.span(yy, int(x * S), int((x + w) * S) - 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(yy, int(cx - dx), int(cx + dx), color)

    def poly(self, pts, color):
        pts = [(x * S, y * S) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(yy, int(xs[i]), int(xs[i + 1]), color)

    def disc(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def stroke(self, pts, width, color):
        """Thick polyline through points (1024-space)."""
        r = width / 2
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
            for k in range(steps + 1):
                t = k / steps
                self.disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, color)

    def bezier(self, p0, p1, p2, p3, width, color):
        pts = []
        for k in range(41):
            t = k / 40
            mt = 1 - t
            x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
            y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
            pts.append((x, y))
        self.stroke(pts, width, color)

    def blob(self, cx, cy, r, color, outline=None):
        """Cloud-like fluff puff: overlapping discs."""
        bumps = [(0, 0, 1.0), (-0.62, 0.18, 0.66), (0.62, 0.16, 0.7),
                 (-0.34, -0.42, 0.62), (0.36, -0.4, 0.64), (0, 0.34, 0.72)]
        if outline:
            for dx, dy, k in bumps:
                self.disc(cx + dx * r, cy + dy * r, r * k + 4, outline)
        for dx, dy, k in bumps:
            self.disc(cx + dx * r, cy + dy * r, r * k, color)
        if r >= 26:  # wispy inner shading so puffs read as stuffing, not foam
            self.bezier((cx - r * 0.55, cy + r * 0.25), (cx - r * 0.2, cy - r * 0.05),
                        (cx + r * 0.25, cy + r * 0.3), (cx + r * 0.58, cy + r * 0.05),
                        4, FLUFF_S)
            self.bezier((cx - r * 0.4, cy + r * 0.55), (cx, cy + r * 0.38),
                        (cx + r * 0.3, cy + r * 0.6), (cx + r * 0.5, cy + r * 0.45),
                        4, FLUFF_S)


def rounded(c, x, y, w, h, r, color):
    c.rect(x + r, y, w - 2 * r, h, color)
    c.rect(x, y + r, w, h - 2 * r, color)
    for cx, cy in [(x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)]:
        c.disc(cx, cy, r, color)


def outlined_ellipse(c, cx, cy, rx, ry, color, ow=5):
    c.ellipse(cx, cy, rx + ow, ry + ow, INK)
    c.ellipse(cx, cy, rx, ry, color)


def draw():
    c = Canvas()
    # --- room ---
    c.rect(0, 0, 1024, 1024, WALL)
    c.rect(0, 700, 1024, 324, FLOOR)
    for i in range(6):  # floor boards
        c.rect(0, 724 + i * 52, 1024, 5, FLOOR_D)
    # picture frame, knocked crooked (someone was busy)
    c.poly([(96, 92), (300, 70), (318, 238), (114, 262)], INK)
    c.poly([(112, 108), (286, 88), (300, 222), (126, 244)], (170, 205, 220))
    c.disc(238, 140, 26, (250, 208, 90))
    c.poly([(126, 244), (190, 168), (240, 214), (268, 182), (300, 222)], (96, 156, 110))
    # rug
    c.ellipse(512, 892, 470, 118, RUG_D)
    c.ellipse(512, 884, 448, 106, RUG)
    c.ellipse(512, 884, 380, 82, (184, 82, 76))

    # --- sofa: back, arms, seat ---
    rounded(c, 62, 330, 900, 330, 56, INK)
    rounded(c, 70, 338, 884, 314, 50, SOFA)
    # back cushions, one slumped
    rounded(c, 120, 372, 360, 210, 36, SOFA_D)
    rounded(c, 128, 380, 344, 194, 32, SOFA_L)
    c.poly([(548, 396), (896, 372), (904, 580), (556, 596)], SOFA_D)
    c.poly([(560, 406), (884, 384), (890, 566), (568, 580)], SOFA_L)
    # seat base
    rounded(c, 96, 586, 832, 150, 34, INK)
    rounded(c, 104, 592, 816, 136, 30, SOFA_D)
    # arms
    rounded(c, 44, 470, 128, 290, 48, INK)
    rounded(c, 52, 478, 112, 274, 44, SOFA)
    rounded(c, 852, 470, 128, 290, 48, INK)
    rounded(c, 860, 478, 112, 274, 44, SOFA)
    # burst orange seat cushions: jagged rips with stuffing bursting out.
    # Left cushion, still on the seat.
    c.poly([(128, 612), (352, 596), (398, 648), (356, 676), (398, 712),
            (340, 760), (150, 752), (104, 682)], INK)
    c.poly([(138, 620), (344, 606), (382, 646), (342, 672), (380, 706),
            (334, 748), (158, 740), (118, 682)], CUSH)
    # the rip: dark gash, white stuffing erupting from it
    c.poly([(196, 640), (262, 622), (318, 652), (282, 700), (216, 706), (182, 674)], CUSH_D)
    c.stroke([(152, 632), (330, 620), (362, 650)], 6, CUSH_D)  # cushion piping
    c.blob(252, 656, 42, FLUFF, FLUFF_S)
    c.blob(200, 698, 28, FLUFF, FLUFF_S)
    c.blob(312, 698, 30, FLUFF, FLUFF_S)
    # Right cushion, dragged half off the seat, rip facing the viewer.
    c.poly([(640, 626), (884, 606), (924, 676), (862, 712), (900, 762),
            (820, 812), (664, 786), (612, 700)], INK)
    c.poly([(650, 634), (876, 618), (908, 674), (848, 704), (882, 754),
            (814, 798), (674, 774), (628, 700)], CUSH)
    c.poly([(700, 656), (788, 640), (842, 682), (796, 736), (716, 734), (684, 694)], CUSH_D)
    c.stroke([(664, 646), (862, 630), (894, 672)], 6, CUSH_D)  # cushion piping
    c.blob(762, 682, 44, FLUFF, FLUFF_S)
    c.blob(704, 728, 28, FLUFF, FLUFF_S)
    c.blob(826, 726, 30, FLUFF, FLUFF_S)
    # a torn cushion corner flopped on the floor, front right
    c.poly([(700, 846), (866, 820), (916, 892), (838, 946), (712, 928), (668, 886)], INK)
    c.poly([(710, 852), (858, 830), (900, 888), (832, 932), (720, 916), (682, 884)], CUSH)
    c.blob(792, 878, 40, FLUFF, FLUFF_S)

    # --- fluff explosion: behind and around the dog ---
    puffs_back = [(150, 540, 46), (820, 520, 50),
                  (330, 440, 30), (700, 430, 32),
                  (96, 436, 32), (934, 446, 34)]
    for x, y, r in puffs_back:
        c.blob(x, y, r, FLUFF, FLUFF_S)
    # airborne bits, sparse so the blast reads as settled wreckage
    for x, y, r in [(216, 316, 18), (796, 286, 20), (884, 362, 14),
                    (664, 214, 14), (366, 204, 16)]:
        c.blob(x, y, r, FLUFF, FLUFF_S)

    # --- tail, curled out to the right, wagging proudly ---
    c.bezier((640, 820), (760, 850), (830, 790), (806, 700), 74, INK)
    c.bezier((640, 820), (760, 850), (830, 790), (806, 700), 58, GOLD_D)
    c.bezier((668, 812), (752, 828), (800, 778), (790, 716), 30, GOLD_L)

    # --- dog body, sitting upright and proud ---
    # haunches
    outlined_ellipse(c, 384, 812, 102, 96, GOLD)
    outlined_ellipse(c, 640, 812, 102, 96, GOLD)
    # torso: a proud pear
    torso = [(512, 452), (618, 540), (656, 700), (622, 852), (512, 884),
             (402, 852), (368, 700), (406, 540)]
    # smooth-ish outline by stroking the silhouette path, then fill
    c.poly(torso, GOLD)
    c.stroke(torso + [torso[0]], 10, INK)
    c.poly([(512, 470), (600, 550), (634, 700), (604, 836), (512, 862),
            (420, 836), (390, 700), (424, 550)], GOLD)
    # chest cream bib with a zigzag fur edge
    c.poly([(512, 520), (580, 600), (590, 740), (556, 716), (540, 772),
            (512, 738), (484, 772), (468, 716), (434, 740), (444, 600)], CREAM)
    # front legs, straight and formal
    for lx in (442, 532):
        rounded(c, lx, 690, 72, 196, 32, INK)
        rounded(c, lx + 6, 696, 60, 184, 28, GOLD_L)
        # paw
        outlined_ellipse(c, lx + 36, 892, 48, 30, CREAM)
        c.stroke([(lx + 20, 878), (lx + 20, 900)], 5, INK)
        c.stroke([(lx + 52, 878), (lx + 52, 900)], 5, INK)
    # hind paws peeking out
    outlined_ellipse(c, 330, 906, 62, 32, GOLD_L)
    outlined_ellipse(c, 694, 906, 62, 32, GOLD_L)

    # --- head: big, chin up ---
    # ears first, long, floppy and rounded (many-point silhouettes)
    ear_l = [(400, 292), (348, 306), (320, 360), (310, 440), (318, 516),
             (348, 562), (390, 566), (420, 512), (430, 420), (426, 340)]
    ear_r = [(1024 - x, y) for x, y in ear_l]
    c.poly(ear_l, INK)
    c.poly([(x + 14, y + 6) for x, y in ear_l], EAR)
    c.poly(ear_r, INK)
    c.poly([(x - 14, y + 6) for x, y in ear_r], EAR)
    # wavy fur lines inside the ears
    c.bezier((356, 360), (342, 430), (346, 492), (368, 532), 6, GOLD_D)
    c.bezier((668, 360), (682, 430), (678, 492), (656, 532), 6, GOLD_D)
    # skull
    outlined_ellipse(c, 512, 380, 168, 158, GOLD, 6)
    # forehead highlight
    c.ellipse(512, 322, 104, 74, GOLD_L)
    # muzzle
    outlined_ellipse(c, 512, 470, 104, 78, CREAM, 5)
    # nose
    outlined_ellipse(c, 512, 428, 44, 32, NOSE, 4)
    c.ellipse(496, 416, 14, 9, (120, 104, 110))
    # smug little smile, mouth firmly closed (nothing in there, honest)
    c.bezier((512, 462), (512, 486), (512, 492), (512, 500), 7, INK)
    c.bezier((512, 500), (478, 528), (440, 524), (424, 500), 8, INK)
    c.bezier((512, 500), (546, 528), (584, 524), (600, 500), 8, INK)
    # cheeks
    c.ellipse(398, 468, 30, 18, (244, 176, 120))
    c.ellipse(626, 468, 30, 18, (244, 176, 120))
    # eyes: wide, innocent, glancing sideways at the wreckage
    for ex in (440, 584):
        outlined_ellipse(c, ex, 372, 34, 40, WHITE, 5)
        c.disc(ex + 13, 366, 17, INK)          # pupils slid to the side
        c.disc(ex + 19, 358, 6, WHITE)
    # raised brows: who, me?
    c.bezier((398, 316), (430, 296), (466, 296), (486, 312), 10, GOLD_D)
    c.bezier((538, 312), (558, 296), (594, 296), (626, 316), 10, GOLD_D)

    # --- incriminating details ---
    # one lopsided fluff tuft perched on the head, worn like a crown
    c.blob(566, 222, 44, FLUFF, FLUFF_S)
    c.blob(496, 238, 28, FLUFF, FLUFF_S)
    # puffs stuck to the cheek and the corner of the firmly-closed
    # mouth: the details that give the game away
    c.blob(626, 452, 24, FLUFF, FLUFF_S)
    c.blob(604, 514, 17, FLUFF, FLUFF_S)
    # front-right paw rests on a torn cushion scrap (drawn over paw edge)
    c.poly([(540, 880), (652, 862), (684, 916), (596, 946), (536, 926)], INK)
    c.poly([(550, 886), (644, 870), (670, 912), (598, 934), (548, 920)], CUSH)
    c.blob(612, 892, 26, FLUFF, FLUFF_S)

    # --- foreground fluff drifts ---
    for x, y, r in [(140, 880, 64), (268, 936, 52), (880, 920, 58), (770, 962, 44),
                    (96, 792, 44), (940, 812, 48), (420, 962, 40)]:
        c.blob(x, y, r, FLUFF, FLUFF_S)
    # scattered small bits
    for x, y, r in [(300, 830, 18), (724, 730, 16), (250, 760, 14), (800, 800, 15),
                    (470, 940, 14), (610, 700, 13), (380, 660, 12), (90, 920, 20)]:
        c.blob(x, y, r, FLUFF, FLUFF_S)
    return c


def write_png(c, path):
    # box-downsample S x S to 1024x1024
    out = bytearray(1024 * 1024 * 3)
    px = c.px
    for y in range(1024):
        base0 = (2 * y) * W * 3
        base1 = (2 * y + 1) * W * 3
        ob = y * 1024 * 3
        for x in range(1024):
            i0 = base0 + 6 * x
            i1 = base1 + 6 * x
            o = ob + 3 * x
            out[o] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
            out[o + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2
            out[o + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        raw += out[y * 1024 * 3:(y + 1) * 1024 * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    canvas = draw()
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.png")
    size = write_png(canvas, path)
    print(f"wrote {path} 1024x1024 {size} bytes")


if __name__ == "__main__":
    main()
