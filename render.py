#!/usr/bin/env python3
"""Draw 'The World in One Day' — a one-page newspaper for Saturday 28 Nov 2026.

Deterministic: no clock, no randomness, every number is a constant.
Output: entry.png (1024x1024 RGB).
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 18  # page margin
PAPER = (246, 242, 231)
INK = (22, 20, 15)
GREY = (108, 104, 94)
LIGHT = (222, 216, 200)
RED = (140, 24, 18)
DEEP = (60, 74, 87)
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"

_fonts = {}


def F(size, bold=False, serif=False):
    key = (int(size), bold, serif)
    if key not in _fonts:
        if serif:
            name = "DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"
        else:
            name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        _fonts[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), int(size))
    return _fonts[key]


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


# ---------------------------------------------------------------- primitives
def tw(s, f):
    return d.textlength(s, font=f)


def wrap(s, f, maxw):
    out, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if tw(trial, f) <= maxw or not cur:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def para(s, maxw, maxlines, hi, lo, bold=False, serif=False, lead=1.24):
    """Shrink the font until the string fits in maxlines inside maxw."""
    size = hi
    while size > lo:
        f = F(size, bold, serif)
        lines = wrap(s, f, maxw)
        if len(lines) <= maxlines:
            return f, lines, int(round(size * lead))
        size -= 1
    f = F(lo, bold, serif)
    return f, wrap(s, f, maxw)[:maxlines], int(round(lo * lead))


def block(x, y, lines, f, lead, fill=INK):
    for i, ln in enumerate(lines):
        d.text((x, y + i * lead), ln, font=f, fill=fill)
    return y + len(lines) * lead


def rule(y, x0=M, x1=W - M, fill=INK, wide=1):
    d.rectangle([x0, y, x1, y + wide - 1], fill=fill)


def poly(pts, fill, outline=None, width=1):
    d.polygon(pts, fill=fill, outline=outline, width=width)


# ---------------------------------------------------------------- masthead
rule(10, wide=3)
TITLE = "THE WORLD IN ONE DAY"
tf = F(58, True, True)
while tw(TITLE, tf) > W - 2 * M - 8:
    tf = F(tf.size - 1, True, True)
d.text(((W - tw(TITLE, tf)) / 2, 14), TITLE, font=tf, fill=INK)
d.text((M, 12), "No. 1", font=F(8, True), fill=GREY)
d.text((M, 22), "36 STORIES", font=F(8, True), fill=GREY)
d.text((M, 32), "ONE DAY", font=F(8), fill=GREY)
r1, r2 = "SATURDAY", "EDITION"
d.text((W - M - tw(r1, F(8, True)), 12), r1, font=F(8, True), fill=GREY)
d.text((W - M - tw(r2, F(8, True)), 22), r2, font=F(8, True), fill=GREY)
d.text((W - M - tw("WORLD", F(8)), 32), "WORLD", font=F(8), fill=GREY)

d.rectangle([M, 74, W - M, 96], fill=(232, 224, 206))
dateline = "SATURDAY 28 NOVEMBER 2026"
df = F(19, True)
d.text(((W - tw(dateline, df)) / 2, 77), dateline, font=df, fill=RED)
stand = "36 stories, one day — from a school blast in Kunar to a 5.0 quake off Los Angeles."
d.text(((W - tw(stand, F(9.2))) / 2, 100), stand, font=F(9.2), fill=INK)
rule(112, wide=2)


# ---------------------------------------------------------------- illustrations
def frame(x, y, w, h, bg):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=bg, outline=INK, width=1)


def ill_kunar(x, y, w, h):
    """Shattered classroom: blasted windows, toppled desks, scattered bags."""
    frame(x, y, w, h, (232, 222, 200))
    d.rectangle([x + 1, y + 1, x + w - 2, y + int(h * 0.70)], fill=(226, 214, 190))
    d.rectangle([x + 1, y + int(h * 0.70), x + w - 2, y + h - 2], fill=(203, 189, 162))
    d.rectangle([x + int(w * 0.52), y + 6, x + w - 8, y + int(h * 0.70)], fill=(198, 184, 160))
    poly([(x + int(w * 0.60), y + int(h * 0.70)), (x + w - 8, y + int(h * 0.23)),
          (x + w - 8, y + int(h * 0.70))], fill=(150, 134, 112))
    # window frame: three panes, glass mostly gone
    wx, wy, ww, wh = x + 9, y + 10, int(w * 0.40), int(h * 0.45)
    d.rectangle([wx, wy, wx + ww, wy + wh], fill=(70, 66, 58))
    d.rectangle([wx + 3, wy + 3, wx + ww - 3, wy + wh - 3], fill=(198, 210, 214))
    for gx in (wx + ww // 3, wx + 2 * ww // 3):
        d.rectangle([gx - 2, wy, gx + 2, wy + wh], fill=(70, 66, 58))
    d.rectangle([wx, wy + wh // 2 - 2, wx + ww, wy + wh // 2 + 2], fill=(70, 66, 58))
    poly([(wx + 4, wy + 4), (wx + ww // 3 - 4, wy + 4), (wx + 6, wy + wh // 2 - 6)],
         fill=(228, 236, 240))
    poly([(wx + ww // 3 + 4, wy + wh - 4), (wx + 2 * ww // 3 - 4, wy + wh - 4),
          (wx + ww // 3 + 6, wy + wh // 2 + 8)], fill=(228, 236, 240))
    poly([(wx + 2 * ww // 3 + 4, wy + 4), (wx + ww - 4, wy + 4),
          (wx + ww - 10, wy + wh // 3)], fill=(216, 226, 232))
    # blast crack in the far wall
    d.line([(x + int(w * 0.54), y + 6), (x + int(w * 0.57), y + int(h * 0.20)),
            (x + int(w * 0.53), y + int(h * 0.30)), (x + int(w * 0.58), y + int(h * 0.46))],
           fill=(120, 106, 88), width=2)
    # toppled desk, left
    poly([(x + 12, y + h - 34), (x + 92, y + h - 44), (x + 96, y + h - 33),
          (x + 16, y + h - 23)], fill=(150, 112, 72), outline=INK)
    d.rectangle([x + 18, y + h - 33, x + 23, y + h - 8], fill=(120, 88, 56))
    d.rectangle([x + 84, y + h - 44, x + 89, y + h - 20], fill=(120, 88, 56))
    # upright desk, right
    poly([(x + w - 104, y + h - 52), (x + w - 30, y + h - 56), (x + w - 28, y + h - 45),
          (x + w - 102, y + h - 41)], fill=(158, 118, 76), outline=INK)
    d.rectangle([x + w - 100, y + h - 45, x + w - 95, y + h - 12], fill=(120, 88, 56))
    d.rectangle([x + w - 38, y + h - 46, x + w - 33, y + h - 13], fill=(120, 88, 56))
    # fallen ceiling beam
    poly([(x + int(w * 0.30), y + 14), (x + int(w * 0.44), y + 8), (x + int(w * 0.50), y + 16),
          (x + int(w * 0.36), y + 22)], fill=(126, 100, 74), outline=INK)
    # scattered backpacks
    for bx, by, col in ((x + int(w * 0.30), y + h - 27, (128, 34, 30)),
                        (x + int(w * 0.47), y + h - 19, (38, 54, 78)),
                        (x + int(w * 0.66), y + h - 24, (76, 82, 44))):
        d.rounded_rectangle([bx, by, bx + 26, by + 18], radius=5, fill=col, outline=INK)
        d.rectangle([bx + 8, by - 4, bx + 18, by + 2], fill=col, outline=INK)
        d.rectangle([bx + 9, by + 7, bx + 17, by + 11], fill=(226, 214, 190))
    # papers in the air
    for px, py in ((x + 108, y + 44), (x + 152, y + 28), (x + 198, y + 60),
                   (x + 176, y + 92), (x + 60, y + 52)):
        poly([(px, py), (px + 12, py - 5), (px + 15, py + 4), (px + 3, py + 9)],
             fill=(242, 236, 222), outline=GREY)
    # hairline cracks and a fallen ceiling tile
    d.line([(x + int(w * 0.66), y + 10), (x + int(w * 0.70), y + 34),
            (x + int(w * 0.66), y + 52)], fill=(150, 134, 112), width=1)
    poly([(x + int(w * 0.72), y + int(h * 0.44)), (x + int(w * 0.86), y + int(h * 0.40)),
          (x + int(w * 0.84), y + int(h * 0.50)), (x + int(w * 0.70), y + int(h * 0.52))],
         fill=(186, 172, 148), outline=GREY)
    # dust
    for cx, cy, r in ((x + 96, y + h - 62, 15), (x + 124, y + h - 70, 10),
                      (x + 72, y + h - 72, 9), (x + 172, y + h - 68, 12),
                      (x + 148, y + h - 58, 8)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(238, 230, 212))
    d.rectangle([x + 1, y + h - 3, x + w - 2, y + h - 1], fill=INK)


def ill_myanmar(x, y, w, h):
    """Wedding hall in ruins: sheared columns, fallen roof, white chairs."""
    frame(x, y, w, h, (218, 210, 192))
    d.rectangle([x + 1, y + 1, x + w - 2, y + int(h * 0.66)], fill=(206, 198, 178))
    d.rectangle([x + 1, y + int(h * 0.66), x + w - 2, y + h - 2], fill=(188, 178, 158))
    d.rectangle([x + int(w * 0.34), y + 4, x + int(w * 0.80), y + int(h * 0.66)], fill=(176, 166, 146))
    poly([(x + int(w * 0.40), y + int(h * 0.66)), (x + int(w * 0.52), y + 8),
          (x + int(w * 0.66), y + 6), (x + int(w * 0.72), y + int(h * 0.66))],
         fill=(96, 88, 76))
    # columns
    for cx in (x + int(w * 0.09), x + int(w * 0.23)):
        d.rectangle([cx, y + int(h * 0.14), cx + 11, y + int(h * 0.68)],
                    fill=(232, 224, 208), outline=GREY)
        d.rectangle([cx - 3, y + int(h * 0.12), cx + 14, y + int(h * 0.17)],
                    fill=(214, 204, 186), outline=GREY)
    d.rectangle([x + int(w * 0.83), y + int(h * 0.30), x + int(w * 0.83) + 11, y + int(h * 0.68)],
                fill=(228, 220, 202), outline=GREY)
    poly([(x + int(w * 0.83), y + int(h * 0.30)), (x + int(w * 0.83) + 11, y + int(h * 0.30)),
          (x + int(w * 0.83) + 9, y + int(h * 0.23)), (x + int(w * 0.83) + 2, y + int(h * 0.20))],
         fill=(206, 196, 178), outline=GREY)
    # collapsed roof slab and beams
    poly([(x + int(w * 0.36), y + int(h * 0.20)), (x + int(w * 0.86), y + int(h * 0.38)),
          (x + int(w * 0.86), y + int(h * 0.46)), (x + int(w * 0.34), y + int(h * 0.27))],
         fill=(112, 82, 58), outline=INK)
    poly([(x + int(w * 0.36), y + int(h * 0.13)), (x + int(w * 0.60), y + int(h * 0.52)),
          (x + int(w * 0.54), y + int(h * 0.56)), (x + int(w * 0.29), y + int(h * 0.17))],
         fill=(126, 94, 66), outline=INK)
    poly([(x + int(w * 0.58), y + 6), (x + int(w * 0.76), y + int(h * 0.10)),
          (x + int(w * 0.72), y + int(h * 0.20)), (x + int(w * 0.55), y + int(h * 0.16))],
         fill=(150, 140, 124), outline=INK)
    # torn wedding garland
    gx0, gy0, gx1, gy1 = x + int(w * 0.33), y + int(h * 0.20), x + int(w * 0.62), y + int(h * 0.29)
    for i in range(9):
        t = i / 8.0
        px = gx0 + (gx1 - gx0) * t
        py = gy0 + (gy1 - gy0) * t + 7
        col = (228, 192, 198) if i % 2 == 0 else (240, 234, 218)
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col, outline=(152, 122, 122))
    # white chairs, some tipped
    chairs = [(26, 40, 0), (68, 34, 0), (110, 46, -18), (148, 30, 0),
              (188, 42, 24), (224, 30, 0), (256, 46, -40), (96, 16, 8)]
    for cx_off, cy_off, ang in chairs:
        cx, cy = x + cx_off, y + h - cy_off
        seat = [(cx, cy), (cx + 22, cy), (cx + 22, cy + 5), (cx, cy + 5)]
        back = [(cx, cy - 14), (cx + 4, cy - 14), (cx + 4, cy), (cx, cy)]
        legs = [((cx + 2, cy + 5), (cx + 3, cy + 14)), ((cx + 18, cy + 5), (cx + 19, cy + 14))]
        if ang:
            r = math.radians(ang)
            cos_r, sin_r = math.cos(r), math.sin(r)
            ox, oy = cx + 11, cy + 2

            def rot(p):
                dx, dy = p[0] - ox, p[1] - oy
                return (ox + dx * cos_r - dy * sin_r, oy + dx * sin_r + dy * cos_r)

            seat = [rot(p) for p in seat]
            back = [rot(p) for p in back]
            legs = [(rot(a), rot(b)) for a, b in legs]
        poly(seat, fill=(246, 242, 232), outline=(120, 112, 100))
        poly(back, fill=(236, 232, 222), outline=(120, 112, 100))
        for p0, p1 in legs:
            d.line([p0, p1], fill=(120, 112, 100), width=1)
    # rubble and dust
    for rx, ry, rw in ((8, 10, 16), (140, 12, 20), (214, 14, 14), (284, 9, 18)):
        d.rectangle([x + rx, y + h - ry, x + rx + rw, y + h - ry + 7],
                    fill=(150, 142, 126), outline=GREY)
    for cx, cy, r in ((x + 132, y + h - 56, 12), (x + 160, y + h - 66, 8),
                      (x + 108, y + h - 66, 7)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(224, 216, 198))
    d.rectangle([x + 1, y + h - 3, x + w - 2, y + h - 1], fill=INK)


def ill_la(x, y, w, h):
    """Cracked high-rise windows over a shaking beach pier."""
    frame(x, y, w, h, (216, 228, 234))
    d.rectangle([x + 1, y + int(h * 0.60), x + w - 2, y + h - 2], fill=(146, 172, 190))
    d.rectangle([x + 1, y + int(h * 0.60), x + w - 2, y + int(h * 0.65)], fill=(216, 202, 174))
    for wy, wl in ((0.68, 0.40), (0.77, 0.28), (0.86, 0.34)):
        yy = y + int(h * wy)
        d.arc([x + int(w * 0.05), yy - 6, x + int(w * 0.05) + int(w * wl), yy + 6],
              200, 340, fill=(230, 240, 246), width=2)
        d.arc([x + int(w * 0.50), yy - 4, x + int(w * 0.50) + int(w * 0.38), yy + 8],
              190, 330, fill=(230, 240, 246), width=2)
    # pier deck, tilted
    deck_y = y + int(h * 0.53)
    poly([(x + 6, deck_y), (x + int(w * 0.58), deck_y - 11), (x + int(w * 0.58), deck_y - 3),
          (x + 6, deck_y + 8)], fill=(126, 96, 64), outline=INK)
    for i in range(6):
        px = x + 16 + i * 34
        d.rectangle([px, deck_y + 2, px + 4, y + int(h * 0.84)], fill=(96, 72, 48))
    d.line([(x + 6, deck_y + 9), (x + int(w * 0.58), deck_y - 2)], fill=INK, width=2)
    d.line([(x + 8, deck_y - 5), (x + int(w * 0.58), deck_y - 16)], fill=INK, width=1)
    for i in range(7):
        px = x + 14 + i * 40
        d.line([(px, deck_y - 4), (px - 2, deck_y - 15)], fill=INK, width=1)
    # high-rise
    bx0, bx1 = x + int(w * 0.61), x + w - 7
    by0, by1 = y + 6, y + int(h * 0.95)
    d.rectangle([bx0, by0, bx1, by1], fill=(178, 186, 190), outline=INK)
    d.rectangle([bx0, by0, bx1, by0 + 8], fill=(140, 148, 154), outline=INK)
    cols, rows, pad = 5, 9, 5
    cwid = (bx1 - bx0 - 2 * pad) / cols
    rhgt = (by1 - by0 - 18) / rows
    for r in range(rows):
        for c in range(cols):
            wx0 = bx0 + pad + c * cwid + 1
            wy0 = by0 + 14 + r * rhgt + 1
            wx1 = wx0 + cwid - 4
            wy1 = wy0 + rhgt - 4
            broken = (r * 7 + c * 3) % 5 == 0
            d.rectangle([wx0, wy0, wx1, wy1], fill=(52, 58, 64) if broken else (206, 220, 228),
                        outline=(96, 102, 108))
            if broken:
                poly([(wx0 + 2, wy1 - 1), (wx0 + (wx1 - wx0) * 0.55, wy0 + 1),
                      (wx1 - 1, wy1 - 1)], fill=(152, 172, 186))
    # crack down the facade
    crack = [(bx0 + 10, by0 + 2), (bx0 + 20, by0 + 34), (bx0 + 8, by0 + 58),
             (bx0 + 24, by0 + 88), (bx0 + 14, by0 + 116), (bx0 + 28, by1 - 6)]
    d.line(crack, fill=(26, 24, 20), width=3)
    d.line([(bx0 + 20, by0 + 34), (bx0 + 42, by0 + 46)], fill=(26, 24, 20), width=2)
    d.line([(bx0 + 24, by0 + 88), (bx0 + 4, by0 + 98)], fill=(26, 24, 20), width=2)
    # falling glass
    for sx, sy in ((bx0 - 16, by0 + 50), (bx0 - 26, by0 + 92), (bx0 - 10, by0 + 122),
                   (bx1 + 2, by0 + 70), (bx0 - 20, by0 + 20)):
        poly([(sx, sy), (sx + 8, sy + 3), (sx + 2, sy + 11)],
             fill=(238, 246, 250), outline=DEEP)
    d.rectangle([x + 1, y + h - 3, x + w - 2, y + h - 1], fill=INK)


# ---------------------------------------------------------------- leads
LIST_Y = 118
ILLO_Y = LIST_Y + 22
ILLO_H = 158
HEAD_Y = 306
BODY_Y = 344
NUMS_Y = 392

GUT = 12
COLW = (W - 2 * M - 2 * GUT) // 3

leads = [
    dict(n="1", kick="AFGHANISTAN", head="School blast kills 10 in Kunar",
         body="A mining-explosives depot beside a primary and middle school in Asadabad "
              "detonated at 10 a.m. Most of the 110 wounded were children; officials blamed "
              "negligence at the depot.",
         nums="10 STUDENTS DEAD · 110 WOUNDED", ill=ill_kunar),
    dict(n="2", kick="MYANMAR · SHAN STATE", head="Wedding airstrike kills 21",
         body="An airstrike hit a wedding venue in Moe Bye, killing 21 people including five "
              "children and wounding more than 40. A second strike on Mrauk-U killed nine.",
         nums="21 DEAD, 5 OF THEM CHILDREN · 40+ HURT", ill=ill_myanmar),
    dict(n="3", kick="CALIFORNIA", head="5.0 quake shakes Los Angeles",
         body="The quake struck 3.7 miles off Manhattan Beach at 9:30 a.m., the strongest in "
              "the LA basin since 2014. A 4.5 aftershock at 11:41 came before 40 more; "
              "windows shattered at LAX.",
         nums="M5.0 · 4.5 AFTERSHOCK · 40+ MORE", ill=ill_la),
]

for i, ld in enumerate(leads):
    x = M + i * (COLW + GUT)
    d.rectangle([x, LIST_Y, x + 22, LIST_Y + 15], fill=RED)
    d.text((x + 5, LIST_Y + 3), ld["n"], font=F(10, True), fill=PAPER)
    d.text((x + 28, LIST_Y + 3), ld["kick"], font=F(8.6, True), fill=RED)
    ld["ill"](x, ILLO_Y, COLW, ILLO_H)
    hf, hl, hlead = para(ld["head"], COLW, 2, 17, 12, bold=True, serif=True, lead=1.14)
    block(x, HEAD_Y, hl, hf, hlead)
    bf, bl, blead = para(ld["body"], COLW, 4, 8.8, 7.4, lead=1.28)
    block(x, BODY_Y, bl, bf, blead)
    d.rectangle([x, NUMS_Y - 5, x + COLW, NUMS_Y - 4], fill=INK)
    nf, nl, nlead = para(ld["nums"], COLW, 2, 9.2, 7.2, bold=True, lead=1.16)
    block(x, NUMS_Y, nl, nf, nlead, fill=RED)

LEAD_END = 412
rule(LEAD_END, wide=2)


# ---------------------------------------------------------------- pictograms
IC = 46


def ic_bg(x, y):
    d.rectangle([x, y, x + IC - 1, y + IC - 1], fill=(238, 232, 216), outline=(160, 152, 132))


def ic_balloon(x, y):
    ic_bg(x, y)
    d.ellipse([x + 10, y + 8, x + 32, y + 30], fill=RED, outline=INK)
    poly([(x + 21, y + 29), (x + 25, y + 29), (x + 23, y + 33)], fill=RED, outline=INK)
    d.line([(x + 23, y + 33), (x + 19, y + 41)], fill=INK)
    d.line([(x + 23, y + 33), (x + 27, y + 40)], fill=INK)
    d.rectangle([x + 16, y + 34, x + 30, y + 42], fill=(238, 232, 216))


def ic_ballot(x, y):
    ic_bg(x, y)
    d.rectangle([x + 8, y + 22, x + 38, y + 40], fill=DEEP, outline=INK)
    d.rectangle([x + 16, y + 25, x + 30, y + 29], fill=INK)
    d.rectangle([x + 18, y + 10, x + 29, y + 24], fill=(250, 248, 240), outline=INK)
    d.line([(x + 20, y + 15), (x + 27, y + 15)], fill=GREY)
    d.line([(x + 20, y + 19), (x + 27, y + 19)], fill=GREY)


def ic_atom(x, y):
    ic_bg(x, y)
    d.ellipse([x + 19, y + 20, x + 27, y + 28], fill=RED, outline=INK)
    d.ellipse([x + 6, y + 15, x + 40, y + 33], outline=INK, width=1)
    d.ellipse([x + 11, y + 7, x + 35, y + 41], outline=INK, width=1)
    d.arc([x + 7, y + 6, x + 39, y + 42], 300, 60, fill=INK, width=1)


def ic_rotate(x, y):
    ic_bg(x, y)
    d.arc([x + 10, y + 10, x + 36, y + 36], 150, 380, fill=INK, width=3)
    poly([(x + 32, y + 9), (x + 37, y + 18), (x + 27, y + 16)], fill=INK)
    d.ellipse([x + 20, y + 20, x + 26, y + 26], fill=RED)


def ic_missile(x, y):
    ic_bg(x, y)
    poly([(x + 8, y + 32), (x + 30, y + 14), (x + 36, y + 16), (x + 14, y + 36)],
         fill=(120, 122, 118), outline=INK)
    poly([(x + 30, y + 14), (x + 36, y + 16), (x + 33, y + 11)], fill=RED, outline=INK)
    d.line([(x + 12, y + 28), (x + 8, y + 36)], fill=RED, width=2)
    d.line([(x + 16, y + 32), (x + 12, y + 40)], fill=(200, 130, 40), width=1)


def ic_drone(x, y):
    ic_bg(x, y)
    d.rectangle([x + 18, y + 20, x + 28, y + 26], fill=DEEP, outline=INK)
    for cx, cy in ((x + 11, y + 13), (x + 35, y + 13), (x + 11, y + 33), (x + 35, y + 33)):
        d.ellipse([cx - 6, cy - 3, cx + 6, cy + 3], fill=(170, 176, 182), outline=INK)
        d.line([(cx, cy), (x + 23, y + 23)], fill=INK)
    d.ellipse([x + 21, y + 31, x + 25, y + 35], fill=RED)


def ic_ship(x, y):
    ic_bg(x, y)
    poly([(x + 6, y + 27), (x + 40, y + 27), (x + 34, y + 37), (x + 12, y + 37)],
         fill=(64, 78, 92), outline=INK)
    d.rectangle([x + 16, y + 17, x + 28, y + 26], fill=(216, 214, 204), outline=INK)
    d.rectangle([x + 20, y + 11, x + 24, y + 17], fill=(216, 214, 204), outline=INK)
    d.line([(x + 6, y + 40), (x + 40, y + 40)], fill=DEEP, width=2)
    d.line([(x + 10, y + 43), (x + 30, y + 43)], fill=DEEP, width=1)


def ic_med(x, y):
    ic_bg(x, y)
    d.rectangle([x + 19, y + 9, x + 27, y + 37], fill=RED, outline=INK)
    d.rectangle([x + 9, y + 19, x + 37, y + 27], fill=RED, outline=INK)


def ic_heli(x, y):
    ic_bg(x, y)
    d.ellipse([x + 12, y + 20, x + 30, y + 33], fill=(96, 104, 112), outline=INK)
    d.line([(x + 28, y + 26), (x + 38, y + 26)], fill=INK, width=3)
    d.line([(x + 36, y + 21), (x + 40, y + 31)], fill=INK, width=2)
    d.line([(x + 6, y + 16), (x + 38, y + 16)], fill=INK, width=2)
    d.line([(x + 22, y + 16), (x + 22, y + 21)], fill=INK, width=2)
    d.line([(x + 16, y + 33), (x + 16, y + 39)], fill=INK, width=2)
    d.line([(x + 26, y + 33), (x + 26, y + 39)], fill=INK, width=2)


def ic_flood(x, y):
    ic_bg(x, y)
    d.rectangle([x + 7, y + 24, x + 39, y + 40], fill=(150, 176, 194))
    for yy in (15, 23, 31):
        d.arc([x + 5, y + yy, x + 24, y + yy + 8], 185, 355, fill=(44, 84, 116), width=2)
        d.arc([x + 20, y + yy, x + 39, y + yy + 8], 185, 355, fill=(44, 84, 116), width=2)
    poly([(x + 9, y + 18), (x + 17, y + 10), (x + 21, y + 14), (x + 15, y + 20)],
         fill=(230, 226, 210), outline=INK)


def ic_bars(x, y):
    ic_bg(x, y)
    d.rectangle([x + 10, y + 8, x + 36, y + 39], fill=(206, 200, 184), outline=INK)
    for i in range(3):
        bx = x + 14 + i * 8
        d.rectangle([bx, y + 8, bx + 3, y + 39], fill=INK)
    d.rectangle([x + 10, y + 22, x + 36, y + 25], fill=INK)


def ic_cart(x, y):
    ic_bg(x, y)
    poly([(x + 10, y + 16), (x + 36, y + 16), (x + 32, y + 29), (x + 14, y + 29)],
         fill=(150, 112, 72), outline=INK)
    d.line([(x + 6, y + 10), (x + 10, y + 16)], fill=INK, width=2)
    d.ellipse([x + 14, y + 31, x + 20, y + 37], fill=INK)
    d.ellipse([x + 27, y + 31, x + 33, y + 37], fill=INK)
    d.text((x + 17, y + 18), "$", font=F(9, True), fill=PAPER)


# ---------------------------------------------------------------- grid of 12
GRID_Y = 420
ROW_H = 92
GAP = 8
GW = (W - 2 * M - 3 * GAP) // 4

grid = [
    ("Macy's 100th parade marches, two days late",
     "100 balloons, 1,000 clowns; first weather postponement in its history", ic_balloon),
    ("Victoria: Coalition landslide ends 12 years of Labor",
     "Jess Wilson, 36, becomes first popularly elected female premier", ic_ballot),
    ("Taiwan local polls; nuclear referendum passes",
     "KMT holds Taipei; 7.43m to 4.55m yes ends 'nuclear-free homeland'", ic_atom),
    ("Netanyahu offers Eisenkot a rotation",
     "Rival gets first turn as PM; Eisenkot gives him 24 hours; talks Sunday", ic_rotate),
    ("Houthis and Saudis trade capital strikes",
     "Riyadh intercepts a cruise missile; Sanaa raids kill 11, wound 15", ic_missile),
    ("Russia claims 1,246 drones downed overnight",
     "Record, unverified; 400+ aimed at Moscow; 9 killed across Ukraine", ic_drone),
    ("US disables tanker Pacific Archer",
     "Palau-flagged ship accused of breaching the blockade of Iranian ports", ic_ship),
    ("Israeli strike kills two MSF staff in Gaza",
     "Outside a Gaza City clinic; MSF's staff toll reaches 17; Israel disputes it", ic_med),
    ("Peru helicopter crash kills 8 in the VRAEM",
     "Air Force rescue mission; pilot Enzo Espinoza Roque is sole survivor", ic_heli),
    ("El Niño floods kill 34 in Peru and Ecuador",
     "47,000 affected; 2,000 families hit in Piura; rescues under way", ic_flood),
    ("Kenya cult leader guilty of 123 more deaths",
     "Mackenzie: manslaughter of followers starved to 'meet Jesus'; 200 years served", ic_bars),
    ("Black Friday online spend sets $13.1bn record",
     "Up 11% on 2025, beating forecast; AI referral traffic up 163% (Adobe)", ic_cart),
]

for i, (head, line, icon) in enumerate(grid):
    r, c = divmod(i, 4)
    x = M + c * (GW + GAP)
    y = GRID_Y + r * (ROW_H + GAP)
    if c:
        d.line([(x - GAP // 2, y + 4), (x - GAP // 2, y + ROW_H - 6)], fill=LIGHT)
    icon(x, y)
    tf_, tl, tlead = para(head, GW - IC - 8, 3, 9.6, 7.4, bold=True, lead=1.16)
    yy = block(x + IC + 7, y - 1, tl, tf_, tlead)
    bf_, bl, blead = para(line, GW - IC - 8, 3, 8.4, 6.6, lead=1.20)
    block(x + IC + 7, yy + 1, bl, bf_, blead, fill=(66, 62, 54))
    if r < 2:
        d.line([(x, y + ROW_H + GAP // 2 - 1), (x + GW, y + ROW_H + GAP // 2 - 1)], fill=LIGHT)

GRID_END = GRID_Y + 3 * ROW_H + 2 * GAP + 2
rule(GRID_END, wide=2)


# ---------------------------------------------------------------- also list + map
ALSO_Y = GRID_END + 7
ALSO_BOT = 850
d.text((M, ALSO_Y), "ALSO TODAY — 21 MORE STORIES", font=F(9.2, True), fill=RED)
d.line([(M + 178, ALSO_Y + 6), (M + 300, ALSO_Y + 6)], fill=LIGHT)

also = [
    "France: 44,500 march; 12,500 in Paris",
    "S&P holds France at A+, outlook now negative",
    "UK's biggest-spending dept hit by cyberattack",
    "Hackers reach Air Force Cloud One; core 'safe'",
    "World Liberty token falls around 50%",
    "Iran says it downed a US drone — unverified",
    "Eight nations press PA on early-2027 elections",
    "Costa Rica bars UN rapporteur Albanese",
    "Mexico files complaint over US DEA tip lines",
    "Tirana clashes: protesters demand Rama resign",
    "EU delays PHEV emissions update until 2030",
    "India, Denmark sign five-year defence plan",
    "Uganda starts Africa's first mRNA Ebola trial",
    "South Korea breaks ground on AI data centre",
    "Denisovan remains found in southern China",
    "Palmeiras win a fourth Copa Libertadores",
    "Man Utd 0-4 Brentford; Wilson scores twice",
    "Malinin wins NHK Trophy with 305.31 points",
    "Italy beat Czechia 2-1, reach Davis Cup final",
    "Shiffrin finishes 2nd at Killington on return",
    "Zapatistas open a 'Tour for Life' in Chiapas",
]

ACOLW = 202
AGAP = 8
AY = ALSO_Y + 15
available = ALSO_BOT - AY

size = 8.4
while size > 5.8:
    f = F(size)
    if all(len(wrap("\u2022 " + item, f, ACOLW)) == 1 for item in also):
        break
    size -= 0.2

pitch = available / 7.0
for col in range(3):
    for row, item in enumerate(also[col * 7:(col + 1) * 7]):
        yy = int(round(AY + row * pitch))
        d.text((M + col * (ACOLW + AGAP), yy), "\u2022 " + item, font=f, fill=(58, 54, 46))
        d.text((M + col * (ACOLW + AGAP) + 1, yy), "\u2022", font=f, fill=RED)
    if col:
        d.line([(M + col * (ACOLW + AGAP) - AGAP // 2, AY - 2),
                (M + col * (ACOLW + AGAP) - AGAP // 2, ALSO_BOT - 6)], fill=(226, 220, 205))

# --- map
MX = M + 3 * ACOLW + 2 * AGAP + 12
MY = ALSO_Y + 10
MW, MH = W - M - MX, ALSO_BOT - MY
d.text((MX, ALSO_Y), "WHERE IT HAPPENED", font=F(9.2, True), fill=RED)
d.line([(MX + 112, ALSO_Y + 6), (MX + 178, ALSO_Y + 6)], fill=LIGHT)
_lg = 6.4
d.ellipse([MX + 190, ALSO_Y + 3, MX + 196, ALSO_Y + 9], fill=RED)
d.text((MX + 199, ALSO_Y + 1), "lead", font=F(_lg), fill=INK)
d.ellipse([MX + 228, ALSO_Y + 4, MX + 233, ALSO_Y + 9], fill=(28, 26, 22))
d.text((MX + 237, ALSO_Y + 1), "grid / also", font=F(_lg), fill=INK)
d.text((MX + 288, ALSO_Y + 1), "23 pins", font=F(_lg, True), fill=GREY)
MY += 14
d.rectangle([MX, MY, MX + MW, MY + MH], fill=(230, 232, 226), outline=(150, 152, 142))

LON0, LON1 = -132.0, 152.0
LAT0, LAT1 = 72.0, -48.0


def prj(lon, lat):
    px = MX + 4 + (lon - LON0) / (LON1 - LON0) * (MW - 8)
    py = MY + 4 + (LAT0 - lat) / (LAT0 - LAT1) * (MH - 8)
    return px, py


CONT = [
    [(-168, 66), (-140, 70), (-100, 72), (-78, 68), (-60, 58), (-66, 46), (-80, 32),
     (-97, 26), (-105, 20), (-116, 30), (-126, 41), (-140, 58), (-168, 66)],
    [(-105, 20), (-92, 15), (-83, 8), (-77, 8), (-86, 15), (-97, 19)],
    [(-81, 10), (-70, 12), (-60, 8), (-50, 0), (-35, -6), (-40, -22), (-58, -35),
     (-65, -45), (-72, -53), (-75, -35), (-79, -15), (-81, 10)],
    [(-10, 44), (-10, 58), (0, 62), (10, 58), (20, 60), (30, 60), (40, 48), (28, 40),
     (20, 38), (10, 42), (0, 42), (-10, 44)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (32, 32), (43, 12), (51, 11), (42, -2),
     (40, -12), (35, -22), (25, -34), (18, -34), (12, -18), (8, -5), (-8, 5), (-17, 15)],
    [(30, 60), (50, 68), (80, 72), (110, 73), (140, 70), (160, 60), (140, 50), (128, 42),
     (122, 32), (118, 24), (108, 20), (100, 12), (95, 6), (88, 20), (80, 8), (72, 20),
     (62, 26), (50, 30), (42, 38), (32, 45), (30, 60)],
    [(114, -22), (122, -18), (130, -12), (142, -11), (153, -25), (150, -37), (140, -38),
     (128, -32), (115, -34), (114, -22)],
    [(-48, 60), (-22, 68), (-18, 80), (-44, 83), (-58, 76), (-55, 64), (-48, 60)],
    [(129, 32), (136, 36), (141, 42), (144, 44), (140, 36), (134, 31)],
    [(166, -46), (174, -41), (176, -36), (170, -40)],
]

for cont in CONT:
    poly([prj(lon, lat) for lon, lat in cont], fill=(188, 192, 172), outline=(96, 100, 88))

for lon, lat in ((105, -5), (113, -8), (122, -8), (8, 41), (-4, 53), (18, 60), (26, 64)):
    px, py = prj(lon, lat)
    d.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=(203, 205, 192))

PINS = [
    (-71.1, 34.9, 1), (-118.4, 33.9, 1), (97.0, 21.0, 1),
    (-74.0, 40.7, 0), (145.0, -37.8, 0), (121.5, 25.0, 0),
    (46.7, 24.7, 0), (44.2, 15.4, 0), (37.6, 55.8, 0), (30.5, 50.4, 0),
    (57.5, 24.0, 0), (34.4, 31.5, 0), (-73.5, -12.5, 0), (-80.6, -5.2, 0),
    (36.8, -1.3, 0), (-0.1, 51.5, 0), (2.3, 48.9, 0), (19.8, 41.3, 0),
    (-2.2, 53.5, 0), (139.7, 35.7, 0), (11.3, 44.5, 0), (-72.8, 43.6, 0),
    (-92.6, 16.7, 0),
]

for lon, lat, big in PINS:
    px, py = prj(lon, lat)
    if big:
        d.ellipse([px - 4.5, py - 4.5, px + 4.5, py + 4.5], fill=RED, outline=PAPER)
    else:
        d.ellipse([px - 2.9, py - 2.9, px + 2.9, py + 2.9], fill=(28, 26, 22), outline=PAPER)




# ---------------------------------------------------------------- region bar
RB_Y = 858
d.text((M, RB_Y + 1), "BY REGION", font=F(8.4, True), fill=INK)
regions = [("Americas", 12, (58, 88, 118)), ("Europe", 8, (128, 44, 38)),
           ("Asia-Pacific", 8, (52, 92, 66)), ("Middle East", 6, (150, 108, 44)),
           ("Africa", 2, (98, 62, 110))]
bar_x = M + 62
bar_w = W - M - bar_x
total = sum(r[1] for r in regions)
acc = 0
for name, n, col in regions:
    x0 = bar_x + int(acc / total * bar_w)
    acc += n
    x1 = bar_x + int(acc / total * bar_w) - 1
    d.rectangle([x0, RB_Y, x1, RB_Y + 12], fill=col)
    lab = "%s %d" % (name, n)
    lf = F(7.2, True)
    if tw(lab, lf) < (x1 - x0) - 4:
        d.text(((x0 + x1 - tw(lab, lf)) / 2, RB_Y + 3), lab, font=lf, fill=PAPER)
    else:
        d.text((x0 + 2, RB_Y + 3), str(n), font=lf, fill=PAPER)
        d.text((x0, RB_Y + 13), name.split()[0], font=F(6.0), fill=INK)


# ---------------------------------------------------------------- KPI strip
KPI_Y = 880
KH = 44
kpis = [
    ("1,246", "drones Russia says it downed (claim unverified)"),
    ("10", "students dead, 110 wounded — Kunar"),
    ("21", "dead incl. 5 children — Myanmar wedding"),
    ("5.0", "magnitude, off Manhattan Beach, LA"),
    ("$13.1bn", "record US Black Friday online spend"),
    ("7.43m", "yes votes, Taiwan nuclear referendum"),
]
kbw = (W - 2 * M - 5 * 6) // 6
for i, (num, lab) in enumerate(kpis):
    kx = M + i * (kbw + 6)
    d.rectangle([kx, KPI_Y, kx + kbw, KPI_Y + KH], fill=(232, 224, 206))
    d.rectangle([kx, KPI_Y, kx + kbw, KPI_Y + 2], fill=RED)
    nf = F(16, True, True)
    while tw(num, nf) > kbw - 8:
        nf = F(nf.size - 1, True, True)
    d.text((kx + 5, KPI_Y + 4), num, font=nf, fill=RED)
    lf, ll, llead = para(lab, kbw - 9, 3, 6.6, 5.4, lead=1.10)
    block(kx + 5, KPI_Y + 23, ll, lf, llead, fill=(52, 48, 42))


# ---------------------------------------------------------------- date check + timeline
DC_Y = 930
DC_W, DC_H = 536, 62
d.rectangle([M, DC_Y, M + DC_W, DC_Y + DC_H], fill=(238, 232, 216), outline=(150, 144, 126))
d.text((M + 6, DC_Y + 4), "DATE CHECK — REPORTED ON ANOTHER DAY, NOT IN THE 36",
       font=F(6.8, True), fill=RED)
datecheck = [
    "Germany's €556bn 2027 budget — passed 27 Nov",
    "EU 2028–34 budget summit failure — 27 Nov",
    "Spain's snap general election — votes 29 Nov",
    "Canada's Bill 21 ruling — 27 Nov",
    "United Fidelity Bank seizure — 27 Nov",
    "Malinin's 114.81 record — set 27 Nov",
    "Binance's $6.3bn hack — 29 Oct",
    "Canary boat first report — 27 Nov",
    "UK migration, ECB chief pick — 26 Nov",
    "Thanksgiving storm, parade call-off — 26 Nov",
]
cdf = F(6.5)
colw2 = (DC_W - 12) // 2
for i, item in enumerate(datecheck):
    col, row = divmod(i, 5)
    d.text((M + 6 + col * (colw2 + 1), DC_Y + 15 + row * 9),
           "× " + item, font=cdf, fill=(70, 66, 58))

TL_X = M + DC_W + 12
TL_W = W - M - TL_X
d.text((TL_X, DC_Y + 2), "THE DAY IN UTC", font=F(7.2, True), fill=INK)
ty = DC_Y + 18
d.line([(TL_X + 2, ty), (TL_X + TL_W - 2, ty)], fill=INK, width=2)
beats = [("05:30", "Kunar blast"), ("08:00", "Taiwan polls close"),
         ("14:00", "Macy's parade"), ("15:00", "Brentford kick-off"),
         ("17:30", "LA quake")]
for i, (t, lab) in enumerate(beats):
    frac = i / (len(beats) - 1)
    bx = TL_X + 2 + frac * (TL_W - 6)
    d.line([(bx, ty - 4), (bx, ty + 4)], fill=RED, width=1)
    d.ellipse([bx - 2, ty - 2, bx + 2, ty + 2], fill=RED)
    lf = F(6.4, True)
    lw = tw(t, lf)
    d.text((min(max(bx - lw / 2, TL_X), TL_X + TL_W - lw), ty + 5), t, font=lf, fill=RED)
    bf2 = F(6.0)
    for j, ln in enumerate(wrap(lab, bf2, 84)[:2]):
        d.text((min(max(bx - tw(ln, bf2) / 2, TL_X), TL_X + TL_W - tw(ln, bf2)),
                ty + 14 + j * 7), ln, font=bf2, fill=(56, 52, 46))

d.text((TL_X, DC_Y + 42), "CERTAINTY", font=F(6.6, True), fill=INK)
d.text((TL_X, DC_Y + 51),
       "Russia's 1,246 claim and Iran's drone-downing claim (CENTCOM silent) are unverified.",
       font=F(6.2), fill=(56, 52, 46))


# ---------------------------------------------------------------- footer
fy = 1002
d.line([(M, fy), (W - M, fy)], fill=INK, width=1)
end = "36 stories, one day — Saturday 28 November 2026."
ef = F(7.0, True)
ew = tw(end, ef)
d.text((W - M - ew, fy + 5), end, font=ef, fill=INK)
src = ("SOURCES: AP · Reuters · BBC · Al Jazeera · NPR · CNN · The Guardian · "
       "ABC Australia · El País · Focus Taiwan · USGS · Adobe Analytics")
sf2 = F(6.4)
while tw(src, sf2) > (W - 2 * M) - ew - 16 and sf2.size > 4:
    sf2 = F(sf2.size - 0.2)
d.text((M, fy + 5), src, font=sf2, fill=(72, 68, 60))

img.save("entry.png", optimize=True)
print("wrote entry.png")
