# The full landscape set (Dec 9), in the style of the four approved samples in landscape2.py.
# One function per card; SCENES maps card name -> function returning a 144x138 PIL image (already in PAL).
from ls2kit import *
import landscape2 as L2

# ================================================================ commons

def bedrock(seed=21):
    """A pavement of bare bedrock, split into slabs by deep cracks, running off under a violet dusk after rain."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (30, "#2b2a33"), (48, "#574660"), (58, "#7e5f6c"), (62, "#a8807a")])
    sun = (104, 62)
    halo(arr, *sun, 44, "#c99f68", 0.35, 0.5)
    clouds(arr, rng, 6, 52, "#2b2a33", cover=-0.05, sx=34, sy=3, alpha=0.75, under="#574660", under_a=0.45,
           lit="#a8807a", light=sun, lit_a=0.5)
    hz = 60
    hills = line(rng, 58, ((30, 3), (10, 1)))
    arr[below(hills) & (YY <= hz + 1)] = C("#2b2a33")
    gap, cid, g = persp_cells(rng, hz, n=50, k=46, depth=8)
    dy = np.maximum(YY - hz, 0.5)
    tone = (cid % 7) / 7.0
    n = anoise(rng, 8, 3, 3)
    slab = ramp(np.clip(0.35 + tone * 0.25 + n * 0.12 + np.clip(gap - 1, 0, 6) * 0.03, 0, 1), ["#2b2a33", "#3d3b46", "#57545e", "#7a7680"])
    slab = mix(slab, C("#3d3b46"), np.clip(1 - dy / 30, 0, 1)[..., None] * 0.5)
    arr[g] = slab[g]
    wid = 0.35 + dy * 0.035
    crack = g & (gap < wid)
    lip = g & (gap >= wid) & (gap < wid + 0.6 + dy * 0.012)
    arr[lip] = mix(arr[lip], C("#a39fa3"), 0.4)
    arr[crack] = C("#0b0908")
    # pools of rain in the slab hollows, holding the sky
    pud = g & ~crack & (anoise(rng, 10, 3, 2) > 0.7) & (gap > wid + 1)
    water(arr, rng, pud, hz, "#574660", "#3a3048", refl=0.85, wob=0.6, darken=0.95, ripples=0.1)
    fern = crack & (noise2(rng, 1.5, 2) > 1.0) & (YY > 90)
    arr[fern] = C("#2a3d31")
    grass_tufts(arr, r, crack & (YY > 80), 60, ["#3a5241", "#2a3d31", "#4c6440"], (1, 3), 0.2)
    fog_layer(arr, 56, 74, "#7e5f6c", 0.35, rng)
    warm = glow(*sun, 90, 0.5) * 0.5 + pud * 0.3
    return done(arr, warm, cool=(0.84, 0.86, 0.96), tint=(0.6, 0.38, 0.25))

def spire(seed=24):
    """A lone needle of rock standing out of the morning mist, cloud streaming past it in a high wind."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (40, "#33495f"), (84, "#6f8ba3"), (104, "#9fb6c8"), (138, "#6f8ba3")])
    halo(arr, 18, 96, 60, "#a8807a", 0.4, 0.6)
    clouds(arr, rng, 10, 70, "#4b6680", cover=0.0, sx=40, sy=3, alpha=0.6, lit="#9fb6c8", light=(18, 96))
    for cx, top, wb in ((36, 64, 9), (122, 72, 8)):           # far needles in the haze
        m = spire_mask(rng, cx, top, 120, 2.5, wb, bend=1.5)
        shade_mask(arr, rng, m, "#6f8ba3", "#587378", "#4b6680", light_from=-1, streak=3, ridges=3)
    fog_layer(arr, 70, 120, "#9fb6c8", 0.45, rng)
    m = spire_mask(rng, 84, 16, 138, 3.5, 16, bend=4, wob=1.4)
    shade_mask(arr, rng, m, "#7e5f6c", "#3d3b46", "#1c1b22", light_from=-1, streak=5, ridges=5, bulge=2.5)
    rim(arr, m, "#e3bf7a", 0.75, side=1); rim(arr, m, "#c99f68", 0.5, side=2)
    rim(arr, m, "#a8807a", 0.5)
    fog_layer(arr, 100, 140, "#cfdbe2", 0.55, rng)
    clouds(arr, rng, 92, 130, "#9fb6c8", cover=0.15, sx=36, sy=3, alpha=0.55, lit="#cfdbe2", light=(18, 96))
    warm = glow(18, 96, 110, 0.7) * 0.45
    def post(img):
        wind(img, r, 26, "#cfdbe2", (0, 10, W, 110), (6, 16), 0.35, dy=-0.05)
        birds(img, r, 3, "#1c1b22", (100, 30, 136, 50))
    return done(arr, warm, cool=(0.84, 0.88, 0.98), tint=(0.6, 0.4, 0.25), post=post)

def tide_pool(seed=25):
    """Rock pools at low tide, the sun going down into the sea beyond and lying in the pools."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (26, "#3a3048"), (44, "#7e5f6c"), (52, "#a8807a")])
    sun = (46, 50)
    halo(arr, *sun, 46, "#c99f68", 0.45, 0.6)
    clouds(arr, rng, 6, 44, "#3a3048", cover=0.05, sx=34, sy=3, alpha=0.8, lit="#a8807a", light=sun, lit_a=0.8)
    disc(arr, *sun, 3, "#f4dca0")
    sea = YY >= 52
    water(arr, rng, sea, 52, "#33495f", "#1a2433", refl=0.45, wob=2)
    glitter(arr, r, 46, 53, 66, "#e3bf7a", 1, 6, 0.8)
    waves(arr, rng, sea, 52, 72, "#7d9799", "#1a2433", density=0.4, a=0.35)
    rocks = below(64 + noise1(rng, W, ((22, 5), (8, 2), (3, 0.7))))
    land(arr, rng, rocks, "#2b2a33", "#15110e", sx=6, sy=3, tex=0.7)
    shade_mask(arr, rng, rocks, "#3d3b46", "#2b2a33", "#0b0908", light_from=-1, bulge=0.6, ridges=2.5, scale=12, fine=0.5, tex=4)
    rim(arr, rocks, "#c99f68", 0.7)
    pool = blob(rng, 70, 104, 54, 22, 0.12, 7) & rocks & (YY > 84)
    lip = (distance_transform_edt(~pool) < 2.5) & ~pool & rocks
    arr[lip] = mix(arr[lip], C("#0b0908"), 0.5)
    water(arr, rng, pool, 70, "#3a3048", "#1c1b22", refl=0.92, wob=0.8, darken=0.95, ripples=0.08)
    farlip = pool & ~np.roll(pool, 2, axis=0)
    arr[farlip] = mix(arr[farlip], C("#15110e"), 0.7)
    glitter(arr, r, 58, 90, 120, "#e3bf7a", 1, 5, 0.6, 0.8)
    weed = (distance_transform_edt(~pool) < 2.2) & rocks & ~pool & (noise2(rng, 1.5, 2) > -0.1)
    arr[weed] = ramp(noise2(rng, 1.5, 1)[weed] * 0.5 + 0.5, ["#121a15", "#2a3d31", "#4c6440"])
    for _ in range(10):
        y, x = r.randint(90, 126), r.randint(20, 120)
        if pool[y, x] and not pool[y - 2, x]: arr[y, x] = C("#a8807a"); arr[y, x + 1] = C("#7e5f6c")
    warm = glow(*sun, 140, 0.7) * 0.55
    def post(img): specks(img, r, 22, ["#cfdbe2", "#9fb6c8"], area=(0, 54, W, 70))
    return done(arr, warm, cool=(0.8, 0.82, 0.94), tint=(0.8, 0.5, 0.3), post=post)

def stone_field(seed=26):
    """Grey boulders scattered across wet grassland under low cloud and a fine drizzle."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#2b2a33"), (40, "#57545e"), (64, "#7a7680")])
    clouds(arr, rng, 0, 56, "#3d3b46", cover=0.25, sx=40, sy=5, alpha=0.8, lit="#a39fa3", light=(110, 20), lit_a=0.4)
    halo(arr, 110, 30, 50, "#a9bcbc", 0.2)
    hz = line(rng, 66, ((36, 4), (12, 1.5)))
    arr[below(hz - 4)] = C("#3d3b46")
    fog_layer(arr, 56, 78, "#7a7680", 0.5, rng)
    g = below(hz)
    land(arr, rng, g, "#3d585e", "#16211b", sx=20, sy=3, tex=0.5, dark="#2a2019", dark_a=0.5)
    pts = []
    for _ in range(46):
        y = 66 + (r.random() ** 1.4) * 72; s = 0.8 + (y - 66) / 70 * 12 * r.uniform(0.6, 1.3)
        pts.append((y, r.uniform(-6, W + 6), s))
    for y, x, s in sorted(pts):
        sh = blob(rng, x + s * 0.4, y + 0.6, s * 1.25, s * 0.35, 0.2, 2)
        arr[sh] = mix(arr[sh], C("#121a15"), 0.6)
        m = blob(rng, x, y - s * 0.45, s, s * 0.75, 0.25, 2) & (YY < y + 1)
        if m.any():
            shade_mask(arr, rng, m, "#7a7680" if y > 90 else "#57545e", "#3d3b46", "#1c1b22", light_from=1, light_y=0.5,
                       bulge=2.0, ridges=2.5, scale=3, tex=5)
            lich = m & (noise2(rng, 1.2, 1) > 1.3)
            arr[lich] = mix(arr[lich], C("#86995f"), 0.3)
    grass_tufts(arr, r, g & (YY > 90), 160, ["#3a5241", "#2a3d31", "#584230"], (1, 3), 0.2)
    def post(img): rain(img, r, 110, col="#a39fa3", slant=4, length=(2, 5))
    return done(arr, None, cool=(0.86, 0.9, 0.94))

def ashfield(seed=27):
    """Burnt forest: dead trunks in grey ash, the sun a dull disc through smoke, embers still alive in the ground."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#2a2019"), (36, "#463426"), (70, "#6e533a"), (84, "#8a6a48")])
    sun = (100, 46)
    halo(arr, *sun, 60, "#a8845a", 0.5)
    disc(arr, *sun, 5, "#c99f68")
    clouds(arr, rng, 0, 80, "#36291f", cover=0.2, sx=24, sy=8, alpha=0.55)
    hz = line(rng, 84, ((30, 3), (8, 1)))
    arr[below(hz - 3)] = C("#463426")
    fog_layer(arr, 70, 96, "#8a6a48", 0.45, rng)
    g = below(hz)
    n = land(arr, rng, g, "#7a7680", "#3d3b46", sx=14, sy=3, tex=0.6, dark="#1c1b22", dark_a=0.6)
    for layer, (cnt, col, wmin, wmax, yb0) in enumerate(((18, "#36291f", 1, 1, 86), (11, "#1f1813", 1, 2, 96), (6, "#0b0908", 2, 4, 118))):
        for _ in range(cnt):
            x = r.randint(-2, W); w = r.randint(wmin, wmax); yb = yb0 + r.randint(-3, 8)
            top = yb - r.randint(18, 50) * (1 + layer * 0.6)
            lean = r.uniform(-0.08, 0.08)
            for y in range(max(0, int(top)), min(H, yb)):
                xx = int(x + lean * (yb - y))
                arr[y, max(0, xx):max(0, xx + w)] = C(col)
            for _ in range(r.randint(0, 3)):           # stub branches
                y = r.randint(int(max(0, top)), yb - 8); d = r.choice((-1, 1)); xx = int(x + lean * (yb - y)) + (w if d > 0 else -1)
                for k in range(r.randint(2, 6)):
                    px, py = xx + d * k, y - k // 2
                    if 0 <= px < W and 0 <= py < H: arr[py, px] = C(col)
    emit = new_emit()
    hot = g & (noise2(rng, 1.5, 2) > 1.55) & (YY > 92)
    lava(emit, hot, np.clip(noise2(rng, 1, 1)[...] * 0.3 + 0.55, 0, 1))
    for x in (40, 96, 124):
        plume(arr, rng, x, 112, 50, 1, 7, "#7a7680", 0.35, lean=0.15)
    warm = glow(*sun, 120) * 0.45 + gaussian_filter(hot.astype(float), 3) * 2.5
    def post(img):
        specks(img, r, 90, ["#a39fa3", "#7a7680", "#57545e"], drift=-1)
        specks(img, r, 12, ["#d9783a", "#eea24f"], area=(0, 60, W, 130), drift=1)
    return done(arr, warm, cool=(0.82, 0.82, 0.86), tint=(0.7, 0.45, 0.22), emit=emit, post=post)

def snowfield(seed=29):
    """A wide snowfield in the blue hour, wind-carved and quiet, a stand of black spruce, soft snow falling."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (40, "#243447"), (68, "#4b6680"), (78, "#7e5f6c")])
    clouds(arr, rng, 0, 50, "#33495f", cover=0.2, sx=34, sy=6, alpha=0.6)
    mountain(arr, rng, 40, 60, 78, 40, "#6f8ba3", "#4b6680", light_from=-1, mid="#587378", rough=1.0, soft=True)
    mountain(arr, rng, 112, 56, 78, 46, "#9fb6c8", "#4b6680", light_from=-1, mid="#6f8ba3", rough=1.2, soft=True,
             snow=("#cfdbe2", "#6f8ba3"), snow_depth=6)
    fog_layer(arr, 62, 84, "#6f8ba3", 0.5, rng)
    hz = line(rng, 78, ((30, 1.5), (9, 0.5)))
    g = below(hz)
    n = anoise(rng, 26, 3, 3)
    drift = np.sin(YY * 0.5 + n * 3 + XX * 0.04)
    t = np.clip((YY - 78) / 60, 0, 1)
    col = ramp(np.clip(0.55 + drift * 0.18 + n * 0.15 - t * 0.25, 0, 1), ["#33495f", "#4b6680", "#6f8ba3", "#9fb6c8", "#cfdbe2"])
    arr[g] = col[g]
    for i in range(12):                             # a stand of black spruce, small and far
        x = 22 + r.uniform(0, 34); yb = 80 + r.uniform(0, 4)
        conifer(arr, r, x, yb, r.uniform(7, 14), "#10181a", w=r.uniform(1.5, 2.6))
    for x, yb, h in ((118, 110, 26), (128, 114, 20), (110, 116, 16)):
        conifer(arr, r, x, yb, h, "#10181a", w=h * 0.26, lit="#243447", light_from=-1)
    def post(img):
        specks(img, r, 120, ["#cfdbe2", "#9fb6c8", "#e8ede9"], drift=1)
        specks(img, r, 30, ["#e8ede9"], area=(0, 0, W, H), drift=0)
    warm = glow(70, 78, 100, 0.3) * 0.25
    return done(arr, warm, cool=(0.84, 0.9, 1.0), tint=(0.4, 0.25, 0.3), post=post)

