#!/usr/bin/env python3
"""Branch E's places (Dec 21), in the look of the card back and the shop: pixel art at 1x, scaled up by the page.

  python3 tools/world/scenes.py OUTDIR [name ...]

title   the shop window on the card back, widened into a street, for the start screen (cardback2.py, no lettering)
relics  Relics of the Past, from tools/shop/gen_shop.py: Cam's name for it on the sign, Milo at the side table
docks   Wick's End: the boats at dusk, an upturned crate, a fisherman
tower   the Lantern Tower on its headland
lights  what you see from the top
marrow  Marrow's Curios, the World Sketch canvas's drawing brought into pixels
map     the Greywater Reach, from the World Sketch canvas's sample region
people  portraits cut from the same figures
metas   the twelve meta cards' pictures, cropped from these scenes"""
import sys, re, math, random, pathlib, types, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; PIX = ROOT / "tools/cards/pixel"
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
TMP = pathlib.Path(tempfile.mkdtemp())

# ---- the street ----
def title():
    """cardback2's detailed scene with 160 px of street added on each side."""
    s = (PIX / "cardback2.py").read_text()
    X0, WW = 160, 480
    s = s.replace("W, H = 160, 224", f"X0, W, H = {X0}, {WW}, 224\nWR = W - X0")
    s = s.replace("YY, XX = np.mgrid[0:H, 0:W]", "YY, XX = np.mgrid[0:H, 0:W]; XS = XX; XX = XX - X0")
    s = s.replace("BAYER[YY % 4, XX % 4]", "BAYER[YY % 4, XS % 4]")
    # every drawing call is shifted right by X0
    s = s.replace("def quantize(arr", '''class Sh:
    def __init__(s, d): s.d = d
    def _m(s, p):
        if len(p) and isinstance(p[0], (tuple, list)): return [(x + X0, y) for x, y in p]
        return tuple(v + X0 if i % 2 == 0 else v for i, v in enumerate(p))
    def __getattr__(s, n):
        f = getattr(s.d, n)
        def g(p, *a, **k): return f(s._m(p), *a, **k)
        return g
def Draw(im): return Sh(ImageDraw.Draw(im))
def quantize(arr''', 1)
    a, b = s.split("def render(", 1); b = b.replace("ImageDraw.Draw(", "Draw(")
    b = b.replace("range(-off, W, 8)", "range(-X0 - off, WR, 8)").replace("range(-4 if (y // 4) % 2 else 0, W, 8)", "range(-X0 - (4 if (y // 4) % 2 else 0), WR, 8)")
    b = b.replace("d.rectangle((0, 0, W, STREET)", "d.rectangle((-X0, 0, WR, STREET)").replace("d.rectangle((0, FY1 + 1, W, STREET)", "d.rectangle((-X0, FY1 + 1, WR, STREET)")
    b = b.replace("range(0, W, 19 if level > 1 else 40)", "range(-X0, WR, 19)").replace("d.line([(0, FY1 + 1), (W, FY1 + 1)]", "d.line([(-X0, FY1 + 1), (WR, FY1 + 1)]")
    b = b.replace("d.rectangle((0, STREET - 2, W, STREET)", "d.rectangle((-X0, STREET - 2, WR, STREET)").replace("d.line([(0, STREET - 2), (W, STREET - 2)]", "d.line([(-X0, STREET - 2), (WR, STREET - 2)]")
    b = b.replace("d.rectangle((0, STREET + 1, W, H)", "d.rectangle((-X0, STREET + 1, WR, H)").replace("u = -30.0 +", "u = -40.0 +").replace("while u < 30.0", "while u < 40.0").replace("if max(xb1, xb2) >= 0 and min(xa1, xa2) <= W", "if max(xb1, xb2) >= -X0 and min(xa1, xa2) <= WR")
    b = b.replace("x = r.randint(-10, W); y = r.randint(-10, H)", "x = r.randint(-X0, WR); y = r.randint(-10, H)").replace("if 0 <= px < W and 0 <= py < H:\n                b = out.getpixel((px, py))", "if -X0 <= px < WR and 0 <= py < H:\n                b = out.getpixel((px + X0, py))")
    b = b.replace("{1: 50, 2: 110, 3: 190}", "{1: 50, 2: 110, 3: 520}").replace("x = r.randint(2, W - 3)", "x = r.randint(-X0 + 2, WR - 3)").replace("for _ in range(20):\n            x = r.randint(-X0", "for _ in range(60):\n            x = r.randint(-X0")
    b = b.replace("if 6 <= x < W - 6", "if True")
    i, j = b.index("    # the name in gold leaf"), b.index("    # the pavement: big worn flagstones"); b = b[:i] + b[j:]       # no lettering
    # the neighbours: a dark house on the left with a door and a lit upstairs, a shuttered shop on the right, a second lamp
    b = b.replace("    # gas street lamp on the pavement, left", '''    for (hx0, hx1) in ((-160, -12), (162, 322)):
        d.line([(hx0 if hx0 < 0 else hx0, 0), (hx0, FY1)], fill=C("#0b0908"))
    for (wx, wy, lit) in ((-150, 2, False), (-112, 2, True), (-64, 2, False), (-150, 62, False), (-64, 62, False), (176, 2, False), (222, 2, False), (270, 2, True), (306, 2, False)):
        h = 20 if wy < 10 else 44
        d.rectangle((wx - 2, wy - 2, wx + 26, wy + h + 1), fill=C("#121a15")); d.rectangle((wx - 3, wy + h + 1, wx + 27, wy + h + 3), fill=C("#2b2a33"))
        q = e if lit else d
        q.rectangle((wx, wy, wx + 24, wy + h), fill=C("#6e533a" if lit else "#17242a") + ((255,) if lit else ()))
        for k in range(wx, wx + 25, 8): q.line([(k, wy), (k, wy + h)], fill=C("#121a15") + ((255,) if lit else ()))
        q.line([(wx, wy + h // 2), (wx + 24, wy + h // 2)], fill=C("#121a15") + ((255,) if lit else ()))
        if lit: outside_lamps.append((wx + 12, wy + 10, 34, 0.4))
        if not lit and h > 30:
            for k in range(3): d.line([(wx + 3 + k * 8, wy + 4), (wx + 3 + k * 8, wy + 8)], fill=C("#2c434a"))
    d.rectangle((-116, 78, -86, FY1), fill=C("#0b0908")); d.rectangle((-114, 80, -88, FY1), fill=C("#1f1813"))           # the neighbour's door
    for (ax, ay, bx, by) in ((-111, 84, -103, 112), (-99, 84, -91, 112), (-111, 118, -103, 160), (-99, 118, -91, 160)): d.rectangle((ax, ay, bx, by), outline=C("#2a2019"))
    d.rectangle((-116, 66, -86, 76), fill=C("#121a15")); d.rectangle((-113, 68, -89, 74), fill=C("#17242a")); d.point((-92, 122), fill=C("#a8845a"))
    d.rectangle((-119, FY1 - 3, -83, FY1 + 1), fill=C("#2b2a33")); d.line([(-119, FY1 - 3), (-83, FY1 - 3)], fill=C("#3d3b46"))
    d.rectangle((176, 44, 316, 58), fill=C("#1f1813")); d.line([(176, 44), (316, 44)], fill=C("#36291f"))                   # the shuttered shop
    d.rectangle((178, 60, 262, FY1), fill=C("#15110e"))
    for yy in range(62, 164, 4): d.line([(180, yy), (260, yy)], fill=C("#2a2019")); d.line([(180, yy + 1), (260, yy + 1)], fill=C("#0b0908"))
    d.rectangle((270, 72, 304, FY1), fill=C("#121a15")); d.rectangle((273, 76, 301, 122), fill=C("#17242a")); d.line([(287, 76), (287, 122)], fill=C("#121a15")); d.point((276, 132), fill=C("#a8845a"))
    for bx in (184, 200): d.rectangle((bx, FY1 - 13, bx + 13, FY1 + 3), fill=C("#36291f")); d.line([(bx, FY1 - 9), (bx + 13, FY1 - 9)], fill=C("#1f1813")); d.line([(bx, FY1 - 2), (bx + 13, FY1 - 2)], fill=C("#1f1813"))
    for lx in (-140, 246):
        d.rectangle((lx - 1, 40, lx + 1, FY1 + 4), fill=C("#1c1b22")); d.rectangle((lx - 3, FY1 + 2, lx + 3, FY1 + 5), fill=C("#1c1b22"))
        d.polygon([(lx - 3, 39), (lx + 3, 39), (lx + 5, 29), (lx - 5, 29)], fill=C("#1c1b22")); e.polygon([(lx - 2, 38), (lx + 2, 38), (lx + 4, 30), (lx - 4, 30)], fill=C("#f4dca0") + (255,)); e.line([(lx, 30), (lx, 38)], fill=C("#1c1b22") + (255,))
        d.polygon([(lx - 6, 29), (lx, 24), (lx + 6, 29)], fill=C("#1c1b22")); d.line([(lx - 6, 41), (lx + 6, 41)], fill=C("#1c1b22")); outside_lamps.append((lx, 34, 70, 0.8))
    # gas street lamp on the pavement, left''')
    b = b[:b.index('    card = Image.new("RGBA"')] + "    return q\n"
    m = types.ModuleType("street"); m.__file__ = str(PIX / "cardback2.py"); sys.argv, keep = ["x", str(TMP)], sys.argv
    src = a + "def render(" + b
    exec(compile(src, "street", "exec"), m.__dict__); sys.argv = keep
    return m.render(3, "street", 8)

