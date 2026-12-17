#!/usr/bin/env python3
"""Editorial cartoon: a golden retriever denies the exploded cushion.
Pure stdlib rasterizer -> /output/entry.png (1024x1024)."""
import math, os, struct, zlib

W = H = 1024
INK = (38, 42, 52)
px = bytearray(W * H * 3)

def C(h): return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def setp(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(col)

def span(y, x0, x1, col):
    y = int(y); x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if 0 <= y < H and x1 >= x0:
        i = (y * W + x0) * 3
        px[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)

def rect(x, y, w, h, col):
    for yy in range(int(y), int(y + h)):
        span(yy, x, x + w - 1, col)

def ellipse(cx, cy, rx, ry, col, rot=0.0):
    if rot == 0:
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) <= 1:
                dx = rx * math.sqrt(1 - t * t)
                span(yy, cx - dx, cx + dx, col)
    else:
        ca, sa = math.cos(rot), math.sin(rot)
        R = max(rx, ry) + 2
        for yy in range(int(cy - R), int(cy + R) + 1):
            for xx in range(int(cx - R), int(cx + R) + 1):
                dx, dy = xx - cx, yy - cy
                u = (dx * ca + dy * sa) / rx
                v = (-dx * sa + dy * ca) / ry
                if u * u + v * v <= 1:
                    setp(xx, yy, col)

def poly(pts, col):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i], xs[i + 1], col)

def line(x0, y0, x1, y1, w, col):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, w / 2, col)

def pline(pts, w, col, close=False):
    seq = pts + ([pts[0]] if close else [])
    for a, b in zip(seq, seq[1:]):
        line(a[0], a[1], b[0], b[1], w, col)

def rrect(x, y, w, h, r, col):
    rect(x + r, y, w - 2 * r, h, col)
    rect(x, y + r, w, h - 2 * r, col)
    for cx, cy in [(x + r, y + r), (x + w - r, y + r), (x + r, y + h - r), (x + w - r, y + h - r)]:
        ellipse(cx, cy, r, r, col)

def outlined_ellipse(cx, cy, rx, ry, col, ow=7, rot=0.0):
    ellipse(cx, cy, rx + ow, ry + ow, INK, rot)
    ellipse(cx, cy, rx, ry, col, rot)

def cloud(cx, cy, s, col=(255, 252, 244)):
    # stuffing tuft: irregular puffs + visible fibre strokes so it reads as
    # torn-out cushion filling, not a sky cloud
    blobs = [(-1.15, .3, .5), (-.7, -.15, .66), (-.25, -.42, .72), (.3, -.38, .68),
             (.78, -.05, .6), (1.18, .34, .46), (-.45, .32, .62), (.35, .34, .66), (0, .05, .7)]
    for dx, dy, r in blobs:
        ellipse(cx + dx * s, cy + dy * s + 7, r * s, r * s * .74, C('bdb5a4'))
    for dx, dy, r in blobs:
        ellipse(cx + dx * s, cy + dy * s, r * s, r * s * .74, col)
    if s >= 30:  # short, faint, irregular fibre wisps inside larger tufts
        seed = int(cx * 7 + cy * 13) % 5
        for i, (dx, dy) in enumerate([(-.5, .02), (.08, -.24), (.52, .16)]):
            x0, y0 = cx + dx * s, cy + dy * s + (seed - i) * 2
            pline([(x0 - .16 * s, y0), (x0 + .02 * s, y0 + .07 * s), (x0 + .18 * s, y0 - .03 * s)],
                  4, C('e3dccb'))

# ---------- room ----------
rect(0, 0, W, H, C('f2dfba'))
for i in range(0, W, 128):  # faint wallpaper stripes
    rect(i, 0, 34, 760, C('ecd3a4'))
rect(0, 748, W, 276, C('b96a3f'))
for i in range(6):
    line(0, 790 + i * 42, W, 772 + i * 42, 5, C('9c552f'))
# crooked picture frame, top-left: the only witness, askew
poly([(92, 96), (300, 72), (316, 238), (108, 264)], INK)
poly([(108, 112), (288, 90), (301, 224), (121, 246)], C('fff6df'))
ellipse(205, 150, 42, 42, C('e8a33d'))
poly([(120, 240), (205, 168), (292, 222)], C('7fae9b'))
# wall clock right, hands frozen at the moment of the crime
outlined_ellipse(858, 158, 74, 74, C('fff6df'), 8)
line(858, 158, 858, 104, 9, INK); line(858, 158, 902, 182, 9, INK)
ellipse(858, 158, 10, 10, C('c9403d'))