def lava_flow(seed=31):
    """A single river of lava winding down out of the dark hills toward you, steam and smoke rising off it."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#15110e"), (40, "#2a1311"), (62, "#3a1614")])
    clouds(arr, rng, 0, 60, "#2b2a33", cover=0.2, sx=26, sy=6, alpha=0.8, under="#55211c", under_a=0.6)
    hill = line(rng, 40, ((40, 10), (12, 3), (4, 1))) + np.abs(xs - 40) * 0.25
    hm = below(hill)
    shade_mask(arr, rng, hm, "#2a2019", "#1f1813", "#0b0908", light_from=1, bulge=1.5, ridges=5, scale=8)
    t = np.clip((YY - 40) / 98, 0, 1)
    cx = 40 + t * 50 + np.sin(t * 7.5) * (6 + t * 14) + noise2(rng, 6, 2) * 2
    hw = 1 + t ** 1.4 * 16 + noise2(rng, 3, 2) * 1.2
    flow = (np.abs(XX - cx) < hw) & hm & (YY > 44)
    bank = (np.abs(XX - cx) < hw + 1.8 + t * 2) & hm & ~flow & (YY > 44)
    arr[bank] = C("#15110e")
    emit = new_emit()
    across = np.abs(XX - cx) / np.maximum(hw, 1)
    crust = anoise(rng, 3, 6, 2)
    heat = np.clip(0.95 - across * 0.55 - (crust > 0.5) * 0.45 - (1 - t) * 0.35 + noise2(rng, 1.5, 1) * 0.08, 0, 1)
    lava(emit, flow, heat)
    plume(arr, rng, 52, 60, 56, 2, 14, "#3d3b46", 0.5, lean=-0.2)
    plume(arr, rng, 96, 112, 70, 4, 20, "#57545e", 0.4, lean=-0.3)
    warm = gaussian_filter(flow * (0.5 + t), 5) * 3.0 + gaussian_filter(flow.astype(float), 14) * 2
    def post(img):
        specks(img, r, 26, ["#eea24f", "#d9783a", "#e3bf7a"], area=(20, 30, 130, 130), drift=1)
        specks(img, r, 40, ["#57545e", "#3d3b46"], area=(0, 0, W, 60), drift=-1)
    return done(arr, warm, cool=(0.7, 0.68, 0.76), tint=(1.1, 0.55, 0.3), emit=emit, post=post)

def bluff(seed=32):
    """A grassy headland at dawn, falling to a grey sea, the grass flattened by a steady onshore wind."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (30, "#4b6680"), (56, "#9fb6c8"), (66, "#cfdbe2")])
    sun = (22, 64)
    halo(arr, *sun, 50, "#f4dca0", 0.4, 0.6)
    clouds(arr, rng, 4, 54, "#4b6680", cover=0.05, sx=40, sy=3, alpha=0.7, lit="#e3bf7a", light=sun, lit_a=0.7)
    sea = YY >= 66
    water(arr, rng, sea, 66, "#4b6680", "#1a2433", refl=0.4, wob=2.5)
    waves(arr, rng, sea, 66, H, "#9fb6c8", "#1a2433", density=0.5, sx=12, sy=1.2, a=0.45)
    glitter(arr, r, 22, 67, 90, "#f4dca0", 1, 8, 0.7, 0.7)
    # the bluff: a grass-topped cliff filling the right, its top tilting down toward the sea
    topl = 52 + np.clip(78 - xs, 0, None) * 0.9 + noise1(rng, W, ((14, 3), (5, 1)))
    edge_x = 64 + noise2(rng, 4, 2) * 3 + (YY - 52) * 0.12
    cliff = below(topl) & (XX > edge_x)
    shade_mask(arr, rng, cliff, "#6e533a", "#36291f", "#15110e", light_from=-1, streak=10, strata=2, ridges=0.6, bulge=1.0, fine=0.5)
    turf = cliff & (YY < topl[None, :] + 6 + noise2(rng, 2, 2) * 2 + np.clip((XX - 90) * 0.3, 0, 30))
    tt = noise2(rng, 2, 2)
    arr[turf] = ramp(0.5 + tt[turf] * 0.4 - (YY[turf] - 52) / 120, ["#1f2e25", "#3a5241", "#4c6440", "#66804f"])
    rim(arr, turf, "#86995f", 0.6)
    grass_tufts(arr, r, turf, 200, ["#4c6440", "#66804f", "#2a3d31"], (1, 3), 0.9)
    surf = sea & ~cliff & (distance_transform_edt(~cliff) < 3 + noise2(rng, 2, 2)) & (YY > 70)
    arr[surf] = mix(arr[surf], C("#cfdbe2"), 0.55)
    warm = glow(*sun, 150, 0.7) * 0.45
    def post(img):
        wind(img, r, 30, "#cfdbe2", (0, 10, W, 90), (5, 14), 0.3, dy=-0.04)
        birds(img, r, 4, "#1c1b22", (30, 24, 70, 44))
    return done(arr, warm, cool=(0.84, 0.88, 0.98), tint=(0.6, 0.42, 0.22), post=post)

def marsh(seed=33):
    """Reed beds and still channels under a pale, misted evening; a far line of trees, a weak sun."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#2c434a"), (40, "#587378"), (62, "#7d9799")])
    halo(arr, 96, 48, 30, "#a9bcbc", 0.4)
    disc(arr, 96, 48, 4, "#a9bcbc")
    clouds(arr, rng, 0, 44, "#3d585e", cover=0.15, sx=40, sy=4, alpha=0.6)
    tl = treeline(rng, 62, 9, "round", (2, 5))
    arr[below(tl) & (YY < 64)] = C("#2c434a")
    fog_layer(arr, 50, 72, "#7d9799", 0.5, rng)
    g = YY >= 62
    land(arr, rng, g, "#3d585e", "#1f2e25", sx=20, sy=2, tex=0.4)
    # channels: wandering bands of water that widen as they come toward you
    t = np.clip((YY - 62) / 76, 0, 1)
    c1 = 30 + noise2(rng, 14, 2) * 18 + t * 50
    w1 = 1 + t ** 1.5 * 12
    ch = ((np.abs(XX - c1) < w1) | (anoise(rng, 26, 2, 2) > 0.8 + t * 0.3)) & g & (YY > 63)
    water(arr, rng, ch, 62, "#587378", "#2c434a", refl=0.7, wob=1)
    glitter(arr, r, 96, 64, 80, "#a9bcbc", 1, 3, 0.5, 0.5)
    # reed beds: dense vertical strokes, olive and dead-straw, taller close up
    for band in range(6):
        y0 = 64 + band * 12
        for _ in range(70 + band * 25):
            x = r.uniform(0, W); y = r.randint(y0, y0 + 12)
            if y >= H or ch[min(y, H - 1), int(x) % W]: continue
            L = int(2 + band * 1.8 + r.uniform(0, 3))
            col = r.choice(["#4c6440", "#3a5241", "#584230", "#6e533a", "#2a3d31"])
            lean = 0.1 + r.uniform(-0.1, 0.1)
            for k in range(L):
                px, py = int(x + lean * k), y - k
                if 0 <= px < W and 0 <= py < H: arr[py, px] = C(col)
            if band > 2 and r.random() < 0.25:
                for k in range(2):
                    py = y - L - k
                    if 0 <= py < H and 0 <= int(x + lean * L) < W: arr[py, int(x + lean * L)] = C("#36291f")
    fog_layer(arr, 60, 100, "#7d9799", 0.25, rng)
    return done(arr, glow(96, 48, 60) * 0.15, cool=(0.86, 0.92, 0.94), tint=(0.3, 0.3, 0.2))

def steam_vent(seed=34):
    """Black cracked rock under a storm sky, steam tearing sideways off three vents."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (34, "#2b2a33"), (60, "#3d3b46"), (76, "#57545e")])
    clouds(arr, rng, 0, 70, "#2b2a33", cover=0.3, sx=30, sy=7, alpha=0.85, lit="#57545e", light=(70, 80), lit_a=0.5)
    rid = line(rng, 72, ((30, 6), (9, 2)))
    arr[below(rid)] = C("#2b2a33")
    fog_layer(arr, 64, 86, "#57545e", 0.4, rng)
    hz = line(rng, 82, ((40, 2), (10, 1)))
    g = below(hz)
    land(arr, rng, g, "#3d3b46", "#1c1b22", sx=12, sy=3, tex=0.55, dark="#0b0908", dark_a=0.5)
    gap, cid, _ = persp_cells(rng, 78, n=30, k=30, depth=5)
    wd = 0.3 + (YY - 82) * 0.02
    cr = g & (gap < wd)
    lit = g & (gap >= wd) & (gap < wd + 0.6 + (YY - 82) * 0.01)
    arr[lit] = mix(arr[lit], C("#57545e"), 0.5)
    arr[cr] = C("#0b0908")
    emit = new_emit()
    vents = [(30, 94, 50, 7), (78, 108, 66, 11), (122, 90, 44, 6)]
    for x, y, h, w in vents:
        hole = blob(rng, x, y, w * 0.6, 1.8, 0.3, 2)
        arr[hole] = C("#0b0908")
        crust = (distance_transform_edt(~hole) < 3) & ~hole
        arr[crust] = mix(arr[crust], C("#a8845a"), 0.45)
        lava(emit, blob(rng, x, y, w * 0.3, 0.7, 0.2, 2), np.full((H, W), 0.2))
    for x, y, h, w in vents:
        plume(arr, rng, x, y, h * 1.3, 2, w * 1.8, "#cfdbe2", 0.85, lean=0.6, wisp=0.7)
        plume(arr, rng, x + 6, y - 8, h * 1.2, 4, w * 2.4, "#9fb6c8", 0.5, lean=0.8, wisp=1.0)
    warm = sum(glow(x, y, 14) for x, y, _, _ in vents) * 0.6
    def post(img): rain(img, r, 80, col="#7a7680", slant=2, length=(3, 6))
    return done(arr, warm, cool=(0.86, 0.9, 0.96), tint=(0.9, 0.5, 0.3), emit=emit, post=post)

def sea_stack(seed=35):
    """A tall stack of rock standing off the coast in a grey swell, a break in the cloud lighting its seaward side."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (30, "#2b2a33"), (60, "#57545e"), (72, "#7d9799")])
    brk = (120, 34)
    clouds(arr, rng, 0, 66, "#2b2a33", cover=0.35, sx=30, sy=6, alpha=0.9, lit="#a39fa3", light=brk, lit_a=0.7)
    halo(arr, *brk, 30, "#a8845a", 0.2)
    hz = 72
    far = line(rng, 68, ((20, 2),)) + np.where(xs < 22, 0, 20)
    arr[below(far) & (YY <= hz)] = C("#2b2a33")
    sea = YY > hz
    water(arr, rng, sea, hz, "#3d585e", "#16211b", refl=0.35, wob=3, ripples=0.4, rip_col="#7d9799")
    waves(arr, rng, sea, hz, H, "#a9bcbc", "#10181a", density=0.55, sx=14, sy=1.6, a=0.4)
    m = spire_mask(rng, 54, 22, 112, 8, 17, bend=-3, wob=2.2, round_top=3)
    shade_mask(arr, rng, m, "#8a6a48", "#3d3b46", "#15110e", light_from=1, strata=3, streak=3, ridges=4, bulge=2)
    cap = m & (YY < 30 + noise2(rng, 2, 2) * 2)
    arr[cap] = ramp(noise2(rng, 1.5, 2)[cap] * 0.4 + 0.5, ["#1f2e25", "#3a5241", "#4c6440"])
    rim(arr, m, "#e3bf7a", 0.6, side=-1)
    m2 = spire_mask(rng, 92, 58, 90, 4, 8, bend=1, wob=1.4)
    shade_mask(arr, rng, m2, "#57545e", "#2b2a33", "#15110e", light_from=1, strata=2, ridges=3)
    rim(arr, m2, "#c99f68", 0.4, side=-1)
    for mm, yb in ((m, 112), (m2, 90)):
        base = (YY > yb - 6) & (YY < yb + 4) & (distance_transform_edt(~mm) < 5) & ~mm
        n = noise2(rng, 1.5, 2)
        arr[base & (n > -0.3)] = mix(arr[base & (n > -0.3)], C("#cfdbe2"), 0.7)
        plume(arr, rng, int(np.mean(np.nonzero(mm[yb - 2])[0])) if mm[yb - 2].any() else 54, yb, 26, 6, 14, "#a9bcbc", 0.4, lean=-0.3)
    glitter(arr, r, 116, 74, 100, "#c99f68", 1, 5, 0.5, 0.5)
    warm = glow(*brk, 110) * 0.5 + glow(64, 60, 40) * 0.2
    def post(img):
        birds(img, r, 5, "#cfdbe2", (70, 30, 120, 56))
        specks(img, r, 40, ["#cfdbe2", "#a9bcbc"], area=(20, 80, 110, 120))
    return done(arr, warm, cool=(0.84, 0.9, 0.94), tint=(0.6, 0.44, 0.24), post=post)

def flint(seed=36):
    """A chalk bank cut open, dark bands of flint nodules in the white, moonlit; shards glinting at its foot."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#10181a"), (40, "#1a2433"), (70, "#33495f")])
    stars(arr, r, 40, 60)
    moon = (30, 22)
    halo(arr, *moon, 40, "#9fb6c8", 0.3)
    disc(arr, *moon, 4, "#e8ede9", "#10181a", off=(-1.8, 0.8))
    downs = line(rng, 58, ((50, 8), (16, 2))) - np.clip(xs - 60, 0, None) * 0.15
    dm = below(downs)
    land(arr, rng, dm, "#2a3d31", "#1f2e25", sx=20, sy=4, tex=0.5)
    rim(arr, dm, "#3a5241", 0.6)
    # the cut: a pale chalk face with dark flint bands across it
    ft = line(rng, 66, ((40, 4), (12, 1.5))) + 4
    face = below(ft) & (YY < 104 + noise1(rng, W, ((20, 4), (7, 1.5)))[None, :])
    shade_mask(arr, rng, face, "#a39fa3", "#7a7680", "#3d3b46", light_from=-1, streak=6, ridges=2, bulge=1.2, tex=5)
    for by in (78, 92):
        bandc = by + np.sin(XX * 0.05 + by) * 3 + noise2(rng, 6, 2) * 1.5
        nod = face & (np.abs(YY - bandc) < 1.4 + noise2(rng, 1.5, 2) * 1.2) & (noise2(rng, 1.6, 2) > 0.1)
        arr[nod] = ramp(noise2(rng, 1, 1)[nod] * 0.4 + 0.4, ["#0b0908", "#1c1b22", "#2b2a33"])
        hi = nod & ~np.roll(nod, 1, axis=0)
        arr[hi] = C("#587378")
    turf = face & ~np.roll(face, 2, axis=0)
    arr[turf] = C("#1f2e25")
    # the scree: flint and chalk lumps in the grass at the foot of the cut
    g = YY >= 102 + noise1(rng, W, ((20, 3),))[None, :]
    land(arr, rng, g & ~face, "#2a3d31", "#16211b", sx=8, sy=3, tex=0.6)
    for _ in range(70):
        y = r.randint(104, H - 1); x = r.randint(0, W - 1); s = 0.6 + (y - 104) / 34 * 2.4
        mm = blob(rng, x, y, s * 1.3, s * 0.8, 0.3, 1.5)
        chalk = r.random() < 0.4
        arr[mm] = C("#7d9799") if chalk else C("#1c1b22")
        tip = mm & ~np.roll(mm, 1, axis=0)
        arr[tip] = C("#cfdbe2") if chalk else C("#7d9799")
    gl = []
    for _ in range(14):
        y, x = r.randint(114, H - 2), r.randint(2, W - 3); gl.append((x, y))
    def post(img):
        d = ImageDraw.Draw(img)
        for x, y in gl:
            d.point((x, y), fill=(232, 237, 233))
            if r.random() < 0.4: d.point((x + 1, y), fill=(159, 182, 200)); d.point((x - 1, y), fill=(159, 182, 200))
    return done(arr, glow(*moon, 160) * 0.1, cool=(0.86, 0.92, 1.0), tint=(0.1, 0.12, 0.16), post=post)

