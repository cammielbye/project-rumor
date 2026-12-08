#!/usr/bin/env python3
"""Card back, first draft (Cam, Dec 8): a rainy cobblestone street at night, a dimly lit shop window with the shop's
name, "Rumor", painted in italic in the middle of the glass. Curios and trinkets on the shelves behind it, and a few
cards in the corner under a dim spotlight, like prized possessions.

Pixel art at 160x224, scaled x2 to 320x448 (the card size used by the Framework Set), with the 2 mm corner and a plain
black border (meta cards' border). Run: python3 cardback.py <out folder>"""
import math, random, sys, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
W, H = 160, 224
PAL = ["#0b0908", "#15110e", "#1f1813", "#2a2019", "#36291f", "#463426", "#584230", "#6e533a", "#8a6a48", "#a8845a",
       "#c99f68", "#e3bf7a", "#f4dca0", "#fbefcf",
       "#10181a", "#17242a", "#203239", "#2c434a", "#3d585e", "#587378", "#7d9799", "#a9bcbc",
       "#16211b", "#1f2e25", "#2a3d31", "#3a5241", "#4f6a52",
       "#3a1614", "#55211c", "#742f26", "#93422f",
       "#2b2a33", "#3d3b46", "#57545e", "#7a7680", "#a39fa3"]
hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
P = np.array([hexrgb(h) for h in PAL], float)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.5
YY, XX = np.mgrid[0:H, 0:W]
C = hexrgb
r = random.Random(8)
rng = np.random.default_rng(8)

# the shop front
FX0, FX1, FY0, FY1 = 14, 145, 46, 176          # outer wooden frame
GX0, GX1, GY0, GY1 = 22, 137, 62, 160          # glass


def quantize(arr, spread=20):
    a = arr + (BAYER[YY % 4, XX % 4] * spread)[..., None]
    d = (((a[:, :, None, :] - P[None, None]) ** 2) * np.array([.9, 1.2, .7])).sum(-1)
    return P[d.argmin(-1)].astype(np.uint8)


