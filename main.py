#!/usr/bin/env python3
"""Night Shift Operator - retro-futuristic mission patch.
Pure Python stdlib. Writes a deterministic 1024x1024 PNG.
Usage: python3 main.py [output_path]   (default /output/entry.png,
or $ENTRY_PNG if set)."""
import math, os, struct, sys, zlib

W = H = 1024
SS = 2                      # supersample factor for antialiasing
CW, CH = W * SS, H * SS
buf = bytearray(CW * CH * 3)

# palette (mid-century screen print)
INK    = (10, 22, 46)       # deep space navy
INK2   = (16, 36, 72)
CREAM  = (242, 230, 201)
PAPER  = (250, 244, 222)
ORANGE = (232, 93, 38)
RED    = (193, 39, 45)
YELLOW = (255, 197, 61)
TEAL   = (46, 196, 182)
SKY    = (96, 165, 216)
STEEL  = (140, 160, 184)
DARK   = (6, 12, 28)

def px(x, y, c):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        buf[i:i+3] = bytes(c)

def fill_span(y, x0, x1, c):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0); x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

def poly(pts, c):
    """Scanline polygon fill; pts in 1024-space."""
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    y0, y1 = int(min(ys)), int(max(ys))
    n = len(p)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, yy1 = p[i]; x2, yy2 = p[(i + 1) % n]
            if (yy1 <= yc < yy2) or (yy2 <= yc < yy1):
                xs.append(x1 + (yc - yy1) * (x2 - x1) / (yy2 - yy1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_span(y, int(math.ceil(xs[i] - 0.5)), int(math.floor(xs[i+1] - 0.5)), c)

def circle(cx, cy, r, c):
    cx, cy, r = cx * SS, cy * SS, r * SS
    for y in range(int(cy - r), int(cy + r) + 1):
        dy = y + 0.5 - cy
        if abs(dy) >= r:
            continue
        dx = math.sqrt(r * r - dy * dy)
        fill_span(y, int(math.ceil(cx - dx - 0.5)), int(math.floor(cx + dx - 0.5)), c)

def ring(cx, cy, r_out, r_in, c):
    cx, cy = cx * SS, cy * SS
    ro, ri = r_out * SS, r_in * SS
    for y in range(int(cy - ro), int(cy + ro) + 1):
        dy = y + 0.5 - cy
        if abs(dy) >= ro:
            continue
        dxo = math.sqrt(ro * ro - dy * dy)
        if abs(dy) < ri:
            dxi = math.sqrt(ri * ri - dy * dy)
            fill_span(y, int(math.ceil(cx - dxo - .5)), int(math.floor(cx - dxi - .5)), c)
            fill_span(y, int(math.ceil(cx + dxi - .5)), int(math.floor(cx + dxo - .5)), c)
        else:
            fill_span(y, int(math.ceil(cx - dxo - .5)), int(math.floor(cx + dxo - .5)), c)

def rect(x0, y0, x1, y1, c):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)

def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)

def line(x1, y1, x2, y2, w, c):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], c)
    circle(x1, y1, w / 2, c); circle(x2, y2, w / 2, c)

def star4(cx, cy, r, c):
    k = r * 0.18
    poly([(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k),
          (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)], c)

def star5(cx, cy, r, c, rot=-math.pi / 2):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = rot + i * math.pi / 5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(pts, c)

