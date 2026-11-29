#!/usr/bin/env python3
"""Generate entry.png — a one-image newspaper front page summing up one day's
world news. Pure Pillow drawing: no network, no downloaded images, no photos.
All text and illustrations are drawn programmatically from the DATA below,
compiled from published reporting on the day (see SOURCES.md).

Usage: python3 generate.py 2026-11-28 <out.png>   (or 2026-11-29)
"""
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 33, 61)
NAVY = (16, 28, 54)
RED = (178, 34, 34)
GOLD = (201, 162, 39)
GREY = (90, 92, 96)
LINE = (20, 33, 61)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, max(8, int(size)))


def wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, font, max_w, color, leading=None):
    if leading is None:
        leading = int(font.size * 1.32)
    for ln in wrap(draw, text, font, max_w):
        draw.text((x, y), ln, font=font, fill=color)
        y += leading
    return y


class Box:
    """Draw into a box using 0..100 virtual coordinates (x) and 0..62 (y),
    so the same scene adapts to any box aspect without overflowing."""

    def __init__(self, d, box):
        self.d = d
        self.x0, self.y0, self.x1, self.y1 = box
        self.w = self.x1 - self.x0
        self.h = self.y1 - self.y0
        self.sx = self.w / 100.0
        self.sy = self.h / 62.0
        self.s = min(self.sx, self.sy)

    def X(self, fx):
        return self.x0 + fx * self.sx

    def Y(self, fy):
        return self.y0 + fy * self.sy

    def rect(self, x0, y0, x1, y1, **kw):
        self.d.rectangle([self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)], **kw)

    def bg(self, color):
        self.d.rectangle([self.x0, self.y0, self.x1, self.y1], fill=color)

    def ellipse(self, x0, y0, x1, y1, **kw):
        self.d.ellipse([self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)], **kw)

    def circle(self, cx, cy, r, **kw):
        rr = r * self.s
        self.d.ellipse([self.X(cx) - rr, self.Y(cy) - rr,
                        self.X(cx) + rr, self.Y(cy) + rr], **kw)

    def line(self, pts, **kw):
        self.d.line([(self.X(x), self.Y(y)) for x, y in pts], **kw)

    def poly(self, pts, **kw):
        self.d.polygon([(self.X(x), self.Y(y)) for x, y in pts], **kw)

    def text(self, x, y, s, size, color, bold=True):
        self.d.text((self.X(x), self.Y(y)), s,
                    font=F(SANS_B if bold else SANS, size * self.s), fill=color)


def sea(b, sky_c, sea_c, horizon=42):
    b.bg(sky_c)
    b.rect(0, horizon, 100, 62, fill=sea_c)
    b.circle(86, 12, 7, fill=(255, 214, 90))
    for i in range(6):
        wx = 4 + i * 15
        wy = horizon + 5 + (i % 3) * 4
        b.line([(wx, wy), (wx + 11, wy)], fill=(255, 255, 255), width=2)


def rig(b, cx, base_y, s=1.0, col=(30, 40, 55)):
    w = 26 * s
    b.rect(cx - w / 2, base_y - 24 * s, cx + w / 2, base_y - 20 * s, fill=col)
    b.rect(cx - 9 * s, base_y - 32 * s, cx + 1 * s, base_y - 24 * s, fill=(200, 200, 200))
    b.line([(cx - w / 2 + 3, base_y - 20 * s), (cx - w / 2 + 8, base_y)],
           fill=col, width=3)
    b.line([(cx + w / 2 - 3, base_y - 20 * s), (cx + w / 2 - 8, base_y)],
           fill=col, width=3)
    b.line([(cx - w / 2 + 4, base_y - 10 * s), (cx + w / 2 - 4, base_y - 10 * s)],
           fill=col, width=2)
    b.line([(cx + 6 * s, base_y - 24 * s), (cx + 6 * s, base_y - 40 * s)], fill=col, width=3)
    b.poly([(cx + 6 * s, base_y - 48 * s), (cx + 13 * s, base_y - 41 * s),
            (cx + 6 * s, base_y - 41 * s)], fill=RED)


