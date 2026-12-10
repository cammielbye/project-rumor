# Affinity display experiments for the Rumor card face (Cam, Dec 10).
# Six ways to show up to four affinities, each on the same five cards, at 2x (320x448).
# python3 pipstyles.py OUTDIR
import sys, pathlib, json
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[3]
FONT = str(pathlib.Path(__file__).parent / "fonts" / "silkscreen-latin-400-normal.woff")
ORDER = ["water", "earth", "fire", "air"]
COL = {"water": (127, 167, 181), "earth": (168, 143, 107), "fire": (208, 102, 63), "air": (213, 216, 204)}
RAR = {"C": (133, 131, 125), "B": (134, 160, 140), "A": (168, 143, 176), "S": (201, 156, 98)}
INK, PLATE, BLACK, DIM = (232, 226, 207), (30, 34, 31), (11, 11, 11), (70, 76, 70)
CW, CH = 160, 224                       # the card at 1x; everything is drawn on this grid, then scaled x2

def hexpair(n): return n

def glyph(size, el, col=None, width=1):
    """An element symbol on its own transparent sprite, at 1x: water and earth point down, fire and air up; earth and air are barred."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = col or COL[el]; m = max(1, size // 8); s = size - 1
    if el in ("water", "earth"): pts = [(m, m + 1), (s - m, m + 1), (s / 2, s - m)]
    else: pts = [(s / 2, m), (s - m, s - m - 1), (m, s - m - 1)]
    d.polygon(pts, outline=c, width=width)
    if el in ("earth", "air"):
        y = round(s * (0.42 if el == "earth" else 0.6)); d.line([(m - 1, y), (s - m + 1, y)], fill=c, width=width)
    return im

def disc(size, el, width=1, alpha=255, ring=True):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=(10, 11, 10, alpha), outline=(194, 197, 184, 255) if ring else None)
    g = glyph(size - 6, el, width=width); im.alpha_composite(g, (3, 3))
    return im

def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255); return m

def base(card, full_art=False):
    """Black card with a 2 mm corner and a thin rarity line inside it; the name at the top."""
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    body = Image.new("RGBA", (CW, CH), BLACK + (255,)); d = ImageDraw.Draw(body)
    d.rounded_rectangle([3, 3, CW - 4, CH - 4], 3, outline=RAR[card["rarity"]] + (255,))
    d.rounded_rectangle([4, 4, CW - 5, CH - 5], 2, fill=PLATE + (255,))
    im.paste(body, (0, 0), rounded_mask(CW, CH, 5))
    return im

def name(im, card, y=9, plate=False):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 8)
    t = card["name"].upper(); w = d.textlength(t, font=f); x = (CW - w) / 2
    if plate:
        d.rectangle([x - 4, y - 2, x + w + 3, y + 9], fill=(11, 11, 11, 190))
    d.text((x, y - 4), t, font=f, fill=INK)

def art_1x(card):
    return Image.open(ROOT / "img" / "landscapes" / ("%03d-%s_1x.png" % (card["no"], card["name"].lower().replace(" ", "-")))).convert("RGBA")

def place_art(im, card, box=(8, 22, 152, 160)):
    a = art_1x(card); im.alpha_composite(a, (box[0], box[1])); return a

def textbox(im, y0, y1, x0=10, x1=150):
    d = ImageDraw.Draw(im); d.rectangle([x0, y0, x1, y1], fill=(38, 43, 39, 255))
    f = ImageFont.truetype(FONT, 8)
    d.text((x0 + 5, y0 + (y1 - y0) // 2 - 7), "RULES TEXT", font=f, fill=(96, 102, 94))

def pips_sorted(card): return sorted(card["front"]["pips"], key=ORDER.index)

# ---------------------------------------------------------------- the six options

def opt_current(card):
    """A: today's layout, with the discs made much bigger."""
    im = base(card); name(im, card); place_art(im, card)
    ps = pips_sorted(card); size = 25; gap = 4; tw = len(ps) * size + (len(ps) - 1) * gap; x = (CW - tw) // 2
    for p in ps: im.alpha_composite(disc(size, p, width=2), (x, 164)); x += size + gap
    textbox(im, 193, 214)
    return im