# ---- 5x7 bitmap font (rows top->bottom, '#' = ink) ----
FONT = {
 'A': ".###./#...#/#####/#...#/#...#/#...#/#...#",
 'B': "####./#...#/####./#...#/#...#/#...#/####.",
 'C': ".####/#..../#..../#..../#..../#..../.####",
 'D': "###../#..#./#...#/#...#/#...#/#..#./###..",
 'E': "#####/#..../####./#..../#..../#..../#####",
 'F': "#####/#..../####./#..../#..../#..../#....",
 'G': ".####/#..../#..../#.###/#...#/#...#/.###.",
 'H': "#...#/#...#/#####/#...#/#...#/#...#/#...#",
 'I': "#####/..#../..#../..#../..#../..#../#####",
 'J': "..###/...#./...#./...#./...#./#..#./.##..",
 'K': "#...#/#..#./#.#../##.../#.#../#..#./#...#",
 'L': "#..../#..../#..../#..../#..../#..../#####",
 'M': "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
 'N': "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
 'O': ".###./#...#/#...#/#...#/#...#/#...#/.###.",
 'P': "####./#...#/####./#..../#..../#..../#....",
 'Q': ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#",
 'R': "####./#...#/####./#.#../#..#./#...#/#...#",
 'S': ".####/#..../#..../.###./....#/....#/####.",
 'T': "#####/..#../..#../..#../..#../..#../..#..",
 'U': "#...#/#...#/#...#/#...#/#...#/#...#/.###.",
 'V': "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
 'W': "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
 'X': "#...#/.#.#./..#../..#../..#../.#.#./#...#",
 'Y': "#...#/#...#/.#.#./..#../..#../..#../..#..",
 'Z': "#####/....#/...#./..#../.#.../#..../#####",
 '0': ".###./#..##/#.#.#/##..#/#...#/#...#/.###.",
 '1': "..#../.##../..#../..#../..#../..#../#####",
 '2': ".###./#...#/....#/...#./..#../.#.../#####",
 '3': "####./....#/....#/.###./....#/....#/####.",
 '4': "...#./..##./.#.#./#..#/#####/...#./...#.",
 '5': "#####/#..../####./....#/....#/#...#/.###.",
 '6': ".###./#..../#..../####./#...#/#...#/.###.",
 '7': "#####/....#/...#./..#../..#../..#../..#..",
 '8': ".###./#...#/#...#/.###./#...#/#...#/.###.",
 '9': ".###./#...#/#...#/.####/....#/....#/.###.",
 '*': "...../#.#.#/.###./#####/.###./#.#.#/.....",
 '-': "...../...../...../#####/...../...../.....",
 '.': "...../...../...../...../...../.##../.##..",
 ' ': "...../...../...../...../...../...../.....",
}

def glyph(cx, cy, ch, scale, c, rot=0.0):
    """Draw one glyph centred at (cx,cy), rotated by rot radians."""
    rows = FONT[ch].split('/')
    cs, sn = math.cos(rot), math.sin(rot)
    cell = scale
    for ry, row in enumerate(rows):
        for rx, bit in enumerate(row):
            if bit != '#':
                continue
            lx = (rx - 2) * cell
            ly = (ry - 3) * cell
            gx = cx + lx * cs - ly * sn
            gy = cy + lx * sn + ly * cs
            # rotated square cell
            h = cell * 0.58
            pts = []
            for dx, dy in ((-h, -h), (h, -h), (h, h), (-h, h)):
                pts.append((gx + dx * cs - dy * sn, gy + dx * sn + dy * cs))
            poly(pts, c)

def arc_text(text, cx, cy, radius, scale, c, top=True, spread=None):
    n = len(text)
    step = (spread / max(n - 1, 1)) if spread else (6.4 * scale / radius)
    total = step * (n - 1)
    for i, ch in enumerate(text):
        if top:
            a = -math.pi / 2 - total / 2 + i * step
            rot = a + math.pi / 2
        else:
            a = math.pi / 2 + total / 2 - i * step
            rot = a - math.pi / 2
        glyph(cx + radius * math.cos(a), cy + radius * math.sin(a), ch, scale, c, rot)

def flat_text(text, cx, cy, scale, c, tracking=6.4):
    w = tracking * scale * (len(text) - 1)
    for i, ch in enumerate(text):
        glyph(cx - w / 2 + i * tracking * scale, cy, ch, scale, c, 0.0)

