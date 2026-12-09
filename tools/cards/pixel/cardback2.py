#!/usr/bin/env python3
"""Card back, second round (Cam, Dec 8): three versions at different levels of detail of Rumor's shop window, made
older, like Victorian England: a darker shop front, a quiet awning, gas street lamps, lanterns and candles, and a
cobbled road with real perspective. The most detailed one has an old man reading at a desk at the back of the shop,
pipe smoke rising, and someone in a raincoat with an umbrella passing at the edge of the frame.

Run: python3 cardback2.py <out folder>   writes cardback_simple.png, cardback_middle.png, cardback_detailed.png"""
import math, random, sys, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
W, H = 160, 224
PAL = ["#0b0908", "#15110e", "#1f1813", "#2a2019", "#36291f", "#463426", "#584230", "#6e533a", "#8a6a48", "#a8845a",
       "#c99f68", "#e3bf7a", "#f4dca0", "#fbefcf",
       "#10181a", "#17242a", "#203239", "#2c434a", "#3d585e", "#587378", "#7d9799", "#a9bcbc",
       "#121a15", "#16211b", "#1f2e25", "#2a3d31", "#3a5241",
       "#2a1311", "#3a1614", "#55211c", "#742f26",
       "#1c1b22", "#2b2a33", "#3d3b46", "#57545e", "#7a7680", "#a39fa3"]
hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
P = np.array([hexrgb(h) for h in PAL], float)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.5
YY, XX = np.mgrid[0:H, 0:W]
C = hexrgb
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-BoldItalic.ttf"

FX0, FX1, FY0, FY1 = 18, 141, 50, 170          # the shop front's frame
GX0, GX1, GY0, GY1 = 25, 134, 64, 154          # the glass
STREET = 178                                   # where the road starts (after the pavement)


def quantize(arr, spread=18):
    a = arr + (BAYER[YY % 4, XX % 4] * spread)[..., None]
    d = (((a[:, :, None, :] - P[None, None]) ** 2) * np.array([.9, 1.2, .7])).sum(-1)
    return P[d.argmin(-1)].astype(np.uint8)


LETTERING = {"gold": ("#e3bf7a", "#f4dca0", "#1f1813", "#a8845a")}