def pass_(seed=37):
    """A mountain pass: a saddle of snow between dark shoulders, a cairned path, cloud pouring over the col."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (30, "#3d3b46"), (52, "#7a7680"), (62, "#a8807a")])
    halo(arr, 72, 58, 40, "#c99f68", 0.4, 0.6)
    clouds(arr, rng, 0, 44, "#2b2a33", cover=0.3, sx=28, sy=5, alpha=0.85, lit="#a39fa3", light=(72, 58))
    mountain(arr, rng, 72, 46, 70, 30, "#7a7680", "#3d3b46", light_from=-1, mid="#57545e", rough=1, soft=True,
             snow=("#a39fa3", "#57545e"), snow_depth=8)
    fog_layer(arr, 48, 72, "#a39fa3", 0.45, rng)
    mountain(arr, rng, 6, 10, 130, 64, "#3d3b46", "#1c1b22", light_from=1, mid="#2b2a33", skew=0.3, rough=3, soft=True,
             snow=("#7a7680", "#3d3b46"), snow_depth=3)
    mountain(arr, rng, 140, 18, 130, 66, "#57545e", "#1c1b22", light_from=-1, mid="#2b2a33", skew=-0.3, rough=3, soft=True,
             snow=("#a39fa3", "#3d3b46"), snow_depth=3)
    col_ = line(rng, 74, ((20, 2), (6, 0.8))) + np.abs(xs - 72) ** 1.6 * 0.03
    sm = below(col_)
    n = anoise(rng, 16, 3, 3)
    arr[sm] = ramp(np.clip(0.6 + n * 0.25 - (YY - 74) / 120, 0, 1), ["#3d3b46", "#57545e", "#7a7680", "#a39fa3"])[sm]
    rk = sm & (noise2(rng, 3, 3) > 0.9)
    arr[rk] = mix(arr[rk], C("#1c1b22"), 0.8)
    t = np.clip((YY - 76) / 62, 0, 1)
    pc = 72 + np.sin(t * 5) * (4 + t * 16); pw = 0.4 + t * 3
    path = sm & (np.abs(XX - pc) < pw) & (YY > 76)
    arr[path] = mix(arr[path], C("#36291f"), 0.7)
    for k, (cx, cy) in enumerate(((78, 84), (60, 104))):
        s = 1 + k * 1.2
        for j in range(3):
            stone = blob(rng, cx, cy - j * s * 1.4, s * (1.4 - j * 0.3), s * 0.7, 0.2, 1.5)
            arr[stone] = C("#2b2a33"); arr[stone & ~np.roll(stone, 1, axis=0)] = C("#7a7680")
    plume(arr, rng, 72, 70, 30, 14, 40, "#a39fa3", 0.4, lean=0.2, wisp=1.0)
    warm = glow(72, 58, 70, 0.6) * 0.5
    def post(img): rain(img, r, 90, col="#cfdbe2", slant=-2, length=(1, 3))
    return done(arr, warm, cool=(0.84, 0.86, 0.96), tint=(0.6, 0.4, 0.24), post=post)

def scrubland(seed=38):
    """Dry scrub on red-brown ground, the sun low and swollen in dust, long shadows behind every bush."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#2a2019"), (36, "#584230"), (66, "#8a6a48"), (80, "#a8845a")])
    sun = (36, 72)
    halo(arr, *sun, 50, "#c99f68", 0.5, 0.7)
    disc(arr, *sun, 7, "#e3bf7a")
    clouds(arr, rng, 30, 74, "#6e533a", cover=-0.1, sx=50, sy=2, alpha=0.6)
    hz = line(rng, 80, ((30, 2), (10, 0.8)))
    far = line(rng, 76, ((40, 3), (12, 1)))
    arr[below(far) & ~below(hz)] = C("#463426")
    g = below(hz)
    land(arr, rng, g, "#6e533a", "#36291f", sx=18, sy=3, tex=0.5, dark="#2a2019", dark_a=0.4)
    fog_layer(arr, 70, 92, "#a8845a", 0.4, rng)
    pts = sorted((80 + (r.random() ** 1.5) * 58, r.uniform(-4, W + 4)) for _ in range(70))
    for y, x in pts:
        s = 0.8 + (y - 80) / 58 * 6 * r.uniform(0.6, 1.3)
        shadow = blob(rng, x + s * 1.6, y + 0.5, s * 2.2, s * 0.35, 0.2, 2)
        arr[shadow] = mix(arr[shadow], C("#2a2019"), 0.6)
        broadleaf(arr, rng, x, y - s * 0.6, s * 1.1, s * 0.75, "#1f2e25", "#3a5241", "#86995f" if False else "#66804f", light_from=-1, rough=0.45)
    grass_tufts(arr, r, g & (YY > 96), 160, ["#8a6a48", "#a8845a", "#6e533a"], (1, 3), 0.3)
    warm = glow(*sun, 160, 0.6) * 0.6
    def post(img): specks(img, r, 30, ["#c99f68", "#a8845a"], area=(0, 60, W, 110), drift=1)
    return done(arr, warm, cool=(0.84, 0.82, 0.84), tint=(0.6, 0.42, 0.22), post=post)

def wilderness(seed=39):
    """Forest to the far mountains and no road through it; a river catching light, a storm coming over."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (24, "#2b2a33"), (50, "#587378"), (60, "#9fb6c8")])
    clouds(arr, rng, 0, 50, "#1c1b22", cover=0.4, sx=26, sy=8, alpha=0.9, lit="#7a7680", light=(30, 50), lit_a=0.5)
    for x in range(92, 140, 2):                     # a rain curtain under the storm
        a = 0.25 * (0.5 + 0.5 * math.sin(x * 0.7))
        arr[30:72, x:x + 1] = mix(arr[30:72, x:x + 1], C("#3d3b46"), a)
    mountain(arr, rng, 40, 42, 66, 40, "#7d9799", "#3d585e", light_from=-1, mid="#587378", rough=1.4, soft=True,
             snow=("#a9bcbc", "#587378"), snow_depth=4)
    mountain(arr, rng, 110, 48, 66, 44, "#587378", "#2c434a", light_from=-1, mid="#3d585e", rough=1.4, soft=True)
    fog_layer(arr, 54, 74, "#7d9799", 0.5, rng)
    for k, (base, h, col) in enumerate(((68, 6, "#2c434a"), (78, 8, "#203239"), (92, 12, "#16211b"), (112, 16, "#121a15"))):
        top = treeline(rng, line(rng, base, ((30, 4 + k), (9, 1.5))), h, "conifer", (2, 4))
        m = below(top)
        n = noise2(rng, 2, 2)
        arr[m] = mix(C(col), C("#3a5241"), np.clip(0.3 + n * 0.25 - k * 0.05, 0, 1)[..., None])[m]
        if k < 3: fog_layer(arr, base - 6, base + 10, "#587378", 0.3, rng)
        if k == 1:                                  # the river, glinting between the second and third bands of trees
            t = np.clip((YY - 74) / 30, 0, 1)
            rc = 50 + np.sin(YY * 0.25) * 10 + t * 30
            riv = (np.abs(XX - rc) < 0.6 + t * 2.5) & (YY > 74) & (YY < 104)
            arr[riv] = mix(C("#7d9799"), C("#cfdbe2"), (noise2(rng, 2, 1) > 0.5)[..., None] * 0.6)[riv]
    sun = glow(36, 60, 60) * 0.0
    patch = glow(50, 84, 40, 0.5)
    arr[:] = mix(arr, arr * 1.5, (patch * 0.35)[..., None])
    def post(img):
        birds(img, r, 3, "#10181a", (30, 34, 70, 50))
        d = ImageDraw.Draw(img)
        pts = bolt(np.asarray(img).astype(float).copy(), r, 118, 30, 62, "#cfdbe2", branch=1)
        for y, x in pts:
            if 0 <= x < W: d.point((x, y), fill=(207, 219, 226))
    return done(arr, patch * 0.3, cool=(0.86, 0.9, 0.96), tint=(0.5, 0.45, 0.25), post=post)

def delta(seed=40):
    """A river splitting into a hundred channels across the mud on its way to the sea, the evening sky in every one."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (20, "#4b6680"), (36, "#a8807a"), (42, "#c99f68")])
    halo(arr, 96, 40, 40, "#e3bf7a", 0.4, 0.5)
    clouds(arr, rng, 2, 34, "#4b6680", cover=0.0, sx=40, sy=3, alpha=0.7, lit="#e3bf7a", light=(96, 40), lit_a=0.7)
    hz = 42
    water(arr, rng, YY > hz, hz, "#6f8ba3", "#33495f", refl=0.6, wob=1.5)
    glitter(arr, r, 96, 43, 56, "#f4dca0", 1, 5, 0.7)
    coast = 54 + noise1(rng, W, ((20, 4), (7, 1.5)))
    land_m = below(coast)
    land(arr, rng, land_m, "#3a5241", "#1f2e25", sx=12, sy=4, tex=0.6, dark="#36291f", dark_a=0.5)
    chm = channels(None, r, [58, 70, 84], 50, spread=0.5, split=0.07, w0=5, w1=0.3, wander=1.0) & land_m
    chm |= channels(None, r, [20, 120], 54, spread=0.4, split=0.05, w0=1.6, w1=0.3, wander=0.9) & land_m
    chm = gaussian_filter(chm.astype(float), 0.6) > 0.35
    water(arr, rng, chm, hz, "#a8807a", "#4b6680", refl=0.75, wob=0.6, darken=0.95, ripples=0.05)
    sedge = land_m & ~chm & (distance_transform_edt(~chm) < 1.5)
    arr[sedge] = mix(arr[sedge], C("#584230"), 0.6)
    fog_layer(arr, 40, 66, "#a8807a", 0.35, rng)
    warm = glow(96, 40, 150, 0.5) * 0.45 + chm * 0.15
    def post(img): birds(img, r, 7, "#1a2433", (40, 14, 110, 34))
    return done(arr, warm, cool=(0.84, 0.88, 0.96), tint=(0.6, 0.42, 0.24), post=post)

def hot_spring(seed=41):
    """A milky-blue pool steaming in the snow at night, ringed by white rock, moonlight in the steam."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#10181a"), (40, "#17242a"), (66, "#2c434a")])
    stars(arr, r, 30, 50)
    moon = (110, 18)
    halo(arr, *moon, 40, "#9fb6c8", 0.35)
    disc(arr, *moon, 4, "#e8ede9", "#cfdbe2")
    hill = line(rng, 58, ((40, 6), (12, 2)))
    arr[below(hill)] = C("#203239")
    tops = treeline(rng, hill + 4, 18, "conifer", (3, 6))
    arr[below(tops)] = C("#10181a")
    snowy = below(tops) & (noise2(rng, 1.2, 2) > 0.7)
    arr[snowy] = C("#33495f")
    g = YY >= line(rng, 74, ((30, 3),))[None, :]
    n = anoise(rng, 14, 4, 3)
    arr[g] = ramp(np.clip(0.72 + n * 0.18 - (YY - 74) / 160, 0, 1), ["#4b6680", "#6f8ba3", "#9fb6c8", "#cfdbe2"])[g]
    pool = blob(rng, 70, 106, 44, 15, 0.12, 6)
    ringr = (distance_transform_edt(~pool) < 4 + noise2(rng, 2, 2) * 1.5) & ~pool
    shade_mask(arr, rng, ringr, "#a39fa3", "#7a7680", "#3d3b46", light_from=1, bulge=2, ridges=3, scale=2.5)
    arr[pool] = ramp(np.clip(0.75 - np.hypot((XX - 70) / 44, (YY - 106) / 15) * 0.7, 0, 1),
                     ["#17242a", "#203239", "#2c434a", "#3d585e", "#587378"])[pool]
    water(arr, rng, pool, 92, "#2c434a", "#203239", refl=0.3, wob=1, darken=0.9, ripples=0.12, rip_col="#7d9799")
    glitter(arr, r, 106, 96, 116, "#cfdbe2", 1, 4, 0.6, 0.7)
    for x in (44, 62, 80, 98):
        plume(arr, rng, x, 106, 74, 5, 18, "#a9bcbc", 0.45, lean=0.1, wisp=1.0)
    def post(img): specks(img, r, 60, ["#cfdbe2", "#9fb6c8"], drift=1)
    return done(arr, glow(*moon, 200) * 0.1, cool=(0.86, 0.92, 1.0), tint=(0.1, 0.12, 0.15), post=post)

def cloud_forest(seed=42):
    """Steep forest ridges standing out of cloud one behind another, everything green-grey and dripping."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#3d585e"), (50, "#7d9799"), (138, "#587378")])
    clouds(arr, rng, 0, 40, "#a9bcbc", cover=0.1, sx=40, sy=6, alpha=0.4)
    cols = [("#587378", "#7d9799"), ("#3d585e", "#587378"), ("#2a3d31", "#3a5241"), ("#1f2e25", "#2a3d31"), ("#121a15", "#1f2e25")]
    for k, (dk, lt) in enumerate(cols):
        peak_x = [110, 30, 96, 20, 70][k]; peak_y = 30 + k * 16
        base = peak_y + np.abs(xs - peak_x) * (0.55 - k * 0.04) + noise1(rng, W, ((14, 2 + k), (5, 1)))
        top = treeline(rng, base, 3 + k * 2.2, "round", (1, 3))
        m = below(top)
        n = noise2(rng, 1.6 + k * 0.4, 2)
        arr[m] = mix(C(dk), C(lt), np.clip(0.4 + n * 0.4, 0, 1)[..., None])[m]
        if k < 4: fog_layer(arr, peak_y + 2, peak_y + 34, "#9fb6c8", 0.55 - k * 0.05, rng)
    # a mossy bough across the top left, close
    for i in range(3):
        cy = 6 + i * 4; m = blob(rng, 10 + i * 16, cy, 18, 5, 0.5, 2)
        arr[m] = ramp(noise2(rng, 1.4, 2)[m] * 0.4 + 0.45, ["#121a15", "#1f2e25", "#3a5241", "#4c6440"])
    arr[2:5, 0:40] = mix(arr[2:5, 0:40], C("#1f1813"), 0.8)
    def post(img):
        rain(img, r, 90, col="#a9bcbc", slant=6, length=(2, 4))
        d = ImageDraw.Draw(img)
        for x in range(2, 46, 3):                   # moss hanging off the bough
            L = r.randint(3, 12)
            for k in range(L): d.point((x + (k // 5), 8 + k), fill=(58, 82, 65) if k < L - 2 else (76, 100, 64))
    return done(arr, None, cool=(0.86, 0.92, 0.92), post=post)

def volcano(seed=43):
    """A great cone erupting in the night: fire at the crater, lava down its flanks, the ash column lit red from below."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#0b0908"), (40, "#1c1b22"), (90, "#2a1311"), (110, "#3a1614")])
    stars(arr, r, 18, 40, ("#57545e", "#7a7680"))
    # the ash column, billowing up and leaning, its underside lit
    for i in range(16):
        x = 70 + i * 2.2 + math.sin(i) * 3; y = 34 - i * 2.8; rad = 6 + i * 1.6
        bl = blob(rng, x, y, rad, rad * 0.75, 0.35, 3)
        shade = np.clip((YY - (y - rad * 0.4)) / (rad * 1.5), 0, 1)
        col = ramp(np.clip(0.35 + shade * 0.5 - i * 0.03 + noise2(rng, 2, 2) * 0.15, 0, 1), ["#15110e", "#2b2a33", "#3d3b46", "#55211c", "#742f26"])
        arr[bl] = mix(arr[bl], col[bl], 0.92)
    prof, m = mountain(arr, rng, 68, 40, 138, 82, "#2a2019", "#0b0908", light_from=1, mid="#15110e", rough=2.2, soft=True)
    crater = m & (YY < 44) & (np.abs(XX - 68) < 8)
    emit = new_emit()
    t = np.clip((YY - 40) / 98, 0, 1)
    flows = np.zeros((H, W), bool)
    for x0, sw, ph in ((66, -26, 0.5), (70, 24, 1.8), (68, -6, 3.0), (69, 46, 4.1)):
        cx = x0 + sw * t ** 1.1 + np.sin(t * 9 + ph) * (2 + t * 4) + noise2(rng, 4, 2) * 1.5
        fw = 0.6 + t * 2.2 + noise2(rng, 2, 2) * 0.5
        f = m & (np.abs(XX - cx) < fw) & (YY > 42) & (YY < 40 + 98 * (0.55 + 0.4 * (ph % 1.3) / 1.3))
        flows |= f
    heat = np.clip(0.95 - t * 0.6 + noise2(rng, 1.4, 1) * 0.15, 0, 1)
    lava(emit, flows, heat)
    top = blob(rng, 68, 40, 6, 3, 0.3, 2)
    lava(emit, top, np.clip(1 - np.hypot(XX - 68, YY - 40) / 7, 0, 1))
    warm = gaussian_filter(flows.astype(float), 4) * 3 + glow(68, 38, 70) * 1.4 + glow(68, 38, 18) * 1.0
    def post(img):
        specks(img, r, 50, ["#eea24f", "#e3bf7a", "#d9783a", "#f4dca0"], area=(46, 8, 94, 44), drift=1)
        specks(img, r, 70, ["#57545e", "#3d3b46"], area=(0, 0, W, 90), drift=-1)
    return done(arr, warm, cool=(0.74, 0.72, 0.8), tint=(1.1, 0.55, 0.3), emit=emit, post=post)

def sea_cliff(seed=44):
    """A sheer cliff dropping into a gale-whipped sea, spray flying up its face, a pale break on the horizon."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#10181a"), (30, "#203239"), (60, "#3d585e"), (70, "#7d9799")])
    clouds(arr, rng, 0, 64, "#17242a", cover=0.35, sx=26, sy=6, alpha=0.9, lit="#587378", light=(120, 66), lit_a=0.6)
    halo(arr, 120, 68, 40, "#a9bcbc", 0.35, 0.4)
    hz = 70
    sea = YY > hz
    water(arr, rng, sea, hz, "#2c434a", "#10181a", refl=0.3, wob=3, ripples=0.5, rip_col="#7d9799")
    waves(arr, rng, sea, hz, H, "#a9bcbc", "#10181a", density=0.8, sx=10, sy=1.4, a=0.55)
    glitter(arr, r, 120, 71, 90, "#cfdbe2", 1, 5, 0.6, 0.6)
    edge = 52 + noise2(rng, 4, 3) * 3 + np.clip(YY - 100, 0, None) * 0.2 - np.clip(30 - YY, 0, None) * 0.3
    cliff = (XX < edge) & (YY > 8 + noise1(rng, W, ((10, 2),))[None, :] + np.clip(XX - 30, 0, None) * 0.15)
    shade_mask(arr, rng, cliff, "#57545e", "#2b2a33", "#0b0908", light_from=1, streak=7, strata=2, ridges=5, bulge=1.5)
    rim(arr, cliff, "#7d9799", 0.6, side=-1)
    top = cliff & (YY < 18 + noise2(rng, 2, 2) * 2 + np.clip(XX - 30, 0, None) * 0.15)
    arr[top] = ramp(noise2(rng, 1.5, 2)[top] * 0.4 + 0.4, ["#16211b", "#2a3d31", "#3a5241"])
    foot = sea & (XX < edge + 10 + noise2(rng, 2, 2) * 4) & ~cliff
    arr[foot] = mix(arr[foot], C("#a9bcbc"), 0.6)
    plume(arr, rng, 58, 136, 70, 6, 22, "#a9bcbc", 0.55, lean=-0.2, wisp=1.2)
    def post(img):
        wind(img, r, 40, "#a9bcbc", (0, 0, W, 130), (6, 18), 0.4, dy=0.08)
        birds(img, r, 4, "#cfdbe2", (64, 40, 110, 70))
        specks(img, r, 70, ["#cfdbe2", "#a9bcbc"], area=(40, 70, 90, 138), drift=-1)
    return done(arr, glow(120, 68, 80) * 0.2, cool=(0.86, 0.92, 0.96), tint=(0.3, 0.3, 0.3), post=post)

