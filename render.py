#!/usr/bin/env python3
"""
The World in One Day - Saturday 28 November 2026.

Draws a single 1024x1024 newspaper front page summing up 36 stories that
happened, or were first reported, on 28 November 2026.

Everything here is deterministic: fixed colours, fixed coordinates, no
clock reads, no randomness, no files read except this script itself.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "entry.png")

W = H = 1024
M = 10
RIGHT = W - M

# ---------------------------------------------------------------- palette
PAPER = (247, 244, 236)
PAPER_ALT = (240, 236, 226)
INK = (24, 21, 18)
INK_SOFT = (74, 68, 60)
MUTED = (118, 110, 98)
RULE = (176, 168, 155)
RULE_SOFT = (208, 201, 188)
RED = (156, 30, 24)
NAVY = (30, 48, 74)
OLIVE = (104, 118, 66)
OCHRE = (166, 116, 40)
PLUM = (104, 72, 108)
WHITE = (255, 253, 248)

REGION_COLOUR = {
    "Americas": (140, 58, 46),
    "Europe": (46, 72, 106),
    "Asia-Pacific": (94, 110, 60),
    "Middle East": (163, 114, 42),
    "Africa": (102, 70, 104),
}

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_font_cache = {}


def font(size, bold=False):
    key = (int(size * 4), bold)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(FONT_BOLD if bold else FONT_REG, key[0] / 4.0)
    return _font_cache[key]


FONT_CACHE_PT = {}


def pt(size, bold=False):
    """Point-size fonts (Pillow wants ints here for metric stability)."""
    size = int(round(size))
    key = (size, bold)
    if key not in FONT_CACHE_PT:
        FONT_CACHE_PT[key] = ImageFont.truetype(
            FONT_BOLD if bold else FONT_REG, size
        )
    return FONT_CACHE_PT[key]


def tw(s, size, bold=False):
    return pt(size, bold).getlength(s)


def fit(s, size, bold, maxw, floor=5.5):
    """Largest size <= size at which s fits maxw."""
    sz = size
    while sz > floor and tw(s, sz, bold) > maxw:
        sz -= 0.2
    return sz


def text(d, xy, s, size, bold=False, fill=INK, anchor="la"):
    d.text(xy, s, font=pt(size, bold), fill=fill, anchor=anchor)


def fit_text(d, xy, s, size, bold, fill, maxw, anchor="la", floor=5.5):
    sz = fit(s, size, bold, maxw, floor)
    d.text(xy, s, font=pt(sz, bold), fill=fill, anchor=anchor)
    return sz


def wrap(s, size, bold, maxw):
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if tw(trial, size, bold) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, s, size, bold, fill, maxw, maxlines, leading):
    lines = wrap(s, size, bold, maxw)
    if len(lines) > maxlines:
        lines = lines[:maxlines]
        last = lines[-1]
        while last and tw(last + "...", size, bold) > maxw:
            last = last[:-1]
        lines[-1] = last + "..."
    for i, ln in enumerate(lines):
        text(d, (x, y + i * leading), ln, size, bold, fill)
    return y + len(lines) * leading


def hline(d, y, x0=M, x1=RIGHT, fill=RULE, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def vline(d, x, y0, y1, fill=RULE, width=1):
    d.line([(x, y0), (x, y1)], fill=fill, width=width)


def box(d, x0, y0, x1, y1, outline=RULE, width=1, fill=None):
    if fill is not None:
        d.rectangle([x0, y0, x1, y1], fill=fill)
    d.rectangle([x0, y0, x1, y1], outline=outline, width=width)


# ================================================================ stories
# Leads: (kicker, headline, summary, stats, region)
LEADS = [
    (
        "1  AFGHANISTAN",
        "School blast kills 10 in Kunar",
        "A mining-explosives depot beside a primary and middle school in "
        "Asadabad blew up at 10 a.m. Most of the 110 wounded are children; "
        "officials blame negligence at the depot.",
        "10 STUDENTS DEAD  \u00b7  110 WOUNDED",
        "Asia-Pacific",
    ),
    (
        "2  MYANMAR  \u00b7  SHAN STATE",
        "Wedding airstrike kills 21",
        "A military strike hit a wedding venue in Moe Bye, killing 21 people "
        "including five children and wounding more than 40. A second strike "
        "on Mrauk-U killed 9 more.",
        "21 DEAD, 5 OF THEM CHILDREN  \u00b7  40+ HURT",
        "Asia-Pacific",
    ),
    (
        "3  CALIFORNIA",
        "5.0 quake shakes Los Angeles",
        "The quake struck 3.7 miles off Manhattan Beach at 9:30 a.m., the "
        "strongest in the LA basin since 2014. A 4.5 aftershock hit at 11:41 "
        "a.m.; 40+ followed and windows shattered at LAX.",
        "M5.0  \u00b7  4.5 AFTERSHOCK  \u00b7  40+ MORE",
        "Americas",
    ),
]

# Grid: (headline, line, region, pictogram key)
GRID = [
    ("Macy's 100th parade marches, two days late",
     "100 balloons, 1,000 clowns; first weather postponement in its history",
     "Americas", "parade"),
    ("Victoria: coalition landslide ends 12 years of Labor",
     "Jess Wilson, 36, becomes first popularly elected female premier",
     "Asia-Pacific", "vote"),
    ("Taiwan local elections; nuclear referendum passes",
     "KMT holds Taipei; 7.43m yes to 4.55m no, ending 'nuclear-free homeland'",
     "Asia-Pacific", "nuclear"),
    ("Netanyahu offers Eisenkot a rotation as PM",
     "Rival gets first turn; Eisenkot gives him 24 hours to prove it is real",
     "Middle East", "rotate"),
    ("Houthis and Saudis trade capital strikes",
     "Riyadh intercepts a cruise missile; Sanaa strikes kill 11, wound 15",
     "Middle East", "strike"),
    ("Russia claims 1,246 drones downed overnight",
     "Record claim, unverified; 9 killed across Ukraine",
     "Europe", "drone"),
    ("US disables tanker Pacific Archer",
     "Palau-flagged ship accused of breaching the blockade of Iranian ports",
     "Middle East", "tanker"),
    ("Israeli strike kills two MSF staff in Gaza",
     "Outside a Gaza City clinic; MSF's staff toll reaches 17; Israel disputes it",
     "Middle East", "medic"),
    ("Peru helicopter crash kills 8 in the VRAEM",
     "Air Force rescue mission; pilot Enzo Espinoza Roque is sole survivor",
     "Americas", "heli"),
    ("El Ni\u00f1o floods kill 34 in Peru and Ecuador",
     "47,000 people affected; 2,000 families hit in Piura; rescues under way",
     "Americas", "flood"),
    ("Kenya cult leader guilty of 123 more deaths",
     "Mackenzie: followers starved to 'meet Jesus'; already serving 200 years",
     "Africa", "prison"),
    ("Black Friday online spend sets $13.1bn record",
     "Up 11% on 2025, beating forecast; AI referral traffic up 163% (Adobe)",
     "Americas", "cart"),
]

# Also list: 21 further stories, two columns.
ALSO = [
    ("France", "44,500 march, 12,500 in Paris, against violence to women"),
    ("Markets", "S&P keeps France at A+ but cuts the outlook to negative"),
    ("UK", "biggest-spending department confirms a cyberattack"),
    ("US", "hackers reach Air Force Cloud One; critical parts 'safe'"),
    ("Crypto", "Trump-backed World Liberty token falls around 50%"),
    ("Iran", "army says it downed a US drone over Hormuz \u2014 unverified"),
    ("PA", "eight nations urge elections by early 2027"),
    ("Costa Rica", "bars UN rapporteur Albanese; she leaves after 2 days"),
    ("Mexico", "files a formal complaint over US DEA tip lines"),
    ("Albania", "clashes in Tirana as protesters demand Rama resign"),
    ("EU", "delays plug-in hybrid emissions update until 2030"),
    ("India", "and Denmark adopt a five-year defence and space plan"),
    ("Uganda", "begins Africa's first mRNA Ebola vaccine trial"),
    ("South Korea", "breaks ground on a Gangwon AI data centre"),
    ("China", "Denisovan remains and an unknown lineage found"),
    ("Football", "Palmeiras beat Estudiantes 1-0 for a 4th Libertadores"),
    ("Football", "Man Utd thrashed 4-0 by Brentford at Old Trafford"),
    ("Skating", "Malinin wins the NHK Trophy with 305.31 points"),
    ("Tennis", "Italy beat Czechia 2-1, reach the Davis Cup final"),
    ("Skiing", "Shiffrin 2nd in the Killington giant slalom"),
    ("Mexico", "Zapatistas begin 'Tour for Life' from Chiapas"),
]

KPIS = [
    ("1,246", "drones Russia says it downed overnight \u2014 a record, unverified claim"),
    ("10", "students dead and 110 wounded in the Kunar school blast"),
    ("21", "dead in the Myanmar wedding strike, five of them children"),
    ("5.0", "magnitude of the Los Angeles quake, strongest there since 2014"),
    ("$13.1bn", "record US Black Friday online spend, up 11% (Adobe)"),
    ("7.43m", "yes votes in Taiwan's referendum on returning to nuclear power"),
]

DATE_CHECK = [
    ("Germany", "\u20ac556bn 2027 budget passed 27 Nov"),
    ("EU", "budget summit failed 27 Nov"),
    ("Spain", "general election is on 29 Nov"),
    ("Canada", "Bill 21 ruling delivered 27 Nov"),
    ("US banks", "United Fidelity seized 27 Nov"),
    ("Skating", "Malinin's 114.81 record set 27 Nov"),
    ("Crypto", "$6.3bn Binance hack was 29 Oct"),
    ("Canaries", "migrant boat first reported 27 Nov"),
    ("UK / ECB", "migration and bank-chief picks 26 Nov"),
    ("Weather", "Thanksgiving storm 26 Nov; parade then postponed"),
]

TIMELINE = [
    (5.5, "05:30", "Kunar blast"),
    (8.0, "08:00", "Taiwan polls close"),
    (15.0, "15:00", "Brentford 4-0"),
    (17.5, "17:30", "LA quake"),
]

# Pins: (lon, lat, is_lead)
PINS = [
    (71.1, 34.9, True),    # Kunar
    (97.5, 20.3, True),    # Moe Bye
    (-118.3, 33.9, True),  # Los Angeles
    (-74.0, 40.7, False),  # New York
    (144.6, -37.6, False),  # Victoria
    (121.5, 25.0, False),  # Taipei
    (46.7, 24.7, False),   # Riyadh
    (44.2, 15.4, False),   # Sanaa
    (37.6, 55.8, False),   # Moscow
    (30.5, 50.5, False),   # Kyiv
    (58.0, 25.5, False),   # Gulf of Oman
    (34.4, 31.5, False),   # Gaza
    (-74.0, -12.5, False),  # VRAEM
    (-80.6, -5.2, False),  # Piura
    (36.8, -1.3, False),   # Nairobi
    (-0.1, 51.5, False),   # London
    (2.35, 48.85, False),  # Paris
    (19.8, 41.3, False),   # Tirana
    (-2.24, 53.5, False),  # Manchester
    (139.7, 35.7, False),  # Tokyo
    (11.3, 44.5, False),   # Bologna
    (-72.8, 43.6, False),  # Killington
    (-92.6, 16.7, False),  # Chiapas
]

CONTINENTS = [
    # North America
    [(-168, 65), (-150, 70), (-125, 71), (-100, 73), (-80, 70), (-62, 60),
     (-55, 48), (-66, 44), (-70, 41), (-76, 35), (-81, 25), (-97, 26),
     (-105, 20), (-115, 29), (-124, 40), (-125, 49), (-135, 58), (-152, 60)],
    # Central America
    [(-97, 16), (-88, 16), (-83, 9), (-78, 8), (-84, 13), (-94, 17)],
    # South America
    [(-78, 8), (-68, 11), (-60, 9), (-50, 1), (-35, -5), (-38, -16),
     (-48, -25), (-58, -38), (-66, -46), (-73, -53), (-76, -45), (-71, -30),
     (-70, -18), (-79, -5)],
    # Europe
    [(-10, 36), (-9, 44), (-2, 48), (2, 51), (5, 58), (10, 58), (10, 64),
     (18, 70), (30, 70), (30, 60), (27, 55), (24, 50), (20, 45), (28, 41),
     (23, 38), (14, 38), (12, 45), (6, 43), (-2, 37)],
    # Africa
    [(-17, 15), (-16, 22), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31),
     (35, 25), (43, 12), (51, 11), (42, 0), (40, -10), (35, -22), (25, -34),
     (18, -34), (12, -18), (9, -2), (3, 5), (-8, 5)],
    # Asia
    [(30, 70), (60, 72), (90, 76), (120, 74), (145, 71), (168, 68),
     (178, 64), (168, 60), (158, 56), (155, 48), (140, 45), (135, 34),
     (122, 30), (120, 22), (108, 10), (100, 5), (98, 12), (92, 20),
     (88, 22), (80, 9), (77, 8), (72, 20), (66, 25), (58, 25), (50, 28),
     (45, 38), (38, 40), (30, 42), (30, 50)],
    # Australia
    [(113, -22), (122, -18), (130, -12), (142, -11), (146, -19), (153, -28),
     (150, -38), (140, -38), (130, -32), (115, -34)],
    # Britain
    [(-5, 50), (-2, 51), (0, 53), (-1, 56), (-4, 58), (-6, 55)],
    # Japan
    [(130, 32), (136, 35), (141, 41), (145, 44), (142, 39), (137, 34)],
    # Madagascar
    [(44, -13), (49, -17), (47, -25), (43, -20)],
]


# ================================================================ masthead
def draw_masthead(d):
    d.rectangle([M, 9, RIGHT, 12], fill=INK)
    text(d, (M, 16), "No. 1  \u00b7  36 STORIES  \u00b7  ONE DAY", 7.6, True, INK_SOFT)
    text(d, (RIGHT, 14), "SATURDAY", 8.0, True, RED, anchor="ra")
    text(d, (RIGHT, 25), "EDITION  \u00b7  THE WORLD", 6.4, False, MUTED, anchor="ra")

    title = "THE WORLD IN ONE DAY"
    tsz = fit(title, 54, True, RIGHT - M - 4)
    text(d, (W / 2, 15), title, tsz, True, INK, anchor="ma")

    text(d, (W / 2, 78), "SATURDAY 28 NOVEMBER 2026", 19, True, RED, anchor="ma")
    text(
        d,
        (W / 2, 101),
        "36 stories, one day \u2014 from a school blast in Kunar to a 5.0 quake off Los Angeles.",
        9.6,
        False,
        INK_SOFT,
        anchor="ma",
    )
    hline(d, 118, width=3, fill=INK)
    hline(d, 122, width=1, fill=RULE)


# ================================================================ leads
def illo_kunar(d, x, y, w, h):
    """A shattered classroom: broken windows, dust, scattered backpacks."""
    # outside sky seen through the broken panes
    d.rectangle([x, y, x + w, y + h], fill=(206, 198, 180))
    d.rectangle([x, y, x + w, y + 44], fill=(200, 196, 182))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(158, 143, 121))

    # back wall panel
    d.rectangle([x + 6, y + 4, x + w - 6, y + h - 20], fill=(224, 214, 194))
    for i in range(0, w - 12, 17):
        d.line([(x + 8 + i, y + 5), (x + 8 + i, y + h - 22)], fill=(214, 204, 184))

    # window left: frame + cracked panes
    wx, wy, ww, wh = x + 16, y + 10, 84, 54
    d.rectangle([wx - 3, wy - 3, wx + ww + 3, wy + wh + 3], fill=(120, 110, 94))
    d.rectangle([wx, wy, wx + ww, wy + wh], fill=(180, 208, 220))
    d.rectangle([wx + 2, wy + 2, wx + ww // 2 - 1, wy + wh // 2 - 1], fill=(196, 218, 228))
    d.rectangle([wx + ww // 2 + 1, wy + 2, wx + ww - 2, wy + wh // 2 - 1], fill=(150, 186, 204))
    d.rectangle([wx + 2, wy + wh // 2 + 1, wx + ww // 2 - 1, wy + wh - 2], fill=(168, 198, 214))
    # one pane gone
    d.polygon([(wx + ww // 2 + 2, wy + wh // 2 + 2), (wx + ww - 3, wy + wh // 2 + 6),
               (wx + ww - 8, wy + wh - 4), (wx + ww // 2 + 3, wy + wh - 6)],
              fill=(58, 56, 50))
    # frame bars
    d.rectangle([wx + ww // 2 - 2, wy, wx + ww // 2 + 2, wy + wh], fill=(120, 110, 94))
    d.rectangle([wx, wy + wh // 2 - 2, wx + ww, wy + wh // 2 + 2], fill=(120, 110, 94))
    # cracks
    d.line([(wx + 6, wy + 8), (wx + 22, wy + 18), (wx + 14, wy + 30), (wx + 26, wy + 40)],
           fill=(246, 248, 250), width=1)
    d.line([(wx + 40, wy + 4), (wx + 36, wy + 16), (wx + 48, wy + 22)],
           fill=(246, 248, 250), width=1)
    d.line([(wx + ww - 12, wy + 34), (wx + ww - 22, wy + 42), (wx + ww - 10, wy + 48)],
           fill=(246, 248, 250), width=1)

    # window right, more wrecked, shutter hanging
    vx, vy, vw, vh = x + 214, y + 8, 96, 58
    d.rectangle([vx - 3, vy - 3, vx + vw + 3, vy + vh + 3], fill=(120, 110, 94))
    d.rectangle([vx, vy, vx + vw, vy + vh], fill=(148, 178, 196))
    d.rectangle([vx + 4, vy + 4, vx + vw - 40, vy + vh - 10], fill=(196, 218, 228))
    d.rectangle([vx + vw - 34, vy + 6, vx + vw - 6, vy + vh - 22], fill=(52, 50, 46))
    d.line([(vx + 10, vy + 6), (vx + 28, vy + 24), (vx + 18, vy + 40)],
           fill=(250, 250, 246), width=1)
    d.line([(vx + 44, vy + 30), (vx + 58, vy + 46), (vx + 74, vy + 34)],
           fill=(250, 250, 246), width=1)
    # hanging shutter
    d.polygon([(vx + vw - 12, vy + 2), (vx + vw + 6, vy + 22),
               (vx + vw - 2, vy + 46), (vx + vw - 14, vy + 30)],
              fill=(126, 116, 100))
    d.line([(vx + vw - 10, vy + 6), (vx + vw + 2, vy + 30)], fill=(96, 88, 74))

    # collapsed ceiling beam across the top right
    d.polygon([(x + 150, y + 2), (x + 268, y + 16), (x + 264, y + 26), (x + 148, y + 11)],
              fill=(122, 96, 66))
    d.polygon([(x + 150, y + 2), (x + 268, y + 16), (x + 267, y + 19), (x + 150, y + 5)],
              fill=(148, 120, 84))

    # chalkboard fragment
    d.polygon([(x + 120, y + 28), (x + 176, y + 24), (x + 178, y + 52), (x + 122, y + 56)],
              fill=(66, 80, 68))
    d.line([(x + 128, y + 36), (x + 152, y + 34)], fill=(216, 216, 200), width=1)
    d.line([(x + 128, y + 42), (x + 160, y + 40)], fill=(216, 216, 200), width=1)

    # dust
    for dx, dy, rx, ry in [(38, 66, 34, 16), (96, 72, 26, 12), (188, 60, 30, 12),
                           (250, 74, 36, 14), (150, 78, 44, 12)]:
        d.ellipse([x + dx - rx, y + dy - ry, x + dx + rx, y + dy + ry],
                  fill=(238, 230, 214))
    d.ellipse([x + 190, y + 56, x + 250, y + 72], fill=(232, 224, 208))

    # broken desks
    d.polygon([(x + 24, y + 74), (x + 92, y + 68), (x + 94, y + 74), (x + 26, y + 80)],
              fill=(150, 118, 78))
    d.line([(x + 34, y + 79), (x + 30, y + h - 6)], fill=(104, 82, 56), width=2)
    d.line([(x + 84, y + 73), (x + 88, y + h - 8)], fill=(104, 82, 56), width=2)
    d.polygon([(x + 104, y + 84), (x + 160, y + 78), (x + 162, y + 83), (x + 106, y + 89)],
              fill=(160, 128, 88))
    d.line([(x + 110, y + 88), (x + 108, y + h - 4)], fill=(110, 86, 58), width=2)

    # backpacks on the floor
    def backpack(bx, by, col, dark):
        d.rounded_rectangle([bx, by, bx + 22, by + 17], radius=3, fill=col)
        d.line([(bx + 5, by + 2), (bx + 5, by + 15)], fill=dark, width=1)
        d.line([(bx + 8, by), (bx + 14, by)], fill=dark, width=2)
        d.rectangle([bx + 15, by + 6, bx + 20, by + 12], fill=dark)

    backpack(x + 190, y + h - 22, (168, 60, 52), (110, 38, 32))
    backpack(x + 220, y + h - 24, (54, 84, 128), (34, 54, 88))
    backpack(x + 160, y + h - 20, (96, 122, 74), (64, 84, 48))

    # papers and rubble
    for px, py in [(60, h - 18), (74, h - 12), (140, h - 14), (248, h - 16)]:
        d.polygon([(x + px, y + py), (x + px + 9, y + py - 3),
                   (x + px + 12, y + py + 2), (x + px + 3, y + py + 4)],
                  fill=(246, 242, 230))
    d.ellipse([x + 44, y + h - 12, x + 58, y + h - 4], fill=(176, 162, 140))
    d.ellipse([x + 262, y + h - 14, x + 274, y + h - 6], fill=(176, 162, 140))


def illo_wedding(d, x, y, w, h):
    """A wedding hall in ruins: blown-out walls, fallen beams, white chairs."""
    # dusk sky behind the wreck
    d.rectangle([x, y, x + w, y + h], fill=(205, 203, 193))
    d.rectangle([x, y, x + w, y + 24], fill=(134, 144, 150))
    for cx, cw in [(44, 30), (150, 40), (256, 26)]:
        d.polygon([(x + cx, y + 22), (x + cx + cw, y + 18),
                   (x + cx + cw - 6, y + 2), (x + cx + 4, y + 4)],
                  fill=(116, 124, 124))

    # back wall with a jagged broken top edge
    d.rectangle([x + 6, y + 20, x + w - 6, y + 58], fill=(219, 208, 188))
    for px, pw2, ph in [(10, 26, 12), (54, 22, 19), (110, 30, 8),
                        (168, 26, 17), (222, 30, 10), (276, 26, 21)]:
        d.polygon([(x + px, y + 20), (x + px + pw2, y + 20),
                   (x + px + pw2 - 6, y + 20 + ph), (x + px + 8, y + 20 + ph - 4)],
                  fill=(134, 144, 150))

    # blown-out window and doorway
    d.polygon([(x + 34, y + 26), (x + 72, y + 26), (x + 72, y + 50),
               (x + 34, y + 46)], fill=(104, 116, 122))
    d.line([(x + 40, y + 28), (x + 52, y + 38), (x + 46, y + 48)],
           fill=(212, 208, 196), width=1)
    d.polygon([(x + 232, y + 24), (x + 266, y + 26), (x + 262, y + 52),
               (x + 236, y + 50)], fill=(96, 108, 114))
    # broken lintel above the doorway
    d.polygon([(x + 226, y + 18), (x + 272, y + 21), (x + 270, y + 27),
               (x + 224, y + 24)], fill=(204, 190, 164))

    # fallen roof beams
    d.polygon([(x + 8, y + 30), (x + 248, y + 52), (x + 246, y + 60), (x + 6, y + 38)],
              fill=(126, 98, 66))
    d.polygon([(x + 8, y + 30), (x + 248, y + 52), (x + 247, y + 55), (x + 8, y + 33)],
              fill=(152, 122, 84))
    d.polygon([(x + 186, y + 58), (x + 240, y + 24), (x + 244, y + 30), (x + 192, y + 64)],
              fill=(112, 86, 58))

    # torn bunting strung across the wreck
    d.line([(x + 26, y + 18), (x + 108, y + 28), (x + 158, y + 40)],
           fill=(230, 222, 204), width=1)
    for bx, by, col in [(48, 22, (186, 74, 80)), (68, 24, (206, 170, 84)),
                        (88, 27, (96, 130, 150)), (110, 30, (186, 74, 80))]:
        d.polygon([(x + bx, y + by), (x + bx + 9, y + by + 2),
                   (x + bx + 5, y + by + 10)], fill=col)
    # white cloth still hanging from the broken beam
    d.polygon([(x + 98, y + 34), (x + 116, y + 35), (x + 120, y + 56), (x + 102, y + 52)],
              fill=(246, 242, 232))
    d.line([(x + 104, y + 40), (x + 112, y + 50)], fill=(222, 216, 204))

    # rubble bed
    d.polygon([(x + 4, y + h - 6), (x + 26, y + 58), (x + 86, y + 64),
               (x + 150, y + 54), (x + 214, y + 62), (x + 280, y + 52),
               (x + w - 4, y + 62), (x + w - 4, y + h)], fill=(166, 148, 124))
    for rx, ry, rw2 in [(34, 62, 12), (74, 66, 9), (120, 58, 14),
                        (176, 64, 10), (232, 57, 12), (286, 64, 8)]:
        d.ellipse([x + rx, y + ry, x + rx + rw2, y + ry + 6], fill=(160, 144, 122))
    d.polygon([(x + 4, y + h - 6), (x + 20, y + 70), (x + 60, y + 74),
               (x + 120, y + 68), (x + 200, y + 74), (x + w - 4, y + 68),
               (x + w - 4, y + h)], fill=(186, 170, 146))

    # scattered white chairs
    def chair(cx, cy, tilt, scale=1.0):
        sw = 17 * scale
        dh = 12 * scale
        edge = (118, 108, 94)
        d.polygon([(x + cx, y + cy), (x + cx + sw, y + cy - tilt),
                   (x + cx + sw, y + cy - tilt + dh + 2), (x + cx, y + cy + dh + 2)],
                  fill=WHITE, outline=edge)
        d.polygon([(x + cx, y + cy), (x + cx + sw, y + cy - tilt),
                   (x + cx + sw + 2, y + cy - tilt + 3), (x + cx + 2, y + cy + 3)],
                  fill=WHITE, outline=edge)
        d.line([(x + cx + 1, y + cy + 2), (x + cx - 2, y + cy + dh + 2)],
               fill=edge)
        d.line([(x + cx + sw, y + cy - tilt + 2),
                (x + cx + sw + 2, y + cy - tilt + dh + 2)], fill=edge)

    chair(24, 82, 2)
    chair(60, 76, -3, 0.9)
    chair(94, 84, 4, 1.05)
    chair(140, 78, -2)
    chair(178, 86, 3, 0.95)
    chair(220, 80, -4, 0.9)
    chair(258, 86, 2, 1.0)

    # a toppled table and a fallen bouquet
    d.polygon([(x + 150, y + 66), (x + 190, y + 58), (x + 194, y + 62),
               (x + 154, y + 70)], fill=(238, 234, 222))
    for fx, fy in [(158, 56), (164, 53), (170, 57), (176, 54), (182, 56)]:
        d.ellipse([x + fx, y + fy, x + fx + 5, y + fy + 5], fill=(198, 118, 132))
    d.ellipse([x + 170, y + 53, x + 176, y + 59], fill=(242, 238, 228))

    # dust along the ground
    for dx, rx in [(40, 26), (120, 34), (210, 28), (292, 20)]:
        d.ellipse([x + dx - rx, y + h - 20, x + dx + rx, y + h - 4],
                  fill=(224, 216, 202))


def illo_quake(d, x, y, w, h):
    """Cracked high-rise windows over a shaking beach pier."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 224, 230))
    for i in range(4):
        d.rectangle([x, y + i * 8, x + w, y + i * 8 + 8],
                    fill=(214 + i * 2, 224 + i * 2, 232 + i))

    # sun
    d.ellipse([x + 150, y + 8, x + 178, y + 36], fill=(240, 224, 186))
    # birds
    for bx, by in [(112, 22), (124, 18), (136, 26)]:
        d.arc([x + bx, y + by - 4, x + bx + 8, y + by + 4], 200, 340, fill=(92, 104, 112))

    # sea
    d.rectangle([x, y + 62, x + w, y + h], fill=(122, 160, 180))
    d.rectangle([x, y + 62, x + w, y + 66], fill=(150, 184, 200))
    for i, wy in enumerate(range(70, h - 4, 9)):
        off = 6 if i % 2 else 0
        d.line([(x, y + wy), (x + w, y + wy - 2)], fill=(104, 142, 164))
        for wx in range(6 + off, w, 44):
            d.arc([x + wx, y + wy - 4, x + wx + 16, y + wy + 4], 190, 350,
                  fill=(164, 196, 210))

    # pier deck receding to the left
    d.polygon([(x + 6, y + 76), (x + 196, y + 66), (x + 206, y + 74),
               (x + 10, y + 86)], fill=(150, 126, 98))
    d.polygon([(x + 6, y + 76), (x + 196, y + 66), (x + 196, y + 69),
               (x + 6, y + 79)], fill=(178, 154, 122))
    # railing
    d.line([(x + 12, y + 64), (x + 190, y + 54)], fill=(96, 88, 78), width=2)
    for px in range(16, 190, 22):
        d.line([(x + px, y + 64 - (px - 16) // 20), (x + px, y + 72 - (px - 16) // 20)],
               fill=(96, 88, 78), width=1)
    # pilings, some tilted
    for i, px in enumerate(range(20, 200, 30)):
        lean = 4 if i % 3 == 0 else (-3 if i % 3 == 1 else 1)
        d.polygon([(x + px, y + 80), (x + px + 7, y + 80),
                   (x + px + 7 + lean, y + h), (x + px + lean, y + h)],
                  fill=(120, 100, 78))

    # lifeguard hut on the deck
    hx, hy = x + 150, y + 46
    d.rectangle([hx, hy, hx + 30, hy + 18], fill=(232, 226, 210))
    d.polygon([(hx - 3, hy), (hx + 33, hy), (hx + 26, hy - 8), (hx + 4, hy - 8)],
              fill=(178, 72, 60))
    d.rectangle([hx + 6, hy + 5, hx + 14, hy + 13], fill=(120, 150, 168))
    d.line([(hx + 2, hy + 18), (hx + 2, hy + 26)], fill=(110, 94, 76))
    d.line([(hx + 28, hy + 18), (hx + 28, hy + 26)], fill=(110, 94, 76))

    # high-rise on the right: window grid with cracks
    bx, by = x + 214, y - 4
    d.rectangle([bx, by, bx + w - 2, y + 74], fill=(178, 174, 162))
    d.polygon([(bx, by), (bx + 24, by), (bx + 24, y + 74), (bx, y + 74)],
              fill=(196, 192, 180))
    cols, rows = 4, 3
    ww, wh, gapx, gapy = 20, 16, 5, 6
    for r in range(rows):
        for c in range(cols):
            wx0 = bx + 10 + c * (ww + gapx)
            wy0 = by + 10 + r * (wh + gapy)
            pane = (138, 166, 182)
            if (r, c) in [(0, 2), (2, 1)]:
                pane = (48, 52, 54)
            d.rectangle([wx0, wy0, wx0 + ww, wy0 + wh], fill=pane)
            d.rectangle([wx0, wy0, wx0 + ww, wy0 + wh], outline=(214, 210, 198))
            if (r, c) in [(1, 1), (0, 1), (2, 2)]:
                d.line([(wx0 + 3, wy0 + 2), (wx0 + 10, wy0 + 8), (wx0 + 6, wy0 + 14)],
                       fill=(242, 248, 250), width=1)
                d.line([(wx0 + 10, wy0 + 8), (wx0 + 17, wy0 + 5)],
                       fill=(242, 248, 250), width=1)
            if (r, c) == (2, 3):
                d.line([(wx0 + 4, wy0 + 3), (wx0 + 14, wy0 + 11)],
                       fill=(240, 240, 232), width=1)
    # big crack running down the facade
    d.line([(bx + 4, by + 4), (bx + 18, by + 26), (bx + 10, by + 40),
            (bx + 26, by + 54), (bx + 20, y + 72)],
           fill=(96, 92, 84), width=2)
    d.line([(bx + 6, by + 6), (bx + 20, by + 28), (bx + 12, by + 42)],
           fill=(232, 228, 218), width=1)

    # fallen glass shards on the deck
    for sx, sy in [(70, 82), (86, 86), (104, 80)]:
        d.polygon([(x + sx, y + sy), (x + sx + 6, y + sy - 2),
                   (x + sx + 4, y + sy + 4)], fill=(216, 232, 238))


# ================================================================ pictograms
def _pict_base(d, x, y, s, tint):
    d.rounded_rectangle([x, y, x + s, y + s], radius=4, fill=tint,
                        outline=(196, 188, 174))


def p_parade(d, x, y, s):
    _pict_base(d, x, y, s, (236, 230, 218))
    cx = x + s * 0.52
    d.ellipse([cx - 11, y + 7, cx + 7, y + 25], fill=(178, 62, 54))
    d.line([(cx, y + 25), (cx - 2, y + 34)], fill=(90, 82, 70), width=1)
    d.polygon([(cx - 11, y + 14), (cx - 7, y + 22), (cx - 14, y + 22)],
              fill=(240, 232, 214))
    for bx, by, bc in [(x + 8, y + 30, (198, 160, 60)), (x + 34, y + 26, (60, 92, 130)),
                       (x + 28, y + 34, (104, 128, 74))]:
        d.rectangle([bx, by, bx + 4, by + 4], fill=bc)
    d.line([(x + 6, y + 40), (x + 38, y + 40)], fill=(120, 112, 100))


def p_vote(d, x, y, s):
    _pict_base(d, x, y, s, (232, 229, 216))
    d.polygon([(x + 9, y + 18), (x + 31, y + 18), (x + 34, y + 38), (x + 6, y + 38)],
              fill=(120, 116, 104))
    d.rectangle([x + 6, y + 36, x + 34, y + 39], fill=(92, 88, 78))
    d.polygon([(x + 13, y + 10), (x + 27, y + 10), (x + 27, y + 20), (x + 13, y + 20)],
              fill=WHITE)
    d.rectangle([x + 17, y + 7, x + 23, y + 11], fill=(46, 72, 106))
    d.line([(x + 11, y + 26), (x + 17, y + 32), (x + 27, y + 20)],
           fill=(226, 220, 202), width=2)


def p_nuclear(d, x, y, s):
    _pict_base(d, x, y, s, (232, 229, 216))
    cx, cy = x + s / 2, y + s / 2 - 2
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(176, 52, 44))
    for k in range(3):
        a0 = -90 + k * 120
        d.pieslice([cx - 16, cy - 16, cx + 16, cy + 16], a0 - 30, a0 + 30,
                   fill=(232, 229, 216))
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(176, 52, 44))
    # ballot box below
    d.rectangle([x + 4, y + 33, x + 14, y + 40], fill=(120, 116, 104))
    d.line([(x + 4, y + 34), (x + 9, y + 39)], fill=WHITE, width=1)


