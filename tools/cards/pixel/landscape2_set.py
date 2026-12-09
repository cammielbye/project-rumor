# The full landscape set (Dec 9), in the style of the four approved samples in landscape2.py.
# One function per card; SCENES maps card name -> function returning a 144x138 PIL image (already in PAL).
from ls2kit import *
import landscape2 as L2

# ================================================================ commons

def bedrock(seed=21):
    """Bare bedrock in tilted layers: broad slabs stepping down toward you, each edge a dark riser, rain lying on the shelves at dusk."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (30, "#2b2a33"), (46, "#574660"), (56, "#7e5f6c"), (60, "#a8807a")])
    sun = (110, 58)
    halo(arr, *sun, 44, "#c99f68", 0.35, 0.5)
    clouds(arr, rng, 6, 50, "#2b2a33", cover=-0.05, sx=34, sy=3, alpha=0.7, under="#574660", under_a=0.4, lit="#a8807a", light=sun)
    hills = line(rng, 58, ((30, 3), (10, 1)))
    arr[below(hills)] = C("#2b2a33")
    fog_layer(arr, 52, 70, "#7e5f6c", 0.35, rng)
    edges = [60, 66, 74, 86, 104, 128]
    thick = [1, 1.5, 2.5, 4, 6, 9]
    for k, (e, t) in enumerate(zip(edges, thick)):
        tilt = (xs - 72) * (0.10 + k * 0.03)
        prof = e + tilt + noise1(rng, W, ((26, 1 + k * 0.6), (8, 0.5 + k * 0.25)))
        top = below(prof)
        n = anoise(rng, 16, 3, 3)
        tone = np.clip(0.55 + n * 0.12 - (YY - prof[None, :]) / (40 + k * 20), 0, 1)
        arr[top] = ramp(tone, ["#2b2a33", "#3d3b46", "#57545e", "#7a7680"])[top]
        lich = top & (noise2(rng, 1.3, 2) > 1.0)
        arr[lich] = mix(arr[lich], C("#86995f"), 0.3)
        nxt = edges[k + 1] if k + 1 < len(edges) else 200
        prof2 = nxt + (xs - 72) * (0.10 + (k + 1) * 0.03)
        face = top & below(prof + 0) & (YY < prof[None, :] + t)
        bed = np.sin((YY - prof[None, :]) * (2.2 / max(t, 1)) * 2 + anoise(rng, 18, 1.5, 2))
        arr[face] = ramp(np.clip(0.35 + bed * 0.12 + noise2(rng, 1.5, 2) * 0.05, 0, 1), ["#0b0908", "#15110e", "#1c1b22", "#2b2a33"])[face]
        lip = top & ~np.roll(top, 1, axis=0)
        arr[lip] = mix(arr[lip], C("#a39fa3"), 0.6)
        if k >= 2:                                  # rain pooled on the shelf behind the next riser
            pud = top & ~face & (anoise(rng, 14, 2, 2) > 0.75) & (YY > prof[None, :] + t + 1)
            water(arr, rng, pud, 58, "#7e5f6c", "#3a3048", refl=0.85, wob=0.5, darken=0.95, ripples=0.05)
        if k >= 3:                                  # a few joints running down the slab
            for _ in range(2 + k):
                x = r.uniform(0, W); y = prof[int(x) % W] + t + 1
                for j in range(int(r.uniform(4, 10) * (1 + k * 0.3))):
                    x += r.uniform(-0.3, 0.6); y += 1
                    if 0 <= int(x) < W and 0 <= int(y) < H and top[int(y), int(x)]: arr[int(y), int(x)] = C("#15110e")
    grass_tufts(arr, r, YY > 100, 50, ["#3a5241", "#2a3d31"], (1, 3), 0.2)
    warm = glow(*sun, 100, 0.5) * 0.45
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
    """One great vent in a wet black rock face, close up, steam roaring out of it into the rain, a dull glow deep inside."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (40, "#3d3b46"), (80, "#57545e")])
    clouds(arr, rng, 0, 40, "#2b2a33", cover=0.3, sx=30, sy=6, alpha=0.8)
    face_top = 24 + noise1(rng, W, ((20, 6), (7, 2))) + np.clip(60 - xs, 0, None) * 0.2
    face = below(face_top)
    shade_mask(arr, rng, face, "#57545e", "#2b2a33", "#0b0908", light_from=-1, streak=6, strata=3, ridges=1.2, fine=0.5,
               bulge=1, scale=12)
    wet = face & (anoise(rng, 2, 10, 2) > 0.8)
    arr[wet] = mix(arr[wet], C("#7a7680"), 0.4)
    moss = face & (anoise(rng, 10, 3, 2) > 0.8)
    arr[moss] = mix(arr[moss], C("#2a3d31"), 0.6)
    vx, vy = 64, 96
    mouth = blob(rng, vx, vy, 18, 11, 0.25, 3)
    d = np.hypot((XX - vx) / 18, (YY - vy) / 11)
    arr[mouth] = ramp(np.clip(d, 0, 1), ["#0b0908", "#15110e", "#2b2a33"])[mouth]
    crust = (d < 1.35 + noise2(rng, 1.5, 2) * 0.15) & ~mouth & face
    arr[crust] = mix(arr, ramp(np.clip(1.4 - d, 0, 1), ["#36291f", "#584230", "#6e533a"]), 0.5)[crust]
    emit = new_emit()
    lava(emit, blob(rng, vx, vy + 3, 7, 3, 0.3, 2), np.clip(0.3 - d * 0.2, 0.05, 1))
    plume(arr, rng, vx, vy - 4, 100, 14, 60, "#e8ede9", 0.95, lean=0.3, wisp=0.5, dens=1.4)
    plume(arr, rng, vx + 6, vy - 10, 86, 14, 56, "#a39fa3", 0.55, lean=0.6, wisp=1.0)
    foot = YY > 122 + noise1(rng, W, ((16, 3),))[None, :]
    shade_mask(arr, rng, foot, "#3d3b46", "#1c1b22", "#0b0908", light_from=-1, bulge=1.2, ridges=3, scale=4)
    warm = glow(vx, vy + 2, 28, 0.6) * 0.8
    def post(img): rain(img, r, 120, col="#7a7680", slant=3, length=(3, 6))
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
    """Close against a chalk cliff at evening: knobbly black flints set in it in rows, broken ones shining at its foot."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (14, "#7e5f6c")])
    top = 14 + noise1(rng, W, ((20, 3), (6, 1)))
    face = below(top)
    shade_mask(arr, rng, face, "#a39fa3", "#7a7680", "#3d3b46", light_from=-1, streak=4, strata=3, ridges=1.5, fine=0.5,
               bulge=1, scale=10, tex=4)
    turf = face & (YY < top[None, :] + 3 + noise2(rng, 2, 2))
    arr[turf] = ramp(noise2(rng, 1.4, 2)[turf] * 0.3 + 0.4, ["#16211b", "#2a3d31", "#3a5241"])
    for row, by in enumerate((32, 56, 82)):         # bands of nodules
        x = r.uniform(-6, 4)
        while x < W + 6:
            s = r.uniform(4, 9) * (1 + row * 0.15)
            y = by + math.sin(x * 0.05 + row) * 4 + r.uniform(-3, 3)
            nod = blob(rng, x, y, s, s * r.uniform(0.5, 0.75), 0.45, 1.6)
            cortex = (distance_transform_edt(~nod) < 1.2) & ~nod & face
            arr[cortex] = mix(arr[cortex], C("#cfdbe2"), 0.45)
            d = np.hypot((XX - x + s * 0.3) / s, (YY - y + s * 0.3) / (s * 0.7))
            arr[nod] = ramp(np.clip(0.55 - d * 0.5 + noise2(rng, 1.2, 1) * 0.08, 0, 1), ["#0b0908", "#15110e", "#1c1b22", "#2b2a33", "#57545e"])[nod]
            hi = nod & (d < 0.35)
            arr[hi] = mix(arr[hi], C("#7a7680"), 0.6)
            x += s * r.uniform(1.6, 3.2)
    foot = YY > 104 + noise1(rng, W, ((16, 3),))[None, :]
    land(arr, rng, foot, "#7a7680", "#3d3b46", sx=6, sy=3, tex=0.5)
    gl = []
    for _ in range(46):
        y = r.uniform(106, H); x = r.uniform(0, W); s = 1 + (y - 104) / 34 * 3.5
        chalk = r.random() < 0.35
        sh = blob(rng, x, y, s * 1.4, s * 0.7, 0.45, 1.2)
        arr[sh] = C("#a39fa3") if chalk else C("#15110e")
        tip = sh & ~np.roll(sh, 1, axis=0)
        arr[tip] = C("#cfdbe2") if chalk else C("#57545e")
        if not chalk: gl.append((int(x), int(y - s * 0.5)))
    warm = glow(0, 30, 140, 0.6) * 0.35
    def post(img):
        d = ImageDraw.Draw(img)
        for x, y in gl:
            if 0 <= x < W and 0 <= y < H: d.point((x, y), fill=(232, 237, 233))
    return done(arr, warm, cool=(0.86, 0.88, 0.96), tint=(0.6, 0.42, 0.26), post=post)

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
    """From high above: a river unbraiding into a fan of channels over green marsh and sand, spreading out into an evening sea."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (18, "#4b6680"), (30, "#a8807a"), (36, "#c99f68")])
    halo(arr, 100, 34, 40, "#e3bf7a", 0.4, 0.5)
    clouds(arr, rng, 2, 30, "#4b6680", cover=0.0, sx=40, sy=3, alpha=0.6, lit="#e3bf7a", light=(100, 34), lit_a=0.7)
    hz = 36
    water(arr, rng, YY > hz, hz, "#6f8ba3", "#33495f", refl=0.6, wob=1.5)
    glitter(arr, r, 100, hz + 1, 54, "#f4dca0", 1, 5, 0.6)
    apex = (72.0, H + 30.0)
    ang = np.arctan2(XX - apex[0], apex[1] - YY)
    rad = np.hypot(XX - apex[0], apex[1] - YY)
    fan = (rad < 112 + np.cos(ang * 7) * 5 + noise2(rng, 4, 2) * 3) & (np.abs(ang) < 0.95)
    land_m = fan & (YY > hz)
    land(arr, rng, land_m, "#3a5241", "#1f2e25", sx=10, sy=4, tex=0.5)
    sandy = land_m & (anoise(rng, 10, 4, 2) > 0.6)
    arr[sandy] = mix(arr[sandy], C("#8a6a48"), 0.5)
    from scipy.ndimage import map_coordinates
    braid = np.zeros((H, W), bool)
    for k, wdt in ((0, 0.2), (1, 0.13)):
        b2 = gaussian_filter(rng.normal(size=(200, 200)), (10, 3.0), mode="wrap"); b2 /= b2.std()
        u = (ang + 1) * 60 + k * 40; v = rad * 1.2
        n = map_coordinates(b2, [v % 200, u % 200], order=1, mode="wrap")
        braid |= np.abs(n) < wdt * (0.7 + (1 - rad / 112) * 1.2)
    braid |= (np.abs(ang - np.sin(rad * 0.1) * 0.03) < 0.04) & (rad < 50)
    chm = braid & land_m
    water(arr, rng, chm, hz, "#a8807a", "#4b6680", refl=0.8, wob=0.5, darken=0.95, ripples=0.04)
    bars = land_m & ~chm & (distance_transform_edt(~chm) < 1.4)
    arr[bars] = mix(arr[bars], C("#a8845a"), 0.55)
    edge = land_m & ~np.roll(land_m, -1, axis=0) & (YY < 90)
    arr[edge] = mix(arr[edge], C("#cfdbe2"), 0.4)
    fog_layer(arr, 30, 60, "#a8807a", 0.3, rng)
    warm = glow(100, 34, 150, 0.5) * 0.45
    def post(img): birds(img, r, 6, "#1a2433", (30, 10, 110, 28))
    return done(arr, warm, cool=(0.84, 0.88, 0.96), tint=(0.6, 0.42, 0.24), post=post)

