# Landscape art, second pass (Dec 9): painted to match the Rumor card back.
# Same recipe as cardback2.py: paint soft light and shapes at 144x138 (the face's art window at half size),
# light it with one warm source against cool dark, add weather, then Bayer-dither into one muted palette.
# python3 landscape2.py OUTDIR [Name ...]
import sys, math, random, pathlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

W, H = 144, 138
YY, XX = np.mgrid[0:H, 0:W].astype(float)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.5
hexrgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)

# the card back's palette, plus the few colours a landscape needs (cold blues, moss, ember, snow), all kept muted
PAL = ["#0b0908", "#15110e", "#1f1813", "#2a2019", "#36291f", "#463426", "#584230", "#6e533a", "#8a6a48", "#a8845a",
       "#c99f68", "#e3bf7a", "#f4dca0", "#fbefcf",
       "#10181a", "#17242a", "#203239", "#2c434a", "#3d585e", "#587378", "#7d9799", "#a9bcbc",
       "#121a15", "#16211b", "#1f2e25", "#2a3d31", "#3a5241",
       "#2a1311", "#3a1614", "#55211c", "#742f26",
       "#1c1b22", "#2b2a33", "#3d3b46", "#57545e", "#7a7680", "#a39fa3",
       # added for landscapes
       "#1a2433", "#243447", "#33495f", "#4b6680", "#6f8ba3", "#9fb6c8", "#cfdbe2", "#e8ede9",
       "#4c6440", "#66804f", "#86995f",
       "#8e3a22", "#b8532c", "#d9783a", "#eea24f",
       "#3a3048", "#574660", "#7e5f6c", "#a8807a"]
P = np.array([hexrgb(h) for h in PAL])

def quantize(arr, spread=18):
    a = arr + (BAYER[YY.astype(int) % 4, XX.astype(int) % 4] * spread)[..., None]
    d = (((a[:, :, None, :] - P[None, None]) ** 2) * np.array([.9, 1.2, .7])).sum(-1)
    return P[d.argmin(-1)].astype(np.uint8)

def vgrad(stops):                                  # stops: [(y, '#hex'), ...] -> H x W x 3
    ys = [s[0] for s in stops]; cs = np.array([hexrgb(s[1]) for s in stops])
    col = np.stack([np.interp(np.arange(H), ys, cs[:, k]) for k in range(3)], -1)
    return np.repeat(col[:, None, :], W, 1)

def noise1(rng, n, octaves=((24, 1.0), (9, 0.45), (4, 0.2))):
    out = np.zeros(n)
    for period, amp in octaves:
        k = n // period + 3; pts = rng.uniform(-1, 1, k)
        out += np.interp(np.arange(n) / period, np.arange(k), pts) * amp
    return out

def noise2(rng, scale=6.0, octaves=3):
    """Smooth value noise from blurred white noise: organic, no grid lines."""
    out = np.zeros((H, W)); amp = 1
    for o in range(octaves):
        s = max(0.5, scale / (2 ** o) / 2.2)
        n = gaussian_filter(rng.normal(size=(H, W)), s, mode="wrap")
        out += n / (n.std() + 1e-9) * 0.6 * amp; amp *= 0.5
    return out

def paint(arr, mask, col, alpha=1.0):
    c = hexrgb(col) if isinstance(col, str) else col
    a = (mask.astype(float) * alpha)[..., None]
    arr[:] = arr * (1 - a) + c * a

def mix(a, b, t): return a + (b - a) * t

def glow(cx, cy, rad, sy=1.0):
    return np.clip(1 - np.hypot(XX - cx, (YY - cy) / sy) / rad, 0, 1) ** 1.6

def ridge_mask(top):                               # top: array of W heights; True below the line
    return YY >= top[None, :]