# ---- the shop ----
_shop = None
def shopmod():
    global _shop
    if _shop: return _shop
    s = (ROOT / "tools/shop/gen_shop.py").read_text()
    s = s[:s.index('if "case2" in sys.argv')]
    s = s.replace('    "&": [', '    "F": ["111", "100", "110", "100", "100"], "T": ["111", "010", "010", "010", "010"],\n    "&": [')
    s = s.replace('text(cv, 218, 16, "HOLLIS GAMES", "#e3bf7a")', 'text(cv, 219, 16, "RELICS OF THE PAST", "#e3bf7a")')
    s = s.replace('cv.vline(243, 0, 26, "#1a1410")  # through the gap between the sign\'s two words', 'cv.vline(243, 0, 12, "#1a1410"); cv.vline(243, 24, 26, "#1a1410")')
    m = types.ModuleType("shop"); keep, sys.argv = sys.argv, ["x", str(TMP)]
    exec(compile(s, "shop", "exec"), m.__dict__); sys.argv = keep; _shop = m; return m
def relics():
    m = shopmod(); src = (ROOT / "tools/shop/gen_shop.py").read_text()
    def side(cv):                                   # only Milo tonight, and an empty chair for you
        hy = 190; top = hy - 14
        m.chair(cv, 16, hy, back_left=True); m.kid(44, 141).stamp(cv)
        cv.rect(26, top, 63, top + 3, "#6e4e33"); cv.hline(26, 63, top, "#a07a4c"); cv.hline(26, 63, top + 3, "#1a1410")
        cv.rect(42, top + 4, 47, 205, "#3b2a1e"); cv.vline(42, top + 4, 205, "#5b402b"); cv.rect(35, 204, 54, 207, "#2e2119")
        for (x, els) in ((50, "f"), (55, "ef")): m.smudge_card(cv, x, top - 5, els)
        cv.rect(33, top - 4, 36, top, "#e8dfc8"); cv.put(34, top - 5, "#f4dca0"); cv.put(34, top - 6, "#d0663f")
    m.side_table = side; m.random.seed(4)
    return m.scene(table=True)

