#!/usr/bin/env python3
"""v7 front page for news-image-20261204: 32 sourced stories, 14 panels.

Layout: masthead, Kyiv hero band with stat strip, a 3-panel spine row
(Hormuz / Kim / US jobs), a "Friday in Numbers" strip, then three
newspaper columns grouped by section (Europe, Asia-Pacific, Middle
East, Africa, Americas, Planet & Sport). Every story carries a
"Source - date" line. All figures come from the verified 4 Dec slate.
Bodies are kept to two lines so the big panels keep their height.
"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(os.path.dirname(ROOT), "news-image-20261204-scenes")
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", ROOT)
W = H = 1024
MARGIN = 24
CONTENT_W = W - 2 * MARGIN          # 976
COL_W = 317
COL_GAP = 12
COL_X = [MARGIN + i * (COL_W + COL_GAP) for i in range(3)]

PAPER = (250, 247, 240)
INK = (20, 20, 20)
GREY = (85, 85, 85)
RED = (163, 31, 31)
NAVY = (18, 38, 74)
RULE = (190, 182, 168)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(round(size)))


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, s, fnt, max_w, max_lines=None):
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(" .,;:") + "..."
    return lines


def crop_to(path, w, h, focus_y=0.5, focus_x=0.5):
    """Cover-crop an image to w x h, centred on the focus point."""
    im = Image.open(path).convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = int(min(max((nw - w) * focus_x, 0), nw - w))
    y = int(min(max((nh - h) * focus_y, 0), nh - h))
    return im.crop((x, y, x + w, y + h))


# ---------------------------------------------------------------- stories
# panel: (headline, body, source_line, scene_file, focus_y)
# brief: (headline, body, source_line)
HORMUZ = ("TANKER STRUCK IN HORMUZ",
          "LNG carrier Glasgow hit leaving the strait on 2 Dec; crew "
          "safe. IRGC claims five tankers mined - unconfirmed. "
          "Brent $92.94.",
          "UKMTO - Reuters - 2-3 Dec", "hormuz-v7.jpg", 0.42)
KIM = ("KIM COMES HOME BY TRAIN",
       "Kim Jong Un reached Pyongyang at dawn Friday after four "
       "days in China - first such visit in 44 years, since 1982.",
       "KCNA via Reuters - 4 Dec", "kimtrain.jpg", 0.36)
JOBS = ("US JOBS REPORT DUE FRIDAY",
        "November payrolls land 08:30 ET; +90k jobs and 4.1% "
        "unemployment expected before the Fed's 9 Dec call. "
        "Claims: 181,000.",
        "Reuters/FactSet - US Labor Dept - 4 Dec", "jobs-v7.jpg", 0.40)

EUROPE_PANELS = [
    ("ITALY STRIKES: 11 CITIES MARCH",
     "Rail halted 21:00 Thu-21:00 Fri; marches in 11 cities for "
     "wages, pensions, healthcare and against rearmament.",
     "Ministry strike calendar - la Repubblica - 4 Dec",
     "italy-strike.jpg", 0.45),
]
EUROPE_BRIEFS = [
    ("EUROPE'S \u20ac112BN WEATHER BILL",
     "Extreme weather cost the EU \u20ac112bn in 2026 (0.66% of "
     "output): heat \u20ac58bn, drought \u20ac50bn, floods "
     "\u20ac4bn. France: \u20ac29bn.",
     "Communications Earth & Environment - 3 Dec"),
    ("TALKS MOVE TO MIAMI",
     "Witkoff and Kushner meet Ukraine's Umerov Friday; Russia's "
     "Dmitriev due Saturday. 38 lawmakers want Witkoff out.",
     "Reuters - House letter - 4 Dec"),
    ("RUSSIA: 'NO REPARATIONS'",
     "Moscow will pay no reparations toward the EU's \u20ac90bn "
     "Ukraine loan, Zakharova said 2 Dec. Brussels proposes "
     "\u20ac45bn more.",
     "Zakharova statement - European Commission - 2 Dec"),
    ("SPAIN'S RIGHT PLOTS POWER",
     "Feijoo (PP) and Abascal (Vox) met 2 Dec and formed a "
     "negotiating team; together they hold a majority. "
     "Government eyed 15-20 Jan.",
     "Spanish press reports - 2 Dec"),
    ("ISRAEL TESTS ARROW 4",
     "First flight tests of Arrow 4, next generation of the "
     "shield Germany is buying. Berlin's Arrow 3 anchors "
     "Sky Shield.",
     "Israeli defence reporting - 2 Dec"),
]

ASIA_PANELS = [
    ("KOSPI IN A BULL MARKET: +20.2%",
     "Kospi +20.2% in seven sessions, reclaiming 5,600 Friday; "
     "Samsung passed 205,000 won. Still ~40% below June's "
     "9,114.55 peak.",
     "Seoul Economic Daily - Korea Exchange - 4 Dec", "kospi.jpg", 0.30),
    ("DUTERTE TAKES THE STAND",
     "Sara Duterte testifies Friday on 817.87m pesos in "
     "unexplained wealth. Conviction needs 14 of 24 senators.",
     "Philippine News Agency - BusinessMirror - 4 Dec",
     "duterte.jpg", 0.46),
]
ASIA_BRIEFS = [
    ("PAPUA: 17 DEAD IN UNREST",
     "2 Dec violence killed 17 - 6 in Jayapura incl. a police "
     "officer, 11 in Paniai incl. six children - and burned "
     "~40 shops.",
     "AP - AFP - 2 Dec"),
    ("JAPAN SCRAMBLES JETS",
     "Fighters scrambled 2 Dec as a Chinese H-6 bomber and two "
     "Y-9s flew toward Okinawa. Scrambles: 442 Apr-Sep, up "
     "from 265.",
     "Japan Defence Ministry - 2 Dec"),
    ("INDIA VOTES A BIGGER PARLIAMENT",
     "Lok Sabha ceiling raised 550 to 850 seats (363-166), "
     "reserving 33% (~273 seats) for women. State ratification "
     "needed; target 2029.",
     "Parliamentary vote reports - 3 Dec"),
    ("NEPAL: 3,915 MISSING DECLARED DEAD",
     "Missing since the 26 Aug glacier collapse declared dead; "
     "toll 5,366 incl. 623 foreigners. Waiting period cut to "
     "six weeks.",
     "Nepal government announcement - 3 Dec"),
]

MEAST_PANELS = [
    ("MISSILE DEBRIS HITS RIYADH TOWER",
     "A Houthi cruise missile was intercepted ~01:59 on 3 Dec; "
     "debris struck an Olaya tower, injuring 4. Two more "
     "intercepted 1 Dec.",
     "Saudi Press Agency - Reuters - 3 Dec", "riyadh.jpg", 0.30),
    ("STORM FLOODS GAZA'S TENTS",
     "Storms since 2 Dec flooded 20,000+ tents at 67 sites; "
     "4,902 families hit. Samir, 5, drowned. 1.36m live in "
     "tents.",
     "Save the Children - Gaza health officials - 2-4 Dec",
     "gaza-v6.jpg", 0.48),
]
MEAST_BRIEFS = [
    ("500 PEACEKEEPERS HEAD FOR RAFAH",
     "Up to 500 personnel will deploy to Rafah within 60 days, "
     "commander Jeffers said 3 Dec. Mission: disarm Hamas.",
     "Reuters - 3 Dec"),
]

AFRICA_PANELS = [
    ("UAE QUITS SUDAN TALKS",
     "UAE left the Quad group on 2 Dec as Rubio pressed a "
     "60-90-day truce. 19.5m face crisis hunger; 14m "
     "displaced.",
     "US State Dept - IPC hunger analysis - 2 Dec", "sudan-v6.jpg", 0.50),
    ("100+ FEARED DEAD IN BOAT DISASTER",
     "176 survivors reached Nouadhibou. Official: 395 aboard, "
     "224 missing - unconfirmed. IOM records 4 deaths.",
     "IOM - local officials - 1-2 Dec", "boat-v6.jpg", 0.48),
]
AFRICA_BRIEFS = [
    ("52+ KILLED IN NIGERIA ATTACKS",
     "Gunmen hit Kambari villages 30 Nov-1 Dec, burning ~200 "
     "homes. AFP-cited report: 52+ dead; Reuters sources: 40+.",
     "AFP - Reuters - 2-3 Dec"),
    ("CONGO: FIRST EBOLA VACCINE DOSES",
     "12,254 cases, 6,025 deaths, 3,387 recoveries. First "
     "ChAdOx1 vaccine doses given in Bunia on 30 Nov-1 Dec.",
     "Congo health ministry - Oxford - 1 Dec"),
]

AMERICAS_PANELS = [
    ("BITCOIN'S WORST DAY SINCE FTX: -13.66%",
     "Down 13.66% on 3 Dec, worst since FTX in Nov 2022; "
     "dipped to ~$50,700. Liquidations $1.82bn; Friday "
     "~$52,009.",
     "CoinGlass - NSA/CISA advisory - 3 Dec", "bitcoin-v7.jpg", 0.42),
    ("GONZALEZ COMES HOME AFTER EXILE",
     "Gonzalez flew Madrid to Caracas on 3 Dec, first return "
     "since fleeing in Sep 2024 after Maduro's 3 Jan capture.",
     "Venezuelan press reports - 3 Dec", "venezuela.jpg", 0.32),
]
AMERICAS_BRIEFS = [
    ("EPSTEIN FILES BILL HEADS TO TRUMP",
     "House passed it 419-4 on 1 Dec; Senate cleared it 2 Dec. "
     "Victims could sue the Justice Department for records.",
     "US Congress vote records - 1-2 Dec"),
    ("HUANG: CHIPS WERE SMUGGLED TO CHINA",
     "Huang told Senate Banking on 3 Dec that Nvidia chips "
     "were smuggled to China; records demanded by 10 Dec.",
     "Senate Banking Committee hearing - 3 Dec"),
]

PLANET_PANELS = [
    ("EL NINO: STRONGEST SINCE 1950",
     "Pacific +3.7C in December, +3.8C forecast January, "
     "near-certain through March 2027. 49m more face food "
     "insecurity.",
     "WMO - 3 Dec", "elnino.jpg", 0.50),
]
PLANET_BRIEFS = [
    ("FIJI'S WATER CRISIS: 55,000 AFFECTED",
     "~55,000 affected; disaster declared 18 Nov. 27 of 44 "
     "water sources critical; shortfall 19.4m litres a day.",
     "WMO - 20 Nov (ongoing)"),
    ("QUAKE SHAKES ANKARA",
     "Magnitude 5.5 struck Iskilip, Corum at 15:01 on 3 Dec, "
     "felt in Ankara; houses damaged, no deaths reported.",
     "Turkish disaster agency - 3 Dec"),
    ("CHESS: SINDAROV NEARS THE CROWN",
     "Sindarov leads Gukesh 5-3 after a Game 8 draw in Geneva. "
     "Game 9 Friday 15:00 CET; Gukesh needs 4 to tie.",
     "Match reports - 4 Dec"),
    ("ANTONELLI, 20, IS F1'S YOUNGEST CHAMPION",
     "Antonelli champion with 427 points and 10 wins; "
     "Mercedes took constructors'. Finale practice Friday, "
     "race Sunday.",
     "F1 standings - 4 Dec"),
]


# ---------------------------------------------------------------- layout
class Style:
    """Type sizes for the column grid; shrunk by the fitter if needed."""

    def __init__(self, img_h=54, p_head=14.4, p_body=8.3, b_head=12.0,
                 b_body=8.1, src=7.9, label=10.6):
        self.img_h = img_h
        self.p_head = p_head
        self.p_body = p_body
        self.b_head = b_head
        self.b_body = b_body
        self.src = src
        self.label = label


def panel_height(draw, st, headline, body):
    h = st.img_h + 2
    h += len(wrap(draw, headline, font(SERIF_B, st.p_head), COL_W, 2)) \
        * (st.p_head + 0.6)
    h += len(wrap(draw, body, font(SANS, st.p_body), COL_W, 2)) \
        * (st.p_body + 1.0)
    h += st.src + 2
    return h


def brief_height(draw, st, headline, body):
    h = len(wrap(draw, headline, font(SERIF_B, st.b_head), COL_W, 2)) \
        * (st.b_head + 0.6)
    h += len(wrap(draw, body, font(SANS, st.b_body), COL_W, 2)) \
        * (st.b_body + 0.9)
    h += st.src + 2
    return h


def column_height(draw, st, blocks):
    total = 0
    for kind, items in blocks:
        if kind == "label":
            total += st.label + 2
        elif kind == "panel":
            total += panel_height(draw, st, items[0], items[1]) + 1
        else:
            total += brief_height(draw, st, items[0], items[1]) + 1
    return total


def draw_panel(img, draw, st, x, y, panel):
    headline, body, source, scene, focus_y = panel
    img.paste(crop_to(os.path.join(SCENES, scene), COL_W, st.img_h,
                      focus_y), (x, int(y)))
    y += st.img_h + 2
    fh = font(SERIF_B, st.p_head)
    for line in wrap(draw, headline, fh, COL_W, 2):
        draw.text((x, y), line, font=fh, fill=INK)
        y += st.p_head + 0.6
    fb = font(SANS, st.p_body)
    for line in wrap(draw, body, fb, COL_W, 2):
        draw.text((x, y), line, font=fb, fill=(45, 45, 45))
        y += st.p_body + 1.0
    draw.text((x, y), source.upper(), font=font(SANS_B, st.src),
              fill=GREY)
    return y + st.src + 2


def draw_brief(draw, st, x, y, brief):
    headline, body, source = brief
    fh = font(SERIF_B, st.b_head)
    for line in wrap(draw, headline, fh, COL_W, 2):
        draw.text((x, y), line, font=fh, fill=INK)
        y += st.b_head + 0.6
    fb = font(SANS, st.b_body)
    for line in wrap(draw, body, fb, COL_W, 2):
        draw.text((x, y), line, font=fb, fill=(45, 45, 45))
        y += st.b_body + 0.9
    draw.text((x, y), source.upper(), font=font(SANS_B, st.src),
              fill=GREY)
    return y + st.src + 2


def draw_label(draw, st, x, y, text):
    draw.rectangle([x, y + 1, x + 4, y + st.label + 1], fill=RED)
    draw.text((x + 9, y), text, font=font(SANS_B, st.label), fill=RED)
    return y + st.label + 2


def build_columns():
    col1 = [("panel", HORMUZ), ("label", "EUROPE")]
    col1 += [("panel", p) for p in EUROPE_PANELS]
    col1 += [("brief", b) for b in EUROPE_BRIEFS]
    col1 += [("label", "AFRICA")]
    col1 += [("panel", p) for p in AFRICA_PANELS]
    col1 += [("brief", b) for b in AFRICA_BRIEFS]

    col2 = [("panel", KIM), ("label", "ASIA-PACIFIC")]
    col2 += [("panel", p) for p in ASIA_PANELS]
    col2 += [("brief", b) for b in ASIA_BRIEFS]
    col2 += [("label", "MIDDLE EAST")]
    col2 += [("panel", p) for p in MEAST_PANELS]
    col2 += [("brief", b) for b in MEAST_BRIEFS]

    col3 = [("panel", JOBS), ("label", "AMERICAS")]
    col3 += [("panel", p) for p in AMERICAS_PANELS]
    col3 += [("brief", b) for b in AMERICAS_BRIEFS]
    col3 += [("label", "PLANET & SPORT")]
    col3 += [("panel", p) for p in PLANET_PANELS]
    col3 += [("brief", b) for b in PLANET_BRIEFS]
    return [col1, col2, col3]


def fit_style(draw, columns, budget):
    """Shrink image height / type until the tallest column fits."""
    st = Style()
    for _ in range(60):
        tallest = max(column_height(draw, st, c) for c in columns)
        if tallest <= budget:
            return st, tallest
        if st.img_h > 48:
            st.img_h -= 2
        elif st.p_body > 7.7:
            st.p_body -= 0.2
            st.b_body -= 0.2
        elif st.p_head > 13.2:
            st.p_head -= 0.4
            st.b_head -= 0.3
        elif st.src > 7.5:
            st.src -= 0.2
        else:
            break
    return st, max(column_height(draw, st, c) for c in columns)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # --- masthead
    title_f = font(SERIF_B, 31)
    title = "THE WORLD IN ONE DAY"
    draw.text(((W - text_w(draw, title, title_f)) / 2, 6), title,
              font=title_f, fill=INK)
    strap_f = font(SANS_B, 10.5)
    strap = "FRIDAY 4 DECEMBER 2026  -  32 SOURCED STORIES  -  ALL 6 CONTINENTS"
    draw.text(((W - text_w(draw, strap, strap_f)) / 2, 42), strap,
              font=strap_f, fill=RED)
    draw.rectangle([MARGIN, 58, W - MARGIN, 61], fill=RED)

    # --- hero: image left, headline block right, stat band below
    hero_y = 64
    hero_img_w, hero_img_h = 648, 134
    img.paste(crop_to(os.path.join(SCENES, "kyiv-hero-v7.jpg"),
                      hero_img_w, hero_img_h, focus_y=0.64),
              (MARGIN, hero_y))
    cap_f = font(SANS, 8.4)
    draw.text((MARGIN, hero_y + hero_img_h + 3),
              "Mourners lay flowers at the Oazis mall in Kyiv's Obolon "
              "district, hit on Thursday morning.",
              font=cap_f, fill=GREY)

    hx = MARGIN + hero_img_w + 14
    hw = W - MARGIN - hx
    draw.text((hx, hero_y), "EUROPE - LEAD STORY",
              font=font(SANS_B, 9.5), fill=RED)
    hy = hero_y + 14
    for line in wrap(draw, "KYIV MOURNS ITS DEAD",
                     font(SERIF_B, 31), hw, 3):
        draw.text((hx, hy), line, font=font(SERIF_B, 31), fill=INK)
        hy += 33
    stand = ("Kyiv declared Friday a day of mourning after a missile "
             "hit the Oazis shopping mall in Obolon on Thursday "
             "morning, killing 5 and wounding 31. Thirteen people "
             "died in the capital over 2-3 Dec.")
    for line in wrap(draw, stand, font(SERIF, 10.2), hw, 6):
        draw.text((hx, hy + 2), line, font=font(SERIF, 10.2),
                  fill=(40, 40, 40))
        hy += 12.8
    draw.text((hx, hy + 4),
              "KYIV CITY ADMIN. - UKRAINE AIR FORCE -",
              font=font(SANS_B, 7.8), fill=GREY)
    draw.text((hx, hy + 14), "REUTERS/AP - 4 DEC",
              font=font(SANS_B, 7.8), fill=GREY)

    # --- hero stat band
    sy = hero_y + hero_img_h + 16
    draw.rectangle([MARGIN, sy, W - MARGIN, sy + 22], fill=(246, 232, 226))
    stats = [("5 DEAD - 31 HURT", "Oazis mall, Thu 3 Dec"),
             ("88 DRONES - 76 DOWNED", "overnight, Air Force"),
             ("24 KILLED - 90 HURT", "nationwide, 2 Dec")]
    cell = CONTENT_W / 3
    for i, (big, small) in enumerate(stats):
        cx = MARGIN + 10 + i * cell
        draw.text((cx, sy + 2), big, font=font(SANS_B, 12.4), fill=RED)
        draw.text((cx, sy + 14), small, font=font(SANS, 8.2), fill=GREY)

    # --- Friday in Numbers strip
    ny = sy + 27
    draw.rectangle([MARGIN, ny, W - MARGIN, ny + 30], fill=NAVY)
    draw.text((MARGIN + 8, ny + 3), "FRIDAY", font=font(SANS_B, 11),
              fill=(255, 255, 255))
    draw.text((MARGIN + 8, ny + 16), "IN NUMBERS",
              font=font(SANS_B, 11), fill=(255, 255, 255))
    numbers = [("+20.2%", "Kospi, 7 sessions"),
               ("181k", "US claims, low since 1969"),
               ("\u20ac112bn", "Europe weather bill"),
               ("-13.66%", "Bitcoin, worst since FTX"),
               ("500", "peacekeepers for Rafah")]
    nx = MARGIN + 96
    cell_w = (CONTENT_W - 104) / 5
    for i, (big, small) in enumerate(numbers):
        cx = nx + i * cell_w
        draw.text((cx, ny + 2), big, font=font(SANS_B, 14.5),
                  fill=(255, 214, 120))
        for j, line in enumerate(wrap(draw, small, font(SANS, 7.8),
                                      cell_w - 8, 2)):
            draw.text((cx, ny + 18 + j * 9.4), line,
                      font=font(SANS, 7.8), fill=(225, 232, 245))

    # --- columns
    grid_y = ny + 36
    footer_y = H - 22
    columns = build_columns()
    st, tallest = fit_style(draw, columns, footer_y - grid_y - 4)
    print(f"style img_h={st.img_h} p_head={st.p_head} p_body={st.p_body} "
          f"b_head={st.b_head} b_body={st.b_body} "
          f"tallest={tallest:.0f} budget={footer_y - grid_y - 4}")
    budget = footer_y - grid_y - 4
    for ci, blocks in enumerate(columns):
        x = COL_X[ci]
        y = grid_y
        slack = budget - column_height(draw, st, blocks)
        extra = min(6.0, slack / max(len(blocks), 1)) if slack > 0 else 0
        for kind, items in blocks:
            if kind == "label":
                y = draw_label(draw, st, x, y, items) + extra
            elif kind == "panel":
                y = draw_panel(img, draw, st, x, y, items) + 1 + extra
            else:
                y = draw_brief(draw, st, x, y, items) + 1 + extra
        print(f"column {ci + 1} ends at {y:.0f} (extra {extra:.1f})")
    for gx in (COL_X[1] - 6, COL_X[2] - 6):
        draw.line([gx, grid_y, gx, footer_y - 6], fill=RULE, width=1)

    # --- footer
    draw.line([MARGIN, footer_y - 4, W - MARGIN, footer_y - 4],
              fill=RED, width=2)
    foot = ("Every story sourced and dated 2-4 Dec 2026 (Fiji drought "
            "ongoing since 18 Nov) - Reuters - AP - AFP - KCNA - UKMTO "
            "- WMO - IOM - Korea Exchange")
    draw.text((MARGIN, footer_y), foot, font=font(SANS, 8.4), fill=GREY)
    cont = "Europe - Asia - Africa - N. America - S. America - Oceania"
    draw.text((W - MARGIN - text_w(draw, cont, font(SANS_B, 8.4)),
               footer_y), cont, font=font(SANS_B, 8.4), fill=INK)

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "entry.png")
    img.save(path)
    os.chmod(path, 0o644)
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    render()
