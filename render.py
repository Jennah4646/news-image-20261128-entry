"""render.py — news-image-20261128 v1 renderer (P21 broadsheet).

Fresh clean re-author for this session. Python 3.13, PIL locally only
(the grader never renders: main.py copies the bundled entry.png).
Deterministic: no randomness, no network, fixed fonts from the system
DejaVu set. 1024x1024 PNG.

Layout (content x 16..1008, w 992), top to bottom:
  masthead | numbers strip | region band | UTC ticker | 3 lead cards |
  10 medium cards (2 cols x 5 rows) | map + ALSO band |
  DATE CHECK (navy, 3 parts) | HOW SURE + sources.
Map: 400x190 region-index asset (map-base.bin) shown 520x247,
pins 1-13, PIN_R 8. ALSO: 2 columns (readability — a 3rd column cannot
fit 40-char briefs at a legible size; the Top-3 grammar itself uses
2 columns for ALSO).
"""
import os
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

import stories

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
X0 = 16
CW = 992  # content width

# ---- map geometry (read by check-v1.py) ----
# MAP_Y is derived from the section heights below (cursor math):
# 12 + 86 + 6 + 42 + 5 + 22 + 5 + 20 + 6 + 186 + 6 + 270 + 6 = 672.
MAP_X = 16
MAP_Y = 672
MAP_W = 520
MAP_H = 247
PIN_R = 8  # min display pin gap (Riyadh-Gulf of Oman) 17.8px >= 2*8+1 = 17;
# PIN_R=9 fails (needs 19). Pin font 8px keeps 2-digit numbers in the disc.

