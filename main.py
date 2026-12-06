#!/usr/bin/env python3
"""THE WORLD TODAY - Monday 7 December 2026 front page.

Builds one newspaper-style front page (1024x1024 PNG) summing up the
world news of Monday 7 December 2026, from stories reported on the
morning of that day (Asia). Fully deterministic: no network, no clock,
no randomness except a fixed seed. Writes /output/entry.png.
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"

PAPER = (246, 241, 231)
INK = (20, 20, 20)
MUTED = (74, 74, 74)
RED = (163, 22, 33)
BLUE = (31, 58, 95)
GOLD = (176, 141, 60)
RULE = (60, 60, 60)
SKY = (214, 228, 240)

FONT_FILES = {
    "serif_b": ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
                "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"],
    "serif": ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
              "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"],
    "sans_b": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
               "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
               "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"],
    "sans": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
             "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
             "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"],
}


def font(kind, size):
    for path in FONT_FILES[kind]:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default(size=size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_w, fill=INK, leading=None):
    x, y = xy
    lh = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def rule_h(draw, x, y, w, fill=RULE, width=1):
    draw.line([(x, y), (x + w, y)], fill=fill, width=width)


# ---------------------------------------------------------------- scenes
def scene_gaza(w, h):
    img = Image.new("RGB", (w, h), (28, 32, 54))
    d = ImageDraw.Draw(img)
    for i in range(h):
        t = i / h
        d.line([(0, i), (w, i)],
               fill=(int(28 + 150 * t), int(32 + 60 * t), int(54 + 20 * t)))
    # building silhouettes
    for bx, bw, bh in [(0, 60, 120), (55, 80, 170), (130, 55, 100),
                       (180, 70, 150), (245, 55, 110)]:
        d.rectangle([bx, h - bh, bx + bw, h], fill=(12, 12, 18))
        for wy in range(h - bh + 12, h - 10, 22):
            for wx in range(bx + 8, bx + bw - 8, 18):
                d.rectangle([wx, wy, wx + 6, wy + 8], fill=(240, 200, 90))
    # explosion burst
    cx, cy = int(w * 0.68), int(h * 0.42)
    for r, c in [(46, (255, 120, 20)), (34, (255, 170, 40)),
                 (22, (255, 220, 90)), (12, (255, 240, 180))]:
        d.ellipse([cx - r, cy - r, cx + r, cy - r * 0 + r], fill=c)
    for dx, dy in [(-40, -28), (38, -34), (-30, 30), (44, 26), (0, -48)]:
        d.ellipse([cx + dx - 12, cy + dy - 10, cx + dx + 12, cy + dy + 10],
                  fill=(90, 90, 96))
    return img


def scene_mine(w, h):
    img = Image.new("RGB", (w, h), (232, 205, 150))
    d = ImageDraw.Draw(img)
    d.ellipse([w - 52, 14, w - 14, 52], fill=(245, 200, 90))
    d.polygon([(0, h), (0, int(h * 0.55)), (int(w * 0.35), int(h * 0.35)),
               (int(w * 0.6), int(h * 0.6)), (w, int(h * 0.45)), (w, h)],
              fill=(178, 128, 74))
    d.polygon([(0, h), (0, int(h * 0.72)), (int(w * 0.5), int(h * 0.58)),
               (w, int(h * 0.7)), (w, h)], fill=(146, 100, 55))
    # headframe
    x0, y0 = int(w * 0.18), int(h * 0.62)
    d.line([(x0, h), (x0 + 26, y0), (x0 + 52, h)], fill=(60, 45, 30), width=5)
    d.line([(x0 + 10, y0 + 26), (x0 + 42, y0 + 26)], fill=(60, 45, 30), width=4)
    d.rectangle([x0 + 16, y0 - 14, x0 + 36, y0 + 4], fill=(90, 60, 35))
    return img


def scene_flag(w, h):
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    stripe = h / 13
    for i in range(13):
        if i % 2 == 0:
            d.rectangle([0, i * stripe, w, (i + 1) * stripe], fill=(178, 34, 52))
    d.rectangle([0, 0, w * 0.4, stripe * 7], fill=(31, 58, 95))
    for r in range(5):
        for c in range(6):
            x = 8 + c * (w * 0.4 - 16) / 5
            y = 8 + r * (stripe * 7 - 16) / 4
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255))
    return img


def scene_capitol(w, h):
    img = Image.new("RGB", (w, h), SKY)
    d = ImageDraw.Draw(img)
    d.ellipse([w - 46, 12, w - 12, 46], fill=(245, 210, 110))
    # dome
    d.rectangle([int(w * 0.42), int(h * 0.30), int(w * 0.58), int(h * 0.55)],
                fill=(240, 240, 235))
    d.pieslice([int(w * 0.30), int(h * 0.02), int(w * 0.70), int(h * 0.42)],
               180, 360, fill=(240, 240, 235))
    d.rectangle([int(w * 0.47), int(h * 0.02), int(w * 0.53), int(h * 0.10)],
                fill=(200, 200, 190))
    # columns
    for i in range(5):
        x = int(w * 0.20) + i * int(w * 0.15)
        d.rectangle([x, int(h * 0.55), x + 12, int(h * 0.88)],
                    fill=(225, 225, 218))
    d.rectangle([int(w * 0.14), int(h * 0.88), int(w * 0.86), h],
                fill=(210, 210, 200))
    d.rectangle([0, int(h * 0.94), w, h], fill=(90, 120, 80))
    return img


def scene_tanker(w, h):
    img = Image.new("RGB", (w, h), (58, 110, 150))
    d = ImageDraw.Draw(img)
    d.rectangle([0, int(h * 0.62), w, h], fill=(28, 70, 110))
    for i in range(4):
        y = int(h * 0.66) + i * 12
        d.line([(0, y), (w, y)], fill=(90, 140, 180), width=2)
    # tanker hull
    d.rectangle([int(w * 0.08), int(h * 0.48), int(w * 0.62), int(h * 0.62)],
                fill=(40, 40, 44))
    d.rectangle([int(w * 0.52), int(h * 0.34), int(w * 0.62), int(h * 0.48)],
                fill=(70, 70, 74))
    d.rectangle([int(w * 0.10), int(h * 0.42), int(w * 0.50), int(h * 0.48)],
                fill=(150, 40, 30))
    # flames
    for fx, fh in [(0.20, 34), (0.30, 48), (0.42, 38)]:
        x = int(w * fx)
        d.polygon([(x - 14, int(h * 0.46)), (x, int(h * 0.46) - fh),
                   (x + 14, int(h * 0.46))], fill=(255, 140, 20))
        d.polygon([(x - 7, int(h * 0.46)), (x, int(h * 0.46) - fh + 14),
                   (x + 7, int(h * 0.46))], fill=(255, 210, 80))
    # smoke
    for sx, sy in [(0.72, 0.30), (0.80, 0.22), (0.88, 0.32)]:
        x, y = int(w * sx), int(h * sy)
        d.ellipse([x - 14, y - 10, x + 14, y + 10], fill=(120, 120, 125))
    # second distant tanker
    d.rectangle([int(w * 0.70), int(h * 0.55), int(w * 0.95), int(h * 0.62)],
                fill=(30, 30, 34))
    return img


def scene_f1(w, h):
    img = Image.new("RGB", (w, h), (24, 24, 28))
    d = ImageDraw.Draw(img)
    # checkered band
    s = 16
    for r in range(2):
        for c in range(w // s + 1):
            if (r + c) % 2 == 0:
                d.rectangle([c * s, r * s, (c + 1) * s, (r + 1) * s],
                            fill=(255, 255, 255))
    # track
    d.rectangle([0, int(h * 0.62), w, h], fill=(70, 70, 76))
    d.line([(0, int(h * 0.78)), (w, int(h * 0.78))], fill=(240, 200, 60), width=3)
    # race car silhouette
    cx, cy = int(w * 0.5), int(h * 0.52)
    d.polygon([(cx - 90, cy + 12), (cx - 70, cy - 8), (cx - 20, cy - 16),
               (cx + 30, cy - 14), (cx + 80, cy + 2), (cx + 95, cy + 12)],
              fill=(200, 30, 40))
    d.rectangle([cx - 30, cy - 30, cx + 10, cy - 14], fill=(200, 30, 40))
    for wx in (cx - 55, cx + 60):
        d.ellipse([wx - 16, cy - 2, wx + 16, cy + 26], fill=(10, 10, 10))
        d.ellipse([wx - 7, cy + 7, wx + 7, cy + 17], fill=(180, 180, 180))
    return img


def scene_gaia(w, h):
    img = Image.new("RGB", (w, h), (8, 10, 26))
    d = ImageDraw.Draw(img)
    rng = random.Random(20261207)
    for _ in range(260):
        x = rng.randint(0, w - 1)
        y = rng.randint(0, h - 1)
        r = rng.choice([1, 1, 1, 2, 2, 3])
        c = rng.choice([(255, 255, 255), (200, 220, 255),
                        (255, 230, 180), (255, 255, 255)])
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    # milky way band
    for i in range(60):
        x = int(i / 60 * w)
        y = int(h * 0.25 + 0.45 * h * i / 60 + rng.randint(-6, 6))
        d.ellipse([x - 5, y - 3, x + 5, y + 3], fill=(120, 130, 190))
    return img


SCENES = {
    "gaza": scene_gaza, "mine": scene_mine, "flag": scene_flag,
    "capitol": scene_capitol, "tanker": scene_tanker,
    "f1": scene_f1, "gaia": scene_gaia,
}

# ---------------------------------------------------------------- stories
LEAD = {
    "kicker": "LEAD STORY  •  MIDDLE EAST",
    "headline": "Hamas military chief killed in Gaza strike",
    "body": ("Israel says Nafiz Sabih, head of Hamas's military wing, was "
             "killed in an overnight strike in Gaza. The IDF says the strike "
             "removed a threat he posed."),
    "source": "BBC News — 7 Dec 2026",
    "scene": "gaza",
}

GRID = [
    {
        "kicker": "ASIA  •  PAKISTAN",
        "headline": "Eight hostages killed at Pakistan mine",
        "body": ("Militants hit the Reko Diq mine in Balochistan. Eight "
                 "hostages died, three foreign; forces rescued over "
                 "1,000 staff."),
        "source": "BBC News — 7 Dec 2026",
        "scene": "mine",
    },
    {
        "kicker": "UNITED STATES  •  JUSTICE",
        "headline": "Fort Hood shooter executed by firing squad",
        "body": ("The US military executed Nidal Hasan, killer of 13 in "
                 "the 2009 Fort Hood attack. First US military execution "
                 "since 1961."),
        "source": "BBC News — 7 Dec 2026",
        "scene": "flag",
    },
    {
        "kicker": "UNITED STATES  •  POLITICS",
        "headline": "Schumer to retire in 2028 after 50 years",
        "body": ("Senator Chuck Schumer, the Democrats' longtime Senate "
                 "leader, will not seek re-election in 2028."),
        "source": "The New York Times — 7 Dec 2026",
        "scene": "capitol",
    },
    {
        "kicker": "GULF  •  ENERGY",
        "headline": "Five tankers on fire in Strait of Hormuz",
        "body": ("Iran's Revolutionary Guards say five oil tankers caught "
                 "fire after explosions in the Strait of Hormuz, a vital "
                 "oil route."),
        "source": "Iran Revolutionary Guards — 7 Dec 2026",
        "scene": "tanker",
    },
]

STRIP = [
    {
        "kicker": "SPORT  •  FORMULA 1",
        "headline": "Hadjar takes maiden F1 pole",
        "body": ("Isack Hadjar took his first F1 pole at the Abu Dhabi "
                 "season finale, ahead of Max Verstappen."),
        "source": "Reuters — 7 Dec 2026",
        "scene": "f1",
    },
    {
        "kicker": "SCIENCE  •  SPACE",
        "headline": "Gaia maps two billion stars",
        "body": ("ESA's Gaia mission released half of its 11-year dataset, "
                 "mapping about two billion stars in the Milky Way."),
        "source": "ESA — 7 Dec 2026",
        "scene": "gaia",
    },
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36  # margin

    # ---- masthead
    f_name = font("serif_b", 62)
    f_tag = font("sans_b", 15)
    f_date = font("sans", 17)
    name = "THE WORLD TODAY"
    nw = d.textlength(name, font=f_name)
    d.text(((W - nw) / 2, 12), name, font=f_name, fill=INK)
    rule_h(d, mx, 88, W - 2 * mx, width=3)
    rule_h(d, mx, 93, W - 2 * mx, width=1)
    d.text((mx, 100), "ONE PAGE  •  ONE DAY  •  THE WORLD IN BRIEF",
           font=f_tag, fill=RED)
    date_s = "MONDAY 7 DECEMBER 2026"
    dw = d.textlength(date_s, font=f_date)
    d.text((W - mx - dw, 100), date_s, font=f_date, fill=INK)
    rule_h(d, mx, 128, W - 2 * mx, width=2)

    # ---- lead story
    ly = 142
    lead_h = 232
    f_kick = font("sans_b", 16)
    f_head = font("serif_b", 40)
    f_body = font("sans", 21)
    f_src = font("sans_b", 14)
    d.text((mx, ly), LEAD["kicker"], font=f_kick, fill=RED)
    y = para(d, (mx, ly + 26), LEAD["headline"], f_head, 600, leading=46)
    y = para(d, (mx, y + 8), LEAD["body"], f_body, 600, leading=28)
    d.text((mx, ly + lead_h - 24), "Source: " + LEAD["source"],
           font=f_src, fill=MUTED)
    scene = SCENES[LEAD["scene"]](308, 226)
    img.paste(scene, (W - mx - 308, ly + 8))
    d.rectangle([W - mx - 308, ly + 8, W - mx, ly + 234], outline=INK, width=2)
    rule_h(d, mx, ly + lead_h + 8, W - 2 * mx, width=2)

    # ---- 2x2 grid
    gy = ly + lead_h + 22
    gw = (W - 2 * mx - 24) // 2
    gh = 208
    f_gkick = font("sans_b", 14)
    f_ghead = font("serif_b", 24)
    f_gbody = font("sans", 16)
    f_gsrc = font("sans_b", 13)
    for i, s in enumerate(GRID):
        gx = mx + (i % 2) * (gw + 24)
        gyi = gy + (i // 2) * (gh + 14)
        d.text((gx, gyi), s["kicker"], font=f_gkick, fill=RED)
        tx = gx + 122
        tw = gw - 122
        yy = para(d, (tx, gyi + 24), s["headline"], f_ghead, tw, leading=27)
        para(d, (tx, yy + 4), s["body"], f_gbody, tw, leading=20)
        d.text((tx, gyi + gh - 20), "Source: " + s["source"],
               font=f_gsrc, fill=MUTED)
        sc = SCENES[s["scene"]](110, 110)
        img.paste(sc, (gx, gyi + 24))
        d.rectangle([gx, gyi + 24, gx + 110, gyi + 134], outline=INK, width=1)
        if i % 2 == 0:
            d.line([(gx + gw + 12, gyi), (gx + gw + 12, gyi + gh)],
                   fill=RULE, width=1)
        if i < 2:
            rule_h(d, gx, gyi + gh + 7, gw, width=1)

    # ---- bottom strip
    sy = gy + 2 * gh + 14 + 14
    rule_h(d, mx, sy, W - 2 * mx, width=2)
    sy += 12
    f_skick = font("sans_b", 13)
    f_shead = font("serif_b", 22)
    f_sbody = font("sans", 16)
    f_ssrc = font("sans_b", 12)
    for i, s in enumerate(STRIP):
        sx = mx + i * (gw + 24)
        d.text((sx, sy), s["kicker"], font=f_skick, fill=RED)
        tx = sx + 108
        tw = gw - 108
        yy = para(d, (tx, sy + 22), s["headline"], f_shead, tw, leading=26)
        para(d, (tx, yy + 3), s["body"], f_sbody, tw, leading=20)
        d.text((tx, sy + 118), "Source: " + s["source"],
               font=f_ssrc, fill=MUTED)
        sc = SCENES[s["scene"]](96, 96)
        img.paste(sc, (sx, sy + 22))
        d.rectangle([sx, sy + 22, sx + 96, sy + 118], outline=INK, width=1)
        if i == 0:
            d.line([(sx + gw + 12, sy), (sx + gw + 12, sy + 132)],
                   fill=RULE, width=1)

    # ---- footer
    fy = H - 22
    rule_h(d, mx, fy - 8, W - 2 * mx, width=1)
    f_foot = font("sans", 13)
    foot = ("Sources: BBC News  •  The New York Times  •  USA Today  •  "
            "Reuters  •  ESA  •  Early edition, Monday 7 December 2026.")
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, fy), foot, font=f_foot, fill=MUTED)

    os.makedirs("/output", exist_ok=True)
    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    build()