def mountain(arr, rng, peak_x, peak_y, base_y, half_w, lit, shade, light_from=-1, rough=2.5, snow=None, snow_depth=0,
             mid=None, skew=0.0, soft=False):
    """A mountain shaded from a relief map: ridges and gullies face toward or away from the light."""
    xs = np.arange(W, dtype=float); dx = xs - peak_x
    slope = (base_y - peak_y) / half_w
    k = np.where(dx < 0, slope * (1 - skew), slope * (1 + skew))
    prof = peak_y + np.abs(dx) * k
    prof += noise1(rng, W, ((16, rough * 1.6), (7, rough * 0.8), (3, rough * 0.3))) * np.clip(np.abs(dx) / 5, 0, 1.6)
    m = ridge_mask(prof) & (YY <= base_y + 40)
    rel = -np.abs(XX - peak_x) * 0.9
    gul = 1 - np.abs(noise2(rng, 7, 3))                     # ridged noise: sharp spurs
    stretch = Image.fromarray(((gul + 1) * 100).clip(0, 255).astype(np.uint8)).resize((W, H * 3)).crop((0, 0, W, H))
    gul2 = np.asarray(stretch) / 100 - 1                    # the same, drawn out downhill like couloirs
    rel = rel + gul * 7 + gul2 * 5 + noise2(rng, 2.5, 2) * 1.5
    rel = gaussian_filter(rel, 0.7)
    gx = np.gradient(rel, axis=1); gy = np.gradient(rel, axis=0)
    illum = -light_from * gx * 0.9 - gy * 0.25
    lit_c, shade_c = hexrgb(lit), hexrgb(shade); mid_c = hexrgb(mid) if mid else (lit_c + shade_c) / 2
    t = np.clip(illum * 0.9 + 0.5, 0, 1)[..., None]
    if soft:
        t2 = gaussian_filter(np.clip(illum * 0.9 + 0.55, 0, 1), 1.8)[..., None]
        base = np.where(t2 > 0.5, mix(mid_c, lit_c, np.clip((t2 - 0.5) * 2, 0, 1)), mix(shade_c, mid_c, np.clip(t2 * 2, 0, 1)))
    else:
        base = np.where(t > 0.62, lit_c, np.where(t > 0.38, mid_c, shade_c))
    base = base + noise2(rng, 2, 2)[..., None] * 6
    if snow:
        depth = snow_depth + gul2 * 5 + noise2(rng, 3, 2) * 3
        sl = ((YY - prof[None, :]) < depth) | ((gul2 > 0.45) & (YY < peak_y + (base_y - peak_y) * 0.45))
        sl &= YY < peak_y + (base_y - peak_y) * 0.62
        sc = np.where(t > 0.5, hexrgb(snow[0]), hexrgb(snow[1]))
        base = np.where(sl[..., None], sc, base)
    arr[m] = base[m]
    return prof, m

def fog_layer(arr, y0, y1, col, strength, rng, wisp=True):
    t = np.clip((YY - y0) / max(1, (y1 - y0)), 0, 1); t = np.sin(t * math.pi)
    if wisp: t = t * np.clip(0.65 + noise2(rng, 14, 2) * 0.7, 0, 1)
    paint(arr, np.ones((H, W)), col, 0) ; arr[:] = mix(arr, hexrgb(col), (t * strength)[..., None])

def light_scene(arr, warm, cool=(0.62, 0.7, 0.86), tint=(1.15, 0.88, 0.5)):
    """The card back's lighting: everything goes cool and dark, then warm light is added where the source reaches."""
    return arr * np.array(cool) + arr * warm[..., None] * np.array(tint)

def rain(img, r, n, col="#a9bcbc", slant=3, length=(3, 7)):
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x = r.randint(-10, W); y = r.randint(-10, H); L = r.randint(*length)
        for k in range(L):
            px, py = x + k // slant, y + k
            if 0 <= px < W and 0 <= py < H:
                b = img.getpixel((px, py))
                d.point((px, py), fill=tuple(min(255, int(bb * 0.55 + v * 0.45)) for bb, v in zip(b, hexrgb(col))))

def specks(img, r, n, cols, area=(0, 0, W, H), drift=0):
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x = r.randint(area[0], area[2] - 1); y = r.randint(area[1], area[3] - 1)
        c = tuple(hexrgb(r.choice(cols)).astype(int))
        d.point((x, y), fill=c)
        if drift and r.random() < 0.5: d.point((x + drift, y - 1), fill=c)

def finish(arr, emit=None):
    out = np.clip(arr, 0, 255)
    if emit is not None:
        m = emit[..., 3] > 0; out[m] = emit[m][:, :3]
    return Image.fromarray(out.astype(np.uint8))