# ---------- sofa ----------
# shadow
ellipse(512, 856, 448, 52, C('8f4c28'))
# back
rrect(96, 330, 832, 330, 56, INK)
rrect(108, 342, 808, 306, 48, C('17616b'))
# back cushions (left/right intact, centre hidden behind dog/fluff)
for x in (140, 596):
    rrect(x, 368, 288, 238, 38, C('1d7280'))
    rrect(x + 14, 382, 260, 210, 30, C('227e8c'))
# arms
for x in (62, 842):
    rrect(x, 486, 122, 330, 52, INK)
    rrect(x + 10, 496, 102, 310, 44, C('14555f'))
    ellipse(x + 61, 512, 52, 34, C('1d7280'))
# base / seat front
rrect(120, 640, 784, 196, 34, INK)
rrect(132, 652, 760, 172, 28, C('14555f'))
# intact seat cushions left & right (contrast with the crime scene)
for x in (158, 640):
    rrect(x, 616, 226, 92, 30, INK)
    rrect(x + 9, 625, 208, 74, 24, C('227e8c'))
    line(x + 26, 662, x + 200, 662, 5, C('17616b'))
# legs
for x in (168, 818):
    poly([(x, 828), (x + 34, 828), (x + 26, 884), (x + 6, 884)], INK)

# ---------- exploded centre cushion ----------
# torn fabric shell: jagged crater the dog is enthroned in
crater = [(330, 700), (356, 626), (404, 668), (438, 596), (486, 650), (528, 592),
          (572, 650), (616, 600), (646, 672), (694, 630), (700, 716), (640, 756),
          (386, 756)]
poly([(x, y + 10) for x, y in crater], INK)
poly(crater, C('0f454f'))
inner = [(362, 694), (404, 640), (450, 682), (500, 628), (552, 682), (604, 636),
         (650, 690), (622, 728), (400, 728)]
poly(inner, C('fff6df'))
# stuffing eruption behind dog (drawn before dog so he sits IN it)
for cx, cy, s in [(348, 656, 54), (682, 652, 56), (410, 592, 44), (620, 588, 46),
                  (512, 566, 50)]:
    cloud(cx, cy, s)
# ripped flaps curling outward over the stuffing, pale lining + jagged teeth,
# kept big and clear of the dog so the burst cushion reads at a glance
flaps = [([(404, 664), (330, 600), (262, 618), (238, 700), (318, 736), (388, 724)], '2b8a99'),
         ([(622, 664), (696, 600), (764, 618), (788, 700), (708, 736), (638, 724)], '2b8a99')]
for pts, col in flaps:
    poly([(x, y + 8) for x, y in pts], INK)
    poly(pts, C(col))
    # curled-over tip showing pale lining: a small jagged triangle at the outer corner
    tip, a, b = pts[1], pts[0], pts[2]
    poly([tip, (tip[0] + (a[0] - tip[0]) * .55, tip[1] + (a[1] - tip[1]) * .55),
          (tip[0] + (b[0] - tip[0]) * .3, tip[1] + (b[1] - tip[1]) * .3 + 26),
          (tip[0] + (b[0] - tip[0]) * .55, tip[1] + (b[1] - tip[1]) * .55)], C('a8d3d8'))
    pline([pts[2], pts[3], pts[4]], 6, INK)   # torn inner edge
# burst seam stitches, snapped, along both torn edges
for x, y in [(352, 624), (386, 612), (644, 608), (678, 620)]:
    line(x - 13, y, x + 13, y - 10, 6, C('ffd98a'))
    line(x - 13, y - 10, x + 13, y, 6, C('ffd98a'))
# airborne fluff: fewer, smaller, clearly debris (not weather)
for cx, cy, s in [(238, 486, 26), (794, 468, 28), (322, 408, 19), (714, 386, 20),
                  (158, 600, 22), (874, 594, 23)]:
    cloud(cx, cy, s)
for x, y, r in [(196, 356, 13), (828, 322, 15), (386, 286, 11), (660, 262, 12),
                (118, 706, 14), (912, 700, 14), (512, 238, 10)]:
    cloud(x, y, r)

# ---------- the dog: proud, planted, innocent ----------
GOLD, DARK, CREAM = C('e8a33d'), C('b96f24'), C('fff0d2')
# tail curled round the side, tip thumping the fluff (motion arcs)
pline([(648, 716), (724, 730), (768, 692)], 44, INK)
pline([(648, 716), (724, 730), (768, 692)], 32, GOLD)
ellipse(770, 690, 30, 24, CREAM, -.6)
for r in (52, 78):
    pts = [(770 + r * math.cos(a), 690 + r * .72 * math.sin(a)) for a in
           [x / 20 for x in range(-14, 3)]]
    pline(pts, 6, INK)