def draw():
    CX = CY = 512
    # background: deep night with faint field stars
    rect(0, 0, 1024, 1024, DARK)
    seed = 1234567
    def rnd():
        nonlocal seed
        seed = (seed * 1103515245 + 12345) & 0x7fffffff
        return seed / 0x7fffffff
    for _ in range(140):
        x, y = rnd() * 1024, rnd() * 1024
        if math.hypot(x - CX, y - CY) < 500:
            continue
        r = 1.5 + rnd() * 2.5
        circle(x, y, r, (90, 110, 150))

    # patch body: cream rim, orange pinstripe, navy field
    circle(CX, CY, 492, CREAM)
    circle(CX, CY, 470, ORANGE)
    circle(CX, CY, 458, INK)
    # stitched seam dashes on the cream rim
    for i in range(72):
        a = i * 2 * math.pi / 72
        x, y = CX + 481 * math.cos(a), CY + 481 * math.sin(a)
        line(x - 7 * math.sin(a), y + 7 * math.cos(a),
             x + 7 * math.sin(a), y - 7 * math.cos(a), 4.5, RED)

    # retro striped sun / moon disc behind the operator
    SX, SY, SR = CX, 500, 300
    bands = [(YELLOW, 0.00), (255, 170, 60), (ORANGE, 0), (RED, 0)]
    band_cols = [YELLOW, (255, 166, 66), ORANGE, (214, 64, 48), RED, (165, 32, 48)]
    nb = len(band_cols)
    for i, col in enumerate(band_cols):
        y_top = SY - SR + 2 * SR * i / nb
        y_bot = SY - SR + 2 * SR * (i + 1) / nb
        gap = 3 + i * 3.5          # widening screen-print gaps downward
        # horizontal slice of the disc
        steps = 60
        pts_top, pts_bot = [], []
        for s in range(steps + 1):
            yy = y_top + (y_bot - gap - y_top) * s / steps
            dy = yy - SY
            if abs(dy) >= SR:
                continue
            dx = math.sqrt(SR * SR - dy * dy)
            pts_top.append((SX - dx, yy))
            pts_bot.append((SX + dx, yy))
        if pts_top:
            poly(pts_top + pts_bot[::-1], col)

    # stars + crescent moon in the navy field
    for (x, y, r) in [(250, 300, 16), (790, 270, 13), (180, 520, 11),
                      (850, 500, 15), (310, 190, 10), (720, 170, 11)]:
        star4(x, y, r, PAPER)
    star4(812, 330, 26, YELLOW)
    star4(214, 392, 20, TEAL)

    # orbit ring (tilted ellipse) behind robot, satellite on it
    def ellipse_pts(cx, cy, a, b, tilt, a0, a1, n=90):
        pts = []
        for i in range(n + 1):
            t = a0 + (a1 - a0) * i / n
            ex, ey = a * math.cos(t), b * math.sin(t)
            pts.append((cx + ex * math.cos(tilt) - ey * math.sin(tilt),
                        cy + ex * math.sin(tilt) + ey * math.cos(tilt)))
        return pts
    for (a0, a1) in [(math.pi * 0.95, math.pi * 2.02)]:
        pts = ellipse_pts(CX, 540, 392, 128, -0.32, a0, a1)
        for i in range(len(pts) - 1):
            line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 9, TEAL)

    # ---- robot operator ----
    # torso
    poly([(392, 800), (632, 800), (600, 620), (424, 620)], STEEL)
    poly([(392, 800), (632, 800), (624, 742), (400, 742)], INK2)
    rrect(452, 648, 572, 742, 18, CREAM)
    circle(512, 686, 30, INK)
    circle(512, 686, 23, TEAL)
    line(512, 686, 528, 670, 7, INK)          # gauge needle
    circle(512, 686, 6, ORANGE)
    for i, col in enumerate((RED, YELLOW, TEAL)):
        circle(478 + i * 34, 726, 9, col)
    # shoulders / arms
    circle(408, 648, 46, ORANGE); circle(616, 648, 46, ORANGE)
    circle(408, 648, 30, YELLOW); circle(616, 648, 30, YELLOW)
    line(398, 676, 330, 770, 52, STEEL)
    line(626, 676, 700, 758, 52, STEEL)
    # claw hands
    for hx, hy, sgn in ((322, 786, -1), (708, 774, 1)):
        circle(hx, hy, 30, CREAM)
        for da in (-0.7, 0.0, 0.7):
            line(hx, hy, hx + sgn * 44 * math.cos(da), hy + 40 * math.sin(da) + 16, 15, CREAM)
    # neck + head dome
    rect(478, 588, 546, 632, INK2)
    for i in range(3):
        rect(478, 596 + i * 12, 546, 602 + i * 12, TEAL)
    rrect(386, 352, 638, 600, 92, CREAM)
    rrect(386, 352, 638, 600, 92, CREAM)
    # dome shading stripe
    poly([(386, 470), (430, 380), (470, 352), (440, 352), (398, 430), (386, 470)], (222, 208, 172))
    # ear dials
    circle(384, 492, 34, ORANGE); circle(640, 492, 34, ORANGE)
    circle(384, 492, 19, INK);    circle(640, 492, 19, INK)
    circle(384, 492, 8, YELLOW);  circle(640, 492, 8, YELLOW)
    # visor
    rrect(424, 420, 600, 540, 52, INK)
    rrect(424, 420, 600, 540, 52, INK)
    # glowing eyes + smile grille
    circle(476, 472, 21, TEAL); circle(548, 472, 21, TEAL)
    circle(476, 472, 9, PAPER); circle(548, 472, 9, PAPER)
    for i in range(5):
        x = 472 + i * 20
        line(x, 516, x, 532, 8, TEAL)
    # forehead lamp + antenna with star
    line(512, 356, 512, 282, 13, STEEL)
    star5(512, 252, 42, CREAM)
    star5(512, 252, 34, RED)
    circle(512, 392, 15, RED)
    circle(512, 392, 15, RED)
    circle(507, 387, 5, PAPER)

    # front half of orbit ring crossing the torso
    pts = ellipse_pts(CX, 540, 392, 128, -0.32, math.pi * 0.02, math.pi * 0.95)
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 9, TEAL)
    # satellite riding the ring (upper right)
    sx, sy = 212, 652
    rrect(sx - 20, sy - 16, sx + 20, sy + 16, 6, CREAM)
    rect(sx - 78, sy - 13, sx - 26, sy + 13, SKY)
    rect(sx + 26, sy - 13, sx + 78, sy + 13, SKY)
    circle(sx, sy, 8, RED)

    # lettering on the navy field
    arc_text("NIGHT SHIFT OPERATOR", CX, CY, 404, 8.8, CREAM, top=True, spread=2.42)
    arc_text("AUTONOMOUS UNIT", CX, CY, 404, 9.4, YELLOW, top=False, spread=1.98)
    star5(148, 512, 22, ORANGE)
    star5(876, 512, 22, ORANGE)

def downsample():
    out = bytearray(W * H * 3)
    n = SS * SS
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]; g += buf[i+1]; b += buf[i+2]
            o = (y * W + x) * 3
            out[o] = r // n; out[o+1] = g // n; out[o+2] = b // n
    return bytes(out)

def write_png(path, raw):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    scan = b"".join(b"\x00" + raw[y * W * 3:(y + 1) * W * 3] for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(scan, 9))
           + chunk(b"IEND", b""))
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)

def main():
    out = (sys.argv[1] if len(sys.argv) > 1
           else os.environ.get("ENTRY_PNG", "/output/entry.png"))
    draw()
    write_png(out, downsample())
    print(out)

if __name__ == "__main__":
    main()