def hot_spring(seed=41):
    """A hot pool among snowy boulders at nightfall: cold blue snow all round, the water warm-coloured, steam lit gold by the last light."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (30, "#33495f"), (54, "#7e5f6c"), (62, "#a8807a")])
    sun = (118, 58)
    halo(arr, *sun, 40, "#e3bf7a", 0.45, 0.5)
    hill = line(rng, 56, ((40, 6), (12, 2)))
    tops = treeline(rng, hill + 4, 16, "conifer", (3, 6))
    arr[below(tops)] = C("#10181a")
    snowy = below(tops) & (noise2(rng, 1.2, 2) > 0.6)
    arr[snowy] = C("#33495f")
    g = YY >= line(rng, 70, ((30, 3),))[None, :]
    n = anoise(rng, 14, 4, 3)
    arr[g] = ramp(np.clip(0.7 + n * 0.18 - (YY - 70) / 160, 0, 1), ["#33495f", "#4b6680", "#6f8ba3", "#9fb6c8"])[g]
    pool = blob(rng, 66, 104, 40, 12, 0.22, 5)
    d = np.hypot((XX - 66) / 40, (YY - 104) / 12)
    terr = (d < 1.25 + noise2(rng, 2, 2) * 0.08) & ~pool
    arr[terr] = ramp(np.clip((d - 1) * 3 + noise2(rng, 1.5, 2) * 0.2, 0, 1), ["#a8845a", "#8a6a48", "#6e533a", "#6f8ba3"])[terr]
    arr[pool] = ramp(np.clip(0.75 - d * 0.6, 0, 1), ["#3d585e", "#587378", "#7d9799", "#a9bcbc"])[pool]
    water(arr, rng, pool, 90, "#587378", "#3d585e", refl=0.25, wob=1, darken=1.0, ripples=0.15, rip_col="#a9bcbc")
    for x, y, s in ((22, 100, 10), (108, 96, 8), (120, 120, 14), (14, 126, 12), (90, 124, 7), (40, 118, 6)):
        b = blob(rng, x, y, s, s * 0.7, 0.3, 2.5)
        shade_mask(arr, rng, b, "#57545e", "#2b2a33", "#10181a", light_from=1, bulge=2, ridges=2, scale=3)
        cap = b & (YY < y - s * 0.25 + noise2(rng, 1.5, 2) * 1.5)
        arr[cap] = ramp(noise2(rng, 2, 2)[cap] * 0.2 + 0.6, ["#6f8ba3", "#9fb6c8", "#cfdbe2"])
    for x in (46, 62, 78, 92):
        plume(arr, rng, x, 104, 76, 5, 18, "#cfdbe2", 0.5, lean=-0.1, wisp=1.0)
    warm = glow(*sun, 120, 0.8) * 0.5 + glow(66, 104, 36, 0.4) * 0.5 + (np.clip((104 - YY) / 70, 0, 1) * glow(66, 60, 50)) * 0.4
    def post(img): specks(img, r, 40, ["#cfdbe2", "#9fb6c8"], drift=1)
    return done(arr, warm, cool=(0.84, 0.9, 1.0), tint=(0.7, 0.45, 0.24), post=post)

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
    """A great cone erupting in the night, a dull fire at the crater, two thin ember-runs down its flanks, ash lit from below."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#0b0908"), (40, "#1c1b22"), (90, "#2a1311"), (110, "#2a1311")])
    stars(arr, r, 18, 40, ("#57545e", "#7a7680"))
    for i in range(16):
        x = 70 + i * 2.2 + math.sin(i) * 3; y = 34 - i * 2.8; rad = 6 + i * 1.6
        bl = blob(rng, x, y, rad, rad * 0.75, 0.35, 3)
        shade = np.clip((YY - (y - rad * 0.4)) / (rad * 1.5), 0, 1)
        col = ramp(np.clip(0.3 + shade * 0.45 - i * 0.03 + noise2(rng, 2, 2) * 0.15, 0, 1), ["#15110e", "#2b2a33", "#3d3b46", "#3a1614", "#55211c"])
        arr[bl] = mix(arr[bl], col[bl], 0.9)
    prof, m = mountain(arr, rng, 68, 40, 138, 82, "#2a2019", "#0b0908", light_from=1, mid="#15110e", rough=2.2, soft=True)
    emit = new_emit()
    t = np.clip((YY - 40) / 98, 0, 1)
    flows = np.zeros((H, W), bool)
    for x0, sw, ph, L in ((66, -22, 0.5, 0.55), (70, 26, 1.8, 0.4)):
        cx = x0 + sw * t ** 1.1 + np.sin(t * 9 + ph) * (2 + t * 4) + noise2(rng, 4, 2) * 2
        fw = 0.35 + t * 1.0 + noise2(rng, 2, 2) * 0.3
        flows |= m & (np.abs(XX - cx) < fw) & (YY > 42) & (YY < 40 + 98 * L) & (noise2(rng, 1.5, 2) > -1.0)
    heat = np.clip(0.45 - t * 0.35 + noise2(rng, 1.4, 1) * 0.08, 0.05, 1)
    lava(emit, flows, heat)
    top = blob(rng, 68, 41, 5, 2, 0.3, 2)
    lava(emit, top, np.clip(0.55 - np.hypot(XX - 68, YY - 41) / 12, 0.2, 1))
    warm = gaussian_filter(flows.astype(float), 4) * 1.6 + glow(68, 38, 60) * 0.9 + glow(68, 38, 14) * 0.5
    def post(img):
        specks(img, r, 22, ["#b8532c", "#d9783a", "#742f26"], area=(50, 12, 90, 44), drift=1)
        specks(img, r, 70, ["#57545e", "#3d3b46"], area=(0, 0, W, 90), drift=-1)
    return done(arr, warm, cool=(0.76, 0.74, 0.82), tint=(0.9, 0.48, 0.3), emit=emit, post=post)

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
    """A range running away from you into the dawn, peak after peak smaller and paler, fog lying in the valleys between."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (24, "#33495f"), (46, "#7e5f6c"), (58, "#a8807a")])
    sun = (128, 54)
    halo(arr, *sun, 50, "#e3bf7a", 0.35, 0.5)
    chain = [(136, 50, 10, 0.85), (122, 46, 13, 0.75), (104, 42, 15, 0.65), (86, 34, 20, 0.5), (64, 28, 24, 0.35), (36, 16, 34, 0.2)]
    for i, (px, py, hw, haze) in enumerate(chain):
        base = py + hw * 1.6
        lit = ["#9fb6c8", "#9fb6c8", "#7d9799", "#6f8ba3", "#587378", "#4b6680"][i]
        dk = ["#6f8ba3", "#587378", "#4b6680", "#33495f", "#243447", "#1a2433"][i]
        mountain(arr, rng, px, py, base + 30, hw, lit, dk, light_from=1, mid=dk, rough=1.5 + i * 0.5, soft=True,
                 snow=("#cfdbe2", "#7d9799"), snow_depth=3 + i, skew=0.25)
        fog_layer(arr, base - 6, base + 14, "#a8807a", haze, rng)
    for k, (base, lit, sh, amp) in enumerate(((96, "#33495f", "#243447", 10), (116, "#1a2433", "#10181a", 14))):
        prof = line(rng, base, ((26, amp), (10, amp * 0.4), (4, amp * 0.12))) - (W - xs) * 0.08
        tl = treeline(rng, prof, 4 + k * 2, "conifer", (2, 3))
        m = below(tl)
        arr[m] = ramp(np.clip(0.4 + noise2(rng, 2, 2)[m] * 0.2, 0, 1), [sh, lit])
        rim(arr, m, "#a8807a", 0.3 - k * 0.1)
    warm = glow(*sun, 140, 0.5) * 0.4
    def post(img): birds(img, r, 3, "#10181a", (20, 60, 60, 76))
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
    """An outcrop of black volcanic glass broken into sharp curved facets, every edge and face catching the moon."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#0b0908"), (40, "#1c1b22"), (70, "#3a3048")])
    stars(arr, r, 50, 50, ("#a39fa3", "#7a7680", "#cfdbe2"))
    moon = (30, 18)
    halo(arr, *moon, 40, "#a39fa3", 0.3)
    disc(arr, *moon, 5, "#e8ede9", "#cfdbe2")
    far = line(rng, 62, ((30, 4), (10, 1.5)))
    arr[below(far)] = C("#1c1b22")
    fog_layer(arr, 56, 76, "#3a3048", 0.35, rng)
    teeth = np.zeros(W); x = -4
    while x < W + 4:
        w = r.uniform(7, 20); h = r.uniform(30, 80) * (1.0 if 30 < x < 120 else 0.7)
        teeth = np.maximum(teeth, h * np.clip(1 - np.abs(xs - x) / w, 0, 1) ** r.uniform(0.8, 1.3))
        x += w * r.uniform(0.6, 1.1)
    prof = gaussian_filter(138 - teeth + noise1(rng, W, ((4, 1.2),)), 0.5)
    m = below(prof)
    gap, cid = warped_gap(rng, 46, (-10, 40, W + 10, H + 10), warp=12, warp_y=8, squash=1.0, fine=2)
    ft = ((cid * 37) % 11) / 10.0
    tilt = np.clip(0.5 + (moon[0] - XX) * -0.002 + ft * 0.5 - (YY - prof[None, :]) / 140, 0, 1)
    conch = np.sin(np.hypot(XX - (cid * 13 % W), YY - (cid * 7 % H)) * 0.8) > 0.8
    col = ramp(tilt, ["#0b0908", "#0b0908", "#15110e", "#1c1b22", "#2b2a33", "#3d3b46", "#7a7680"])
    col = np.where((conch & (tilt > 0.55))[..., None], mix(col, C("#a39fa3"), 0.4), col)
    arr[m] = col[m]
    seam = m & (gap < 0.9)
    arr[seam] = C("#0b0908")
    lit_seam = m & (gap >= 0.9) & (gap < 1.7) & (tilt > 0.5)
    arr[lit_seam] = C("#a39fa3")
    rim(arr, m, "#cfdbe2", 0.85)
    gl = [(r.randint(0, W - 1), r.randint(60, H - 1)) for _ in range(200)]
    def post(img):
        a = np.asarray(img).copy(); d = ImageDraw.Draw(img)
        for x, y in gl:
            if a[y, x].mean() > 120: d.point((x, y), fill=(232, 237, 233)); d.point((min(W - 1, x + 1), y), fill=(207, 219, 226))
    return done(arr, glow(*moon, 160) * 0.1, cool=(0.88, 0.9, 1.02), tint=(0.12, 0.12, 0.16), post=post)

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
    """Looking down into a pit crater at a lake of lava, black crust drifting on it, fire showing in the wandering seams."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#15110e"), (30, "#2a1311"), (50, "#3a1614")])
    clouds(arr, rng, 0, 50, "#2b2a33", cover=0.25, sx=24, sy=6, alpha=0.8, under="#742f26", under_a=0.5)
    far_rim = line(rng, 40, ((24, 3), (8, 1)))
    lake = blob(rng, 72, 86, 62, 22, 0.08, 8)
    wall = below(far_rim) & ~lake
    shade_mask(arr, rng, wall, "#463426", "#1f1813", "#0b0908", light_from=1, streak=8, strata=2, ridges=1.5, fine=0.5, bulge=0.8)
    lower = wall & (YY > 58)
    arr[lower] = mix(arr[lower], C("#55211c"), np.clip((YY[lower] - 58) / 30, 0, 1)[..., None] * 0.5)
    emit = new_emit()
    gap, _ = warped_gap(rng, 30, (-10, 60, W + 10, 116), warp=36, warp_y=12, squash=2.6, fine=5)
    depth = np.clip((YY - 64) / 44, 0, 1)
    seam = lake & (gap < 0.5 + depth * 1.6 + noise2(rng, 2, 2) * 0.4)
    seam &= rng.random((H, W)) < 0.88 + depth * 0.12
    core_ = seam & (gap < depth * 0.6)
    crust = lake & ~seam
    arr[crust] = ramp(np.clip(0.35 + noise2(rng, 1.5, 2) * 0.25 + depth * 0.1, 0, 1), ["#0b0908", "#15110e", "#2a2019", "#36291f"])[crust]
    heat = np.where(core_, 0.85, 0.35 + depth * 0.3)
    lava(emit, seam, heat)
    for x, y in ((40, 92), (98, 80)):
        lava(emit, blob(rng, x, y, 3.5, 1.6, 0.35, 1.5), np.full((H, W), 0.8))
    near = below(line(rng, 112, ((24, 5), (8, 2))) + np.abs(xs - 72) ** 2 * -0.002)
    near &= ~lake | (YY > 108)
    shade_mask(arr, rng, near, "#2a2019", "#15110e", "#0b0908", light_from=-1, bulge=1, ridges=3, fine=0.6)
    rim(arr, near, "#b8532c", 0.6)
    plume(arr, rng, 70, 80, 70, 10, 40, "#57545e", 0.35, lean=0.2, wisp=1.0)
    warm = gaussian_filter(seam * (0.4 + depth), 4) * 2.6 + glow(72, 86, 80, 0.5) * 0.6
    def post(img): specks(img, r, 30, ["#eea24f", "#e3bf7a", "#d9783a"], area=(20, 40, 124, 104), drift=1)
    return done(arr, warm, cool=(0.74, 0.72, 0.8), tint=(1.05, 0.55, 0.3), emit=emit, post=post)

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
    """Out on the hot flats: a far oasis of palms and low hills, and under it their trembling upside-down image in the heat haze."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#587378"), (40, "#9fb6c8"), (66, "#cfdbe2")])
    sun = (116, 16)
    halo(arr, *sun, 40, "#f4dca0", 0.35)
    disc(arr, *sun, 4, "#fbefcf")
    hz = 66
    hills = hz - 5 * np.exp(-((xs - 30) / 18) ** 2) - 3 * np.exp(-((xs - 108) / 22) ** 2) + noise1(rng, W, ((8, 0.6),))
    arr[below(hills) & (YY <= hz)] = C("#7d9799")
    for x, h in ((62, 11), (67, 14), (72, 10), (78, 12), (84, 8)):
        palm(arr, r, x, hz, h, lean=r.uniform(-0.12, 0.12), col="#3d585e", frond="#3d585e", nf=6)
    bush = blob(rng, 72, hz - 1, 16, 2, 0.3, 1.5) & (YY <= hz)
    arr[bush] = C("#3d585e")
    src = arr.copy()
    band = (YY > hz) & (YY < hz + 18)
    k = np.clip((YY - hz) / 18, 0, 1)
    off = (np.sin(YY * 1.7) * 1.2 + anoise(rng, 6, 0.8, 2) * 1.5).round().astype(int)
    sy = np.clip(hz - (YY - hz) * 0.8, 0, H - 1).astype(int); sx = np.clip(XX.astype(int) + off, 0, W - 1)
    img = src[sy, sx]
    gaps = (np.sin(YY * 2.3 + noise2(rng, 3, 2)) > 0.55)
    refl = mix(img, C("#cfdbe2"), (0.25 + k * 0.6 + gaps * 0.25)[..., None])
    g = YY > hz
    n = anoise(rng, 20, 2, 3)
    sand = ramp(np.clip(0.7 + n * 0.1 - (YY - hz) / 200, 0, 1), ["#8a6a48", "#a8845a", "#c99f68", "#cfdbe2"])
    arr[g] = sand[g]
    arr[band] = mix(sand, refl, np.clip(1.15 - k, 0, 1)[..., None] * 0.9)[band]
    shimmer = (np.abs(YY - hz - 3) < 12) & (np.sin(XX * 0.7 + YY * 3.1) > 0.8)
    arr[shimmer] = mix(arr[shimmer], C("#e8ede9"), 0.25)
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
    """Deep in a narrow slot of dusty terracotta stone, the walls swept into curves, light falling from a crack of sky."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#cfdbe2"), (40, "#8a6a48"), (138, "#2a2019")])
    t = YY / H
    cx = 74 + np.sin(YY * 0.045) * 10 + noise2(rng, 8, 2) * 2
    gap = 3 + np.abs(np.sin(YY * 0.07 + 1)) * 4 + t * 7 + noise2(rng, 4, 2) * 1.2
    rock = np.abs(XX - cx) > gap
    flow = np.sin(YY * 0.3 - (np.abs(XX - cx) * 0.12) + anoise(rng, 12, 3, 2) * 1.4)
    d = np.clip((np.abs(XX - cx) - gap) / 50, 0, 1)
    light = np.clip(1 - t * 1.0, 0, 1) ** 1.3 * (1 - d * 0.8)
    base = ramp(np.clip(0.15 + light * 0.6 + flow * 0.07, 0, 1),
                ["#15110e", "#2a2019", "#36291f", "#463426", "#584230", "#7e5f6c", "#a8807a", "#c99f68"])
    base = mix(base, C("#742f26"), 0.18)
    arr[rock] = base[rock]
    lines_ = rock & (np.abs(flow) < 0.08)
    arr[lines_] = mix(arr[lines_], C("#15110e"), 0.3)
    lip = rock & (np.abs(np.abs(XX - cx) - gap) < 1.3)
    arr[lip] = mix(arr[lip], C("#c99f68"), 0.5 * np.clip(1 - t[lip] * 1.3, 0, 1)[..., None])
    deep = ~rock & (YY > 30)
    arr[deep] = ramp(np.clip(0.55 - t[deep] * 0.5, 0, 1), ["#15110e", "#2a2019", "#463426", "#8a6a48"])
    sand = YY > 128 + noise1(rng, W, ((20, 2),))[None, :]
    arr[sand] = ramp(np.clip(0.4 + noise2(rng, 2, 2)[sand] * 0.2, 0, 1), ["#15110e", "#2a2019", "#36291f"])
    warm = np.clip(1 - t * 0.9, 0, 1) * 0.3 * (1 - d)
    def post(img): specks(img, r, 24, ["#a8807a", "#a8845a"], area=(50, 10, 100, 120), drift=1)
    return done(arr, warm, cool=(0.84, 0.8, 0.82), tint=(0.5, 0.34, 0.2), post=post)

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
    """A grey-green crater lake at full boil, rings of churn and bursting domes, a wall of white steam rolling off it."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#3d3b46"), (40, "#7a7680"), (70, "#a39fa3")])
    clouds(arr, rng, 0, 50, "#57545e", cover=0.2, sx=30, sy=6, alpha=0.7)
    for side in (-1, 1):
        wall = (XX - 72) * side > 40 - (YY - 30) * 0.25 + noise2(rng, 4, 2) * 3
        wall &= YY > 22 + noise1(rng, W, ((12, 3),))[None, :]
        shade_mask(arr, rng, wall, "#57545e", "#2b2a33", "#15110e", light_from=-side, streak=7, ridges=1, fine=0.5, scale=12)
        veg = wall & (anoise(rng, 6, 3, 2) > 0.5)
        arr[veg] = mix(arr, C("#3a5241"), 0.7)[veg]
    back = below(line(rng, 60, ((20, 3),))) & (YY < 80)
    shade_mask(arr, rng, back, "#57545e", "#3d3b46", "#2b2a33", light_from=1, streak=5, ridges=1, scale=12)
    lake = blob(rng, 72, 100, 58, 24, 0.08, 6) & (YY > 78)
    d = np.hypot((XX - 76) / 30, (YY - 100) / 12)
    churn = np.sin(d * 9 - noise2(rng, 2, 2) * 1.5)
    arr[lake] = ramp(np.clip(0.5 + (1 - d) * 0.25 + churn * 0.15, 0, 1), ["#2c434a", "#3d585e", "#587378", "#7d9799", "#a9bcbc"])[lake]
    rings = lake & (np.abs(churn) < 0.18) & (d < 1.4)
    arr[rings] = mix(arr[rings], C("#cfdbe2"), 0.45)
    for _ in range(30):
        bx = 76 + r.gauss(0, 14); by = 100 + r.gauss(0, 5); br = r.uniform(0.8, 2.6)
        b = (np.hypot(XX - bx, (YY - by) * 1.6) < br) & lake
        arr[b] = C("#7d9799"); arr[b & ~np.roll(b, 1, axis=0)] = C("#e8ede9")
    for x, h, w in ((56, 90, 26), (76, 100, 34), (98, 86, 24)):
        plume(arr, rng, x, 100, h, 12, w, "#e8ede9", 0.75, lean=0.12, wisp=0.6)
        plume(arr, rng, x + 6, 96, h * 0.8, 8, w * 0.8, "#cfdbe2", 0.5, lean=0.2, wisp=0.8)
    near = (below(line(rng, 124, ((20, 4), (6, 1.5)))) & ~lake) | (YY > 130)
    shade_mask(arr, rng, near, "#57545e", "#2b2a33", "#15110e", light_from=1, bulge=1, ridges=2, scale=6)
    def post(img): rain(img, r, 70, col="#a39fa3", slant=4, length=(3, 6))
    return done(arr, None, cool=(0.92, 0.96, 0.98), post=post)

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
    """Rolling heather hills under a bright grey sky, a long loch lying silver in the glen, a shaft of light on the far side."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#57545e"), (30, "#7a7680"), (54, "#a39fa3")])
    clouds(arr, rng, 0, 50, "#57545e", cover=0.2, sx=34, sy=6, alpha=0.7, lit="#cfdbe2", light=(96, 30), lit_a=0.5)
    shaft = np.exp(-(((XX - 96) - (YY - 20) * 0.35) / 8) ** 2) * np.clip((YY - 20) / 40, 0, 1)
    far = below(line(rng, 52, ((40, 6), (14, 2))))
    shade_mask(arr, rng, far, "#7d9799", "#587378", "#3d585e", light_from=-1, bulge=1, ridges=1, scale=14, fine=0.4)
    fog_layer(arr, 46, 70, "#a39fa3", 0.4, rng)
    loch = (YY > 70) & (YY < 80 + np.sin(xs * 0.04)[None, :] * 3 + noise1(rng, W, ((14, 1.5),))[None, :])
    water(arr, rng, loch, 70, "#a39fa3", "#587378", refl=0.6, wob=1, darken=0.95, ripples=0.12, rip_col="#cfdbe2")
    left = below(62 + (xs / 144) * 40 + noise1(rng, W, ((24, 4), (8, 1.5)))) & (XX < 80 + (YY - 60) * 1.2)
    right = below(64 + ((W - xs) / 144) * 30 + noise1(rng, W, ((24, 4), (8, 1.5)))) & (XX > 96 - (YY - 64) * 1.6)
    for m_, lt, dk, lf in ((right, "#7e5f6c", "#574660", -1), (left, "#7e5f6c", "#3a3048", 1)):
        shade_mask(arr, rng, m_, lt, dk, "#2b2a33", light_from=lf, bulge=2, ridges=1, scale=14, fine=0.4, tex=4)
        heather = m_ & (noise2(rng, 1.5, 2) > 0.5)
        arr[heather] = mix(arr[heather], C("#a8807a"), 0.3)
        bracken = m_ & (anoise(rng, 10, 4, 2) > 0.6)
        arr[bracken] = mix(arr[bracken], C("#8a6a48"), 0.4)
        rim(arr, m_, "#a39fa3", 0.4)
    near = below(110 + noise1(rng, W, ((30, 4), (8, 1.5))))
    land(arr, rng, near, "#584230", "#2a2019", sx=10, sy=3, tex=0.6)
    grass_tufts(arr, r, near, 160, ["#7e5f6c", "#574660", "#8a6a48", "#584230"], (1, 3), 0.3)
    st = blob(rng, 110, 116, 4, 9, 0.2, 2) & (YY < 124)
    shade_mask(arr, rng, st, "#7a7680", "#3d3b46", "#1c1b22", light_from=-1, bulge=2, ridges=1, scale=2.5)
    arr[:] = mix(arr, arr * np.array([1.3, 1.25, 1.1]), (shaft * 0.45)[..., None])
    return done(arr, shaft * 0.4 + 0.1, cool=(0.96, 0.96, 1.0), tint=(0.5, 0.4, 0.22))

def lava_coast(seed=73):
    """Dusk on a black lava shore: streams of fire wandering down to the sea, steam going up where they meet it in great white clouds."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (30, "#33495f"), (54, "#574660"), (62, "#7e5f6c")])
    clouds(arr, rng, 0, 50, "#243447", cover=0.1, sx=34, sy=4, alpha=0.7)
    hz = 62
    sea = YY > hz
    water(arr, rng, sea, hz, "#33495f", "#10181a", refl=0.5, wob=2, ripples=0.3, rip_col="#6f8ba3")
    cy = np.arange(H, dtype=float)
    coast_x = 40 + (cy - 40) * 0.5 + np.sin(cy * 0.09) * 9 + noise1(rng, H, ((12, 4), (5, 1.5)))
    top_ = 46 + np.clip(xs - 10, 0, None) * 0.28 + np.sin(xs * 0.07) * 5 + noise1(rng, W, ((14, 4), (5, 1.5)))
    land_ = (XX < coast_x[:, None]) & below(top_)
    shade_mask(arr, rng, land_, "#3d3b46", "#1c1b22", "#0b0908", light_from=1, bulge=1, ridges=3, streak=2, fine=0.6)
    rim(arr, land_, "#7a7680", 0.5, side=-1); rim(arr, land_, "#57545e", 0.5)
    surf = sea & ~land_ & (distance_transform_edt(~land_) < 2 + noise2(rng, 2, 2))
    arr[surf] = mix(arr[surf], C("#a9bcbc"), 0.6)
    emit = new_emit()
    flows = np.zeros((H, W), bool); entries = []
    for x0, y_end in ((8, 96), (30, 124)):
        x, y, dx = float(x0), float(top_[x0] + 3), 0.0
        ex = coast_x[y_end]
        while y < y_end and y < H - 1:
            t = (y - top_[x0]) / max(1, y_end - top_[x0])
            dx = dx * 0.85 + r.uniform(-0.6, 0.6)
            y += 0.7; x += (ex - x) / max(1, (y_end - y)) * 0.7 + dx * 0.9 + math.sin(y * 0.15 + x0) * 0.6
            w = 0.5 + t * 1.3
            flows[int(y), max(0, int(x - w)):int(x + w) + 1] = True
            if r.random() < 0.05:
                bx, by = x, y
                for _ in range(r.randint(4, 12)):
                    by += 0.7; bx += r.uniform(-0.6, 1.0)
                    if 0 <= int(by) < H and int(bx) < W: flows[int(by), int(bx)] = True
        entries.append((int(ex), int(y)))
    flows &= land_ | (distance_transform_edt(~land_) < 1)
    lava(emit, flows, np.clip(0.5 + noise2(rng, 1.2, 1) * 0.15 + (XX / 120) * 0.2, 0, 1))
    for ex, ey in entries:
        lava(emit, blob(rng, ex + 2, ey, 4, 1.5, 0.3, 1.5) & ~land_, np.full((H, W), 0.75))
        plume(arr, rng, ex + 4, ey, 80, 5, 30, "#cfdbe2", 0.85, lean=0.35, wisp=0.8)
        plume(arr, rng, ex + 8, ey - 6, 60, 6, 24, "#a39fa3", 0.5, lean=0.5, wisp=1.0)
    glitter(arr, r, 86, 100, 136, "#d9783a", 1, 6, 0.5, 0.6)
    warm = sum(glow(ex, ey, 40, 1.4) for ex, ey in entries) * 1.0 + gaussian_filter(flows.astype(float), 3) * 2
    def post(img): specks(img, r, 24, ["#eea24f", "#d9783a"], area=(20, 70, 100, 130), drift=1)
    return done(arr, warm, cool=(0.82, 0.84, 0.94), tint=(1.0, 0.55, 0.32), emit=emit, post=post)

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
    """Warm dunes to every horizon just after sunset, crest behind crest, the first stars coming out."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (24, "#3a3048"), (46, "#7e5f6c"), (58, "#c99f68")])
    halo(arr, 40, 58, 50, "#e3bf7a", 0.4, 0.5)
    stars(arr, r, 24, 26, ("#a39fa3", "#7a7680"))
    for k in range(7):
        base = 58 + k ** 1.6 * 4.2
        amp = 2 + k * 2.2
        crest = base - amp * (0.5 + 0.5 * np.sin(xs * (0.05 - k * 0.004) + k * 1.7 + noise1(rng, W, ((30, 0.8),))))
        crest = gaussian_filter(crest + noise1(rng, W, ((12, 0.8 + k * 0.3),)), 1.5)
        m = below(crest)
        dxc = gaussian_filter(np.gradient(crest), 2)
        depth = YY - crest[None, :]
        xi = np.clip(XX + depth * 0.9, 0, W - 1).astype(int)
        s = np.tanh(-dxc[xi] * 5)
        tone = 0.45 + s * 0.28 * np.exp(-depth / (14 + k * 4)) - depth / (70 + k * 10) - k * 0.03 + anoise(rng, 10, 1.5, 2) * 0.04
        arr[m] = ramp(np.clip(tone, 0, 1), ["#2a2019", "#36291f", "#584230", "#8a6a48", "#a8845a", "#c99f68"])[m]
        rim(arr, m, "#e3bf7a", 0.6 - k * 0.05)
        if k < 4: fog_layer(arr, base - 6, base + 6, "#a8807a", 0.15, rng)
    warm = glow(40, 58, 160, 0.5) * 0.4
    def post(img): wind(img, r, 18, "#c99f68", (0, 60, W, H), (3, 8), 0.25, dy=-0.1)
    return done(arr, warm, cool=(0.84, 0.82, 0.88), tint=(0.6, 0.42, 0.24), post=post)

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

def moor(seed=77):
    """Black heath going on for ever under fog, a pale moon smothered in it, one dead thorn tree and a peat pool."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (40, "#3d3b46"), (70, "#57545e")])
    moon = (40, 34)
    halo(arr, *moon, 50, "#a39fa3", 0.3)
    disc(arr, *moon, 6, "#7a7680")
    clouds(arr, rng, 10, 60, "#3d3b46", cover=0.1, sx=40, sy=4, alpha=0.6)
    for k, (base, amp, c0, c1) in enumerate(((66, 4, "#3d3b46", "#2b2a33"), (74, 6, "#2b2a33", "#1f1813"), (90, 8, "#2a2019", "#15110e"))):
        m = below(line(rng, base, ((44, amp), (14, amp * 0.3))))
        land(arr, rng, m, c0, c1, sx=14, sy=3, tex=0.6, dark="#15110e", dark_a=0.4)
        hea = m & (noise2(rng, 1.4, 2) > 0.6)
        arr[hea] = mix(arr[hea], C("#3a3048"), 0.5)
        fog_layer(arr, base - 8, base + 14, "#7a7680", 0.45 - k * 0.1, rng)
    pool = blob(rng, 50, 112, 24, 4, 0.2, 3)
    water(arr, rng, pool, 70, "#3d3b46", "#1c1b22", refl=0.8, wob=0.6, darken=0.9, ripples=0.05)
    tx, ty = 104, 104
    arr[ty - 26:ty, tx:tx + 2] = C("#0b0908")
    for d, L, y0 in ((-1, 12, ty - 20), (1, 10, ty - 16), (1, 8, ty - 24), (-1, 6, ty - 12)):
        x = tx + (1 if d > 0 else 0); y = y0
        for k in range(L):
            x += d; y -= r.choice((0, 0, 1))
            arr[y, x] = C("#0b0908")
            if r.random() < 0.3: arr[y - 1, x] = C("#0b0908")
    st = blob(rng, 22, 96, 5, 3, 0.2, 2) & (YY < 98)
    shade_mask(arr, rng, st, "#57545e", "#2b2a33", "#15110e", light_from=-1, bulge=2, ridges=2, scale=2)
    grass_tufts(arr, r, YY > 100, 180, ["#2a2019", "#3a3048", "#36291f"], (1, 3), 0.3)
    fog_layer(arr, 84, 130, "#57545e", 0.3, rng)
    return done(arr, glow(*moon, 120) * 0.1, cool=(0.86, 0.88, 0.94), tint=(0.2, 0.2, 0.25))