# haunches
outlined_ellipse(404, 700, 96, 104, GOLD, 8, .35)
outlined_ellipse(620, 700, 96, 104, GOLD, 8, -.35)
# body: chest out
poly([(512, 430), (612, 486), (648, 650), (612, 756), (412, 756), (376, 650), (412, 486)], INK)
poly([(512, 444), (598, 496), (632, 648), (600, 742), (424, 742), (392, 648), (426, 496)], GOLD)
# cream chest bib
poly([(512, 470), (566, 540), (556, 700), (512, 744), (468, 700), (458, 540)], CREAM)
# one front leg planted straight as a fence post (side seams only, no tube top)
poly([(448, 596), (496, 596), (498, 748), (446, 748)], GOLD)
pline([(448, 600), (446, 748)], 8, INK)
pline([(496, 600), (498, 748)], 8, INK)
pline([(472, 640), (472, 724)], 6, C('d18a2e'))   # feathering line
outlined_ellipse(472, 756, 44, 25, CREAM, 7)
for dx in (-18, 0, 18):
    line(472 + dx, 742, 472 + dx, 760, 5, INK)
# ...the other raised, pad out: TALK TO THE PAW. The denial, in one gesture.
pline([(566, 652), (616, 600)], 60, INK)
pline([(566, 652), (616, 600)], 46, GOLD)
outlined_ellipse(638, 566, 48, 54, CREAM, 8, -.2)
for dx, dy in [(-28, -26), (0, -34), (28, -26)]:   # toe beans, well inside the paw
    ellipse(638 + dx, 566 + dy, 11, 14, C('a85b4a'), dx / 60)
ellipse(638, 584, 21, 17, C('a85b4a'))               # main pad
for dx in (-28, 0, 28):                              # toe separations above beans
    line(638 + dx, 518, 638 + dx, 534, 5, INK)
# side paws peeking from haunches
for cx in (352, 672):
    outlined_ellipse(cx, 770, 48, 26, CREAM, 7)
    for dx in (-20, 0, 20):
        line(cx + dx, 756, cx + dx, 776, 5, INK)
# fluff drift burying his feet — he is IN the evidence
for cx, cy, s in [(392, 780, 56), (512, 796, 66), (636, 780, 56), (300, 796, 44), (726, 796, 46)]:
    cloud(cx, cy, s)
# ears: broad, wavy-edged retriever ears (not hound-long), darker gold
for sgn in (-1, 1):
    cx = 512 + sgn * 118
    pts = [(cx - sgn * 34, 312), (cx + sgn * 40, 330), (cx + sgn * 52, 420),
           (cx + sgn * 30, 492), (cx - sgn * 6, 512), (cx - sgn * 38, 470),
           (cx - sgn * 46, 392)]
    poly([(x + sgn * 6, y + 6) for x, y in pts], INK)
    poly(pts, DARK)
    pline([(cx + sgn * 18, 360), (cx + sgn * 26, 430), (cx + sgn * 8, 482)], 7, C('9c5a1c'))
# head held high: broad skull, golden (lighter than the ears)
outlined_ellipse(512, 386, 134, 112, C('f0b04e'), 8)
# cheek feathering: soft scallops, not points
for sgn in (-1, 1):
    for dy in (428, 458):
        ellipse(512 + sgn * 122, dy, 26, 20, C('f0b04e'))
# forehead tuft
for dx, dy in [(-36, -104), (0, -116), (36, -104)]:
    ellipse(512 + dx, 386 + dy, 26, 20, GOLD)
# muzzle
outlined_ellipse(512, 446, 72, 52, CREAM, 7)
outlined_ellipse(512, 420, 30, 21, INK, 0)
ellipse(500, 412, 9, 6, (255, 255, 255))
# mouth: tiny smug flat line, one corner up; a wisp of fluff stuck to it
pline([(512, 441), (512, 462), (478, 472), (452, 462)], 7, INK)
pline([(512, 462), (544, 470), (570, 456)], 7, INK)
cloud(574, 452, 17)
# eyes: smug half-moons glancing hard sideways, away from the wreckage
for cx in (456, 568):
    outlined_ellipse(cx, 380, 28, 22, (255, 255, 255), 6)
    ellipse(cx + 15, 384, 11, 12, INK)          # pupils parked far right
    ellipse(cx + 19, 379, 4, 4, (255, 255, 255))
    # heavy upper lid sweeping down over the top half
    poly([(cx - 30, 380), (cx - 18, 356), (cx + 20, 354), (cx + 30, 376),
          (cx + 8, 368), (cx - 14, 370)], C('f0b04e'))
    pline([(cx - 30, 378), (cx - 8, 368), (cx + 16, 368), (cx + 30, 374)], 7, INK)