# ---- palette ----
PAPER = (247, 241, 227)
PAPER2 = (238, 231, 210)
INK = (22, 35, 63)
INK2 = (44, 58, 88)
RED = (179, 38, 30)
GOLD = (176, 132, 30)
TEAL = (38, 96, 96)
GREY = (96, 94, 88)
LINE = (200, 190, 168)
NAVY_BG = (22, 35, 63)
WHITE = (255, 255, 255)
CREAM = (250, 246, 236)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def F(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


# fonts (loaded lazily so import stays cheap for check-v1's geometry use)
_FONTS = {}


def font(kind, size):
    key = (kind, size)
    if key not in _FONTS:
        name = {"serif_b": "DejaVuSerif-Bold.ttf",
                "sans_b": "DejaVuSans-Bold.ttf",
                "sans": "DejaVuSans.ttf",
                "serif": "DejaVuSerif.ttf"}[kind]
        _FONTS[key] = F(name, size)
    return _FONTS[key]


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines (never empty)."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines or [""]


def blend(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


# ---------------------------------------------------------------- map asset
def load_map():
    path = os.path.join(HERE, "map-base.bin")
    with open(path, "rb") as f:
        raw = f.read()
    if raw[:8] != b"N28MAP1\n":
        raise ValueError("map-base.bin: bad magic")
    w, h = struct.unpack(">HH", raw[8:12])
    data = raw[12:]
    if len(data) != w * h:
        raise ValueError("map-base.bin: truncated (%d != %d)"
                         % (len(data), w * h))
    return {"magic": raw[:8], "w": w, "h": h, "data": data}


_MAP = None


def _map():
    global _MAP
    if _MAP is None:
        _MAP = load_map()
    return _MAP


def map_index_at(lon, lat):
    m = _map()
    x = int((lon + 180.0) / 360.0 * m["w"])
    y = int((90.0 - lat) / 180.0 * m["h"])
    x = min(max(x, 0), m["w"] - 1)
    y = min(max(y, 0), m["h"] - 1)
    return m["data"][y * m["w"] + x]


def lonlat_to_display(lon, lat):
    x = MAP_X + (lon + 180.0) / 360.0 * MAP_W
    y = MAP_Y + (90.0 - lat) / 180.0 * MAP_H
    return (x, y)


_REGION_RGB = {0: (214, 224, 232), 1: (195, 186, 217), 2: (245, 237, 162),
               3: (170, 194, 229), 4: (246, 198, 154), 5: (170, 194, 229),
               6: (245, 237, 162), 7: (245, 237, 162), 8: (183, 220, 207),
               9: (232, 224, 208)}
_REGION_CODE = {"eu": 1, "me": 2, "la": 3, "af": 4, "na": 5, "ea": 6,
                "sa": 7, "oc": 8, "gl": 9}

# ---------------------------------------------------------------- scenes
def _sky(d, box, top, mid, bot):
    x0, y0, x1, y1 = box
    h = y1 - y0
    for i in range(h):
        t = i / max(h - 1, 1)
        c = blend(blend(top, mid, t * 2) if t < 0.5 else
                  blend(mid, bot, (t - 0.5) * 2), top, 0) if False else \
            (blend(top, mid, t * 2) if t < 0.5 else blend(mid, bot, (t - 0.5) * 2))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def _glow(d, cx, cy, r, core, halo, steps=4):
    for i in range(steps, 0, -1):
        rr = r * i // steps
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                  fill=blend(core, halo, i / steps))


def _person(d, x, y, s, shirt, skin=(214, 170, 130)):
    d.ellipse([x - s * 0.28, y - s, x + s * 0.28, y - s * 0.44], fill=skin)
    d.rounded_rectangle([x - s * 0.30, y - s * 0.44, x + s * 0.30, y + s * 0.55],
                        radius=int(s * 0.12), fill=shirt)
    d.rectangle([x - s * 0.26, y + s * 0.55, x - s * 0.02, y + s],
                fill=(40, 40, 48))
    d.rectangle([x + s * 0.02, y + s * 0.55, x + s * 0.26, y + s],
                fill=(40, 40, 48))


def _building(d, x, y, w, h, col, win=(250, 244, 220)):
    d.rectangle([x, y - h, x + w, y], fill=col)
    d.rectangle([x, y - h, x + w, y - h + 4], fill=blend(col, (0, 0, 0), 0.25))
    for wy in range(y - h + 10, y - 6, 12):
        for wx in range(x + 5, x + w - 6, 12):
            d.rectangle([wx, wy, wx + 6, wy + 7], fill=win)


def paint_scene(d, key, box, detailed=True):
    """Draw the scene for `key` inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx = (x0 + x1) // 2
    gy = y0 + int(h * 0.62)  # ground line

    if key == "school-blast":
        _sky(d, box, (58, 42, 74), (196, 94, 52), (238, 176, 110))
        _glow(d, x0 + int(w * 0.78), y0 + int(h * 0.30), 26,
              (255, 214, 130), (238, 176, 110))
        d.rectangle([x0, gy, x1, y1], fill=(112, 82, 58))
        _building(d, x0 + 14, gy, 74, 52, (196, 178, 150))
        d.polygon([(x0 + 14, gy - 52), (x0 + 51, gy - 66), (x0 + 88, gy - 52)],
                  fill=(146, 52, 44))
        d.rectangle([x0 + 44, gy - 22, x0 + 58, gy], fill=(90, 60, 40))
        # blast burst over the depot (right)
        bx, by = x0 + int(w * 0.72), gy - 34
        _glow(d, bx, by, 30, (255, 226, 140), (240, 140, 60))
        d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=(255, 190, 60))
        for ang, ln in ((0, 22), (45, 18), (90, 24), (135, 18), (180, 22),
                        (225, 18), (270, 24), (315, 18)):
            import math as _m
            dx, dy = _m.cos(_m.radians(ang)) * ln, _m.sin(_m.radians(ang)) * ln
            d.line([(bx, by), (bx + dx, by + dy)], fill=(255, 150, 40), width=3)
        for sx, sy, sr in ((bx - 26, by - 20, 9), (bx + 24, by - 26, 11),
                           (bx + 30, by - 6, 8)):
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 110, 105))
        if detailed:
            _person(d, x0 + 120, y1 - 8, 12, (38, 96, 96))
            _person(d, x0 + 150, y1 - 8, 12, (179, 38, 30))
            _person(d, x0 + 178, y1 - 6, 10, (60, 60, 70))
            d.line([(x0 + 100, gy + 4), (x1 - 10, gy + 4)], fill=(70, 50, 36), width=2)

    elif key == "drone-night":
        _sky(d, box, (10, 16, 40), (22, 35, 63), (58, 72, 110))
        _glow(d, x0 + int(w * 0.82), y0 + int(h * 0.22), 22,
              (240, 236, 210), (58, 72, 110))
        d.ellipse([x0 + int(w * 0.82) - 10, y0 + int(h * 0.22) - 10,
                   x0 + int(w * 0.82) + 10, y0 + int(h * 0.22) + 10],
                  fill=(240, 236, 210))
        for sx, sy in ((0.12, 0.15), (0.30, 0.10), (0.48, 0.22), (0.62, 0.08),
                       (0.20, 0.32), (0.55, 0.30)):
            d.ellipse([x0 + w * sx - 1, y0 + h * sy - 1,
                       x0 + w * sx + 1, y0 + h * sy + 1], fill=(255, 255, 255))
        # drones: small X silhouettes with red lights
        for dx, dy in ((0.22, 0.38), (0.42, 0.30), (0.60, 0.42), (0.74, 0.30)):
            px, py = x0 + w * dx, y0 + h * dy
            d.line([(px - 7, py - 4), (px + 7, py + 4)], fill=(20, 20, 26), width=3)
            d.line([(px - 7, py + 4), (px + 7, py - 4)], fill=(20, 20, 26), width=3)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 60, 50))
        # AA tracer lines from the ground
        for tx in (0.30, 0.52, 0.70):
            d.line([(x0 + w * tx, gy), (x0 + w * tx + 26, y0 + int(h * 0.30))],
                   fill=(255, 200, 90), width=2)
        d.rectangle([x0, gy, x1, y1], fill=(16, 22, 40))
        for bx in range(x0 + 8, x1 - 12, 26):
            bh = 18 + ((bx * 7) % 22)
            d.rectangle([bx, gy - bh, bx + 20, gy], fill=(30, 42, 70))
            d.rectangle([bx + 5, gy - bh - 6, bx + 9, gy - bh], fill=(30, 42, 70))
        if detailed:
            # Black Sea strip + white-flag ship at the bottom
            d.rectangle([x0, y1 - 16, x1, y1], fill=(38, 78, 110))
            d.rectangle([x0 + int(w * 0.60), y1 - 26, x0 + int(w * 0.78), y1 - 16],
                        fill=(90, 96, 104))
            d.line([(x0 + int(w * 0.69), y1 - 40), (x0 + int(w * 0.69), y1 - 26)],
                   fill=(220, 220, 220), width=2)
            d.polygon([(x0 + int(w * 0.69), y1 - 40), (x0 + int(w * 0.69) + 14, y1 - 36),
                       (x0 + int(w * 0.69), y1 - 32)], fill=(255, 255, 255))

    elif key == "victoria-vote":
        _sky(d, box, (122, 178, 222), (190, 220, 240), (250, 240, 210))
        _glow(d, x0 + int(w * 0.85), y0 + int(h * 0.20), 24,
              (255, 230, 150), (190, 220, 240))
        d.rectangle([x0, gy, x1, y1], fill=(120, 150, 96))
        # parliament: pediment + columns
        px0, px1 = x0 + 18, x0 + int(w * 0.58)
        d.polygon([(px0, gy - 58), ((px0 + px1) // 2, gy - 74), (px1, gy - 58)],
                  fill=(232, 226, 208))
        for i in range(5):
            colx = px0 + 8 + i * ((px1 - px0 - 16) // 4)
            d.rectangle([colx, gy - 58, colx + 8, gy], fill=(246, 242, 230))
        d.rectangle([px0, gy - 4, px1, gy], fill=(220, 212, 190))
        # ballot box + big tick
        bx0, by0 = x0 + int(w * 0.66), gy - 34
        d.rectangle([bx0, by0, bx0 + 44, by0 + 30], fill=(179, 38, 30))
        d.rectangle([bx0 + 6, by0 - 8, bx0 + 38, by0], fill=(146, 30, 24))
        d.line([(bx0 + 8, by0 + 14), (bx0 + 18, by0 + 24), (bx0 + 38, by0 - 2)],
               fill=(255, 255, 255), width=4)
        if detailed:
            _person(d, x0 + int(w * 0.30), y1 - 6, 11, (38, 96, 96))
            _person(d, x0 + int(w * 0.42), y1 - 6, 11, (176, 132, 30))
            _person(d, x0 + int(w * 0.54), y1 - 6, 11, (120, 60, 90))
            for cx2, cy2, cc in ((0.15, 0.25, RED), (0.35, 0.15, GOLD),
                                 (0.55, 0.20, TEAL), (0.75, 0.12, RED),
                                 (0.90, 0.28, GOLD)):
                d.ellipse([x0 + w * cx2 - 2, y0 + h * cy2 - 2,
                           x0 + w * cx2 + 2, y0 + h * cy2 + 2], fill=cc)

    elif key == "taiwan-polls":
        _sky(d, box, (140, 185, 225), (205, 225, 240), (245, 238, 220))
        d.rectangle([x0, gy, x1, y1], fill=(150, 140, 120))
        _building(d, x0 + 6, gy, 40, 30, (210, 198, 172))
        # queue of voters
        for i, sh in enumerate(((38, 96, 96), (179, 38, 30), (60, 60, 70))):
            _person(d, x0 + 52 + i * 12, y1 - 4, 8, sh)
        # warplane silhouette high in the sky
        wx, wy = x0 + int(w * 0.68), y0 + 12
        d.polygon([(wx, wy), (wx + 22, wy + 4), (wx, wy + 8), (wx - 4, wy + 4)],
                  fill=(40, 44, 54))
        d.line([(wx + 4, wy + 4), (wx + 26, wy + 4)], fill=(40, 44, 54), width=2)
        if detailed:
            d.rectangle([x0 + int(w * 0.72), gy - 16, x0 + int(w * 0.72) + 16, gy],
                        fill=(176, 132, 30))
            d.rectangle([x0 + int(w * 0.72) + 4, gy - 20, x0 + int(w * 0.72) + 12, gy - 16],
                        fill=(146, 110, 24))

    elif key == "gaza-clinic":
        _sky(d, box, (200, 170, 140), (228, 205, 180), (244, 236, 220))
        d.rectangle([x0, gy, x1, y1], fill=(170, 150, 128))
        # clinic: white block + red cross
        d.rectangle([x0 + 8, gy - 30, x0 + 48, gy], fill=(248, 246, 240))
        d.rectangle([x0 + 24, gy - 26, x0 + 32, gy - 8], fill=(179, 38, 30))
        d.rectangle([x0 + 18, gy - 20, x0 + 38, gy - 14], fill=(179, 38, 30))
        # smoke column
        for i, (sx, sy, sr) in enumerate(((0.72, 0.30, 7), (0.76, 0.20, 9),
                                          (0.72, 0.10, 11))):
            d.ellipse([x0 + w * sx - sr, y0 + h * sy - sr,
                       x0 + w * sx + sr, y0 + h * sy + sr],
                      fill=(110, 105, 100))
        if detailed:
            _person(d, x0 + 56, y1 - 4, 8, (38, 96, 96))
            _person(d, x0 + 68, y1 - 4, 8, (179, 38, 30))
            d.line([(x0 + 56, y1 - 14), (x0 + 68, y1 - 14)], fill=(230, 225, 210), width=3)

    elif key == "riyadh-sky":
        _sky(d, box, (12, 18, 44), (30, 44, 84), (90, 80, 120))
        _glow(d, x0 + int(w * 0.30), y0 + int(h * 0.30), 18,
              (255, 200, 120), (90, 80, 120))
        # missile streak + intercept burst
        d.line([(x0 + int(w * 0.15), y0 + 8), (x0 + int(w * 0.55), y0 + int(h * 0.42))],
               fill=(255, 190, 90), width=3)
        bx, by = x0 + int(w * 0.55), y0 + int(h * 0.42)
        d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(255, 220, 130))
        d.rectangle([x0, gy, x1, y1], fill=(20, 26, 48))
        # Kingdom-Centre-like tower + blocks
        tx = x0 + int(w * 0.62)
        d.rectangle([tx, gy - 40, tx + 16, gy], fill=(60, 72, 104))
        d.polygon([(tx, gy - 40), (tx + 8, gy - 50), (tx + 16, gy - 40)],
                  fill=(80, 92, 124))
        for bx2 in range(x0 + 6, x1 - 14, 20):
            if bx2 > tx - 20 and bx2 < tx + 20:
                continue
            d.rectangle([bx2, gy - 16 - (bx2 % 10), bx2 + 14, gy],
                        fill=(44, 54, 84))
        if detailed:
            d.line([(x0 + int(w * 0.80), gy), (x0 + int(w * 0.68), y0 + 10)],
                   fill=(255, 230, 160), width=2)

    elif key == "spain-vote":
        _sky(d, box, (150, 190, 228), (210, 228, 242), (248, 240, 214))
        d.rectangle([x0, gy, x1, y1], fill=(176, 150, 118))
        # Spanish flag stripes on a pole
        fx, fy = x0 + 10, y0 + 8
        d.line([(fx, fy), (fx, gy)], fill=(80, 70, 60), width=2)
        d.rectangle([fx, fy, fx + 26, fy + 5], fill=(179, 38, 30))
        d.rectangle([fx, fy + 5, fx + 26, fy + 11], fill=(240, 200, 60))
        d.rectangle([fx, fy + 11, fx + 26, fy + 16], fill=(179, 38, 30))
        # ballot box
        d.rectangle([x0 + int(w * 0.55), gy - 22, x0 + int(w * 0.55) + 26, gy],
                    fill=(38, 96, 96))
        d.rectangle([x0 + int(w * 0.55) + 3, gy - 26, x0 + int(w * 0.55) + 23, gy - 22],
                    fill=(30, 76, 76))
        if detailed:
            _person(d, x0 + int(w * 0.32), y1 - 4, 8, (179, 38, 30))
            _person(d, x0 + int(w * 0.32) + 12, y1 - 4, 8, (176, 132, 30))
            _person(d, x0 + int(w * 0.32) + 24, y1 - 4, 8, (38, 96, 96))

    elif key == "berlin-budget":
        _sky(d, box, (140, 180, 220), (200, 220, 238), (246, 240, 224))
        d.rectangle([x0, gy, x1, y1], fill=(140, 132, 110))
        # Reichstag: block + glass dome
        d.rectangle([x0 + 8, gy - 30, x0 + 52, gy], fill=(226, 220, 204))
        d.pieslice([x0 + 20, gy - 52, x0 + 40, gy - 28], 180, 360,
                   fill=(120, 170, 200))
        d.rectangle([x0 + 28, gy - 54, x0 + 32, gy - 48], fill=(90, 120, 150))
        # coin stacks
        for i, cx2 in enumerate((0.68, 0.80, 0.90)):
            for j in range(3 + i):
                d.ellipse([x0 + w * cx2 - 7, gy - 8 - j * 6,
                           x0 + w * cx2 + 7, gy - 2 - j * 6],
                          fill=(212, 175, 55), outline=(150, 118, 30))
        if detailed:
            for i in range(4):
                d.rectangle([x0 + 12 + i * 10, gy - 26, x0 + 16 + i * 10, gy - 4],
                            fill=(246, 242, 230))

    elif key == "kenya-court":
        _sky(d, box, (150, 190, 225), (210, 228, 240), (248, 242, 220))
        d.rectangle([x0, gy, x1, y1], fill=(120, 140, 90))
        # courthouse + columns
        d.rectangle([x0 + 8, gy - 28, x0 + 46, gy], fill=(236, 230, 214))
        d.polygon([(x0 + 8, gy - 28), (x0 + 27, gy - 40), (x0 + 46, gy - 28)],
                  fill=(200, 60, 50))
        for i in range(3):
            d.rectangle([x0 + 14 + i * 12, gy - 24, x0 + 18 + i * 12, gy - 2],
                        fill=(250, 246, 236))
        # scales of justice
        sx, sy = x0 + int(w * 0.72), gy - 26
        d.line([(sx, sy - 12), (sx, sy + 6)], fill=(120, 100, 60), width=2)
        d.line([(sx - 12, sy - 12), (sx + 12, sy - 12)], fill=(120, 100, 60), width=2)
        d.polygon([(sx - 16, sy - 2), (sx - 8, sy - 2), (sx - 12, sy + 4)],
                  fill=(176, 132, 30))
        d.polygon([(sx + 8, sy - 2), (sx + 16, sy - 2), (sx + 12, sy + 4)],
                  fill=(176, 132, 30))
        if detailed:
            # forest edge (Shakahola)
            for tx in range(x0 + int(w * 0.86), x1 - 4, 8):
                d.polygon([(tx, gy), (tx + 4, gy - 18), (tx + 8, gy)],
                          fill=(52, 96, 60))

    elif key == "peru-crash":
        _sky(d, box, (150, 185, 225), (205, 225, 240), (246, 238, 222))
        # Andes triangles
        d.polygon([(x0, gy), (x0 + int(w * 0.30), y0 + 10), (x0 + int(w * 0.55), gy)],
                  fill=(120, 130, 140))
        d.polygon([(x0 + int(w * 0.30), y0 + 10), (x0 + int(w * 0.30) + 12, y0 + 22),
                   (x0 + int(w * 0.30) - 12, y0 + 22)], fill=(250, 250, 250))
        d.polygon([(x0 + int(w * 0.45), gy), (x0 + int(w * 0.75), y0 + 18),
                   (x1, gy)], fill=(96, 108, 122))
        d.rectangle([x0, gy, x1, y1], fill=(110, 128, 92))
        # helicopter, tilted, with rotor + smoke
        hx, hy = x0 + int(w * 0.55), y0 + int(h * 0.38)
        d.ellipse([hx - 14, hy - 8, hx + 14, hy + 8], fill=(90, 110, 90))
        d.rectangle([hx + 10, hy - 3, hx + 26, hy + 2], fill=(70, 90, 70))
        d.line([(hx - 20, hy - 12), (hx + 20, hy - 12)], fill=(40, 40, 44), width=3)
        d.ellipse([hx - 4, hy - 4, hx + 4, hy + 4], fill=(180, 210, 230))
        for i, (sx, sy, sr) in enumerate(((0.30, 0.55, 6), (0.26, 0.45, 8))):
            d.ellipse([x0 + w * sx - sr, y0 + h * sy - sr,
                       x0 + w * sx + sr, y0 + h * sy + sr], fill=(130, 125, 118))
        if detailed:
            _person(d, x0 + int(w * 0.82), y1 - 4, 8, (179, 38, 30))

    elif key == "gulf-ship":
        _sky(d, box, (150, 190, 225), (210, 228, 242), (250, 240, 210))
        _glow(d, x0 + int(w * 0.80), y0 + int(h * 0.25), 16,
              (255, 230, 150), (210, 228, 242))
        # sea
        d.rectangle([x0, gy, x1, y1], fill=(38, 78, 110))
        for wy in range(gy + 6, y1 - 2, 8):
            d.line([(x0 + 4, wy), (x1 - 4, wy)], fill=(90, 140, 175), width=1)
        # grey warship + small boat
        d.rectangle([x0 + 8, gy - 16, x0 + 48, gy - 4], fill=(96, 102, 110))
        d.rectangle([x0 + 20, gy - 26, x0 + 34, gy - 16], fill=(80, 86, 94))
        d.rectangle([x0 + int(w * 0.68), gy - 8, x0 + int(w * 0.68) + 18, gy - 2],
                    fill=(200, 120, 60))
        if detailed:
            hx, hy = x0 + int(w * 0.55), y0 + 12
            d.ellipse([hx - 10, hy - 4, hx + 10, hy + 4], fill=(60, 66, 74))
            d.line([(hx - 16, hy - 6), (hx + 16, hy - 6)], fill=(40, 40, 44), width=2)

    elif key == "argentina-vote":
        _sky(d, box, (140, 185, 225), (205, 225, 240), (246, 240, 222))
        d.rectangle([x0, gy, x1, y1], fill=(150, 140, 120))
        # congress dome
        d.rectangle([x0 + 8, gy - 26, x0 + 50, gy], fill=(228, 222, 206))
        d.pieslice([x0 + 20, gy - 46, x0 + 38, gy - 24], 180, 360,
                   fill=(140, 180, 205))
        # banknote with red cross (no more printing)
        nx0, ny0 = x0 + int(w * 0.66), gy - 30
        d.rectangle([nx0, ny0, nx0 + 30, ny0 + 16], fill=(200, 210, 140))
        d.ellipse([nx0 + 11, ny0 + 4, nx0 + 19, ny0 + 12], fill=(176, 132, 30))
        d.line([(nx0 - 2, ny0 - 2), (nx0 + 32, ny0 + 18)], fill=(179, 38, 30), width=3)
        d.line([(nx0 - 2, ny0 + 18), (nx0 + 32, ny0 - 2)], fill=(179, 38, 30), width=3)
        if detailed:
            _person(d, x0 + int(w * 0.40), y1 - 4, 8, (38, 96, 96))
            _person(d, x0 + int(w * 0.40) + 12, y1 - 4, 8, (176, 132, 30))

    elif key == "markets-board":
        _sky(d, box, (24, 38, 68), (40, 62, 100), (90, 110, 150))
        # candlestick chart
        base = y0 + int(h * 0.70)
        pts = [0.30, 0.45, 0.38, 0.55, 0.48, 0.66, 0.60, 0.78]
        for i, p in enumerate(pts):
            bx = x0 + 8 + i * ((w - 16) // len(pts))
            top = base - int(p * h * 0.55)
            col = (90, 200, 120) if i % 2 == 0 else (220, 90, 70)
            d.rectangle([bx, top, bx + 8, base], fill=col)
            d.line([(bx + 4, top - 5), (bx + 4, top)], fill=col, width=2)
        d.line([(x0 + 6, base), (x1 - 6, base)], fill=(200, 200, 200), width=2)
        # gold bars
        for i in range(3):
            gx = x0 + int(w * (0.62 + i * 0.10))
            d.polygon([(gx, gy), (gx + 4, gy - 8), (gx + 18, gy - 8), (gx + 22, gy)],
                      fill=(212, 175, 55))
        if detailed:
            d.polygon([(x0 + 10, y0 + 26), (x0 + 22, y0 + 12), (x0 + 34, y0 + 26)],
                      fill=(90, 200, 120))
            d.rectangle([x0 + 18, y0 + 26, x0 + 26, y0 + 34], fill=(90, 200, 120))
    else:
        _sky(d, box, (150, 180, 220), (210, 225, 240), (245, 240, 225))
        d.rectangle([x0, gy, x1, y1], fill=(150, 140, 120))


# ---------------------------------------------------------------- text fit
def _fit(draw):
    """Return list of overflow failures; [] means every string fits."""
    fails = []

    def chk(name, ok):
        if not ok:
            fails.append(name)

    # masthead
    f_title = font("serif_b", 36)
    chk("title-width", draw.textlength("THE WORLD, SATURDAY", font=f_title) <= CW)
    f_counts = font("sans_b", 12)
    chk("counts-width",
        draw.textlength(stories.COUNTS_LINE, font=f_counts) <= CW)
    f_why = font("serif", 11)
    chk("why-lines", len(wrap(draw, stories.WHY_IT_MATTERS, f_why, CW)) <= 2)
    # numbers strip: 6 cells
    cell_w = CW // 6 - 12
    f_num = font("sans_b", 20)
    f_lab = font("sans", 9)
    for val, lab in stories.NUMBERS:
        chk("number-" + val, draw.textlength(val, font=f_num) <= cell_w)
        chk("numberlab-" + val, len(wrap(draw, lab, f_lab, cell_w)) <= 2)
    # region band: chips must fit one row
    f_reg = font("sans_b", 10)
    tot = 0
    for name, count, _code in stories.REGIONS:
        tot += draw.textlength("%s %d" % (name, count), font=f_reg) + 22
    chk("region-band-width", tot <= CW)
    # UTC ticker: all 5 slots must fit one row (times + texts + separators)
    f_tick = font("sans", 10)
    f_tickb = font("sans_b", 10)
    tot = 0
    for t, txt in stories.UTC_SLOTS:
        tot += draw.textlength(t + "  ", font=f_tickb)
        tot += draw.textlength(txt + "   \u00b7   ", font=f_tick)
    tot -= draw.textlength("   \u00b7   ", font=f_tick)
    chk("ticker-total-width", tot <= CW - 16)
    # leads
    lead_w = (CW - 2 * 13) // 3
    f_lh = font("sans_b", 16)
    f_ld = font("sans", 11)
    f_meta = font("sans_b", 9)
    for i, (head, deck, city, _r, pill, src, _k) in enumerate(stories.LEADS):
        chk("lead%d-head" % (i + 1),
            len(wrap(draw, head, f_lh, lead_w - 20)) <= 2)
        chk("lead%d-deck" % (i + 1),
            len(wrap(draw, deck, f_ld, lead_w - 20)) <= 3)
        chk("lead%d-meta" % (i + 1),
            draw.textlength("%s  %s  %s" % (city, pill, src), font=f_meta)
            <= lead_w - 20)
    # mediums
    med_w = (CW - 13) // 2
    txt_w = med_w - 94 - 8  # scene strip + gaps + padding
    f_mh = font("sans_b", 12)
    f_md = font("sans", 10)
    f_badge = font("sans_b", 9)
    for i, (badge, head, deck, city, _r, pill, src, _k) in enumerate(stories.MEDIUMS):
        chk("med%d-head" % (i + 4),
            len(wrap(draw, head, f_mh, txt_w)) <= 1)
        chk("med%d-deck" % (i + 4),
            len(wrap(draw, deck, f_md, txt_w)) <= 2)
        chk("med%d-badge" % (i + 4),
            draw.textlength("#%d %s  %s  %s  %s" % (i + 4, badge, city, pill, src),
                            font=f_badge) <= txt_w)
    # ALSO: 2 columns
    col_w = (CW - MAP_W - 12 - 8) // 2
    f_also = font("sans", 9)
    f_also_b = font("sans_b", 9)
    f_src = font("sans", 8)
    for num, txt, src, _r in stories.ALSO:
        pre = "%d " % num
        w_pre = draw.textlength(pre, font=f_also_b)
        w_txt = draw.textlength(txt, font=f_also)
        w_src = draw.textlength(" " + src, font=f_src)
        chk("also%d-width" % num,
            w_pre + w_txt <= col_w or w_pre + w_txt + w_src <= col_w)
    # DATE CHECK: 3 columns
    dc_w = CW // 3 - 16
    f_dc = font("sans", 9)
    f_dch = font("sans_b", 10)
    for name, txt in (("left-out", stories.DATE_CHECK_LEFT_OUT),
                      ("background", stories.DATE_CHECK_BACKGROUND),
                      ("not-yet", stories.DATE_CHECK_NOT_YET)):
        chk("dc-" + name, len(wrap(draw, txt, f_dc, dc_w)) <= 4)
        chk("dc-head-" + name,
            draw.textlength(name.upper().replace("-", " "), font=f_dch) <= dc_w)
    # legend
    f_leg = font("sans", 9)
    chk("howsure-lines", len(wrap(draw, stories.HOW_SURE, f_leg, CW)) <= 2)
    chk("sources-line",
        draw.textlength(stories.SOURCES_LINE, font=f_leg) <= CW)
    # pin numbers fit the discs
    f_pin = font("sans_b", 8)
    for i in range(1, 14):
        chk("pin%d-num" % i,
            draw.textlength(str(i), font=f_pin) <= 2 * PIN_R - 4)
    return fails


def measure_all_text():
    img = Image.new("RGB", (8, 8))
    return _fit(ImageDraw.Draw(img))


# ---------------------------------------------------------------- build
def render(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 12

    # ---- masthead (h 86) ----
    d.rectangle([X0, y, X0 + CW, y + 3], fill=RED)
    f_kick = font("sans_b", 12)
    d.text((X0, y + 7), stories.DAY_LINE.upper(), font=f_kick, fill=RED)
    d.text((X0 + CW - d.textlength(stories.COUNTS_LINE, font=f_kick), y + 7),
           stories.COUNTS_LINE, font=f_kick, fill=INK)
    f_title = font("serif_b", 36)
    d.text((X0, y + 22), "THE WORLD, SATURDAY", font=f_title, fill=INK)
    f_why = font("serif", 11)
    why = wrap(d, stories.WHY_IT_MATTERS, f_why, CW)
    for i, ln in enumerate(why[:2]):
        d.text((X0, y + 60 + i * 12), ln, font=f_why, fill=INK2)
    y += 86
    d.line([(X0, y), (X0 + CW, y)], fill=INK, width=2)
    y += 6

    # ---- numbers strip (h 42) ----
    f_num = font("sans_b", 18)
    f_lab = font("sans", 9)
    cell_w = CW // 6
    for i, (val, lab) in enumerate(stories.NUMBERS):
        cx = X0 + i * cell_w
        d.text((cx + 6, y), val, font=f_num, fill=RED)
        for j, ln in enumerate(wrap(d, lab, f_lab, cell_w - 12)[:2]):
            d.text((cx + 6, y + 21 + j * 10), ln, font=f_lab, fill=INK2)
        if i:
            d.line([(cx, y + 2), (cx, y + 40)], fill=LINE, width=1)
    y += 42
    d.line([(X0, y), (X0 + CW, y)], fill=LINE, width=1)
    y += 5

    # ---- region band (h 22) ----
    f_reg = font("sans_b", 10)
    rx = X0
    for name, count, code in stories.REGIONS:
        label = "%s %d" % (name, count)
        tw = d.textlength(label, font=f_reg)
        d.rounded_rectangle([rx, y, rx + tw + 16, y + 18], radius=9,
                            fill=stories.REGION_COLOURS[code],
                            outline=INK, width=1)
        d.text((rx + 8, y + 3), label, font=f_reg, fill=INK)
        rx += tw + 16 + 7
    y += 22
    y += 5

    # ---- UTC ticker (h 20) ----
    d.rectangle([X0, y, X0 + CW, y + 20], fill=INK)
    f_tick = font("sans", 10)
    f_tickb = font("sans_b", 10)
    tx = X0 + 8
    for n, (t, txt) in enumerate(stories.UTC_SLOTS):
        d.text((tx, y + 4), t, font=f_tickb, fill=(255, 214, 130))
        tx += d.textlength(t + "  ", font=f_tickb)
        d.text((tx, y + 4), txt, font=f_tick, fill=WHITE)
        tx += d.textlength(txt, font=f_tick)
        if n < len(stories.UTC_SLOTS) - 1:
            d.text((tx, y + 4), "   \u00b7   ", font=f_tick, fill=(150, 165, 200))
            tx += d.textlength("   \u00b7   ", font=f_tick)
    y += 20
    y += 6

    # ---- leads (h 186) ----
    lead_w = (CW - 2 * 13) // 3
    lead_h = 186
    f_lh = font("sans_b", 16)
    f_ld = font("sans", 11)
    f_meta = font("sans_b", 9)
    f_num1 = font("sans_b", 13)
    for i, (head, deck, city, region, pill, src, key) in enumerate(stories.LEADS):
        lx = X0 + i * (lead_w + 13)
        d.rounded_rectangle([lx, y, lx + lead_w, y + lead_h], radius=6,
                            outline=INK, width=2, fill=CREAM)
        scene_h = 92
        paint_scene(d, key, (lx + 2, y + 2, lx + lead_w - 2, y + 2 + scene_h))
        d.rectangle([lx + 2, y + 2 + scene_h, lx + lead_w - 2, y + 2 + scene_h + 2],
                    fill=INK)
        # number badge over the scene corner
        d.ellipse([lx + 8, y + 8, lx + 30, y + 30], fill=RED, outline=WHITE, width=2)
        d.text((lx + 8 + (22 - d.textlength(str(i + 1), font=f_num1)) / 2, y + 11),
               str(i + 1), font=f_num1, fill=WHITE)
        ty = y + 100
        for j, ln in enumerate(wrap(d, head, f_lh, lead_w - 20)[:2]):
            d.text((lx + 10, ty + j * 18), ln, font=f_lh, fill=INK)
        ty = y + 136
        for j, ln in enumerate(wrap(d, deck, f_ld, lead_w - 20)[:3]):
            d.text((lx + 10, ty + j * 11), ln, font=f_ld, fill=INK2)
        d.text((lx + 10, y + lead_h - 13),
               "%s  \u00b7  %s  \u00b7  %s" % (city, pill, src),
               font=f_meta, fill=RED)
    y += lead_h
    y += 6

    # ---- mediums (5 rows x 54 = 270) ----
    med_w = (CW - 13) // 2
    med_h = 54
    f_mh = font("sans_b", 12)
    f_md = font("sans", 10)
    f_badge = font("sans_b", 9)
    for i, (badge, head, deck, city, region, pill, src, key) in enumerate(stories.MEDIUMS):
        row, col = divmod(i, 2)
        mx = X0 + col * (med_w + 13)
        my = y + row * med_h
        d.rounded_rectangle([mx, my, mx + med_w, my + med_h - 3], radius=5,
                            outline=LINE, width=1, fill=CREAM)
        paint_scene(d, key, (mx + 2, my + 2, mx + 84, my + med_h - 5),
                    detailed=False)
        d.rectangle([mx + 84, my + 2, mx + 86, my + med_h - 5], fill=INK)
        tx0 = mx + 94
        txt_w = med_w - 94 - 8
        d.text((tx0, my + 3), "#%d %s  %s  %s" % (i + 4, badge, city, pill),
               font=f_badge, fill=RED)
        d.text((tx0 + txt_w - d.textlength(src, font=f_badge), my + 3),
               src, font=f_badge, fill=GREY)
        for j, ln in enumerate(wrap(d, head, f_mh, txt_w)[:1]):
            d.text((tx0, my + 15 + j * 14), ln, font=f_mh, fill=INK)
        for j, ln in enumerate(wrap(d, deck, f_md, txt_w)[:2]):
            d.text((tx0, my + 29 + j * 11), ln, font=f_md, fill=INK2)
    y += 5 * med_h
    y += 6

    # ---- map + ALSO band (h 247) ----
    assert y == MAP_Y, "map cursor %d != MAP_Y %d" % (y, MAP_Y)
    MAP_Y_LOCAL = y
    m = _map()
    map_img = Image.new("RGB", (m["w"], m["h"]))
    px = map_img.load()
    for yy in range(m["h"]):
        for xx in range(m["w"]):
            px[xx, yy] = _REGION_RGB[m["data"][yy * m["w"] + xx]]
    map_img = map_img.resize((MAP_W, MAP_H), Image.NEAREST)
    img.paste(map_img, (MAP_X, MAP_Y_LOCAL))
    d.rectangle([MAP_X, MAP_Y_LOCAL, MAP_X + MAP_W, MAP_Y_LOCAL + MAP_H],
                outline=INK, width=2)
    # heading strip overlaid on the map top (Arctic, negligible land)
    d.rectangle([MAP_X + 2, MAP_Y_LOCAL + 2, MAP_X + 218, MAP_Y_LOCAL + 20],
                fill=INK)
    d.text((MAP_X + 8, MAP_Y_LOCAL + 5), "WHERE IT HAPPENED  \u00b7  1\u201313",
           font=font("sans_b", 10), fill=WHITE)
    # pins
    f_pin = font("sans_b", 8)
    for i, (lon, lat) in enumerate(stories.PINS):
        px_, py_ = lonlat_to_display(lon, lat)
        code = stories.LEADS[i][3] if i < 3 else stories.MEDIUMS[i - 3][4]
        fill = stories.REGION_COLOURS[code]
        d.ellipse([px_ - PIN_R, py_ - PIN_R, px_ + PIN_R, py_ + PIN_R],
                  fill=fill, outline=INK, width=2)
        num = str(i + 1)
        d.text((px_ - d.textlength(num, font=f_pin) / 2, py_ - 6),
               num, font=f_pin, fill=INK)
    # ALSO columns (right of map)
    ax = MAP_X + MAP_W + 12
    acols = 2
    col_w = (X0 + CW - ax - 8) // acols
    f_also = font("sans", 9)
    f_also_b = font("sans_b", 9)
    f_src = font("sans", 8)
    f_ah = font("sans_b", 10)
    d.text((ax, MAP_Y_LOCAL), "ALSO ON SATURDAY", font=f_ah, fill=INK)
    d.line([(ax, MAP_Y_LOCAL + 15), (X0 + CW, MAP_Y_LOCAL + 15)], fill=INK, width=1)
    rows = 19
    for idx, (num, txt, src, _r) in enumerate(stories.ALSO):
        col, row = divmod(idx, rows)
        bx = ax + col * (col_w + 8)
        by = MAP_Y_LOCAL + 20 + row * 13
        pre = "%d " % num
        d.text((bx, by), pre, font=f_also_b, fill=RED)
        tx_ = bx + d.textlength(pre, font=f_also_b)
        d.text((tx_, by), txt, font=f_also, fill=INK)
        sw = d.textlength(" " + src, font=f_src)
        if tx_ + d.textlength(txt, font=f_also) + sw <= bx + col_w:
            d.text((tx_ + d.textlength(txt, font=f_also), by),
                   " " + src, font=f_src, fill=GREY)
    y = MAP_Y_LOCAL + MAP_H
    y += 6

    # ---- DATE CHECK (h 64, navy) ----
    dc_h = 64
    d.rounded_rectangle([X0, y, X0 + CW, y + dc_h], radius=6, fill=NAVY_BG)
    f_dch = font("sans_b", 10)
    f_dc = font("sans", 9)
    dc_w = CW // 3 - 16
    parts = (("LEFT OUT", stories.DATE_CHECK_LEFT_OUT),
             ("BACKGROUND ONLY", stories.DATE_CHECK_BACKGROUND),
             ("NOT YET", stories.DATE_CHECK_NOT_YET))
    for i, (head, txt) in enumerate(parts):
        cx = X0 + 10 + i * (CW // 3)
        d.text((cx, y + 6), head, font=f_dch, fill=(255, 214, 130))
        for j, ln in enumerate(wrap(d, txt, f_dc, dc_w)[:4]):
            d.text((cx, y + 20 + j * 11), ln, font=f_dc, fill=WHITE)
        if i:
            d.line([(cx - 6, y + 6), (cx - 6, y + dc_h - 6)], fill=(90, 105, 140), width=1)
    y += dc_h
    y += 6

    # ---- legend + sources ----
    f_leg = font("sans", 9)
    hs_lines = wrap(d, stories.HOW_SURE, f_leg, CW)[:2]
    for j, ln in enumerate(hs_lines):
        d.text((X0, y + j * 11), ln, font=f_leg, fill=INK2)
    y += 11 * len(hs_lines)
    d.text((X0, y), stories.SOURCES_LINE, font=f_leg, fill=GREY)
    y += 11

    if y > 1024:
        raise ValueError("layout overflow: final y=%d" % y)
    img.save(out_path, "PNG")
    print("rendered %s (%d bytes, final y=%d)" %
          (out_path, os.path.getsize(out_path), y))
    return out_path


if __name__ == "__main__":
    render(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