def ship(b, cx, y, s=1.0, hull=(150, 40, 30)):
    w = 34 * s
    b.poly([(cx - w / 2, y), (cx + w / 2, y), (cx + w / 2 - 5, y + 7 * s),
            (cx - w / 2 + 5, y + 7 * s)], fill=hull)
    b.rect(cx - w / 4, y - 8 * s, cx + w / 6, y, fill=(240, 240, 235))
    b.rect(cx + w / 5, y - 5 * s, cx + w / 4, y, fill=(240, 240, 235))


def mine(b, cx, cy, r):
    for a in range(0, 360, 45):
        x2 = cx + (r + 1) * math.cos(math.radians(a))
        y2 = cy + (r + 1) * math.sin(math.radians(a)) * 0.62
        b.line([(cx, cy), (x2, y2)], fill=(30, 30, 30), width=4)
    b.circle(cx, cy, r, fill=(40, 40, 40))
    b.circle(cx - r * 0.3, cy - r * 0.3, r * 0.25, fill=(120, 120, 120))


def building(b, x, y, w, h, col):
    b.rect(x, y, x + w, y + h, fill=col)
    for r in range(2):
        for c in range(max(1, int(w // 9))):
            b.rect(x + 2 + c * 9, y + 3 + r * 9, x + 7 + c * 9, y + 7 + r * 9,
                   fill=(175, 192, 210))


def crowd(b, x, y, n, col=(20, 33, 61)):
    rnd = random.Random(7)
    for _ in range(n):
        cx = x + rnd.randint(0, 34)
        cy = y + rnd.randint(0, 10)
        b.circle(cx, cy, 2.2, fill=col)
        b.ellipse(cx - 4, cy + 2, cx + 4, cy + 11, fill=col)


def columns(b, x, y, w, h, col=(90, 80, 60)):
    b.rect(x, y - 5, x + w, y, fill=col)
    for i in range(4):
        cx = x + 4 + i * (w - 8) // 3
        b.rect(cx - 2.5, y, cx + 2.5, y + h, fill=col)
    b.rect(x, y + h, x + w, y + h + 4, fill=col)


def ballot_box(b, cx, y, s=1.0):
    w = 30 * s
    b.rect(cx - w / 2 - 2, y - 4 * s, cx + w / 2 + 2, y, fill=(24, 48, 96))
    b.rect(cx - w / 2, y, cx + w / 2, y + 20 * s, fill=(36, 68, 130))
    b.rect(cx - 4, y - 2.5 * s, cx + 4, y - 0.5 * s, fill=PAPER)
    b.poly([(cx - 3, y - 12 * s), (cx + 3, y - 12 * s), (cx + 2, y - 4 * s),
            (cx - 2, y - 4 * s)], fill=(255, 255, 255), outline=INK)
    b.line([(cx - 1.5, y - 8 * s), (cx, y - 6 * s), (cx + 2, y - 11 * s)],
           fill=(34, 139, 34), width=2)


# ---- scenes: fn(Box) ----
def scene_falklands(d, box):
    b = Box(d, box)
    sea(b, (168, 205, 225), (38, 92, 130))
    rig(b, 22, 58, 1.15)
    ship(b, 72, 46, 1.1)


def scene_gaza(d, box):
    b = Box(d, box)
    b.bg((232, 222, 205))
    building(b, 8, 22, 42, 40, (250, 250, 246))
    b.rect(8, 22, 50, 26, fill=RED)
    b.rect(72, 14, 76, 30, fill=RED)
    b.rect(64, 20, 84, 24, fill=RED)
    b.poly([(58, 62), (96, 62), (77, 40)], fill=(200, 190, 170))
    b.rect(64, 54, 72, 58, fill=(150, 140, 125))
    b.rect(82, 56, 90, 60, fill=(150, 140, 125))


def scene_cyber(d, box):
    b = Box(d, box)
    b.bg((24, 34, 54))
    b.rect(18, 8, 82, 54, fill=(16, 22, 38), outline=(90, 140, 200), width=3)
    for i, t in enumerate(["01001100", "10101010", "11001100"]):
        b.text(22, 12 + i * 12, t, 7, (70, 200, 120))
    b.poly([(66, 14), (76, 42), (56, 42)], outline=(255, 200, 40), width=3)
    b.text(64, 28, "!", 12, (255, 200, 40))


def scene_taiwan(d, box):
    b = Box(d, box)
    b.bg((235, 240, 245))
    b.rect(0, 0, 100, 7, fill=RED)
    ballot_box(b, 38, 30, 1.2)
    b.circle(74, 30, 11, outline=(36, 68, 130), width=4)
    b.line([(68, 30), (72, 35), (80, 24)], fill=(34, 139, 34), width=4)


def scene_albania(d, box):
    b = Box(d, box)
    b.bg((226, 214, 196))
    building(b, 4, 10, 26, 52, (150, 140, 125))
    building(b, 74, 16, 22, 46, (165, 155, 140))
    b.rect(36, 12, 62, 24, fill=(255, 255, 255), outline=INK, width=2)
    b.text(38, 15, "RAMA OUT", 6, RED)
    b.line([(49, 24), (49, 44)], fill=INK, width=3)
    crowd(b, 22, 48, 12)


def scene_quake(d, box):
    b = Box(d, box)
    b.bg((214, 226, 232))
    building(b, 8, 20, 20, 42, (120, 130, 145))
    building(b, 34, 10, 22, 52, (100, 112, 128))
    building(b, 62, 24, 20, 38, (135, 145, 158))
    b.poly([(0, 62), (30, 54), (55, 60), (75, 55), (100, 59), (100, 62), (0, 62)],
           fill=(90, 84, 78))
    b.line([(4, 50), (22, 38), (40, 50), (58, 36), (76, 48), (96, 40)],
           fill=RED, width=3)


def scene_asteroid(d, box):
    b = Box(d, box)
    b.bg((10, 14, 34))
    rnd = random.Random(3)
    for _ in range(28):
        b.circle(rnd.randint(2, 98), rnd.randint(2, 58), 0.7, fill=(255, 255, 255))
    b.circle(24, 30, 13, outline=(150, 170, 200), width=2)
    b.circle(70, 32, 12, fill=(150, 140, 125))
    b.circle(73, 29, 5, fill=(110, 100, 88))
    b.circle(66, 38, 3, fill=(110, 100, 88))


def scene_spain(d, box):
    b = Box(d, box)
    b.bg((240, 236, 224))
    b.rect(0, 6, 100, 18, fill=RED)
    b.rect(0, 18, 100, 36, fill=(255, 200, 40))
    b.rect(0, 36, 100, 48, fill=RED)
    ballot_box(b, 50, 42, 0.95)
    b.rect(8, 46, 24, 54, fill=(255, 255, 255), outline=INK, width=2)
    b.text(10, 48, "29-N", 5, INK)
    b.rect(76, 46, 92, 54, fill=(255, 255, 255), outline=INK, width=2)
    b.text(78, 48, "VOTA", 5, RED)


def scene_hormuz(d, box):
    b = Box(d, box)
    sea(b, (200, 170, 130), (52, 96, 122))
    ship(b, 34, 42, 1.2)
    mine(b, 78, 22, 5)
    mine(b, 90, 40, 4)
    b.circle(30, 20, 6, fill=(255, 120, 40))
    b.circle(36, 16, 5, fill=(255, 170, 60))


def scene_israel(d, box):
    b = Box(d, box)
    b.bg((232, 228, 216))
    b.rect(28, 26, 72, 58, fill=(210, 200, 175))
    b.poly([(28, 26), (50, 10), (72, 26)], fill=RED)
    columns(b, 32, 36, 36, 18)
    b.circle(14, 20, 7, outline=(36, 68, 130), width=3)
    b.circle(86, 20, 7, outline=RED, width=3)
    b.line([(21, 20), (79, 20)], fill=INK, width=3)
    b.poly([(76, 16), (82, 20), (76, 24)], fill=INK)


def scene_school(d, box):
    b = Box(d, box)
    b.bg((226, 232, 236))
    building(b, 26, 20, 48, 42, (190, 120, 90))
    b.poly([(24, 20), (50, 6), (76, 20)], fill=(140, 60, 40))
    b.rect(47, 42, 53, 62, fill=(90, 60, 30))
    for cx in (12, 88):
        b.rect(cx - 1, 48, cx + 1, 58, fill=(240, 240, 235))
        b.circle(cx, 44, 2.5, fill=(255, 200, 60))


def scene_myanmar(d, box):
    b = Box(d, box)
    b.bg((238, 226, 200))
    b.rect(38, 52, 62, 62, fill=(170, 130, 65))
    b.rect(42, 44, 58, 52, fill=(190, 150, 80))
    b.rect(45, 36, 55, 44, fill=(190, 150, 80))
    b.poly([(44, 36), (56, 36), (50, 18)], fill=(150, 110, 50))
    b.circle(50, 15, 2, fill=GOLD)
    b.rect(8, 44, 30, 62, fill=(150, 130, 100))
    b.circle(76, 16, 8, fill=(200, 200, 200))
    b.circle(84, 10, 9, fill=(210, 210, 210))


def scene_court(d, box):
    b = Box(d, box)
    b.bg((228, 232, 238))
    columns(b, 22, 26, 56, 26)
    b.poly([(20, 26), (50, 8), (80, 26)], fill=(90, 80, 60))
    b.line([(56, 58), (80, 44)], fill=(90, 60, 20), width=4)
    b.rect(76, 38, 92, 50, fill=(120, 80, 30))
    b.rect(50, 56, 64, 60, fill=(90, 60, 20))


def scene_pakistan(d, box):
    b = Box(d, box)
    b.bg((240, 226, 190))
    b.poly([(0, 62), (34, 34), (68, 62)], fill=(214, 178, 110))
    b.poly([(36, 62), (70, 40), (100, 62)], fill=(198, 160, 95))
    b.line([(18, 10), (18, 42)], fill=INK, width=3)
    b.rect(18, 10, 34, 20, fill=(20, 90, 50))
    b.circle(26, 15, 3, fill=(255, 255, 255))
    crowd(b, 56, 48, 8, col=(60, 50, 40))


SCENES = {
    "falklands": scene_falklands, "gaza": scene_gaza, "cyber": scene_cyber,
    "taiwan": scene_taiwan, "albania": scene_albania, "quake": scene_quake,
    "asteroid": scene_asteroid, "spain": scene_spain, "hormuz": scene_hormuz,
    "israel": scene_israel, "school": scene_school, "myanmar": scene_myanmar,
    "court": scene_court, "pakistan": scene_pakistan,
}

DATA = {
    "2026-11-28": {
        "date_line": "SATURDAY 28 NOVEMBER 2026",
        "edition": "THE SATURDAY EDITION",
        "lead": {
            "scene": "falklands", "kicker": "SOUTH ATLANTIC  •  LEAD STORY",
            "headline": "Tribunal clears way for Falklands oil drilling",
            "body": ("A sea-law tribunal voted 18–3 against Argentina's bid to halt "
                     "offshore drilling near the Falkland Islands, letting the Sea Lion "
                     "project proceed."),
            "chip": "18–3  •  TRIBUNAL VOTE",
        },
        "tiles": [
            {"scene": "gaza", "kicker": "GAZA  •  MIDDLE EAST",
             "headline": "MSF mourns two staff killed in Gaza strike",
             "body": "Two unarmed guards at its Gaza City clinic died in an Israeli strike. MSF demands an independent inquiry; the UN condemns it."},
            {"scene": "cyber", "kicker": "BRITAIN  •  CYBERATTACK",
             "headline": "Hackers hit UK welfare services",
             "body": "The Department for Work and Pensions took systems offline after a cyberattack. Benefit and pension payments will continue as normal."},
            {"scene": "taiwan", "kicker": "TAIWAN  •  ELECTIONS",
             "headline": "Opposition holds Taipei as DPP gains ground",
             "body": "The Kuomintang kept the capital in local elections; the ruling DPP nearly doubled its haul. Voters backed a return to nuclear power."},
            {"scene": "albania", "kicker": "ALBANIA  •  PROTESTS",
             "headline": "Thousands march on Tirana on Independence Day",
             "body": "Demonstrators demanded PM Edi Rama resign over alleged corruption. Police used tear gas; at least 30 people were hurt."},
            {"scene": "quake", "kicker": "CALIFORNIA  •  EARTHQUAKE",
             "headline": "Magnitude 5.0 quake rattles Los Angeles",
             "body": "The tremor off Manhattan Beach shattered glass at LAX, forced a jet to abort its landing and was followed by 90+ aftershocks."},
            {"scene": "asteroid", "kicker": "SPACE  •  SCIENCE",
             "headline": "A stadium-sized crater on a struck asteroid",
             "body": "ESA's Hera mission found a vast crater on Dimorphos, the asteroid NASA's DART hit in 2022 — proof planetary defence can work."},
        ],
        "numbers": [("100", "Macy's parade — 100th edition, 2 days late"),
                    ("33 min", "Dimorphos' orbit shortened by DART"),
                    ("162", "drones Ukraine said it faced overnight"),
                    ("12 yrs", "of Labor rule ended in Victoria")],
        "also": ("ALSO:  Victoria flips to the Coalition  •  Netanyahu offers Eisenkot first turn as PM  •  "
                 "OpenAI countersues Apple"),
        "sources": "Sources: AP, Reuters, BBC, MSF, ESA, ABC News Australia, ITLOS — 28 Nov 2026. Illustrations drawn in code; no photographs.",
    },
    "2026-11-29": {
        "date_line": "SUNDAY 29 NOVEMBER 2026",
        "edition": "THE SUNDAY EDITION",
        "lead": {
            "scene": "spain", "kicker": "SPAIN  •  LEAD STORY",
            "headline": "Spain votes — far right in reach of power",
            "body": ("Spaniards voted in a snap election for 350 deputies and "
                     "209 senators. Polls put the People's Party first — "
                     "but it may need Vox to govern."),
            "chip": "350 SEATS  •  61,033 POLLING STATIONS",
        },
        "tiles": [
            {"scene": "hormuz", "kicker": "STRAIT OF HORMUZ  •  CONFLICT",
             "headline": "Two tankers hit mines as US blockade bites",
             "body": "Iran says two tankers struck mines in Hormuz; one caught fire. The US disabled a ship breaching its blockade."},
            {"scene": "israel", "kicker": "ISRAEL  •  POLITICS",
             "headline": "Netanyahu and Eisenkot meet on rotation deal",
             "body": "The caretaker PM offered his rival first turn as premier in a unity government. Eisenkot gave him 24 hours to prove the offer is serious."},
            {"scene": "school", "kicker": "AFGHANISTAN  •  DISASTER",
             "headline": "Blast near school kills 10 students",
             "body": "Explosives blew up near a school in Asadabad, Kunar. Ten children were killed and 110 wounded, most of them children."},
            {"scene": "myanmar", "kicker": "MYANMAR  •  CONFLICT",
             "headline": "Airstrikes kill 60+, hitting a wedding",
             "body": "Jets hit a wedding venue in Mobye and a market in Mrauk-U over three days, in one of the war's deadliest weeks for civilians."},
            {"scene": "court", "kicker": "THE HAGUE  •  JUSTICE",
             "headline": "Duterte's ICC trial begins",
             "body": "Former president Rodrigo Duterte, 81, faces crimes-against-humanity charges over his drug war, which killed thousands. Families seek accountability."},
            {"scene": "pakistan", "kicker": "SAUDI ARABIA  •  CONFLICT",
             "headline": "Pakistan sends troops to defend Saudi Arabia",
             "body": "Islamabad sent troops after Houthi missiles targeted Riyadh and Saudi energy sites. The coalition intercepted the attacks."},
        ],
        "numbers": [("1,246", "Ukrainian drones Russia said it downed"),
                    ("60+", "killed in Myanmar airstrikes"),
                    ("$6.3bn", "taken in the Binance hack"),
                    ("10 / 110", "students killed / wounded in Afghanistan")],
        "also": ("ALSO:  Victoria flips after 12 years of Labor  •  Uganda's first mRNA Ebola vaccine trial  •  "
                 "Mike Love dies at 85"),
        "sources": "Sources: BBC, The Guardian, France 24, Al Jazeera, CBS, Reuters — 29 Nov 2026. Illustrations drawn in code; no photographs.",
    },
}


def build(date_key, out_path):
    cfg = DATA[date_key]
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 112], fill=NAVY)
    d.rectangle([0, 112, W, 116], fill=GOLD)
    d.text((28, 12), "THE WORLD  •  IN ONE IMAGE", font=F(SANS_B, 22), fill=GOLD)
    ed = cfg["edition"] + "  •  7 STORIES  •  ONE DAY"
    d.text((W - 28 - d.textlength(ed, font=F(SANS_B, 18)), 16),
           ed, font=F(SANS_B, 18), fill=(200, 205, 220))
    d.text((28, 44), cfg["date_line"], font=F(SERIF, 40), fill=(255, 255, 255))

    # ---- lead story ----
    lx, ly, lw, lh = 28, 130, 968, 252
    d.rectangle([lx, ly, lx + lw, ly + lh], fill=(255, 255, 255), outline=LINE, width=2)
    SCENES[cfg["lead"]["scene"]](d, (lx + 2, ly + 2, lx + 518, ly + lh - 2))
    d.line([lx + 518, ly, lx + 518, ly + lh], fill=LINE, width=2)
    tx = lx + 542
    d.text((tx, ly + 16), cfg["lead"]["kicker"], font=F(SANS_B, 17), fill=RED)
    y = para(d, tx, ly + 44, cfg["lead"]["headline"], F(SERIF, 30), 402, INK, leading=38)
    y = para(d, tx, y + 6, cfg["lead"]["body"], F(SANS, 16), 402, (40, 42, 48), leading=21)
    chip = cfg["lead"]["chip"]
    cw = d.textlength(chip, font=F(SANS_B, 16)) + 24
    cy = max(ly + lh - 40, y + 10)
    d.rectangle([tx, cy, tx + cw, cy + 28], fill=NAVY)
    d.text((tx + 12, cy + 5), chip, font=F(SANS_B, 16), fill=(255, 255, 255))

    # ---- tile grid 3 x 2 ----
    tw, th, gap = 312, 242, 16
    gx, gy = 28, 398
    for i, t in enumerate(cfg["tiles"]):
        cx = gx + (i % 3) * (tw + gap)
        cy = gy + (i // 3) * (th + gap)
        d.rectangle([cx, cy, cx + tw, cy + th], fill=(255, 255, 255), outline=LINE, width=2)
        SCENES[t["scene"]](d, (cx + 2, cy + 2, cx + tw - 2, cy + 112))
        d.line([cx, cy + 112, cx + tw, cy + 112], fill=LINE, width=2)
        d.text((cx + 12, cy + 122), t["kicker"], font=F(SANS_B, 13), fill=RED)
        y = para(d, cx + 12, cy + 142, t["headline"], F(SERIF, 18), tw - 24, INK, leading=22)
        para(d, cx + 12, y + 4, t["body"], F(SANS, 12), tw - 24, (60, 62, 66), leading=14)

    # ---- numbers strip ----
    ny = 906
    d.rectangle([28, ny, 996, ny + 56], fill=NAVY)
    x = 36
    for num, label in cfg["numbers"]:
        d.text((x, ny + 12), num, font=F(SERIF, 24), fill=GOLD)
        nw = d.textlength(num, font=F(SERIF, 24))
        para(d, x + nw + 10, ny + 9, label, F(SANS, 12), 128, (225, 228, 235), leading=14)
        x += 238
    # ---- also + footer ----
    para(d, 28, 970, cfg["also"], F(SANS_B, 13), 968, (60, 62, 66), leading=16)
    d.line([28, 998, 996, 998], fill=LINE, width=1)
    d.text((28, 1004), cfg["sources"], font=F(SANS, 12), fill=GREY)

    img.save(out_path, "PNG", optimize=True)
    print("wrote", out_path, os.path.getsize(out_path), "bytes")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