def mud_pots(seed=45):
    """Grey pools of boiling mud in a bare clay basin, bubbles breaking, steam drifting low in the drizzle."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#2b2a33"), (40, "#57545e"), (60, "#7a7680")])
    clouds(arr, rng, 0, 54, "#3d3b46", cover=0.3, sx=36, sy=5, alpha=0.7)
    hill = line(rng, 58, ((40, 5), (12, 1.5)))
    arr[below(hill)] = C("#3d3b46")
    fog_layer(arr, 52, 72, "#7a7680", 0.4, rng)
    hz = line(rng, 66, ((30, 2),))
    g = below(hz)
    land(arr, rng, g, "#7a7680", "#463426", sx=12, sy=3, tex=0.6, dark="#36291f", dark_a=0.5)
    ox = g & (noise2(rng, 4, 3) > 0.8)
    arr[ox] = mix(arr[ox], C("#8a6a48"), 0.4)
    pots = [(34, 84, 18, 5), (96, 78, 14, 3.5), (78, 112, 34, 10), (126, 100, 12, 4)]
    for x, y, rx, ry in pots:
        p_ = blob(rng, x, y, rx, ry, 0.12, 4)
        rimm = (distance_transform_edt(~p_) < 1.5 + ry * 0.2) & ~p_
        arr[rimm] = mix(arr[rimm], C("#a39fa3"), 0.45)
        d = np.hypot((XX - x) / rx, (YY - y) / ry)
        rings = np.sin(d * 14 + noise2(rng, 2, 2)) > 0.6
        col = ramp(np.clip(0.4 + (1 - d) * 0.3 + rings * 0.15, 0, 1), ["#2a2019", "#463426", "#584230", "#7a7680"])
        arr[p_] = col[p_]
        for _ in range(int(rx * ry / 6) + 2):          # bubbles: domes with a lit rim
            bx = x + r.uniform(-0.7, 0.7) * rx; by = y + r.uniform(-0.6, 0.6) * ry; br = r.uniform(0.6, 0.6 + ry * 0.25)
            b = (np.hypot(XX - bx, (YY - by) * 1.4) < br) & p_
            arr[b] = C("#584230"); arr[b & ~np.roll(b, 1, axis=0)] = C("#a39fa3")
        plume(arr, rng, x, y, 26 + ry * 3, rx * 0.4, rx * 1.2, "#a39fa3", 0.4, lean=0.5, wisp=1.0)
    grass_tufts(arr, r, g & (YY > 80), 70, ["#584230", "#6e533a", "#8a6a48"], (1, 4), 0.2)
    def post(img): rain(img, r, 100, col="#a39fa3", slant=5, length=(2, 5))
    return done(arr, None, cool=(0.88, 0.88, 0.9), post=post)

def waterfall(seed=46):
    """A tall fall dropping out of a notch in black wet cliffs into a pool, its spray hanging in the air."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#203239"), (30, "#3d585e"), (50, "#7d9799")])
    clouds(arr, rng, 0, 30, "#a9bcbc", cover=0.0, sx=30, sy=4, alpha=0.5)
    fx = 70
    top = 24 - np.clip(np.abs(xs - fx) - 8, 0, None) ** 1.05 * 0.32 + noise1(rng, W, ((12, 3), (5, 1)))
    top = np.maximum(top, 2)
    cl = below(top)
    shade_mask(arr, rng, cl, "#3d585e", "#1c1b22", "#0b0908", light_from=-1, streak=10, strata=1.5, ridges=0.8, fine=0.5, bulge=1)
    moss = cl & (anoise(rng, 8, 2, 2) > 0.7)
    arr[moss] = mix(arr, ramp(noise2(rng, 1.5, 2) * 0.3 + 0.5, ["#1f2e25", "#2a3d31", "#3a5241"]), 0.7)[moss]
    rim(arr, cl, "#587378", 0.6)
    tree = treeline(rng, top + 1, 6, "conifer", (2, 4))
    arr[below(tree) & ~cl] = C("#121a15")
    t = np.clip((YY - 22) / 84, 0, 1)
    fw = 4 + t * 7 + noise2(rng, 2, 1) * 0.6
    fall = (np.abs(XX - fx - t * 2) < fw) & (YY > 21) & (YY < 106)
    st = anoise(rng, 1.4, 10, 2)
    arr[fall] = ramp(np.clip(0.55 + st * 0.35 + t * 0.1, 0, 1), ["#3d585e", "#7d9799", "#a9bcbc", "#cfdbe2"])[fall]
    arr[fall & (YY < 25)] = C("#cfdbe2")
    pool = YY > 104 + noise1(rng, W, ((14, 1.5),))[None, :]
    water(arr, rng, pool, 104, "#2c434a", "#10181a", refl=0.45, wob=2, ripples=0.4, rip_col="#7d9799")
    foam_ = pool & (np.hypot((XX - fx) / 22, (YY - 106) / 5) < 1 + noise2(rng, 2, 2) * 0.3)
    arr[foam_] = mix(arr[foam_], C("#cfdbe2"), 0.65)
    fog_layer(arr, 80, 122, "#a9bcbc", 0.5, rng)
    for x, y in ((30, 110), (50, 114), (104, 112), (124, 108), (12, 106)):
        broadleaf(arr, rng, x, y, 10, 4, "#121a15", "#2a3d31", "#4c6440", light_from=-1, rough=0.6)
    def post(img): specks(img, r, 60, ["#cfdbe2", "#a9bcbc"], area=(40, 80, 104, 120))
    return done(arr, None, cool=(0.86, 0.92, 0.94), post=post)

def cinder_cone(seed=47):
    """A small black cone squatting on an ash plain at nightfall, its crater faintly alight, ash sifting down."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (34, "#3a3048"), (62, "#574660"), (74, "#7e5f6c")])
    stars(arr, r, 22, 40, ("#7a7680", "#a39fa3"))
    clouds(arr, rng, 30, 72, "#3a3048", cover=-0.1, sx=40, sy=3, alpha=0.5)
    dx = np.abs(xs - 76)
    prof = 52 + np.clip(dx - 11, 0, None) ** 1.25 * 0.5 + noise1(rng, W, ((10, 1.2), (4, 0.4)))
    prof = np.minimum(prof, 82)
    prof[np.abs(xs - 76) < 9] += np.cos((xs[np.abs(xs - 76) < 9] - 76) / 9 * math.pi / 2) * 1.5
    cone = below(prof) & (YY < 84)
    shade_mask(arr, rng, cone, "#3d3b46", "#1c1b22", "#0b0908", light_from=-1, streak=6, ridges=1.5, fine=0.8, bulge=2)
    rim(arr, cone, "#574660", 0.6)
    emit = new_emit()
    cr = blob(rng, 76, 53, 7, 1.4, 0.2, 2)
    lava(emit, cr, np.full((H, W), 0.3))
    hz = line(rng, 80, ((30, 2), (8, 0.6)))
    g = below(hz) & ~cone | (YY >= 84)
    n = anoise(rng, 20, 2, 3)
    rip = np.sin(YY * 1.4 + n * 4 + XX * 0.02)
    arr[g] = ramp(np.clip(0.45 + rip * 0.12 + n * 0.15 - (YY - 80) / 160, 0, 1), ["#15110e", "#1c1b22", "#2b2a33", "#3d3b46"])[g]
    plume(arr, rng, 78, 52, 44, 3, 14, "#57545e", 0.45, lean=0.35)
    warm = glow(76, 52, 30) * 0.9 + glow(76, 52, 8) * 0.6
    def post(img): specks(img, r, 120, ["#57545e", "#7a7680", "#3d3b46"], drift=-1)
    return done(arr, warm, cool=(0.82, 0.82, 0.92), tint=(1.0, 0.5, 0.3), emit=emit, post=post)

def canyon(seed=48):
    """From the rim of a great canyon: tier on tier of banded buttes going back into the haze, the river far down."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (30, "#4b6680"), (46, "#a8807a"), (52, "#c99f68")])
    sun = (14, 50)
    halo(arr, *sun, 50, "#e3bf7a", 0.35, 0.6)
    clouds(arr, rng, 4, 38, "#6f8ba3", cover=-0.1, sx=36, sy=3, alpha=0.5, lit="#e3bf7a", light=sun)
    layers = [(48, ["#574660", "#7e5f6c", "#a8807a"], 5, 0.5), (62, ["#584230", "#8a6a48", "#a8845a"], 8, 0.35),
              (80, ["#36291f", "#6e533a", "#a8845a"], 11, 0.2), (100, ["#2a2019", "#584230", "#8a6a48"], 14, 0.1)]
    for k, (base, cols, amp, haze) in enumerate(layers):
        raw = line(rng, base, ((22, amp), (8, amp * 0.4)))
        step = 3 + k * 1.5
        prof = gaussian_filter(np.round(raw / step) * step, 0.8) + noise1(rng, W, ((5, 0.5),))
        m = below(prof)
        d = YY - prof[None, :]
        bands = np.sin(d * (1.0 - k * 0.12) + anoise(rng, 24, 2, 2) * 0.8)
        gul = anoise(rng, 2.5, 10, 2)
        face = np.clip(0.6 - d / (14 + k * 6) + bands * 0.12 + gul * 0.12 - (XX - sun[0]) / 600, 0, 1)
        arr[m] = ramp(face, cols)[m]
        rim(arr, m, "#e3bf7a", 0.55 - k * 0.1)
        fog_layer(arr, base - 4, base + 16, "#a8807a", haze, rng)
        if k == 2:
            riv = (np.abs(XX - 84 - np.sin(YY * 0.4) * 4) < 0.8) & (YY > 74) & (YY < 80) & ~m
            arr[riv] = C("#6f8ba3")
    rimg = below(line(rng, 120, ((24, 4), (8, 1.5))) - xs * 0.1)
    land(arr, rng, rimg, "#36291f", "#15110e", sx=8, sy=3, tex=0.6)
    rim(arr, rimg, "#a8845a", 0.5)
    grass_tufts(arr, r, rimg, 60, ["#3a5241", "#584230"], (1, 3), 0.2)
    conifer(arr, r, 126, 128, 24, "#121a15", lit="#2a3d31", light_from=-1)
    warm = glow(*sun, 170, 0.6) * 0.5
    def post(img): birds(img, r, 2, "#2a2019", (60, 30, 100, 44))
    return done(arr, warm, cool=(0.84, 0.86, 0.94), tint=(0.6, 0.42, 0.24), post=post)

def savanna(seed=49):
    """Gold grass to the edge of the world, one flat-topped tree, the sun going down under a tower of cloud."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (30, "#574660"), (64, "#a8807a"), (80, "#c99f68")])
    sun = (40, 80)
    halo(arr, *sun, 60, "#e3bf7a", 0.5, 0.6)
    clouds(arr, rng, 6, 60, "#574660", cover=-0.15, sx=20, sy=12, alpha=0.75, lit="#e3bf7a", light=sun, lit_a=0.8,
           under="#3a3048", under_a=0.4)
    disc(arr, *sun, 6, "#f4dca0")
    hz = line(rng, 84, ((40, 1.2),))
    arr[below(hz - 2)] = C("#6e533a")
    g = below(hz)
    n = anoise(rng, 18, 2, 3)
    arr[g] = ramp(np.clip(0.55 + n * 0.25 - (YY - 84) / 80, 0, 1), ["#2a2019", "#584230", "#8a6a48", "#a8845a", "#c99f68"])[g]
    fog_layer(arr, 76, 96, "#c99f68", 0.4, rng)
    for x, s in ((14, 0.4), (124, 0.5), (92, 0.3)):
        y = 86
        arr[int(y - 10 * s):y, x] = C("#2a2019")
        broadleaf(arr, rng, x, y - 11 * s, 9 * s, 1.8 * s + 0.6, "#36291f", "#463426", "#584230", rough=0.3)
    tx, ty = 102, 108
    for k in range(-1, 2):
        arr[ty - 30:ty, tx + k] = C("#15110e")
    for d in (-1, 1):
        for k in range(14):
            px, py = tx + d * k, ty - 28 - int(k * 0.6)
            arr[py:py + 2, px] = C("#15110e")
    canopy = blob(rng, tx, ty - 38, 26, 4.5, 0.3, 2.5) & (YY < ty - 34 + noise2(rng, 2, 2) * 1.5)
    arr[canopy] = ramp(noise2(rng, 1.5, 2)[canopy] * 0.3 + 0.3, ["#15110e", "#1f2e25", "#2a3d31"])
    rim(arr, canopy, "#c99f68", 0.5)
    grass_tufts(arr, r, g & (YY > 100), 260, ["#a8845a", "#c99f68", "#6e533a", "#8a6a48"], (2, 5), 0.25)
    warm = glow(*sun, 170, 0.6) * 0.6
    def post(img):
        birds(img, r, 4, "#2a2019", (60, 40, 120, 64))
        specks(img, r, 30, ["#e3bf7a", "#c99f68"], area=(0, 70, W, 110), drift=1)
    return done(arr, warm, cool=(0.82, 0.8, 0.86), tint=(0.6, 0.42, 0.22), post=post)

def spring(seed=50):
    """A clear spring welling up among mossy stones in a hollow, birch trunks, morning mist, first sun."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#2c434a"), (40, "#587378"), (70, "#a9bcbc")])
    sun = (118, 40)
    halo(arr, *sun, 60, "#e3bf7a", 0.35)
    for k, (cnt, col, wmin, wmax) in enumerate(((10, "#587378", 1, 2), (7, "#7a7680", 2, 3), (4, "#a39fa3", 3, 4))):
        for _ in range(cnt):
            x = r.randint(-2, W); w = r.randint(wmin, wmax)
            if k == 2 and 30 < x < 110: continue
            arr[:100 + k * 6, max(0, x):x + w] = C(col)
            for _ in range(w * 4):
                y = r.randint(0, 100); arr[y, max(0, x):x + w] = C("#2b2a33")
        fog_layer(arr, 20, 100, "#a9bcbc", 0.35, rng)
    can = noise2(rng, 8, 3) * 0.8 + (1 - YY / 26) * 1.6
    leaves = (can > 0.5) & (YY < 34)
    arr[leaves] = ramp(noise2(rng, 2, 2)[leaves] * 0.3 + 0.5, ["#1f2e25", "#3a5241", "#4c6440", "#66804f"])
    g = YY > 84 + noise1(rng, W, ((30, 3),))[None, :]
    land(arr, rng, g, "#3a5241", "#1f2e25", sx=8, sy=3, tex=0.5)
    pool = blob(rng, 70, 110, 36, 12, 0.15, 5)
    stones = (distance_transform_edt(~pool) < 6 + noise2(rng, 2, 2) * 2.5) & ~pool
    shade_mask(arr, rng, stones, "#7a7680", "#57545e", "#1c1b22", light_from=1, bulge=2.5, ridges=3, scale=2.5)
    moss = stones & (noise2(rng, 1.5, 2) > 0.2)
    arr[moss] = mix(arr, C("#4c6440"), 0.6)[moss]
    d = np.hypot((XX - 70) / 36, (YY - 110) / 12)
    arr[pool] = ramp(np.clip(0.75 - d * 0.6 + noise2(rng, 1.5, 2) * 0.1, 0, 1), ["#203239", "#2c434a", "#3d585e", "#587378"])[pool]
    pebbles = pool & (noise2(rng, 1, 1) > 1.0) & (d < 0.8)
    arr[pebbles] = mix(arr[pebbles], C("#7d9799"), 0.5)
    rings = pool & (np.abs(np.sin(np.hypot(XX - 72, (YY - 110) * 2.5) * 0.7)) < 0.12) & (d < 0.6)
    arr[rings] = mix(arr[rings], C("#a9bcbc"), 0.5)
    for _ in range(14):
        y, x = r.randint(92, 136), r.randint(0, W - 1)
        if not pool[y, x] and not stones[y, x]: arr[y, x] = C(r.choice(["#a8807a", "#e8ede9", "#c99f68"]))
    warm = glow(*sun, 140) * 0.45
    def post(img): grass_tufts(arr, r, g, 1, ["#3a5241"]); specks(img, r, 10, ["#f4dca0"], area=(10, 40, 130, 100))
    return done(arr, warm, cool=(0.84, 0.9, 0.92), tint=(0.6, 0.48, 0.24), post=post)