def p_rotate(d, x, y, s):
    _pict_base(d, x, y, s, (236, 230, 218))
    d.arc([x + 10, y + 12, x + 34, y + 36], 40, 330, fill=(120, 92, 44), width=3)
    d.polygon([(x + 32, y + 10), (x + 38, y + 18), (x + 28, y + 18)],
              fill=(120, 92, 44))
    d.ellipse([x + 12, y + 16, x + 19, y + 23], fill=(46, 72, 106))
    d.ellipse([x + 26, y + 26, x + 33, y + 33], fill=(156, 60, 50))


def p_strike(d, x, y, s):
    _pict_base(d, x, y, s, (236, 230, 218))
    d.polygon([(x + 8, y + 34), (x + 30, y + 8), (x + 33, y + 12), (x + 12, y + 36)],
              fill=(96, 92, 84))
    d.polygon([(x + 24, y + 8), (x + 34, y + 4), (x + 30, y + 14)], fill=(178, 62, 54))
    for bx in range(8, 36, 9):
        d.rectangle([x + bx, y + 36, x + bx + 6, y + 41], fill=(120, 116, 104))
    d.polygon([(x + 12, y + 26), (x + 20, y + 18), (x + 26, y + 28), (x + 18, y + 32)],
              fill=(208, 152, 52))