# ---- outdoors, with the landscapes' own kit at 360 x 200 ----
def kit():
    for f in ("landscape2.py", "ls2kit.py"):
        (TMP / f).write_text((PIX / f).read_text().replace("W, H = 144, 138", "W, H = 360, 200", 1))
    if str(TMP) not in sys.path: sys.path.insert(0, str(TMP))
    import ls2kit; return ls2kit
def docks(seed=12):
    K = kit(); C, XX, YY, W, H, mix = K.C, K.XX, K.YY, K.W, K.H, K.mix; rng, r = K.rngs(seed)
    arr = K.vgrad([(0, "#1a2433"), (46, "#33495f"), (80, "#7e5f6c"), (98, "#a8807a"), (104, "#c99f68")])
    K.halo(arr, 262, 100, 110, "#eea24f", 0.35, 0.45); K.stars(arr, r, 26, 34)
    K.clouds(arr, rng, 18, 92, "#243447", cover=0.1, sx=60, sy=6, alpha=0.8, lit="#a8807a", light=(262, 104), lit_a=0.7)
    hz = 104
    far = K.below(94 + K.noise1(rng, W, ((60, 5), (20, 2), (6, .7)))) & (YY <= hz) & (XX > 236); arr[far] = mix(arr[far], C("#243447"), 0.85)
    # the village climbing the slope on the left, lamps on
    hill = K.below(np.interp(np.arange(W), [0, 40, 110, 170, 210], [40, 48, 74, 98, 112]) + K.noise1(rng, W, ((18, 3), (6, 1)))) & (YY <= hz + 6) & (XX < 200)
    arr[hill] = K.ramp(np.clip(0.4 + K.noise2(rng, 4, 2)[hill] * 0.2, 0, 1), ["#10181a", "#17242a", "#203239"])
    img = K.finish(arr); d = ImageDraw.Draw(img); em = Image.new("RGBA", (W, H)); e = ImageDraw.Draw(em); c = lambda h: tuple(int(v) for v in C(h)); lamps = []
    def house(x, y, w, h, roof=7, wall="#36291f", lit=1):
        d.rectangle((x, y - h, x + w, y), fill=c(wall)); d.line([(x, y - h), (x, y)], fill=c("#463426"))
        d.polygon([(x - 2, y - h), (x + w + 2, y - h), (x + w - 3, y - h - roof), (x + 3, y - h - roof)], fill=c("#1c1b22")); d.line([(x + 3, y - h - roof), (x + w - 3, y - h - roof)], fill=c("#3d3b46"))
        d.rectangle((x + w - 7, y - h - roof - 4, x + w - 4, y - h - roof + 1), fill=c("#2b2a33"))
        for k in range(3, w - 4, 7):
            on = r.random() < 0.55 * lit; q = e if on else d
            q.rectangle((x + k, y - h + 4, x + k + 2, y - h + 7), fill=c("#e3bf7a") + (255,) if on else c("#15110e"))
            if on and r.random() < 0.6: lamps.append((x + k + 1, y - h + 5, 16, 0.35))
    for (x, y, w, h) in ((4, 62, 24, 16), (34, 66, 20, 14), (62, 72, 26, 15), (94, 82, 22, 14), (10, 84, 28, 18), (46, 88, 24, 16), (78, 96, 28, 17), (114, 98, 24, 15), (0, 108, 30, 20), (36, 110, 30, 19), (142, 106, 24, 14)): house(x, y, w, h, wall=r.choice(["#36291f", "#2a2019", "#2b2a33", "#463426"]))
    arr = np.asarray(img).astype(float)
    sea = YY > hz; K.water(arr, rng, sea, hz, "#33495f", "#10181a", refl=0.65, wob=3.5, ripples=0.35, rip_col="#7e5f6c")
    K.glitter(arr, r, 262, hz + 1, 170, "#eea24f", 2, 16, 0.75, 0.85); K.glitter(arr, r, 262, hz + 1, 150, "#f4dca0", 1, 6, 0.5, 0.9)
    img = K.finish(arr); d = ImageDraw.Draw(img)
    # boats at their moorings
    def boat(x, y, s, mast, hull="#2a2019", trim="#8a6a48"):
        d.polygon([(x - 17 * s, y - 5 * s), (x + 19 * s, y - 6 * s), (x + 13 * s, y + 2 * s), (x - 13 * s, y + 2 * s)], fill=c(hull)); d.line([(x - 17 * s, y - 5 * s), (x + 19 * s, y - 6 * s)], fill=c(trim))
        d.rectangle((x - 8 * s, y - 11 * s, x + 1 * s, y - 5 * s), fill=c("#36291f")); d.rectangle((x - 6 * s, y - 9 * s, x - 3 * s, y - 7 * s), fill=c("#17242a"))
        d.line([(x + 5 * s, y - 5 * s), (x + 5 * s, y - mast)], fill=c("#15110e")); d.line([(x + 5 * s, y - mast), (x + 18 * s, y - 6 * s)], fill=c("#2b2a33")); d.line([(x + 5 * s, y - mast), (x - 16 * s, y - 5 * s)], fill=c("#2b2a33"))
        d.line([(x + 5 * s, y - mast * .55), (x - 9 * s, y - mast * .42)], fill=c("#463426"), width=2)
        for k in range(5): d.line([(x - 13 * s + r.randint(0, 6), y + 3 * s + k * 2), (x + 8 * s + r.randint(0, 6), y + 3 * s + k * 2)], fill=c("#10181a"))
    boat(214, 116, 0.8, 34, "#1c1b22"); boat(306, 122, 1.0, 46, "#2a1311", "#a8845a"); boat(196, 142, 1.35, 66, "#203239", "#a8845a")
    # the quay: boards running to the right, posts, ropes, a lamp
    qy = 158
    d.rectangle((0, qy, W, H), fill=c("#2a2019")); d.line([(0, qy), (W, qy)], fill=c("#8a6a48")); d.rectangle((0, qy + 1, W, qy + 4), fill=c("#463426")); d.line([(0, qy + 5), (W, qy + 5)], fill=c("#0b0908"))
    for i, y in enumerate((qy + 6, qy + 14, qy + 24, qy + 36)):
        y2 = (qy + 13, qy + 23, qy + 35, H)[i]; d.rectangle((0, y, W, y2), fill=c(["#36291f", "#2f241b", "#36291f", "#2a2019"][i])); d.line([(0, y2), (W, y2)], fill=c("#15110e"))
        x = -r.randint(0, 40)
        while x < W: x += r.randint(34, 70) + i * 10; d.line([(x, y), (x, y2)], fill=c("#15110e")); d.point((x - 2, y + 2), fill=c("#8a6a48"))
        for _ in range(40): xx = r.randint(0, W); yy = r.randint(y, y2 - 1); d.line([(xx, yy), (xx + r.randint(3, 12), yy)], fill=c(r.choice(["#2a2019", "#463426"])))
    for px in (40, 136, 246, 336):
        d.rectangle((px, qy - 16, px + 6, qy + 8), fill=c("#36291f")); d.line([(px, qy - 16), (px, qy + 7)], fill=c("#6e533a")); d.rectangle((px - 1, qy - 18, px + 7, qy - 16), fill=c("#584230"))
        for k in range(3): d.line([(px - 1, qy - 10 + k * 2), (px + 7, qy - 10 + k * 2)], fill=c("#a8845a" if k % 2 else "#8a6a48"))
    d.line([(249, qy - 8), (218, 148)], fill=c("#8a6a48")); d.line([(139, qy - 8), (176, 140)], fill=c("#8a6a48"))
    # lamp post
    d.rectangle((96, 92, 98, qy + 12), fill=c("#0b0908")); d.rectangle((92, 80, 102, 92), fill=c("#0b0908")); d.polygon([(91, 80), (97, 75), (103, 80)], fill=c("#0b0908")); e.rectangle((93, 81, 101, 90), fill=c("#f4dca0") + (255,)); e.line([(97, 81), (97, 90)], fill=c("#c99f68") + (255,)); lamps.append((97, 86, 96, 1.0))
    # nets, barrels, crab pots
    for bx, by in ((12, 190), (28, 194)):
        d.rectangle((bx, by - 22, bx + 15, by), fill=c("#463426")); d.line([(bx, by - 22), (bx, by)], fill=c("#6e533a")); d.line([(bx, by - 16), (bx + 15, by - 16)], fill=c("#15110e")); d.line([(bx, by - 6), (bx + 15, by - 6)], fill=c("#15110e")); d.ellipse((bx, by - 25, bx + 15, by - 19), fill=c("#584230"))
    for bx, by in ((318, 188), (300, 193), (334, 194)):
        d.rectangle((bx, by - 14, bx + 20, by), outline=c("#6e533a"), fill=c("#1f1813"))
        for k in range(0, 21, 4): d.line([(bx + k, by - 14), (bx + k, by)], fill=c("#584230"))
        for k in range(0, 15, 4): d.line([(bx, by - k), (bx + 20, by - k)], fill=c("#584230"))
    out = K.finish(np.asarray(img).astype(float)); arr = np.asarray(out).astype(float)
    warm = np.zeros((H, W))
    for (lx, ly, rad, a) in lamps: warm += K.glow(lx, ly, rad) * a
    warm += K.glow(262, 104, 170, 0.6) * 0.25
    img = K.finish(K.light_scene(arr, warm, cool=(0.72, 0.78, 0.92), tint=(1.1, 0.82, 0.5)), np.asarray(em).astype(float))
    K.birds(img, r, 6, "#10181a", (210, 40, 340, 80))
    # the upturned crate, two stools and Dunstan, drawn with the shop's figures
    m = shopmod(); cv = m.Canvas(W, H, "#000000"); cv.px = [[tuple(p) for p in row] for row in np.asarray(img).tolist()]
    hy = 178; m.chair(cv, 158, hy, back_left=True); m.dunstan(158, hy).stamp(cv)
    cv.rect(172, 168, 204, 196, "#4a3424"); cv.hline(172, 204, 168, "#a07a4c")
    for x in (172, 182, 193, 203): cv.vline(x, 169, 196, "#2e2119")
    cv.hline(172, 204, 181, "#2e2119"); cv.hline(172, 204, 196, "#0f0c0a")
    for x, el in ((178, "w"), (184, "wa"), (192, "a")): m.smudge_card(cv, x, 163, el)
    m.smudge_card(cv, 174, 167 - 5, "w")
    cv.rect(214, 180, 230, 183, "#5b402b"); cv.hline(214, 230, 180, "#85613f"); cv.rect(216, 183, 218, 197, "#3b2a1e"); cv.rect(226, 183, 228, 197, "#3b2a1e")
    a2 = np.array(cv.px, float)
    return Image.fromarray(K.quantize(a2, 14))