def cinder_field(seed=78):
    """Black cinders heaped to the horizon under a red sky, fire spitting far off, embers coming down like snow."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#15110e"), (30, "#2a1311"), (54, "#55211c"), (64, "#742f26")])
    clouds(arr, rng, 0, 56, "#2a1311", cover=0.2, sx=26, sy=6, alpha=0.8, under="#55211c", under_a=0.6)
    emit = new_emit()
    fx = 104
    lava(emit, blob(rng, fx, 60, 3, 2, 0.4, 1.5), np.full((H, W), 0.8))
    plume(arr, rng, fx, 60, 50, 3, 18, "#3a1614", 0.6, lean=-0.3)
    hz = 64
    for k in range(5):
        base = hz + k ** 1.5 * 6
        prof = base - (3 + k * 3) * (0.5 + 0.5 * np.sin(xs * (0.06 - k * 0.006) + k * 2.1 + noise1(rng, W, ((30, 1.2),)))) + noise1(rng, W, ((10, 1.2 + k * 0.6), (4, 0.5)))
        prof = gaussian_filter(prof, 1.2)
        m = below(prof)
        depth = YY - prof[None, :]
        n = noise2(rng, 1.2, 2)
        tone = np.clip(0.4 - depth / (20 + k * 10) + n * 0.15, 0, 1)
        arr[m] = ramp(tone, ["#0b0908", "#15110e", "#1f1813", "#2a2019", "#3a1614"])[m]
        rim(arr, m, "#742f26", 0.7 - k * 0.08)
    hot = (YY > hz) & (noise2(rng, 0.8, 1) > 1.9)
    lava(emit, hot, np.clip(0.3 + (YY - hz) / 140, 0, 1))
    warm = glow(fx, 60, 60) * 0.9 + np.clip((60 - YY) / 60, 0, 1) * 0.0 + gaussian_filter(hot.astype(float), 2) * 2 + 0.2
    def post(img):
        specks(img, r, 120, ["#eea24f", "#d9783a", "#b8532c", "#e3bf7a"], drift=1)
        specks(img, r, 40, ["#3d3b46", "#2b2a33"], area=(0, 0, W, 60), drift=-1)
    return done(arr, warm, cool=(0.78, 0.74, 0.8), tint=(1.0, 0.5, 0.3), emit=emit, post=post)

def peak(seed=79):
    """Close under a jagged horn of rock in hard noon cold, looking up; spindrift pouring off its crest in a high wind."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#10181a"), (40, "#1a2433"), (100, "#4b6680"), (138, "#6f8ba3")])
    mountain(arr, rng, 118, 56, 150, 40, "#4b6680", "#1a2433", light_from=1, mid="#33495f", rough=4, soft=True,
             snow=("#9fb6c8", "#4b6680"), snow_depth=6, skew=0.2)
    prof, m = mountain(arr, rng, 58, 4, 170, 60, "#7d9799", "#10181a", light_from=1, mid="#2c434a", rough=6.5, soft=True,
                       snow=("#cfdbe2", "#4b6680"), snow_depth=5, skew=0.25)
    notch = m & (np.abs(XX - 74 - (YY - 20) * 0.3) < 1.2 + (YY - 20) * 0.05) & (YY > 20) & (YY < 70)
    arr[notch] = mix(arr[notch], C("#10181a"), 0.6)
    rim(arr, m, "#e8ede9", 0.6, side=-1)
    for x in (58, 66):
        y0 = prof[x]
        sp = (XX > x) & (np.abs(YY - y0 + 1 - (XX - x) * 0.14 - noise2(rng, 4, 2) * 2) < 1 + (XX - x) * 0.13)
        a = np.clip(0.8 - (XX - x) / 80, 0, 1) * np.clip(0.5 + anoise(rng, 8, 2, 2) * 0.7, 0, 1)
        arr[:] = mix(arr, C("#e8ede9"), (sp * a * 0.75)[..., None])
    near = below(116 + noise1(rng, W, ((16, 4), (5, 1.5))) - (xs - 72) * 0.25)
    n = anoise(rng, 12, 3, 2)
    arr[near] = ramp(np.clip(0.6 + n * 0.15 - (YY - 110) / 80, 0, 1), ["#33495f", "#6f8ba3", "#9fb6c8", "#cfdbe2"])[near]
    rim(arr, near, "#e8ede9", 0.6)
    def post(img):
        wind(img, r, 60, "#cfdbe2", (0, 0, W, H), (5, 16), 0.4, dy=0.1)
        specks(img, r, 80, ["#e8ede9", "#cfdbe2"], drift=1)
    return done(arr, None, cool=(0.92, 0.96, 1.04))