def opt_bar(card):
    """B: one bar in four sections, water earth fire air, with 0 to 4 symbols in each."""
    im = base(card); name(im, card); place_art(im, card)
    d = ImageDraw.Draw(im); x0, y0, w, h = 8, 163, 36, 32
    for i, el in enumerate(ORDER):
        x = x0 + i * w
        d.rectangle([x, y0, x + w - 2, y0 + h], fill=(16, 18, 17, 255))
        d.line([(x, y0 + h), (x + w - 2, y0 + h)], fill=COL[el] + (255,))
        n = card["front"]["pips"].count(el)
        if n == 0:
            g = glyph(14, el, col=(52, 56, 52)); im.alpha_composite(g, (x + (w - 2 - 14) // 2, y0 + 6))
        elif n <= 2:
            gs = 22 if n == 1 else 16; gap = 1
            tw = n * gs + (n - 1) * gap; gx = x + (w - 2 - tw) // 2
            for _ in range(n):
                im.alpha_composite(glyph(gs, el, width=2 if n == 1 else 1), (gx, y0 + (h - gs) // 2)); gx += gs + gap
        else:
            gs = 15
            for k in range(n):
                gx = x + (w - 2 - 2 * gs - 1) // 2 + (k % 2) * (gs + 1); gy = y0 + 1 + (k // 2) * (gs + 1)
                if n == 3 and k == 2: gx = x + (w - 2 - gs) // 2
                im.alpha_composite(glyph(gs, el, width=2), (gx, gy))
    textbox(im, 199, 214)
    return im

def opt_fullart(card, strength=0.42):
    """C: full art, like Magic's full-art cards; one large faint symbol per affinity in the quadrants, in reading order."""
    im = base(card)
    a = art_1x(card)
    big = a.resize((a.width * 3 // 2, a.height * 3 // 2), Image.NEAREST)      # zoomed so it fills the face
    cx = (big.width - 152) // 2
    crop = big.crop((cx, 0, cx + 152, 216))
    im.alpha_composite(crop, (4, 4)); im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", im.size, 0), rounded_mask(CW, CH, 5)))
    d = ImageDraw.Draw(im); d.rounded_rectangle([3, 3, CW - 4, CH - 4], 3, outline=RAR[card["rarity"]] + (255,))
    quads = [(14, 30), (86, 30), (14, 104), (86, 104)]
    for p, (qx, qy) in zip(pips_sorted(card), quads):
        g = glyph(58, p, width=3 if strength < 0.6 else 4)
        g.putalpha(g.getchannel("A").point(lambda v: int(v * strength)))
        im.alpha_composite(g, (qx, qy))
    name(im, card, plate=True)
    tb = Image.new("RGBA", (140, 26), (16, 18, 17, 205)); im.alpha_composite(tb, (10, 188))
    f = ImageFont.truetype(FONT, 8); ImageDraw.Draw(im).text((15, 193), "RULES TEXT", font=f, fill=(120, 124, 116))
    return im

def opt_stripes(card):
    """D: the art in four vertical stripes, one per affinity slot, each lightly tinted, with its symbol at the foot."""
    im = base(card); name(im, card); a = place_art(im, card)
    ps = pips_sorted(card); sw = 36
    for i in range(4):
        x = 8 + i * sw
        if i < len(ps):
            tint = Image.new("RGBA", (sw, 138), COL[ps[i]] + (72,)); im.alpha_composite(tint, (x, 22))
    for i in range(1, 4):
        x = 8 + i * sw; ImageDraw.Draw(im).line([(x, 22), (x, 159)], fill=(11, 11, 11, 210))
    textbox(im, 166, 214)
    return im

def opt_grid(card):
    """E (Claude's): a 2x2 grid, like a world or a binder page; each affinity fills a cell in reading order."""
    im = base(card); name(im, card); place_art(im, card)
    d = ImageDraw.Draw(im); gx, gy, cs = 10, 164, 24
    ps = pips_sorted(card)
    for i in range(4):
        x = gx + (i % 2) * (cs + 2); y = gy + (i // 2) * (cs + 2)
        d.rectangle([x, y, x + cs - 1, y + cs - 1], fill=(16, 18, 17, 255), outline=(52, 56, 52, 255))
        if i < len(ps): im.alpha_composite(glyph(20, ps[i], width=2), (x + 2, y + 2))
    textbox(im, 164, 213, x0=64)
    return im

def opt_rail(card):
    """F (Claude's): the symbols stacked down the art's left edge, like a mana column, leaving the bottom for text."""
    im = base(card); name(im, card); place_art(im, card)
    ps = pips_sorted(card); size = 24
    for i, p in enumerate(ps): im.alpha_composite(disc(size, p, width=2), (11, 26 + i * (size + 3)))
    textbox(im, 165, 214)
    return im

def opt_overlay(card, alpha=215, ring=False):
    """G: A's discs moved onto the foot of the art, on slightly see-through black circles, so the text box keeps its room."""
    im = base(card); name(im, card); place_art(im, card)
    ps = pips_sorted(card); size = 25; gap = 4; tw = len(ps) * size + (len(ps) - 1) * gap; x = (CW - tw) // 2
    for p in ps: im.alpha_composite(disc(size, p, width=2, alpha=alpha, ring=ring), (x, 160 - size - 4)); x += size + gap
    textbox(im, 165, 214)
    return im

OPTIONS = [("G  On the art, no ring", opt_overlay), ("G2 On the art, with ring", lambda c: opt_overlay(c, ring=True)),
           ("A  Today's place, bigger", opt_current), ("B  Four-section bar", opt_bar), ("C  Full art, faint quadrants", opt_fullart), ("C2 Full art, stronger symbols", lambda c: opt_fullart(c, 0.78)),
           ("D  Tinted stripes only", opt_stripes), ("E  2x2 grid (Claude's)", opt_grid), ("F  Side rail (Claude's)", opt_rail)]
SAMPLE = ["Glacier", "Volcano", "Caldera Lake", "Ocean", "Origin"]

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "."); out.mkdir(parents=True, exist_ok=True)
    pool = {c["name"]: c for c in json.load(open(ROOT / "data" / "cards-branch-b.json"))["cards"] if not c.get("meta")}
    cards = [pool[n] for n in SAMPLE]
    lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    pad, lw = 20, 360
    sheet = Image.new("RGB", (lw + len(cards) * (320 + pad) + pad, len(OPTIONS) * (448 + pad) + pad), (24, 24, 24))
    sd = ImageDraw.Draw(sheet)
    for r, (label, fn) in enumerate(OPTIONS):
        y = pad + r * (448 + pad)
        sd.text((pad, y + 200), label, font=lab, fill=(220, 214, 196))
        for c_i, card in enumerate(cards):
            im = fn(card).resize((320, 448), Image.NEAREST)
            im.save(out / ("%s-%s.png" % (label.split()[0], card["name"].lower().replace(" ", "-"))))
            sheet.paste(im, (lw + pad + c_i * (320 + pad), y), im)
    sheet.save(out / "pipstyles-sheet.png"); print(sheet.size)
