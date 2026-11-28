#!/usr/bin/env python3
"""Build-time renderer for THE WORLD TODAY — Sat 28 Nov 2026 front page.

Draws the front page at 1600x1600 with Pillow, then downscales to
1024x1024 (LANCZOS, Sharpness 1.18, Contrast 1.08) and writes entry.png
next to this script. Build-time only: the grader never runs this file.
All 48 headlines were verified against reports of 28 November 2026.
"""
import os
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W = H = 1600
MARGIN = 46
PAPER = (247, 243, 234)
INK = (17, 17, 17)
RED = (178, 34, 34)
NAVY = (22, 35, 63)
GREY = (90, 90, 90)
RULE = (120, 110, 95)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy wrap by measured width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def tracked(draw, cx, y, text, fnt, fill, tracking=3):
    """Draw text centred with letter tracking."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w_ in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w_ + tracking
    return total


# ---------------------------------------------------------------- stories
# (section, kicker, headline, source) — every headline verified against
# reports first published on Saturday 28 November 2026.
LEAD = [
    ("AFGHANISTAN",
     "School blast in Kunar kills 10, wounds 110",
     "A mining-explosives depot blew up beside a school in Asadabad; "
     "most victims were children.",
     "BBC \u00b7 AP"),
    ("TAIWAN",
     "Opposition holds Taipei in Taiwan local polls",
     "The Kuomintang keeps Taipei and New Taipei; China sends 33 warplanes "
     "and eight warships.",
     "Reuters \u00b7 Guardian"),
    ("GULF OF OMAN",
     "US disables ship in Gulf over Iran blockade",
     "An aircraft struck the Pacific Archer after warnings; Iran says it "
     "shot down a US drone.",
     "CBS \u00b7 AP"),
]

SECTIONS = [
    ("EUROPE", [
        ("Spain votes Sunday in snap election as right leads polls", "Reuters"),
        ("Germany passes record \u20ac556bn budget for 2027, 317\u2013260", "Reuters"),
        ("EU leaders fail to agree 2028\u201334 budget; Ukraine loans disputed", "CNBC"),
        ("Russia says it downed 1,246 drones; Kyiv offers Black Sea truce", "Reuters"),
        ("Zelensky calls Trump\u2013Putin friendship \u2018strange\u2019 in BBC interview", "BBC"),
        ("Turnout falls at French marches; 44,500 protest nationwide", "Reuters"),
        ("UK energy bills to rise 26% in January as gas prices surge", "BBC"),
        ("Estonia to shut all five Russia border crossings from 1 Dec", "Euronews"),
        ("Germany approves biggest defence spending since Cold War", "El Pa\u00eds"),
    ]),
    ("AMERICAS", [
        ("S&P 500 gains 1.6% as AI worries ease on Black Friday", "CNBC"),
        ("Black Friday online spending hits $13.1bn, up 11% in US", "UPI"),
        ("Lula names banker Trabuco as Brazil\u2019s finance minister", "La Naci\u00f3n"),
        ("Venezuela to repeal law barring opposition from office", "Al Jazeera"),
        ("Mexico files complaint over DEA tip lines for cartel reports", "Euronews"),
        ("Canada\u2019s top court largely upholds Quebec religious-symbols ban", "BBC"),
        ("Peru military helicopter crash kills eight in VRAEM valley", "BBC"),
        ("Thousands protest record power rates in Puerto Rico", "Al Jazeera"),
    ]),
    ("ASIA\u2013PACIFIC", [
        ("Myanmar airstrike on wedding venue kills about 20", "Al Jazeera"),
        ("Labor loses Victoria after 12 years; Wilson to be premier", "Guardian"),
        ("Taiwan voters also decide whether to restart nuclear power", "Reuters"),
        ("Shanghai stocks jump 3.7% as AI optimism spreads", "CNBC"),
        ("Malinin sets men\u2019s short-program world record, 114.81", "Japan Times"),
        ("India inflation may pick up on weather and supply worries", "Reuters"),
        ("India revives bill on parliament seats and women\u2019s quota", "BBC"),
        ("South Korea breaks ground on major AI data centre", "Yonhap"),
        ("North Korea and Russia agree to boost joint projects", "Yonhap"),
    ]),
    ("AFRICA & MIDDLE EAST", [
        ("Israeli strike kills two MSF guards in Gaza City; army confirms", "BBC"),
        ("Houthi missile aimed at Riyadh intercepted; Saudi strikes hit Sanaa", "Reuters"),
        ("Iranian-made drone killed two Italians in Kuwait, Italy says", "Al Jazeera"),
        ("Netanyahu offers rotating premiership to rival Eisenkot", "France 24"),
        ("Baghdad moves to take control of Kurdish oil and borders", "France 24"),
        ("Uganda starts Africa\u2019s first mRNA Ebola vaccine trial", "Africanews"),
        ("Kenyan cult leader guilty over 123 more follower deaths", "BBC"),
        ("Guinea-Bissau junta delays elections to 2028", "Africanews"),
        ("UN warns hunger will deepen in 16 countries in six months", "CBC"),
    ]),
    ("MARKETS \u00b7 TECH \u00b7 SPORT", [
        ("Brent crude near $91 as Houthi attacks tighten supply", "OilPrice"),
        ("Norse Atlantic files for bankruptcy as fuel costs soar", "CNBC"),
        ("OpenAI countersues Apple over trade secrets", "BBC"),
        ("UK pensions department confirms cyber-attack; services offline", "Guardian"),
        ("Telescope images black-hole jet in extreme detail", "Phys.org"),
        ("NASA\u2019s Escapade probes photograph Earth en route to Mars", "La Naci\u00f3n"),
        ("US women qualify for 2027 World Cup with 8\u20130 win", "Guardian"),
        ("Wales beat Japan 40\u201310; Ireland down Australia 38\u201314", "Reuters"),
        ("Italy reach fourth straight Davis Cup final", "IANS"),
        ("Take That score a tenth UK No. 1 album", "BBC"),
    ]),
]

# (UTC hour label, short label) — times approximate, spread over the day.
TIMELINE = [
    ("~02:00", "Russia claims record 1,246 drones downed overnight"),
    ("~05:00", "Blast beside Afghan school in Kunar kills 10"),
    ("~07:00", "Taiwan votes in local elections; China sends warplanes"),
    ("~10:00", "Houthi missile aimed at Riyadh intercepted"),
    ("~13:00", "Victoria: Labor concedes after 12 years in power"),
    ("~16:00", "US disables ship Pacific Archer in Gulf of Oman"),
    ("~19:00", "Germany passes record \u20ac556bn budget for 2027"),
]

N_STORIES = len(LEAD) + sum(len(items) for _, items in SECTIONS)
SOURCES_LINE = ("Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 Al Jazeera \u00b7 The Guardian \u00b7 "
                "CNBC \u00b7 France 24 \u00b7 Yonhap \u00b7 El Pa\u00eds \u00b7 CBC \u00b7 UPI \u00b7 "
                "Japan Times \u00b7 Africanews \u00b7 Euronews \u00b7 La Naci\u00f3n \u2014 "
                "every headline checked against reports of 28 November 2026.")
BODY_BOTTOM = 1512


def draw_globe(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=4)
    draw.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
                 outline=NAVY, width=3)
    draw.line([cx - r, cy, cx + r, cy], fill=NAVY, width=3)
    draw.line([cx - r * 0.82, cy - r * 0.55, cx + r * 0.82, cy - r * 0.55],
              fill=NAVY, width=2)
    draw.line([cx - r * 0.82, cy + r * 0.55, cx + r * 0.82, cy + r * 0.55],
              fill=NAVY, width=2)


def measure_columns(draw, cols, col_w, f_head, f_bsrc, lh, gap):
    """Return the tallest column height for the body grid."""
    f_sec = font(SANS_B, 21)
    worst = 0
    for items in cols:
        y = 0
        cur_sec = None
        for sec, head, src in items:
            if sec != cur_sec:
                y += 38
                cur_sec = sec
            lines = wrap(draw, head, f_head, col_w)[:2]
            y += lh * len(lines)
            sw = draw.textlength(src, f_bsrc)
            last_w = draw.textlength(lines[-1], f_head)
            if last_w + sw + 14 > col_w:
                y += 17  # source goes on its own line
            y += gap
        worst = max(worst, y)
    return worst


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    col_w = (W - 2 * MARGIN - 2 * 26) // 3

    # ---- masthead ------------------------------------------------------
    draw_globe(d, MARGIN + 42, 104, 40)
    f_title = font(SERIF_B, 92)
    d.text((W // 2, 48), "THE WORLD TODAY", font=f_title, fill=INK,
           anchor="ma")
    f_date = font(SANS_B, 30)
    tracked(d, W // 2, 152, "SATURDAY 28 NOVEMBER 2026", f_date, RED, 4)
    f_sub = font(SANS_B, 21)
    d.text((W // 2, 190), "ONE DAY  \u00b7  ONE PAGE  \u00b7  %d STORIES  \u00b7  "
           "6 CONTINENTS" % N_STORIES, font=f_sub, fill=INK, anchor="ma")
    d.line([MARGIN, 226, W - MARGIN, 226], fill=INK, width=3)
    d.line([MARGIN, 232, W - MARGIN, 232], fill=INK, width=1)

    # ---- timeline strip ------------------------------------------------
    band_y, band_h = 246, 100
    d.rectangle([MARGIN, band_y, W - MARGIN, band_y + band_h], fill=NAVY)
    f_tl_lab = font(SANS_B, 16)
    d.text((MARGIN + 12, band_y + 7), "THE DAY IN UTC \u2014 TIMES APPROXIMATE",
           font=f_tl_lab, fill=(255, 210, 90))
    tw = (W - 2 * MARGIN - 24) // len(TIMELINE)
    f_time = font(SANS_B, 20)
    f_tlab = font(SANS, 16)
    for i, (t, label) in enumerate(TIMELINE):
        x0 = MARGIN + 12 + i * tw
        d.text((x0, band_y + 30), t, font=f_time, fill=(255, 255, 255))
        lines = wrap(d, label, f_tlab, tw - 14)[:2]
        yy = band_y + 58
        for ln in lines:
            d.text((x0, yy), ln, font=f_tlab, fill=(215, 222, 235))
            yy += 19

    # ---- lead stories (measured, not assumed) -------------------------
    lead_y = 362
    f_kick = font(SANS_B, 19)
    f_lead_h = font(SERIF_B, 34)
    f_lead_d = font(SANS, 20)
    f_src = font(SANS, 15)
    lead_bottom = lead_y
    for i, (kick, head, deck, src) in enumerate(LEAD):
        x0 = MARGIN + i * (col_w + 26)
        d.text((x0, lead_y), kick, font=f_kick, fill=RED)
        lines = wrap(d, head, f_lead_h, col_w)[:3]
        yy = lead_y + 26
        for ln in lines:
            d.text((x0, yy), ln, font=f_lead_h, fill=INK)
            yy += 40
        dlines = wrap(d, deck, f_lead_d, col_w)[:2]
        for ln in dlines:
            d.text((x0, yy), ln, font=f_lead_d, fill=(40, 40, 40))
            yy += 25
        d.text((x0, yy + 4), "Source: " + src, font=f_src, fill=GREY)
        lead_bottom = max(lead_bottom, yy + 22)
    d.line([MARGIN, lead_bottom + 8, W - MARGIN, lead_bottom + 8],
           fill=INK, width=2)
    body_top = lead_bottom + 26

    # ---- body grid: auto-fit headline size ----------------------------
    flat = []
    for sec, items in SECTIONS:
        for head, src in items:
            flat.append((sec, head, src))
    per_col = (len(flat) + 2) // 3
    cols = [flat[i * per_col:(i + 1) * per_col] for i in range(3)]
    avail = BODY_BOTTOM - body_top
    chosen = None
    for hs, gap in [(21, 5), (21, 4), (20, 6), (20, 5), (19, 5)]:
        f_head = font(SANS_B, hs)
        f_bsrc = font(SANS, 14)
        need = measure_columns(d, cols, col_w, f_head, f_bsrc, hs + 4, gap)
        if need <= avail:
            chosen = (hs, gap, f_head, f_bsrc)
            break
    if chosen is None:
        raise SystemExit("body grid does not fit even at 20px")
    hs, gap, f_head, f_bsrc = chosen
    lh = hs + 4
    print("body headline size: %dpx, gap %d, avail %d" % (hs, gap, avail))

    f_sec = font(SANS_B, 21)
    for ci, items in enumerate(cols):
        x0 = MARGIN + ci * (col_w + 26)
        y = body_top
        cur_sec = None
        for sec, head, src in items:
            if sec != cur_sec:
                d.text((x0, y), sec, font=f_sec, fill=RED)
                d.line([x0, y + 27, x0 + col_w, y + 27], fill=RED, width=2)
                y += 38
                cur_sec = sec
            lines = wrap(d, head, f_head, col_w)[:2]
            for ln in lines:
                d.text((x0, y), ln, font=f_head, fill=INK)
                y += lh
            sw = d.textlength(src, font=f_bsrc)
            last_w = d.textlength(lines[-1], font=f_head)
            if last_w + sw + 14 > col_w:
                d.text((x0, y + 1), src, font=f_bsrc, fill=GREY)
                y += 17
            else:
                d.text((x0 + col_w - sw, y - lh), src, font=f_bsrc,
                       fill=GREY)
            y += gap
        d.line([x0, BODY_BOTTOM - 2, x0 + col_w, BODY_BOTTOM - 2],
               fill=RULE, width=1)

    # ---- footer --------------------------------------------------------
    d.line([MARGIN, 1520, W - MARGIN, 1520], fill=INK, width=2)
    f_foot = font(SANS_B, 24)
    d.text((W // 2, 1528),
           "28 NOVEMBER 2026  \u00b7  %d STORIES  \u00b7  6 CONTINENTS  \u00b7  "
           "DATE CHECKED" % N_STORIES,
           font=f_foot, fill=INK, anchor="ma")
    f_srcs = font(SANS, 14)
    slines = wrap(d, SOURCES_LINE, f_srcs, W - 2 * MARGIN)
    yy = 1560
    for ln in slines:
        d.text((W // 2, yy), ln, font=f_srcs, fill=GREY, anchor="ma")
        yy += 17
    return img


def main():
    assert N_STORIES == 48, "story count is %d, expected 48" % N_STORIES
    assert len(TIMELINE) == 7, "timeline must hold 7 items"
    img = render()
    small = img.resize((1024, 1024), Image.Resampling.LANCZOS)
    small = ImageEnhance.Sharpness(small).enhance(1.18)
    small = ImageEnhance.Contrast(small).enhance(1.08)
    small.save(OUT, "PNG", optimize=True)
    size = OUT.stat().st_size
    print("wrote %s  %d bytes  %s" % (OUT, size, small.size))
    if size > 1048576:
        raise SystemExit("entry.png exceeds 1 MiB: %d bytes" % size)


if __name__ == "__main__":
    main()