def ice_sheet(seed=80):
    """Flat ice to the end of the world at night, wind-carved and faintly green under the aurora."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#10181a"), (50, "#17242a"), (70, "#203239")])
    stars(arr, r, 80, 68)
    au = np.zeros((H, W))
    for k, (y0, amp, ph) in enumerate(((22, 8, 0.0), (32, 6, 1.7), (16, 5, 3.1))):
        cy = y0 + np.sin(XX * 0.05 + ph) * amp + noise2(rng, 8, 2) * 3
        curtain = np.clip(1 - (YY - cy) / 26, 0, 1) * (YY > cy) * np.clip(0.5 + anoise(rng, 1.5, 14, 2) * 0.8, 0, 1.2)
        au = np.maximum(au, curtain * (1 - k * 0.25))
    arr[:] = mix(arr, ramp(np.clip(au, 0, 1), ["#203239", "#2a3d31", "#3a5241", "#4c6440", "#86995f"]), (np.clip(au, 0, 1) * 0.65)[..., None])
    hz = 72
    g = YY > hz
    t = np.clip((YY - hz) / 66, 0, 1)
    n = anoise(rng, 30, 2.5, 3)
    sas = np.sin(YY * (1.2 - t * 0.7) + n * 3 + XX * 0.03)
    arr[g] = ramp(np.clip(0.62 + n * 0.1 + sas * 0.07 - t * 0.25, 0, 1), ["#203239", "#2c434a", "#3d585e", "#587378", "#7d9799", "#a9bcbc"])[g]
    glowr = g & (YY < hz + 40)
    arr[glowr] = mix(arr[glowr], C("#4c6440"), (np.clip(1 - (YY[glowr] - hz) / 40, 0, 1) * 0.3)[..., None])
    for k in range(3):
        y = hz + 8 + k * 16 + k * k * 4
        rl = y + noise1(rng, W, ((10, 1.5 + k), (4, 0.6)))
        hgt = (1.2 + k * 1.6) * np.clip(noise1(rng, W, ((7, 1.0), (3, 0.5))) + 0.3, 0, 1.4)
        ext = (noise1(rng, W, ((18, 1),)) > -0.1)
        top = rl - hgt * ext
        rid = (YY >= top[None, :]) & (YY < rl[None, :]) & ext[None, :]
        arr[rid] = mix(arr[rid], C("#a9bcbc"), 0.6)
        sh = (YY >= rl[None, :]) & (YY < rl[None, :] + 1 + k) & ext[None, :]
        arr[sh] = mix(arr[sh], C("#17242a"), 0.5)
    def post(img): wind(img, r, 24, "#a9bcbc", (0, hz, W, H), (6, 14), 0.25, dy=0.0)
    return done(arr, None, cool=(0.9, 0.94, 1.0), post=post)

def thicket(seed=81):
    """A tangle of thorn and bramble too thick to walk into, low gold light catching in it, berries in the dark."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#36291f"), (50, "#8a6a48"), (80, "#584230"), (138, "#15110e")])
    sun = (88, 52)
    halo(arr, *sun, 40, "#e3bf7a", 0.5)
    for layer, (n, col, wd) in enumerate(((40, "#584230", 1), (50, "#36291f", 1), (40, "#1f1813", 2), (26, "#0b0908", 2))):
        for _ in range(n):
            x = r.uniform(-20, W + 20); y = r.uniform(40, H + 10); ang = r.uniform(-2.6, -0.5); L = r.uniform(20, 70)
            curv = r.uniform(-0.03, 0.03)
            for k in range(int(L)):
                ang += curv
                x += math.cos(ang); y += math.sin(ang)
                for w in range(wd):
                    if 0 <= int(x) + w < W and 0 <= int(y) < H: arr[int(y), int(x) + w] = C(col)
                if r.random() < 0.06 and 0 <= int(y) < H:
                    for j in range(3):
                        px = int(x) + j * r.choice((-1, 1))
                        if 0 <= px < W: arr[int(y) - j // 2, px] = C(col)
        leaves = (noise2(rng, 2 + layer * 0.5, 2) > 1.0 - layer * 0.1) & (YY > 30 - layer * 4)
        arr[leaves] = mix(arr, ramp(noise2(rng, 1.4, 1) * 0.3 + 0.4, ["#121a15", "#1f2e25", "#2a3d31", "#4c6440"]), 0.8 - layer * 0.1)[leaves] \
            if layer < 3 else mix(arr, C("#121a15"), 0.9)[leaves]
        if layer < 2: fog_layer(arr, 30, 110, "#a8845a", 0.2, rng)
    for _ in range(22):
        y, x = r.randint(60, 130), r.randint(4, W - 4)
        arr[y, x] = C("#742f26"); arr[y, x + 1] = C("#55211c")
        if r.random() < 0.5: arr[y + 1, x] = C("#3a1614")
    warm = glow(*sun, 70) * 0.7
    def post(img): specks(img, r, 18, ["#e3bf7a", "#c99f68"], area=(50, 30, 120, 80))
    return done(arr, warm, cool=(0.76, 0.8, 0.82), tint=(0.8, 0.55, 0.28), post=post)

def badlands(seed=82):
    """Bare clay hills worn smooth into rounded spurs, banded in uneven layers of grey, buff and rust, the last sun on their crests."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (30, "#574660"), (52, "#a8807a"), (60, "#c99f68")])
    sun = (124, 56)
    halo(arr, *sun, 40, "#e3bf7a", 0.4, 0.6)
    clouds(arr, rng, 4, 44, "#574660", cover=-0.1, sx=40, sy=3, alpha=0.6, lit="#e3bf7a", light=sun)
    pal = [C(c) for c in ("#7a7680", "#a8845a", "#8a6a48", "#a39fa3", "#7e5f6c", "#6e533a", "#a8807a")]
    rows = [(66, 10, 0.35), (86, 18, 0.2), (110, 24, 0.08), (138, 28, 0.0)]
    for k, (base, amp, haze) in enumerate(rows):
        bumps = np.zeros(W); x = r.uniform(-20, 0)
        while x < W + 20:
            w = r.uniform(9, 20) * (1 + k * 0.3); h = amp * r.uniform(0.5, 1.2)
            bumps = np.maximum(bumps, h * np.clip(1 - ((xs - x) / w) ** 2, 0, 1) ** 0.6)
            x += w * r.uniform(0.7, 1.3)
        prof = gaussian_filter(base - bumps + noise1(rng, W, ((6, 0.8), (3, 0.3))), 1.0)
        m = below(prof)
        d = YY - prof[None, :]
        warpb = YY + anoise(rng, 30, 6, 2) * (2 + k) + d * 0.15
        th = 2.5 + k * 1.2
        idx = np.floor(warpb / th + anoise(rng, 40, 10, 1) * 0.6).astype(int)
        bandc = np.stack([pal[(i * 3 + 1) % len(pal)] for i in range(64)])[np.mod(idx, 64)]
        relief = gaussian_filter(anoise(rng, 6, 10, 2), 1.5)
        lit = np.clip(0.85 + relief * 0.12 - d / (16 + k * 7) - (XX - sun[0]) / 600, 0.25, 1)
        col = bandc * lit[..., None] * 1.05
        arr[m] = col[m]
        rim(arr, m, "#e3bf7a", 0.5)
        fog_layer(arr, base - 8, base + 10, "#a8807a", haze, rng)
    warm = glow(*sun, 160, 0.5) * 0.45
    return done(arr, warm, cool=(0.84, 0.84, 0.92), tint=(0.6, 0.42, 0.24))

def wind_gap(seed=83):
    """A notch in a long ridge where all the weather goes through: cloud pouring over it, grass laid flat."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (40, "#4b6680"), (66, "#9fb6c8")])
    halo(arr, 72, 64, 40, "#e8ede9", 0.4, 0.6)
    clouds(arr, rng, 0, 50, "#33495f", cover=0.1, sx=40, sy=4, alpha=0.8, lit="#9fb6c8", light=(72, 64))
    ridge = 40 + np.clip(np.abs(xs - 72) - 10, 0, None) ** 0.8 * -1.0 + 26 * np.exp(-((xs - 72) / 12) ** 2) + noise1(rng, W, ((14, 3), (5, 1)))
    ridge = np.clip(ridge, 6, None)
    rm = below(ridge)
    shade_mask(arr, rng, rm, "#4b6680", "#243447", "#10181a", light_from=-1, bulge=2.5, ridges=0.5, fine=0.3, streak=2.5, scale=14, tex=3)
    bandw = rm & (np.sin((YY + anoise(rng, 30, 6, 2) * 4) * 0.45 + anoise(rng, 40, 10, 1) * 1.5) > 0.7)
    arr[bandw] = mix(arr[bandw], C("#33495f"), 0.35)
    rim(arr, rm, "#9fb6c8", 0.5)
    for k in range(3):
        plume(arr, rng, 72 + k * 6, 66 + k * 2, 30, 6, 18, "#cfdbe2", 0.55, lean=0.0, curve=0.6)
    cl = (np.abs(YY - (66 + (XX - 72) * 0.25)) < 5 + np.clip(XX - 72, 0, None) * 0.15 + noise2(rng, 3, 2) * 2) & (XX > 60)
    a = np.clip(1 - (XX - 60) / 84, 0, 1)
    arr[cl] = mix(arr[cl], C("#cfdbe2"), (a[cl] * 0.5)[..., None])
    g = below(line(rng, 100, ((30, 4), (9, 1.5))))
    land(arr, rng, g, "#3a5241", "#16211b", sx=6, sy=3, tex=0.5)
    for _ in range(500):
        x = r.uniform(0, W); y = r.uniform(100, H); L = int(2 + (y - 100) / 10)
        c = C(r.choice(["#4c6440", "#3a5241", "#66804f", "#2a3d31"]))
        for k in range(L):
            px, py = int(x + k * 0.9), int(y - k * 0.45)
            if 0 <= px < W and 0 <= py < H and g[py, px]: arr[py, px] = c
    def post(img):
        wind(img, r, 50, "#cfdbe2", (0, 20, W, 130), (8, 20), 0.35, dy=0.1)
        birds(img, r, 2, "#1a2433", (90, 30, 120, 50))
    return done(arr, glow(72, 64, 80) * 0.15, cool=(0.88, 0.92, 0.98), tint=(0.3, 0.3, 0.25), post=post)

def ice_floe(seed=84):
    """Rounded, broken plates of sea ice drifting apart on black water in the arctic dusk, snow on them, blue in their sides."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (30, "#33495f"), (50, "#7e5f6c"), (56, "#a8807a")])
    clouds(arr, rng, 0, 46, "#243447", cover=0.2, sx=40, sy=4, alpha=0.8, lit="#a8807a", light=(40, 56))
    hz = 56
    sea = YY > hz
    water(arr, rng, sea, hz, "#243447", "#0b0908", refl=0.55, wob=1.5, darken=0.8, ripples=0.12)
    glitter(arr, r, 40, hz + 1, 80, "#c99f68", 1, 5, 0.5, 0.6)
    gap, cid, g = ground_polys(rng, hz, spacing=0.55, K=30, warp=0.3, zmax=12, jitter=1.2)
    dy = np.maximum(YY - hz, 0.5)
    keep = (cid * 7919 % 9) < 7
    raw = (g & keep & (gap > 0.8 + dy * 0.04)).astype(float)
    ice = gaussian_filter(raw + noise2(rng, 1.5, 2) * 0.15, 1.2) > 0.5
    ice &= g
    thick = np.clip(dy * 0.07, 1, 5).astype(int)
    side = np.zeros((H, W), bool)
    for k in range(1, 6):
        side |= np.roll(ice, k, axis=0) & (k <= thick)
    side &= ~ice & g
    arr[side] = ramp(np.clip(0.5 + noise2(rng, 1.5, 2)[side] * 0.2, 0, 1), ["#1a2433", "#33495f", "#4b6680"])
    dist = distance_transform_edt(ice)
    hump = np.clip(dist / (2 + dy * 0.12), 0, 1)
    n = noise2(rng, 2.5, 2)
    tone = np.clip(0.35 + hump * 0.35 + n * 0.12 + ((cid % 4) / 4) * 0.1 - dy / 260, 0, 1)
    arr[ice] = ramp(tone, ["#33495f", "#4b6680", "#6f8ba3", "#9fb6c8", "#cfdbe2"])[ice]
    rim(arr, ice, "#e8ede9", 0.45)
    west = ice & (XX < 70) & (hump < 0.5)
    arr[west] = mix(arr[west], C("#a8807a"), 0.2)
    warm = glow(40, 56, 100, 0.5) * 0.3
    return done(arr, warm, cool=(0.88, 0.92, 1.0), tint=(0.5, 0.36, 0.3))

def shoal(seed=85):
    """Sand banks just under clear water in a morning sea mist, small waves breaking along their edge, gulls."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#587378"), (40, "#a9bcbc"), (60, "#cfdbe2")])
    halo(arr, 30, 30, 50, "#f4dca0", 0.3)
    hz = 58
    sea = YY > hz
    t = np.clip((YY - hz) / 80, 0, 1)
    water(arr, rng, sea, hz, "#7d9799", "#2c434a", refl=0.4, wob=1.5, ripples=0.25, rip_col="#a9bcbc")
    sand = sea & (anoise(rng, 26, 4, 3) > 0.25 - t * 0.2)
    depth = np.clip(distance_transform_edt(sand) / 10, 0, 1)
    under = ramp(0.3 + depth * 0.5, ["#3d585e", "#587378", "#7d9799", "#a8845a"])
    arr[sand] = mix(arr, under, (0.35 + 0.4 * t)[..., None])[sand]
    bar = sand & (depth > 0.8) & (t > 0.35)
    arr[bar] = mix(arr[bar], C("#a8845a"), 0.45)
    brk = sea & (distance_transform_edt(~sand) < 1.2 + t * 2) & ~sand & (noise2(rng, 1.4, 1) > -0.4)
    arr[brk] = mix(arr[brk], C("#e8ede9"), 0.65)
    fog_layer(arr, 40, 96, "#cfdbe2", 0.55, rng)
    def post(img): birds(img, r, 6, "#3d585e", (20, 20, 120, 56))
    return done(arr, glow(30, 30, 140) * 0.25, cool=(0.86, 0.92, 0.92), tint=(0.4, 0.36, 0.25), post=post)