# ---------------------------------------------------------------- the four samples

def glacier(seed=11):
    rng = np.random.default_rng(seed); r = random.Random(seed)
    arr = vgrad([(0, "#10181a"), (40, "#1a2433"), (66, "#33495f"), (80, "#6f8ba3")])
    for _ in range(36):                            # a few stars in the high cold
        x, y = r.randrange(W), r.randrange(40)
        arr[y, x] = hexrgb(r.choice(["#9fb6c8", "#cfdbe2", "#6f8ba3"]))
    moon = (108, 18)
    arr = mix(arr, hexrgb("#9fb6c8"), (glow(*moon, 36) * 0.3)[..., None])
    m = np.hypot(XX - moon[0], YY - moon[1]) <= 4.5; arr[m] = hexrgb("#e8ede9")
    arr[(np.hypot(XX - moon[0] + 1.5, YY - moon[1] - 1) <= 3.4) & m] = hexrgb("#cfdbe2")
    # the head of the glacier: a far snowfield between peaks
    mountain(arr, rng, 74, 42, 66, 22, "#9fb6c8", "#4b6680", light_from=1, mid="#6f8ba3", snow=("#cfdbe2", "#6f8ba3"), snow_depth=14, rough=1.2)
    mountain(arr, rng, 46, 50, 68, 20, "#6f8ba3", "#33495f", light_from=1, mid="#4b6680", snow=("#9fb6c8", "#4b6680"), snow_depth=6, rough=1.2)
    fog_layer(arr, 52, 84, "#6f8ba3", 0.35, rng)
    # the valley walls, near and dark, moonlit from the right
    mountain(arr, rng, 4, 30, 132, 70, "#3d3b46", "#1c1b22", light_from=1, mid="#2b2a33", skew=0.35, rough=3,
             snow=("#6f8ba3", "#33495f"), snow_depth=3)
    mountain(arr, rng, 142, 36, 132, 66, "#3d3b46", "#1c1b22", light_from=1, mid="#2b2a33", skew=-0.35, rough=3,
             snow=("#6f8ba3", "#33495f"), snow_depth=3)
    # the glacier: a tongue of ice flowing toward the viewer, banded by ogives and edged in moraine
    cx = 72 + np.sin((YY - 64) * 0.055 - 0.4) * 20
    half = 3 + np.sqrt(np.clip(YY - 64, 0, None)) * 3.6 + noise2(rng, 3, 2) * 2.0
    ice = (YY > 64) & (np.abs(XX - cx) < half) & (YY < 124)
    it = noise2(rng, 5, 3)
    across = (XX - cx) / np.maximum(half, 1)
    band = np.sin((YY - 62) * 0.55 - across ** 2 * 3.2 + it * 1.2)
    tone = np.clip(0.55 + across * 0.25 + it * 0.2 + (band > 0.6) * 0.18 - (band < -0.75) * 0.25, 0, 1)
    icecol = np.where(tone[..., None] > 0.7, hexrgb("#cfdbe2"), np.where(tone[..., None] > 0.45, hexrgb("#9fb6c8"), hexrgb("#6f8ba3")))
    arr[ice] = icecol[ice]
    edge = ice & (np.abs(np.abs(XX - cx) - half) < 1.6 + it)
    arr[edge] = hexrgb("#2b2a33")
    for _ in range(55):                             # crevasses: short dark slits across the ice
        y = r.randint(70, 120); x = cx[y, 0] + r.uniform(-1, 1) * half[y, 0] * 0.8
        L = r.randint(2, 4)
        for k in range(L):
            if ice[y, int(x) + k]: arr[y, int(x) + k] = hexrgb("#243447")
    # the meltwater lake at the snout, still and dark, the moon broken in it
    lake = YY >= 124
    arr[lake] = mix(hexrgb("#17242a"), hexrgb("#10181a"), ((YY - 124) / 14)[..., None])[lake]
    for k, w in ((127, 3), (130, 2), (133, 1)):
        arr[k, 108 - w:108 + w] = hexrgb("#9fb6c8")
    for k in range(10):
        y = r.randint(125, 136); x = r.randint(30, 110); arr[y, x:x + r.randint(2, 4)] = hexrgb("#33495f")
    # the snout: a short cliff of blue ice where the glacier meets the lake
    face = (YY >= 119) & (YY < 124) & (np.abs(XX - cx) < half - 1)
    arr[face] = mix(hexrgb("#33495f"), hexrgb("#6f8ba3"), ((np.sin(XX * 0.9) > 0.3) * 0.6)[..., None])[face]
    # the last sun on the highest snow: a thin warm edge, the scene's one warm light
    hi = (YY < 52) & (arr.mean(-1) > 150) & (XX > 60) & (XX < 90)
    warm = np.zeros((H, W)); warm[hi] = 1.0
    warm = gaussian_filter(warm, 1.2) * 1.4
    out = light_scene(arr, glow(*moon, 220) * 0.45 + 0.55, cool=(0.8, 0.88, 1.0), tint=(0.08, 0.1, 0.14))
    out = out + out * warm[..., None] * np.array([0.55, 0.22, -0.1])
    img = finish(out)
    specks(img, r, 60, ["#cfdbe2", "#9fb6c8", "#e8ede9"], area=(0, 0, W, 124), drift=1)
    return Image.fromarray(quantize(np.asarray(img).astype(float)))