def render(level, name, seed, ink_colours=None, font=None):
    fill_c, hi_c, edge_c, flo_c = ink_colours or LETTERING["gold"]
    r = random.Random(seed)
    rng = np.random.default_rng(seed)
    img = Image.new("RGB", (W, H), C("#15110e")); d = ImageDraw.Draw(img)
    emit = Image.new("RGBA", (W, H), (0, 0, 0, 0)); e = ImageDraw.Draw(emit)
    inside_lamps, outside_lamps = [], []

    # the wall: old London brick, soot-dark, quiet
    for y in range(0, STREET, 4):
        off = 0 if (y // 4) % 2 else 4
        for x in range(-off, W, 8):
            c = C(r.choice(["#1f1813", "#211a15", "#1f1813", "#2a2019"] if level > 1 else ["#1f1813"]))
            d.rectangle((x + 1, y + 1, x + 7, y + 3), fill=c)
    if level in (1, 3):
        d.rectangle((0, 0, W, STREET), fill=C("#1c1715"))
        if level == 3:
            for y in range(0, STREET, 4):
                for x in range(-4 if (y // 4) % 2 else 0, W, 8):
                    d.line([(x, y), (x + 7, y)], fill=C("#191412"))

    if level >= 2:                              # the storey above: sash windows, one lit by a candle
        for (wx, lit) in ((30, False), (98, True)):
            d.rectangle((wx - 2, 0, wx + 30, 22), fill=C("#121a15"))
            d.rectangle((wx - 3, 22, wx + 31, 24), fill=C("#2b2a33"))         # the stone sill
            if lit:
                e.rectangle((wx, 2, wx + 28, 20), fill=C("#584230") + (255,))
                e.point((wx + 14, 14), fill=C("#fbefcf") + (255,)); e.point((wx + 14, 15), fill=C("#e3bf7a") + (255,))
                outside_lamps.append((wx + 14, 14, 26, 0.35))
            else:
                d.rectangle((wx, 2, wx + 28, 20), fill=C("#17242a"))
            for k in range(wx, wx + 29, 7):
                (e if lit else d).line([(k, 2), (k, 20)], fill=C("#121a15") + ((255,) if lit else ()))
            (e if lit else d).line([(wx, 11), (wx + 28, 11)], fill=C("#121a15") + ((255,) if lit else ()))

    # the fascia, the awning (rolled, quiet), the frame: near-black green and brown
    d.rectangle((FX0 - 5, FY0 - 16, FX1 + 5, FY0 - 1), fill=C("#121a15"))
    d.line([(FX0 - 5, FY0 - 16), (FX1 + 5, FY0 - 16)], fill=C("#2a3d31"))
    d.line([(FX0 - 5, FY0 - 1), (FX1 + 5, FY0 - 1)], fill=C("#1f2e25"))
    if level >= 2:
        for x in range(FX0 - 7, FX1 + 8):       # a rolled canvas awning in dark stripes
            c = C("#2a2019") if ((x - FX0) // 5) % 2 else C("#1f1813")
            d.line([(x, FY0 - 22), (x, FY0 - 17)], fill=c)
        d.line([(FX0 - 7, FY0 - 22), (FX1 + 7, FY0 - 22)], fill=C("#36291f"))
        for x in range(FX0 - 4, FX1 + 4, 4):    # the fascia's carved moulding
            d.point((x, FY0 - 3), fill=C("#2a3d31"))
    # pilasters at the sides of the front
    for px in (FX0 - 5, FX1 + 1):
        d.rectangle((px, FY0 - 1, px + 4, FY1 + 2), fill=C("#121a15"))
        d.line([(px + 1, FY0), (px + 1, FY1 + 1)], fill=C("#1f2e25"))
    d.rectangle((FX0, FY0, FX1, FY1), fill=C("#16211b"))
    d.rectangle((FX0 + 2, GY1 + 3, FX1 - 2, FY1 - 2), fill=C("#121a15"))     # the stall riser, panelled
    for px in range(FX0 + 5, FX1 - 6, 20):
        d.rectangle((px, GY1 + 6, px + 15, FY1 - 5), outline=C("#1f2e25"))

    # behind the glass
    inner = Image.new("RGB", (W, H)); idr = ImageDraw.Draw(inner)
    for y in range(GY0, GY1 + 1):
        t = (y - GY0) / (GY1 - GY0)
        idr.line([(GX0, y), (GX1, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(C("#1f1813"), C("#2a2019"))))
    if level == 3:                              # the back room: a desk, the old man reading, his lamp, his pipe smoke
        idr.rectangle((40, 104, 92, 140), fill=C("#1f1813"))                    # the back wall, a doorway
        idr.rectangle((60, 106, 74, 128), fill=C("#15110e"))
        idr.rectangle((46, 126, 86, 129), fill=C("#584230"))                    # the desk top
        idr.rectangle((48, 129, 51, 140), fill=C("#36291f")); idr.rectangle((81, 129, 84, 140), fill=C("#36291f"))
        # the old man: seated, bent over a book, grey hair and beard, a dark coat
        idr.rectangle((58, 112, 72, 126), fill=C("#3d3b46"))                    # coat
        idr.line([(58, 112), (58, 126)], fill=C("#2b2a33"))
        idr.rectangle((61, 104, 67, 110), fill=C("#c99f68"))                    # face, turned down to the book
        idr.line([(61, 104), (61, 110)], fill=C("#a8845a"))                     # shadow side
        idr.line([(63, 107), (64, 107)], fill=C("#463426")); idr.line([(66, 107), (66, 107)], fill=C("#463426"))   # eyes, lowered
        idr.point((65, 108), fill=C("#a8845a"))                                 # nose
        idr.rectangle((60, 101, 68, 103), fill=C("#a39fa3")); idr.line([(60, 103), (60, 106)], fill=C("#a39fa3"))   # white hair
        idr.rectangle((62, 110, 67, 113), fill=C("#c9c2b0")); idr.line([(61, 110), (61, 111)], fill=C("#a39fa3"))   # beard
        idr.rectangle((54, 122, 66, 126), fill=C("#fbefcf")); idr.line([(60, 122), (60, 126)], fill=C("#8a6a48"))   # the open book
        idr.line([(66, 125), (70, 122)], fill=C("#c99f68"))                     # a hand turning the page
        idr.line([(67, 111), (72, 112)], fill=C("#36291f")); idr.rectangle((72, 110, 73, 112), fill=C("#6e533a"))   # the pipe
        idr.rectangle((78, 119, 82, 125), fill=C("#584230")); idr.rectangle((78, 115, 82, 118), fill=C("#a9bcbc"))  # an oil lamp
        e.rectangle((79, 116, 81, 117), fill=C("#f4dca0") + (255,))
        inside_lamps.append((80, 117, 34, 1.1))
        for k in range(14):                     # smoke curling up from the pipe
            idr.point((73 + int(2 * math.sin(k / 2.2)) + k // 5, 108 - k * 2), fill=C("#7a7680" if k < 7 else "#57545e"))
        shelves = [80, 146]
    elif level == 2:
        shelves = [80, 112, 146]
    else:
        shelves = [146]
    for sy in shelves:
        x0 = GX0 if not (level == 3 and sy == 146) else GX0
        idr.rectangle((GX0, sy, GX1, sy + 2), fill=C("#463426")); idr.line([(GX0, sy), (GX1, sy)], fill=C("#6e533a"))

    def jar(x, base, h, tint):
        idr.rectangle((x, base - h, x + 4, base - 1), fill=C(tint)); idr.rectangle((x + 1, base - h - 2, x + 3, base - h - 1), fill=C("#57545e"))
        idr.point((x + 1, base - h + 1), fill=C("#7d9799"))

    def candle(x, base, strength=0.5):
        idr.rectangle((x, base - 5, x + 1, base - 1), fill=C("#e3d9c0") if False else C("#c9bea5"))
        e.point((x, base - 7), fill=C("#fbefcf") + (255,)); e.point((x, base - 6), fill=C("#e3bf7a") + (255,))
        inside_lamps.append((x, base - 6, 16, strength))

    if level >= 2:                              # the top shelf: jars, a globe, books, a candle, a clock
        jar(29, 80, 7, "#2c434a"); jar(35, 80, 5, "#2a3d31")
        idr.ellipse((44, 70, 51, 77), fill=C("#203239")); idr.point((46, 72), fill=C("#3d585e")); idr.line([(47, 77), (47, 79)], fill=C("#463426"))
        for i in range(6):
            h = r.randint(5, 8); idr.rectangle((100 + i * 2, 80 - h, 101 + i * 2, 79), fill=C(r.choice(["#3a1614", "#1f2e25", "#36291f", "#2b2a33"])))
        candle(116, 80, 0.45)
        idr.ellipse((122, 71, 129, 78), fill=C("#2a2019")); idr.ellipse((123, 72, 128, 77), fill=C("#c9bea5")); idr.point((125, 74), fill=C("#15110e"))
    if level == 2:                              # the middle shelf
        idr.polygon([(30, 103), (35, 103), (32, 107), (35, 111), (30, 111), (32, 107)], fill=C("#a8845a"))
        idr.rectangle((39, 105, 47, 111), fill=C("#463426")); idr.point((43, 108), fill=C("#a8845a"))
        idr.rectangle((110, 104, 113, 111), fill=C("#584230")); idr.ellipse((109, 101, 114, 105), fill=C("#6e533a"))
        candle(124, 112, 0.35)
    if level >= 2:                              # the sill, left: bottles and a shell
        for i, c in enumerate(["#2c434a", "#2a3d31", "#3a1614"]):
            x = 29 + i * 5; idr.rectangle((x, 138, x + 3, 145), fill=C(c)); idr.rectangle((x + 1, 135, x + 2, 137), fill=C(c))
        idr.ellipse((46, 140, 52, 145), fill=C("#a8845a"))

    # the prized cards, fanned on a stand on the sill at the right, under a narrow beam
    for (cx, cy, art, tilt) in ((106, 133, "#3a5241", -2), (114, 131, "#55211c", 0), (122, 133, "#3d585e", 2)):
        idr.polygon([(cx + tilt, cy), (cx + 9 + tilt, cy), (cx + 9, cy + 13), (cx, cy + 13)], fill=C("#0b0908"))
        idr.polygon([(cx + 1 + tilt, cy + 1), (cx + 8 + tilt, cy + 1), (cx + 8, cy + 12), (cx + 1, cy + 12)], fill=C("#c99f68"))
        idr.polygon([(cx + 2 + tilt, cy + 2), (cx + 7 + tilt, cy + 2), (cx + 7, cy + 7), (cx + 2, cy + 7)], fill=C(art))
        if level >= 2:
            idr.line([(cx + 2, cy + 9), (cx + 6, cy + 9)], fill=C("#8a6a48")); idr.line([(cx + 2, cy + 11), (cx + 5, cy + 11)], fill=C("#8a6a48"))
    idr.rectangle((104, 146, 134, 148), fill=C("#463426")); idr.line([(104, 146), (134, 146)], fill=C("#a8845a"))
    spot = np.exp(-(((XX - 119) / 14) ** 2 + ((YY - 140) / 9) ** 2))
    cone = np.clip(1 - np.abs(XX - 119 - (YY - 140) * 0.12) / (3 + (YY - GY0) * 0.11), 0, 1) * ((YY > GY0) & (YY < 149))
    ia = np.asarray(inner).astype(float)
    warm = np.zeros((H, W))
    for (lx, ly, rad, s) in inside_lamps:
        warm += np.clip(1 - np.hypot(XX - lx, YY - ly) / rad, 0, 1) ** 1.5 * s
    ia = ia * (0.55 + warm[..., None] * np.array([1.3, 1.0, 0.6])) + (spot * 0.55 + cone * 0.35)[..., None] * np.array([150, 130, 92])
    arr = np.asarray(img).astype(float)
    g = (XX >= GX0) & (XX <= GX1) & (YY >= GY0) & (YY <= GY1)
    arr[g] = ia[g]
    sheen = np.clip(np.sin((XX + YY * 0.8) / 9.0) * 0.5 + 0.5, 0, 1) ** 8 * 0.1 + 0.03
    arr[g] = arr[g] * (1 - sheen[g, None]) + sheen[g, None] * np.array(C("#7d9799"), float)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)

    # the glazing: small Victorian panes in the transom, a central glazing bar
    d.rectangle((FX0 + 2, FY0 + 2, FX1 - 2, GY0 - 2), fill=C("#121a15"))
    for x in range(FX0 + 3, FX1 - 2, 12 if level > 1 else 24):
        d.rectangle((x + 1, FY0 + 3, x + (10 if level > 1 else 22), GY0 - 3), fill=C("#17242a"))
        if level > 1:
            d.point((x + 3, FY0 + 4), fill=C("#3d585e"))
    if level >= 2:
        for x in range(GX0 + 27, GX1, 27):      # thin glazing bars over the big glass
            d.line([(x, GY0), (x, GY1)], fill=C("#121a15"))
        if level == 3:
            d.line([(GX0, 98), (GX1, 98)], fill=C("#121a15"))
    d.rectangle((GX0 - 2, GY0 - 2, GX1 + 2, GY1 + 2), outline=C("#121a15"))
    if level >= 2:
        for _ in range(18 if level == 2 else 30):   # rain on the glass
            x = r.randint(GX0 + 1, GX1 - 1); y = r.randint(GY0 + 1, GY1 - 6); L = r.choice([0, 0, 2, 3, 4])
            for k in range(L + 1):
                d.point((x, y + k), fill=C("#3d585e") if k < L else C("#7d9799"))

    # the name in gold leaf on the glass, at the card's centre
    big = Image.new("L", (W * 8, H * 8)); bd = ImageDraw.Draw(big)
    CINZEL = str(pathlib.Path(__file__).parent / "fonts" / "cinzel-400.woff")
    if font is None and level == 3:
        font = (CINZEL, 190, 0.0)      # Cam, Dec 9: gold Cinzel capitals for the working back
    fpath, fsize, shear = font or (FONT, 230 if level > 1 else 260, 0.22)
    font = ImageFont.truetype(fpath, fsize)
    tb = bd.textbbox((0, 0), "Rumor", font=font); tw, th = tb[2] - tb[0], tb[3] - tb[1]
    cy = 81 if level == 3 else 106
    bd.text((80 * 8 - tw / 2 - tb[0], cy * 8 - th / 2 - tb[1]), "Rumor", font=font, fill=255)
    big = big.transform(big.size, Image.AFFINE, (1, shear, -shear * cy * 8, 0, 1, 0), resample=Image.BICUBIC)
    small = np.asarray(big.resize((W, H), Image.LANCZOS)).astype(float) / 255
    ink = small > 0.42
    edge = gaussian_filter(ink.astype(float), 0.8) > 0.12
    arr = np.asarray(img).astype(float)
    arr[edge & ~ink] = C(edge_c); arr[ink] = C(fill_c)
    arr[ink & np.roll(~ink, 1, axis=0)] = C(hi_c)
    ys, xs = np.nonzero(ink); fy = ys.max() + 3
    for x in range(xs.min() + 4, xs.max() - 3):
        if abs(x - 80) > 3: arr[fy, x] = C(flo_c)
    arr[fy - 1, 80] = arr[fy + 1, 80] = arr[fy, 79] = arr[fy, 81] = C(fill_c if fill_c != "#742f26" else "#e3bf7a")
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)

    # the pavement: big worn flagstones, a granite kerb
    d.rectangle((0, FY1 + 1, W, STREET), fill=C("#2b2a33"))
    for x in range(0, W, 19 if level > 1 else 40):
        d.line([(x, FY1 + 2), (x - 2, STREET - 2)], fill=C("#1c1b22"))
    d.line([(0, FY1 + 1), (W, FY1 + 1)], fill=C("#3d3b46"))
    d.rectangle((0, STREET - 2, W, STREET), fill=C("#3d3b46")); d.line([(0, STREET - 2), (W, STREET - 2)], fill=C("#57545e"))

    # the road: cobbles in perspective, small and far at the kerb, large and near at the bottom
    VX, ZF, ZN = 80, 4.0, 0.62
    K = (H - STREET) / (1 / ZN - 1 / ZF)
    yz = lambda z: STREET + 1 + K * (1 / z - 1 / ZF)
    d.rectangle((0, STREET + 1, W, H), fill=C("#0b0908"))
    z, row = ZF, 0
    step = 0.55 if level > 1 else 0.8
    while z > ZN * 0.9:
        z2 = z * (0.86 if level > 1 else 0.8)
        y1, y2 = yz(z), yz(z2)
        s1, s2 = K / z, K / z2
        u = -30.0 + (step / 2 if row % 2 else 0)
        while u < 30.0:
            xa1, xb1, xa2, xb2 = VX + u * s1, VX + (u + step) * s1, VX + u * s2, VX + (u + step) * s2
            if max(xb1, xb2) >= 0 and min(xa1, xa2) <= W:
                gap = max(0.5, (y2 - y1) * 0.1)
                poly = [(xa1 + gap, y1 + gap), (xb1 - gap, y1 + gap), (xb2 - gap, y2 - gap), (xa2 + gap, y2 - gap)]
                d.polygon(poly, fill=C(r.choice(["#2b2a33", "#3d3b46", "#2a2019", "#2b2a33", "#36291f"])))
                hx, hy = (poly[0][0] + poly[1][0]) / 2, poly[0][1] + max(0, (y2 - y1) * 0.2)
                d.line([(hx - (xb1 - xa1) * 0.25, hy), (hx + (xb1 - xa1) * 0.2, hy)], fill=C("#57545e"))   # a wet, rounded top
            u += step
        z, row = z2, row + 1

    # gas street lamp on the pavement, left
    lx = 13
    d.rectangle((lx - 1, 40, lx + 1, FY1 + 4), fill=C("#1c1b22")); d.rectangle((lx - 3, FY1 + 2, lx + 3, FY1 + 5), fill=C("#1c1b22"))
    d.line([(lx - 3, 40), (lx + 3, 40)], fill=C("#1c1b22"))
    d.polygon([(lx - 3, 39), (lx + 3, 39), (lx + 5, 29), (lx - 5, 29)], fill=C("#1c1b22"))          # lantern, wider at the top
    e.polygon([(lx - 2, 38), (lx + 2, 38), (lx + 4, 30), (lx - 4, 30)], fill=C("#f4dca0") + (255,))
    e.line([(lx, 30), (lx, 38)], fill=C("#1c1b22") + (255,))
    d.polygon([(lx - 6, 29), (lx, 24), (lx + 6, 29)], fill=C("#1c1b22")); d.line([(lx, 20), (lx, 24)], fill=C("#1c1b22"))
    d.point((lx, 19), fill=C("#1c1b22")); d.line([(lx - 6, 41), (lx + 6, 41)], fill=C("#1c1b22"))           # the ladder bar
    outside_lamps.append((lx, 34, 70 if level > 1 else 60, 0.95))
    if level >= 2:                              # a lantern on a bracket by the door
        d.line([(FX1 + 6, 56), (FX1 + 12, 56)], fill=C("#1c1b22"))
        d.rectangle((FX1 + 9, 58, FX1 + 13, 64), fill=C("#1c1b22")); e.rectangle((FX1 + 10, 59, FX1 + 12, 63), fill=C("#e3bf7a") + (255,))
        outside_lamps.append((FX1 + 11, 61, 30, 0.5))
    if level == 3:                              # the passer-by, hooded, life size, right by the window, cut by the edge
        px, top = 139, 92                       # umbrella top; feet on the pavement at FY1 + 6
        d.chord((px - 16, top, px + 34, top + 26), 180, 360, fill=C("#0b0908"))                          # black umbrella
        d.arc((px - 16, top, px + 34, top + 26), 200, 260, fill=C("#36291f"))                            # a faint rim of window light
        for k in range(px - 13, px + 34, 8):
            d.point((k, top + 13), fill=C("#15110e"))
        d.line([(px + 9, top - 3), (px + 9, top)], fill=C("#0b0908"))
        d.line([(px + 9, top + 13), (px + 9, top + 34)], fill=C("#15110e"))                              # shaft
        d.polygon([(px + 2, top + 22), (px + 3, top + 16), (px + 7, top + 13), (px + 12, top + 15), (px + 13, top + 23)], fill=C("#0b0908"))   # hood up
        d.polygon([(px + 1, top + 23), (px + 14, top + 23), (px + 20, FY1 + 3), (px - 3, FY1 + 3)], fill=C("#0b0908"))   # long black coat
        d.line([(px + 1, top + 23), (px - 3, FY1 - 2)], fill=C("#1f1813"))                             # its edge against the glass
        d.line([(px + 4, top + 33), (px + 8, top + 30)], fill=C("#2a2019"))                              # hand on the shaft
        d.rectangle((px - 1, FY1 + 3, px + 3, FY1 + 7), fill=C("#0b0908")); d.rectangle((px - 3, FY1 + 6, px + 3, FY1 + 7), fill=C("#0b0908"))    # boots under the hem
        d.rectangle((px + 13, FY1 + 3, px + 17, FY1 + 6), fill=C("#0b0908")); d.rectangle((px + 13, FY1 + 5, px + 19, FY1 + 6), fill=C("#0b0908"))

    # light: cold night outside, warm window spill, the lamps
    arr = np.asarray(img).astype(float)
    warm = np.zeros((H, W))
    for (lx_, ly_, rad, s) in outside_lamps:
        warm += np.clip(1 - np.hypot(XX - lx_, (YY - ly_) * 0.85) / rad, 0, 1) ** 1.4 * s
    spill = np.exp(-(((XX - 80) / 55) ** 2)) * np.clip((YY - FY1) / 6, 0, 1) * np.clip(1 - (YY - FY1) / 70, 0, 1) * 0.55
    outside = ~g
    lit = arr.copy()
    lit[outside] = arr[outside] * np.array([0.6, 0.68, 0.84]) + arr[outside] * (warm[outside] + spill[outside])[:, None] * np.array([1.15, 0.88, 0.5])
    em = np.asarray(emit).astype(float); ea = em[..., 3] > 0
    lit[ea] = em[ea][:, :3]
    out = Image.fromarray(np.clip(lit, 0, 255).astype(np.uint8)); od = ImageDraw.Draw(out)
    # the window and the lamp reflected on the wet road, as broken streaks
    for _ in range(26 if level > 1 else 14):
        x = r.randint(GX0, GX1); y = r.randint(STREET + 4, H - 8)
        od.line([(x, y), (x + r.randint(1, 3), y)], fill=C(r.choice(["#8a6a48", "#6e533a", "#a8845a"])))
    for _ in range(8):
        x = 13 + r.randint(-3, 3); y = r.randint(STREET + 4, H - 8)
        od.line([(x, y), (x + r.randint(1, 2), y)], fill=C("#c99f68"))
    for _ in range({1: 50, 2: 110, 3: 190}[level]):    # rain
        x = r.randint(-10, W); y = r.randint(-10, H); L = r.randint(3, 7)
        for k in range(L):
            px, py = x + k // 3, y + k
            if 0 <= px < W and 0 <= py < H:
                b = out.getpixel((px, py))
                od.point((px, py), fill=tuple(min(255, int(bb * 0.55 + v * 0.45)) for bb, v in zip(b, C("#a9bcbc"))))
    if level >= 2:
        for _ in range(20):
            x = r.randint(2, W - 3); y = r.randint(STREET + 4, H - 8)
            od.point((x - 1, y), fill=C("#587378")); od.point((x + 1, y), fill=C("#587378")); od.point((x, y - 1), fill=C("#7d9799"))

    q = Image.fromarray(quantize(np.asarray(out).astype(float)))
    if level == 3:                              # crisp faces, drawn after the dither so they stay clean
        qd = ImageDraw.Draw(q)
        key = {"H": "#a39fa3", "h": "#7a7680", "S": "#c99f68", "s": "#a8845a", "d": "#463426", "B": "#c9c2b0", "b": "#a39fa3", "k": "#2b2a33"}
        sprite = [".HHHHHH..",
                  "HHHHHHHH.",
                  "HhsSSSSH.",
                  "HsSSSSSh.",
                  "HsddSdds.",
                  "hsSSSSSs.",
                  ".sSSSsS..",
                  ".sSSSSs..",
                  ".bBBBBb..",
                  ".bBBBBb..",
                  "..bBBb..."]
        for j, row in enumerate(sprite):
            for i, ch in enumerate(row):
                if ch != ".":
                    qd.point((60 + i, 101 + j), fill=C(key[ch]))
        px, top = 139, 92                       # the walker: a shaded profile and a cool rim along the window side
        for a in range(200, 300, 3):            # rim on the umbrella's window side
            t = math.radians(a); x = px + 9 + 25 * math.cos(t); y = top + 13 + 13 * math.sin(t)
            if 6 <= x < W - 6: qd.point((int(x), int(y)), fill=C("#57545e"))
        for y in range(top + 23, FY1 + 3):      # a faint rim down the coat's edge
            x = int(px + 1 - (y - top - 23) * 4 / (FY1 + 3 - top - 23))
            qd.point((x, y), fill=C("#2b2a33"))
        qd.line([(px - 3, FY1 + 7), (px + 3, FY1 + 7)], fill=C("#2b2a33"))   # boot toes catching a little light
        qd.line([(px + 13, FY1 + 6), (px + 19, FY1 + 6)], fill=C("#2b2a33"))
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, W - 1, H - 1), radius=5, fill=C("#0b0908") + (255,))
    card.paste(q.crop((6, 6, W - 6, H - 6)), (6, 6))
    card.save(OUT / f"{name}_1x.png")
    card.resize((W * 2, H * 2), Image.NEAREST).save(OUT / f"{name}.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render(1, "cardback_simple", 3)
    render(2, "cardback_middle", 8)
    render(3, "cardback_detailed", 11)
    print("wrote three card backs to", OUT)