def fen(seed=86):
    """Wet sedge and tussock, black peat pools and a few birches, a low red sun going down in the haze."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#2c434a"), (30, "#587378"), (52, "#a8807a"), (60, "#c99f68")])
    sun = (46, 58)
    halo(arr, *sun, 40, "#e3bf7a", 0.5, 0.6)
    disc(arr, *sun, 5, "#eea24f")
    hz = 62
    tl = treeline(rng, line(rng, hz, ((30, 1.5),)), 6, "round", (2, 5))
    arr[below(tl) & (YY <= hz)] = C("#2c434a")
    g = YY > hz
    land(arr, rng, g, "#4c6440", "#2a2019", sx=10, sy=3, tex=0.6, dark="#36291f", dark_a=0.5)
    pools = g & (anoise(rng, 14, 2.5, 3) > 0.6 - (YY - hz) * 0.004)
    water(arr, rng, pools, hz, "#a8807a", "#2c434a", refl=0.8, wob=0.6, darken=0.85, ripples=0.05)
    for _ in range(80):                             # tussocks
        y = r.uniform(hz + 2, H); x = r.uniform(0, W)
        if pools[int(y), int(x)]: continue
        s = 0.6 + (y - hz) / 76 * 4
        broadleaf(arr, rng, x, y - s * 0.4, s * 1.4, s * 0.7, "#2a2019", "#584230", "#86995f", light_from=-1, rough=0.5)
    for x, yb, h in ((100, 76, 30), (112, 80, 38), (122, 74, 26), (20, 70, 18)):
        for k in range(h):
            y = yb - k; xx = x + int(math.sin(k * 0.1) * 1.2)
            arr[y, xx] = C("#a39fa3") if k % 5 else C("#1c1b22")
        broadleaf(arr, rng, x, yb - h, h * 0.28, h * 0.22, "#1f2e25", "#3a5241", "#86995f", light_from=-1, rough=0.6)
    glitter(arr, r, 46, hz + 1, 84, "#eea24f", 1, 3, 0.4, 0.6)
    fog_layer(arr, 54, 80, "#a8807a", 0.3, rng)
    warm = glow(*sun, 140, 0.5) * 0.55
    def post(img): specks(img, r, 14, ["#e3bf7a"], area=(10, 60, 130, 110))
    return done(arr, warm, cool=(0.84, 0.88, 0.9), tint=(0.7, 0.44, 0.24), post=post)

def hill(seed=87):
    """A lone hill with a long shoulder and a steep side, rocks breaking through the turf, a path winding up to a single tree."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#33495f"), (40, "#6f8ba3"), (76, "#a9bcbc")])
    sun = (116, 24)
    halo(arr, *sun, 40, "#f4dca0", 0.3)
    clouds(arr, rng, 6, 60, "#cfdbe2", cover=-0.1, sx=22, sy=8, alpha=0.7, lit="#f4dca0", light=sun, under="#6f8ba3", under_a=0.6)
    arr[below(line(rng, 86, ((40, 3), (12, 1))))] = C("#3d585e")
    left = np.clip(80 - xs, 0, None) / 80; right = np.clip(xs - 80, 0, None) / 64
    prof = 50 + left ** 1.25 * 58 + right ** 0.9 * 34 - np.exp(-((xs - 40) / 14) ** 2) * 6 + noise1(rng, W, ((12, 1.4), (4, 0.5)))
    prof = gaussian_filter(prof, 2)
    hm = below(prof)
    shade_mask(arr, rng, hm, "#4c6440", "#2a3d31", "#16211b", light_from=1, bulge=2.5, ridges=2, scale=8, fine=0.5)
    shadow = hm & (anoise(rng, 30, 10, 2) > 0.5)
    arr[shadow] = mix(arr[shadow], C("#16211b"), 0.4)
    rim(arr, hm, "#86995f", 0.5)
    for _ in range(14):                             # rock breaking through the turf
        x = r.uniform(30, 136); y = prof[int(x)] + r.uniform(3, 30); s = r.uniform(1.2, 3.5)
        st = blob(rng, x, y, s * 1.4, s * 0.8, 0.3, 1.5) & hm
        shade_mask(arr, rng, st, "#7a7680", "#57545e", "#2b2a33", light_from=1, bulge=2, ridges=1, scale=2)
    t = np.clip((YY - prof[80]) / (130 - prof[80]), 0, 1)
    pc = 80 + np.sin(t * 7) * (3 + t * 14) - t * 10
    path = hm & (np.abs(XX - pc) < 0.4 + t * 1.6) & (YY > prof[80] + 2)
    arr[path] = mix(arr[path], C("#6e533a"), 0.75)
    tx, ty = 82, int(prof[82]) + 1
    arr[ty - 10:ty, tx:tx + 2] = C("#1f1813")
    broadleaf(arr, rng, tx + 1, ty - 14, 9, 7, "#121a15", "#2a3d31", "#4c6440", light_from=1, rough=0.35)
    g = below(line(rng, 124, ((30, 3),)))
    land(arr, rng, g, "#2a3d31", "#16211b", sx=10, sy=3, tex=0.5)
    grass_tufts(arr, r, g, 140, ["#3a5241", "#4c6440", "#2a3d31"], (1, 3), 0.3)
    warm = glow(*sun, 170) * 0.3
    def post(img): birds(img, r, 2, "#1a2433", (30, 30, 60, 44))
    return done(arr, warm, cool=(0.84, 0.9, 0.94), tint=(0.5, 0.45, 0.25), post=post)

def meadow(seed=88):
    """A long-grass meadow at dusk thick with flowers going grey in the half-light, and the fireflies coming out."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (30, "#33495f"), (56, "#7e5f6c"), (64, "#a8807a")])
    halo(arr, 100, 64, 40, "#e3bf7a", 0.3, 0.5)
    tl = treeline(rng, line(rng, 66, ((30, 2),)), 14, "round", (3, 7))
    arr[below(tl) & (YY <= 68)] = C("#16211b")
    g = YY > 66
    n = anoise(rng, 16, 2, 3)
    arr[g] = ramp(np.clip(0.4 + n * 0.15 + (YY - 66) / 200, 0, 1), ["#16211b", "#1f2e25", "#2a3d31", "#3a5241"])[g]
    fog_layer(arr, 60, 80, "#7e5f6c", 0.35, rng)
    for _ in range(900):
        y = r.uniform(68, H); x = r.uniform(0, W); L = int(1 + (y - 66) / 12)
        c = C(r.choice(["#2a3d31", "#3a5241", "#4c6440", "#1f2e25"]))
        for k in range(L):
            px, py = int(x + k * 0.2), int(y - k)
            if 0 <= px < W and 0 <= py < H: arr[py, px] = c
    fl = ["#a8807a", "#7e5f6c", "#a39fa3", "#cfdbe2", "#c99f68", "#574660"]
    for _ in range(260):
        y = 68 + r.random() ** 0.8 * 70; x = r.uniform(0, W); s = 0 if y < 96 else 1
        c = C(r.choice(fl))
        arr[int(y), int(x)] = c
        if s and int(x) + 1 < W: arr[int(y), int(x) + 1] = c; arr[int(y) - 1, int(x)] = mix(c, C("#fbefcf"), 0.2)
    warm = glow(100, 64, 120, 0.5) * 0.3
    def post(img):
        specks(img, r, 40, ["#e3bf7a", "#f4dca0", "#c99f68"], area=(0, 50, W, 130))
    return done(arr, warm, cool=(0.84, 0.88, 0.94), tint=(0.5, 0.36, 0.24), post=post)

def desert(seed=89):
    """Hot stony desert late in the day: dunes banked against a lone rock, the sun swollen in the haze, the air shaking."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#463426"), (34, "#8a6a48"), (64, "#c99f68"), (72, "#e3bf7a")])
    sun = (36, 40)
    halo(arr, *sun, 50, "#f4dca0", 0.45)
    disc(arr, *sun, 8, "#f4dca0")
    hz = 72
    far = below(line(rng, 70, ((40, 2), (12, 0.8))))
    arr[far & (YY <= hz + 2)] = C("#a8845a")
    rk = below(46 + np.abs(xs - 104) ** 1.5 * 0.06 + noise1(rng, W, ((8, 2), (3, 0.8)))) & (np.abs(XX - 104) < 22 + (YY - 46) * 0.4) & (YY < 84)
    shade_mask(arr, rng, rk, "#a8845a", "#6e533a", "#36291f", light_from=-1, strata=2, streak=4, ridges=1.5, fine=0.5)
    for k in range(4):
        base = 76 + k ** 1.5 * 9
        crest = base - (3 + k * 4) * (0.5 + 0.5 * np.sin(xs * (0.045 - k * 0.006) + k * 2.4)) + noise1(rng, W, ((14, 1 + k * 0.4),))
        crest = gaussian_filter(crest, 1.5)
        m = below(crest)
        depth = YY - crest[None, :]
        dxc = gaussian_filter(np.gradient(crest), 2)
        xi = np.clip(XX - depth * 0.9, 0, W - 1).astype(int)
        s = np.tanh(-dxc[xi] * 5)
        tone = 0.6 + s * 0.25 * np.exp(-depth / (12 + k * 5)) - depth / (80 + k * 20) + anoise(rng, 12, 1.5, 2) * 0.04
        arr[m] = ramp(np.clip(tone, 0, 1), ["#463426", "#6e533a", "#8a6a48", "#a8845a", "#c99f68", "#e3bf7a"])[m]
        rim(arr, m, "#f4dca0", 0.4)
    shimmer = (np.abs(YY - hz - 2) < 6) & (np.sin(XX * 1.1 + YY * 2.7) > 0.7)
    arr[shimmer] = mix(arr[shimmer], C("#e3bf7a"), 0.35)
    warm = glow(*sun, 160) * 0.5 + 0.1
    def post(img): wind(img, r, 16, "#e3bf7a", (0, 60, W, 110), (4, 10), 0.25)
    return done(arr, warm, cool=(0.82, 0.8, 0.82), tint=(0.5, 0.38, 0.2), post=post)

def mangrove(seed=90):
    """Mangroves standing on their arched roots over still brown water in a warm, close dusk, fireflies in the roots."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#203239"), (30, "#3d585e"), (56, "#7d9799"), (64, "#a8807a")])
    halo(arr, 60, 62, 40, "#e3bf7a", 0.3, 0.5)
    hz = 66
    far = treeline(rng, line(rng, hz, ((30, 2),)), 12, "round", (3, 6))
    arr[below(far) & (YY <= hz)] = C("#2c434a")
    fog_layer(arr, 52, 72, "#7d9799", 0.4, rng)
    wat = YY > hz
    for tx, ty, s in ((30, 82, 1.3), (96, 78, 1.0), (126, 90, 1.5), (60, 92, 0.8), (8, 96, 1.2)):
        cy = ty - 26 * s
        for k in range(int(9 * s)):                 # arched prop roots
            x0 = tx + r.uniform(-14, 14) * s; spread = (x0 - tx)
            for j in range(40):
                u = j / 39
                px = tx + spread * u; py = cy + 18 * s + (ty - cy - 18 * s) * u - math.sin(u * math.pi) * 6 * s * 0
                py = (ty - 18 * s * (1 - u) ** 2) if True else py
                py = int(round(ty - (1 - u) * 18 * s + math.sin(u * math.pi) * -4 * s)); px = int(round(px))
                if 0 <= px < W and 0 <= py < H: arr[py, px] = C("#1f1813")
        arr[int(cy):int(ty - 16 * s), int(tx):int(tx + 2 * s + 1)] = C("#1f1813")
        broadleaf(arr, rng, tx, cy - 4 * s, 18 * s, 10 * s, "#121a15", "#1f2e25", "#3a5241", light_from=-1, rough=0.45)
    src = arr.copy()
    water(arr, rng, wat, hz, "#584230", "#203239", refl=0.8, wob=0.8, darken=0.75, ripples=0.08)
    roots = (src.sum(-1) < 120) & wat
    arr[roots] = src[roots]
    warm = glow(60, 62, 120, 0.5) * 0.35
    def post(img): specks(img, r, 30, ["#e3bf7a", "#f4dca0", "#86995f"], area=(0, 60, W, 120))
    return done(arr, warm, cool=(0.82, 0.88, 0.88), tint=(0.6, 0.45, 0.25), post=post)

def stone_towers(seed=91):
    """A forest of stone pillars rising out of cloud, worn and leaning, pines clinging to their crowns, a gale in the mist."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#3d585e"), (40, "#7d9799"), (80, "#a9bcbc")])
    towers = [(14, 52, 5, 8), (38, 42, 6, 9), (60, 58, 4, 6), (98, 40, 5, 8), (122, 50, 4, 7), (140, 60, 4, 6),
              (26, 22, 8, 13), (78, 14, 10, 15), (124, 26, 8, 12)]
    for i, (x, top, wt, wb) in enumerate(towers):
        near = i >= 6
        m = spire_mask(rng, x, top, 140, wt, wb, bend=r.uniform(-3, 3), wob=1.6, round_top=3)
        cols = ("#3d585e", "#2c434a", "#17242a") if near else ("#7d9799", "#587378", "#3d585e")
        shade_mask(arr, rng, m, *cols, light_from=-1, streak=8, strata=2.5, ridges=1.5, fine=0.6, bulge=1.5)
        for j in range(int(wt * 1.4)):
            px = x + r.uniform(-wt, wt); h = r.uniform(4, 8) * (1.4 if near else 0.9)
            conifer(arr, r, px, top + 3 + abs(px - x) * 0.4, h, "#16211b" if near else "#3d585e", w=h * 0.34)
        if i == 5: fog_layer(arr, 46, 138, "#cfdbe2", 0.55, rng)
        if i < 6 and i % 2: fog_layer(arr, 60, 138, "#a9bcbc", 0.25, rng)
    clouds(arr, rng, 80, 138, "#cfdbe2", cover=0.2, sx=34, sy=4, alpha=0.6, lit="#e8ede9", light=(20, 40))
    def post(img):
        wind(img, r, 40, "#cfdbe2", (0, 0, W, H), (8, 20), 0.35, dy=0.05)
        birds(img, r, 2, "#2c434a", (50, 20, 70, 34))
    return done(arr, None, cool=(0.86, 0.92, 0.94), post=post)