def grove(seed=7):
    rng = np.random.default_rng(seed); r = random.Random(seed)
    arr = vgrad([(0, "#16211b"), (60, "#2a3d31"), (96, "#3a5241"), (104, "#2a3d31"), (138, "#16211b")])
    # trunks in three depths, the far ones lost in mist
    layers = [(16, "#4c6440", 2, 3), (11, "#2a3d31", 3, 5), (7, "#16211b", 5, 8)]
    for li, (n, col, wmin, wmax) in enumerate(layers):
        for _ in range(n):
            x = r.randint(-4, W + 4)
            if li == 2 and 46 < x < 104: continue      # keep the clearing open
            w = r.randint(wmin, wmax)
            bottom = 100 + li * 7
            arr[:bottom, max(0, x):max(0, x + w)] = hexrgb(col) + rng.normal(0, 3, 3)
            if li == 2:                                 # roots flaring into the ground
                for k in range(4):
                    arr[bottom - 3 + k, max(0, x - k):max(0, x + w + k)] = hexrgb(col)
        if li < 2: fog_layer(arr, 30, 108, "#587378", 0.3, rng)
    # canopy masses across the top
    can = noise2(rng, 10, 3) * 0.8 + (1 - YY / 30) * 1.6
    leaves = (can > 0.4) & (YY < 44)
    lt = noise2(rng, 2.5, 2)
    arr[leaves] = mix(hexrgb("#121a15"), hexrgb("#2a3d31"), np.clip(0.35 + lt * 0.6, 0, 1)[..., None])[leaves]
    # the floor: moss and leaf litter; a path of packed earth winding back into the clearing
    floor = YY > 100
    ft = noise2(rng, 3, 3)
    arr[floor] = mix(hexrgb("#16211b"), hexrgb("#3a5241"), np.clip(0.35 + ft * 0.5, 0, 1)[..., None])[floor]
    pc = 74 + np.sin((YY - 100) * 0.12) * 8 + (YY - 100) * 0.25
    pw = 2 + (YY - 100) * 0.42 + noise2(rng, 2, 2) * 1.5
    path = floor & (np.abs(XX - pc) < pw)
    arr[path] = mix(hexrgb("#36291f"), hexrgb("#6e533a"), np.clip(0.45 + ft * 0.5, 0, 1)[..., None])[path]
    # a lantern on a crooked post beside the path, the scene's one light
    emit = np.zeros((H, W, 4))
    lx, ly = 88, 84
    arr[ly - 3:122, lx + 5:lx + 7] = hexrgb("#36291f"); arr[ly - 3:122, lx + 6] = hexrgb("#2a2019")   # a wooden post
    arr[ly - 4, lx + 1:lx + 7] = hexrgb("#36291f")                     # arm
    arr[ly - 3, lx + 2] = hexrgb("#15110e")                            # hook
    box = [(ly - 2, lx), (ly - 2, lx + 4)]
    arr[ly - 2, lx:lx + 5] = hexrgb("#15110e"); arr[ly + 6, lx:lx + 5] = hexrgb("#15110e")
    arr[ly - 1:ly + 6, lx] = hexrgb("#1f1813"); arr[ly - 1:ly + 6, lx + 4] = hexrgb("#1f1813")
    arr[ly - 3, lx + 2] = hexrgb("#1f1813")
    for y in range(ly - 1, ly + 6):
        for x in range(lx + 1, lx + 4):
            c = "#fbefcf" if (y in (ly + 2, ly + 3) and x == lx + 2) else ("#f4dca0" if y < ly + 5 else "#c99f68")
            emit[y, x] = list(hexrgb(c)) + [255]
    warm = glow(lx + 2, ly + 2, 58, 0.85) * 1.25 + glow(lx + 2, ly + 2, 14) * 0.7
    out = light_scene(arr, warm, cool=(0.64, 0.7, 0.8), tint=(1.2, 0.9, 0.5))
    img = finish(out, emit)
    rain(img, r, 130, col="#7d9799")
    specks(img, r, 10, ["#e3bf7a", "#f4dca0"], area=(20, 56, 130, 104))          # fireflies
    return Image.fromarray(quantize(np.asarray(img).astype(float)))