def p_drone(d, x, y, s):
    _pict_base(d, x, y, s, (232, 229, 216))
    cx, cy = x + s / 2, y + s / 2
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], outline=(156, 30, 24), width=1)
    d.line([(cx - 20, cy), (cx + 20, cy)], fill=(156, 30, 24), width=1)
    d.line([(cx, cy - 20), (cx, cy + 20)], fill=(156, 30, 24), width=1)
    d.rectangle([cx - 5, cy - 3, cx + 5, cy + 3], fill=(60, 62, 60))
    d.line([(cx - 11, cy - 6), (cx + 11, cy + 6)], fill=(60, 62, 60), width=1)
    d.line([(cx - 11, cy + 6), (cx + 11, cy - 6)], fill=(60, 62, 60), width=1)
    d.ellipse([cx - 13, cy - 8, cx - 8, cy - 3], fill=(60, 62, 60))
    d.ellipse([cx + 8, cy + 3, cx + 13, cy + 8], fill=(60, 62, 60))


def p_tanker(d, x, y, s):
    _pict_base(d, x, y, s, (230, 230, 218))
    d.polygon([(x + 6, y + 24), (x + 36, y + 24), (x + 32, y + 33), (x + 10, y + 33)],
              fill=(70, 84, 96))
    d.rectangle([x + 26, y + 16, x + 32, y + 24], fill=(70, 84, 96))
    for wx in range(9, 31, 6):
        d.rectangle([x + wx, y + 26, x + wx + 4, y + 30], fill=(198, 194, 182))
    d.line([(x + 6, y + 36), (x + 38, y + 36)], fill=(110, 140, 158), width=2)
    d.polygon([(x + 22, y + 6), (x + 30, y + 14), (x + 26, y + 22),
               (x + 18, y + 22), (x + 14, y + 14)], fill=(156, 110, 44))
    d.line([(x + 22, y + 10), (x + 22, y + 18)], fill=(240, 234, 218), width=1)