def mountain_range(seed=51):
    """Range after range going back into the dawn, valley fog lying between them, the farthest still snowy."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (24, "#33495f"), (46, "#7e5f6c"), (56, "#a8807a")])
    halo(arr, 90, 56, 50, "#e3bf7a", 0.3, 0.5)
    for px, py, hw, sk in ((14, 40, 22, 0.2), (46, 26, 30, -0.1), (78, 38, 18, 0.3), (112, 22, 34, 0.1), (140, 36, 20, -0.2)):
        mountain(arr, rng, px, py, 62, hw, "#9fb6c8", "#587378", light_from=1, mid="#7d9799", rough=1.8, soft=True,
                 snow=("#cfdbe2", "#7d9799"), snow_depth=4, skew=sk)
    fog_layer(arr, 44, 70, "#a8807a", 0.5, rng)
    layers = [(56, "#4b6680", "#33495f", 7), (70, "#33495f", "#243447", 9), (86, "#243447", "#1a2433", 11), (104, "#1a2433", "#10181a", 14)]
    for k, (base, lit, sh, amp) in enumerate(layers):
        prof = line(rng, base, ((26, amp), (10, amp * 0.4), (4, amp * 0.12)))
        m = below(prof)
        shade_mask(arr, rng, m, lit, sh, sh, light_from=1, bulge=1.0, ridges=3, scale=8, fine=0.6, tex=3)
        rim(arr, m, "#a8807a", 0.35 - k * 0.07)
        if k < 3: fog_layer(arr, base + 2, base + 22, "#7e5f6c" if k == 0 else "#4b6680", 0.45, rng)
    warm = glow(90, 56, 120, 0.5) * 0.4
    def post(img): birds(img, r, 3, "#10181a", (20, 20, 60, 36))
    return done(arr, warm, cool=(0.86, 0.9, 0.98), tint=(0.6, 0.42, 0.24), post=post)

def fumarole(seed=52):
    """A grey slope crusted yellow round its vents, breathing steam into a thick pale air."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#3d3b46"), (50, "#7a7680"), (80, "#a39fa3")])
    clouds(arr, rng, 0, 60, "#a39fa3", cover=0.0, sx=30, sy=6, alpha=0.5)
    slope = 40 + xs * 0.3 + noise1(rng, W, ((24, 5), (8, 1.5)))
    sm = below(slope)
    land(arr, rng, sm, "#57545e", "#2b2a33", sx=10, sy=4, tex=0.6, dark="#1c1b22", dark_a=0.4)
    shade_mask(arr, rng, sm & (noise2(rng, 4, 2) > 0.6), "#7a7680", "#3d3b46", "#1c1b22", light_from=-1, bulge=1, ridges=2, scale=3)
    emit = new_emit()
    vents = [(24, 52, 30, 4), (52, 64, 36, 5), (78, 74, 46, 6), (104, 90, 50, 7), (40, 100, 34, 6), (122, 110, 60, 9), (82, 122, 40, 8)]
    for x, y, h, w in vents:
        d = np.hypot((XX - x) / (w * 1.6), (YY - y) / (w * 0.7)) + noise2(rng, 1.2, 2) * 0.35
        crust = sm & (d < 1) & (noise2(rng, 1, 1) > -0.6)
        arr[crust] = mix(arr, ramp(1 - d, ["#7a7680", "#8a6a48", "#a8845a", "#c99f68"]), 0.5)[crust]
        hole = blob(rng, x, y, w * 0.4, 1.2, 0.3, 1.5)
        arr[hole] = C("#15110e")
    lava(emit, blob(rng, 104, 90, 1.6, 0.6, 0.1, 1), np.full((H, W), 0.4))
    for x, y, h, w in vents:
        plume(arr, rng, x, y, h * 1.4, 1.5, w * 2.2, "#e8ede9", 0.8, lean=-0.25, wisp=0.8)
    fog_layer(arr, 0, 90, "#a39fa3", 0.25, rng)
    warm = glow(104, 90, 14) * 0.6 + 0.12
    return done(arr, warm, cool=(0.9, 0.9, 0.88), tint=(0.5, 0.42, 0.25), emit=emit)

def sky_isle(seed=53):
    """An island of rock and grass hanging in the air over a sea of cloud, its stream falling off the edge into mist."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#10181a"), (30, "#243447"), (70, "#4b6680"), (90, "#7e5f6c")])
    stars(arr, r, 30, 50)
    moon = (30, 26)
    halo(arr, *moon, 34, "#9fb6c8", 0.3)
    disc(arr, *moon, 3.5, "#e8ede9", "#cfdbe2")
    cl = noise2(rng, 10, 3)
    top = 100 + cl * 5
    sea = YY > top
    arr[sea] = ramp(np.clip(0.6 + noise2(rng, 4, 2) * 0.2 - (YY - top) / 50, 0, 1), ["#243447", "#33495f", "#6f8ba3", "#9fb6c8"])[sea]
    rim(arr, sea, "#cfdbe2", 0.4)
    cx, ty = 84, 50
    topl = ty + np.abs(xs - cx) ** 2 * 0.004 + noise1(rng, W, ((8, 1.2), (3, 0.4)))
    half = 34
    under = ty + 4 + (half - np.abs(xs - cx)).clip(0) ** 0.9 * 1.3 + noise1(rng, W, ((5, 3), (2, 1.2)))
    isle = (YY >= topl[None, :]) & (YY <= under[None, :]) & (np.abs(XX - cx) < half + noise2(rng, 2, 2))
    shade_mask(arr, rng, isle, "#6e533a", "#36291f", "#15110e", light_from=-1, streak=6, strata=1.5, ridges=1.5, fine=0.6, bulge=1.5)
    turf = isle & (YY < topl[None, :] + 3 + noise2(rng, 2, 2))
    arr[turf] = ramp(noise2(rng, 1.4, 2)[turf] * 0.3 + 0.5, ["#1f2e25", "#3a5241", "#4c6440"])
    rim(arr, turf, "#86995f", 0.4)
    for _ in range(18):                             # roots dangling from the underside
        x = r.uniform(cx - half * 0.8, cx + half * 0.8); y = under[int(x)]
        for k in range(r.randint(3, 10)):
            py, px = int(y + k), int(x + math.sin(k * 0.6) * 0.8)
            if 0 <= py < H: arr[py, px] = C("#2a2019")
    for x, h in ((76, 16), (82, 22), (96, 13)):
        conifer(arr, r, x, topl[x] + 1, h, "#10181a", w=h * 0.28, lit="#2a3d31", light_from=-1)
    fx = 106
    fall = (np.abs(XX - fx - (YY - 50) * 0.05) < 1.6 + (YY - 50) * 0.03) & (YY > topl[fx] + 1) & (YY < 104)
    fa = np.clip(1 - (YY - 60) / 44, 0.15, 1)
    arr[fall] = mix(arr[fall], C("#cfdbe2"), (0.85 * fa[fall])[..., None])
    plume(arr, rng, fx + 2, 110, 20, 8, 16, "#9fb6c8", 0.5, wisp=1.0)
    for x, y, s in ((24, 74, 6), (130, 86, 4)):     # two far islets
        m = blob(rng, x, y, s * 1.6, s * 0.5, 0.25, 2) | ((np.abs(XX - x) < s * (1 - (YY - y) / (s * 1.6))) & (YY > y) & (YY < y + s * 1.6))
        arr[m] = C("#243447")
    clouds(arr, rng, 60, 96, "#6f8ba3", cover=-0.25, sx=36, sy=3, alpha=0.4)
    def post(img): birds(img, r, 3, "#10181a", (40, 40, 70, 56))
    return done(arr, glow(*moon, 150) * 0.1, cool=(0.86, 0.92, 1.0), tint=(0.1, 0.1, 0.15), post=post)

def tidal_flat(seed=54):
    """Miles of wet sand at low tide holding the dawn sky like a mirror, ripple marks, a line of far surf."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#33495f"), (30, "#6f8ba3"), (48, "#a8807a"), (56, "#c99f68")])
    sun = (100, 56)
    halo(arr, *sun, 40, "#f4dca0", 0.5, 0.5)
    clouds(arr, rng, 4, 48, "#7e5f6c", cover=-0.1, sx=40, sy=2.5, alpha=0.6, lit="#e3bf7a", light=sun, lit_a=0.8)
    hz = 57
    arr[(YY >= hz - 1) & (YY < hz + 1)] = C("#6f8ba3")
    g = YY >= hz
    n = anoise(rng, 12, 1.4, 3)
    rip = np.sin(YY * (0.6 + (YY - hz) * 0.04) + n * 3)
    sand = ramp(np.clip(0.5 + rip * 0.12 + n * 0.12, 0, 1), ["#36291f", "#584230", "#6e533a", "#8a6a48"])
    arr[g] = sand[g]
    sheet = g & (anoise(rng, 30, 3, 3) > -0.1 + (YY - hz) * 0.004)
    water(arr, rng, sheet, hz, "#a8807a", "#6f8ba3", refl=0.85, wob=0.6, darken=0.95, ripples=0.05)
    glitter(arr, r, 100, hz + 1, 100, "#f4dca0", 1, 6, 0.5, 0.7)
    surf = (np.abs(YY - hz - 2) < 0.8) & (noise2(rng, 2, 1) > 0)
    arr[surf] = C("#cfdbe2")
    for _ in range(9):                              # waders
        x, y = r.randint(20, 130), r.randint(hz + 6, hz + 30)
        s = 1 + (y - hz) // 12
        arr[y - s - 1:y, x] = C("#15110e"); arr[y - s - 2, x:x + 2] = C("#15110e")
    warm = glow(*sun, 160, 0.5) * 0.55
    def post(img): birds(img, r, 6, "#243447", (20, 16, 90, 40))
    return done(arr, warm, cool=(0.86, 0.88, 0.96), tint=(0.6, 0.42, 0.22), post=post)

def old_growth(seed=55):
    """Trees older than any story, trunks like walls, roots like ribs, light falling in long shafts through the haze."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1f2e25"), (60, "#3a5241"), (110, "#2a3d31"), (138, "#16211b")])
    for k, (cnt, col, wmin, wmax) in enumerate(((9, "#3a5241", 4, 7), (6, "#2a3d31", 7, 12))):
        for _ in range(cnt):
            x = r.randint(-4, W); w = r.randint(wmin, wmax)
            arr[:110, max(0, x):x + w] = C(col)
        fog_layer(arr, 20, 110, "#587378", 0.3, rng)
    # light shafts from the upper left
    sh = np.zeros((H, W))
    for x0 in (30, 52, 66, 90):
        u = (XX - x0) - (YY) * 0.45
        sh += np.exp(-(u / 3.5) ** 2) * np.clip(1 - YY / 130, 0, 1)
    arr[:] = mix(arr, C("#86995f"), (np.clip(sh, 0, 1) * 0.3)[..., None])
    g = YY > 104 + noise1(rng, W, ((20, 3),))[None, :]
    land(arr, rng, g, "#2a3d31", "#16211b", sx=6, sy=3, tex=0.6)
    for x, w in ((6, 30), (108, 40)):               # two giants, close, with buttress roots
        trunk = (XX > x + noise2(rng, 3, 2) * 1.5) & (XX < x + w + noise2(rng, 3, 2) * 1.5)
        flare = (YY > 96) & (np.abs(XX - x - w / 2) < w / 2 + (YY - 96) ** 1.5 * 0.25)
        tm = (trunk | flare) & (YY < 130)
        shade_mask(arr, rng, tm, "#584230", "#2a2019", "#0b0908", light_from=-1, streak=10, ridges=1, fine=0.5, bulge=2)
        mos = tm & (anoise(rng, 3, 8, 2) > 0.5)
        arr[mos] = mix(arr, C("#3a5241"), 0.7)[mos]
        rim(arr, tm, "#86995f", 0.4, side=1)
    for x in (40, 62, 86):
        broadleaf(arr, rng, x, 118 + r.uniform(-2, 4), 10, 5, "#121a15", "#2a3d31", "#4c6440", light_from=-1, rough=0.6)
    can = noise2(rng, 10, 3) * 0.8 + (1 - YY / 22) * 1.6
    leaves = (can > 0.5) & (YY < 30)
    arr[leaves] = ramp(noise2(rng, 2, 2)[leaves] * 0.3 + 0.3, ["#121a15", "#1f2e25", "#2a3d31"])
    warm = np.clip(sh, 0, 1) * 0.45
    def post(img): specks(img, r, 30, ["#86995f", "#c99f68"], area=(20, 30, 110, 100))
    return done(arr, warm, cool=(0.8, 0.86, 0.84), tint=(0.6, 0.55, 0.25), post=post)

def obsidian(seed=56):
    """A flow-front of black volcanic glass, its smooth curved faces holding the moon like dark mirrors."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#0b0908"), (40, "#1c1b22"), (70, "#3a3048")])
    stars(arr, r, 50, 66, ("#a39fa3", "#7a7680", "#cfdbe2"))
    moon = (40, 22)
    halo(arr, *moon, 40, "#a39fa3", 0.3)
    disc(arr, *moon, 5, "#e8ede9", "#cfdbe2")
    far = line(rng, 72, ((30, 4), (10, 1.5)))
    arr[below(far)] = C("#1c1b22")
    fog_layer(arr, 64, 82, "#3a3048", 0.4, rng)
    hz = line(rng, 80, ((40, 3), (12, 1)))
    g = below(hz)
    land(arr, rng, g, "#1c1b22", "#0b0908", sx=10, sy=3, tex=0.5)
    blocks = [(118, 84, 16, 9), (78, 90, 22, 12), (22, 96, 18, 10), (132, 112, 24, 16), (58, 124, 40, 20), (6, 128, 18, 12)]
    for x, y, rx, ry in sorted(blocks, key=lambda b: b[1]):
        m = blob(rng, x, y - ry * 0.6, rx, ry, 0.12, 6) & (YY < y + 1)
        cut = (YY - (y - ry * 1.6)) < (XX - x) * r.uniform(-0.5, 0.5)
        m &= ~(cut & (YY < y - ry * 1.1))
        dist = distance_transform_edt(m)
        h = np.sqrt(np.clip(dist, 0, 20)); gy, gx = np.gradient(gaussian_filter(h, 1.2))
        ln = np.array([moon[0] - x, moon[1] - y, 60.0]); ln = ln / np.linalg.norm(ln)
        nx, ny, nz = -gx, -gy, np.ones_like(gx) * 0.5
        nn = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
        dot = (nx * ln[0] + ny * ln[1] + nz * ln[2]) / nn
        spec = np.clip((dot - 0.9) * 12, 0, 1)
        body = ramp(np.clip(0.1 + np.clip(-gy, 0, 1) * 0.5 + noise2(rng, 6, 2) * 0.05, 0, 1), ["#0b0908", "#15110e", "#1c1b22", "#3a3048"])
        col = mix(body, C("#a39fa3"), (spec * 0.9)[..., None])
        arr[m] = col[m]
        rim(arr, m, "#57545e", 0.7)
        sh = blob(rng, x + rx * 0.4, y + 1, rx * 1.2, 2, 0.2, 2) & ~m
        arr[sh] = C("#0b0908")
    def post(img):
        a = np.asarray(img); d = ImageDraw.Draw(img)
        for _ in range(30):
            x, y = r.randint(0, W - 1), r.randint(84, H - 1)
            if a[y, x].mean() > 70: d.point((x, y), fill=(232, 237, 233))
    return done(arr, glow(*moon, 160) * 0.1, cool=(0.86, 0.88, 1.0), tint=(0.12, 0.12, 0.16), post=post)

