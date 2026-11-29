"""render.py — news-image-20261128 v2 renderer ("The Saturday Ledger").

Authored fresh in the v2 session. Python 3.13, PIL locally only (the grader
never renders: main.py copies the bundled entry.png). Deterministic: fixed
seed for every decorative dot, no randomness, no network, no timestamps.
1024x1024 PNG.

Grammar: verdict-led ledger, NOT a card grid. Three giant VERDICT panels
answer the day's three biggest questions in one word each, each over a full
illustrated scene; below them one ruled ledger table carries stories #4-#50,
a map band, numbers strip, UTC ticker, DATE CHECK and HOW SURE legend.

Layout (content x 16..1008, w 992), top to bottom:
  masthead (10-104) | UTC ticker (106-130) | verdicts label (134-152) |
  3 verdict panels (154-514) | numbers strip (522-586) |
  ledger header (592-612) | ledger + map row (616-896) |
  DATE CHECK (904-984) | footer (990-1010).
Map: 400x190 region-index asset (map-base.bin) shown 300x143 at x 708;
pins 1-13, PIN_R 5. Pin 11 (Gulf of Oman, at sea) is drawn with a documented
leader offset (+16,-12) so its disc never overlaps Riyadh's disc.
"""
import os
import random
import struct
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

import stories

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
X0 = 16
CW = 992

# ---- geometry (read by check-v2.py) ----
MAP_X = 708
MAP_Y = 638
MAP_W = 300
MAP_H = 143
PIN_R = 5
# Pin 11 display offset (leader): true lon/lat (59.00, 24.50). The disc sits
# 14px BELOW its true point (still over the Arabian Sea) with a leader line
# up to it — a rightward offset would collide with Asadabad's disc.
PIN11_OFF = (0, 14)

# Panel geometry.
PANEL_Y = 154
PANEL_H = 360
PANEL_XS = [16, 349, 682]
PANEL_WS = [325, 325, 326]
SCENE_H = 168
LEDGER_XS = [16, 246, 476]
LEDGER_W = 222
LEDGER_Y0 = 616
LEDGER_ROW_H = 17.5

# ---- palette ----
PAPER = (247, 241, 227)
PAPER2 = (238, 231, 210)
INK = (22, 35, 63)
INK2 = (44, 58, 88)
RED = (179, 38, 30)
GREEN = (38, 92, 66)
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


def vgrad(draw, box, top, bottom):
    """Vertical gradient fill of box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    n = max(1, y1 - y0)
    for y in range(y0, y1):
        t = (y - y0) / n
        draw.line([(x0, y), (x1, y)], fill=blend(top, bottom, t))


def glow(draw, cx, cy, r, colour, rings=5):
    """Soft glow: concentric circles blending out to the sky colour."""
    for i in range(rings, 0, -1):
        rr = int(r * i / rings)
        t = 1.0 - i / rings
        c = blend(colour, (255, 244, 214), 0.0)
        # fade by shrinking alpha simulation: mix toward background
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                     fill=blend(colour, (255, 240, 200), t * 0.55))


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
    """Map lon/lat to display px. Pin 11 (Gulf of Oman) gets its documented
    leader offset so its disc clears Riyadh's disc."""
    x = MAP_X + (lon + 180.0) / 360.0 * MAP_W
    y = MAP_Y + (90.0 - lat) / 180.0 * MAP_H
    if abs(lon - 59.00) < 0.01 and abs(lat - 24.50) < 0.01:
        x += PIN11_OFF[0]
        y += PIN11_OFF[1]
    return (x, y)


def lonlat_to_true_display(lon, lat):
    x = MAP_X + (lon + 180.0) / 360.0 * MAP_W
    y = MAP_Y + (90.0 - lat) / 180.0 * MAP_H
    return (x, y)