def high_desert(seed=92):
    """Mesa country under a breaking storm: rain hanging from the cloud, the low sun striking one dusty terracotta butte."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (30, "#2b2a33"), (58, "#57545e"), (70, "#a8807a")])
    clouds(arr, rng, 0, 56, "#1c1b22", cover=0.45, sx=30, sy=6, alpha=0.9, lit="#7a7680", light=(10, 70))
    for x in range(54, 120):
        a = 0.3 * (0.5 + 0.5 * math.sin(x * 0.5)) * np.clip(1 - abs(x - 86) / 34, 0, 1)
        arr[30:76, x] = mix(arr[30:76, x], C("#3d3b46"), a)
    for cx, top, hw, lit in ((40, 50, 26, True), (118, 58, 14, False), (86, 62, 8, False)):
        tp = top + noise1(rng, W, ((10, 1), (4, 0.4)))
        m = (np.abs(XX - cx) < hw + (YY - top) * 0.5 + noise2(rng, 2, 2)) & below(tp) & (YY < 78)
        if lit:
            shade_mask(arr, rng, m, "#a8807a", "#7e5f6c", "#2a2019", light_from=-1, strata=3, streak=5, ridges=1, fine=0.5)
            arr[m] = mix(arr[m], C("#8e3a22"), 0.22)
            rim(arr, m, "#c99f68", 0.5)
        else:
            shade_mask(arr, rng, m, "#584230", "#36291f", "#1c1b22", light_from=-1, strata=2, streak=4, ridges=1, fine=0.5)
            arr[m] = mix(arr[m], C("#55211c"), 0.2)
    hz = 76
    g = below(line(rng, hz, ((30, 1.5),)))
    land(arr, rng, g, "#6e533a", "#2a2019", sx=14, sy=3, tex=0.6, dark="#36291f", dark_a=0.4)
    for _ in range(40):
        y = r.uniform(80, H); x = r.uniform(0, W); s = 0.6 + (y - 76) / 60 * 3
        broadleaf(arr, rng, x, y, s * 1.2, s * 0.7, "#1f2e25", "#3a5241", "#4c6440", light_from=-1, rough=0.5)
    for x, y in ((24, 118), (112, 108)):
        for k in range(10):
            a = -math.pi / 2 + (k - 4.5) * 0.25
            for j in range(7):
                arr[int(y + math.sin(a) * j), int(x + math.cos(a) * j)] = C("#3a5241")
        arr[y:y + 6, x] = C("#1f1813")
    warm = glow(30, 60, 70) * 0.5
    def post(img): rain(img, r, 70, col="#57545e", slant=6, length=(3, 6))
    return done(arr, warm, cool=(0.84, 0.84, 0.9), tint=(0.6, 0.42, 0.24), post=post)

def lagoon(seed=93):
    """A ring of reef with the surf on it, a still lagoon inside, muted turquoise over sand, palms on a cay in the evening."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (24, "#4b6680"), (44, "#a8807a"), (52, "#c99f68")])
    sun = (30, 50)
    halo(arr, *sun, 40, "#f4dca0", 0.4, 0.5)
    clouds(arr, rng, 4, 42, "#4b6680", cover=-0.1, sx=40, sy=3, alpha=0.6, lit="#e3bf7a", light=sun)
    hz = 52
    sea = YY > hz
    water(arr, rng, sea, hz, "#33495f", "#1a2433", refl=0.5, wob=1.5, ripples=0.2)
    d = np.hypot((XX - 76) / 90, (YY - 94) / 34)
    ring = (np.abs(d - 1) < 0.06 + noise2(rng, 2, 2) * 0.02) & sea
    arr[ring] = mix(arr[ring], C("#cfdbe2"), 0.75)
    reefsh = (np.abs(d - 1) < 0.14) & ~ring & sea
    arr[reefsh] = mix(arr[reefsh], C("#7d9799"), 0.4)
    inner = (d < 0.94) & sea
    tt = np.clip((YY - 60) / 78, 0, 1)
    turq = ramp(np.clip(0.55 + anoise(rng, 20, 3, 2) * 0.15 + (1 - d) * 0.2 - tt * 0.15, 0, 1), ["#2c434a", "#3d585e", "#587378", "#7d9799", "#a9bcbc"])
    arr[inner] = mix(arr[inner], turq[inner], 0.75)
    water(arr, rng, inner, hz, "#587378", "#3d585e", refl=0.35, wob=0.6, darken=0.95, ripples=0.05)
    glitter(arr, r, 30, hz + 1, 100, "#f4dca0", 1, 6, 0.5, 0.6)
    cay = blob(rng, 104, 112, 30, 6, 0.25, 5) & (YY < 113 + noise2(rng, 3, 2) * 1.5)
    shallow = blob(rng, 104, 113, 42, 10, 0.2, 5) & ~cay & inner
    arr[shallow] = mix(arr[shallow], C("#a9bcbc"), 0.3)
    land(arr, rng, cay, "#c99f68", "#8a6a48", sx=10, sy=2, tex=0.5)
    for x, h, lean in ((96, 30, 0.25), (108, 38, -0.12), (118, 24, 0.35)):
        palm(arr, r, x, 112, h, lean=lean, col="#15110e", frond="#16211b", lit="#3a5241")
    warm = glow(*sun, 150, 0.5) * 0.45
    def post(img): birds(img, r, 3, "#243447", (50, 20, 90, 36))
    return done(arr, warm, cool=(0.84, 0.88, 0.94), tint=(0.6, 0.42, 0.24), post=post)

def cavern(seed=94):
    """Inside a great cave, looking out of its mouth at a moonlit valley; a still pool inside, glow-worms on the roof."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (60, "#33495f"), (90, "#4b6680")])
    stars(arr, r, 30, 60)
    moon = (90, 30)
    halo(arr, *moon, 30, "#9fb6c8", 0.35)
    disc(arr, *moon, 4, "#e8ede9", "#cfdbe2")
    mountain(arr, rng, 60, 58, 96, 40, "#4b6680", "#243447", light_from=1, mid="#33495f", rough=2, soft=True,
             snow=("#9fb6c8", "#4b6680"), snow_depth=4)
    fog_layer(arr, 76, 100, "#6f8ba3", 0.5, rng)
    mouth = blob(rng, 72, 70, 44, 40, 0.18, 6)
    rock = ~mouth
    shade_mask(arr, rng, rock, "#2b2a33", "#1c1b22", "#0b0908", light_from=0, light_y=-0.6, bulge=1.5, ridges=4, fine=0.6)
    rim(arr, rock, "#4b6680", 0.5)
    edge = mouth & (distance_transform_edt(mouth) < 3)
    arr[edge] = mix(arr[edge], C("#1c1b22"), 0.5)
    for _ in range(18):                             # stalactites hanging in the mouth
        x = r.uniform(32, 112); ytop = np.nonzero(mouth[:, int(x)])[0]
        if len(ytop) == 0: continue
        y0 = ytop[0]; L = r.randint(4, 14); w = r.uniform(1, 2.5)
        for k in range(L):
            hw = w * (1 - k / L)
            arr[y0 + k, int(x - hw):int(x + hw) + 1] = C("#15110e")
    fl = YY > 110 + noise1(rng, W, ((20, 3),))[None, :]
    shade_mask(arr, rng, fl, "#2b2a33", "#15110e", "#0b0908", light_from=1, bulge=1, ridges=3, fine=0.6)
    pool = blob(rng, 72, 122, 36, 7, 0.15, 4) & fl
    water(arr, rng, pool, 96, "#243447", "#0b0908", refl=0.8, wob=0.6, darken=0.85, ripples=0.05)
    for x in (20, 30, 116, 128):
        L = r.randint(6, 16); yb = 126
        for k in range(L):
            hw = 2.5 * (1 - k / L) + 0.5
            arr[yb - k, int(x - hw):int(x + hw) + 1] = C("#1c1b22")
    def post(img):
        specks(img, r, 40, ["#7d9799", "#a9bcbc", "#9fb6c8"], area=(0, 0, W, 30))
        specks(img, r, 20, ["#7d9799", "#a9bcbc"], area=(0, 0, 30, 80))
        specks(img, r, 20, ["#7d9799", "#a9bcbc"], area=(114, 0, W, 80))
    return done(arr, glow(*moon, 100) * 0.1, cool=(0.88, 0.92, 1.0), tint=(0.1, 0.12, 0.15), post=post)

def dune(seed=95):
    """One tall dune close up, its crest curling over in a soft S, ripples down its face, smaller dunes behind, sand smoking off the top."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#584230"), (40, "#8a6a48"), (80, "#a8845a")])
    sun = (126, 20)
    halo(arr, *sun, 40, "#e3bf7a", 0.35)
    clouds(arr, rng, 4, 50, "#8a6a48", cover=-0.1, sx=40, sy=4, alpha=0.4)
    for k, (base, amp) in enumerate(((70, 4), (78, 7))):     # smaller dunes behind
        cr = gaussian_filter(base - amp * (0.5 + 0.5 * np.sin(xs * 0.06 + k * 2.3)) + noise1(rng, W, ((12, 1),)), 1.5)
        m = below(cr)
        dxc = gaussian_filter(np.gradient(cr), 2); depth = YY - cr[None, :]
        s = np.tanh(-dxc[np.clip(XX + depth * 0.9, 0, W - 1).astype(int)] * 5)
        tone = 0.55 + s * 0.22 * np.exp(-depth / 10) - depth / 80 - (1 - k) * 0.05
        arr[m] = ramp(np.clip(tone, 0, 1), ["#463426", "#6e533a", "#8a6a48", "#a8845a", "#c99f68"])[m]
        rim(arr, m, "#e3bf7a", 0.4)
        fog_layer(arr, base - 6, base + 6, "#a8845a", 0.3, rng)
    px_, py_ = 58, 50
    left = np.clip(px_ - xs, 0, None) / px_; right = np.clip(xs - px_, 0, None) / (W - px_)
    prof = py_ + left ** 1.5 * 74 + right ** 1.25 * 54 + np.sin(xs * 0.05) * 3
    crest = gaussian_filter(prof + noise1(rng, W, ((20, 1.2),)), 4)
    m = below(crest)
    dd = np.clip(YY - crest.min(), 0, None)
    ridge_x = px_ - dd * 0.35 - np.sin(np.clip(dd / 88, 0, 1) * math.pi) * 20 + np.sin(dd * 0.08) * 3 + noise2(rng, 5, 2) * 1.2
    slip = m & (XX < ridge_x)
    depth = YY - crest[None, :]
    n = anoise(rng, 14, 1.5, 3)
    rip = np.sin((YY - crest[None, :] * 0.6) * 1.2 + XX * 0.18 + n * 2.2)
    lit = m & ~slip
    shade = np.clip((XX - ridge_x) / 30, 0, 1)
    arr[lit] = ramp(np.clip(0.55 + shade * 0.2 + rip * 0.1 - depth / 200, 0, 1), ["#584230", "#6e533a", "#8a6a48", "#a8845a", "#c99f68", "#e3bf7a"])[lit]
    arr[slip] = ramp(np.clip(0.45 - depth / 180 + n * 0.05, 0, 1), ["#2a2019", "#36291f", "#463426", "#584230"])[slip]
    edge = slip & ~np.roll(slip, -1, axis=1)
    arr[edge] = mix(arr[edge], C("#f4dca0"), 0.6)
    rim(arr, m, "#f4dca0", 0.6)
    for k in range(4):
        x = int(np.clip(px_ - 6 + k * 12, 0, W - 1))
        plume(arr, rng, x, int(crest[x]) + 1, 14, 2, 9, "#c99f68", 0.4, lean=0.9 - k * 0.1)
    def post(img): wind(img, r, 50, "#c99f68", (0, 0, W, H), (4, 12), 0.3, dy=-0.15)
    return done(arr, glow(*sun, 150) * 0.3, cool=(0.82, 0.8, 0.82), tint=(0.5, 0.38, 0.2), post=post)

def barrens(seed=96):
    """Dried mud to the horizon in curling polygons under a white overcast, a few stones, a dead stump, dust moving low."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#57545e"), (40, "#7a7680"), (64, "#a39fa3")])
    halo(arr, 96, 30, 24, "#cfdbe2", 0.4)
    disc(arr, 96, 30, 4, "#cfdbe2")
    clouds(arr, rng, 0, 60, "#7a7680", cover=0.1, sx=40, sy=5, alpha=0.5)
    hz = 64
    arr[(YY >= hz - 2) & (YY < hz)] = C("#57545e")
    gap, cid, g = ground_polys(rng, hz, spacing=0.22, K=30, warp=0.08, zmax=9, jitter=0.45)
    dy = np.maximum(YY - hz, 1)
    tone = 0.5 + ((cid * 7919 % 7) / 7 - 0.5) * 0.12 + anoise(rng, 20, 3, 2) * 0.08 - dy / 400
    curl = np.clip(1 - gap / (1.5 + dy * 0.04), 0, 1)
    tone = tone + curl * 0.18
    arr[g] = ramp(np.clip(tone, 0, 1), ["#463426", "#584230", "#6e533a", "#8a6a48", "#a39fa3"])[g]
    cr = g & (gap < 0.35 + dy * 0.018)
    arr[cr] = ramp(np.clip(dy[cr] / 74, 0, 1), ["#463426", "#2a2019", "#15110e"])
    for _ in range(22):
        y = r.uniform(70, H); x = r.uniform(0, W); s = 0.6 + (y - 64) / 74 * 3
        st = blob(rng, x, y, s * 1.2, s * 0.7, 0.3, 1.5)
        arr[st] = C("#2b2a33"); arr[st & ~np.roll(st, 1, axis=0)] = C("#7a7680")
    sx, sy = 40, 104
    arr[sy - 12:sy, sx:sx + 3] = C("#36291f"); arr[sy - 12:sy, sx] = C("#584230")
    for k in range(5): arr[sy - 12 - k, sx + 2 + k // 2] = C("#36291f")
    fog_layer(arr, 56, 80, "#a39fa3", 0.4, rng)
    def post(img): wind(img, r, 30, "#a39fa3", (0, 60, W, H), (6, 16), 0.3, dy=0.02)
    return done(arr, None, cool=(0.9, 0.89, 0.88))

def crater(seed=97):
    """A great round crater at night seen from its rim, its far wall pale under the moon, a pool in the floor, a meteor going over."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#0b0908"), (40, "#1c1b22"), (52, "#2b2a33")])
    stars(arr, r, 80, 44)
    moon = (110, 16)
    halo(arr, *moon, 30, "#a39fa3", 0.3)
    disc(arr, *moon, 4, "#e8ede9", "#cfdbe2")
    farrim = 44 + noise1(rng, W, ((14, 1.5), (5, 0.6))) - 5 * np.exp(-((xs - 30) / 24) ** 2)
    floor_top = 74 + (np.abs(xs - 72) / 72) ** 2 * -14 + noise1(rng, W, ((10, 1),))
    wall = below(farrim) & ~below(floor_top)
    d = (YY - farrim[None, :]) / np.maximum(floor_top - farrim, 1)[None, :]
    gul = anoise(rng, 2, 8, 2)
    tone = np.clip(0.6 - d * 0.35 + gul * 0.15 + np.sin(d * 9) * 0.05, 0, 1)
    arr[wall] = ramp(tone, ["#15110e", "#2b2a33", "#3d3b46", "#57545e", "#7a7680"])[wall]
    rim(arr, wall, "#a39fa3", 0.6)
    fl = below(floor_top)
    land(arr, rng, fl, "#1c1b22", "#0b0908", sx=14, sy=3, tex=0.5)
    lake = blob(rng, 70, 84, 24, 4, 0.15, 3)
    water(arr, rng, lake, 70, "#2b2a33", "#0b0908", refl=0.8, wob=0.5, darken=0.9, ripples=0.03)
    nr = below(100 + noise1(rng, W, ((20, 4), (6, 1.5))) + ((xs - 72) / 72) ** 2 * 10)
    shade_mask(arr, rng, nr, "#3d3b46", "#1c1b22", "#0b0908", light_from=1, bulge=1, ridges=3, fine=0.6)
    rim(arr, nr, "#7a7680", 0.6)
    for _ in range(8):
        y = r.uniform(110, H); x = r.uniform(0, W); s = 1 + (y - 100) / 38 * 3
        st = blob(rng, x, y, s * 1.3, s * 0.7, 0.3, 1.5)
        arr[st] = C("#15110e"); arr[st & ~np.roll(st, 1, axis=0)] = C("#57545e")
    def post(img):
        d_ = ImageDraw.Draw(img)
        for k in range(18):
            x, y = 20 + k * 1.6, 10 + k * 0.6
            d_.point((int(x), int(y)), fill=tuple(int(v) for v in mix(C("#2b2a33"), C("#e8ede9"), k / 17)))
    return done(arr, glow(*moon, 150) * 0.1, cool=(0.86, 0.88, 1.0), tint=(0.12, 0.12, 0.16), post=post)