def tower(seed=21):
    K = kit(); C, XX, YY, W, H, mix = K.C, K.XX, K.YY, K.W, K.H, K.mix; rng, r = K.rngs(seed)
    arr = K.vgrad([(0, "#10181a"), (50, "#1a2433"), (100, "#33495f"), (118, "#587378")]); K.stars(arr, r, 120, 84)
    K.disc(arr, 78, 34, 9, "#cfdbe2", "#e8ede9"); K.halo(arr, 78, 34, 60, "#9fb6c8", 0.3)
    K.clouds(arr, rng, 40, 116, "#243447", cover=0.15, sx=70, sy=7, alpha=0.85, lit="#6f8ba3", light=(78, 34), lit_a=0.7)
    hz = 120; sea = YY > hz; K.water(arr, rng, sea, hz, "#33495f", "#0b0908", refl=0.4, wob=3, ripples=0.5, rip_col="#6f8ba3"); K.glitter(arr, r, 78, hz + 1, 196, "#cfdbe2", 2, 20, 0.7, 0.7)
    top = np.interp(np.arange(W), [0, 150, 176, 196, 240, 300, 360], [260, 210, 150, 122, 112, 106, 98]) + K.noise1(rng, W, ((22, 4), (8, 1.6), (3, .6)))
    head = K.below(top); K.cliff_shade(arr, rng, head, "#57545e", "#2b2a33", "#0b0908", light_from=-1, strata=0.7, gully=1.2, tex=2)
    turf = head & (YY < top[None, :] + 9 + K.noise2(rng, 3, 2) * 4 + np.clip(XX - 200, 0, None) * 0.35); arr[turf] = K.ramp(np.clip(0.35 + K.noise2(rng, 2, 2)[turf] * 0.3, 0, 1), ["#121a15", "#1f2e25", "#2a3d31", "#3a5241"]); K.rim(arr, turf, "#66804f", 0.5)
    path = K.curve_mask([(360, 190), (320, 176), (290, 150), (268, 130), (254, 116)], [16, 12, 7, 4, 3]) & head; arr[path] = mix(arr[path], C("#6e533a"), 0.55)
    surf = sea & ~head & (K.distance_transform_edt(~head) < 5 + K.noise2(rng, 2, 2) * 3); arr[surf] = mix(arr[surf], C("#cfdbe2"), 0.5)
    img = K.finish(arr); d = ImageDraw.Draw(img); c = lambda h: tuple(int(v) for v in C(h)); em = Image.new("RGBA", (W, H)); e = ImageDraw.Draw(em)
    cx, by, ty = 236, 116, 30                      # the tower: tapered stone, a gallery, a dark lantern room
    for y in range(ty, by + 1):
        t = (y - ty) / (by - ty); hw = 8 + 6 * t
        for x in range(int(cx - hw), int(cx + hw) + 1):
            u = (x - cx) / hw; col = "#a39fa3" if u < -.55 else "#7a7680" if u < -.1 else "#57545e" if u < .45 else "#3d3b46"
            if y % 6 == 0 or (x + (y // 6) * 5) % 11 == 0: col = {"#a39fa3": "#7a7680", "#7a7680": "#57545e", "#57545e": "#3d3b46", "#3d3b46": "#2b2a33"}[col]
            d.point((x, y), fill=c(col))
    for wy in (52, 76): d.rectangle((cx - 2, wy, cx + 1, wy + 6), fill=c("#10181a"))
    d.rectangle((cx - 4, by - 13, cx + 4, by), fill=c("#1f1813")); d.arc((cx - 4, by - 17, cx + 4, by - 9), 180, 360, fill=c("#a39fa3"))
    d.rectangle((cx - 12, ty - 3, cx + 12, ty), fill=c("#2b2a33")); d.line([(cx - 12, ty - 3), (cx + 12, ty - 3)], fill=c("#7a7680"))
    for x in range(cx - 12, cx + 13, 4): d.line([(x, ty - 8), (x, ty - 3)], fill=c("#1c1b22"))
    d.line([(cx - 12, ty - 8), (cx + 12, ty - 8)], fill=c("#57545e"))
    d.rectangle((cx - 7, ty - 17, cx + 7, ty - 4), fill=c("#17242a"))
    for x in (cx - 7, cx - 2, cx + 3, cx + 7): d.line([(x, ty - 17), (x, ty - 4)], fill=c("#0b0908"))
    d.line([(cx - 5, ty - 15), (cx - 5, ty - 9)], fill=c("#7d9799")); d.polygon([(cx - 9, ty - 17), (cx + 9, ty - 17), (cx, ty - 25)], fill=c("#1c1b22")); d.line([(cx, ty - 29), (cx, ty - 25)], fill=c("#1c1b22"))
    for (x, y) in ((262, 112), (290, 107), (316, 103), (340, 100)): d.rectangle((x, y - 7, x + 1, y + 1), fill=c("#36291f"))
    d.line([(262, 107), (290, 102), (316, 98), (342, 95)], fill=c("#463426")); d.line([(262, 110), (290, 105), (316, 101), (342, 98)], fill=c("#36291f"))
    arr = np.asarray(img).astype(float)
    img = K.finish(K.light_scene(arr, K.glow(78, 34, 240) * 0.35, cool=(0.82, 0.88, 0.98), tint=(0.5, 0.6, 0.7)))
    K.wind(img, r, 50, "#9fb6c8", (0, 60, W, 190), (6, 20), 0.25, dy=0.06); K.birds(img, r, 5, "#9fb6c8", (120, 30, 200, 80))
    return Image.fromarray(K.quantize(np.asarray(img).astype(float), 16))
def lights(seed=33):
    """From the top: the whole Reach at night, the village lamps, and one window where there shouldn't be one."""
    K = kit(); C, XX, YY, W, H, mix = K.C, K.XX, K.YY, K.W, K.H, K.mix; rng, r = K.rngs(seed)
    arr = K.vgrad([(0, "#0b0908"), (44, "#1a2433"), (78, "#33495f")]); K.stars(arr, r, 170, 66)
    K.clouds(arr, rng, 30, 84, "#1a2433", cover=0.0, sx=80, sy=5, alpha=0.7, lit="#4b6680", light=(60, 80), lit_a=0.5)
    for i, (y, amp, col) in enumerate(((78, 9, "#243447"), (92, 8, "#1a2433"), (108, 9, "#17242a"), (130, 10, "#16211b"), (158, 9, "#121a15"))):
        prof = y + K.noise1(rng, W, ((70, amp), (24, amp * .5), (8, 1.4))); m = K.below(prof); arr[m] = C(col) * (1 + np.clip(K.noise2(rng, 5, 2)[m] * 0.10, -.2, .2))[..., None]; K.rim(arr, m, ["#33495f", "#243447", "#203239", "#1f2e25", "#1f2e25"][i], 0.6)
        if i < 4: K.fog_layer(arr, y + 4, y + 26, "#33495f", 0.35, rng)
    sea = (XX < np.interp(YY, [84, 120, 200], [130, 96, 30]) + K.noise1(rng, H, ((20, 5), (6, 1.5)))[:, None]) & (YY > 88); K.water(arr, rng, sea, 88, "#33495f", "#10181a", refl=0.4, wob=3, ripples=0.4, rip_col="#4b6680")
    em = K.new_emit(); lamps = []
    def lamp(x, y, s=1, col="#e3bf7a", rad=14, a=0.6): em[y:y + s, x:x + s, :3] = C(col); em[y:y + s, x:x + s, 3] = 255; lamps.append((x, y, rad, a))
    for _ in range(34): x = int(r.gauss(112, 16)); y = int(np.interp(x, [70, 150], [150, 126]) + r.uniform(-8, 10)); lamp(np.clip(x, 78, 170), y, 1, r.choice(["#e3bf7a", "#c99f68", "#f4dca0"]), 10, 0.35)
    for _ in range(9): x = int(r.gauss(232, 14)); lamp(x, int(120 + r.uniform(-4, 5)), 1, "#c99f68", 8, 0.3)
    lamp(306, 138, 2, "#fbefcf", 34, 1.1)          # the one nobody can account for
    warm = np.zeros((H, W))
    for (x, y, rad, a) in lamps: warm += K.glow(x, y, rad) * a
    img = K.finish(K.light_scene(arr, warm, cool=(0.8, 0.86, 0.98), tint=(1.6, 1.15, 0.6)), em)
    d = ImageDraw.Draw(img); c = lambda h: tuple(int(v) for v in C(h))   # the gallery rail in front of you
    d.rectangle((0, 184, W, 187), fill=c("#1c1b22")); d.line([(0, 184), (W, 184)], fill=c("#3d3b46"))
    for x in range(8, W, 26): d.rectangle((x, 187, x + 2, H), fill=c("#1c1b22")); d.line([(x, 187), (x, H)], fill=c("#3d3b46"))
    return Image.fromarray(K.quantize(np.asarray(img).astype(float), 14))

# ---- drawn on the World Sketch canvas, brought into pixels ----
def raster(svg, w, h, clip):
    f = TMP / "r.mjs"; f.write_text(f'''import {{ createRequire }} from "module"; const require = createRequire(import.meta.url); const {{ chromium }} = require("playwright"); import fs from "fs";
const b = await chromium.launch(); const p = await b.newPage({{ viewport: {{ width: {w}, height: {h} }} }}); await p.setContent('<body style="margin:0">' + fs.readFileSync({str(svg)!r}, "utf8").replace(/\\{{\\{{[^}}]*\\}}\\}}/g, "none") + "</body>");
await p.screenshot({{ path: {str(TMP / "r.png")!r}, clip: {{ x: {clip[0]}, y: {clip[1]}, width: {clip[2]}, height: {clip[3]} }} }}); await b.close();''')
    root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip(); subprocess.run(["node", str(f)], check=True, env={**__import__("os").environ, "NODE_PATH": root}); return Image.open(TMP / "r.png").convert("RGB")
def marrow():
    K = kit(); im = raster(HERE / "marrow.svg", 1440, 900, (0, 60, 1440, 800)).resize((360, 200), Image.LANCZOS)
    a = np.asarray(im).astype(float); YY, XX = K.YY, K.XX; g = a.mean(-1, keepdims=True); a = g + (a - g) * 0.92
    warm = K.glow(140, 34, 210) * 0.75 + K.glow(112, 160, 46) * 0.5 + K.glow(306, 96, 70) * 0.34; a = K.light_scene(a, warm, cool=(0.62, 0.62, 0.7), tint=(0.75, 0.6, 0.38))
    return Image.fromarray(K.quantize(a, 20))
def map():
    sv = re.sub(r"<text.*?</text>", "", (HERE / "reach.svg").read_text(), flags=re.S); sv = sv.replace("#B9C3B2", "#5f8583"); (TMP / "reach.svg").write_text(sv)
    im = raster(TMP / "reach.svg", 1000, 740, (0, 0, 1000, 740)).resize((400, 296), Image.LANCZOS); a = np.asarray(im).astype(float); H, W = a.shape[:2]
    rng = np.random.default_rng(3); from scipy.ndimage import gaussian_filter as gf
    yy, xx = np.mgrid[0:H, 0:W]; n = gf(rng.normal(size=(H, W)), 9); n /= n.std(); n2 = gf(rng.normal(size=(H, W)), 1.2); n2 /= n2.std()
    e = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)); a = a * np.array([.80, .76, .70]) * (1 + n * .035 + n2 * .02)[..., None] * (0.72 + 0.28 * np.clip(e / 34, 0, 1))[..., None]
    pal = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in ("#1f1813", "#2a2019", "#36291f", "#463426", "#584230", "#6e533a", "#8a6a48", "#9a7d58", "#a8906a", "#b8a27c", "#c6b18b", "#d2bf99", "#2c434a", "#3d585e", "#587378", "#6d8784", "#7f9790", "#4d6f70", "#9c8a4a")], float)
    B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .5; q = a + (B[yy % 4, xx % 4] * 14)[..., None]
    return Image.fromarray(pal[((q[:, :, None] - pal) ** 2).sum(-1).argmin(-1)].astype(np.uint8))

