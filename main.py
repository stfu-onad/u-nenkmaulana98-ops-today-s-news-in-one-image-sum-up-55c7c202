#!/usr/bin/env python3
"""THE WORLD TODAY - Monday 7 December 2026 front page.

Builds one newspaper-style front page (1024x1024 PNG) summing up the
world news of Monday 7 December 2026, from stories reported on the
morning of that day (Asia). Pure Python standard library only: no
Pillow, no fonts from disk, no network, no clock. The PNG encoder,
the canvas, the drawing primitives and a 5x7 bitmap font are all
implemented in this file. Fully deterministic: two runs produce
byte-identical PNGs. Writes entry.png into MAKEFUN_OUTPUT_DIR
(default /output).
"""
import os
import random
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 231)
INK = (20, 20, 20)
MUTED = (74, 74, 74)
RED = (163, 22, 33)
BLUE = (31, 58, 95)
GOLD = (176, 141, 60)
RULE = (60, 60, 60)
SKY = (214, 228, 240)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 pixels, "#" = on, "." = off.
FONT = {
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    '"': [".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "$": ["..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."],
    "%": ["##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#.##.", "#..##"],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "*": [".....", "..#..", "#.#.#", ".###.", "#.#.#", "..#..", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    ",": [".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."],
    "-": [".....", ".....", ".....", ".###.", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."],
    "<": ["...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    ">": [".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."],
    "?": [".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."],
    "@": [".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "[": [".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."],
    "\\": ["#....", ".#...", ".#...", "..#..", "...#.", "...#.", "....#"],
    "]": [".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."],
    "^": ["..#..", ".#.#.", "#...#", ".....", ".....", ".....", "....."],
    "_": [".....", ".....", ".....", ".....", ".....", ".....", "#####"],
    "`": [".#...", "..#..", ".....", ".....", ".....", ".....", "....."],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "c": [".....", ".....", ".###.", "#...#", "#....", "#...#", ".###."],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "f": ["..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."],
    "g": [".....", ".####", "#...#", "#...#", ".####", "....#", ".###."],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "j": ["...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."],
    "k": ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."],
    "l": [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "p": [".....", ".....", "####.", "#...#", "####.", "#....", "#...."],
    "q": [".....", ".....", ".####", "#...#", ".####", "....#", "....#"],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": [".#...", ".#...", "###..", ".#...", ".#...", ".#...", "..##."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "w": [".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "y": [".....", ".....", "#...#", "#...#", ".####", "....#", ".###."],
    "z": [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
    "{": ["...##", "..#..", "..#..", ".##..", "..#..", "..#..", "...##"],
    "|": ["..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "}": ["##...", "..#..", "..#..", "..##.", "..#..", "..#..", "##..."],
    "~": [".....", ".....", ".....", ".#..#", "#.#.#", ".....", "....."],
}
QUESTION = FONT["?"]


def glyph(ch):
    return FONT.get(ch, QUESTION)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill(bg)

    def fill(self, color):
        r, g, b = color
        self.px[:] = bytes((r, g, b)) * (self.w * self.h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x0, x1, y, color, width=1):
        for t in range(width):
            self.fill_rect(x0, y + t, x1, y + t + 1, color)

    def vline(self, x, y0, y1, color, width=1):
        for t in range(width):
            self.fill_rect(x + t, y0, x + t + 1, y1, color)

    def rect_outline(self, x0, y0, x1, y1, color, width=1):
        self.fill_rect(x0, y0, x1, y0 + width, color)
        self.fill_rect(x0, y1 - width, x1, y1, color)
        self.fill_rect(x0, y0, x0 + width, y1, color)
        self.fill_rect(x1 - width, y0, x1, y1, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0, y0, x0 + width, y0 + width, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx, cy, rx, ry, color, y_max=None):
        # Filled ellipse, optionally clipped to rows y <= y_max.
        for dy in range(-ry, ry + 1):
            y = cy + dy
            if y < 0 or y >= self.h:
                continue
            if y_max is not None and y > y_max:
                continue
            if ry == 0:
                continue
            t = 1.0 - (dy * dy) / float(ry * ry)
            if t < 0:
                continue
            dx = int(rx * (t ** 0.5))
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, color)

    def polygon(self, points, color):
        # Scanline fill of a simple polygon.
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    if y1 != y0:
                        x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                        xs.append(x)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[k]), y, int(xs[k + 1]) + 1, y + 1,
                               color)

    def paste(self, src, x0, y0):
        for y in range(src.h):
            dy = y0 + y
            if dy < 0 or dy >= self.h:
                continue
            s0 = y * src.w * 3
            d0 = (dy * self.w + x0) * 3
            self.px[d0:d0 + src.w * 3] = src.px[s0:s0 + src.w * 3]

    # -- text (bitmap font, scale = pixel size of one font pixel) --
    def text_width(self, text, scale):
        return len(text) * 6 * scale - scale

    def text(self, x, y, s, scale, color, bold=False):
        cx = x
        for ch in s:
            g = glyph(ch)
            for r in range(7):
                row = g[r]
                for c in range(5):
                    if row[c] == "#":
                        self.fill_rect(cx + c * scale, y + r * scale,
                                       cx + (c + 1) * scale,
                                       y + (r + 1) * scale, color)
                        if bold:
                            self.fill_rect(cx + c * scale + 1,
                                           y + r * scale,
                                           cx + (c + 1) * scale + 1,
                                           y + (r + 1) * scale, color)
            cx += 6 * scale
        return cx


def wrap(text, scale, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if len(trial) * 6 * scale - scale <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(cv, x, y, text, scale, max_w, color=INK, leading=None, bold=False):
    lh = leading or int(7 * scale * 1.3)
    for line in wrap(text, scale, max_w):
        cv.text(x, y, line, scale, color, bold=bold)
        y += lh
    return y


def rule_h(cv, x, y, w, color=RULE, width=1):
    cv.hline(x, x + w, y, color, width=width)


# ---------------------------------------------------------------- PNG out
def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
           + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- scenes
def scene_gaza(w, h):
    cv = Canvas(w, h, (28, 32, 54))
    for i in range(h):
        t = i / h
        cv.hline(0, w, i, (int(28 + 150 * t), int(32 + 60 * t),
                           int(54 + 20 * t)))
    for bx, bw, bh in [(0, 60, 120), (55, 80, 170), (130, 55, 100),
                       (180, 70, 150), (245, 55, 110)]:
        cv.fill_rect(bx, h - bh, bx + bw, h, (12, 12, 18))
        for wy in range(h - bh + 12, h - 10, 22):
            for wx in range(bx + 8, bx + bw - 8, 18):
                cv.fill_rect(wx, wy, wx + 6, wy + 8, (240, 200, 90))
    cx, cy = int(w * 0.68), int(h * 0.42)
    for r, c in [(46, (255, 120, 20)), (34, (255, 170, 40)),
                 (22, (255, 220, 90)), (12, (255, 240, 180))]:
        cv.ellipse(cx, cy, r, r, c)
    for dx, dy in [(-40, -28), (38, -34), (-30, 30), (44, 26), (0, -48)]:
        cv.ellipse(cx + dx, cy + dy, 12, 10, (90, 90, 96))
    return cv


def scene_mine(w, h):
    cv = Canvas(w, h, (232, 205, 150))
    cv.ellipse(w - 33, 33, 19, 19, (245, 200, 90))
    cv.polygon([(0, h), (0, int(h * 0.55)), (int(w * 0.35), int(h * 0.35)),
                (int(w * 0.6), int(h * 0.6)), (w, int(h * 0.45)), (w, h)],
               (178, 128, 74))
    cv.polygon([(0, h), (0, int(h * 0.72)), (int(w * 0.5), int(h * 0.58)),
                (w, int(h * 0.7)), (w, h)], (146, 100, 55))
    x0, y0 = int(w * 0.18), int(h * 0.62)
    cv.line(x0, h, x0 + 26, y0, (60, 45, 30), width=5)
    cv.line(x0 + 26, y0, x0 + 52, h, (60, 45, 30), width=5)
    cv.line(x0 + 10, y0 + 26, x0 + 42, y0 + 26, (60, 45, 30), width=4)
    cv.fill_rect(x0 + 16, y0 - 14, x0 + 36, y0 + 4, (90, 60, 35))
    return cv


def scene_flag(w, h):
    cv = Canvas(w, h, (255, 255, 255))
    stripe = h / 13
    for i in range(13):
        if i % 2 == 0:
            cv.fill_rect(0, int(i * stripe), w, int((i + 1) * stripe),
                         (178, 34, 52))
    cv.fill_rect(0, 0, int(w * 0.4), int(stripe * 7), BLUE)
    for r in range(5):
        for c in range(6):
            x = int(8 + c * (w * 0.4 - 16) / 5)
            y = int(8 + r * (stripe * 7 - 16) / 4)
            cv.ellipse(x, y, 3, 3, (255, 255, 255))
    return cv


def scene_capitol(w, h):
    cv = Canvas(w, h, SKY)
    cv.ellipse(w - 29, 29, 17, 17, (245, 210, 110))
    cv.fill_rect(int(w * 0.42), int(h * 0.30), int(w * 0.58),
                 int(h * 0.55), (240, 240, 235))
    cv.ellipse(int(w * 0.5), int(h * 0.30), int(w * 0.20), int(h * 0.20),
               (240, 240, 235), y_max=int(h * 0.30))
    cv.fill_rect(int(w * 0.47), int(h * 0.02), int(w * 0.53),
                 int(h * 0.10), (200, 200, 190))
    for i in range(5):
        x = int(w * 0.20) + i * int(w * 0.15)
        cv.fill_rect(x, int(h * 0.55), x + 12, int(h * 0.88),
                     (225, 225, 218))
    cv.fill_rect(int(w * 0.14), int(h * 0.88), int(w * 0.86), h,
                 (210, 210, 200))
    cv.fill_rect(0, int(h * 0.94), w, h, (90, 120, 80))
    return cv


def scene_tanker(w, h):
    cv = Canvas(w, h, (58, 110, 150))
    cv.fill_rect(0, int(h * 0.62), w, h, (28, 70, 110))
    for i in range(4):
        y = int(h * 0.66) + i * 12
        cv.hline(0, w, y, (90, 140, 180), width=2)
    cv.fill_rect(int(w * 0.08), int(h * 0.48), int(w * 0.62),
                 int(h * 0.62), (40, 40, 44))
    cv.fill_rect(int(w * 0.52), int(h * 0.34), int(w * 0.62),
                 int(h * 0.48), (70, 70, 74))
    cv.fill_rect(int(w * 0.10), int(h * 0.42), int(w * 0.50),
                 int(h * 0.48), (150, 40, 30))
    for fx, fh in [(0.20, 34), (0.30, 48), (0.42, 38)]:
        x = int(w * fx)
        yb = int(h * 0.46)
        cv.polygon([(x - 14, yb), (x, yb - fh), (x + 14, yb)],
                   (255, 140, 20))
        cv.polygon([(x - 7, yb), (x, yb - fh + 14), (x + 7, yb)],
                   (255, 210, 80))
    for sx, sy in [(0.72, 0.30), (0.80, 0.22), (0.88, 0.32)]:
        cv.ellipse(int(w * sx), int(h * sy), 14, 10, (120, 120, 125))
    cv.fill_rect(int(w * 0.70), int(h * 0.55), int(w * 0.95),
                 int(h * 0.62), (30, 30, 34))
    return cv


def scene_f1(w, h):
    cv = Canvas(w, h, (24, 24, 28))
    s = 16
    for r in range(2):
        for c in range(w // s + 1):
            if (r + c) % 2 == 0:
                cv.fill_rect(c * s, r * s, (c + 1) * s, (r + 1) * s,
                             (255, 255, 255))
    cv.fill_rect(0, int(h * 0.62), w, h, (70, 70, 76))
    cv.hline(0, w, int(h * 0.78), (240, 200, 60), width=3)
    cx, cy = int(w * 0.5), int(h * 0.52)
    cv.polygon([(cx - 90, cy + 12), (cx - 70, cy - 8), (cx - 20, cy - 16),
                (cx + 30, cy - 14), (cx + 80, cy + 2), (cx + 95, cy + 12)],
               (200, 30, 40))
    cv.fill_rect(cx - 30, cy - 30, cx + 10, cy - 14, (200, 30, 40))
    for wx in (cx - 55, cx + 60):
        cv.ellipse(wx, cy + 12, 16, 14, (10, 10, 10))
        cv.ellipse(wx, cy + 12, 7, 5, (180, 180, 180))
    return cv


def scene_gaia(w, h):
    cv = Canvas(w, h, (8, 10, 26))
    rng = random.Random(20261207)
    for _ in range(260):
        x = rng.randint(0, w - 1)
        y = rng.randint(0, h - 1)
        r = rng.choice([1, 1, 1, 2, 2, 3])
        c = rng.choice([(255, 255, 255), (200, 220, 255),
                        (255, 230, 180), (255, 255, 255)])
        cv.ellipse(x, y, r, r, c)
    for i in range(60):
        x = int(i / 60 * w)
        y = int(h * 0.25 + 0.45 * h * i / 60 + rng.randint(-6, 6))
        cv.ellipse(x, y, 5, 3, (120, 130, 190))
    return cv


SCENES = {
    "gaza": scene_gaza, "mine": scene_mine, "flag": scene_flag,
    "capitol": scene_capitol, "tanker": scene_tanker,
    "f1": scene_f1, "gaia": scene_gaia,
}

# ---------------------------------------------------------------- stories
LEAD = {
    "kicker": "LEAD STORY  |  MIDDLE EAST",
    "headline": "Hamas military chief killed in Gaza strike",
    "body": ("Israel says Nafiz Sabih, head of Hamas's military wing, was "
             "killed in an overnight strike in Gaza. The IDF says the strike "
             "removed a threat he posed."),
    "source": "BBC News - 7 Dec 2026",
    "scene": "gaza",
}

GRID = [
    {
        "kicker": "ASIA  |  PAKISTAN",
        "headline": "Eight hostages killed at Pakistan mine",
        "body": ("Militants hit the Reko Diq mine in Balochistan. Eight "
                 "hostages died; forces rescued over "
                 "1,000 staff."),
        "source": "BBC News",
        "scene": "mine",
    },
    {
        "kicker": "UNITED STATES  |  JUSTICE",
        "headline": "Fort Hood shooter executed by firing squad",
        "body": ("The US military executed Nidal Hasan, killer of 13 in "
                 "the 2009 Fort Hood attack - first since 1961."),
        "source": "BBC News",
        "scene": "flag",
    },
    {
        "kicker": "UNITED STATES  |  POLITICS",
        "headline": "Schumer to retire in 2028 after 50 years",
        "body": ("Senator Chuck Schumer, the Democrats' longtime Senate "
                 "leader, will not seek re-election in 2028."),
        "source": "The New York Times",
        "scene": "capitol",
    },
    {
        "kicker": "GULF  |  ENERGY",
        "headline": "Five tankers on fire in Strait of Hormuz",
        "body": ("Iran's Revolutionary Guards say five oil tankers caught "
                 "fire after explosions in the Strait of Hormuz."),
        "source": "Iran Rev. Guards",
        "scene": "tanker",
    },
]

STRIP = [
    {
        "kicker": "SPORT  |  FORMULA 1",
        "headline": "Hadjar takes maiden F1 pole",
        "body": ("Isack Hadjar took his first F1 pole at the Abu Dhabi "
                 "finale, ahead of Verstappen."),
        "source": "Reuters - 7 Dec 2026",
        "scene": "f1",
    },
    {
        "kicker": "SCIENCE  |  SPACE",
        "headline": "Gaia maps two billion stars",
        "body": ("ESA's Gaia mission released half of its 11-year dataset, "
                 "mapping two billion stars."),
        "source": "ESA - 7 Dec 2026",
        "scene": "gaia",
    },
]


def build():
    cv = Canvas(W, H, PAPER)
    mx = 36  # margin

    # ---- masthead
    name = "THE WORLD TODAY"
    nw = cv.text_width(name, 8)
    cv.text((W - nw) // 2, 12, name, 8, INK, bold=True)
    rule_h(cv, mx, 88, W - 2 * mx, width=3)
    rule_h(cv, mx, 93, W - 2 * mx, width=1)
    cv.text(mx, 100, "ONE PAGE  |  ONE DAY  |  THE WORLD IN BRIEF",
            2, RED, bold=True)
    date_s = "MONDAY 7 DECEMBER 2026"
    dw = cv.text_width(date_s, 2)
    cv.text(W - mx - dw, 100, date_s, 2, INK)
    rule_h(cv, mx, 128, W - 2 * mx, width=2)

    # ---- lead story
    ly = 142
    lead_h = 232
    cv.text(mx, ly, LEAD["kicker"], 2, RED, bold=True)
    y = para(cv, mx, ly + 26, LEAD["headline"], 4, 600, leading=36,
             bold=True)
    y = para(cv, mx, y + 8, LEAD["body"], 2, 600, leading=20)
    cv.text(mx, ly + lead_h - 24, "Source: " + LEAD["source"], 2, MUTED,
            bold=True)
    scene = SCENES[LEAD["scene"]](308, 226)
    cv.paste(scene, W - mx - 308, ly + 8)
    cv.rect_outline(W - mx - 308, ly + 8, W - mx, ly + 234, INK, width=2)
    rule_h(cv, mx, ly + lead_h + 8, W - 2 * mx, width=2)

    # ---- 2x2 grid
    gy = ly + lead_h + 22
    gw = (W - 2 * mx - 24) // 2
    gh = 208
    for i, s in enumerate(GRID):
        gx = mx + (i % 2) * (gw + 24)
        gyi = gy + (i // 2) * (gh + 14)
        cv.text(gx, gyi, s["kicker"], 2, RED, bold=True)
        tx = gx + 122
        tw = gw - 122
        yy = para(cv, tx, gyi + 24, s["headline"], 3, tw, leading=24,
                  bold=True)
        para(cv, tx, yy + 4, s["body"], 2, tw, leading=18)
        cv.text(tx, gyi + gh - 20, "Source: " + s["source"], 2, MUTED,
                bold=True)
        sc = SCENES[s["scene"]](110, 110)
        cv.paste(sc, gx, gyi + 24)
        cv.rect_outline(gx, gyi + 24, gx + 110, gyi + 134, INK, width=1)
        if i % 2 == 0:
            cv.vline(gx + gw + 12, gyi, gyi + gh, RULE, width=1)
        if i < 2:
            rule_h(cv, gx, gyi + gh + 7, gw, width=1)

    # ---- bottom strip
    sy = gy + 2 * gh + 14 + 14
    rule_h(cv, mx, sy, W - 2 * mx, width=2)
    sy += 12
    for i, s in enumerate(STRIP):
        sx = mx + i * (gw + 24)
        cv.text(sx, sy, s["kicker"], 2, RED, bold=True)
        tx = sx + 108
        tw = gw - 108
        yy = para(cv, tx, sy + 22, s["headline"], 2, tw, leading=24,
                  bold=True)
        para(cv, tx, yy + 3, s["body"], 2, tw, leading=18)
        cv.text(tx, sy + 118, "Source: " + s["source"], 2, MUTED,
                bold=True)
        sc = SCENES[s["scene"]](96, 96)
        cv.paste(sc, sx, sy + 22)
        cv.rect_outline(sx, sy + 22, sx + 96, sy + 118, INK, width=1)
        if i == 0:
            cv.vline(sx + gw + 12, sy, sy + 132, RULE, width=1)

    # ---- footer
    fy = H - 22
    rule_h(cv, mx, fy - 8, W - 2 * mx, width=1)
    foot = ("Sources: BBC News, NYT, USA Today, Reuters, ESA "
            "- Early edition, 7 Dec 2026.")
    fw = cv.text_width(foot, 2)
    cv.text((W - fw) // 2, fy, foot, 2, MUTED)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    size = write_png(out, cv)
    print("wrote", out, size, "bytes")


if __name__ == "__main__":
    build()