def p_medic(d, x, y, s):
    _pict_base(d, x, y, s, (236, 230, 218))
    d.rectangle([x + 8, y + 16, x + 34, y + 34], fill=(240, 236, 226))
    d.rectangle([x + 8, y + 16, x + 34, y + 20], fill=(176, 52, 44))
    d.rectangle([x + 18, y + 22, x + 26, y + 32], fill=(176, 52, 44))
    d.rectangle([x + 14, y + 26, x + 30, y + 30], fill=(176, 52, 44))
    d.line([(x + 12, y + 34), (x + 12, y + 40)], fill=(120, 112, 100), width=1)


def p_heli(d, x, y, s):
    _pict_base(d, x, y, s, (230, 232, 224))
    d.line([(x + 6, y + 14), (x + 38, y + 14)], fill=(70, 76, 74), width=2)
    d.line([(x + 22, y + 14), (x + 22, y + 18)], fill=(70, 76, 74), width=2)
    d.ellipse([x + 12, y + 17, x + 30, y + 30], fill=(88, 100, 104))
    d.polygon([(x + 29, y + 19), (x + 40, y + 22), (x + 40, y + 25), (x + 29, y + 27)],
              fill=(88, 100, 104))
    d.line([(x + 14, y + 31), (x + 12, y + 38)], fill=(80, 86, 82), width=2)
    d.line([(x + 28, y + 30), (x + 30, y + 38)], fill=(80, 86, 82), width=2)
    d.line([(x + 20, y + 20), (x + 24, y + 20)], fill=(196, 208, 212), width=1)
    for hy in (26, 30):
        d.line([(x + 4, y + hy), (x + 12, y + hy)], fill=(120, 150, 168), width=1)


