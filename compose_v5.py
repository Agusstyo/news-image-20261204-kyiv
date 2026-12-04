#!/usr/bin/env python3
"""Compose the 4 December 2026 'World in One Day' front page (v5).

v5 = v1/v3 breadth + v4 visuals. Restores the full 46-story set
(China humanoid-robot rules, Colombia exports +19.1%, Turkey quake 5.5
Çorum, France eight reactors — v3 texts, facts unchanged) while
keeping v4's dawn Kyiv hero with 45pt headline, all 25 scene pairings,
red stat cells, map, markets strip, timeline footer and verb-led
headlines. The 46th-story space is funded by layout tightening, not
dropped stories: side thumbs 92px wide with adaptive heights matched
to their text (52-66px, so long-text panels get larger images free),
story pad 4, section bars 15px, grid raised to y=372, and capped
slack distribution so columns end evenly. Three muddy scenes
regenerated for thumbnail legibility (Capitol+archive boxes for the
Epstein-files bill, ultra-Orthodox men + Israeli flags for the draft
deal, single glowing AI chip for the Nvidia probe). Summaries tightened
to single measured lines where a same-fact wording fits (no orphan
words, every number kept). Deterministic: fixed focal crops, exact
measured-height column balance with asserts, no randomness. Output
entry.png 1024x1024, palette-quantized <= 1 MiB.
"""
import itertools
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(HERE, "..", "news-image-20261204-scenes")
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
MARGIN = 10
GUTTER = 8
INK = (16, 16, 18)
PAPER = (250, 248, 243)
GREY = (66, 66, 70)
RED = (178, 24, 32)
DARKRED = (122, 16, 22)
WHITE = (255, 255, 255)
RULE = (208, 202, 192)

F_LIB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
F_CB = "/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf"
F_C = "/usr/share/fonts/truetype/noto/NotoSans-Condensed.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F_MAST = font(F_LIB, 41)
F_MASTSUB = font(F_CB, 15)
F_LEAD = font(F_LIB, 45)
F_LEADSUB = font(F_CB, 16)
F_TAG = font(F_CB, 14)
F_RAILH = font(F_CB, 16)
F_STATV = font(F_CB, 17)
F_STATL = font(F_C, 10)
F_SECT = font(F_CB, 14)
F_HEAD = font(F_CB, 15)
F_SUM = font(F_C, 11)
F_CAP = font(F_C, 11)
F_FOOT = font(F_CB, 11)
F_MAP = font(F_CB, 9)
F_MKT = font(F_CB, 12)

HLH = 15    # headline line height
SLH = 11    # summary line height
FULL_THUMB_H = 70
SIDE_THUMB_W = 92
SIDE_THUMB_MIN_H = 52
SIDE_THUMB_MAX_H = 66
SIDE_GAP = 5
STORY_PAD = 4
BAR_H = 15
BAR_GAP = 2
SECT_GAP = 4
GY = 372
assert SIDE_THUMB_W >= 88