def hidden_valley(seed=57):
    """Through a cleft in dark rock: a green valley in morning sun that you would never know was there."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#4b6680"), (40, "#9fb6c8"), (60, "#cfdbe2")])
    halo(arr, 80, 40, 50, "#f4dca0", 0.35)
    clouds(arr, rng, 4, 40, "#cfdbe2", cover=-0.2, sx=24, sy=6, alpha=0.6, lit="#f4dca0", light=(80, 30))
    mountain(arr, rng, 40, 44, 74, 40, "#9fb6c8", "#6f8ba3", light_from=1, mid="#7d9799", rough=1, soft=True)
    mountain(arr, rng, 104, 38, 74, 40, "#7d9799", "#587378", light_from=1, mid="#6f8ba3", rough=1, soft=True)
    fog_layer(arr, 56, 80, "#cfdbe2", 0.45, rng)
    vf = below(line(rng, 70, ((30, 2),)))
    n = anoise(rng, 14, 4, 3)
    arr[vf] = ramp(np.clip(0.55 + n * 0.2 + (YY - 70) / 120, 0, 1), ["#3a5241", "#4c6440", "#66804f", "#86995f"])[vf]
    t = np.clip((YY - 70) / 60, 0, 1)
    rc = 72 + np.sin(YY * 0.18) * (6 + t * 12)
    riv = vf & (np.abs(XX - rc) < 0.5 + t * 2.5)
    arr[riv] = mix(C("#9fb6c8"), C("#cfdbe2"), (noise2(rng, 1.5, 1) > 0.5)[..., None] * 0.6)[riv]
    for _ in range(26):
        y = r.uniform(72, 116); x = r.uniform(30, 116); s = 1 + (y - 70) / 50 * 3
        broadleaf(arr, rng, x, y, s * 1.2, s, "#1f2e25", "#3a5241", "#66804f", light_from=1, rough=0.3)
    fog_layer(arr, 66, 90, "#cfdbe2", 0.25, rng)
    for side in (-1, 1):                            # the cleft: two dark walls close in front
        edge = 72 + side * (26 + noise2(rng, 5, 3) * 5 + np.clip(60 - YY, 0, None) * 0.35 + np.clip(YY - 110, 0, None) * 0.6)
        wall = (XX - edge) * side > 0
        shade_mask(arr, rng, wall, "#36291f", "#1f1813", "#0b0908", light_from=-side, streak=8, ridges=2, fine=0.6, bulge=1.2)
        rim(arr, wall, "#c99f68", 0.5, side=side)
        fern = wall & (anoise(rng, 3, 2, 2) > 0.9)
        arr[fern] = mix(arr, C("#2a3d31"), 0.8)[fern]
    floor = YY > 124 + noise1(rng, W, ((10, 2),))[None, :]
    arr[floor] = C("#15110e")
    warm = glow(80, 70, 70, 0.8) * 0.55
    def post(img): birds(img, r, 2, "#3a5241", (60, 50, 90, 64))
    return done(arr, warm, cool=(0.78, 0.84, 0.86), tint=(0.6, 0.5, 0.26), post=post)

def deep_lake(seed=58):
    """A black mountain lake so still the stars are doubled in it; the Milky Way over the col."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#10181a"), (40, "#17242a"), (66, "#203239")])
    band = np.exp(-(((XX - 72) * 0.6 + (YY - 30) * 1.0) / 14) ** 2)
    milky = band * np.clip(0.6 + noise2(rng, 4, 3) * 0.6, 0, 1.2)
    arr[:] = mix(arr, C("#587378"), (milky * 0.35)[..., None])
    stars(arr, r, 90, 62)
    stars(arr, r, 60, 62, ("#a9bcbc", "#cfdbe2"), xr=(40, 110))
    mountain(arr, rng, 30, 36, 72, 40, "#2c434a", "#10181a", light_from=1, mid="#17242a", rough=2.4, soft=True,
             snow=("#3d585e", "#203239"), snow_depth=3)
    mountain(arr, rng, 118, 30, 72, 44, "#2c434a", "#10181a", light_from=1, mid="#17242a", rough=2.4, soft=True,
             snow=("#3d585e", "#203239"), snow_depth=3)
    tl = treeline(rng, line(rng, 70, ((30, 1),)), 6, "conifer", (2, 3))
    arr[below(tl) & (YY <= 72)] = C("#0b0908")
    lake = YY > 72
    water(arr, rng, lake, 72, "#10181a", "#0b0908", refl=0.9, wob=0.4, darken=0.85, ripples=0.04, fade=0.2)
    shore = (YY > 128 + noise1(rng, W, ((14, 2), (5, 1)))[None, :])
    land(arr, rng, shore, "#17242a", "#0b0908", sx=6, sy=2, tex=0.6)
    for x in (10, 18, 132):
        pass
    def post(img):
        d = ImageDraw.Draw(img); c = (169, 188, 188)
        for k in range(4): d.point((96 + k * 3, 90 + k), fill=(61, 88, 94))
    return done(arr, None, cool=(0.9, 0.94, 1.0), post=post)

def plateau(seed=59):
    """A table mountain standing alone above the forest, sheer grey walls on wooded slopes, cloud caught at its waist."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (40, "#4b6680"), (78, "#9fb6c8")])
    sun = (130, 30)
    clouds(arr, rng, 6, 50, "#6f8ba3", cover=0.0, sx=26, sy=6, alpha=0.6, lit="#cfdbe2", light=sun)
    top = 34 + noise1(rng, W, ((18, 2.4), (6, 1.0), (3, 0.4))) + np.abs(xs - 64) ** 3 * 0.00002
    hw = 34 + noise2(rng, 6, 2) * 4 + np.clip(YY - 34, 0, None) * 0.32 + anoise(rng, 2, 6, 2) * 1.5
    pl = (np.abs(XX - 64) < hw) & below(top) & (YY < 96)
    shade_mask(arr, rng, pl, "#7a7680", "#3d3b46", "#1c1b22", light_from=1, streak=12, strata=1.5, ridges=1.5, fine=0.5, bulge=1.5)
    cap = pl & (YY < top[None, :] + 2.5 + noise2(rng, 2, 2))
    arr[cap] = ramp(noise2(rng, 1.4, 2)[cap] * 0.3 + 0.5, ["#1f2e25", "#3a5241", "#4c6440"])
    rim(arr, pl, "#cfdbe2", 0.4, side=-1)
    fall = (np.abs(XX - 90 - (YY - 38) * 0.04) < 0.7) & pl & (YY > 38) & (YY < 70)
    arr[fall] = mix(arr[fall], C("#cfdbe2"), 0.7)
    talus = below(64 + np.abs(xs - 64) * 0.5 + noise1(rng, W, ((14, 4), (5, 1.5)))) & ~(pl & (YY < 70))
    shade_mask(arr, rng, talus, "#3a5241", "#1f2e25", "#121a15", light_from=1, bulge=1.5, ridges=4, scale=3)
    clouds(arr, rng, 60, 88, "#cfdbe2", cover=-0.1, sx=22, sy=4, alpha=0.6, lit="#e8ede9", light=sun)
    fog_layer(arr, 84, 112, "#9fb6c8", 0.45, rng)
    g = below(line(rng, 100, ((30, 2),)))
    land(arr, rng, g, "#2a3d31", "#121a15", sx=16, sy=3, tex=0.5)
    for _ in range(50):
        y = r.uniform(100, 138); x = r.uniform(0, W); s = 0.8 + (y - 100) / 40 * 3.5
        broadleaf(arr, rng, x, y, s * 1.3, s, "#121a15", "#1f2e25", "#3a5241", light_from=1, rough=0.3)
    warm = glow(*sun, 130) * 0.25
    def post(img): birds(img, r, 3, "#1a2433", (100, 60, 130, 76))
    return done(arr, warm, cool=(0.86, 0.9, 0.96), tint=(0.4, 0.38, 0.28), post=post)

def lava_lake(seed=60):
    """Looking down into a pit crater at a lake of lava, black crust plates drifting on it, fire showing at the seams."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#15110e"), (30, "#2a1311"), (50, "#3a1614")])
    clouds(arr, rng, 0, 50, "#2b2a33", cover=0.25, sx=24, sy=6, alpha=0.8, under="#742f26", under_a=0.6)
    far_rim = line(rng, 40, ((24, 3), (8, 1)))
    lake = blob(rng, 72, 86, 62, 22, 0.08, 8)
    wall = below(far_rim) & ~lake
    shade_mask(arr, rng, wall, "#463426", "#1f1813", "#0b0908", light_from=1, streak=8, strata=2, ridges=1.5, fine=0.5, bulge=0.8)
    lower = wall & (YY > 58)
    arr[lower] = mix(arr[lower], C("#55211c"), np.clip((YY[lower] - 58) / 30, 0, 1)[..., None] * 0.5)
    emit = new_emit()
    cells = rng.uniform([0, 62], [W, 112], (26, 2))
    wx = XX + gaussian_filter(rng.normal(size=(H, W)), 4) * 30; wy = YY + gaussian_filter(rng.normal(size=(H, W)), 4) * 10
    d = np.sqrt((wx[..., None] - cells[:, 0]) ** 2 + ((wy[..., None] - cells[:, 1]) * 2.6) ** 2)
    ds = np.sort(d, -1); gap = ds[..., 1] - ds[..., 0]
    seam = lake & (gap < 1.2 + (YY - 64) * 0.06 + noise2(rng, 1.5, 2) * 0.5)
    crust = lake & ~seam
    arr[crust] = ramp(np.clip(0.4 + noise2(rng, 1.5, 2) * 0.3, 0, 1), ["#0b0908", "#15110e", "#2a2019", "#36291f"])[crust]
    heat = np.clip(0.55 + (1.2 - gap) * 0.3 + noise2(rng, 1.2, 1) * 0.15, 0, 1)
    lava(emit, seam, heat)
    for x, y in ((40, 92), (98, 80)):              # two fountains spitting up
        f = blob(rng, x, y, 4, 2, 0.3, 1.5)
        lava(emit, f, np.full((H, W), 0.95))
    near = below(line(rng, 112, ((24, 5), (8, 2))) + np.abs(xs - 72) ** 2 * -0.002)
    near &= ~lake | (YY > 108)
    shade_mask(arr, rng, near, "#2a2019", "#15110e", "#0b0908", light_from=-1, bulge=1, ridges=3, fine=0.6)
    rim(arr, near, "#d9783a", 0.7)
    plume(arr, rng, 70, 80, 70, 10, 40, "#57545e", 0.35, lean=0.2, wisp=1.0)
    warm = gaussian_filter(seam.astype(float), 6) * 3.5 + glow(72, 86, 80, 0.5) * 0.8
    def post(img): specks(img, r, 40, ["#eea24f", "#e3bf7a", "#d9783a"], area=(20, 40, 124, 104), drift=1)
    return done(arr, warm, cool=(0.72, 0.7, 0.78), tint=(1.1, 0.55, 0.3), emit=emit, post=post)

def twin_peaks(seed=61):
    """Two peaks of a height, side by side, pink in the last light of a still evening, doubled in a tarn below."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (30, "#33495f"), (58, "#7e5f6c"), (66, "#a8807a")])
    stars(arr, r, 14, 24)
    for px, py, hw, sk in ((46, 16, 30, 0.15), (98, 20, 32, -0.1)):
        mountain(arr, rng, px, py, 72, hw, "#a8807a", "#33495f", light_from=1, mid="#7e5f6c", rough=4.0, soft=True,
                 snow=("#cfdbe2", "#6f8ba3"), snow_depth=8, skew=sk)
    for px, py, hw in ((20, 44, 18), (72, 42, 12), (126, 46, 20)):    # shoulders and the saddle between
        mountain(arr, rng, px, py, 74, hw, "#7e5f6c", "#243447", light_from=1, mid="#574660", rough=2.5, soft=True,
                 snow=("#9fb6c8", "#4b6680"), snow_depth=3)
    fog_layer(arr, 56, 76, "#7e5f6c", 0.4, rng)
    shore = line(rng, 76, ((26, 2), (8, 1)))
    tl = treeline(rng, shore, 8, "conifer", (2, 4))
    arr[below(tl) & (YY <= 78)] = C("#10181a")
    tarn = YY > 78
    water(arr, rng, tarn, 78, "#243447", "#10181a", refl=0.85, wob=0.6, darken=0.85, ripples=0.06)
    near = below(line(rng, 120, ((20, 4), (6, 1.5))) + (xs - 72) ** 2 * 0.003)
    shade_mask(arr, rng, near, "#33495f", "#1a2433", "#10181a", light_from=1, bulge=1.2, ridges=3)
    warm = (YY < 50) * glow(72, 30, 90, 0.8) * 0.5
    return done(arr, warm, cool=(0.86, 0.9, 1.0), tint=(0.6, 0.36, 0.3))

def mirage(seed=62):
    """A flat white pan in the heat: a lake that isn't there, with far hills hanging upside down in it."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#587378"), (40, "#9fb6c8"), (64, "#cfdbe2")])
    sun = (110, 14)
    halo(arr, *sun, 40, "#f4dca0", 0.35)
    disc(arr, *sun, 4, "#fbefcf")
    hz = 62
    for x, w, h in ((24, 18, 9), (62, 10, 5), (110, 26, 12)):
        prof = hz - h + np.abs(xs - x) ** 1.8 / w ** 1.8 * h + noise1(rng, W, ((6, 1),))
        m = below(prof) & (YY <= hz)
        arr[m] = mix(arr[m], C("#6f8ba3"), 0.8)
    src = arr.copy()
    band = (YY > hz) & (YY < hz + 16 + noise1(rng, W, ((20, 4),))[None, :])
    off = np.round(anoise(rng, 16, 1, 2) * 1.5).astype(int)
    sy = np.clip(2 * hz - YY, 0, H - 1).astype(int); sx = np.clip(XX.astype(int) + off, 0, W - 1)
    refl = src[sy, sx]
    arr[band] = mix(refl, C("#cfdbe2"), 0.2)[band]
    g = (YY > hz) & ~band
    n = anoise(rng, 20, 2, 3)
    arr[g] = ramp(np.clip(0.7 + n * 0.12 - (YY - hz) / 180, 0, 1), ["#8a6a48", "#a8845a", "#c99f68", "#cfdbe2"])[g]
    gap = persp_cells(rng, hz, n=30, k=30, depth=5)[0]
    cr = g & (gap < 0.4 + (YY - hz) * 0.01)
    arr[cr] = mix(arr[cr], C("#8a6a48"), 0.5)
    edge = band & ~np.roll(band, -1, axis=0)
    arr[edge] = mix(arr[edge], C("#e8ede9"), 0.5)
    shimmer = (np.abs(YY - hz - 6) < 9) & (np.sin(XX * 0.9 + YY * 2.3) > 0.75)
    arr[shimmer] = mix(arr[shimmer], C("#e8ede9"), 0.3)
    warm = 0.2 + glow(*sun, 100) * 0.2
    return done(arr, warm, cool=(0.82, 0.84, 0.86), tint=(0.4, 0.34, 0.2))

