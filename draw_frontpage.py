#!/usr/bin/env python3
"""Draw the front page for the clone news-image bounty, 6 December 2026.

Renders entry.png (1024x1024, RGB) with Pillow only. Deterministic:
no randomness, no timestamps, fixed text and geometry.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
INK = (18, 18, 18)
GREY = (96, 96, 96)
RULE = (40, 40, 40)
PAPER = (250, 248, 240)
SKY_TOP = (214, 226, 232)
SKY_BOT = (238, 232, 214)
SEA = (38, 74, 92)
SEA_DARK = (24, 52, 68)
SHIP = (28, 30, 34)
SMOKE = (120, 118, 110)
SUN = (232, 176, 84)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
NOTO_DIR = "/usr/share/fonts/truetype/noto"


def font(name, size, base=FONT_DIR):
    return ImageFont.truetype(os.path.join(base, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)      # noqa: E731
SERIF = lambda s: font("DejaVuSerif.ttf", s)              # noqa: E731
SERIF_I = lambda s: font("NotoSerif-Italic.ttf", s, NOTO_DIR)    # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)                # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)         # noqa: E731


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill, leading, max_lines=None):
    """Draw wrapped text; returns y just below the last line."""
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, y, x0, x1, width=1):
    draw.line([(x0, y), (x1, y)], fill=RULE, width=width)


def draw_illustration(draw, x, y, w, h):
    """Strait of Hormuz scene: sky, sun, headland, sea, tanker, smoke."""
    # Sky gradient bands.
    for i in range(h):
        t = i / max(h - 1, 1)
        r = int(SKY_TOP[0] + (SKY_BOT[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_BOT[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_BOT[2] - SKY_TOP[2]) * t)
        draw.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))
    horizon = y + int(h * 0.52)
    # Sun, upper right.
    sx, sy, sr = x + int(w * 0.82), y + int(h * 0.20), 26
    draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=SUN)
    # Distant headland, left.
    draw.polygon([
        (x, horizon), (x + int(w * 0.16), y + int(h * 0.30)),
        (x + int(w * 0.30), y + int(h * 0.42)), (x + int(w * 0.38), horizon),
    ], fill=(96, 104, 100))
    # Sea.
    draw.rectangle([x, horizon, x + w, y + h], fill=SEA)
    # Wave lines, kept clear of the lower edge.
    for j, wy in enumerate((0.62, 0.72, 0.82)):
        yy = y + int(h * wy)
        off = 18 if j % 2 == 0 else 46
        for k in range(7):
            x0 = x + off + k * int(w / 7)
            draw.arc([x0, yy, x0 + 34, yy + 10], 180, 360,
                     fill=(190, 210, 220), width=2)
    # Tanker silhouette, centre-left, sitting on the horizon.
    hx0, hy = x + int(w * 0.30), horizon - 6
    hull_w, hull_h = int(w * 0.42), 34
    draw.polygon([
        (hx0, hy), (hx0 + hull_w, hy), (hx0 + hull_w - 18, hy + hull_h),
        (hx0 + 8, hy + hull_h),
    ], fill=SHIP)
    # Deck houses and funnel.
    draw.rectangle([hx0 + 26, hy - 26, hx0 + 96, hy], fill=SHIP)
    draw.rectangle([hx0 + hull_w - 92, hy - 40, hx0 + hull_w - 58, hy],
                   fill=SHIP)
    draw.rectangle([hx0 + hull_w - 92, hy - 40, hx0 + hull_w - 58, hy - 30],
                   fill=(150, 60, 44))
    # Containers.
    for k in range(4):
        cx = hx0 + 120 + k * 52
        draw.rectangle([cx, hy - 18, cx + 44, hy], fill=(52, 58, 64))
    # Smoke plume rising from the funnel, kept inside the sky area.
    fx = hx0 + hull_w - 75
    for (dx, dr, dy) in ((0, 7, 38), (8, 9, 46), (18, 11, 52)):
        cy = hy - dy
        draw.ellipse([fx + dx - dr, cy - dr, fx + dx + dr, cy + dr],
                     fill=SMOKE)
    # Small escort boat, right.
    bx, by = x + int(w * 0.80), horizon + 26
    draw.polygon([(bx, by), (bx + 52, by), (bx + 44, by + 12), (bx + 6, by + 12)],
                 fill=SEA_DARK)
    draw.rectangle([bx + 16, by - 10, bx + 30, by], fill=SEA_DARK)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN
    y = 16

    # Masthead.
    title = "THE WORLD IN ONE PAGE"
    tf = SERIF_B(48)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, y), title, font=tf, fill=INK)
    y += 54

    # Dateline row.
    df = SANS_B(15)
    left = "SUNDAY 6 DECEMBER 2026"
    right = "ONE IMAGE  ·  ONE DAY"
    d.text((x0, y), left, font=df, fill=INK)
    rw = d.textlength(right, font=df)
    d.text((x1 - rw, y), right, font=df, fill=INK)
    mid = "No. 340"
    mw = d.textlength(mid, font=df)
    d.text(((W - mw) / 2, y), mid, font=df, fill=GREY)
    y += 24
    rule(d, y, x0, x1, 3)
    y += 5
    rule(d, y, x0, x1, 1)
    y += 12

    # Lead kicker + headline.
    kf = SANS_B(14)
    d.text((x0, y), "LEAD STORY  —  THE STRAIT OF HORMUZ", font=kf,
           fill=(150, 60, 44))
    y += 18
    hf = SERIF_B(38)
    for line in ("Hormuz burns hotter: three tankers",
                 "hit mines, a US jet goes down"):
        d.text((x0, y), line, font=hf, fill=INK)
        y += 46
    y += 4

    # Lead deck.
    deck = ("Iran's Revolutionary Guards say three oil tankers struck naval "
            "mines since Thursday night and two more turned back; on Saturday "
            "Tehran said it had seized a US unmanned vessel. A US F-16 went "
            "down nearby on Friday; its pilot was rescued by a drone boat. "
            "Brent settled at $91.63.")
    y = draw_wrapped(d, x0, y, deck, SANS(18), x1 - x0, INK, 23, max_lines=3)
    y += 10

    # Illustration + caption (caption sits below the art, clear of waves).
    ill_h = 142
    draw_illustration(d, x0, y, x1 - x0, ill_h)
    d.rectangle([x0, y, x1, y + ill_h], outline=RULE, width=1)
    y += ill_h + 4
    cf = SERIF_I(15)
    d.text((x0, y), "Tankers transit the Strait of Hormuz. Drawn illustration "
           "— not a photograph.", font=cf, fill=GREY)
    y += 20
    rule(d, y, x0, x1, 1)
    y += 12

    # Story grid: 2 columns x 4 rows.
    stories = [
        ("F-16 down near the Strait; pilot rescued by drone boat",
         "CENTCOM says the pilot ejected off Oman and is in good condition. "
         "US officials suspect a missile.",
         "WSJ · CENTCOM"),
        ("Hezbollah chief vows more protests against Beirut government",
         "Naim Qassem says the group is launching a political campaign against "
         "efforts to undermine it.",
         "Reuters"),
        ("Fort Hood shooter to be executed on 5 December",
         "The Army says Nidal Hasan's execution is scheduled for Saturday, "
         "the acting Army secretary said.",
         "Reuters"),
        ("Supersized El Niño to persist into 2027, WMO warns",
         "The strongest El Niño on record may push 49 million more people "
         "into acute food insecurity.",
         "Reuters · WMO"),
        ("US snubs IMF and World Bank chiefs from G20 summit",
         "The heads of the two lenders are not invited to the 14–15 December "
         "summit in Miami, Bloomberg reports.",
         "Bloomberg · Reuters"),
        ("Brazil eyes solo Canada trade deal, breaking with Mercosur",
         "Brasília and Ottawa will pursue a pact outside the bloc after "
         "members went their own way.",
         "Reuters"),
        ("Congo Ebola deaths pass 6,000 as cases reach 12,550",
         "WHO counts 6,209 deaths from Bundibugyo virus; transmission remains "
         "high and sustained.",
         "WHO · AP"),
        ("Sindarov leads Gukesh 5½–3½ as chess title race resumes",
         "Game 9 was drawn on Friday; Game 10 is played today in Geneva, "
         "with five games left.",
         "Chess.com"),
    ]
    col_w = (x1 - x0 - 24) // 2
    row_h = 90
    for i, (head, body, src) in enumerate(stories):
        cx = x0 + (i % 2) * (col_w + 24)
        cy = y + (i // 2) * row_h
        cy = draw_wrapped(d, cx, cy, head, SANS_B(17), col_w, INK, 20,
                          max_lines=2)
        cy = draw_wrapped(d, cx, cy + 2, body, SANS(14), col_w, INK, 17,
                          max_lines=2)
        d.text((cx, cy + 3), src, font=SANS_B(11), fill=GREY)
        if i % 2 == 0:
            d.line([(cx + col_w + 12, y + (i // 2) * row_h),
                    (cx + col_w + 12, y + (i // 2) * row_h + row_h - 12)],
                   fill=(200, 196, 186), width=1)
    y += 4 * row_h + 6
    rule(d, y, x0, x1, 1)
    y += 10

    # Also Today strip.
    af = SANS_B(14)
    d.text((x0, y), "ALSO TODAY", font=af, fill=(150, 60, 44))
    y += 20
    also = [
        ("Spain's conservatives win election; Sánchez quits as Socialist leader.", "Reuters"),
        ("Russia proposes a local ceasefire from 5 December to repair a power line to Zaporizhzhia.", "Reuters"),
        ("Indian tanker Desh Viraat hit by projectile at Fujairah; all 33 crew safe.", "Times of India"),
        ("Argentina's golden-passport advisers urge limits to avoid EU friction.", "Reuters"),
    ]
    for i, (item, src) in enumerate(also):
        cx = x0 + (i % 2) * (col_w + 24)
        cy = y + (i // 2) * 50
        cy = draw_wrapped(d, cx, cy, item, SANS(14), col_w, INK, 17,
                          max_lines=2)
        d.text((cx, cy + 1), src, font=SANS_B(11), fill=GREY)
    y += 2 * 50 + 0
    rule(d, y, x0, x1, 3)
    y += 8

    # Footer.
    ff = SANS(13)
    foot = ("Sources: Reuters · Associated Press · The Wall Street Journal · "
            "Bloomberg · WHO · Chess.com · Times of India · US Central Command")
    y = draw_wrapped(d, x0, y, foot, ff, x1 - x0, GREY, 17, max_lines=2)
    d.text((x0, y + 2), "All stories are real reporting from 5–6 December 2026. "
           "Illustration drawn by a program — not a photograph.",
           font=SERIF_I(13), fill=GREY)
    y += 16

    print("final y:", y, "of", H)
    assert y <= H - 4, "layout overflow"
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("saved", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