def lava_field(seed=3):
    rng = np.random.default_rng(seed); r = random.Random(seed)
    arr = vgrad([(0, "#1c1b22"), (34, "#2b2a33"), (62, "#3d3b46"), (76, "#574660")])
    sm = gaussian_filter(noise2(rng, 12, 3), 3) * 1.6   # a low smoke ceiling, lit red from below
    smoke = (sm + (1 - YY / 70) * 0.6) > 0.25
    arr[smoke] = mix(arr[smoke], mix(hexrgb("#2b2a33"), hexrgb("#57545e"), np.clip(YY / 70 + sm * 0.3, 0, 1)[..., None])[smoke], 0.45)
    xs = np.arange(W, dtype=float)                     # the volcano far off, a dark cone with its own small fire
    cone = 40 + np.clip(np.abs(xs - 102) - 5, 0, None) * 0.7 + noise1(rng, W, ((8, 1.5),))
    arr[ridge_mask(cone) & (YY < 82)] = hexrgb("#1c1b22")
    arr[40:42, 99:105] = hexrgb("#742f26")
    for i in range(12):                                # its smoke leaning away
        x = 102 + i * 1.5; y = 38 - i * 1.6; rad = 1.5 + i * 0.35
        mm = np.hypot(XX - x, YY - y) < rad; arr[mm] = mix(arr[mm], hexrgb("#57545e"), 0.35)
    rid = 70 + noise1(rng, W, ((20, 4), (6, 1.5)))
    arr[ridge_mask(rid) & (YY < 84)] = hexrgb("#15110e")
    field = YY >= 78
    ft = noise2(rng, 3, 3)
    arr[field] = mix(hexrgb("#1f1813"), hexrgb("#463426"), np.clip(0.35 + ft * 0.5, 0, 1)[..., None])[field]
    # glowing seams: cracks between cooled plates, hairline far off, wider and brighter near
    emit = np.zeros((H, W, 4))
    cells = rng.uniform([-10, 78], [W + 10, H + 10], (34, 2))
    wx = XX + gaussian_filter(rng.normal(size=(H, W)), 5) * 40 + gaussian_filter(rng.normal(size=(H, W)), 2.5) * 6   # warp the plates
    wy = YY + gaussian_filter(rng.normal(size=(H, W)), 5) * 16 + gaussian_filter(rng.normal(size=(H, W)), 2.5) * 2.5    # so seams wander
    d = np.sqrt(((wx[..., None] - cells[:, 0]) ** 2) + ((wy[..., None] - cells[:, 1]) * 2.2) ** 2)
    ds = np.sort(d, -1); gap = ds[..., 1] - ds[..., 0]
    depth = np.clip((YY - 78) / 60, 0, 1)
    wob = noise2(rng, 2, 2) * 0.5
    seam = (gap < 0.45 + depth * 1.7 + wob) & field
    seam &= rng.random((H, W)) < (0.82 + depth * 0.18)
    core = (gap < depth * 0.7) & seam
    for y, x in zip(*np.nonzero(seam)):
        t = depth[y, x]
        c = "#e3bf7a" if core[y, x] else ("#c99f68" if t > 0.6 else ("#b8532c" if t > 0.3 else "#742f26"))
        emit[y, x] = list(hexrgb(c)) + [255]
    warm = gaussian_filter(seam.astype(float) * (0.4 + depth), 3) * 2.2
    warm += glow(102, 41, 44) * 0.5 + np.clip((YY - 60) / 80, 0, 1) * 0.3
    out = light_scene(arr, warm, cool=(0.78, 0.8, 0.88), tint=(1.1, 0.7, 0.4))
    img = finish(out, emit)
    specks(img, r, 60, ["#7a7680", "#57545e"], area=(0, 0, W, 80), drift=-1)   # ash drifting in the smoke
    specks(img, r, 18, ["#e3bf7a", "#c99f68"], area=(0, 34, W, 118), drift=1)
    return Image.fromarray(quantize(np.asarray(img).astype(float)))

