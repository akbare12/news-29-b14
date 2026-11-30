#!/usr/bin/env python3
"""NEWS-29 b14: vertical timeline rail. Renders entry.png 1024x1024, deterministic."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
NAVY = (16, 36, 62)
NAVY2 = (24, 58, 96)
INK = (26, 30, 36)
CREAM = (247, 243, 234)
PAPER = (255, 255, 255)
MUTED = (96, 101, 110)
RED = (192, 57, 43)
TEAL = (30, 122, 76)
AMBER = (176, 120, 20)
LINE = (214, 205, 190)
RAILBG = (231, 236, 243)
RAILINE = (24, 58, 96)
SKY = (178, 210, 232)
SEA = (64, 130, 168)
GOLD = (201, 162, 39)
BADGE = {"OFFICIAL": NAVY, "CONFIRMED": TEAL, "REPORTED": AMBER, "CLAIM": RED}


def _font(name, size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/%s" % name,
        "/usr/share/fonts/dejavu/%s" % name,
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


def F(size, bold=False, serif=False, italic=False):
    if serif:
        return _font("DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf", size)
    if italic:
        return _font("DejaVuSans-Oblique.ttf", size)
    return _font("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)


def wrap(text, font, maxw, d):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def txt(d, x, y, s, font, fill=INK, anchor="la"):
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)


def rrect(d, box, rad, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)


def badge_chip(d, x, y, label, h=14):
    f = F(8, bold=True)
    w = int(d.textlength(label, font=f)) + 10
    d.rounded_rectangle([x, y, x + w, y + h], radius=3,
                        fill=BADGE.get(label, NAVY))
    d.text((x + 5, y + 3), label, font=f, fill=(255, 255, 255))
    return w


def num_disc(d, x, y, n, r=9):
    d.ellipse([x - r, y - r, x + r, y + r], fill=NAVY)
    f = F(10, bold=True)
    d.text((x, y), str(n), font=f, fill=(255, 255, 255), anchor="mm")


def scene(d, n, x0, y0, x1, y1):
    """Mini drawn scene for card n inside box (x0,y0,x1,y1)."""
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if n == 1:  # parliament + seat semicircle
        d.rectangle([x0, y0, x1, y1], fill=SKY)
        d.rectangle([x0, y1 - 12, x1, y1], fill=(120, 140, 110))
        # seat semicircle
        import math
        cols = [(38, 90, 180), (38, 90, 180), (46, 160, 90), (200, 60, 60),
                (38, 90, 180), (200, 60, 60), (38, 90, 180), (200, 60, 60)]
        for i, c in enumerate(cols):
            a = math.pi * (1.0 - i / 7.0)
            px = cx + int(36 * math.cos(a)) - 4
            py = y0 + 56 - int(30 * math.sin(a)) - 4
            d.ellipse([px, py, px + 9, py + 9], fill=c)
        d.text((cx, y0 + 62), "186", font=F(14, bold=True), fill=NAVY,
               anchor="ma")
        # parliament front
        bx, by = x0 + 8, y1 - 30
        d.rectangle([bx, by, bx + w - 16, y1 - 12], fill=(232, 224, 205))
        d.polygon([(bx - 4, by), (bx + (w - 16) // 2, by - 12),
                   (bx + w - 12, by)], fill=(200, 60, 60))
        for i in range(7):
            px = bx + 8 + i * 24
            d.rectangle([px, by + 6, px + 7, y1 - 12], fill=(255, 255, 255))
    elif n == 2:  # Hormuz strait, 3 tankers, mines
        d.rectangle([x0, y0, x1, y1], fill=(150, 195, 220))
        d.rectangle([x0, y0 + h - 18, x1, y1], fill=SEA)
        d.polygon([(x0, y0 + 16), (x0 + 40, y0 + 2), (x0 + 90, y0 + 18),
                   (x0, y0 + 18)], fill=(150, 140, 100))
        d.polygon([(x1 - 90, y0 + 18), (x1 - 40, y0 + 4), (x1, y0 + 16),
                   (x1, y0 + 18)], fill=(150, 140, 100))
        for i, tx in enumerate([x0 + 12, cx - 22, x1 - 52]):
            d.rectangle([tx, y0 + h - 30, tx + 40, y0 + h - 18],
                        fill=(40, 44, 52))
            d.rectangle([tx + 8, y0 + h - 38, tx + 16, y0 + h - 30],
                        fill=(40, 44, 52))
            d.ellipse([tx + 44, y0 + h - 26, tx + 50, y0 + h - 20],
                      fill=(30, 30, 30))
        d.ellipse([cx - 4, y0 + 6, cx + 4, y0 + 14], fill=(255, 210, 60))
    elif n == 3:  # Kyiv skyline + dove
        d.rectangle([x0, y0, x1, y1], fill=(168, 200, 228))
        for i, bh in enumerate([22, 30, 18, 26]):
            bx = x0 + 8 + i * (w // 4)
            d.rectangle([bx, y1 - bh, bx + w // 5, y1], fill=(90, 100, 120))
            d.rectangle([bx + 4, y1 - bh - 6, bx + w // 5 - 4, y1 - bh],
                        fill=(120, 130, 150))
        d.ellipse([cx - 16, y0 + 8, cx + 16, y0 + 24], fill=(255, 255, 255))
        d.polygon([(cx + 12, y0 + 12), (cx + 34, y0 + 4), (cx + 30, y0 + 18)],
                  fill=(255, 255, 255))
        d.ellipse([cx - 22, y0 + 12, cx - 14, y0 + 18], fill=(255, 255, 255))
        d.polygon([(cx - 14, y0 + 14), (cx - 2, y0 + 14), (cx - 10, y0 + 20)],
                  fill=(240, 240, 240))
    elif n == 4:  # Shenzhou capsule + parachute over desert
        d.rectangle([x0, y0, x1, y1], fill=(200, 170, 120))
        d.rectangle([x0, y0, x1, y0 + 14], fill=(120, 150, 190))
        d.polygon([(cx - 26, y0 + 8), (cx, y0 + 2), (cx + 26, y0 + 8),
                   (cx + 18, y0 + 18), (cx - 18, y0 + 18)], fill=(220, 80, 60))
        d.line([cx - 18, y0 + 18, cx - 6, y0 + 26], fill=(60, 60, 60), width=1)
        d.line([cx + 18, y0 + 18, cx + 6, y0 + 26], fill=(60, 60, 60), width=1)
        d.rectangle([cx - 8, y0 + 26, cx + 8, y0 + 38], fill=(220, 220, 220),
                    outline=(60, 60, 60))
        d.rectangle([x0, y1 - 8, x1, y1], fill=(170, 130, 80))
    elif n == 5:  # Swiss ballot box + cross
        d.rectangle([x0, y0, x1, y1], fill=(210, 225, 235))
        d.rectangle([x0 + 8, y0 + 6, x0 + 34, y0 + 32], fill=(200, 40, 40))
        d.rectangle([x0 + 19, y0 + 11, x0 + 23, y0 + 27], fill=(255, 255, 255))
        d.rectangle([x0 + 13, y0 + 17, x0 + 29, y0 + 21], fill=(255, 255, 255))
        d.rectangle([cx + 6, y1 - 22, x1 - 8, y1 - 6], fill=(150, 120, 80))
        d.rectangle([cx + 2, y1 - 30, x1 - 4, y1 - 22], fill=(110, 80, 50))
        d.rectangle([cx + 18, y1 - 38, cx + 34, y1 - 30], fill=(255, 255, 255),
                    outline=(60, 60, 60))
        d.ellipse([x1 - 22, y0 + 6, x1 - 8, y0 + 20], fill=(255, 210, 60))
    elif n == 6:  # Jerusalem dome + wall
        d.rectangle([x0, y0, x1, y1], fill=(225, 200, 150))
        d.ellipse([cx - 18, y0 + 6, cx + 18, y0 + 30], fill=(190, 160, 90))
        d.rectangle([cx - 20, y0 + 24, cx + 20, y1 - 10], fill=(210, 185, 130))
        d.rectangle([x0 + 6, y1 - 12, x1 - 6, y1 - 4], fill=(160, 130, 90))
        d.rectangle([x0 + 10, y1 - 20, x0 + 26, y1 - 12], fill=(190, 160, 110))
        d.rectangle([x1 - 26, y1 - 20, x1 - 10, y1 - 12], fill=(190, 160, 110))
        d.ellipse([x0 + 8, y0 + 6, x0 + 20, y0 + 18], fill=(255, 220, 120))
    elif n == 7:  # Kohlu mountains + truck
        d.rectangle([x0, y0, x1, y1], fill=(190, 205, 220))
        d.polygon([(x0, y1 - 10), (x0 + 40, y0 + 8), (x0 + 80, y1 - 10)],
                  fill=(120, 110, 95))
        d.polygon([(x0 + 50, y1 - 10), (x0 + 100, y0 + 2), (x1, y1 - 10)],
                  fill=(100, 92, 80))
        d.rectangle([x0, y1 - 12, x1, y1], fill=(150, 125, 90))
        d.rectangle([cx - 26, y1 - 24, cx + 16, y1 - 12], fill=(60, 90, 140))
        d.rectangle([cx + 16, y1 - 22, cx + 28, y1 - 12], fill=(80, 110, 160))
        d.ellipse([cx - 20, y1 - 12, cx - 12, y1 - 4], fill=(30, 30, 30))
        d.ellipse([cx + 18, y1 - 12, cx + 26, y1 - 4], fill=(30, 30, 30))
    elif n == 8:  # Sudan desert + drone
        d.rectangle([x0, y0, x1, y1], fill=(230, 205, 150))
        d.ellipse([x1 - 26, y0 + 6, x1 - 10, y0 + 22], fill=(255, 210, 90))
        d.rectangle([x0, y1 - 10, x1, y1], fill=(200, 165, 100))
        d.rectangle([cx - 14, y0 + 10, cx + 14, y0 + 18], fill=(60, 60, 70))
        d.line([cx - 22, y0 + 8, cx - 12, y0 + 12], fill=(60, 60, 70), width=2)
        d.line([cx + 12, y0 + 12, cx + 22, y0 + 8], fill=(60, 60, 70), width=2)
        d.ellipse([cx - 24, y0 + 4, cx - 16, y0 + 10], fill=(120, 120, 130))
        d.ellipse([cx + 16, y0 + 4, cx + 24, y0 + 10], fill=(120, 120, 130))
        d.rectangle([x0 + 10, y1 - 22, x0 + 40, y1 - 10], fill=(170, 130, 80))
    elif n == 9:  # Crete sea + boat
        d.rectangle([x0, y0, x1, y1], fill=(150, 200, 225))
        d.rectangle([x0, y0 + h - 20, x1, y1], fill=SEA)
        d.polygon([(cx - 30, y0 + h - 20), (cx + 30, y0 + h - 20),
                   (cx + 22, y0 + h - 8), (cx - 22, y0 + h - 8)],
                  fill=(140, 90, 50))
        d.rectangle([cx - 2, y0 + 8, cx + 2, y0 + h - 20], fill=(90, 70, 50))
        d.polygon([(cx + 2, y0 + 8), (cx + 26, y0 + h - 22), (cx + 2, y0 + h - 22)],
                  fill=(255, 255, 255))
        for i in range(5):
            px = cx - 22 + i * 9
            d.ellipse([px, y0 + h - 26, px + 6, y0 + h - 20], fill=(40, 60, 90))
        d.ellipse([x0 + 8, y0 + 6, x0 + 22, y0 + 20], fill=(255, 220, 120))
    elif n == 10:  # Bangladesh street + barricade
        d.rectangle([x0, y0, x1, y1], fill=(200, 200, 195))
        d.rectangle([x0, y1 - 12, x1, y1], fill=(120, 120, 120))
        for i in range(3):
            bx = x0 + 10 + i * (w // 3)
            d.rectangle([bx, y0 + 8, bx + w // 4, y1 - 12], fill=(150, 140, 120))
        d.rectangle([cx - 30, y1 - 26, cx + 30, y1 - 18], fill=(200, 90, 40))
        d.rectangle([cx - 24, y1 - 34, cx + 24, y1 - 26], fill=(220, 120, 60))
        d.line([cx - 30, y1 - 18, cx - 36, y1 - 12], fill=(60, 60, 60), width=2)
        d.line([cx + 30, y1 - 18, cx + 36, y1 - 12], fill=(60, 60, 60), width=2)
    elif n == 11:  # Bologna tennis court + trophy
        d.rectangle([x0, y0, x1, y1], fill=(90, 140, 90))
        d.rectangle([x0 + 8, y0 + 6, x1 - 8, y1 - 6], fill=(60, 110, 180),
                    outline=(255, 255, 255), width=1)
        d.line([cx, y0 + 6, cx, y1 - 6], fill=(255, 255, 255), width=1)
        d.line([x0 + 8, cy, x1 - 8, cy], fill=(255, 255, 255), width=1)
        d.ellipse([cx - 14, y0 + 8, cx - 2, y0 + 20], fill=(230, 200, 60))
        d.rectangle([cx - 13, y0 + 20, cx - 3, y0 + 26], fill=(200, 170, 40))
        d.ellipse([x1 - 24, y1 - 20, x1 - 12, y1 - 8], fill=(220, 230, 60))
    elif n == 12:  # Quito ballot + mountains
        d.rectangle([x0, y0, x1, y1], fill=(180, 210, 230))
        d.polygon([(x0, y1 - 8), (x0 + 46, y0 + 6), (x0 + 92, y1 - 8)],
                  fill=(90, 110, 90))
        d.polygon([(x0 + 70, y1 - 8), (x0 + 120, y0 + 2), (x1, y1 - 8)],
                  fill=(70, 95, 75))
        d.rectangle([cx - 4, y1 - 26, cx + 30, y1 - 8], fill=(150, 120, 80))
        d.rectangle([cx - 8, y1 - 34, cx + 34, y1 - 26], fill=(110, 80, 50))
        d.rectangle([cx + 8, y1 - 42, cx + 22, y1 - 34], fill=(255, 255, 255),
                    outline=(60, 60, 60))
        d.ellipse([x0 + 8, y0 + 6, x0 + 22, y0 + 20], fill=(255, 220, 120))
    else:  # 13 Cape Canaveral rocket
        d.rectangle([x0, y0, x1, y1], fill=(140, 175, 210))
        d.rectangle([x0, y1 - 10, x1, y1], fill=(120, 140, 110))
        d.rectangle([cx - 6, y0 + 8, cx + 6, y0 + 30], fill=(240, 240, 240),
                    outline=(60, 60, 60))
        d.polygon([(cx - 6, y0 + 8), (cx, y0 + 1), (cx + 6, y0 + 8)],
                  fill=(200, 60, 60))
        d.polygon([(cx - 6, y0 + 30), (cx - 12, y0 + 38), (cx - 6, y0 + 34)],
                  fill=(200, 60, 60))
        d.polygon([(cx + 6, y0 + 30), (cx + 12, y0 + 38), (cx + 6, y0 + 34)],
                  fill=(200, 60, 60))
        d.polygon([(cx - 4, y0 + 38), (cx, y0 + 46), (cx + 4, y0 + 38)],
                  fill=(255, 180, 40))
        d.ellipse([cx - 3, y0 + 16, cx + 3, y0 + 22], fill=(80, 140, 200))
        d.rectangle([x0 + 8, y1 - 22, x0 + 20, y1 - 10], fill=(160, 160, 160))
        d.rectangle([x1 - 20, y1 - 22, x1 - 8, y1 - 10], fill=(160, 160, 160))


CARDS = [
    (2, "Strait of Hormuz", "MIDDLE EAST", "CONFLICT", "CLAIM",
     "Iran's Guards say 3 tankers hit mines in Hormuz",
     "Not verified: US says main lanes are clear. Sun 29 Nov.",
     "Tasnim · Al Jazeera · CENTCOM", "3 TANKERS, IRAN SAYS"),
    (3, "Kyiv", "EASTERN EUROPE", "DIPLOMACY", "CONFIRMED",
     "Zelensky offers a ceasefire on the current front line",
     "\u201cA very careful compromise,\u201d he says. About 08:00 UTC report.",
     "Al Jazeera · Kyiv Post", "CEASEFIRE OFFER"),
    (4, "Inner Mongolia", "ASIA-PACIFIC", "SPACE", "OFFICIAL",
     "Shenzhou-23 lands with Pakistan's first astronaut",
     "189 days in orbit for two of the three crew. 21:21 UTC landing.",
     "Xinhua · CMSA · RTHK", "LANDED 21:21 UTC"),
    (5, "Bern", "EUROPE", "REFERENDUM", "OFFICIAL",
     "Swiss voters ease limits on arms exports",
     "54.3% yes in the national referendum. 11:00 UTC polls close.",
     "swissinfo · AFP", "54.3% YES"),
    (6, "Jerusalem", "MIDDLE EAST", "SECURITY", "OFFICIAL",
     "Israel backs pilot deployment of Gaza stabilisation force",
     "Its task: disarm Hamas. Ben-Gvir votes no. Sun 29 Nov.",
     "France 24 · CNBC · Arab News", "PILOT APPROVED"),
    (7, "Kohlu, Pakistan", "SOUTH ASIA", "ATTACK", "CONFIRMED",
     "Gunmen kill 11 coal miners in Balochistan",
     "11 dead, taken from two trucks, police say. Sun 29 Nov.",
     "Reuters · Dawn · Arab News", "11 MINERS KILLED"),
    (8, "West Kordofan, Sudan", "AFRICA", "CONFLICT", "REPORTED",
     "Drone strikes kill 14 civilians in Sudan",
     "14 dead: 8 in a car, 6 in a restaurant. Sun 29 Nov.",
     "AFP · Sudan Tribune", "14 KILLED"),
    (9, "Crete, Greece", "EUROPE", "MIGRATION", "OFFICIAL",
     "Crete sees 2,027 migrant arrivals in one day",
     "2,027 in 24 h, most this year, minister says. Sun 29 Nov.",
     "Kathimerini · AA · Greek Herald", "2,027 ARRIVALS"),
    (10, "Shariatpur, Bangladesh", "SOUTH ASIA", "UNREST", "CONFIRMED",
     "Lockdown clashes kill 2 in Bangladesh",
     "2 dead as Awami League lockdown begins. Sun 29 Nov.",
     "Dhaka Tribune · TBS · ANI", "2 KILLED"),
    (11, "Bologna, Italy", "EUROPE", "SPORT", "OFFICIAL",
     "Italy beat Spain to win a 4th straight Davis Cup",
     "Italy 2-1 Spain, their 4th title in a row. About 22:00 UTC title won.",
     "ITF · Tennis Majors", "ITALY 2-1 SPAIN"),
    (12, "Quito, Ecuador", "LATIN AMERICA", "ELECTION", "CONFIRMED",
     "Ecuador votes early for mayors; Quito mayor Mu\u00f1oz leads",
     "39.9% for Mu\u00f1oz; 79% of tallies counted. 22:00 UTC polls close.",
     "Primicias · Vistazo · Extra", "PARTIAL COUNT"),
    (13, "Cape Canaveral, USA", "NORTH AMERICA", "SPACE", "OFFICIAL",
     "SpaceX launches Cygnus XL cargo ship to the ISS",
     "About 11,000 lb of cargo; due at ISS 1 Dec. 15:47 UTC launch.",
     "NASA · SpaceX · Space.com", "LAUNCHED 15:47 UTC"),
]

ALSO = [
    (14, "Kyiv", "101 of 140 Russian drones downed", "Air Force"),
    (15, "Ukraine", "Russian strikes kill at least 3", "AP"),
    (16, "Moscow", "says it downed 1,017 drones", "MoD — CLAIM"),
    (17, "Russia", "drones hit a rubber factory", "Kyiv Independent"),
    (18, "Albania", "second day of street clashes", "Euronews"),
    (19, "Moldova", "Gagauzia elects a governor", "Moldova 1"),
    (20, "Vatican", "Pope Leo XIV opens Advent", "Vatican News"),
    (21, "Football", "Arsenal 2-2 Man City", "Premier League"),
    (22, "Rugby", "France beat South Africa 40-34", "AP"),
    (23, "MotoGP", "Fernandez wins in Valencia", "MotoGP"),
    (24, "Chess", "Sindarov leads Gukesh 3-2 in Geneva", "FIDE"),
    (25, "Israel", "Netanyahu-Eisenkot talks fail", "Reuters"),
    (26, "Riyadh", "says it downed 3 missiles", "Coalition — CLAIM"),
    (27, "Pakistan", "to send troops to Saudi Arabia", "AP"),
    (28, "Gulf", "US says it hit Iran mine boat", "CENTCOM — CLAIM"),
    (29, "Iran", "says US drone hit a fishing boat", "Xinhua — CLAIM"),
    (30, "Jordan", "church attack toll rises to 10", "Petra"),
    (31, "OPEC+", "puts off 2027 quotas until June", "OPEC"),
    (32, "Formula 1", "Antonelli wins Qatar Grand Prix", "F1"),
    (33, "Kazakhstan", "council elections, 58.6% turnout", "CEC"),
    (34, "Libya", "recalls its ambassador to Ukraine", "AA"),
    (35, "Algeria", "FLN leads local election results", "ANIE"),
    (36, "DR Congo", "Ebola deaths pass 6,000", "AFP"),
    (37, "Karachi", "building collapse toll rises to 16", "Dawn"),
    (38, "India", "highway crash kills 13 pilgrims", "Police"),
    (39, "Seoul", "Kim-Xi summit not confirmed", "Korea Times"),
    (40, "China", "rocket puts 4 satellites in orbit", "Xinhua"),
    (41, "Cricket", "NZ lead India by 243 runs", "Cricinfo"),
    (42, "United States", "storms delay over 5,000 flights", "AP"),
    (43, "Skiing", "Shiffrin's 100th slalom podium", "AP"),
]

PILLS = [("Europe", 11), ("Middle East", 9), ("Eastern Europe", 5),
         ("South Asia", 4), ("Africa", 4), ("North America", 3),
         ("East Asia", 2), ("Asia-Pacific", 1), ("Latin America", 1),
         ("Central Asia", 1), ("Global", 1), ("Oceania", 1)]

MILESTONES = [
    ("08:00", "Zelensky offers", "a front-line", "ceasefire"),
    ("11:00", "Swiss polls", "shut in the", "referendum"),
    ("15:47", "Cygnus XL", "launches to", "the ISS"),
    ("19:00", "Spain polls", "shut; right", "takes 186 seats"),
    ("21:21", "Shenzhou-23", "lands in Inner", "Mongolia"),
    ("22:00", "Italy win the", "Davis Cup;", "Ecuador polls shut"),
]

KPI = [("186", "SEATS · SPAIN RIGHT"), ("3", "TANKERS · HORMUZ"),
       ("1,246", "DRONES CLAIMED"), ("2,027", "ARRIVALS · CRETE"),
       ("54.3%", "SWISS YES VOTE"), ("6,000", "EBOLA DEATHS")]


def draw_card(d, c, x0, y0, x1, y1):
    n, place, region, field, badge, head, body, src, call = c
    d.rectangle([x0, y0, x1, y1], fill=PAPER, outline=LINE, width=1)
    num_disc(d, x0 + 13, y0 + 11, n)
    bw = badge_chip(d, x0 + 26, y0 + 4, badge)
    f9 = F(8, bold=True)
    cw = d.textlength(call, font=f9)
    d.text((x1 - 4 - cw, y0 + 6), call, font=f9, fill=NAVY)
    scene(d, n, x0 + 4, y0 + 22, x1 - 4, y0 + 62)
    txt(d, x0 + 6, y0 + 65, "%s · %s · %s" % (place.upper(), region, field),
        F(7, bold=True), fill=RED)
    hl = wrap(head, F(11, bold=True), x1 - x0 - 12, d)
    yy = y0 + 76
    for ln in hl[:2]:
        txt(d, x0 + 6, yy, ln, F(11, bold=True))
        yy += 13
    bl = wrap(body, F(9), x1 - x0 - 12, d)
    yy = y0 + 104
    for ln in bl[:2]:
        txt(d, x0 + 6, yy, ln, F(9), fill=(60, 64, 72))
        yy += 11
    txt(d, x0 + 6, y1 - 11, src, F(7), fill=MUTED)


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    CX, CW = 158, 858  # content x, width; right edge 1016
    # --- utility bar ---
    d.rectangle([0, 0, W, 20], fill=NAVY)
    txt(d, 8, 4, "THE WORLD IN ONE DAY", F(10, bold=True), fill=(255, 255, 255))
    t = "43 STORIES · 12 REGIONS · 13 DRAWN SCENES"
    txt(d, W - 8, 4, t, F(10, bold=True), fill=(255, 210, 90), anchor="ra")
    # --- masthead ---
    txt(d, W // 2, 24, "Sunday 29 November 2026", F(33, bold=True, serif=True),
        fill=NAVY, anchor="ma")
    txt(d, W // 2, 60,
        "Spain swings right, Iran claims 3 tankers hit, Zelensky offers a ceasefire",
        F(13, serif=True, italic=True), fill=(120, 40, 30), anchor="ma")
    # --- left timeline rail ---
    d.rectangle([0, 80, 150, H], fill=RAILBG)
    d.rectangle([150, 80, 151, H], fill=LINE)
    txt(d, 10, 88, "SUNDAY", F(11, bold=True), fill=NAVY)
    txt(d, 10, 102, "IN UTC", F(11, bold=True), fill=NAVY)
    d.line([24, 126, 24, 968], fill=RAILINE, width=3)
    ys = [170, 300, 430, 560, 690, 830]
    for (tm, l1, l2, l3), yy in zip(MILESTONES, ys):
        d.ellipse([24 - 7, yy - 7, 24 + 7, yy + 7], fill=RED,
                  outline=(255, 255, 255), width=2)
        txt(d, 38, yy - 22, tm, F(14, bold=True), fill=NAVY)
        txt(d, 38, yy - 4, l1, F(9), fill=INK)
        txt(d, 38, yy + 7, l2, F(9), fill=INK)
        txt(d, 38, yy + 18, l3, F(9), fill=INK)
    txt(d, 10, 978, "ALL TIMES UTC", F(8, bold=True), fill=MUTED)
    txt(d, 10, 992, "6 MILESTONES", F(8, bold=True), fill=MUTED)
    # --- region pills ---
    px = CX
    for name, cnt in PILLS:
        label = "%s %d" % (name, cnt)
        f = F(8, bold=True)
        w = int(d.textlength(label, font=f)) + 10
        rrect(d, [px, 82, px + w, 100], 9, fill=PAPER, outline=LINE)
        d.text((px + 5, 86), label, font=f, fill=NAVY)
        px += w + 4
    # --- hero: Spain (left) + Hormuz (right) ---
    hy0, hy1 = 106, 284
    hx0, hx1 = CX, CX + 554
    d.rectangle([hx0, hy0, hx1, hy1], fill=PAPER, outline=LINE, width=1)
    scene(d, 1, hx0 + 6, hy0 + 26, hx0 + 208, hy1 - 30)
    num_disc(d, hx0 + 13, hy0 + 11, 1)
    badge_chip(d, hx0 + 26, hy0 + 4, "OFFICIAL")
    txt(d, hx0 + 6, hy1 - 24, "Reports: turnout over 79%, highest since 1982",
        F(9, bold=True), fill=NAVY)
    tx = hx0 + 216
    txt(d, tx, hy0 + 6, "MADRID · EUROPE · ELECTION", F(9, bold=True), fill=RED)
    hl = wrap("Spain's right wins 186 of 350 seats; S\u00e1nchez concedes",
              F(20, bold=True), hx1 - tx - 8, d)
    yy = hy0 + 20
    for ln in hl:
        txt(d, tx, yy, ln, F(20, bold=True), fill=NAVY)
        yy += 23
    txt(d, tx, yy + 2, "SEATS IN CONGRESS · 99.7% COUNTED · INTERIOR MINISTRY",
        F(8, bold=True), fill=MUTED)
    yy += 18
    # seat bar: PP132+UPN2 blue, Vox52 green, Others48 grey, PSOE116 red
    segs = [((38, 90, 180), 134, "PP 132 + UPN 2"),
            ((46, 160, 90), 52, "Vox 52"),
            ((150, 150, 150), 48, "Others 48"),
            ((200, 60, 60), 116, "PSOE 116")]
    bx = tx
    tot = 350.0
    for col, v, lab in segs:
        sw = int((hx1 - tx - 8) * v / tot)
        d.rectangle([bx, yy, bx + sw, yy + 14], fill=col)
        bx += sw
    yy += 17
    txt(d, tx, yy, "PP 132 + UPN 2  ·  Vox 52  ·  Others 48  ·  PSOE 116",
        F(8, bold=True), fill=MUTED)
    yy += 12
    txt(d, tx, yy, "PP + ally UPN + Vox = 186 of 350 seats, a majority is 176",
        F(9, bold=True))
    yy += 13
    bl = wrap("WHY IT MATTERS: Ends S\u00e1nchez's 8 years in power. PP and Vox "
              "pass the 176-seat majority; Congress meets 23 Dec.",
              F(9), hx1 - tx - 8, d)
    for ln in bl[:2]:
        txt(d, tx, yy, ln, F(9), fill=(60, 64, 72))
        yy += 11
    txt(d, tx, hy1 - 12, "Interior Ministry · RT\u00c9 · CNN · France 24",
        F(8), fill=MUTED)
    # Hormuz card 2, tall
    draw_card(d, CARDS[0], hx1 + 8, hy0, 1016, hy1)
    # --- grid cards 3-13 ---
    rows = [(288, [3, 4, 5, 6]), (428, [7, 8, 9, 10]), (568, [11, 12, 13])]
    for ry0, nums in rows:
        if len(nums) == 4:
            cw4 = 208
            xs = [CX, CX + 216, CX + 432, CX + 648]
        else:
            cw4 = 280
            xs = [CX, CX + 288, CX + 576]
        for xx, nn in zip(xs, nums):
            draw_card(d, CARDS[nn - 2], xx, ry0, xx + cw4, ry0 + 136)
    # --- KPI strip ---
    ky0, ky1 = 708, 738
    d.rectangle([CX, ky0, 1016, ky1], fill=NAVY)
    kw = CW // 6
    for i, (num, lab) in enumerate(KPI):
        x = CX + i * kw
        if i:
            d.line([x, ky0 + 5, x, ky1 - 5], fill=(80, 110, 150), width=1)
        txt(d, x + kw // 2, ky0 + 3, num, F(15, bold=True),
            fill=(255, 210, 90), anchor="ma")
        txt(d, x + kw // 2, ky0 + 20, lab, F(7, bold=True),
            fill=(255, 255, 255), anchor="ma")
    # --- map strip ---
    my0, my1 = 742, 806
    d.rectangle([CX, my0, 1016, my1], fill=PAPER, outline=LINE, width=1)
    txt(d, CX + 6, my0 + 4, "WHERE IT HAPPENED — pins = card numbers",
        F(9, bold=True), fill=NAVY)
    mx0, mx1, myy0, myy1 = CX + 6, CX + 560, my0 + 18, my1 - 4
    d.rectangle([mx0, myy0, mx1, myy1], fill=(205, 225, 235))
    # rough continents
    d.ellipse([mx0 + 30, myy0 + 6, mx0 + 120, myy0 + 26], fill=(190, 185, 150))
    d.ellipse([mx0 + 130, myy0 + 8, mx0 + 260, myy0 + 30], fill=(190, 185, 150))
    d.ellipse([mx0 + 270, myy0 + 4, mx0 + 400, myy0 + 28], fill=(190, 185, 150))
    d.ellipse([mx0 + 410, myy0 + 10, mx0 + 520, myy0 + 32], fill=(190, 185, 150))
    d.ellipse([mx0 + 200, myy0 + 30, mx0 + 300, myy0 + 42], fill=(185, 180, 145))
    pins = [(1, 0.14, 0.32), (2, 0.64, 0.50), (3, 0.58, 0.22),
            (4, 0.80, 0.28), (5, 0.46, 0.28), (6, 0.58, 0.52),
            (7, 0.70, 0.46), (8, 0.55, 0.66), (9, 0.54, 0.42),
            (10, 0.76, 0.52), (11, 0.50, 0.34), (12, 0.08, 0.60),
            (13, 0.12, 0.42)]
    for n, fx, fy in pins:
        px = mx0 + int((mx1 - mx0) * fx)
        py = myy0 + int((myy1 - myy0) * fy)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px, py), str(n), font=F(7, bold=True), fill=(255, 255, 255),
               anchor="mm")
    lx = CX + 572
    leg = ["1 Madrid  2 Hormuz  3 Kyiv  4 Inner Mongolia",
           "5 Bern  6 Jerusalem  7 Kohlu  8 W. Kordofan",
           "9 Crete  10 Shariatpur  11 Bologna",
           "12 Quito  13 Cape Canaveral"]
    yy = my0 + 20
    for ln in leg:
        txt(d, lx, yy, ln, F(8), fill=INK)
        yy += 11
    # --- ALSO list ---
    txt(d, CX, 810, "ALSO ON SUNDAY 29 NOVEMBER", F(10, bold=True), fill=NAVY)
    txt(d, 1016, 810, "30 more stories, each with its source", F(8),
        fill=MUTED, anchor="ra")
    colw = (CW - 16) // 2
    for i, (n, place, what, src) in enumerate(ALSO):
        col = i // 15
        row = i % 15
        x = CX + col * (colw + 16)
        y = 826 + row * 9
        s = "%d. %s: %s (%s)" % (n, place, what, src)
        txt(d, x, y, s, F(8), fill=INK)
    # --- DATE CHECK ---
    dy0, dy1 = 962, 990
    d.rectangle([CX, dy0, 1016, dy1], outline=RED, width=2)
    d.rectangle([CX + 2, dy0 + 2, CX + 78, dy0 + 16], fill=RED)
    txt(d, CX + 6, dy0 + 4, "DATE CHECK", F(9, bold=True), fill=(255, 255, 255))
    txt(d, CX + 84, dy0 + 4,
        "Not Sunday's news — Sat 28: Taiwan elections · Victoria votes · "
        "Kunar blast · Myanmar strikes · LA quake · Libertadores · Falklands.",
        F(9), fill=INK)
    txt(d, CX + 84, dy0 + 15,
        "Not yet happened — Mon 30: Duterte ICC trial opens.",
        F(9), fill=INK)
    # --- footer HOW SURE ---
    fy = 996
    x = CX
    for lab, col in [("OFFICIAL", NAVY), ("CONFIRMED", TEAL),
                     ("REPORTED", AMBER), ("CLAIM", RED)]:
        w = badge_chip(d, x, fy, lab, h=13)
        x += w + 4
    txt(d, x, fy + 1,
        "an authority's word · 2+ outlets · witnesses or one outlet · "
        "one side, unverified", F(8), fill=MUTED)
    txt(d, CX, fy + 14,
        "Times are UTC. \u2018Sun 29 Nov\u2019 = hour not reported · "
        "all scenes are drawn.", F(8), fill=MUTED)
    return img


def main():
    img = render()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out, exist_ok=True)
    img.save(os.path.join(out, "entry.png"))
    img.save("entry.png")


if __name__ == "__main__":
    main()