def p_flood(d, x, y, s):
    _pict_base(d, x, y, s, (226, 232, 232))
    for i, wy in enumerate((24, 30, 36)):
        d.arc([x + 3, y + wy, x + 15, y + wy + 8], 180, 360, fill=(84, 130, 152), width=2)
        d.arc([x + 14, y + wy, x + 26, y + wy + 8], 180, 360, fill=(84, 130, 152), width=2)
        d.arc([x + 25, y + wy, x + 37, y + wy + 8], 180, 360, fill=(84, 130, 152), width=2)
    d.polygon([(x + 14, y + 22), (x + 24, y + 14), (x + 34, y + 22)], fill=(150, 90, 60))
    d.rectangle([x + 16, y + 22, x + 32, y + 29], fill=(170, 106, 70))
    d.rectangle([x + 21, y + 24, x + 26, y + 29], fill=(90, 70, 56))


def p_prison(d, x, y, s):
    _pict_base(d, x, y, s, (232, 229, 216))
    d.rectangle([x + 8, y + 12, x + 34, y + 40], fill=(96, 100, 100))
    for bx in range(11, 34, 5):
        d.line([(x + bx, y + 40), (x + bx, y + 12)], fill=(198, 194, 182), width=2)
    d.line([(x + 8, y + 20), (x + 34, y + 20)], fill=(198, 194, 182), width=2)
    # small cross above
    d.line([(x + 21, y + 4), (x + 21, y + 10)], fill=(156, 30, 24), width=2)
    d.line([(x + 18, y + 7), (x + 24, y + 7)], fill=(156, 30, 24), width=2)