def cover(im, w, h, fx=0.5, fy=0.5):
    """Crop image to fill w x h; fx/fy pick the focal point (0..1)."""
    im = im.convert("RGB")
    s = max(w / im.width, h / im.height)
    nw, nh = round(im.width * s), round(im.height * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = min(max(round((nw - w) * fx), 0), nw - w)
    y = min(max(round((nh - h) * fy), 0), nh - h)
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
# (headline, summary, scene-or-None, full_width_thumb, focal_y)
RAIL = [
    ("Miami talks: Witkoff meets Ukrainians",
     "Trump envoys press Kyiv after Kremlin visit", "miami", False, 0.4),
    ("EU taps frozen Russian assets: €90bn",
     "Brussels plan would fund Kyiv war effort", "eu-loan", False, 0.45),
    ("91 nations: return Ukraine's children",
     "UN vote: Russia and 11 allies against", None, False, 0.5),
]

SECTIONS = [
    ("EUROPE", [
        ("Spain's PP and Vox open government talks",
         "Feijóo seeks post-Sánchez majority", "spain", False, 0.4),
        ("Berlin summons Russian envoy over embassy",
         "Pistorius: Kyiv strikes 'unacceptable'", None, False, 0.5),
        ("Germany fields first Arrow shield in Europe",
         "System built to stop Oreshnik missiles", "arrow", False, 0.4),
        ("Chernihiv, Kharkiv hit in overnight barrage",
         "88 drones launched; 76 downed, Kyiv says", None, False, 0.5),
        ("OSCE ministers meet in Lugano on Ukraine",
         "57 delegations press for accountability", None, False, 0.5),
        ("France to approve eight new reactors",
         "Macron set to sign EPR2 launch Dec 8", None, False, 0.5),
    ]),
    ("EAST ASIA", [
        ("Japan scrambles jets as China patrols",
         "H-6 bomber and Y-9s over East China Sea", "jets", False, 0.4),
        ("Kim Jong Un heads home from Beijing",
         "Tianjin boat trip ends state visit", "kimtrain", False, 0.4),
        ("Japan, Philippines, Australia deepen defence pact",
         "Tokyo to supply radars, drones, maybe ships", None, False, 0.5),
        ("China moves to stop humanoid-robot deception",
         "New rules target fake-people marketing", None, False, 0.5),
    ]),
    ("MIDDLE EAST", [
        ("Fifth tanker mined in Strait of Hormuz",
         "LNG ship Glasgow struck; Brent near $94", "hormuz", True, 0.45),
        ("Gaza storm floods 20,000 tents",
         "Winter rain kills child, 5, in camps", "gaza", False, 0.4),
        ("Eisenkot strikes draft deal with ultra-Orthodox",
         "Rabbis hold key to government without Netanyahu", "knesset-v5", False, 0.35),
        ("Hezbollah crowds clash at PM's office",
         "Army wires off Dahiyeh after clashes", "hezbollah", False, 0.4),
        ("Trump clears Syria for US arms aid",
         "Sharaa eligible ahead of Israel security deal", None, False, 0.5),
        ("Iran: blockade means no Gulf oil exports",
         "Tehran threatens energy flows if US blockade holds", "iran-blockade", False, 0.45),
    ]),
    ("AFRICA", [
        ("UAE quits Sudan peace Quad",
         "Khartoum welcomes exit; Rubio seeks 90-day truce", "sudan", False, 0.4),
        ("UN seeks $2.8bn as Horn famine looms",
         "19 million Sudanese face hunger, Guterres warns", None, False, 0.5),
        ("100 feared dead on migrant boat off Senegal",
         "Second Atlantic disaster in 2 days", "boat", False, 0.45),
        ("Nigeria reprisals kill 52 in Borgu",
         "Two days of attacks in Niger State", "nigeria", False, 0.4),
        ("Congo starts Ebola vaccinations",
         "12,254 Bundibugyo cases in Ituri", "ebola", False, 0.4),
    ]),
    ("NORTH AMERICA", [
        ("Bitcoin crashes below $53,000",
         "Quantum fears spark rout; $51,911, lowest since 2024", "bitcoin", True, 0.45),
        ("Epstein files bill lands on Trump's desk",
         "House 419-4; Senate backs victims' suits", "fed-v5", False, 0.45),
        ("Trump: Warsh praised economy, now cut rates",
         "Fed seen hiking Dec 9 despite White House push", None, False, 0.5),
        ("US jobs report due today",
         "Payrolls seen +90,000; jobless claims at 57-year low", None, False, 0.5),
        ("DOJ subpoenas Nvidia in chip-smuggling probe",
         "Servers reaching Chinese firms", "nvidia-v5", False, 0.5),
        ("Huang grilled by Senate on China chips",
         "Nvidia chief faces export-curb questions", None, False, 0.5),
    ]),
    ("LATIN AMERICA", [
        ("González prepares return to Venezuela",
         "González to end his Spain exile", "venezuela", False, 0.4),
        ("Venezuela puts quake rebuild at $21.95bn",
         "UN-backed estimate for recovery", None, False, 0.5),
        ("Gangs expand across Brazilian Amazon",
         "Crime groups spread town by town", None, False, 0.5),
        ("El Salvador tries 563 gang suspects",
         "Mass Barrio 18 trial opens", None, False, 0.5),
        ("Colombia exports jump 19.1%",
         "Fuel sales surge 44.8% in October", None, False, 0.5),
    ]),
    ("SOUTH ASIA", [
        ("India passes women's reservation bills",
         "Rajya Sabha votes 177-65 for delimitation", None, False, 0.5),
        ("Nepal flood toll hits 5,366",
         "Nearly 4,000 missing declared dead", "nepal-flood", False, 0.45),
        ("Hasina delays Bangladesh return",
         "Ex-PM now vows return by Dec 31", None, False, 0.5),
    ]),
    ("OCEANIA", [
        ("El Niño leaves 55,000 Fijians short of water",
         "Dry spell deepens water crisis", "fiji-water", False, 0.4),
        ("Australia rate at 4.85% after November hike",
         "RBA holds firm as inflation runs 4.9%", None, False, 0.5),
        ("Five-nation naval drill opens in Subic Bay",
         "Japan joins Sama-Sama exercise to Dec 4", None, False, 0.5),
    ]),
    ("PLANET & SPORT", [
        ("Record El Niño peaks over Pacific",
         "Pacific +3.7°C; WMO warns into 2027", "elnino", True, 0.45),
        ("Sindarov leads Gukesh 5-3",
         "Game 8 drawn; champion must chase in Game 9 today", "chess", False, 0.4),
        ("F1 finale opens in Abu Dhabi",
         "Practice today; Antonelli champion, McLaren-Red Bull tied", "f1", False, 0.4),
        ("Turkey quake: 5.5 hits Çorum",
         "No major damage reported, agency says", None, False, 0.5),
    ]),
]

# (value, label) cells for the casualty rail — red values, as v4
STATS = [
    ("13 dead", "Kyiv, 2 days"),
    ("5 dead", "Oazis mall, 31 hurt"),
    ("33 dead", "Ukraine, 3 days, 124 hurt"),
    ("88 drones", "76 downed overnight"),
]

TIMELINE = [
    "00:14 Tokyo scrambles jets",
    "08:50 Kyiv mourning begins",
    "09:30 F1 practice, Abu Dhabi",
    "12:30 Miami talks",
    "15:00 US jobs report",
    "Dec 5 Fort Hood execution",
]


def side_text_h(d, head, summ, colw):
    tw = colw - SIDE_THUMB_W - SIDE_GAP
    return (len(wrap(d, head, F_HEAD, tw)) * HLH
            + len(wrap(d, summ, F_SUM, tw)) * SLH)


def side_thumb_h(text_h):
    """Adaptive side-thumb height: match the text block so long-text
    panels get a taller image at zero extra column cost."""
    return min(max(SIDE_THUMB_MIN_H, text_h), SIDE_THUMB_MAX_H)


def story_height(d, story, colw):
    head, summ, scene, full, _fy = story
    if scene and full:
        th = len(wrap(d, head, F_HEAD, colw)) * HLH
        ts = len(wrap(d, summ, F_SUM, colw)) * SLH
        return FULL_THUMB_H + 3 + th + ts + STORY_PAD
    if scene:
        text_h = side_text_h(d, head, summ, colw)
        return max(side_thumb_h(text_h), text_h) + STORY_PAD
    th = len(wrap(d, head, F_HEAD, colw)) * HLH
    ts = len(wrap(d, summ, F_SUM, colw)) * SLH
    return th + ts + STORY_PAD


def section_height(d, section, colw):
    _, stories = section
    return BAR_H + BAR_GAP + sum(story_height(d, s, colw) for s in stories)


def draw_story(img, d, story, x, y, colw):
    head, summ, scene, full, fy = story
    if scene and full:
        img.paste(cover(load_scene(scene), colw, FULL_THUMB_H, fy=fy), (x, y))
        d = ImageDraw.Draw(img)
        ty = y + FULL_THUMB_H + 3
        for ln in wrap(d, head, F_HEAD, colw):
            d.text((x, ty), ln, font=F_HEAD, fill=INK)
            ty += HLH
        for ln in wrap(d, summ, F_SUM, colw):
            d.text((x, ty), ln, font=F_SUM, fill=GREY)
            ty += SLH
        return d, ty + STORY_PAD
    if scene:
        thumb_h = side_thumb_h(side_text_h(d, head, summ, colw))
        img.paste(cover(load_scene(scene), SIDE_THUMB_W, thumb_h, fy=fy),
                  (x, y + 1))
        d = ImageDraw.Draw(img)
        tx = x + SIDE_THUMB_W + SIDE_GAP
        tw = colw - SIDE_THUMB_W - SIDE_GAP
        ty = y
        for ln in wrap(d, head, F_HEAD, tw):
            d.text((tx, ty), ln, font=F_HEAD, fill=INK)
            ty += HLH
        for ln in wrap(d, summ, F_SUM, tw):
            d.text((tx, ty), ln, font=F_SUM, fill=GREY)
            ty += SLH
        return d, max(y + thumb_h, ty) + STORY_PAD
    ty = y
    for ln in wrap(d, head, F_HEAD, colw):
        d.text((x, ty), ln, font=F_HEAD, fill=INK)
        ty += HLH
    for ln in wrap(d, summ, F_SUM, colw):
        d.text((x, ty), ln, font=F_SUM, fill=GREY)
        ty += SLH
    return d, ty + STORY_PAD


def draw_section(img, d, section, x, y, colw):
    name, stories = section
    d.rectangle([x, y, x + colw, y + BAR_H], fill=DARKRED)
    d.text((x + 6, y + 1), f"{name} · {len(stories)}", font=F_SECT, fill=WHITE)
    y += BAR_H + BAR_GAP
    for i, s in enumerate(stories):
        if i:
            d.line([x, y - 2, x + colw, y - 2], fill=RULE, width=1)
        d, y = draw_story(img, d, s, x, y, colw)
    return d, y


def draw_map(d, x, y, w, h):
    """Stylised Ukraine outline with labelled city dots."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 240, 236), outline=(150, 150, 150))
    pts = [(0.04, 0.30), (0.10, 0.18), (0.22, 0.16), (0.30, 0.24),
           (0.40, 0.14), (0.52, 0.10), (0.62, 0.16), (0.74, 0.12),
           (0.86, 0.20), (0.96, 0.30), (0.92, 0.42), (0.84, 0.50),
           (0.86, 0.62), (0.78, 0.72), (0.68, 0.70), (0.60, 0.80),
           (0.50, 0.74), (0.40, 0.78), (0.30, 0.70), (0.20, 0.72),
           (0.12, 0.60), (0.06, 0.46)]
    poly = [(x + px * w, y + py * h) for px, py in pts]
    d.polygon(poly, fill=(214, 226, 205), outline=(110, 125, 105))
    cities = [
        ("Kyiv", 0.46, 0.34, -30, 4),
        ("Obolon", 0.47, 0.16, -46, -7),
        ("Chernihiv", 0.56, 0.18, 7, -7),
        ("Kharkiv", 0.78, 0.30, 7, -5),
        ("Zaporizhzhia", 0.68, 0.64, -76, -3),
    ]
    for name, px, py, dx, dy in cities:
        cx, cy = x + px * w, y + py * h
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
        d.text((cx + dx, cy + dy), name, font=F_MAP, fill=INK)


def balance(heights, ncols=4):
    """Exact partition of sections into columns minimising the tallest
    column (measured heights + inter-section gaps). Deterministic."""
    best = None
    for assign in itertools.product(range(ncols), repeat=len(heights)):
        cols = [0] * ncols
        cnt = [0] * ncols
        for i, a in enumerate(assign):
            cols[a] += heights[i]
            cnt[a] += 1
        cols = [c + SECT_GAP * (n - 1) if n else 0 for c, n in zip(cols, cnt)]
        m = max(cols)
        if best is None or m < best[0]:
            best = (m, cols, assign)
    return best


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    n_stories = 1 + len(RAIL) + sum(len(s[1]) for s in SECTIONS)
    n_scenes = 1 + sum(1 for s in RAIL if s[2]) + \
        sum(1 for sec in SECTIONS for s in sec[1] if s[2])
    print(f"stories={n_stories} scenes={n_scenes} regions={len(SECTIONS) + 1}")
    assert n_stories == 46 and n_scenes == 25, (n_stories, n_scenes)

    # ---- masthead
    d.rectangle([0, 0, W, 76], fill=INK)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=F_MAST)
    d.text(((W - tw) / 2, 4), title, font=F_MAST, fill=WHITE)
    sub = f"Friday 4 December 2026  ·  {n_stories} stories · 10 regions · {n_scenes} scenes"
    sw = d.textlength(sub, font=F_MASTSUB)
    assert sw <= W - 40, f"masthead subline too wide: {sw}"
    d.text(((W - sw) / 2, 52), sub, font=F_MASTSUB, fill=(225, 225, 225))
    d.rectangle([0, 76, W, 81], fill=RED)

    # ---- lead block (top-left): dawn Kyiv hero, 45pt headline, as v4
    LX, LY, LW, LH = MARGIN, 86, 640, 262
    lead = cover(load_scene("kyiv-hero"), LW, LH, fx=0.5, fy=0.80)
    grad = Image.new("L", (1, LH), 0)
    for i in range(LH):
        grad.putpixel((0, i), int(215 * max(0.0, (i - LH * 0.46) / (LH * 0.54))))
    black = Image.new("RGB", (LW, LH), (0, 0, 0))
    lead = Image.composite(black, lead, grad.resize((LW, LH)))
    img.paste(lead, (LX, LY))
    d = ImageDraw.Draw(img)
    tag = "LEAD STORY"
    tagw = d.textlength(tag, font=F_TAG) + 16
    d.rectangle([LX + 12, LY + LH - 128, LX + 12 + tagw, LY + LH - 106], fill=RED)
    d.text((LX + 20, LY + LH - 124), tag, font=F_TAG, fill=WHITE)
    d.text((LX + 12, LY + LH - 102), "KYIV MOURNS ITS DEAD", font=F_LEAD, fill=WHITE)
    d.text((LX + 12, LY + LH - 50),
           "Flags half-mast after third day of strikes · mall toll rises",
           font=F_LEADSUB, fill=(242, 242, 242))
    chipx = LX + 12
    for chip in ("13 dead", "124 hurt", "88 drones"):
        cw = d.textlength(chip, font=F_TAG) + 18
        d.rectangle([chipx, LY + LH - 28, chipx + cw, LY + LH - 7], fill=RED)
        d.text((chipx + 9, LY + LH - 25), chip, font=F_TAG, fill=WHITE)
        chipx += cw + 8
    # one-line lead caption under the photo
    d.text((LX, LY + LH + 3),
           "Kyiv began two days of mourning on Friday as rescuers cleared the "
           "Oazis mall, hit in a third straight night of strikes.",
           font=F_CAP, fill=GREY)

    # ---- right rail: red casualty cells, map, illustrated stories
    RX, RW = LX + LW + 12, W - MARGIN - (LX + LW + 12)
    ry = LY
    d.rectangle([RX, ry, RX + RW, ry + 22], fill=INK)
    d.text((RX + 7, ry + 2), "UKRAINE UNDER FIRE", font=F_RAILH, fill=WHITE)
    ry += 26
    cellw = RW // 4
    for i, (val, lab) in enumerate(STATS):
        cx = RX + i * cellw
        d.text((cx, ry), val, font=F_STATV, fill=RED)
        ly = ry + 18
        for ln in wrap(d, lab, F_STATL, cellw - 4):
            d.text((cx, ly), ln, font=F_STATL, fill=INK)
            ly += 11
    ry += 44
    draw_map(d, RX, ry, RW, 56)
    ry += 60
    for s in RAIL:
        d, ry = draw_story(img, d, s, RX, ry, RW)
    ry += 2
    d.line([RX, ry, RX + RW, ry], fill=RED, width=2)
    ry += 2
    print("rail ends at", ry)
    assert ry <= GY - 6, f"rail overflow: rail ends {ry} > {GY - 6}"

    # ---- 4-column grid, exact measured-height balance + slack spread
    FOOT_Y = H - 26
    GRID_BOT = FOOT_Y - 16
    avail = GRID_BOT - GY
    colw = (W - 2 * MARGIN - 3 * GUTTER) // 4
    heights = [section_height(d, s, colw) for s in SECTIONS]
    for s, hgt in zip(SECTIONS, heights):
        print(f"section {s[0]}: {hgt}")
    tallest, colh, assign = balance(heights)
    cols = [[], [], [], []]
    for i, a in enumerate(assign):
        cols[a].append(SECTIONS[i])
    order = {s[0]: i for i, s in enumerate(SECTIONS)}
    for i in range(4):
        cols[i].sort(key=lambda s: order[s[0]])
    print("column heights:", colh, "available:", avail,
          "slack:", [avail - c for c in colh])
    assert tallest <= avail, f"grid overflow: tallest {tallest} > avail {avail}"
    for i in range(4):
        x = MARGIN + i * (colw + GUTTER)
        n = len(cols[i])
        # spread part of the slack into inter-section gaps (cap +10px
        # each, keep >=6px clear above the markets strip)
        extra = 0
        if n > 1:
            extra = min(10, max(0, (avail - colh[i] - 6) // (n - 1)))
        gap = SECT_GAP + extra
        y = GY
        for j, s in enumerate(cols[i]):
            d, y = draw_section(img, d, s, x, y, colw)
            if j < n - 1:
                y += gap
        print(f"col {i} ends at {y} (grid bottom {GRID_BOT}, gap {gap})")
        assert y <= GRID_BOT, f"col {i} overflow: ends {y} > {GRID_BOT}"
        if i < 3:
            d.line([x + colw + GUTTER // 2, GY, x + colw + GUTTER // 2, GRID_BOT - 4],
                   fill=RULE, width=1)

    # ---- thin markets strip above the timeline footer
    d.rectangle([0, GRID_BOT, W, FOOT_Y], fill=(236, 232, 222))
    d.line([0, GRID_BOT, W, GRID_BOT], fill=RED, width=2)
    mkt = ("MARKETS   BTC $51,911 -12.7% · Brent ~$94 · Fed 3.75-4.00% · "
           "Yen 160 · Liquidations $2.64bn")
    mw = d.textlength(mkt, font=F_MKT)
    assert mw <= W - 20, f"markets strip too wide: {mw}"
    d.text(((W - mw) / 2, GRID_BOT + 2), mkt, font=F_MKT, fill=INK)

    # ---- footer timeline, single row
    d.rectangle([0, FOOT_Y, W, H], fill=INK)
    tx = MARGIN
    ty = FOOT_Y + 7
    d.text((tx, ty), "DEC 4 TIMELINE (UTC)", font=F_FOOT, fill=RED)
    tx += d.textlength("DEC 4 TIMELINE (UTC)", font=F_FOOT) + 18
    for item in TIMELINE:
        d.text((tx, ty), item, font=F_FOOT, fill=WHITE)
        tx += d.textlength(item, font=F_FOOT) + 18
    print("timeline ends at x", tx - 18)
    assert tx - 18 <= W - MARGIN, f"timeline overflow: ends {tx - 18}"

    # ---- quantize to <= 1 MiB, deterministic
    size = None
    for colors in (256, 224, 192, 160, 128):
        q = img.quantize(colors=colors, method=Image.MEDIANCUT)
        q.save(OUT, optimize=True)
        size = os.path.getsize(OUT)
        print(f"colors={colors} bytes={size}")
        if size <= 1048576:
            break
    assert size is not None and size <= 1048576, f"output too large: {size}"
    os.chmod(OUT, 0o644)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
