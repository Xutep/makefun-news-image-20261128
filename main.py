#!/usr/bin/env python3
"""news-image-20261128: a one-page newspaper front page that sums up the
world news of Saturday 28 November 2026 in a single 1024x1024 PNG.

Pure Python standard library: the program draws every pixel itself
(a tiny 5x7 bitmap font, rectangles, lines, circles, triangles) and
writes the PNG by hand with zlib. No network, no files read, no time
or randomness: two runs produce byte-identical output.

Six stories, all events that happened or were first reported on
28 November 2026 (AP / Reuters / AFP reporting that day):
  1. Kunar, Afghanistan - blast beside a school kills 7 pupils
  2. Ukraine / Russia - record drone night, Black Sea truce offer
  3. Riyadh - Houthi cruise missile aimed at the capital shot down
  4. Victoria, Australia - Liberals end 12 years of Labor rule
  5. Taiwan - local elections and nuclear referendum under pressure
  6. Kenya - cult leader Mackenzie guilty over 123 deaths
Plus a ticker: Uganda's first mRNA Ebola vaccine trial in Africa,
Germany's record EUR 556bn budget, two MSF staff killed in Gaza.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)   # newsprint cream
INK = (18, 18, 18)        # headline black
NAVY = (20, 36, 62)       # masthead band
NAVY_LT = (38, 58, 92)
RED = (178, 34, 34)       # accent red
GOLD = (201, 162, 39)
CREAM = (250, 246, 235)
GREY = (110, 108, 100)
LINE = (60, 58, 50)
SKY = (168, 198, 222)
SKY_DUSK = (232, 164, 96)
NIGHT = (16, 24, 48)
GREEN = (46, 110, 62)
ORANGE = (224, 122, 32)
YELLOW = (244, 196, 66)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 pixels, '#' = ink. Uppercase, digits and the
# punctuation this page needs; anything else renders as a blank.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
}

FONT.update({
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#..##", "#..##"),
})

CHAR_W = 6  # 5 px glyph + 1 px gap, before scaling


def text_width(s, scale):
    """Pixel width of s rendered at scale (trailing gap trimmed)."""
    s = s.upper()
    return max(0, len(s) * CHAR_W * scale - scale)


def wrap_text(s, max_chars):
    """Greedy word wrap of s into lines of at most max_chars characters."""
    words, lines, cur = s.upper().split(), [], ""
    for w in words:
        nxt = w if not cur else cur + " " + w
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    """An RGB pixel buffer with tiny vector drawing helpers."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def line(self, x0, y0, x1, y1, c, t=1):
        """Bresenham line, t = thickness in pixels."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, half = dx - dy, t // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for dy in range(-r - t, r + t + 1):
            for dx in range(-r - t, r + t + 1):
                d = (dx * dx + dy * dy) ** 0.5
                if r - t / 2 <= d <= r + t / 2:
                    self.set(cx + dx, cy + dy, c)

    def triangle(self, p1, p2, p3, c):
        xs = sorted([p1, p2, p3], key=lambda p: p[1])
        (x1, y1), (x2, y2), (x3, y3) = xs
        for y in range(y1, y3 + 1):
            xa = x1 + (x2 - x1) * (y - y1) / (y2 - y1) if y2 != y1 else x1
            xb = x1 + (x3 - x1) * (y - y1) / (y3 - y1) if y3 != y1 else x1
            if y > y2:
                xa = x2 + (x3 - x2) * (y - y2) / (y3 - y2) if y3 != y2 else x2
            lo, hi = sorted((int(xa), int(xb)))
            self.fill_rect(lo, y, hi - lo + 1, 1, c)

    def starburst(self, cx, cy, r1, r2, n, c):
        """Spiky explosion: n triangles radiating from (cx, cy)."""
        import math
        for k in range(n):
            a = 2 * math.pi * k / n
            a2 = 2 * math.pi * (k + 0.5) / n
            tip = (int(cx + r2 * math.cos(a)), int(cy + r2 * math.sin(a)))
            base1 = (int(cx + r1 * math.cos(a2 - 0.22)),
                     int(cy + r1 * math.sin(a2 - 0.22)))
            base2 = (int(cx + r1 * math.cos(a2 + 0.22)),
                     int(cy + r1 * math.sin(a2 + 0.22)))
            self.triangle(tip, base1, base2, c)
        self.circle(cx, cy, r1, c)

    def text(self, s, x, y, scale, c, bold=False):
        """Draw uppercase text; returns the x just past the last glyph."""
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == "#":
                        self.fill_rect(cx + col * scale, y + r * scale,
                                       scale, scale, c)
                        if bold:
                            self.fill_rect(cx + col * scale + 1,
                                           y + r * scale, scale, scale, c)
            cx += CHAR_W * scale
        return cx

    def text_centred(self, s, cx, y, scale, c, bold=False):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, c, bold)


# -------------------------------------------------------------- PNG writer
def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, cv):
    """Write the canvas as a plain RGB PNG (filter 0 on every scanline)."""
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
           + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------- story illustrations
# Every scene draws inside the rectangle (x, y, w, h) it is given.

def scene_kunar(cv, x, y, w, h):
    """School building under a burst of orange flame and grey smoke."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.fill_rect(x, y + h - 26, w, 26, (122, 142, 110))          # ground
    bx, by, bw, bh = x + w // 2 - 78, y + h - 26 - 74, 156, 74  # school
    cv.fill_rect(bx, by, bw, bh, CREAM)
    cv.triangle((bx - 12, by), (bx + bw + 12, by),
                (bx + bw // 2, by - 30), RED)                   # roof
    for i in range(4):                                            # windows
        cv.fill_rect(bx + 14 + i * 36, by + 14, 20, 20, NAVY_LT)
    cv.fill_rect(bx + bw // 2 - 11, by + bh - 26, 22, 26, (90, 60, 40))
    ex, ey = bx + bw // 2, by - 44                                # explosion
    cv.starburst(ex, ey, 12, 40, 12, ORANGE)
    cv.starburst(ex, ey, 7, 24, 10, YELLOW)
    cv.circle(ex - 52, ey - 26, 14, (120, 118, 112))             # smoke
    cv.circle(ex + 56, ey - 20, 11, (120, 118, 112))
    cv.circle(ex - 30, ey - 40, 9, (140, 138, 130))
    cv.fill_rect(x, y + h - 4, w, 4, RED)


def scene_ukraine(cv, x, y, w, h):
    """Night sky: drones, searchlight beams, one orange burst, moon."""
    cv.fill_rect(x, y, w, h, NIGHT)
    for sx, sy in ((18, 14), (52, 30), (90, 10), (150, 26), (210, 12),
                   (260, 34), (300, 16), (120, 44), (230, 46)):
        cv.fill_rect(x + sx, y + sy, 2, 2, (220, 220, 200))     # stars
    cv.circle(x + w - 42, y + 30, 16, (238, 232, 200))           # moon
    cv.triangle((x + 30, y + h), (x + 150, y + h),
                (x + 210, y + 18), (120, 130, 170))              # beam 1
    cv.triangle((x + w - 40, y + h), (x + w - 160, y + h),
                (x + w - 90, y + 10), (120, 130, 170))           # beam 2
    for dx, dy in ((70, 60), (150, 42), (235, 66)):              # drones
        cv.line(x + dx - 8, y + dy - 6, x + dx + 8, y + dy + 6, INK, 2)
        cv.line(x + dx - 8, y + dy + 6, x + dx + 8, y + dy - 6, INK, 2)
        cv.circle(x + dx, y + dy, 3, RED)
    cv.starburst(x + w // 2, y + 34, 6, 18, 8, ORANGE)           # burst
    cv.fill_rect(x, y + h - 4, w, 4, RED)


def scene_riyadh(cv, x, y, w, h):
    """Dusk skyline, a missile arc climbing, an interception burst."""
    cv.fill_rect(x, y, w, h, SKY_DUSK)
    cv.circle(x + w - 40, y + 26, 15, (250, 220, 150))           # low sun
    for bx, bw, bh in ((8, 46, 52), (60, 34, 78), (100, 52, 44),
                       (158, 30, 88), (194, 44, 58), (244, 36, 70),
                       (286, 40, 46)):
        cv.fill_rect(x + bx, y + h - 26 - bh, bw, bh, NAVY)     # towers
        for wy in range(y + h - 26 - bh + 8, y + h - 30, 14):
            cv.fill_rect(x + bx + 8, wy, 5, 6, YELLOW)          # lit windows
    cv.fill_rect(x, y + h - 26, w, 26, (90, 70, 60))             # ground
    # missile arc: a dotted curve rising from the right
    import math
    for t in range(0, 21):
        ax = x + w - 20 - t * 12
        ay = y + h - 40 - int(62 * math.sin(t * math.pi / 20))
        cv.circle(ax, ay, 3, INK)
    cv.starburst(x + 52, y + 30, 7, 22, 10, YELLOW)              # intercept
    cv.starburst(x + 52, y + 30, 4, 13, 8, ORANGE)
    cv.fill_rect(x, y + h - 4, w, 4, RED)


def scene_victoria(cv, x, y, w, h):
    """Ballot box with a big green tick: the verdict of the voters."""
    cv.fill_rect(x, y, w, h, (214, 232, 205))
    cv.fill_rect(x + 20, y + h - 30, w - 40, 30, GREEN)          # base
    bx, by, bw, bh = x + w // 2 - 62, y + 26, 124, 56
    cv.fill_rect(bx, by, bw, bh, (250, 246, 232))                # box
    cv.fill_rect(bx - 8, by - 8, bw + 16, 10, GOLD)              # lid
    cv.fill_rect(bx + bw // 2 - 22, by - 8, 44, 4, INK)          # slot
    cv.line(bx + 18, by + 28, bx + 46, by + 48, GREEN, 7)        # tick
    cv.line(bx + 46, by + 48, bx + 104, by + 4, GREEN, 7)
    cv.fill_rect(x + 16, y + h - 52, 60, 16, RED)                # LABOR tag
    cv.text("LABOR", x + 20, y + h - 50, 1, CREAM)
    cv.fill_rect(x + w - 76, y + h - 52, 60, 16, NAVY)           # LIBERAL tag
    cv.text("LIB", x + w - 70, y + h - 50, 1, CREAM)
    cv.fill_rect(x, y + h - 4, w, 4, RED)


def scene_taiwan(cv, x, y, w, h):
    """Voting booth and ballot box, a power-station tower behind."""
    cv.fill_rect(x, y, w, h, (206, 222, 236))
    # cooling tower silhouette at the right
    cv.fill_rect(x + w - 112, y + 10, 70, h - 36, (150, 158, 168))
    cv.fill_rect(x + w - 118, y + 6, 82, 8, (150, 158, 168))
    bx, by = x + 28, y + 16
    cv.fill_rect(bx, by, 150, 58, NAVY)                          # booth
    cv.fill_rect(bx + 12, by + 10, 126, 38, CREAM)               # paper
    cv.line(bx + 28, by + 32, bx + 46, by + 44, RED, 5)          # tick
    cv.line(bx + 46, by + 44, bx + 92, by + 14, RED, 5)
    cv.fill_rect(bx + 18, by + 14, 50, 4, GREY)
    # ballot box in front of the booth
    qx, qy = x + 210, y + h - 58
    cv.fill_rect(qx, qy, 62, 32, (250, 246, 232))
    cv.fill_rect(qx - 5, qy - 6, 72, 8, GOLD)
    cv.fill_rect(qx + 19, qy - 6, 24, 3, INK)
    cv.fill_rect(x, y + h - 26, w, 26, (122, 142, 110))
    cv.fill_rect(x, y + h - 4, w, 4, RED)


def scene_kenya(cv, x, y, w, h):
    """Courthouse pediment and columns, scales of justice in the middle."""
    cv.fill_rect(x, y, w, h, (232, 222, 200))
    cx = x + w // 2
    cv.triangle((cx - 130, y + 26), (cx + 130, y + 26), (cx, y + 2), NAVY)
    for i in (-1, 1):
        px = cx + i * 74
        cv.fill_rect(px - 16, y + 30, 32, 6, GOLD)               # capital
        cv.fill_rect(px - 12, y + 36, 24, 28, CREAM)             # column
        cv.fill_rect(px - 16, y + 64, 32, 6, GOLD)               # base
    cv.fill_rect(cx - 150, y + 70, 300, 8, NAVY)                 # steps
    # scales hanging from the pediment, between the columns
    sx, sy = cx, y + 46
    cv.line(sx, sy - 16, sx, sy + 10, INK, 3)
    cv.line(sx - 30, sy - 12, sx + 30, sy - 12, INK, 3)
    cv.line(sx - 30, sy - 12, sx - 40, sy + 6, INK, 2)
    cv.line(sx - 30, sy - 12, sx - 20, sy + 6, INK, 2)
    cv.triangle((sx - 46, sy + 6), (sx - 14, sy + 6), (sx - 30, sy + 14),
                GOLD)
    cv.line(sx + 30, sy - 12, sx + 40, sy + 6, INK, 2)
    cv.line(sx + 30, sy - 12, sx + 20, sy + 6, INK, 2)
    cv.triangle((sx + 14, sy + 6), (sx + 46, sy + 6), (sx + 30, sy + 14),
                GOLD)
    cv.fill_rect(x, y + h - 4, w, 4, RED)


# ------------------------------------------------------------- page layout
def story_cell(cv, x, y, w, h, kicker, headline, body, scene,
               scene_h, head_scale=2):
    """One story: illustration on top, kicker, headline, body text."""
    scene(cv, x, y, w, scene_h)
    cy = y + scene_h + 10
    cv.text(kicker, x + 2, cy, 2, RED, bold=True)
    cy += 22
    inner = w - 8
    hlines = wrap_text(headline, max(8, inner // (CHAR_W * head_scale)))
    for ln in hlines:
        cv.text(ln, x + 2, cy, head_scale, INK, bold=True)
        cy += 7 * head_scale + 5
    cy += 2
    blines = wrap_text(body, max(8, inner // (CHAR_W * 2)))
    for ln in blines:
        if cy + 14 > y + h - 4:
            break
        cv.text(ln, x + 2, cy, 2, INK)
        cy += 18


def compose():
    cv = Canvas(W, H, PAPER)
    # outer frame
    cv.fill_rect(0, 0, W, 4, INK)
    cv.fill_rect(0, H - 4, W, 4, INK)
    cv.fill_rect(0, 0, 4, H, INK)
    cv.fill_rect(W - 4, 0, 4, H, INK)

    # ---- masthead ------------------------------------------------------
    cv.fill_rect(8, 8, W - 16, 124, NAVY)
    cv.fill_rect(8, 8, W - 16, 4, GOLD)
    cv.text_centred("THE WORLD IN ONE PAGE", W // 2, 26, 5, CREAM, bold=True)
    cv.text_centred("SATURDAY 28 NOVEMBER 2026", W // 2, 76, 3, GOLD,
                    bold=True)
    cv.text_centred("SIX STORIES THAT DEFINED THE DAY", W // 2, 108, 2,
                    CREAM)
    cv.fill_rect(8, 132, W - 16, 6, RED)

    # ---- lead story: Kunar --------------------------------------------
    ly = 146
    scene_kunar(cv, 16, ly + 4, 320, 244)
    tx = 356
    cv.text("AFGHANISTAN - KUNAR", tx, ly + 6, 2, RED, bold=True)
    cv.fill_rect(tx, ly + 28, 652, 3, INK)
    hl = wrap_text("SEVEN PUPILS KILLED IN BLAST BESIDE SCHOOL", 26)
    hy = ly + 42
    for ln in hl:
        cv.text(ln, tx, hy, 4, INK, bold=True)
        hy += 36
    body = ("AN EXPLOSION AT A DEPOT HOLDING MINING EXPLOSIVES BESIDE A "
            "MIDDLE SCHOOL IN ASADABAD KILLED SEVEN STUDENTS ON SATURDAY "
            "MORNING AND INJURED ABOUT 99. OFFICIALS BLAME NEGLIGENCE "
            "AT THE DEPOT.")
    by = hy + 10
    for ln in wrap_text(body, 54):
        cv.text(ln, tx, by, 2, INK)
        by += 18
    cv.text("7 KILLED - ABOUT 99 INJURED - SATURDAY MORNING", tx, by + 6,
            2, RED, bold=True)
    cv.fill_rect(16, 406, W - 32, 3, INK)

    # ---- row 2: Ukraine, Riyadh, Victoria ------------------------------
    ry = 416
    rh = 258
    story_cell(cv, 16, ry, 322, rh, "UKRAINE - RUSSIA",
               "RECORD DRONE NIGHT AS KYIV OFFERS BLACK SEA TRUCE",
               "RUSSIA SAID IT DOWNED 1,246 UKRAINIAN DRONES "
               "OVERNIGHT. KYIV OFFERED A BLACK SEA CEASEFIRE FOR "
               "GRAIN SHIPS.",
               scene_ukraine, 96)
    story_cell(cv, 350, ry, 322, rh, "SAUDI ARABIA - YEMEN",
               "HOUTHI MISSILE AIMED AT RIYADH SHOT DOWN",
               "SAUDI AIR DEFENCES SHOT DOWN A HOUTHI CRUISE MISSILE "
               "AIMED AT RIYADH, THE THIRD SUCH ATTACK IN 72 HOURS.",
               scene_riyadh, 96)
    story_cell(cv, 684, ry, 324, rh, "AUSTRALIA - VICTORIA",
               "LIBERALS END 12 YEARS OF LABOR RULE",
               "THE LIBERALS WON A LANDSLIDE IN VICTORIA, ENDING 12 "
               "YEARS OF LABOR RULE. JESS WILSON WILL BE PREMIER.",
               scene_victoria, 96)
    cv.fill_rect(16, 682, W - 32, 3, INK)

    # ---- row 3: Taiwan, Kenya ------------------------------------------
    ty = 692
    th = 240
    story_cell(cv, 16, ty, 490, th, "TAIWAN",
               "TAIWAN VOTES AS CHINA SENDS WARPLANES",
               "TAIWAN VOTED IN LOCAL ELECTIONS AND A NUCLEAR "
               "REFERENDUM AS 33 CHINESE WARPLANES AND 8 WARSHIPS "
               "CIRCLED THE ISLAND.",
               scene_taiwan, 80, head_scale=2)
    story_cell(cv, 518, ty, 490, th, "KENYA - SHAKAHOLA",
               "CULT LEADER GUILTY OVER 123 DEATHS",
               "A MOMBASA COURT FOUND PAUL MACKENZIE GUILTY OF THE "
               "MANSLAUGHTER OF 123 FOLLOWERS HE TOLD TO FAST TO "
               "DEATH.",
               scene_kenya, 80, head_scale=2)

    # ---- ticker ---------------------------------------------------------
    cv.fill_rect(8, 940, W - 16, 52, NAVY)
    cv.text_centred("ALSO TODAY: UGANDA STARTS AFRICA'S FIRST MRNA EBOLA "
                    "VACCINE TRIAL", W // 2, 948, 2, GOLD, bold=True)
    cv.text_centred("GERMANY PASSES RECORD EUR 556BN BUDGET - TWO MSF "
                    "STAFF KILLED IN GAZA", W // 2, 970, 2, CREAM)

    # ---- footer ---------------------------------------------------------
    cv.text_centred("SOURCES: AP - REUTERS - AFP - DRAWN ENTIRELY BY CODE",
                    W // 2, 1000, 2, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, compose())
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