def p_cart(d, x, y, s):
    _pict_base(d, x, y, s, (236, 230, 216))
    d.line([(x + 7, y + 12), (x + 13, y + 12), (x + 18, y + 28), (x + 34, y + 28)],
           fill=(90, 92, 88), width=2)
    d.line([(x + 12, y + 16), (x + 33, y + 16)], fill=(90, 92, 88), width=1)
    for bx in (15, 22, 29):
        d.line([(x + bx, y + 16), (x + bx, y + 27)], fill=(90, 92, 88), width=1)
    d.ellipse([x + 16, y + 31, x + 21, y + 36], fill=(90, 92, 88))
    d.ellipse([x + 27, y + 31, x + 32, y + 36], fill=(90, 92, 88))
    d.polygon([(x + 28, y + 6), (x + 36, y + 6), (x + 31, y + 14), (x + 36, y + 14),
               (x + 26, y + 24), (x + 27, y + 15), (x + 22, y + 15)],
              fill=(46, 96, 62))


PICTO = {
    "parade": p_parade,
    "vote": p_vote,
    "nuclear": p_nuclear,
    "rotate": p_rotate,
    "strike": p_strike,
    "drone": p_drone,
    "tanker": p_tanker,
    "medic": p_medic,
    "heli": p_heli,
    "flood": p_flood,
    "prison": p_prison,
    "cart": p_cart,
}