def caldera_lake(seed=63):
    """A drowned volcano: a round blue lake inside a ring of cliffs, a cinder island in the middle, cloud on the rim."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (30, "#4b6680"), (50, "#9fb6c8")])
    sun = (20, 20)
    clouds(arr, rng, 4, 40, "#6f8ba3", cover=0.0, sx=30, sy=5, alpha=0.6, lit="#cfdbe2", light=sun)
    far_rim = 44 + noise1(rng, W, ((18, 3), (6, 1.2))) - np.exp(-((xs - 100) / 16) ** 2) * 8
    fr = below(far_rim)
    shade_mask(arr, rng, fr, "#587378", "#3d585e", "#203239", light_from=-1, streak=6, ridges=2, fine=0.6)
    snowr = fr & (YY < far_rim[None, :] + 2)
    arr[snowr] = mix(arr[snowr], C("#a9bcbc"), 0.6)
    lake = blob(rng, 72, 86, 68, 24, 0.06, 8) & (YY > 62)
    water(arr, rng, lake, 62, "#243447", "#10181a", refl=0.7, wob=0.8, darken=0.8, ripples=0.12)
    isl = below(76 + np.abs(xs - 56) ** 1.3 * 0.35 + noise1(rng, W, ((6, 1),))) & (YY < 86) & (np.abs(XX - 56) < 14)
    shade_mask(arr, rng, isl, "#463426", "#2a2019", "#15110e", light_from=-1, streak=4, ridges=1.5)
    rim(arr, isl, "#a8845a", 0.5)
    tr = treeline(rng, np.full(W, 86.0), 3, "conifer", (2, 3))
    arr[below(tr) & isl & (YY > 82)] = C("#16211b")
    near = ~lake & (YY > 70)
    shade_mask(arr, rng, near, "#3a5241", "#1f2e25", "#121a15", light_from=-1, streak=4, ridges=3, bulge=1.5, fine=0.8)
    rim(arr, near & (YY > 104), "#86995f", 0.4)
    clouds(arr, rng, 36, 58, "#cfdbe2", cover=-0.2, sx=24, sy=3, alpha=0.6, lit="#e8ede9", light=sun)
    warm = glow(*sun, 150) * 0.25
    def post(img): birds(img, r, 2, "#243447", (80, 64, 110, 76))
    return done(arr, warm, cool=(0.86, 0.9, 0.96), tint=(0.5, 0.42, 0.26), post=post)

def rainforest(seed=64):
    """Monsoon rain coming down on a jungle river: walls of green, huge leaves close at hand, the air white with water."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#587378"), (40, "#7d9799"), (70, "#587378")])
    for k, (base, h, dk, lt) in enumerate(((50, 14, "#3d585e", "#587378"), (62, 16, "#2a3d31", "#3a5241"), (76, 18, "#1f2e25", "#2a3d31"))):
        top = treeline(rng, line(rng, base, ((20, 4), (7, 1.5))), h, "round", (3, 7))
        m = below(top)
        n = noise2(rng, 1.8, 2)
        arr[m] = mix(C(dk), C(lt), np.clip(0.4 + n * 0.4, 0, 1)[..., None])[m]
        for _ in range(4 - k):                      # emergent crowns
            x = r.uniform(0, W); broadleaf(arr, rng, x, base - h * 1.2, 8 - k, 4, dk, lt, lt, rough=0.4)
        fog_layer(arr, base - 10, base + 14, "#a9bcbc", 0.5 - k * 0.08, rng)
    riv = YY > 88 + noise1(rng, W, ((20, 2),))[None, :]
    water(arr, rng, riv, 88, "#587378", "#2c434a", refl=0.55, wob=2.5, ripples=0.6, rip_col="#a9bcbc")
    for cx, cy, rx, ry, ang in ((10, 118, 22, 6, 0.5), (24, 130, 18, 5, -0.2), (132, 112, 20, 6, -0.6), (118, 132, 24, 6, 0.3),
                                (4, 24, 20, 5, -0.4), (140, 30, 18, 5, 0.6)):
        u = (XX - cx) * math.cos(ang) + (YY - cy) * math.sin(ang); v = -(XX - cx) * math.sin(ang) + (YY - cy) * math.cos(ang)
        leaf = (np.abs(v) < ry * np.sqrt(np.clip(1 - (u / rx) ** 2, 0, 1))) & (noise2(rng, 1.2, 1) > -1.2)
        notch = (np.abs(np.sin(u * 0.9)) < 0.15) & (np.abs(v) > ry * 0.4)
        leaf &= ~notch
        arr[leaf] = ramp(np.clip(0.4 + v * 0.06 + noise2(rng, 1.4, 1) * 0.1, 0, 1), ["#121a15", "#1f2e25", "#2a3d31", "#3a5241"])[leaf]
        mid = leaf & (np.abs(v) < 0.6)
        arr[mid] = C("#4c6440")
    def post(img):
        rain(img, r, 260, col="#a9bcbc", slant=8, length=(4, 9))
        birds(img, r, 2, "#2c434a", (50, 30, 90, 44))
    return done(arr, None, cool=(0.84, 0.9, 0.9), post=post)

def geyser_basin(seed=65):
    """A white sinter basin at first light: one geyser going up in a column, hot pools ringed in rust and ochre."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (30, "#4b6680"), (56, "#a8807a"), (64, "#c99f68")])
    sun = (124, 62)
    halo(arr, *sun, 40, "#f4dca0", 0.35, 0.5)
    tl = treeline(rng, line(rng, 62, ((30, 2),)), 9, "conifer", (2, 4))
    arr[below(tl) & (YY < 66)] = C("#16211b")
    fog_layer(arr, 54, 72, "#a8807a", 0.4, rng)
    g = YY >= 64
    n = anoise(rng, 18, 3, 3)
    arr[g] = ramp(np.clip(0.6 + n * 0.18 - (YY - 64) / 200, 0, 1), ["#57545e", "#7a7680", "#a39fa3", "#cfdbe2"])[g]
    for x, y, rx, ry in ((36, 96, 22, 6), (108, 84, 14, 3.5), (96, 120, 28, 8)):
        p_ = blob(rng, x, y, rx, ry, 0.12, 4)
        d = np.hypot((XX - x) / rx, (YY - y) / ry)
        ring = (d < 1.45 + noise2(rng, 2, 2) * 0.15) & ~p_
        arr[ring] = mix(ramp(np.clip((d - 1) * 2.2, 0, 1), ["#742f26", "#8a6a48", "#a8845a", "#a39fa3"]), C("#7a7680"), 0.35)[ring]
        arr[p_] = ramp(np.clip(1 - d, 0, 1), ["#4c6440", "#587378", "#3d585e", "#203239"])[p_]
        plume(arr, rng, x, y, 30 + ry * 3, rx * 0.4, rx * 1.2, "#cfdbe2", 0.45, lean=-0.3, wisp=1.0)
    gx = 68
    t = np.clip((106 - YY) / 80, 0, 1)
    col = (np.abs(XX - gx - noise2(rng, 2, 2) * (1 + t * 2)) < 2 + t * 6 + noise2(rng, 2, 2) * 1.5) & (YY < 106) & (YY > 22 + noise1(rng, W, ((4, 3),))[None, :])
    a = np.clip(1 - t * 0.5, 0, 1)
    arr[col] = mix(arr[col], ramp(np.clip(0.6 + noise2(rng, 1.5, 2) * 0.25, 0, 1), ["#7d9799", "#cfdbe2", "#e8ede9"])[col], (a[col])[..., None])
    plume(arr, rng, gx, 40, 30, 8, 26, "#cfdbe2", 0.6, lean=-0.4, wisp=1.0)
    base = blob(rng, gx, 106, 8, 2, 0.2, 2)
    arr[base] = C("#e8ede9")
    warm = glow(*sun, 160, 0.5) * 0.5
    def post(img): specks(img, r, 40, ["#e8ede9", "#cfdbe2"], area=(50, 20, 90, 106))
    return done(arr, warm, cool=(0.84, 0.88, 0.96), tint=(0.6, 0.42, 0.24), post=post)

def red_canyon(seed=66):
    """Deep in a narrow red slot, the walls swept into curves, the light from a crack of sky glowing off the stone."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#cfdbe2"), (40, "#8a6a48"), (138, "#2a2019")])
    t = YY / H
    cx = 74 + np.sin(YY * 0.045) * 10 + noise2(rng, 8, 2) * 2
    gap = 3 + np.abs(np.sin(YY * 0.07 + 1)) * 4 + t * 7 + noise2(rng, 4, 2) * 1.2
    rock = np.abs(XX - cx) > gap
    side = np.sign(XX - cx)
    flow = np.sin(YY * 0.3 - (np.abs(XX - cx) * 0.12) + anoise(rng, 12, 3, 2) * 1.4)
    d = np.clip((np.abs(XX - cx) - gap) / 50, 0, 1)
    light = np.clip(1 - t * 1.0, 0, 1) ** 1.3 * (1 - d * 0.8)
    base = ramp(np.clip(0.15 + light * 0.55 + flow * 0.08 + (side > 0) * 0.05, 0, 1),
                ["#15110e", "#2a1311", "#3a1614", "#55211c", "#742f26", "#8e3a22", "#a8845a", "#c99f68"])
    arr[rock] = base[rock]
    lines_ = rock & (np.abs(flow) < 0.08)
    arr[lines_] = mix(arr[lines_], C("#15110e"), 0.35)
    lip = rock & (np.abs(np.abs(XX - cx) - gap) < 1.3)
    arr[lip] = mix(arr[lip], C("#c99f68"), 0.6 * np.clip(1 - t[lip] * 1.3, 0, 1)[..., None])
    deep = ~rock & (YY > 30)
    arr[deep] = ramp(np.clip(0.55 - t[deep] * 0.5, 0, 1), ["#15110e", "#2a1311", "#463426", "#8a6a48"])
    sand = YY > 128 + noise1(rng, W, ((20, 2),))[None, :]
    arr[sand] = ramp(np.clip(0.4 + noise2(rng, 2, 2)[sand] * 0.2, 0, 1), ["#15110e", "#2a2019", "#36291f"])
    warm = np.clip(1 - t * 0.9, 0, 1) * 0.35 * (1 - d)
    def post(img): specks(img, r, 30, ["#c99f68", "#a8845a"], area=(50, 10, 100, 120), drift=1)
    return done(arr, warm, cool=(0.82, 0.78, 0.8), tint=(0.6, 0.38, 0.2), post=post)

def archipelago(seed=67):
    """Wooded islands scattered across a calm evening sea, each one sitting on its own reflection."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (20, "#4b6680"), (36, "#a8807a"), (42, "#e3bf7a")])
    sun = (30, 42)
    halo(arr, *sun, 40, "#f4dca0", 0.4, 0.5)
    clouds(arr, rng, 4, 36, "#4b6680", cover=-0.05, sx=40, sy=3, alpha=0.6, lit="#e3bf7a", light=sun, lit_a=0.8)
    hz = 42
    sea = YY > hz
    arr[sea] = mix(C("#6f8ba3"), C("#1a2433"), np.clip((YY - hz) / 96, 0, 1)[..., None])[sea]
    isles = [(108, 44, 12, 3), (14, 45, 8, 2), (60, 47, 6, 2), (84, 50, 16, 5), (128, 56, 14, 5), (36, 58, 20, 7), (98, 70, 22, 9),
             (12, 84, 18, 9), (66, 98, 30, 12)]
    ims = np.zeros((H, W), bool)
    for x, y, w, h in isles:
        prof = y - h * np.sqrt(np.clip(1 - ((xs - x) / w) ** 2, 0, 1)) * (1 + noise1(rng, W, ((4, 0.25),)))
        m = (YY >= prof[None, :]) & (YY <= y) & (np.abs(XX - x) < w)
        top = treeline(rng, prof + 1, 1 + h * 0.35, "conifer", (1, 3))
        m |= below(top) & (YY <= y) & (np.abs(XX - x) < w * 0.92)
        ims |= m
        shade_mask(arr, rng, m, "#3a5241", "#1f2e25", "#121a15", light_from=-1, bulge=1.2, ridges=3, scale=3)
        rim(arr, m, "#c99f68", 0.45)
        shore = m & (YY > y - 1)
        arr[shore] = C("#15110e")
    water(arr, rng, sea & ~ims, hz, "#6f8ba3", "#1a2433", refl=0.75, wob=1.2, darken=0.8, ripples=0.15)
    glitter(arr, r, 30, hz + 1, 66, "#f4dca0", 1, 7, 0.6, 0.7)
    fog_layer(arr, 40, 62, "#a8807a", 0.3, rng)
    warm = glow(*sun, 160, 0.5) * 0.5
    def post(img): birds(img, r, 5, "#1a2433", (50, 14, 110, 32))
    return done(arr, warm, cool=(0.84, 0.88, 0.96), tint=(0.6, 0.42, 0.24), post=post)

def boiling_lake(seed=68):
    """A grey-green lake boiling in a crater under a storm, a mountain of steam going up off it into the rain."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (40, "#3d3b46"), (70, "#57545e")])
    clouds(arr, rng, 0, 60, "#2b2a33", cover=0.35, sx=26, sy=6, alpha=0.9)
    for side in (-1, 1):
        wall = below(30 + np.abs(xs - 72 - side * 0) * 0) & ((XX - 72) * side > 46 - (YY - 30) * 0.25 + noise2(rng, 4, 2) * 3)
        shade_mask(arr, rng, wall, "#3d3b46", "#1c1b22", "#0b0908", light_from=-side, streak=8, ridges=2, fine=0.6)
        veg = wall & (anoise(rng, 6, 3, 2) > 0.5)
        arr[veg] = mix(arr, C("#2a3d31"), 0.7)[veg]
    back = below(line(rng, 58, ((20, 3),))) & (YY < 80)
    shade_mask(arr, rng, back & ~below(np.full(W, 80.0)), "#3d3b46", "#2b2a33", "#1c1b22", light_from=1, streak=5, ridges=2)
    lake = blob(rng, 72, 100, 56, 24, 0.08, 6) & (YY > 78)
    d = np.hypot((XX - 76) / 30, (YY - 100) / 12)
    churn = np.sin(d * 10 - noise2(rng, 2, 2) * 2)
    arr[lake] = ramp(np.clip(0.4 + (1 - d) * 0.3 + churn * 0.12 + noise2(rng, 1.4, 2) * 0.1, 0, 1),
                     ["#1f2e25", "#2c434a", "#3d585e", "#587378", "#7d9799"])[lake]
    boil = lake & (d < 0.8) & (noise2(rng, 1, 1) > 0.9)
    arr[boil] = C("#a9bcbc")
    for x, off in ((60, 0), (80, 6), (96, -4)):
        plume(arr, rng, x, 100, 90, 10, 34, "#a39fa3", 0.55, lean=0.15 + off * 0.02, wisp=1.0)
    near = below(line(rng, 124, ((20, 4), (6, 1.5)))) & ~lake | (YY > 130)
    shade_mask(arr, rng, near, "#3d3b46", "#1c1b22", "#0b0908", light_from=1, bulge=1, ridges=3)
    def post(img): rain(img, r, 200, col="#7a7680", slant=4, length=(3, 7))
    return done(arr, None, cool=(0.88, 0.92, 0.94), post=post)

def misty_fjord(seed=69):
    """A long fjord between walls of rock, its water like glass, mist lying in it and snow beginning to fall."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#2c434a"), (40, "#587378"), (66, "#a9bcbc")])
    hz = 70
    spurs = [(56, 52, 10, "#7d9799", "#587378"), (92, 50, 12, "#7d9799", "#587378"), (40, 44, 18, "#587378", "#3d585e"),
             (108, 40, 20, "#587378", "#3d585e"), (22, 30, 30, "#3d585e", "#2c434a"), (126, 26, 30, "#3d585e", "#2c434a"),
             (-6, 4, 44, "#2c434a", "#17242a"), (150, 0, 44, "#2c434a", "#17242a")]
    for i, (px, py, hw, lt, dk) in enumerate(spurs):
        lf = 1 if px < 72 else -1
        mountain(arr, rng, px, py, hz + 6, hw, lt, dk, light_from=-1, mid=dk, rough=2.0, soft=True,
                 snow=("#cfdbe2", "#7d9799"), snow_depth=2 + i // 2, skew=0.3 * lf)
        if i % 2 == 1: fog_layer(arr, hz - 18 + i, hz + 2, "#a9bcbc", 0.45, rng)
    fall = (np.abs(XX - 30 - (YY - 30) * 0.08) < 0.6) & (YY > 36) & (YY < hz)
    arr[fall] = mix(arr[fall], C("#cfdbe2"), 0.6)
    sea = YY > hz
    water(arr, rng, sea, hz, "#587378", "#17242a", refl=0.85, wob=0.5, darken=0.9, ripples=0.05)
    fog_layer(arr, hz - 8, hz + 12, "#cfdbe2", 0.45, rng)
    def post(img): specks(img, r, 120, ["#cfdbe2", "#e8ede9", "#a9bcbc"], drift=1)
    return done(arr, None, cool=(0.88, 0.94, 0.98), post=post)

def floodplain(seed=70):
    """The river out over its fields: hedgerows and trees standing in brown water under a storm, a pale break in the west."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (30, "#2b2a33"), (48, "#57545e"), (58, "#a39fa3")])
    clouds(arr, rng, 0, 50, "#2b2a33", cover=0.4, sx=26, sy=6, alpha=0.9, lit="#7a7680", light=(110, 60), lit_a=0.5)
    halo(arr, 110, 58, 36, "#c99f68", 0.35, 0.4)
    hz = 60
    far = treeline(rng, line(rng, hz, ((30, 1),)), 5, "round", (2, 5))
    arr[below(far) & (YY <= hz)] = C("#2b2a33")
    wat = YY > hz
    water(arr, rng, wat, hz, "#7a7680", "#36291f", refl=0.8, wob=1.0, darken=0.9, ripples=0.2, rip_col="#a39fa3")
    for k, y in enumerate((68, 80, 98)):            # hedgerows half drowned, with their reflections
        hl = line(rng, y, ((30, 2 + k), (8, 1)))
        tops = treeline(rng, hl, 2 + k * 2.5, "round", (2, 4))
        keep = (noise1(rng, W, ((14, 1),)) > -0.3)[None, :]
        m = below(tops) & (YY <= hl[None, :] + 0.5) & keep
        arr[m] = ramp(noise2(rng, 1.5, 2)[m] * 0.3 + 0.4, ["#121a15", "#1f2e25", "#2a3d31"])
        h = (hl[None, :] - tops[None, :])
        rf = (YY > hl[None, :]) & (YY < hl[None, :] + h * 0.8) & keep & ~m
        arr[rf] = mix(arr[rf], C("#1c1b22"), 0.55)
    for x, y, s in ((26, 96, 14), (114, 110, 18), (78, 76, 8)):
        arr[int(y - s * 0.6):y, x:x + 2] = C("#15110e")
        broadleaf(arr, rng, x + 1, y - s, s * 0.8, s * 0.6, "#121a15", "#1f2e25", "#3a5241", light_from=1, rough=0.4)
        refl = (np.abs(XX - x - 1) < s * 0.55) & (YY > y) & (YY < y + s * 1.2)
        arr[refl] = mix(arr[refl], C("#1c1b22"), 0.5)
    glitter(arr, r, 110, hz + 1, 96, "#c99f68", 1, 5, 0.5, 0.5)
    def post(img): rain(img, r, 200, col="#7a7680", slant=3, length=(3, 7))
    return done(arr, glow(110, 58, 90) * 0.25, cool=(0.88, 0.9, 0.94), tint=(0.5, 0.38, 0.25), post=post)