def ledge(seed=98):
    """A narrow shelf high on a cliff face, looking out over a valley full of morning fog, a gust coming up the wall."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (30, "#4b6680"), (60, "#a8807a"), (70, "#c99f68")])
    sun = (100, 66)
    halo(arr, *sun, 50, "#f4dca0", 0.4, 0.6)
    clouds(arr, rng, 6, 50, "#4b6680", cover=-0.1, sx=36, sy=3, alpha=0.5, lit="#e3bf7a", light=sun)
    for px, py, hw in ((96, 56, 30), (136, 50, 24)):
        mountain(arr, rng, px, py, 80, hw, "#7e5f6c", "#33495f", light_from=1, mid="#574660", rough=2, soft=True,
                 snow=("#a8807a", "#4b6680"), snow_depth=3)
    fog_layer(arr, 60, 96, "#cfdbe2", 0.3, rng)
    fogsea = YY > 76 + anoise(rng, 20, 3, 2) * 3
    arr[fogsea] = ramp(np.clip(0.6 + noise2(rng, 5, 2)[fogsea] * 0.2 - (YY[fogsea] - 76) / 120, 0, 1),
                       ["#4b6680", "#6f8ba3", "#9fb6c8", "#cfdbe2"])
    tops = treeline(rng, np.full(W, 82.0) + noise1(rng, W, ((20, 3),)), 6, "conifer", (2, 4))
    tm = below(tops) & (YY < 84) & (XX > 50) & (XX < 110)
    arr[tm] = C("#33495f")
    wall_x = 44 + noise2(rng, 4, 3) * 3 + np.clip(YY - 100, 0, None) * 0.15
    wall = XX < wall_x
    shade_mask(arr, rng, wall, "#584230", "#2a2019", "#0b0908", light_from=1, streak=10, strata=2, ridges=1, fine=0.5, bulge=1)
    rim(arr, wall, "#e3bf7a", 0.6, side=-1)
    shelf = (YY > 112 + (XX - 30) * 0.08 + noise2(rng, 2, 2)) & (XX < 96 + noise2(rng, 3, 2) * 3 - (YY - 112) * 0.6)
    shade_mask(arr, rng, shelf, "#6e533a", "#36291f", "#15110e", light_from=1, strata=2, ridges=2, fine=0.6, bulge=1)
    rim(arr, shelf, "#e3bf7a", 0.7)
    grass_tufts(arr, r, shelf & (YY < 120), 40, ["#3a5241", "#4c6440"], (1, 3), 0.6)
    warm = glow(*sun, 150, 0.6) * 0.5
    def post(img):
        wind(img, r, 30, "#cfdbe2", (40, 30, W, 120), (5, 14), 0.3, dy=-0.2)
        birds(img, r, 2, "#243447", (70, 50, 110, 70))
    return done(arr, warm, cool=(0.84, 0.88, 0.96), tint=(0.6, 0.42, 0.24), post=post)

def ridge(seed=99):
    """A jagged ridge climbing unevenly across a violet dusk, a second ridge paler behind, mist pooled between them."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (30, "#3a3048"), (56, "#7e5f6c"), (66, "#a8807a")])
    sun = (128, 62)
    halo(arr, *sun, 46, "#c99f68", 0.4, 0.5)
    stars(arr, r, 14, 26)
    clouds(arr, rng, 6, 46, "#3a3048", cover=-0.1, sx=40, sy=3, alpha=0.5, lit="#a8807a", light=sun)
    def jag(base, ampt, wr=(4, 12)):
        teeth = np.zeros(W); x = 0
        while x < W:
            w = r.uniform(*wr); h = r.uniform(1, ampt)
            teeth = np.maximum(teeth, h * np.clip(1 - np.abs(xs - x) / w, 0, 1) ** r.uniform(0.9, 1.6))
            x += w * r.uniform(0.5, 1.3)
        return gaussian_filter(base - teeth + noise1(rng, W, ((5, 0.8), (2, 0.4))), 0.6)
    back = jag(60 - np.exp(-((xs - 40) / 30) ** 2) * 18 - np.exp(-((xs - 112) / 18) ** 2) * 10 + noise1(rng, W, ((20, 3),)), 6)
    bm = below(back)
    shade_mask(arr, rng, bm, "#7e5f6c", "#574660", "#3a3048", light_from=1, streak=5, ridges=1, fine=0.4, bulge=1, scale=12)
    rim(arr, bm, "#c99f68", 0.5)
    fog_layer(arr, 60, 100, "#7e5f6c", 0.6, rng)
    base = 118 - xs * 0.5 - np.exp(-((xs - 92) / 16) ** 2) * 22 + np.exp(-((xs - 60) / 10) ** 2) * 8 + noise1(rng, W, ((18, 4),))
    crest = jag(base, 10, (3, 10))
    m = below(crest)
    shade_mask(arr, rng, m, "#574660", "#2b2a33", "#0b0908", light_from=1, streak=6, ridges=1, fine=0.4, bulge=1.2, scale=12)
    rim(arr, m, "#c99f68", 0.75); rim(arr, m, "#7e5f6c", 0.4, side=-1)
    snowp = m & (YY < crest[None, :] + 5) & (noise2(rng, 1.5, 2) > 0.5)
    arr[snowp] = mix(arr[snowp], C("#a39fa3"), 0.4)
    warm = glow(*sun, 140, 0.6) * 0.45
    def post(img): wind(img, r, 18, "#a8807a", (0, 30, W, 110), (5, 12), 0.2, dy=-0.05)
    return done(arr, warm, cool=(0.84, 0.84, 0.94), tint=(0.6, 0.38, 0.28), post=post)

def eyrie(seed=100):
    """Close on an eagle's nest high on a crag: a great heap of sticks on a ledge, the bird on the rim, the drop and the clouds below."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (40, "#6f8ba3"), (80, "#a8807a"), (100, "#c99f68")])
    sun = (30, 70)
    halo(arr, *sun, 50, "#f4dca0", 0.4, 0.6)
    clouds(arr, rng, 4, 60, "#6f8ba3", cover=-0.1, sx=30, sy=5, alpha=0.5, lit="#e3bf7a", light=sun)
    for px, py, hw in ((26, 74, 30), (70, 80, 26)):
        mountain(arr, rng, px, py, 104, hw, "#7e5f6c", "#33495f", light_from=-1, mid="#574660", rough=2, soft=True,
                 snow=("#a8807a", "#4b6680"), snow_depth=3)
    cl = 100 + noise2(rng, 10, 3) * 4
    sea = YY > cl
    arr[sea] = ramp(np.clip(0.6 + noise2(rng, 4, 2)[sea] * 0.15 - (YY[sea] - 100) / 60, 0, 1), ["#574660", "#7e5f6c", "#a8807a", "#c99f68"])
    rim(arr, sea, "#e3bf7a", 0.4)
    crag_x = 72 + noise2(rng, 4, 3) * 4 + np.clip(70 - YY, 0, None) * 0.5
    crag = (XX > crag_x) & (YY > 40 + noise1(rng, W, ((8, 3),))[None, :])
    shade_mask(arr, rng, crag, "#8a6a48", "#463426", "#15110e", light_from=-1, streak=8, strata=2, ridges=1.5, fine=0.5, bulge=1.2)
    rim(arr, crag, "#e3bf7a", 0.6, side=-1)
    ledge_y = 86
    shelf = crag & (np.abs(YY - ledge_y - (XX - 100) * 0.05) < 2)
    arr[shelf] = mix(arr[shelf], C("#a8845a"), 0.4)
    nx, ny = 106, 82
    bowl = blob(rng, nx, ny, 30, 7, 0.2, 2) & (YY > ny - 6)
    arr[bowl] = C("#1f1813")
    for k in range(420):                            # sticks, crossing every way
        a = r.uniform(-0.6, 0.6) + (math.pi if r.random() < 0.5 else 0); L = r.uniform(4, 14)
        x0 = nx + r.uniform(-28, 28); y0 = ny + r.uniform(-6, 6) * (1 - abs(x0 - nx) / 34)
        c = C(r.choice(["#36291f", "#463426", "#584230", "#6e533a", "#1f1813", "#8a6a48"]))
        for j in range(int(L)):
            px, py = int(x0 + math.cos(a) * (j - L / 2)), int(y0 + math.sin(a) * (j - L / 2))
            if 0 <= px < W and 0 <= py < H and bowl[py, px]: arr[py, px] = c
    lining = blob(rng, nx - 2, ny - 4, 14, 2, 0.3, 1.5) & bowl
    arr[lining] = mix(arr[lining], C("#a39fa3"), 0.5)
    for ex in (nx - 4, nx + 1):
        arr[ny - 5:ny - 3, ex:ex + 2] = C("#cfdbe2")
    bx, by = 126, ny - 8                            # the eagle on the rim of the nest, side-on
    body = blob(rng, bx, by - 6, 3.5, 6, 0.1, 1) & (YY < by)
    arr[body] = C("#15110e")
    head = (np.hypot(XX - bx + 1, YY - (by - 13)) < 2.2)
    arr[head] = C("#a39fa3")
    arr[by - 13, bx - 3:bx - 1] = C("#c99f68")
    arr[by - 1:by + 1, bx - 1:bx + 2] = C("#c99f68")
    rim(arr, body, "#8a6a48", 0.6, side=-1)
    def post(img):
        d = ImageDraw.Draw(img)
        x, y = 40, 34
        for k in range(-7, 8):
            d.point((x + k, y + abs(k) // 2 - (1 if abs(k) < 3 else 0)), fill=(21, 17, 14))
        d.point((x, y + 1), fill=(21, 17, 14))
        wind(img, r, 18, "#cfdbe2", (0, 0, 80, 100), (6, 14), 0.25)
    return done(arr, glow(*sun, 160) * 0.45, cool=(0.84, 0.86, 0.94), tint=(0.6, 0.42, 0.24), post=post)

def hanging_valley(seed=101):
    """A high green valley that stops at a cliff, its stream leaping off the lip into the deep main valley far below."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#2c434a"), (30, "#587378"), (60, "#a9bcbc")])
    clouds(arr, rng, 0, 36, "#a9bcbc", cover=-0.1, sx=30, sy=5, alpha=0.5)
    for px, py, hw in ((16, 10, 30), (112, 6, 34)):
        mountain(arr, rng, px, py, 60, hw, "#7d9799", "#3d585e", light_from=-1, mid="#587378", rough=2.5, soft=True,
                 snow=("#cfdbe2", "#7d9799"), snow_depth=5)
    lip = 46 + noise1(rng, W, ((20, 4), (7, 1.5), (3, 0.5))) + np.abs(xs - 72) * 0.06
    hv = below(lip - 10) & (YY < lip[None, :])
    n = anoise(rng, 14, 3, 2)
    arr[hv] = ramp(np.clip(0.55 + n * 0.2, 0, 1), ["#2a3d31", "#3a5241", "#4c6440", "#66804f"])[hv]
    stream = hv & (np.abs(XX - 70 - np.sin(YY * 0.6) * 4) < 0.8)
    arr[stream] = C("#cfdbe2")
    cliff = below(lip) & (YY < 104 + noise1(rng, W, ((16, 5), (6, 2)))[None, :])
    shade_mask(arr, rng, cliff, "#587378", "#2c434a", "#10181a", light_from=-1, streak=11, strata=1.5, ridges=1, fine=0.5, bulge=1)
    rim(arr, cliff, "#86995f", 0.6)
    t = np.clip((YY - 46) / 58, 0, 1)
    fall = (np.abs(XX - 72 - t * 3) < 1.2 + t * 2.5 + noise2(rng, 1.5, 1) * 0.4) & (YY > lip[72] - 1) & (YY < 104)
    arr[fall] = ramp(np.clip(0.6 + anoise(rng, 1.4, 8, 2) * 0.3, 0, 1), ["#7d9799", "#a9bcbc", "#cfdbe2", "#e8ede9"])[fall]
    low = ~cliff & (YY >= 96)
    land(arr, rng, low, "#2a3d31", "#16211b", sx=14, sy=3, tex=0.5)
    lake = blob(rng, 74, 118, 40, 6, 0.15, 4)
    water(arr, rng, lake, 104, "#3d585e", "#203239", refl=0.6, wob=0.8)
    for _ in range(30):
        y = r.uniform(108, H); x = r.uniform(0, W); s = 1 + (y - 104) / 34 * 3
        if not lake[int(y), int(x)]: conifer(arr, r, x, y, s * 3, "#121a15", w=s)
    plume(arr, rng, 76, 108, 30, 6, 20, "#cfdbe2", 0.5, wisp=1.0)
    def post(img): rain(img, r, 70, col="#a9bcbc", slant=5, length=(2, 4))
    return done(arr, None, cool=(0.86, 0.92, 0.94), post=post)