def people():
    m = shopmod(); out = {}
    def bust(draw, w=44, h=44, bg="#25332b", lamp=(30, 6)):
        cv = m.Canvas(w, h, bg)
        for x in range(0, w, 11): cv.rect(x, 0, x + 2, h, "#1c2620")
        draw(cv); m.light(cv, [(lamp[0], lamp[1], 60, 0.75, (1.0, 0.82, 0.55))], ambient=0.62, vx=0.1, vy=0.05); return m.quantize(cv)
    out["p-milo"] = bust(lambda cv: m.kid(22, 9).stamp(cv)); out["p-dunstan"] = bust(lambda cv: m.dunstan(17, 46).stamp(cv), bg="#2b3a44"); out["p-vanessa"] = bust(lambda cv: m.vanessa(25, 46).flipped(24).stamp(cv), lamp=(10, 6))
    rel = Image.open(OUT / "relics.png"); out["p-wendell"] = rel.crop((227, 70, 271, 114)); mar = Image.open(OUT / "marrow.png"); out["p-marrow"] = mar.crop((118, 72, 162, 116)); return out
def metas():
    """102 x 138 crops from the scenes, one per meta card, set on the face's 144 x 138 window."""
    S = {k: Image.open(OUT / f"{k}.png").convert("RGB") for k in ("relics", "docks", "tower", "lights", "marrow", "title")}
    pick = {"look": (S["relics"], 74, 26), "eaves": (S["relics"], 238, 36), "hush": (S["tower"], 164, 6), "patience": (S["marrow"], 216, 10), "heckle": (S["relics"], 0, 82), "echo": (S["tower"], 20, 40), "raise": (S["marrow"], 66, 62), "tall": (S["docks"], 132, 62),
            "call": (S["title"], 60, 0), "linger": (S["title"], 240, 62), "rematch": (S["docks"], 216, 56), "allin": (S["lights"], 210, 50)}
    out = {}
    for k, (im, x, y) in pick.items(): x = max(0, min(im.width - 144, x)); y = max(0, min(im.height - 138, y)); out["m-" + k] = im.crop((x, y, x + 144, y + 138))
    return out
def secret():
    """LORE-15: one copy of Hidden Valley differs from every other: two people standing by the stream. Nobody in the game
    remarks on it."""
    im = Image.open(ROOT / "img/landscapes/039-hidden-valley_1x.png").convert("RGB")
    for x, c in ((68, "#2b2a33"), (71, "#36291f")):
        for y in (106, 107): im.putpixel((x, y), tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)))
        im.putpixel((x, 105), (163, 159, 163))
    return {"039-hidden-valley-b": im}
ALL = ["title", "relics", "docks", "tower", "lights", "marrow", "map", "people", "metas", "secret"]
for n in (sys.argv[2:] or ALL):
    r = globals()[n]()
    for k, im in (r if isinstance(r, dict) else {n: r}).items(): im.convert("RGB").save(OUT / f"{k}.png"); print(k, im.size, flush=True)