# ================================================================ sections
def draw_leads(img, d):
    gap = 10
    pw = (RIGHT - M - gap * 2) / 3.0
    top, bottom = 126, 314
    draw = [illo_kunar, illo_wedding, illo_quake]
    for i, (kicker, head, summary, stats, region) in enumerate(LEADS):
        px = M + i * (pw + gap)
        col = REGION_COLOUR[region]
        box(d, px, top, px + pw, bottom, outline=RULE_SOFT, width=1, fill=PAPER)
        d.rectangle([px, top, px + pw, top + 3], fill=col)

        # number chip + kicker
        d.rectangle([px + 7, top + 9, px + 18, top + 20], fill=col)
        text(d, (px + 12.5, top + 9.6), str(i + 1), 7.2, True, WHITE, anchor="ma")
        text(d, (px + 23, top + 10.5), kicker[3:], 7.4, True, INK_SOFT)

        # illustration: drawn on its own tile so nothing can spill out
        ix0, iy0 = int(px + 6), top + 24
        iw, ih = int(pw - 12), 90
        tile = Image.new("RGB", (iw, ih), (226, 220, 206))
        draw[i](ImageDraw.Draw(tile), 0, 0, iw, ih)
        img.paste(tile, (ix0, iy0))
        d.rectangle([ix0, iy0, ix0 + iw - 1, iy0 + ih - 1], outline=(150, 142, 128))

        hsz = fit(head, 16.5, True, pw - 14)
        text(d, (px + 7, 243), head, hsz, True, INK)
        para(d, px + 7, 265, summary, 8.5, False, INK_SOFT, pw - 14, 3, 9.6)
        text(d, (px + 7, 297), stats, 8.0, True, RED)
        if i:
            vline(d, px - gap // 2 - 1, top + 6, bottom - 6, fill=RULE_SOFT)


def draw_grid(d):
    gap = 4
    top, bottom = 318, 630
    cols, rows = 4, 3
    cw = (RIGHT - M - gap * (cols - 1)) / cols
    ch = (bottom - top - gap * (rows - 1)) / rows
    for idx, (head, line, region, key) in enumerate(GRID):
        c, r = idx % cols, idx // cols
        x = M + c * (cw + gap)
        y = top + r * (ch + gap)
        col = REGION_COLOUR[region]
        box(d, x, y, x + cw, y + ch, outline=RULE_SOFT, width=1, fill=PAPER)
        d.rectangle([x, y, x + cw, y + 3], fill=col)

        ps = 46
        PICTO[key](d, x + 7, y + 12, ps)

        tx = x + 7 + ps + 9
        twidth = cw - (tx - x) - 8
        hsz = 10.2
        hlines = wrap(head, hsz, True, twidth)
        if len(hlines) > 3:
            hsz = 9.0
            hlines = wrap(head, hsz, True, twidth)
        hlines = hlines[:3]
        hy = y + 8
        for ii, ln in enumerate(hlines):
            text(d, (tx, hy + ii * 12.2), ln, hsz, True, INK)
        by = hy + len(hlines) * 12.2 + 1
        para(d, tx, by, line, 8.0, False, INK_SOFT, twidth, 3, 9.1)

        d.line([(x + 6, y + ch - 15), (x + cw - 6, y + ch - 15)], fill=RULE_SOFT)
        text(d, (x + 6, y + ch - 11), "%02d" % (idx + 4), 6.0, True, (182, 174, 160))
        text(d, (x + cw - 6, y + ch - 11), region.upper(), 5.8, True, col, anchor="ra")


def draw_also(d):
    x0, y0, x1, y1 = M, 634, 656, 790
    text(d, (x0, y0), "ALSO TODAY \u2014 21 MORE STORIES", 9.4, True, RED)
    d.line([(x0, y0 + 12), (x0 + 208, y0 + 12)], fill=RED, width=1)

    split = 330
    vline(d, split - 6, y0 + 16, y1 - 2, fill=RULE_SOFT)
    colw = (split - 6 - x0 - 6)
    per_col = 11
    for i, (tag, body) in enumerate(ALSO):
        c = i // per_col
        r = i % per_col
        x = x0 if c == 0 else split + 4
        y = y0 + 17 + r * 11.8
        num = "%d" % (16 + i)
        text(d, (x, y), num, 6.6, True, (176, 168, 154))
        tx = x + 16
        tag_s = tag + " "
        maxw = colw - 16 if c == 0 else (x1 - tx)
        size = 8.0
        tag_w = tw(tag_s, size, True)
        total = tag_w + tw(body, size, False)
        if total > maxw:
            size = max(6.6, size * maxw / total)
            tag_w = tw(tag_s, size, True)
            total = tag_w + tw(body, size, False)
        body_draw = body
        while body_draw and total > maxw:
            body_draw = body_draw[:-1]
            total = tag_w + tw(body_draw + "\u2026", size, False)
        if body_draw != body:
            body_draw += "\u2026"
        text(d, (tx, y), tag_s, size, True, INK)
        text(d, (tx + tag_w, y), body_draw, size, False, INK_SOFT)


def draw_map(d):
    x0, y0, x1, y1 = 662, 634, RIGHT, 790
    text(d, (x0, y0), "WHERE IT HAPPENED", 8.6, True, INK)
    # legend
    d.ellipse([x1 - 96, y0 + 2, x1 - 90, y0 + 8], fill=RED, outline=WHITE)
    text(d, (x1 - 86, y0), "lead", 6.2, False, MUTED)
    d.ellipse([x1 - 60, y0 + 3, x1 - 55, y0 + 8], fill=(70, 84, 96))
    text(d, (x1 - 51, y0), "grid / also", 6.2, False, MUTED)

    mx0, my0, mx1, my1 = x0, y0 + 12, x1, y1
    box(d, mx0, my0, mx1, my1, outline=RULE_SOFT, width=1, fill=(238, 242, 242))
    mw, mh = mx1 - mx0 - 2, my1 - my0 - 2
    px0, py0 = mx0 + 1, my0 + 1

    def proj(lon, lat):
        x = px0 + (lon + 180.0) / 360.0 * mw
        y = py0 + (74.0 - lat) / 132.0 * mh
        return x, y

    # graticule
    for lon in range(-120, 181, 60):
        gx, _ = proj(lon, 0)
        d.line([(gx, py0 + 2), (gx, py1 := my1 - 2)], fill=(224, 230, 230))
    for lat in (-20, 20, 50):
        _, gy = proj(0, lat)
        d.line([(px0 + 2, gy), (mx1 - 2, gy)], fill=(224, 230, 230))

    for poly in CONTINENTS:
        d.polygon([proj(lo, la) for lo, la in poly], fill=(198, 197, 180),
                  outline=(150, 148, 132))
    d.line([(x0, y0 + 11), (x0 + 96, y0 + 11)], fill=INK, width=1)

    for lon, lat, lead in PINS:
        x, y = proj(lon, lat)
        if lead:
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=RED, outline=WHITE)
        else:
            d.ellipse([x - 2.4, y - 2.4, x + 2.4, y + 2.4], fill=(70, 84, 96),
                      outline=(238, 242, 242))
    text(d, (x1, y1 - 9), "schematic; pins are approximate", 5.4, False, MUTED, anchor="ra")