def main():
    img = Image.new("RGB", (W, H), C("#15110e")); d = ImageDraw.Draw(img)
    emit = Image.new("RGBA", (W, H), (0, 0, 0, 0)); e = ImageDraw.Draw(emit)
    lamps = []

    # the wall above and around: wet dark stone blocks
    for y in range(0, FY1 + 4, 6):
        off = 0 if (y // 6) % 2 else 5
        for x in range(-off, W, 11):
            c = C(r.choice(["#1f1813", "#211b17", "#1f1813", "#2a2019"]))
            d.rectangle((x + 1, y + 1, x + 10, y + 5), fill=c)
    d.rectangle((30, 0, 60, 18), fill=C("#15110e")); d.rectangle((32, 2, 58, 16), fill=C("#203239"))   # the storey above
    d.line([(45, 2), (45, 16)], fill=C("#15110e")); d.line([(32, 9), (58, 9)], fill=C("#15110e"))
    d.rectangle((96, 0, 122, 18), fill=C("#15110e")); e.rectangle((98, 2, 120, 16), fill=C("#6e533a") + (255,))
    e.line([(109, 2), (109, 16)], fill=C("#36291f") + (255,)); e.line([(98, 9), (120, 9)], fill=C("#36291f") + (255,))
    # the fascia board over the window, deep green paint
    d.rectangle((FX0 - 4, FY0 - 14, FX1 + 4, FY0 - 1), fill=C("#1f2e25"))
    d.line([(FX0 - 4, FY0 - 14), (FX1 + 4, FY0 - 14)], fill=C("#3a5241"))
    d.line([(FX0 - 4, FY0 - 2), (FX1 + 4, FY0 - 2)], fill=C("#16211b"))
    for x in range(FX0, FX1, 3):                # a carved dentil strip under it
        d.point((x, FY0 - 1), fill=C("#3a5241"))
    for x in range(FX0 - 6, FX1 + 7):          # a striped awning over the fascia, scalloped edge
        stripe = C("#55211c") if ((x - FX0) // 6) % 2 else C("#3a1614")
        d.line([(x, FY0 - 24), (x, FY0 - 16)], fill=stripe)
        if (x - FX0) % 6 in (1, 2, 3, 4):
            d.point((x, FY0 - 15), fill=stripe)
    d.line([(FX0 - 6, FY0 - 25), (FX1 + 6, FY0 - 25)], fill=C("#742f26"))
    # a hanging sign on a bracket at the right: a card, so the shop says what it sells
    d.line([(148, 30), (159, 30)], fill=C("#2b2a33")); d.line([(150, 30), (150, 33)], fill=C("#2b2a33")); d.line([(156, 30), (156, 33)], fill=C("#2b2a33"))
    d.rectangle((148, 34, 158, 48), fill=C("#36291f")); d.rectangle((150, 36, 156, 46), fill=C("#c99f68")); d.rectangle((151, 37, 155, 41), fill=C("#742f26"))
    # the frame
    d.rectangle((FX0, FY0, FX1, FY1), fill=C("#1f2e25"))
    d.rectangle((FX0 + 2, FY0 + 2, FX1 - 2, FY1 - 2), fill=C("#2a3d31"))
    # the stall riser under the window: panelled wood
    d.rectangle((FX0 + 2, GY1 + 3, FX1 - 2, FY1 - 2), fill=C("#1f2e25"))
    for px in range(FX0 + 6, FX1 - 6, 22):
        d.rectangle((px, GY1 + 6, px + 17, FY1 - 5), outline=C("#2a3d31"))

    # behind the glass: the shop, dim and warm
    inner = Image.new("RGB", (W, H)); idr = ImageDraw.Draw(inner)
    for y in range(GY0, GY1 + 1):
        t = (y - GY0) / (GY1 - GY0)
        idr.line([(GX0, y), (GX1, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(C("#2a2019"), C("#36291f"))))
    shelves = [84, 138]
    for sy in shelves:
        idr.rectangle((GX0, sy, GX1, sy + 2), fill=C("#584230")); idr.line([(GX0, sy), (GX1, sy)], fill=C("#8a6a48"))
    idr.rectangle((GX0, 152, GX1, GY1), fill=C("#463426"))       # the display sill
    idr.line([(GX0, 152), (GX1, 152)], fill=C("#8a6a48"))

    def jar(x, base, h, tint):
        idr.rectangle((x, base - h, x + 5, base - 1), fill=C(tint)); idr.rectangle((x + 1, base - h - 2, x + 4, base - h - 1), fill=C("#57545e"))
        idr.point((x + 1, base - h + 1), fill=C("#a9bcbc"))

    def books(x, base, n):
        for i in range(n):
            h = r.randint(6, 9)
            idr.rectangle((x + i * 2, base - h, x + i * 2 + 1, base - 1), fill=C(r.choice(["#55211c", "#2a3d31", "#463426", "#3d3b46", "#742f26"])))
        return x + n * 2

    # top shelf: jars, a globe, books, a candle
    jar(26, 84, 7, "#3d585e"); jar(33, 84, 5, "#4f6a52")
    idr.ellipse((44, 73, 52, 81), fill=C("#2c434a")); idr.point((46, 75), fill=C("#587378")); idr.point((49, 78), fill=C("#3a5241"))
    idr.line([(48, 81), (48, 83)], fill=C("#584230"))
    books(102, 84, 6)
    idr.rectangle((118, 78, 119, 83), fill=C("#e3d9c0")); e.point((118, 76), fill=C("#fbefcf") + (255,)); e.point((118, 77), fill=C("#e3bf7a") + (255,))
    lamps.append((118, 77, 18, 0.55))
    jar(124, 84, 6, "#2c434a")
    # bottom shelf: bottles, a skull-shaped tobacco jar would be too much: shells, a compass box, a lantern
    for i, c in enumerate(["#2c434a", "#3a5241", "#55211c"]):
        x = 26 + i * 5; idr.rectangle((x, 130, x + 3, 137), fill=C(c)); idr.rectangle((x + 1, 127, x + 2, 129), fill=C(c)); idr.point((x + 1, 131), fill=C("#a9bcbc"))
    idr.ellipse((44, 132, 50, 137), fill=C("#c99f68")); idr.point((46, 133), fill=C("#e3bf7a"))
    # the prized cards: three, fanned on a little stand on the sill, lower right, under a narrow beam from above
    for (cx, cy, art, tilt) in ((106, 136, "#4f6a52", -2), (114, 134, "#742f26", 0), (122, 136, "#3d585e", 2)):
        idr.polygon([(cx + tilt, cy), (cx + 9 + tilt, cy), (cx + 9, cy + 13), (cx, cy + 13)], fill=C("#0b0908"))
        idr.polygon([(cx + 1 + tilt, cy + 1), (cx + 8 + tilt, cy + 1), (cx + 8, cy + 12), (cx + 1, cy + 12)], fill=C("#c99f68"))
        idr.polygon([(cx + 2 + tilt, cy + 2), (cx + 7 + tilt, cy + 2), (cx + 7, cy + 7), (cx + 2, cy + 7)], fill=C(art))
        idr.line([(cx + 2, cy + 9), (cx + 6, cy + 9)], fill=C("#8a6a48")); idr.line([(cx + 2, cy + 11), (cx + 5, cy + 11)], fill=C("#8a6a48"))
    idr.rectangle((104, 149, 134, 151), fill=C("#584230")); idr.line([(104, 149), (134, 149)], fill=C("#a8845a"))
    spot = np.exp(-(((XX - 119) / 15) ** 2 + ((YY - 143) / 10) ** 2))
    cone = np.clip(1 - np.abs(XX - 119 - (YY - 143) * 0.12) / (3 + (YY - GY0) * 0.11), 0, 1) * ((YY > GY0) & (YY < 152))
    ia = np.asarray(inner).astype(float)
    warm = np.zeros((H, W))
    for (lx, ly, rad, s) in lamps:
        warm += np.clip(1 - np.hypot(XX - lx, YY - ly) / rad, 0, 1) ** 1.5 * s
    ia = ia * (0.6 + warm[..., None] * np.array([1.2, 0.95, 0.6])) + (spot * 0.85 + cone * 0.4)[..., None] * np.array([150, 132, 96])
    ia = ia * (0.75 + 0.35 * np.exp(-(((XX - 80) / 70) ** 2 + ((YY - 110) / 60) ** 2)))[..., None]
    arr = np.asarray(img).astype(float)
    g = (XX >= GX0) & (XX <= GX1) & (YY >= GY0) & (YY <= GY1)
    arr[g] = ia[g]

    # the glass: a faint cool sheen, diagonal reflections, rain on it
    sheen = np.clip(np.sin((XX + YY * 0.8) / 9.0) * 0.5 + 0.5, 0, 1) ** 8 * 0.12 + 0.04
    arr[g] = arr[g] * (1 - sheen[g, None]) + sheen[g, None] * np.array(C("#7d9799"), float)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    for _ in range(26):                         # drops and runs on the glass
        x = r.randint(GX0 + 1, GX1 - 1); y = r.randint(GY0 + 1, GY1 - 8); L = r.choice([0, 0, 2, 3, 5])
        for k in range(L + 1):
            d.point((x, y + k), fill=C("#587378") if k < L else C("#a9bcbc"))
    # mullions: transom panes along the top, a central bar in the lower half
    d.rectangle((GX0, GY0, GX1, GY0 + 1), fill=C("#1f2e25"))
    for x in range(GX0, GX1 + 1, 23):
        d.line([(x, FY0 + 2), (x, GY0)], fill=C("#1f2e25"))
    d.rectangle((FX0 + 2, FY0 + 2, FX1 - 2, GY0 - 1), outline=C("#1f2e25"))
    for x in range(GX0 + 1, GX1, 23):            # the transom glass, darker
        d.rectangle((x + 1, FY0 + 4, x + 21, GY0 - 2), fill=C("#203239"))
        d.line([(x + 3, FY0 + 5), (x + 8, FY0 + 5)], fill=C("#3d585e"))
    d.rectangle((GX0 - 2, GY0 - 2, GX1 + 2, GY1 + 2), outline=C("#16211b"))
    d.line([(GX0 - 1, GY0 - 1), (GX1 + 1, GY0 - 1)], fill=C("#3a5241"))

    # the name, painted on the glass: warm cream with a dark edge and a thin flourish
    big = Image.new("L", (W * 8, H * 8)); bd = ImageDraw.Draw(big)
    font = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-BoldItalic.ttf", 230)
    tb = bd.textbbox((0, 0), "Rumor", font=font); tw, th = tb[2] - tb[0], tb[3] - tb[1]
    cx, cy = 80 * 8, 111 * 8
    bd.text((cx - tw / 2 - tb[0], cy - th / 2 - tb[1]), "Rumor", font=font, fill=255)
    big = big.transform(big.size, Image.AFFINE, (1, 0.22, -0.22 * 111 * 8, 0, 1, 0), resample=Image.BICUBIC)
    small = np.asarray(big.resize((W, H), Image.LANCZOS)).astype(float) / 255
    ink = small > 0.42
    edge = gaussian_filter(ink.astype(float), 0.8) > 0.12
    arr = np.asarray(img).astype(float)
    arr[edge & ~ink] = C("#1f1813")
    arr[ink] = C("#e3bf7a")
    hi = ink & np.roll(~ink, 1, axis=0)
    arr[hi] = C("#f4dca0")
    ys, xs = np.nonzero(ink)
    fy = ys.max() + 3
    for x in range(xs.min() + 4, xs.max() - 3):  # the flourish under the name
        if abs(x - 80) > 3:
            arr[fy, x] = C("#c99f68")
    arr[fy - 1, 80] = arr[fy + 1, 80] = arr[fy, 79] = arr[fy, 81] = C("#e3bf7a")
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)

    # a lantern on a bracket by the door frame, left
    d.line([(6, 52), (12, 52)], fill=C("#36291f")); d.line([(8, 52), (8, 55)], fill=C("#36291f"))
    d.rectangle((5, 56, 11, 64), fill=C("#2b2a33")); e.rectangle((6, 57, 10, 63), fill=C("#f4dca0") + (255,))
    d.line([(5, 65), (11, 65)], fill=C("#2b2a33"))
    lamps_out = [(8, 60, 46, 0.9), (80, 112, 90, 0.35)]

    # the street: wet cobbles catching the window's glow
    d.rectangle((0, FY1 + 1, W, H), fill=C("#15110e"))
    for row, y in enumerate(range(FY1 + 4, H, 5)):
        off = 0 if row % 2 else 4
        for x in range(-off, W, 8):
            c = C(r.choice(["#2b2a33", "#3d3b46", "#2a2019", "#2b2a33", "#36291f"]))
            d.rounded_rectangle((x + 1, y, x + 7, min(H - 1, y + 3)), radius=1, fill=c)
            d.point((x + 2, y), fill=C("#57545e"))
    d.rectangle((0, FY1 + 1, W, FY1 + 3), fill=C("#3d3b46"))          # the kerb of the shop step
    d.line([(0, FY1 + 1), (W, FY1 + 1)], fill=C("#57545e"))

    # light everything: cold blue night, the window's warm spill, the lantern
    arr = np.asarray(img).astype(float)
    warm = np.zeros((H, W))
    for (lx, ly, rad, s) in lamps_out:
        warm += np.clip(1 - np.hypot(XX - lx, (YY - ly) * 0.9) / rad, 0, 1) ** 1.4 * s
    spill = np.exp(-(((XX - 80) / 52) ** 2)) * np.clip((YY - FY1) / 10, 0, 1) * np.clip(1 - (YY - FY1) / 60, 0, 1) * 0.6
    outside = ~g
    night = np.array([0.62, 0.7, 0.86])
    lit = arr.copy()
    lit[outside] = arr[outside] * night + arr[outside] * (warm[outside] + spill[outside])[:, None] * np.array([1.1, 0.85, 0.5])
    # reflections of the window on the wet street: broken warm streaks
    em = np.asarray(emit).astype(float); ea = em[..., 3] > 0
    lit[ea] = em[ea][:, :3]
    out = Image.fromarray(np.clip(lit, 0, 255).astype(np.uint8)); od = ImageDraw.Draw(out)
    for _ in range(40):
        x = r.randint(GX0, GX1); y = r.randint(FY1 + 6, H - 10)
        L = r.randint(1, 4)
        od.line([(x, y), (x + L, y)], fill=C(r.choice(["#8a6a48", "#6e533a", "#c99f68"])))
    for _ in range(10):
        x = r.randint(0, W); y = r.randint(FY1 + 6, H - 10)
        od.line([(x, y), (x + r.randint(1, 3), y)], fill=C("#587378"))
    # rain over everything
    for _ in range(150):
        x = r.randint(-10, W); y = r.randint(-10, H); L = r.randint(3, 7)
        for k in range(L):
            px, py = x + k // 3, y + k
            if 0 <= px < W and 0 <= py < H:
                base = out.getpixel((px, py))
                od.point((px, py), fill=tuple(min(255, int(b * 0.55 + v * 0.45)) for b, v in zip(base, C("#a9bcbc"))))
    for _ in range(30):                          # splashes on the cobbles
        x = r.randint(2, W - 3); y = r.randint(FY1 + 6, H - 8)
        od.point((x - 1, y), fill=C("#7d9799")); od.point((x + 1, y), fill=C("#7d9799")); od.point((x, y - 1), fill=C("#a9bcbc"))

    q = Image.fromarray(quantize(np.asarray(out).astype(float)))
    # the card: plain black border and the 2 mm corner (10 px at 320)
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, W - 1, H - 1), radius=5, fill=C("#0b0908") + (255,))
    card.paste(q.crop((6, 6, W - 6, H - 6)), (6, 6))
    cd.rectangle((5, 5, W - 6, H - 6), outline=C("#0b0908") + (255,))
    card.save(OUT / "cardback_1x.png")
    card.resize((W * 2, H * 2), Image.NEAREST).save(OUT / "cardback.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    main()
    print("wrote", OUT / "cardback.png")