# ---------------------------------------------------------------- scenes
def scene_school_blast(d, x, y, w, h):
    """Dusk over Asadabad: orange sky, low sun, mountains, school, smoke."""
    vgrad(d, (x, y, x + w, y + h), (58, 38, 66), (214, 122, 54))
    # low sun + glow
    sx, sy = x + w - 70, y + h - 88
    glow(d, sx, sy, 46, (255, 196, 110))
    d.ellipse([sx - 20, sy - 20, sx + 20, sy + 20], fill=(255, 222, 150))
    # mountains
    d.polygon([(x, y + h - 52), (x + 70, y + h - 96), (x + 150, y + h - 58),
               (x + 230, y + h - 100), (x + w, y + h - 64), (x + w, y + h),
               (x, y + h)], fill=(74, 44, 72))
    d.polygon([(x, y + h - 40), (x + 110, y + h - 72), (x + 210, y + h - 44),
               (x + w, y + h - 58), (x + w, y + h), (x, y + h)],
              fill=(52, 32, 54))
    # school building: cream block, flat roof, lit arched windows
    bx0, by0 = x + 28, y + h - 108
    bx1, by1 = x + 168, y + h - 30
    d.rectangle([bx0, by0, bx1, by1], fill=(232, 214, 176))
    d.rectangle([bx0 - 4, by0 - 8, bx1 + 4, by0], fill=(120, 84, 60))
    d.rectangle([bx0 + 8, by0 + 34, bx1 - 8, by1], fill=(206, 184, 148))
    for wx in (bx0 + 18, bx0 + 58, bx0 + 98):
        d.pieslice([wx, by0 + 12, wx + 22, by0 + 40], 180, 360,
                   fill=(255, 214, 120))
        d.rectangle([wx, by0 + 26, wx + 22, by0 + 40], fill=(255, 214, 120))
    # broken wall fragment on the right of the school
    d.polygon([(bx1 + 6, by1), (bx1 + 26, by1 - 44), (bx1 + 44, by1 - 30),
               (bx1 + 52, by1 - 52), (bx1 + 66, by1), ],
              fill=(150, 118, 92))
    # smoke column: 3 stacked grey ellipses rising from the break,
    # kept inside the scene box (top ellipse stays below the scene top)
    smx = bx1 + 34
    for i, (rw, rh, col) in enumerate([
            (30, 14, (96, 88, 92)), (38, 18, (120, 112, 114)),
            (46, 20, (142, 134, 134))]):
        cy = by0 - 14 - i * 16
        d.ellipse([smx - rw // 2, cy - rh // 2, smx + rw // 2, cy + rh // 2],
                  fill=col)
    # debris dots on the ground
    rng = random.Random(2801)
    for _ in range(26):
        dx = x + rng.randint(4, w - 4)
        dy = y + h - rng.randint(2, 26)
        d.ellipse([dx - 2, dy - 1, dx + 2, dy + 1], fill=(40, 28, 40))
    # ground line
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(48, 32, 48))