def draw_region_bar(d):
    y0, y1 = 794, 810
    total = 36
    parts = [("Americas", 12), ("Europe", 8), ("Asia-Pacific", 8),
             ("Middle East", 6), ("Africa", 2)]
    x = M
    span = RIGHT - M
    for name, count in parts:
        wseg = span * count / total
        col = REGION_COLOUR[name]
        d.rectangle([x, y0, x + wseg - 1, y1], fill=col)
        label = f"{name} {count}"
        fit_text(d, (x + wseg / 2, y0 + 4), label, 7.6, True, WHITE,
                 wseg - 8, anchor="ma")
        x += wseg


def draw_kpis(d):
    y0, y1 = 814, 868
    gap = 4
    n = len(KPIS)
    bw = (RIGHT - M - gap * (n - 1)) / n
    for i, (num, label) in enumerate(KPIS):
        x = M + i * (bw + gap)
        box(d, x, y0, x + bw, y1, outline=RULE_SOFT, width=1, fill=PAPER_ALT)
        d.rectangle([x, y0, x + bw, y0 + 2], fill=RED)
        nsz = fit(num, 19, True, bw - 10)
        text(d, (x + 6, y0 + 6), num, nsz, True, INK)
        para(d, x + 6, y0 + 30, label, 6.7, False, INK_SOFT, bw - 12, 3, 7.4)


def draw_date_check(d):
    x0, y0, x1, y1 = M, 872, 600, 936
    box(d, x0, y0, x1, y1, outline=RULE_SOFT, width=1, fill=PAPER_ALT)
    text(d, (x0 + 6, y0 + 3), "DATE CHECK \u2014 REPORTED ON ANOTHER DAY, NOT IN THE 36",
         7.3, True, RED)
    colw = (x1 - x0 - 18) / 2
    for i, (tag, body) in enumerate(DATE_CHECK):
        c, r = i % 2, i // 2
        x = x0 + 6 + c * (colw + 6)
        y = y0 + 17 + r * 9.2
        text(d, (x, y), "\u00b7", 6.6, True, (166, 158, 144))
        s = tag + " "
        tw_tag = tw(s, 6.4, True)
        maxw = colw - 8
        size = 6.4
        total = tw(s, size, True) + tw(body, size, False)
        if total > maxw:
            size = max(5.4, size * maxw / total)
            tw_tag = tw(s, size, True)
        text(d, (x + 5, y), s, size, True, INK)
        text(d, (x + 5 + tw_tag, y), body, size, False, INK_SOFT)


def draw_timeline(d):
    x0, y0, x1, y1 = 608, 872, RIGHT, 936
    box(d, x0, y0, x1, y1, outline=RULE_SOFT, width=1, fill=PAPER)
    text(d, (x0 + 6, y0 + 4), "THE DAY IN UTC", 7.6, True, INK)
    text(d, (x1 - 6, y0 + 4), "00:00 → 23:59 UTC", 5.8, False, MUTED, anchor="ra")
    ax0, ax1 = x0 + 16, x1 - 16
    ay = y0 + 30
    d.line([(ax0, ay), (ax1, ay)], fill=(164, 156, 142), width=1)
    for hh in (0, 6, 12, 18, 24):
        gx = ax0 + (ax1 - ax0) * (hh / 24.0)
        d.line([(gx, ay - 3), (gx, ay + 3)], fill=(196, 188, 174))
    for i, (hour, label, what) in enumerate(TIMELINE):
        x = ax0 + (ax1 - ax0) * (hour / 24.0)
        d.line([(x, ay - 5), (x, ay + 5)], fill=INK, width=1)
        d.ellipse([x - 2.4, ay - 2.4, x + 2.4, ay + 2.4], fill=RED)
        lx = min(max(x, x0 + 42), x1 - 42)
        up = i % 2 == 0
        if up:
            text(d, (lx, ay - 22), label, 6.2, True, RED, anchor="ma")
            text(d, (lx, ay - 14), what, 6.4, False, INK_SOFT, anchor="ma")
        else:
            text(d, (lx, ay + 9), label, 6.2, True, RED, anchor="ma")
            text(d, (lx, ay + 17), what, 6.4, False, INK_SOFT, anchor="ma")


def draw_footer(d):
    y = 940
    text(d, (M, y),
         "CERTAINTY: Russia's 1,246 claim is unverified; Iran's drone-downing claim is unverified and CENTCOM is silent.",
         7.0, False, INK_SOFT)
    text(d, (RIGHT, y), "regional split: Americas 12 \u00b7 Europe 8 \u00b7 Asia-Pacific 8 \u00b7 Middle East 6 \u00b7 Africa 2",
         6.2, False, MUTED, anchor="ra")

    y2 = 952
    hline(d, y2 - 5, fill=RULE)
    text(d, (M, y2),
         "SOURCES: AP \u00b7 Reuters \u00b7 BBC \u00b7 Al Jazeera \u00b7 NPR \u00b7 CNN \u00b7 The Guardian \u00b7 ABC Australia \u00b7 El Pa\u00eds \u00b7 Focus Taiwan \u00b7 USGS \u00b7 Adobe Analytics",
         6.6, False, MUTED)

    hline(d, 970, fill=INK, width=2)
    text(d, (W / 2, 976), "36 stories, one day \u2014 Saturday 28 November 2026.",
         9.0, True, INK, anchor="ma")


# ================================================================ main
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # faint newsprint texture: a fixed lattice of pale dots
    for gy in range(4, H, 7):
        for gx in range(4, W, 7):
            if (gx * 7 + gy * 13) % 97 == 0:
                d.point((gx, gy), fill=(238, 234, 224))

    draw_masthead(d)
    draw_leads(img, d)
    draw_grid(d)
    draw_also(d)
    draw_map(d)
    draw_region_bar(d)
    draw_kpis(d)
    draw_date_check(d)
    draw_timeline(d)
    draw_footer(d)

    d.rectangle([0, 0, W - 1, H - 1], outline=(120, 112, 100))
    img.save(OUT_PATH, format="PNG", optimize=True)
    print("wrote", OUT_PATH, os.path.getsize(OUT_PATH), "bytes")


if __name__ == "__main__":
    main()