def ocean(seed=102):
    """The open ocean and nothing else: great swells under a cathedral of storm cloud, light falling through it in shafts."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#10181a"), (30, "#203239"), (64, "#587378"), (76, "#a9bcbc")])
    sun = (88, 34)
    clouds(arr, rng, 0, 72, "#17242a", cover=0.3, sx=30, sy=10, alpha=0.95, lit="#a9bcbc", light=sun, lit_a=0.8,
           under="#10181a", under_a=0.4)
    halo(arr, *sun, 36, "#e8ede9", 0.35)
    sh = np.zeros((H, W))
    for a in (-0.5, -0.2, 0.1, 0.35, 0.6):
        u = (XX - sun[0]) - (YY - sun[1]) * a
        sh += np.exp(-(u / (1.5 + (YY - sun[1]).clip(0) * 0.07)) ** 2) * (YY > sun[1]) * np.clip(1 - (YY - sun[1]) / 70, 0, 1)
    sh *= np.clip(0.6 + noise2(rng, 6, 2) * 0.5, 0, 1)
    arr[:] = mix(arr, C("#cfdbe2"), (np.clip(sh, 0, 1) * 0.22)[..., None])
    hz = 78
    sea = YY > hz
    t = np.clip((YY - hz) / 60, 0, 1)
    n = anoise(rng, 26, 2, 3)
    sw = np.sin(np.clip(YY - hz, 0, None) ** 1.25 * 0.9 + n * 3 + XX * 0.02)
    tone = np.clip(0.42 + sw * (0.08 + t * 0.15) + n * 0.08 - t * 0.15, 0, 1)
    arr[sea] = ramp(tone, ["#0b0908", "#10181a", "#17242a", "#203239", "#2c434a", "#3d585e", "#587378"])[sea]
    water(arr, rng, sea, hz, "#2c434a", "#10181a", refl=0.25, wob=3, darken=0.9, ripples=0.3, rip_col="#7d9799")
    crest = sea & (sw > 0.88) & (noise2(rng, 1.4, 1) > -0.2)
    arr[crest] = mix(arr[crest], C("#a9bcbc"), (0.3 + t[crest] * 0.4)[..., None])
    pool = sea & (glow(sun[0], hz + 14, 40, 0.3) > 0)
    arr[pool] = mix(arr, C("#7d9799"), (glow(sun[0], hz + 14, 40, 0.3) * 0.5)[..., None])[pool]
    glitter(arr, r, sun[0], hz + 1, 104, "#e8ede9", 1, 10, 0.55, 0.6)
    def post(img):
        birds(img, r, 2, "#10181a", (30, 50, 60, 66))
        specks(img, r, 30, ["#a9bcbc", "#cfdbe2"], area=(0, 110, W, H))
    return done(arr, glow(*sun, 160) * 0.12, cool=(0.88, 0.94, 0.98), tint=(0.4, 0.4, 0.3), post=post)

def pangaea(seed=103):
    """All the land there is, from a great height at dawn: a continent of ranges and plains with ragged coasts, the world's edge curving."""
    rng, r = rngs(seed)
    from scipy.ndimage import map_coordinates
    arr = vgrad([(0, "#10181a"), (18, "#1a2433"), (30, "#33495f")])
    stars(arr, r, 30, 22)
    hzc = 30 + ((xs - 72) / 72) ** 2 * 7
    sun = (112, 30)
    band = np.exp(-((YY - hzc[None, :] + 1) / 2.5) ** 2)
    arr[:] = mix(arr, C("#e3bf7a"), (band * 0.6 * np.clip(1 - np.abs(XX - sun[0]) / 120, 0.3, 1))[..., None])
    halo(arr, *sun, 40, "#f4dca0", 0.45, 0.35)
    g = YY > hzc[None, :] + 1
    dy = np.maximum(YY - hzc[None, :], 0.5)
    K = 70.0; S = 10.0
    z = K / dy; xw = (XX - 72) / dy
    def fbm(sigmas):
        out = np.zeros((512, 512)); a = 1
        for s in sigmas:
            n = gaussian_filter(rng.normal(size=(512, 512)), s, mode="wrap"); out += n / n.std() * a; a *= 0.5
        return out
    hmap = fbm((14, 6, 2.5, 1.2))
    u = xw * 40 + 256; v = z * 24
    h = map_coordinates(hmap, [v % 512, u % 512], order=1, mode="wrap")
    h += noise2(rng, 2, 2) * 0.12 * np.clip(dy / 80, 0, 1)
    landm = g & (h > -0.15)
    gy, gx = np.gradient(gaussian_filter(h, 0.8))
    shade = np.clip(0.5 + gx * 4 - gy * 2, 0, 1)
    elev = np.clip((h + 0.15) / 1.8, 0, 1)
    lc = ramp(np.clip(elev * 0.9 + (shade - 0.5) * 0.5, 0, 1), ["#1f2e25", "#3a5241", "#4c6440", "#584230", "#7e5f6c", "#a39fa3"])
    snow = landm & (elev > 0.62) & (shade > 0.45)
    lc = np.where(snow[..., None], mix(lc, C("#cfdbe2"), 0.6), lc)
    sea = g & ~landm
    shallow = sea & (h > -0.35)
    sc = ramp(np.clip(0.4 + h * 0.8, 0, 1), ["#10181a", "#1a2433", "#243447", "#33495f"])
    arr[sea] = sc[sea]
    arr[shallow] = mix(arr[shallow], C("#587378"), 0.5)
    arr[landm] = lc[landm]
    coast = landm & (distance_transform_edt(landm) < 1.2)
    arr[coast] = mix(arr[coast], C("#a8845a"), 0.4)
    ch = map_coordinates(fbm((8, 3, 1.5)), [(v * 1.1) % 512, (u * 1.1 + 100) % 512], order=1, mode="wrap")
    cl = g & (ch > 1.1)
    cs = np.roll(np.roll(cl, 3, 0), 4, 1) & g & ~cl
    arr[cs] = mix(arr[cs], C("#0b0908"), 0.35)
    arr[cl] = mix(arr[cl], C("#cfdbe2"), np.clip((ch[cl] - 1.0) * 2 + 0.4, 0, 0.85)[..., None])
    glit = sea & (np.abs(XX - sun[0]) < 2 + dy * 0.08) & (dy < 30)
    arr[glit] = mix(arr[glit], C("#e3bf7a"), (np.clip(1 - dy[glit] / 40, 0, 1) * 0.5)[..., None])
    haze = np.clip(1 - dy / 60, 0, 1) ** 2
    arr[:] = np.where(g[..., None], mix(arr, C("#a8807a"), (haze * 0.65)[..., None]), arr)
    warm = glow(*sun, 200, 0.4) * 0.5
    return done(arr, warm, cool=(0.86, 0.88, 0.96), tint=(0.6, 0.42, 0.24))

def core(seed=104):
    """The heart of the world: a cavern bigger than the sky, a sea of fire below, pillars of rock, falls of molten stone."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#0b0908"), (40, "#2a1311"), (80, "#55211c"), (100, "#742f26")])
    roof = 18 + noise1(rng, W, ((20, 6), (6, 2))) + ((xs - 72) / 72) ** 2 * -10
    rm = ~below(roof)
    shade_mask(arr, rng, rm, "#3a1614", "#15110e", "#0b0908", light_from=0, light_y=-0.8, bulge=1, ridges=4, fine=0.6)
    emit = new_emit()
    for x, w0, w1 in ((22, 7, 14), (60, 5, 9), (112, 9, 18), (90, 3, 6)):
        m = spire_mask(rng, x, 0, 110, w0, w1, bend=5, wob=2.2, round_top=0.5)
        m |= (np.abs(XX - x) < w0 * (1 + np.clip(30 - YY, 0, None) * 0.05) + noise2(rng, 3, 2) * 1.5) & (YY < 40)
        far = w0 < 6
        shade_mask(arr, rng, m, "#742f26" if not far else "#55211c", "#2a1311", "#0b0908", light_from=0, light_y=-0.9,
                   streak=8, ridges=1.5, fine=0.5, bulge=1.5)
        rim(arr, m, "#b8532c", 0.4, side=1); rim(arr, m, "#b8532c", 0.4, side=-1)
    for k, x in enumerate((40, 84, 128)):           # falls of molten rock, wavering as they drop
        t = np.clip(YY / 110, 0, 1)
        wob = np.sin(YY * 0.09 + k * 2) * 3 + anoise(rng, 3, 12, 2) * 2.5 + t ** 2 * (k - 1) * 8
        f = (np.abs(XX - x - wob) < 0.5 + t * 1.8 + noise2(rng, 1.4, 1) * 0.5) & (YY > roof[x]) & (YY < 110)
        lava(emit, f, np.clip(0.85 - t * 0.3 + noise2(rng, 1, 1) * 0.1, 0, 1))
        splash = blob(rng, x + wob[106, x], 108, 6, 2, 0.4, 1.5)
        lava(emit, splash, np.full((H, W), 0.9))
    sea = YY > 104 + noise1(rng, W, ((20, 1.5),))[None, :]
    t = np.clip((YY - 104) / 34, 0, 1)
    gap, _ = warped_gap(rng, 34, (-10, 100, W + 10, 150), warp=44, warp_y=10, squash=3.0, fine=7)
    seam = gap < 0.6 + t * 2.2
    heat = np.where(seam, np.clip(0.75 + t * 0.2 - gap * 0.05, 0, 1), np.clip(0.25 + t * 0.15 + noise2(rng, 1.5, 2) * 0.08, 0, 1))
    lava(emit, sea, heat)
    fog_layer(arr, 60, 110, "#8e3a22", 0.35, rng)
    warm = np.clip((YY - 30) / 80, 0, 1) * 1.1 + 0.2
    def post(img): specks(img, r, 50, ["#eea24f", "#e3bf7a", "#d9783a", "#f4dca0"], area=(0, 20, W, 108), drift=1)
    return done(arr, warm, cool=(0.72, 0.68, 0.72), tint=(1.0, 0.5, 0.28), emit=emit, post=post)

def trade_winds(seed=105):
    """The trades blowing: cloud streaming off in long sails, the sea white-capped from end to end, a line of birds riding it."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (30, "#4b6680"), (64, "#9fb6c8"), (72, "#cfdbe2")])
    sun = (118, 22)
    halo(arr, *sun, 40, "#f4dca0", 0.3)
    hz = 72
    for k in range(8):
        y = hz - 3 - (7 - k) ** 1.5 * 3
        s = 1.5 + (7 - k) * 1.7
        x = r.uniform(-20, 0)
        while x < W + 30:
            cw = s * r.uniform(1.4, 2.4); ch = s * r.uniform(0.6, 0.9)
            head = blob(rng, x, y, cw, ch, 0.3, max(1.2, s * 0.4)) & (YY < y + ch * 0.3)
            tail = (XX < x) & (XX > x - cw * 4) & (np.abs(YY - y + (x - XX) * 0.05) < ch * 0.6 * np.clip(1 - (x - XX) / (cw * 4), 0, 1) + noise2(rng, 2, 2) * 0.6)
            ta = np.clip(1 - (x - XX) / (cw * 4), 0, 1) * 0.7
            tone = np.clip(0.75 - (YY - (y - ch)) / (ch * 2.2), 0, 1)
            cc = ramp(tone, ["#4b6680", "#6f8ba3", "#9fb6c8", "#cfdbe2", "#e8ede9"])
            arr[tail] = mix(arr[tail], cc[tail], ta[tail][..., None])
            arr[head] = cc[head]
            x += cw * r.uniform(2.6, 4.2)
    sea = YY > hz
    water(arr, rng, sea, hz, "#4b6680", "#1a2433", refl=0.25, wob=3, ripples=0.5, rip_col="#9fb6c8")
    t = np.clip((YY - hz) / 66, 0, 1)
    for _ in range(420):                            # whitecaps, longer and brighter close up
        y = hz + 1 + (r.random() ** 1.3) * 65; x = r.uniform(-4, W)
        L = int(1 + (y - hz) / 10 * r.uniform(0.6, 1.4))
        for j in range(L):
            if 0 <= int(x) + j < W and int(y) < H: arr[int(y), int(x) + j] = mix(arr[int(y), int(x) + j], C("#e8ede9"), 0.75)
        if y > 100 and int(y) + 1 < H:
            for j in range(L // 2):
                if 0 <= int(x) + j + 1 < W: arr[int(y) + 1, int(x) + j + 1] = mix(arr[int(y) + 1, int(x) + j + 1], C("#9fb6c8"), 0.5)
    def post(img):
        wind(img, r, 70, "#e8ede9", (0, 0, W, H), (10, 26), 0.3, dy=0.02)
        d = ImageDraw.Draw(img)
        for k in range(11):                         # a line of birds riding the wind
            x = 24 + k * 6 + r.uniform(-1, 1); y = 50 - k * 1.8 + math.sin(k) * 1.2
            for px, py in ((x - 1, y - 1), (x, y), (x + 1, y - 1)):
                d.point((int(px), int(py)), fill=(36, 52, 71))
    return done(arr, glow(*sun, 150) * 0.2, cool=(0.86, 0.9, 0.96), tint=(0.4, 0.38, 0.25), post=post)

def origin(seed=106):
    """The first morning of the world: stars and a great moon over a dark sea, new land smoking with fire, a storm, and the first sun breaking."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#0b0908"), (30, "#10181a"), (70, "#1c1b22"), (92, "#3a3048")])
    band = np.exp(-(((XX - 72) * 0.7 - (YY - 40) * 1.0) / 16) ** 2)
    milky = band * np.clip(0.5 + noise2(rng, 4, 3) * 0.6, 0, 1.2)
    arr[:] = mix(arr, C("#574660"), (milky * 0.4)[..., None])
    stars(arr, r, 140, 80)
    stars(arr, r, 60, 80, ("#cfdbe2", "#e8ede9"), xr=(20, 120))
    moon = (32, 30)
    halo(arr, *moon, 40, "#a39fa3", 0.25)
    disc(arr, *moon, 14, "#7a7680", "#3d3b46", off=(5, 2))
    crat = (np.hypot(XX - moon[0], YY - moon[1]) <= 14) & (noise2(rng, 1.5, 2) > 0.9)
    arr[crat] = mix(arr[crat], C("#57545e"), 0.6)
    hz = 92
    sunx = 96
    dawn = np.exp(-((YY - hz) / 6) ** 2) * np.clip(1 - np.abs(XX - sunx) / 90, 0, 1)
    arr[:] = mix(arr, C("#e3bf7a"), (dawn * 0.75)[..., None])
    halo(arr, sunx, hz, 30, "#f4dca0", 0.5, 0.5)
    arc = (YY < hz) & (np.hypot(XX - sunx, (YY - hz) * 1.6) < 5)
    arr[arc] = C("#fbefcf")
    storm = clouds(arr, rng, 52, 84, "#1c1b22", cover=-0.2, sx=16, sy=6, alpha=0.9, lit="#7e5f6c", light=(sunx, hz))
    sea = YY > hz
    water(arr, rng, sea, hz, "#3a3048", "#0b0908", refl=0.6, wob=2.5, darken=0.85, ripples=0.3, rip_col="#7e5f6c")
    glitter(arr, r, sunx, hz + 1, 136, "#f4dca0", 1, 10, 0.7, 0.8)
    isle = below(hz - 6 * np.exp(-((xs - 40) / 30) ** 2) - 3 * np.exp(-((xs - 128) / 12) ** 2) + noise1(rng, W, ((6, 0.8),))) & (YY <= hz + 1)
    isle &= (np.abs(XX - 40) < 46) | (np.abs(XX - 128) < 14)
    arr[isle] = C("#0b0908")
    emit = new_emit()
    seams = isle & (np.abs(noise2(rng, 3, 2)) < 0.12) & (YY > hz - 5)
    lava(emit, seams, np.full((H, W), 0.55))
    entry = blob(rng, 84, hz + 1, 4, 1, 0.3, 1) & sea
    lava(emit, entry, np.full((H, W), 0.7))
    for x in (60, 84, 128):
        plume(arr, rng, x, hz, 34, 3, 14, "#7a7680", 0.55, lean=-0.3)
    warm = dawn * 0.6 + glow(sunx, hz, 120, 0.5) * 0.5 + gaussian_filter(seams.astype(float), 3) * 1.5
    def post(img):
        d = ImageDraw.Draw(img)
        x = 118.0
        for y in range(60, 86):
            x += r.choice((-1, 0, 1)) * 0.8
            d.point((int(x), y), fill=(207, 219, 226))
    return done(arr, warm, cool=(0.8, 0.82, 0.92), tint=(0.9, 0.55, 0.3), emit=emit, post=post)

SCENES = {"Glacier": L2.glacier, "Grove": L2.grove, "Lava Field": L2.lava_field, "Summit": L2.summit}
SCENES.update({k.rstrip("_").replace("_", " ").title(): v for k, v in list(globals().items())
               if callable(v) and getattr(v, "__module__", "") == __name__ and not k.startswith("_")})