# brows raised in theatrical innocence
pline([(424, 332), (456, 318), (488, 330)], 10, DARK)
pline([(536, 330), (568, 318), (600, 332)], 10, DARK)
# one tuft of fluff perched on his head like a tiny hat he refuses to explain
cloud(560, 268, 30)
cloud(512, 282, 20)
# cheek blush of pure shamelessness
ellipse(420, 436, 22, 13, C('f0a868'))
ellipse(604, 436, 22, 13, C('f0a868'))

# torn front edge of the centre cushion, stuffing spilling over it between his haunches
jag = [(356, 742), (404, 716), (448, 744), (496, 714), (544, 744), (592, 716), (640, 742),
       (668, 722), (664, 786), (364, 786)]
poly([(x, y + 7) for x, y in jag], INK)
poly(jag, C('1d7280'))
pline(jag[:8], 6, INK)
for x in (404, 496, 592):
    line(x - 12, 730, x + 12, 720, 5, C('ffd98a'))
    line(x - 12, 720, x + 12, 730, 5, C('ffd98a'))
cloud(448, 758, 34); cloud(580, 758, 34)

# foreground fluff drifts on the floor, a trail of evidence
for cx, cy, s in [(180, 872, 52), (360, 908, 62), (560, 884, 48), (748, 910, 60), (896, 862, 44)]:
    cloud(cx, cy, s)
for x, y, r in [(96, 812, 16), (936, 806, 17), (466, 844, 15), (664, 840, 14)]:
    cloud(x, y, r)

# ---------- caption ----------
# tiny 5x7 bitmap font for the denial itself
FONT = {
 'A': "01110 10001 10001 11111 10001 10001 10001", 'B': "11110 10001 10001 11110 10001 10001 11110",
 'C': "01110 10001 10000 10000 10000 10001 01110", 'D': "11100 10010 10001 10001 10001 10010 11100",
 'E': "11111 10000 10000 11110 10000 10000 11111", 'F': "11111 10000 10000 11110 10000 10000 10000",
 'G': "01110 10001 10000 10111 10001 10001 01111", 'H': "10001 10001 10001 11111 10001 10001 10001",
 'I': "01110 00100 00100 00100 00100 00100 01110", 'K': "10001 10010 10100 11000 10100 10010 10001",
 'L': "10000 10000 10000 10000 10000 10000 11111", 'M': "10001 11011 10101 10101 10001 10001 10001",
 'N': "10001 11001 10101 10011 10001 10001 10001", 'O': "01110 10001 10001 10001 10001 10001 01110",
 'P': "11110 10001 10001 11110 10000 10000 10000", 'R': "11110 10001 10001 11110 10100 10010 10001",
 'S': "01111 10000 10000 01110 00001 00001 11110", 'T': "11111 00100 00100 00100 00100 00100 00100",
 'U': "10001 10001 10001 10001 10001 10001 01110", 'V': "10001 10001 10001 10001 10001 01010 00100",
 'W': "10001 10001 10001 10101 10101 10101 01010", 'Y': "10001 10001 01010 00100 00100 00100 00100",
 "'": "00100 00100 01000 00000 00000 00000 00000", '.': "00000 00000 00000 00000 00000 01100 01100",
 ' ': "00000 00000 00000 00000 00000 00000 00000",
}
def text(s, cx, y, scale, col):
    adv = 5 * scale + 2                      # tight advance so the full denial fits the plaque
    w = len(s) * adv - 2
    x = cx - w // 2
    for ch in s:
        rows = FONT[ch].split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == '1':
                    rect(x + rx * scale, y + ry * scale, scale + 1, scale + 1, col)
        x += adv

rrect(122, 934, 780, 66, 30, INK)
rrect(130, 942, 764, 50, 24, C('fff6df'))
text("IT WAS LIKE THAT WHEN I GOT HERE.", 512, 954, 4, INK)

# ---------- write PNG ----------
def chunk(tag, data):
    c = struct.pack('>I', len(data)) + tag + data
    return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = (b'\x89PNG\r\n\x1a\n'
       + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
       + chunk(b'IDAT', zlib.compress(raw, 9))
       + chunk(b'IEND', b''))
os.makedirs('/output', exist_ok=True)
with open('/output/entry.png', 'wb') as f:
    f.write(png)
print('wrote /output/entry.png', len(png), 'bytes')
