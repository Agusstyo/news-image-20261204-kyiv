#!/usr/bin/env python3
"""Compose the 4 December 2026 'World in One Day' newspaper front page.

Deterministic: fixed crops, no randomness. Output entry.png 1024x1024,
palette-quantized to <= 1 MiB.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(HERE, "..", "news-image-20261204-scenes")
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
MARGIN = 12
INK = (18, 18, 20)
PAPER = (250, 248, 243)
GREY = (92, 92, 96)
RED = (178, 24, 32)
DARKRED = (122, 16, 22)
WHITE = (255, 255, 255)

F_LIB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
F_CB = "/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf"
F_C = "/usr/share/fonts/truetype/noto/NotoSans-Condensed.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F_MAST = font(F_LIB, 40)
F_MASTSUB = font(F_CB, 15)
F_LEAD = font(F_LIB, 37)
F_LEADSUB = font(F_CB, 15)
F_TAG = font(F_CB, 13)
F_RAILH = font(F_CB, 17)
F_STAT = font(F_C, 12)
F_STATB = font(F_CB, 12)
F_SECT = font(F_CB, 14)
F_HEAD = font(F_CB, 13)
F_SUM = font(F_C, 11)
F_FOOT = font(F_CB, 11)
F_MAP = font(F_CB, 10)
F_MKT = font(F_CB, 12)

HLH = 14   # headline line height
SLH = 12   # summary line height


def cover(im, w, h):
    """Center-crop image to fill w x h."""
    im = im.convert("RGB")
    s = max(w / im.width, h / im.height)
    nw, nh = round(im.width * s), round(im.height * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - w) // 2
    y = (nh - h) // 2
    return im.crop((x, y, x + w, y + h))


def load_scene(name):
    return Image.open(os.path.join(SCENES, name + ".jpg"))


def wrap(d, text, fnt, maxw):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=fnt) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- story data
# (headline, summary, scene-or-None, full_width_thumb)
RAIL = [
    ("Miami talks: Witkoff meets Ukrainians",
     "Trump envoys press Kyiv after Kremlin visit", "miami", True),
    ("EU offers €90bn from frozen Russian assets",
     "Brussels plan would fund Kyiv war effort", None, False),
    ("91 nations demand return of Ukrainian children",
     "UN vote: Russia and 11 allies against", None, False),
]

SECTIONS = [
    ("EUROPE", [
        ("Spain's PP and Vox open government talks",
         "Feijóo seeks majority after Sánchez fall", "spain", False),
        ("Germany summons Russian envoy over embassy",
         "Pistorius: Kyiv strikes 'unacceptable'", None, False),
        ("Germany fields first Arrow shield in Europe",
         "System built to stop Oreshnik missiles", "arrow", False),
        ("Chernihiv, Kharkiv hit in overnight barrage",
         "88 drones launched; 76 downed", None, False),
        ("OSCE ministers meet in Lugano on Ukraine",
         "57 delegations press for accountability", None, False),
        ("France to approve eight new reactors",
         "Macron set to sign EPR2 launch Dec 8", None, False),
        ("Norway Labour axes Nobel committee chief",
         "Move days before peace prize ceremony", None, False),
    ]),
    ("EAST ASIA", [
        ("Japan scrambles jets as China patrols",
         "H-6 bomber and Y-9s over East China Sea", "jets", False),
        ("Kim Jong Un heads home from Beijing",
         "State visit ends with Tianjin boat trip", "kimtrain", False),
        ("China moves to stop humanoid-robot deception",
         "New rules target fake-people marketing", None, False),
        ("Japan, Philippines, Australia deepen defence pact",
         "Tokyo to supply radars, drones, maybe ships", None, False),
    ]),
    ("MIDDLE EAST", [
        ("Fifth tanker hits mine in Strait of Hormuz",
         "LNG ship Glasgow struck; Brent near $94", "hormuz", True),
        ("Gaza storm floods 20,000 tents",
         "Child, 5, dies as winter rain hits camps", "gaza", False),
        ("Eisenkot strikes draft deal with ultra-Orthodox",
         "Key to govt without Netanyahu", "knesset", False),
        ("Hezbollah crowds stone PM office guards",
         "Army wires off Dahiyeh after clashes", None, False),
        ("Trump clears Syria for US arms aid",
         "Sharaa eligible ahead of Israel deal", None, False),
        ("US warns Kuwait over Houthi, Iran threats",
         "New alerts after Riyadh debris strike", None, False),
        ("Iran threatens Gulf energy if blockade holds",
         "Tehran: no oil exports under US blockade", None, False),
    ]),
    ("AFRICA", [
        ("UAE quits Sudan peace Quad",
         "Khartoum welcomes exit; Rubio seeks 90-day truce", "sudan", False),
        ("UN seeks $2.8bn as Horn famine looms",
         "Guterres: 19m Sudanese face hunger", None, False),
        ("100 feared dead on Senegal migrant boat",
         "Second Atlantic disaster in two days", "boat", True),
        ("52 killed in Nigeria Borgu reprisals",
         "Two days of attacks in Niger State", None, False),
        ("Congo gives first Ebola vaccine doses",
         "Bundibugyo cases reach 12,254 in Ituri", None, False),
    ]),
    ("NORTH AMERICA", [
        ("Bitcoin crashes below $53,000",
         "Quantum fears spark rout; $51,911, lowest since 2024", "bitcoin", True),
        ("Epstein files bill lands on Trump's desk",
         "House 419-4; Senate backs victims' suits", "fed", False),
        ("Trump: Warsh praised economy, now cut rates",
         "Fed seen hiking Dec 9 despite push", None, False),
        ("US jobs report due today",
         "Payrolls seen +90,000; claims at 57-year low", None, False),
        ("DOJ subpoenas Nvidia in chip-smuggling probe",
         "Servers reaching Chinese firms probed", "nvidia", False),
        ("Huang grilled by Senate on China chips",
         "Nvidia chief faces export-curb questions", None, False),
        ("Trump signs affordability act",
         "Permits cut to 2 years; data centres pay grid costs", None, False),
    ]),
    ("LATIN AMERICA", [
        ("González prepares return to Venezuela",
         "To end Spain exile", "venezuela", False),
        ("Venezuela puts quake rebuild at $21.95bn",
         "UN-backed estimate for recovery", None, False),
        ("Gangs expand across Brazilian Amazon",
         "Crime groups spread town by town", None, False),
        ("El Salvador tries 563 gang suspects",
         "Mass Barrio 18 trial opens", None, False),
        ("Colombia exports jump 19.1%",
         "Fuel sales surge 44.8% in October", None, False),
        ("Argentina poverty hits 43.4%",
         "Third-quarter rate rises, data show", None, False),
    ]),
    ("SOUTH ASIA", [
        ("India passes women's reservation bills",
         "Rajya Sabha votes 177-65 for delimitation", None, False),
        ("Nepal flood toll jumps to 5,366",
         "Nearly 4,000 missing declared dead", None, False),
        ("Hasina delays Bangladesh return",
         "Ex-PM now vows return by Dec 31", None, False),
    ]),
    ("OCEANIA", [
        ("Fiji water crisis as El Niño bites",
         "55,000 hit by shortages", None, False),
        ("Australia rate at 4.85% after November hike",
         "RBA holds firm as inflation runs 4.9%", None, False),
        ("Five-nation naval drill opens in Subic Bay",
         "Japan joins Sama-Sama exercise to Dec 4", None, False),
    ]),
    ("PLANET & SPORT", [
        ("Strongest El Niño on record peaks",
         "Pacific +3.7°C; WMO warns into 2027", "elnino", True),
        ("Sindarov leads Gukesh 5-3",
         "Game 8 drawn; champion must chase in Game 9 today", "chess", False),
        ("F1 finale opens in Abu Dhabi",
         "Practice today; Antonelli champion, McLaren-Red Bull tied", "f1", False),
        ("Turkey quake: 5.5 hits Çorum",
         "No major damage reported, agency says", None, False),
    ]),
]

STATS = [
    ("Kyiv", "13 dead in 2 days"),
    ("Oazis mall", "5 dead · 31 hurt"),
    ("Ukraine, 3 days", "33 dead · 124 hurt"),
    ("88 drones overnight", "76 downed"),
]

TIMELINE = [
    "00:14 Tokyo scrambles jets",
    "08:50 Kyiv mourning begins",
    "09:30 F1 practice, Abu Dhabi",
    "12:30 Miami talks",
    "15:00 US jobs report",
    "Dec 5 Fort Hood execution",
]

FULL_THUMB_H = 76
SIDE_THUMB_W, SIDE_THUMB_H = 96, 58
STORY_PAD = 1
BAR_H = 16


def story_height(d, story, colw, fh=FULL_THUMB_H, sh=SIDE_THUMB_H):
    head, summ, scene, full = story
    if scene and full:
        th = len(wrap(d, head, F_HEAD, colw)) * HLH
        ts = len(wrap(d, summ, F_SUM, colw)) * SLH
        return fh + 3 + th + ts + STORY_PAD
    if scene:
        tw = colw - SIDE_THUMB_W - 6
        th = len(wrap(d, head, F_HEAD, tw)) * HLH
        ts = len(wrap(d, summ, F_SUM, tw)) * SLH
        return max(sh, th + ts) + STORY_PAD
    th = len(wrap(d, head, F_HEAD, colw)) * HLH
    ts = len(wrap(d, summ, F_SUM, colw)) * SLH
    return th + ts + STORY_PAD


def section_height(d, section, colw, fh=FULL_THUMB_H, sh=SIDE_THUMB_H):
    _, stories = section
    return BAR_H + 2 + sum(story_height(d, s, colw, fh, sh) for s in stories)


def draw_story(img, d, story, x, y, colw, fh=FULL_THUMB_H, sh=SIDE_THUMB_H):
    head, summ, scene, full = story
    if scene and full:
        img.paste(cover(load_scene(scene), colw, fh), (x, y))
        ty = y + fh + 3
        for ln in wrap(d, head, F_HEAD, colw):
            d.text((x, ty), ln, font=F_HEAD, fill=INK)
            ty += HLH
        for ln in wrap(d, summ, F_SUM, colw):
            d.text((x, ty), ln, font=F_SUM, fill=GREY)
            ty += SLH
        return ty + STORY_PAD
    if scene:
        img.paste(cover(load_scene(scene), SIDE_THUMB_W, sh), (x, y + 1))
        tx = x + SIDE_THUMB_W + 6
        tw = colw - SIDE_THUMB_W - 6
        ty = y
        for ln in wrap(d, head, F_HEAD, tw):
            d.text((tx, ty), ln, font=F_HEAD, fill=INK)
            ty += HLH
        for ln in wrap(d, summ, F_SUM, tw):
            d.text((tx, ty), ln, font=F_SUM, fill=GREY)
            ty += SLH
        return max(y + sh, ty) + STORY_PAD
    ty = y
    for ln in wrap(d, head, F_HEAD, colw):
        d.text((x, ty), ln, font=F_HEAD, fill=INK)
        ty += HLH
    for ln in wrap(d, summ, F_SUM, colw):
        d.text((x, ty), ln, font=F_SUM, fill=GREY)
        ty += SLH
    return ty + STORY_PAD


def draw_section(img, d, section, x, y, colw, fh=FULL_THUMB_H, sh=SIDE_THUMB_H):
    name, stories = section
    d.rectangle([x, y, x + colw, y + BAR_H], fill=DARKRED)
    d.text((x + 6, y + 1), f"{name} · {len(stories)}", font=F_SECT, fill=WHITE)
    y += BAR_H + 2
    for s in stories:
        y = draw_story(img, d, s, x, y, colw, fh, sh)
    return y


def draw_map(d, x, y, w, h):
    """Stylised Ukraine outline with labelled city dots."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 240, 236), outline=(150, 150, 150))
    # rough Ukraine polygon in unit space
    pts = [(0.04, 0.30), (0.10, 0.18), (0.22, 0.16), (0.30, 0.24),
           (0.40, 0.14), (0.52, 0.10), (0.62, 0.16), (0.74, 0.12),
           (0.86, 0.20), (0.96, 0.30), (0.92, 0.42), (0.84, 0.50),
           (0.86, 0.62), (0.78, 0.72), (0.68, 0.70), (0.60, 0.80),
           (0.50, 0.74), (0.40, 0.78), (0.30, 0.70), (0.20, 0.72),
           (0.12, 0.60), (0.06, 0.46)]
    poly = [(x + px * w, y + py * h) for px, py in pts]
    d.polygon(poly, fill=(214, 226, 205), outline=(110, 125, 105))
    cities = [
        ("Kyiv", 0.46, 0.30, -34, 6),
        ("Obolon", 0.47, 0.20, -38, -13),
        ("Chernihiv", 0.56, 0.16, 6, -5),
        ("Kharkiv", 0.78, 0.28, 6, -5),
        ("Zaporizhzhia", 0.68, 0.62, -74, 4),
    ]
    for name, px, py, dx, dy in cities:
        cx, cy = x + px * w, y + py * h
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
        d.text((cx + dx, cy + dy), name, font=F_MAP, fill=INK)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([0, 0, W, 84], fill=INK)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=F_MAST)
    d.text(((W - tw) / 2, 6), title, font=F_MAST, fill=WHITE)
    sub = "Friday 4 December 2026  ·  50 stories · 10 regions · 18 scenes"
    sw = d.textlength(sub, font=F_MASTSUB)
    d.text(((W - sw) / 2, 56), sub, font=F_MASTSUB, fill=(225, 225, 225))
    d.rectangle([0, 84, W, 89], fill=RED)

    # ---- lead block (top-left)
    LX, LY, LW, LH = MARGIN, 100, 600, 238
    lead = cover(load_scene("kyiv"), LW, LH)
    grad = Image.new("L", (1, LH), 0)
    for i in range(LH):
        grad.putpixel((0, i), int(215 * max(0.0, (i - LH * 0.42) / (LH * 0.58))))
    black = Image.new("RGB", (LW, LH), (0, 0, 0))
    lead = Image.composite(black, lead, grad.resize((LW, LH)))
    img.paste(lead, (LX, LY))
    d = ImageDraw.Draw(img)
    tag = "LEAD STORY"
    tagw = d.textlength(tag, font=F_TAG) + 14
    d.rectangle([LX + 10, LY + LH - 124, LX + 10 + tagw, LY + LH - 104], fill=RED)
    d.text((LX + 17, LY + LH - 121), tag, font=F_TAG, fill=WHITE)
    d.text((LX + 10, LY + LH - 100), "KYIV MOURNS ITS DEAD", font=F_LEAD, fill=WHITE)
    d.text((LX + 10, LY + LH - 56),
           "Flags half-mast after third day of strikes · mall toll rises",
           font=F_LEADSUB, fill=(240, 240, 240))
    # toll-chip row under the subline
    chipx = LX + 10
    for chip in ("13 dead", "124 hurt", "88 drones"):
        cw = d.textlength(chip, font=F_TAG) + 16
        d.rectangle([chipx, LY + LH - 30, chipx + cw, LY + LH - 10], fill=RED)
        d.text((chipx + 8, LY + LH - 27), chip, font=F_TAG, fill=WHITE)
        chipx += cw + 8
    # lead caption strip under the photo
    cy = LY + LH + 6
    d.text((LX, cy),
           "Kyiv began two days of mourning on Friday as rescuers cleared the Oazis mall,",
           font=F_SUM, fill=GREY)
    d.text((LX, cy + SLH),
           "hit in a third straight night of Russian strikes across Ukraine.",
           font=F_SUM, fill=GREY)

    # ---- right rail
    RX, RW = LX + LW + 12, W - MARGIN - (LX + LW + 12)
    ry = LY
    d.rectangle([RX, ry, RX + RW, ry + 22], fill=INK)
    d.text((RX + 7, ry + 2), "UKRAINE UNDER FIRE", font=F_RAILH, fill=WHITE)
    ry += 26
    # compact two-line casualty rail (same figures as STATS)
    d.text((RX, ry), "Kyiv 13 dead in 2 days · Oazis mall 5 dead · 31 hurt",
           font=F_STATB, fill=INK)
    ry += 14
    d.text((RX, ry), "Ukraine, 3 days: 33 dead · 124 hurt · 88 drones, 76 downed",
           font=F_STATB, fill=RED)
    ry += 17
    draw_map(d, RX, ry, RW, 66)
    ry += 70
    for s in RAIL:
        # rail is narrow: render its scene story with a side thumb so all
        # three rail stories fit above the grid
        if s[2] and s[3]:
            s = (s[0], s[1], s[2], False)
        ry = draw_story(img, d, s, RX, ry, RW)
        d = ImageDraw.Draw(img)
    ry += 3
    d.line([RX, ry, RX + RW, ry], fill=RED, width=2)
    d.text((RX, ry + 5),
           "Two days of mourning: Friday–Saturday · Oazis rescue ongoing",
           font=F_SUM, fill=GREY)
    ry += 20
    print("rail ends at", ry)

    # ---- 4-column grid, sections auto-balanced by measured height
    GY = LY + LH + 34
    FOOT_Y = H - 56
    GRID_BOT = FOOT_Y - 20   # markets strip sits between grid and footer
    avail = GRID_BOT - GY - 4
    colw = (W - 2 * MARGIN - 3 * 10) // 4
    heights = [(section_height(d, s, colw), s) for s in SECTIONS]
    cols = [[], [], [], []]
    colh = [0, 0, 0, 0]
    for hgt, s in sorted(heights, key=lambda t: -t[0]):
        i = colh.index(min(colh))
        cols[i].append(s)
        colh[i] += hgt + 2
    order = {s[0]: i for i, s in enumerate(SECTIONS)}
    for i in range(4):
        cols[i].sort(key=lambda s: order[s[0]])
    print("column heights:", colh, "available:", avail)
    # fill each column's slack with taller photos (measured, deterministic)
    col_thumbs = []
    for i in range(4):
        stories = [s for sec in cols[i] for s in sec[1]]
        n_full = sum(1 for s in stories if s[2] and s[3])
        n_side = sum(1 for s in stories if s[2] and not s[3])
        fh, sh = FULL_THUMB_H, SIDE_THUMB_H

        def col_height(fh_, sh_):
            return sum(section_height(d, sec, colw, fh_, sh_)
                       for sec in cols[i]) + 2 * len(cols[i])

        # grow thumbs until the measured column height fills the space
        for _ in range(40):
            slack = avail - col_height(fh, sh)
            if slack <= 4:
                break
            grew = False
            if n_full and fh < FULL_THUMB_H + 48:
                fh += 2
                grew = True
            if n_side and sh < SIDE_THUMB_H + 40:
                sh += 2
                grew = True
            if not grew:
                break
        # back off if the last step overshot
        while col_height(fh, sh) > avail and (fh > FULL_THUMB_H or sh > SIDE_THUMB_H):
            if sh > SIDE_THUMB_H:
                sh -= 1
            elif fh > FULL_THUMB_H:
                fh -= 1
        col_thumbs.append((fh, sh))
        print(f"col {i}: full_h={fh} side_h={sh} "
              f"final_height={col_height(fh, sh)} available={avail}")
    for i in range(4):
        x = MARGIN + i * (colw + 10)
        y = GY
        fh, sh = col_thumbs[i]
        for s in cols[i]:
            y = draw_section(img, d, s, x, y, colw, fh, sh) + 2
            d = ImageDraw.Draw(img)
        if i < 3:
            d.line([x + colw + 5, GY, x + colw + 5, GRID_BOT - 4],
                   fill=(205, 200, 192), width=1)

    # ---- markets strip above the timeline footer
    d.rectangle([0, GRID_BOT, W, FOOT_Y], fill=(236, 232, 222))
    d.line([0, GRID_BOT, W, GRID_BOT], fill=RED, width=2)
    mkt = ("MARKETS   BTC $51,911 -12.7% · Brent ~$94 · Fed 3.75-4.00% · "
           "Yen 160 · Liquidations $2.64bn")
    mw = d.textlength(mkt, font=F_MKT)
    d.text(((W - mw) / 2, GRID_BOT + 4), mkt, font=F_MKT, fill=INK)

    # ---- footer timeline
    d.rectangle([0, FOOT_Y, W, H], fill=INK)
    d.text((MARGIN, FOOT_Y + 5), "DEC 4 TIMELINE (UTC)", font=F_FOOT, fill=RED)
    tx = MARGIN
    ty = FOOT_Y + 24
    for item in TIMELINE:
        d.text((tx, ty), item, font=F_FOOT, fill=WHITE)
        tx += d.textlength(item, font=F_FOOT) + 18
        if tx > W - 180:
            tx = MARGIN
            ty += 16

    # ---- quantize to <= 1 MiB, deterministic
    for colors in (256, 224, 192, 160, 128):
        q = img.quantize(colors=colors, method=Image.MEDIANCUT)
        q.save(OUT, optimize=True)
        size = os.path.getsize(OUT)
        print(f"colors={colors} bytes={size}")
        if size <= 1048576:
            break
    os.chmod(OUT, 0o644)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