def smoking_hills(seed=71):
    """Bare shale bluffs above a cold shore, burning from inside, smoke rising off the slopes into the dusk."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (30, "#3a3048"), (56, "#7e5f6c"), (66, "#a8807a")])
    clouds(arr, rng, 4, 50, "#3a3048", cover=-0.05, sx=36, sy=4, alpha=0.6, lit="#a8807a", light=(120, 66))
    hills = 46 + noise1(rng, W, ((34, 8), (12, 3), (5, 1)))
    hm = below(hills)
    d = YY - hills[None, :]
    bands = np.sin(d * 0.9 + anoise(rng, 26, 2, 2) * 1.0)
    gul = anoise(rng, 2.5, 12, 2)
    tone = np.clip(0.55 - d / 70 + bands * 0.1 + gul * 0.15, 0, 1)
    arr[hm] = ramp(tone, ["#2a2019", "#463426", "#584230", "#6e533a", "#8a6a48"])[hm]
    ochre = hm & (bands > 0.7) & (gul > 0)
    arr[ochre] = mix(arr[ochre], C("#a8845a"), 0.35)
    rim(arr, hm, "#a8807a", 0.5)
    emit = new_emit()
    vents = [(18, 64), (40, 60), (64, 74), (88, 62), (112, 72), (130, 58), (52, 88), (100, 86)]
    pts = []
    for x, y in vents:
        y = int(max(y, hills[x] + 6)); pts.append((x, y))
        lava(emit, blob(rng, x, y, 2, 0.8, 0.3, 1), np.full((H, W), 0.15 + r.random() * 0.2))
        plume(arr, rng, x, y, 44 + r.uniform(0, 20), 1.5, 11, "#7a7680", 0.6, lean=-0.5, wisp=1.0)
    beach = YY > 98 + noise1(rng, W, ((20, 2),))[None, :]
    land(arr, rng, beach, "#36291f", "#2a2019", sx=16, sy=2, tex=0.5)
    sea = YY > 106 + noise1(rng, W, ((24, 1.5),))[None, :]
    water(arr, rng, sea, 104, "#3a3048", "#1a2433", refl=0.6, wob=2, ripples=0.3, rip_col="#7e5f6c")
    surf = sea & ~np.roll(sea, 1, axis=0)
    arr[surf] = C("#a39fa3")
    warm = sum(glow(x, y, 12) for x, y in pts) * 0.5 + glow(120, 66, 80) * 0.3
    def post(img): specks(img, r, 30, ["#57545e", "#7a7680"], area=(0, 0, W, 80), drift=-1)
    return done(arr, warm, cool=(0.82, 0.82, 0.92), tint=(0.9, 0.5, 0.3), emit=emit, post=post)

def highlands(seed=72):
    """Heather hills folding away under low cloud, a loch in the glen, a single shaft of light on the far slope."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#2b2a33"), (30, "#3d3b46"), (52, "#7a7680")])
    clouds(arr, rng, 0, 50, "#3d3b46", cover=0.3, sx=34, sy=6, alpha=0.85, lit="#a39fa3", light=(96, 30), lit_a=0.5)
    shaft = np.exp(-(((XX - 90) - (YY - 20) * 0.35) / 7) ** 2) * np.clip((YY - 20) / 40, 0, 1)
    cols = [("#574660", "#3a3048"), ("#7e5f6c", "#3d3b46"), ("#584230", "#2a2019"), ("#463426", "#1f1813")]
    loch = None
    for k, (lt, dk) in enumerate(cols):
        base = 50 + k * 16
        prof = line(rng, base, ((40, 6 + k * 2), (14, 2 + k), (5, 0.6)))
        m = below(prof)
        shade_mask(arr, rng, m, lt, dk, dk, light_from=-1, bulge=1.2, ridges=2.5, scale=10, fine=0.6, tex=4)
        heather = m & (noise2(rng, 1.5, 2) > 0.5)
        arr[heather] = mix(arr[heather], C("#574660"), 0.5)
        if k == 1:
            loch = below(line(rng, 76, ((30, 1.5),))) & (YY < 84 + noise1(rng, W, ((20, 2),))[None, :])
            water(arr, rng, loch, 76, "#57545e", "#2b2a33", refl=0.7, wob=1, darken=0.85, ripples=0.1)
        if k < 3: fog_layer(arr, base, base + 18, "#7a7680", 0.35, rng)
    arr[:] = mix(arr, arr * np.array([1.4, 1.3, 1.1]), (shaft * 0.5)[..., None])
    st = blob(rng, 108, 112, 4, 9, 0.2, 2) & (YY < 120)
    shade_mask(arr, rng, st, "#7a7680", "#3d3b46", "#1c1b22", light_from=-1, bulge=2, ridges=3, scale=2.5)
    lich = st & (noise2(rng, 1, 1) > 1)
    arr[lich] = mix(arr[lich], C("#86995f"), 0.4)
    grass_tufts(arr, r, YY > 110, 140, ["#584230", "#463426", "#574660", "#6e533a"], (1, 3), 0.3)
    def post(img): rain(img, r, 60, col="#7a7680", slant=3, length=(2, 4))
    return done(arr, shaft * 0.5, cool=(0.86, 0.88, 0.92), tint=(0.5, 0.4, 0.22), post=post)

def lava_coast(seed=73):
    """Where lava meets the sea at night: fire running off a black shore, the water bursting into a cloud of lit steam."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#0b0908"), (40, "#1c1b22"), (64, "#2b2a33")])
    stars(arr, r, 20, 40, ("#57545e", "#7a7680"))
    hz = 66
    sea = YY > hz
    arr[sea] = mix(C("#1a2433"), C("#0b0908"), np.clip((YY - hz) / 70, 0, 1)[..., None])[sea]
    land_ = (XX < 50 + noise2(rng, 4, 2) * 4 - (YY - 60) * 0.25) & below(40 + xs * 0.25 + noise1(rng, W, ((10, 2),)))
    shade_mask(arr, rng, land_, "#2b2a33", "#15110e", "#0b0908", light_from=1, bulge=1, ridges=3, streak=3)
    emit = new_emit()
    flows = channels(None, r, [], 0) if False else np.zeros((H, W), bool)
    for x0, sw, ph in ((6, 40, 0.4), (18, 30, 2.0), (0, 46, 3.1)):
        t = np.clip((YY - 44) / 64, 0, 1)
        cx = x0 + sw * t ** 1.3 + np.sin(t * 11 + ph) * (2 + t * 5) + noise2(rng, 4, 2) * 2.5
        flows |= land_ & (np.abs(XX - cx) < 0.7 + t * 2.4 + noise2(rng, 2, 2) * 0.5) & (YY > 44)
    t = np.clip((YY - 44) / 64, 0, 1)
    heat = np.clip(0.55 + t * 0.35 + noise2(rng, 1.2, 1) * 0.15, 0, 1)
    lava(emit, flows, heat)
    entry = blob(rng, 56, 102, 10, 3, 0.3, 2) & ~land_
    lava(emit, entry, np.full((H, W), 0.7))
    for x, h, w in ((56, 100, 40), (70, 80, 30), (44, 70, 22)):
        plume(arr, rng, x, 100, h, 6, w, "#a39fa3", 0.8, lean=0.3, wisp=0.9)
    water(arr, rng, sea & ~land_, hz, "#1a2433", "#0b0908", refl=0.6, wob=2, darken=0.9, ripples=0.3, rip_col="#33495f")
    glitter(arr, r, 62, 104, 136, "#d9783a", 2, 9, 0.7, 0.8)
    warm = glow(58, 100, 80, 0.9) * 1.6 + gaussian_filter(flows.astype(float), 4) * 2.5
    def post(img): specks(img, r, 30, ["#eea24f", "#d9783a", "#e3bf7a"], area=(30, 60, 90, 110), drift=1)
    return done(arr, warm, cool=(0.74, 0.74, 0.84), tint=(1.1, 0.55, 0.32), emit=emit, post=post)

def lava_plain(seed=74):
    """A vast plain of new black rock at twilight, ropy and glossy, a few seams of fire still running far out on it."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (30, "#33495f"), (48, "#574660"), (56, "#7e5f6c")])
    clouds(arr, rng, 4, 44, "#33495f", cover=-0.1, sx=50, sy=2.5, alpha=0.6, lit="#7e5f6c", light=(100, 56))
    shield = 54 - 8 * np.exp(-((xs - 104) / 30) ** 2) + noise1(rng, W, ((10, 0.6),))
    arr[below(shield) & (YY <= 56)] = C("#2b2a33")
    hz = 56
    g = YY > hz
    n = anoise(rng, 12, 2.5, 3)
    rope = np.sin(n * 7 + (XX - 72) * 0.05 * (YY - hz) / 20)
    t = np.clip((YY - hz) / 82, 0, 1)
    arr[g] = ramp(np.clip(0.3 + rope * 0.1 + n * 0.1 + (1 - t) * 0.25, 0, 1), ["#0b0908", "#15110e", "#1c1b22", "#2b2a33", "#3a3048"])[g]
    sheen = g & (rope > 0.85)
    arr[sheen] = mix(arr[sheen], C("#574660"), 0.6)
    emit = new_emit()
    seam = np.zeros((H, W), bool)
    for k in range(5):
        y0 = hz + 2 + k * 3 + r.uniform(0, 2); x0 = r.uniform(10, 120)
        cx = x0 + anoise(rng, 20, 3, 2) * 14
        seam |= (np.abs(YY - y0 - noise2(rng, 6, 2) * (1 + k)) < 0.4 + k * 0.15) & (np.abs(XX - x0) < 14 + k * 4) & (noise2(rng, 1.4, 1) > -0.4)
    seam &= g
    lava(emit, seam, np.full((H, W), 0.45))
    br = blob(rng, 40, 126, 16, 3, 0.4, 2)
    lava(emit, br & (noise2(rng, 1.5, 2) > -0.2), np.clip(0.5 + noise2(rng, 1, 1) * 0.3, 0, 1))
    lava(emit, blob(rng, 104, 46, 2.5, 1, 0.1, 1), np.full((H, W), 0.6))
    warm = gaussian_filter((seam | br).astype(float), 3) * 2.5 + glow(104, 46, 20) * 0.6
    return done(arr, warm, cool=(0.84, 0.86, 0.96), tint=(1.0, 0.5, 0.3), emit=emit)

def sand_sea(seed=75):
    """Dunes to every horizon under the moon, their crests curling, silver on one side and blue-black on the other."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#10181a"), (40, "#1a2433"), (62, "#33495f")])
    stars(arr, r, 70, 60)
    moon = (102, 22)
    halo(arr, *moon, 40, "#9fb6c8", 0.3)
    disc(arr, *moon, 5, "#e8ede9", "#cfdbe2")
    for k in range(7):
        base = 58 + k ** 1.6 * 4.2
        amp = 2 + k * 2.2
        crest = base - amp * (0.5 + 0.5 * np.sin(xs * (0.05 - k * 0.004) + k * 1.7 + noise1(rng, W, ((30, 0.8),))))
        crest += noise1(rng, W, ((12, 0.8 + k * 0.3),))
        crest = gaussian_filter(crest, 1.5)
        m = below(crest)
        dxc = gaussian_filter(np.gradient(crest), 2)
        depth = YY - crest[None, :]
        xi = np.clip(XX + depth * 0.9, 0, W - 1).astype(int)
        s = np.tanh(dxc[xi] * 5)
        tone = 0.42 + s * 0.28 * np.exp(-depth / (14 + k * 4)) - depth / (70 + k * 10) - k * 0.02
        tone = tone + anoise(rng, 10, 1.5, 2) * 0.04
        col = ramp(np.clip(tone, 0, 1), ["#10181a", "#1a2433", "#243447", "#4b6680", "#6f8ba3", "#9fb6c8"])
        arr[m] = col[m]
        rim(arr, m, "#cfdbe2", 0.55 - k * 0.04)
        if k < 4: fog_layer(arr, base - 6, base + 6, "#243447", 0.15, rng)
    def post(img): wind(img, r, 18, "#9fb6c8", (0, 60, W, H), (3, 8), 0.3, dy=-0.1)
    return done(arr, None, cool=(0.88, 0.92, 1.0), post=post)

def cloud_sea(seed=76):
    """Above the weather at sunrise: an unbroken sea of cloud to the edge of sight, a few summits standing out of it."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (24, "#33495f"), (48, "#7e5f6c"), (64, "#c99f68"), (70, "#e3bf7a")])
    sun = (88, 70)
    halo(arr, *sun, 60, "#f4dca0", 0.55, 0.5)
    clouds(arr, rng, 20, 56, "#7e5f6c", cover=-0.25, sx=50, sy=2, alpha=0.5, lit="#e3bf7a", light=sun)
    for px, py, hw in ((26, 44, 22), (122, 54, 14), (52, 62, 8)):
        mountain(arr, rng, px, py, 84, hw, "#7e5f6c", "#243447", light_from=1, mid="#3a3048", rough=2.2, soft=True,
                 snow=("#a8807a", "#33495f"), snow_depth=4)
    disc(arr, *sun, 6, "#fbefcf")
    hz = 70
    n = anoise(rng, 16, 4, 3)
    t = np.clip((YY - hz) / 68, 0, 1)
    top = hz + n * (1 + t * 3)
    cs = YY > hz + noise1(rng, W, ((10, 1), (4, 0.5)))[None, :] - 1
    bill = np.sin((YY - hz) * (0.4 - t * 0.25) + n * 2.5)
    tone = np.clip(0.55 + bill * 0.18 + glow(*sun, 100, 0.4) * 0.35 - t * 0.25 + n * 0.08, 0, 1)
    arr[cs] = ramp(tone, ["#33495f", "#574660", "#7e5f6c", "#a8807a", "#c99f68", "#e3bf7a"])[cs]
    glow_path = cs & (np.abs(XX - sun[0]) < 4 + (YY - hz) * 0.5) & (bill > 0.4)
    arr[glow_path] = mix(arr[glow_path], C("#f4dca0"), 0.4)
    warm = glow(*sun, 200, 0.5) * 0.6
    def post(img): birds(img, r, 3, "#243447", (30, 30, 70, 48))
    return done(arr, warm, cool=(0.84, 0.86, 0.96), tint=(0.6, 0.42, 0.24), post=post)

SCENES = {"Glacier": L2.glacier, "Grove": L2.grove, "Lava Field": L2.lava_field, "Summit": L2.summit}
SCENES.update({k.rstrip("_").replace("_", " ").title(): v for k, v in list(globals().items())
               if callable(v) and getattr(v, "__module__", "") == __name__ and not k.startswith("_")})