def summit(seed=5):
    rng = np.random.default_rng(seed); r = random.Random(seed)
    arr = vgrad([(0, "#10181a"), (34, "#1a2433"), (66, "#33495f"), (86, "#4b6680"), (96, "#7e5f6c")])
    sun = (20, 90)
    arr = mix(arr, hexrgb("#a8807a"), (glow(*sun, 50) * 0.45)[..., None])
    mountain(arr, rng, 122, 70, 104, 30, "#4b6680", "#243447", light_from=-1, mid="#33495f",
             snow=("#9fb6c8", "#4b6680"), snow_depth=4, rough=1.5)
    mountain(arr, rng, 30, 78, 104, 34, "#4b6680", "#243447", light_from=-1, mid="#33495f",
             snow=("#9fb6c8", "#4b6680"), snow_depth=4, rough=1.5)
    prof, m = mountain(arr, rng, 74, 20, 106, 58, "#6f8ba3", "#1c1b22", light_from=-1, mid="#3d3b46", rough=3.2, skew=0.15, soft=True,
                       snow=("#cfdbe2", "#4b6680"), snow_depth=10)
    tipcut = m & (YY < 27) & (np.abs(XX - 74) > np.sqrt(np.clip(YY - 19, 0, None)) * 2.6)        # round off the very top
    arr[tipcut] = vgrad([(0, "#10181a"), (34, "#1a2433")])[tipcut]
    m &= ~tipcut
    # the last light: a thin warm edge along the sunward ridge line
    edge = m & ~np.roll(m, 1, axis=1) & (XX < 76)
    for dy in (0, 1):
        e2 = np.roll(edge, dy, axis=0) & m
        arr[e2] = mix(arr[e2], hexrgb("#e3bf7a"), 0.7 - dy * 0.3)
    # a sea of cloud around the mountain's waist, lit gold from the low sun
    cl = noise2(rng, 10, 3)
    top = 96 + cl * 6 + np.sin(XX * 0.15) * 1.5
    cloud = YY > top
    ct = noise2(rng, 4, 2)
    lightc = np.clip(0.55 - (XX - 20) / 200 + ct * 0.25 - (YY - top) / 30, 0, 1)
    arr[cloud] = mix(hexrgb("#243447"), hexrgb("#a8807a"), (lightc * 0.8)[..., None])[cloud]
    edge = (np.abs(YY - top) < 1.0)
    arr[edge] = mix(arr[edge], hexrgb("#9fb6c8"), 0.35)
    warm = glow(*sun, 120) * 0.5
    out = light_scene(arr, warm, cool=(0.85, 0.88, 0.98), tint=(0.6, 0.45, 0.3))
    img = finish(out)
    rain(img, r, 90, col="#cfdbe2", slant=-2, length=(1, 3))          # snow blown sideways off the ridge
    return Image.fromarray(quantize(np.asarray(img).astype(float)))

SCENES = {"Glacier": glacier, "Grove": grove, "Lava Field": lava_field, "Summit": summit}

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "."); out.mkdir(parents=True, exist_ok=True)
    names = sys.argv[2:] or list(SCENES)
    for n in names:
        im = SCENES[n]()
        slug = n.lower().replace(" ", "-")
        im.save(out / f"{slug}_1x.png"); im.resize((W * 2, H * 2), Image.NEAREST).save(out / f"{slug}.png")
        print("ok", n)