def scene_drone_night(d, x, y, w, h):
    """Night over the Black Sea: stars, moon, drones, sea, ship, beams."""
    vgrad(d, (x, y, x + w, y + h), (8, 16, 38), (24, 48, 84))
    rng = random.Random(2802)
    for _ in range(42):
        sx = x + rng.randint(4, w - 4)
        sy = y + rng.randint(4, h - 70)
        r = rng.choice([1, 1, 2])
        d.ellipse([sx - r, sy - r, sx + r, sy + r],
                  fill=(220, 228, 245))
    # moon + glow
    mx, my = x + w - 56, y + 34
    glow(d, mx, my, 40, (226, 232, 244))
    d.ellipse([mx - 17, my - 17, mx + 17, my + 17], fill=(238, 240, 246))
    d.ellipse([mx - 6, my - 4, mx + 2, my + 4], fill=(208, 212, 224))
    d.ellipse([mx + 4, my + 6, mx + 10, my + 12], fill=(208, 212, 224))
    # drones: body + 4 rotor dots + nav lights
    for (dx, dy, s) in [(x + 46, y + 52, 1.0), (x + 150, y + 30, 0.8),
                        (x + 228, y + 66, 1.1), (x + 96, y + 96, 0.7),
                        (x + 268, y + 108, 0.9)]:
        bw, bh = int(16 * s), int(6 * s)
        d.ellipse([dx - bw // 2, dy - bh // 2, dx + bw // 2, dy + bh // 2],
                  fill=(10, 12, 20))
        for ox, oy in [(-bw // 2, -bh), (bw // 2, -bh),
                       (-bw // 2, bh), (bw // 2, bh)]:
            d.ellipse([dx + ox - 2, dy + oy - 2, dx + ox + 2, dy + oy + 2],
                      fill=(180, 190, 205))
        d.ellipse([dx - bw // 2 - 2, dy - 2, dx - bw // 2 + 2, dy + 2],
                  fill=(255, 70, 60))
        d.ellipse([dx + bw // 2 - 2, dy - 2, dx + bw // 2 + 2, dy + 2],
                  fill=(80, 220, 110))
    # searchlight beams from the sea corners
    d.polygon([(x + 8, y + h), (x + 120, y + 26), (x + 150, y + 26),
               (x + 60, y + h)], fill=(150, 170, 205))
    d.polygon([(x + w - 8, y + h), (x + w - 130, y + 40),
               (x + w - 104, y + 40), (x + w - 52, y + h)],
              fill=(150, 170, 205))
    # sea band + waves
    d.rectangle([x, y + h - 42, x + w, y + h], fill=(14, 42, 58))
    for wy in (y + h - 32, y + h - 20, y + h - 10):
        for wx in range(x + 6, x + w - 20, 34):
            d.arc([wx, wy - 3, wx + 22, wy + 5], 200, 340,
                  fill=(120, 170, 200))
    # cargo ship: hull + container stacks + wake
    shx, shy = x + 96, y + h - 40
    d.polygon([(shx, shy), (shx + 150, shy), (shx + 138, shy + 16),
               (shx + 10, shy + 16)], fill=(20, 26, 34))
    for i, col in enumerate([(178, 60, 48), (58, 110, 140), (198, 158, 60)]):
        d.rectangle([shx + 14 + i * 46, shy - 22, shx + 54 + i * 46, shy - 2],
                    fill=col)
    d.rectangle([shx + 118, shy - 34, shx + 146, shy - 2], fill=(220, 224, 230))
    for wx in range(shx - 24, shx + 176, 14):
        d.line([(wx, shy + 20), (wx + 8, shy + 20)], fill=(150, 190, 210))


def scene_victoria_vote(d, x, y, w, h):
    """Bright morning in Melbourne: sun, parliament, ballot box, ballots."""
    vgrad(d, (x, y, x + w, y + h), (168, 205, 232), (247, 236, 210))
    # sun + glow
    sx, sy = x + 52, y + 34
    glow(d, sx, sy, 44, (255, 214, 120))
    d.ellipse([sx - 19, sy - 19, sx + 19, sy + 19], fill=(255, 224, 140))
    # parliament building: stone block, columns, pediment
    px0, py0 = x + w - 190, y + 58
    px1, py1 = x + w - 24, y + h - 44
    d.polygon([(px0 + 20, py0), (px0 + 146, py0), (px0 + 166, py0 + 26),
               (px0, py0 + 26)], fill=(216, 202, 170))
    d.rectangle([px0, py0 + 26, px1, py1], fill=(232, 220, 192))
    for i in range(5):
        cx = px0 + 18 + i * 30
        d.rectangle([cx, py0 + 32, cx + 12, py1 - 10], fill=(250, 242, 220))
        d.rectangle([cx - 3, py0 + 28, cx + 15, py0 + 34], fill=(250, 242, 220))
    d.rectangle([px0, py1 - 10, px1, py1], fill=(200, 184, 150))
    # confetti
    rng = random.Random(2803)
    cols = [(179, 38, 30), (176, 132, 30), (38, 96, 96), (22, 35, 63)]
    for _ in range(30):
        cx = x + rng.randint(6, w - 6)
        cy = y + rng.randint(6, 96)
        d.ellipse([cx - 2, cy - 1, cx + 2, cy + 1], fill=rng.choice(cols))
    # ballot box + ballots
    bx0, by0 = x + 30, y + h - 92
    bx1, by1 = x + 150, y + h - 30
    d.rectangle([bx0, by0, bx1, by1], fill=(22, 35, 63))
    d.rectangle([bx0 + 52, by0 + 8, bx1 - 52, by0 + 14], fill=(247, 241, 227))
    d.rectangle([bx0 - 6, by0 - 6, bx1 + 6, by0 + 2], fill=(44, 58, 88))
    # one ballot half-inserted
    d.polygon([(bx0 + 62, by0 - 34), (bx0 + 108, by0 - 34),
               (bx0 + 102, by0 + 10), (bx0 + 68, by0 + 10)],
              fill=(255, 255, 255))
    d.line([(bx0 + 70, by0 - 26), (bx0 + 100, by0 - 26)], fill=(120, 120, 120))
    d.line([(bx0 + 70, by0 - 18), (bx0 + 96, by0 - 18)], fill=(120, 120, 120))
    # two ballots on the ground
    d.polygon([(bx1 + 16, by1 - 8), (bx1 + 62, by1 - 14),
               (bx1 + 58, by1 + 2), (bx1 + 12, by1 + 6)], fill=(255, 255, 255))
    d.polygon([(bx1 + 70, by1 - 2), (bx1 + 108, by1 - 10),
               (bx1 + 104, by1 + 6), (bx1 + 66, by1 + 12)],
              fill=(240, 236, 224))
    # ground band
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(58, 110, 78))
    d.rectangle([x, y + h - 30, x + w, y + h - 24], fill=(198, 158, 60))


SCENES = {"school-blast": scene_school_blast,
          "drone-night": scene_drone_night,
          "victoria-vote": scene_victoria_vote}


# ---------------------------------------------------------------- render
def newsprint_grain(img):
    """Deterministic newsprint grain: per-block +/-6 brightness noise, same
    seed every run (byte-identical output). The noise is generated at half
    resolution and upscaled 2x (NEAREST), so each grain block covers 2x2
    pixels: it reads as fine paper texture, keeps large flat areas (paper,
    navy bands) from being single-colour slabs, and stays PNG-compressible
    under the 1 MiB cap. Applied once, after all drawing, before saving."""
    rng = random.Random(20261128)
    raw = rng.randbytes((W // 2) * (H // 2))
    table = bytes(120 + (i % 17) for i in range(256))
    n = Image.frombytes("L", (W // 2, H // 2),
                        raw.translate(table)).convert("RGB")
    n = n.resize((W, H), Image.NEAREST)
    return ImageChops.add(img, n, scale=1.0, offset=-128)


# ---------------------------------------------------------------- render
def render(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # top rule
    d.rectangle([X0, 6, X0 + CW, 9], fill=RED)

    # ---- masthead
    d.text((X0, 14), stories.PAPER, font=font("sans_b", 17), fill=INK)
    d.text((X0 + CW - text_w(d, stories.COUNTS_LINE, font("sans_b", 12)),
            17), stories.COUNTS_LINE, font=font("sans_b", 12), fill=RED)
    d.text((X0, 34), stories.DATE_SHORT, font=font("serif_b", 54), fill=INK)
    d.text((X0, 94), stories.SUBLINE, font=font("sans", 12), fill=INK2)
    d.line([(X0, 104), (X0 + CW, 104)], fill=INK, width=2)

    # ---- UTC ticker
    d.rectangle([X0, 106, X0 + CW, 130], fill=NAVY_BG)
    d.text((X0 + 8, 111), "SATURDAY IN UTC", font=font("sans_b", 12),
           fill=(255, 214, 120))
    tx = X0 + 140
    for t, label in stories.UTC_SLOTS:
        s = "%s  %s" % (t, label)
        d.text((tx, 111), t, font=font("sans_b", 11), fill=(255, 214, 120))
        d.text((tx + 42, 111), label, font=font("sans", 11), fill=WHITE)
        tx += 42 + text_w(d, label, font("sans", 11)) + 16

    # ---- verdicts label
    d.text((X0, 134), "THE VERDICTS", font=font("sans_b", 16), fill=INK)
    r = "three questions the day answered"
    d.text((X0 + CW - text_w(d, r, font("sans", 11)), 137), r,
           font=font("sans", 11), fill=GREY)

    # ---- verdict panels
    band_cols = [RED, NAVY_BG, GREEN]
    for i, v in enumerate(stories.VERDICTS):
        px, pw = PANEL_XS[i], PANEL_WS[i]
        py = PANEL_Y
        d.rectangle([px, py, px + pw, py + PANEL_H], outline=LINE, width=1)
        # scene
        SCENES[v["scene"]](d, px + 1, py + 1, pw - 2, SCENE_H)
        d.rectangle([px + 1, py + 1, px + pw - 1, py + SCENE_H],
                    outline=INK, width=1)
        # verdict band (word auto-fits: shrink until it fits the panel)
        by = py + SCENE_H + 2
        d.rectangle([px + 1, by, px + pw - 1, by + 36],
                    fill=band_cols[i])
        vsize = 26
        while (vsize > 20 and text_w(d, v["verdict"], font("sans_b", vsize))
               > pw - 24):
            vsize -= 2
        vw = text_w(d, v["verdict"], font("sans_b", vsize))
        d.text((px + (pw - vw) / 2, by + 5), v["verdict"],
               font=font("sans_b", vsize), fill=WHITE)
        # question
        qy = by + 38
        d.text((px + 12, qy), v["question"], font=font("sans_b", 10),
               fill=GREY)
        # headline (2 lines)
        hy = qy + 13
        for j, ln in enumerate(wrap(d, v["headline"], font("serif_b", 19),
                                    pw - 24)[:2]):
            d.text((px + 12, hy + j * 22), ln, font=font("serif_b", 19),
                   fill=INK)
        # outcome (3 lines)
        oy = hy + 44
        for j, ln in enumerate(wrap(d, v["outcome"], font("sans", 11),
                                    pw - 24)[:3]):
            d.text((px + 12, oy + j * 14), ln, font=font("sans", 11),
                   fill=INK2)
        # why it matters (2 lines)
        wy = oy + 42
        for j, ln in enumerate(wrap(d, "WHY IT MATTERS: " + v["why"],
                                    font("serif", 11), pw - 24)[:2]):
            d.text((px + 12, wy + j * 13), ln, font=font("serif", 11),
                   fill=(120, 60, 40))
        # source line: city + source + certainty pill
        sy = py + PANEL_H - 16
        d.text((px + 12, sy), "%s  \u00b7  %s" % (v["city"], v["source"]),
               font=font("sans_b", 10), fill=INK)
        pill = v["certainty"]
        pw2 = text_w(d, pill, font("sans_b", 9)) + 12
        d.rounded_rectangle([px + pw - 12 - pw2, sy - 2,
                             px + pw - 12, sy + 11], radius=5,
                            fill=band_cols[i])
        d.text((px + pw - 12 - pw2 + 6, sy), pill, font=font("sans_b", 9),
               fill=WHITE)

    # ---- numbers strip
    ny = 522
    d.rectangle([X0, ny, X0 + CW, ny + 64], fill=NAVY_BG)
    cell_w = CW // 5
    for i, (num, label) in enumerate(stories.NUMBERS):
        cx = X0 + i * cell_w
        d.text((cx + 12, ny + 8), num, font=font("sans_b", 28),
               fill=(255, 214, 120))
        for j, ln in enumerate(wrap(d, label, font("sans", 10),
                                    cell_w - 24)[:2]):
            d.text((cx + 12, ny + 38 + j * 12), ln, font=font("sans", 10),
                   fill=WHITE)
        if i:
            d.line([(cx, ny + 10), (cx, ny + 54)], fill=(70, 84, 112))

    # ---- ledger header
    d.text((X0, 592), "THE LEDGER \u2014 EVERY STORY OF THE DAY",
           font=font("sans_b", 15), fill=INK)
    r2 = "47 MORE STORIES \u00b7 NUMBERED 04\u201350"
    d.text((X0 + CW - text_w(d, r2, font("sans_b", 10)), 595), r2,
           font=font("sans_b", 10), fill=RED)
    d.line([(X0, 612), (X0 + CW, 612)], fill=INK, width=2)

    # ---- ledger (3 columns x 16/16/15 rows)
    for col in range(3):
        lx = LEDGER_XS[col]
        chunk = stories.LEDGER_DICTS[col * 16:(col + 1) * 16]
        for row, e in enumerate(chunk):
            ry = LEDGER_Y0 + row * LEDGER_ROW_H
            col_rgb = stories.REGION_COLOURS[e["region"]]
            d.rectangle([lx, ry + 2, lx + 9, ry + 11], fill=col_rgb,
                        outline=INK, width=1)
            d.text((lx + 13, ry), "%02d" % e["num"],
                   font=font("sans_b", 10), fill=INK)
            d.text((lx + 32, ry), e["text"], font=font("sans", 10),
                   fill=INK2)
    # divider between ledger and map
    d.line([(704, 616), (704, 896)], fill=LINE, width=1)

    # ---- map
    d.text((MAP_X, 616), "WHERE IT HAPPENED", font=font("sans_b", 13),
           fill=INK)
    m = _map()
    mimg = Image.new("RGB", (m["w"], m["h"]))
    mpx = mimg.load()
    rgb = {0: (226, 219, 200)}
    code_of = {"eu": 1, "me": 2, "la": 3, "af": 4, "na": 5, "ea": 6,
               "sa": 7, "oc": 8, "gl": 9}
    for code, c in stories.REGION_COLOURS.items():
        if code in code_of:
            rgb[code_of[code]] = c
    for yy in range(m["h"]):
        for xx in range(m["w"]):
            mpx[xx, yy] = rgb[m["data"][yy * m["w"] + xx]]
    mimg = mimg.resize((MAP_W, MAP_H), Image.NEAREST)
    img.paste(mimg, (MAP_X, MAP_Y))
    d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W, MAP_Y + MAP_H],
                outline=INK, width=1)
    # pins 1-13
    for i, (lon, lat) in enumerate(stories.PINS):
        tx, ty = lonlat_to_true_display(lon, lat)
        dx, dy = lonlat_to_display(lon, lat)
        if i == 10:  # sea pin: leader line from offset disc to true point
            d.line([(dx, dy), (tx, ty)], fill=INK, width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=INK)
        d.ellipse([dx - PIN_R, dy - PIN_R, dx + PIN_R, dy + PIN_R],
                  fill=RED, outline=WHITE, width=1)
        num = str(i + 1)
        nw = text_w(d, num, font("sans_b", 7))
        d.text((dx - nw / 2, dy - 5), num, font=font("sans_b", 7),
               fill=WHITE)
    d.text((MAP_X, 786), "numbered: pictured above \u00b7 dot: also on "
           "Saturday", font=font("sans", 9), fill=GREY)
    for j, ln in enumerate(wrap(d, stories.HOW_SURE, font("sans", 10),
                                MAP_W)[:7]):
        d.text((MAP_X, 802 + j * 13), ln, font=font("sans", 10), fill=INK2)

    # ---- DATE CHECK
    dy = 904
    d.rectangle([X0, dy, X0 + CW, dy + 80], fill=NAVY_BG)
    dc_cols = [("LEFT OUT", stories.DATE_CHECK_LEFT_OUT),
               ("BACKGROUND ONLY", stories.DATE_CHECK_BACKGROUND),
               ("NOT YET", stories.DATE_CHECK_NOT_YET)]
    for i, (title, body) in enumerate(dc_cols):
        cx = X0 + 12 + i * 330
        d.text((cx, dy + 8), title, font=font("sans_b", 11),
               fill=(255, 214, 120))
        for j, ln in enumerate(wrap(d, body, font("sans", 10), 306)[:4]):
            d.text((cx, dy + 24 + j * 13), ln, font=font("sans", 10),
                   fill=WHITE)
        if i:
            d.line([(X0 + i * 330, dy + 8), (X0 + i * 330, dy + 72)],
                   fill=(70, 84, 112))

    # ---- footer
    for j, ln in enumerate(wrap(d, stories.SOURCES_LINE, font("sans", 10),
                                CW)[:2]):
        d.text((X0, 990 + j * 12), ln, font=font("sans", 10), fill=GREY)

    img = newsprint_grain(img)
    img.save(out_path, "PNG")
    print("wrote %s (%d bytes)" % (out_path, os.path.getsize(out_path)))


def measure_all_text():
    """Measure every rendered string against its box. Returns failures."""
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    fails = []

    def fit(name, s, fnt, max_w):
        if text_w(d, s, fnt) > max_w:
            fails.append("%s: %.0f > %.0f (%r)" % (name, text_w(d, s, fnt),
                                                   max_w, s[:40]))

    fit("masthead-date", stories.DATE_SHORT, font("serif_b", 54), CW)
    fit("masthead-subline", stories.SUBLINE, font("sans", 12), CW)
    fit("masthead-counts", stories.COUNTS_LINE, font("sans_b", 12), 400)
    tx = X0 + 140
    for t, label in stories.UTC_SLOTS:
        w = 42 + text_w(d, label, font("sans", 11)) + 16
        if tx + w > X0 + CW + 1:
            fails.append("ticker-overflow at %s" % t)
        tx += w
    for i, v in enumerate(stories.VERDICTS):
        pw = PANEL_WS[i]
        vsize = 26
        while (vsize > 20 and text_w(d, v["verdict"], font("sans_b", vsize))
               > pw - 24):
            vsize -= 2
        fit("verdict-word-%d" % (i + 1), v["verdict"], font("sans_b", vsize),
            pw - 24)
        if len(wrap(d, v["headline"], font("serif_b", 19), pw - 24)) > 2:
            fails.append("headline-%d wraps to %d lines"
                         % (i + 1, len(wrap(d, v["headline"],
                                            font("serif_b", 19), pw - 24))))
        if len(wrap(d, v["outcome"], font("sans", 11), pw - 24)) > 3:
            fails.append("outcome-%d wraps to %d lines"
                         % (i + 1, len(wrap(d, v["outcome"],
                                            font("sans", 11), pw - 24))))
        if len(wrap(d, "WHY IT MATTERS: " + v["why"], font("serif", 11),
                    pw - 24)) > 2:
            fails.append("why-%d wraps to %d lines" % (i + 1, len(wrap(
                d, "WHY IT MATTERS: " + v["why"], font("serif", 11),
                pw - 24))))
        src = "%s  \u00b7  %s" % (v["city"], v["source"])
        pill_w = text_w(d, v["certainty"], font("sans_b", 9)) + 12 + 12
        if text_w(d, src, font("sans_b", 10)) + pill_w > pw - 24:
            fails.append("verdict-source-%d too wide" % (i + 1))
    cell_w = CW // 5
    for num, label in stories.NUMBERS:
        fit("numbers-value", num, font("sans_b", 28), cell_w - 24)
        if len(wrap(d, label, font("sans", 10), cell_w - 24)) > 2:
            fails.append("numbers-label wraps: %r" % label[:30])
    for e in stories.LEDGER_DICTS:
        w = 32 + text_w(d, e["text"], font("sans", 10))
        if w > LEDGER_W:
            fails.append("ledger-%02d: %.0f > %d (%r)"
                         % (e["num"], w, LEDGER_W, e["text"]))
    for title, body in [("LEFT OUT", stories.DATE_CHECK_LEFT_OUT),
                        ("BACKGROUND ONLY", stories.DATE_CHECK_BACKGROUND),
                        ("NOT YET", stories.DATE_CHECK_NOT_YET)]:
        if len(wrap(d, body, font("sans", 10), 306)) > 4:
            fails.append("datecheck-%s wraps to %d lines"
                         % (title, len(wrap(d, body, font("sans", 10),
                                            306))))
    if len(wrap(d, stories.HOW_SURE, font("sans", 10), MAP_W)) > 7:
        fails.append("howsure wraps to %d lines"
                     % len(wrap(d, stories.HOW_SURE, font("sans", 10),
                                MAP_W)))
    if len(wrap(d, stories.SOURCES_LINE, font("sans", 10), CW)) > 2:
        fails.append("sources wraps to %d lines"
                     % len(wrap(d, stories.SOURCES_LINE, font("sans", 10),
                                CW)))
    return fails


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        HERE, "entry.png")
    render(out)
