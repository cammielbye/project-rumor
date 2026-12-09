# The full landscape set (Dec 9), in the style of the four approved samples in landscape2.py.
# One function per card; SCENES maps card name -> function returning a 144x138 PIL image (already in PAL).
from ls2kit import *
import landscape2 as L2

# ================================================================ commons

def bedrock(seed=21):
    """A great smooth slab of bare granite rising out of thin turf, joints running across it with grass in them, a couple of boulders left on top."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (26, "#3a3048"), (48, "#7e5f6c"), (58, "#a8807a")])
    sun = (118, 50)
    halo(arr, *sun, 44, "#c99f68", 0.4, 0.5)
    clouds(arr, rng, 4, 44, "#3a3048", cover=-0.05, sx=34, sy=3, alpha=0.6, lit="#a8807a", light=sun)
    hz = 64
    arr[below(line(rng, hz - 4, ((30, 4), (10, 1.2))))] = C("#2b2a33")
    fog_layer(arr, 54, 72, "#7e5f6c", 0.35, rng)
    g = YY > hz
    land(arr, rng, g, "#584230", "#2a3d31", sx=12, sy=3, tex=0.6, dark="#36291f", dark_a=0.5)
    top = 116 - (np.clip(xs + 10, 0, None) / 154) ** 1.4 * 64 + noise1(rng, W, ((18, 2.5), (6, 1.0)))
    top = gaussian_filter(top, 1.2)
    slab = below(top) & (YY < 134 + noise1(rng, W, ((12, 2),))[None, :])
    d = YY - top[None, :]
    hm = gaussian_filter(anoise(rng, 26, 10, 2), 2)
    gy_, gx_ = np.gradient(hm)
    tone = np.clip(0.6 - d / 140 + gx_ * 2 - gy_ * 1 + np.exp(-d / 3) * 0.18 + noise2(rng, 1.5, 2) * 0.03, 0, 0.999)
    pal = np.array([C(c) for c in ["#2b2a33", "#3d3b46", "#57545e", "#7a7680", "#a39fa3"]])
    arr[slab] = pal[(tone * 5).astype(int)][slab]
    grain = slab & (noise2(rng, 0.8, 1) > 1.2)
    arr[grain] = mix(arr[grain], C("#2b2a33"), 0.35)
    streaks = slab & (anoise(rng, 1.4, 10, 2) > 1.0)
    arr[streaks] = mix(arr[streaks], C("#2b2a33"), 0.35)
    cracks = np.zeros((H, W), bool)
    for k in range(9):                              # joints: some along the slab, some across it, each wandering a little
        along = k % 3 != 0
        x = r.uniform(4, 130); y = top[int(x)] + r.uniform(3, 30)
        ang = (-0.45 + r.uniform(-0.1, 0.1)) if along else (1.2 + r.uniform(-0.2, 0.2))
        for j in range(int(r.uniform(30, 110))):
            if j % r.randint(5, 12) == 0: ang += r.uniform(-0.12, 0.12)
            x += math.cos(ang); y += math.sin(ang)
            if not (0 <= int(x) < W and 0 <= int(y) < H) or not slab[int(y), int(x)]: break
            cracks[int(y), int(x)] = True
    arr[cracks] = C("#15110e")
    lipc = slab & ~cracks & np.roll(cracks, 1, 0)
    arr[lipc] = mix(arr[lipc], C("#a39fa3"), 0.5)
    for y, x in zip(*np.nonzero(cracks)):
        if r.random() < 0.35:
            for j in range(r.randint(1, 3)):
                if y - j >= 0: arr[y - j, x] = C(r.choice(["#3a5241", "#4c6440", "#2a3d31"]))
    rim(arr, slab, "#c99f68", 0.7)
    for bx, s_ in ((92, 7), (40, 4)):
        by = top[bx] + 1
        b = blob(rng, bx, by - s_ * 0.6, s_ * 1.3, s_, 0.2, 2) & (YY < by + 1)
        facet_shade(arr, rng, b, ["#1c1b22", "#3d3b46", "#57545e", "#7a7680"], cell=3, light=(0.6, -0.7, 0.5))
        sh = blob(rng, bx - s_, by + 1, s_ * 1.5, 1.2, 0.2, 1.5) & slab & ~b
        arr[sh] = mix(arr[sh], C("#15110e"), 0.5)
    pud = slab & (blob(rng, 60, 108, 8, 1.8, 0.3, 2) | blob(rng, 104, 94, 6, 1.4, 0.3, 2))
    water(arr, rng, pud, hz, "#7e5f6c", "#3a3048", refl=0.9, wob=0.3, darken=0.95, ripples=0.02)
    lich = slab & (noise2(rng, 1.2, 2) > 1.15)
    arr[lich] = mix(arr, ramp(noise2(rng, 1, 1) * 0.3 + 0.5, ["#584230", "#86995f", "#a8845a"]), 0.4)[lich]
    edge = g & ~slab & (distance_transform_edt(~slab) < 2.5)
    arr[edge] = mix(arr[edge], C("#1f2e25"), 0.6)
    grass_tufts(arr, r, g & ~slab, 260, ["#3a5241", "#4c6440", "#2a3d31", "#584230"], (1, 4), 0.2)
    grass_tufts(arr, r, edge, 90, ["#3a5241", "#4c6440"], (2, 5), 0.2)
    warm = glow(*sun, 140, 0.5) * 0.45
    return done(arr, warm, cool=(0.86, 0.86, 0.96), tint=(0.6, 0.38, 0.25))

def spire(seed=24):
    """A lone needle of rock standing out of the morning mist, cloud streaming past it in a high wind."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (40, "#33495f"), (84, "#6f8ba3"), (104, "#9fb6c8"), (138, "#6f8ba3")])
    halo(arr, 18, 96, 60, "#a8807a", 0.4, 0.6)
    clouds(arr, rng, 10, 70, "#4b6680", cover=0.0, sx=40, sy=3, alpha=0.6, lit="#9fb6c8", light=(18, 96))
    mountain2(arr, rng, r, 30, 82, 122, 40, "#587378", "#33495f", light_from=-1, mid="#4b6680", rough=1.5, shoulders=3)
    mountain2(arr, rng, r, 128, 88, 122, 36, "#4b6680", "#33495f", light_from=-1, mid="#4b6680", rough=1.5, shoulders=2)
    fog_layer(arr, 70, 120, "#9fb6c8", 0.45, rng)
    m = spire_mask(rng, 84, 16, 138, 3.5, 16, bend=4, wob=1.4)
    cliff_shade(arr, rng, m, "#7e5f6c", "#3d3b46", "#1c1b22", light_from=-1, strata=0.35, streak=5, ridges=0.5, bulge=2.2, fine=0.3, scale=14)
    rim(arr, m, "#e3bf7a", 0.75, side=1); rim(arr, m, "#c99f68", 0.5, side=2)
    rim(arr, m, "#a8807a", 0.5)
    fog_layer(arr, 96, 124, "#cfdbe2", 0.45, rng)
    ridge_ = below(112 + np.abs(xs - 84) * 0.22 + noise1(rng, W, ((12, 3), (4, 1))))
    shade_mask(arr, rng, ridge_, "#3d3b46", "#1c1b22", "#0b0908", light_from=-1, bulge=1.5, ridges=2.5, scale=3, fine=0.6)
    rim(arr, ridge_, "#c99f68", 0.6)
    for _ in range(40):
        y = r.uniform(118, H); x = r.uniform(0, W); s_ = 0.6 + (y - 112) / 26 * 2
        b = blob(rng, x, y, s_ * 1.3, s_ * 0.8, 0.3, 1.2) & ridge_
        arr[b] = C("#2b2a33"); arr[b & ~np.roll(b, 1, 0)] = C("#57545e")
    grass_tufts(arr, r, ridge_, 60, ["#2a3d31", "#3a5241"], (1, 3), 0.4)
    warm = glow(18, 96, 110, 0.7) * 0.45
    def post(img):
        wind(img, r, 26, "#cfdbe2", (0, 10, W, 110), (6, 16), 0.35, dy=-0.05)
        birds(img, r, 3, "#1c1b22", (100, 30, 136, 50))
    return done(arr, warm, cool=(0.84, 0.88, 0.98), tint=(0.6, 0.4, 0.25), post=post)

def tide_pool(seed=25):
    """Rock pools at low tide seen close and a little from above: wet dark rock, weedy pools holding the sky, a starfish, the sea beyond."""
    rng, r = rngs(seed)
    hz = 34
    arr = vgrad([(0, "#1c1b22"), (16, "#3a3048"), (28, "#7e5f6c"), (34, "#a8807a")])
    sun = (112, 32)
    halo(arr, *sun, 36, "#e3bf7a", 0.45, 0.5)
    clouds(arr, rng, 2, 28, "#3a3048", cover=0.0, sx=36, sy=2.5, alpha=0.7, lit="#c99f68", light=sun)
    sea = YY >= hz
    water(arr, rng, sea, hz, "#4b6680", "#1a2433", refl=0.5, wob=2)
    glitter(arr, r, sun[0], hz + 1, 54, "#e3bf7a", 1, 5, 0.8)
    sky = arr.copy()
    shore = 48 + noise1(rng, W, ((16, 3), (6, 1.2)))
    rock = below(shore)
    surf = rock & ~np.roll(rock, 2, 0)
    facet_shade(arr, rng, rock, ["#0b0908", "#15110e", "#1c1b22", "#2b2a33", "#3d3b46"], cell=7, normal=(0.0, -0.6, 0.8),
                jitter=0.6, light=(0.7, -0.4, 0.5), warp=0.8, crack="#0b0908", crack_a=0.4)
    wet = rock & (noise2(rng, 1.5, 2) > 0.7)
    arr[wet] = mix(arr[wet], C("#7e5f6c"), 0.35)
    arr[surf] = mix(arr[surf], C("#cfdbe2"), 0.6)
    for k in range(3):
        sp = (np.abs(YY - shore[None, :] + 2 + k * 2) < 0.6) & (noise2(rng, 1.5, 1) > 0.4)
        arr[sp] = mix(arr[sp], C("#cfdbe2"), 0.4 - k * 0.1)
    pools = [(40, 70, 22, 7), (100, 62, 14, 4), (72, 100, 36, 12), (124, 108, 16, 6), (16, 118, 12, 5), (96, 128, 18, 5)]
    for i, (cx, cy, rx, ry) in enumerate(pools):
        p_ = blob(rng, cx, cy, rx, ry, 0.28, max(2, rx * 0.2)) & rock
        lip = (distance_transform_edt(~p_) < 1.6) & ~p_ & rock
        arr[lip] = mix(arr[lip], C("#0b0908"), 0.6)
        d = np.clip(distance_transform_edt(p_) / max(2, ry * 0.8), 0, 1)
        refl = sky[np.clip(2 * hz - YY, 0, H - 1).astype(int) % H, XX.astype(int)]
        refl = sky[np.clip((cy - YY) * 0.4 + 29, 0, hz - 1).astype(int), XX.astype(int)]
        bottom = ramp(np.clip(0.5 + noise2(rng, 1.2, 2) * 0.25, 0, 1), ["#36291f", "#584230", "#6e533a"])
        col = mix(bottom, refl * 1.05, (0.55 + d * 0.4)[..., None])
        arr[p_] = col[p_]
        far = p_ & ~np.roll(p_, 2, 0)
        arr[far] = mix(arr[far], C("#15110e"), 0.6)
        weed = (distance_transform_edt(~p_) < 2.5) & ~p_ & rock & (noise2(rng, 1.1, 2) > -0.3)
        arr[weed] = ramp(noise2(rng, 1, 1)[weed] * 0.4 + 0.45, ["#121a15", "#1f2e25", "#3a5241", "#4c6440", "#584230"])
        inweed = p_ & (d < 0.35) & (noise2(rng, 1, 1) > 0.5)
        arr[inweed] = mix(arr[inweed], C("#3a5241"), 0.6)
        glint = p_ & (d > 0.5) & (np.abs(XX - cx - rx * 0.3) < 2) & (noise2(rng, 1, 1) > 0.3)
        arr[glint] = mix(arr[glint], C("#e3bf7a"), 0.5)
    sx_, sy_ = 64, 104                              # a starfish on the floor of the big pool
    for a in range(5):
        ang = a * 1.2566 - 1.2
        for j in range(5):
            px, py = int(round(sx_ + math.cos(ang) * j)), int(round(sy_ + math.sin(ang) * j * 0.7))
            arr[py, px] = C("#a8807a" if j < 3 else "#7e5f6c")
    arr[sy_, sx_] = C("#c99f68")
    for k in range(9):                              # anemones on the rim of the right-hand pool
        x, y = 112 + k * 2 + r.randint(-1, 1), 104 + r.randint(-2, 2)
        arr[y, x] = C("#742f26"); arr[y - 1, x] = C("#a8807a")
    for _ in range(40):                             # mussels clustered in the cracks
        x, y = r.randint(0, W - 2), r.randint(56, H - 2)
        if rock[y, x] and r.random() < 0.6: arr[y, x:x + 2] = C("#10181a"); arr[y - 1, x] = C("#33495f")
    warm = glow(*sun, 150, 0.6) * 0.5
    def post(img): specks(img, r, 16, ["#cfdbe2", "#9fb6c8"], area=(0, hz, W, 52))
    return done(arr, warm, cool=(0.8, 0.82, 0.94), tint=(0.8, 0.5, 0.3), post=post)

def stone_field(seed=26):
    """Rough grass running over low hills, strewn with great grey boulders, under a heavy sky with a gleam of evening light."""
    rng, r = rngs(seed)
    hz = 64
    arr = vgrad([(0, "#2b2a33"), (34, "#57545e"), (58, "#7a7680"), (64, "#a8807a")])
    sun = (110, 58)
    halo(arr, *sun, 40, "#c99f68", 0.3, 0.5)
    clouds(arr, rng, 0, 54, "#3d3b46", cover=0.3, sx=40, sy=5, alpha=0.85, lit="#a39fa3", light=sun, lit_a=0.5)
    hills = line(rng, hz - 4, ((40, 5), (12, 1.5)))
    arr[below(hills)] = C("#3a3048")
    fog_layer(arr, 54, 74, "#7a7680", 0.4, rng)
    g = below(line(rng, hz, ((50, 3), (16, 1))))
    n = anoise(rng, 20, 4, 3)
    t = np.clip((YY - hz) / 74, 0, 1)
    arr[g] = ramp(np.clip(0.35 + n * 0.12 + t * 0.3, 0, 1), ["#3d3b46", "#2a3d31", "#3a5241", "#4c6440", "#66804f"])[g]
    shadow = g & (anoise(rng, 30, 8, 2) > 0.4)
    arr[shadow] = mix(arr[shadow], C("#2a3d31"), 0.45)
    pts = []
    for _ in range(26):
        y = hz + 2 + (r.random() ** 1.1) * 72; x = r.uniform(-8, W + 8)
        s = 1.4 + (y - hz) / 72 * 17 * r.uniform(0.6, 1.3)
        pts.append((y, x, s))
    for y, x, s in sorted(pts):
        sh = blob(rng, x + s * 0.5, y + 0.6, s * 1.3, s * 0.3, 0.2, 2)
        arr[sh] = mix(arr[sh], C("#1f2e25"), 0.6)
        b = blob(rng, x, y - s * 0.45, s, s * 0.7, 0.18, max(1.5, s * 0.3)) & (YY < y + 0.5)
        if not b.any(): continue
        facet_shade(arr, rng, b, ["#1c1b22", "#2b2a33", "#3d3b46", "#57545e", "#7a7680"], cell=max(2.5, s * 0.45),
                    normal=(0, -0.4, 1), jitter=0.4, light=(0.6, -0.7, 0.5), warp=0.4)
        lich = b & (noise2(rng, 1.1, 2) > 1.0)
        arr[lich] = mix(arr[lich], C("#86995f"), 0.35)
        base = b & ~np.roll(b, -2, 0)
        grass_tufts(arr, r, base, int(s * 2) + 2, ["#3a5241", "#4c6440", "#66804f"], (1, 3), 0.2)
    for _ in range(700):                            # long grass in front, leaning a little
        y = r.uniform(96, H); x = r.uniform(0, W); L = int(1 + (y - 90) / 14)
        c = C(r.choice(["#3a5241", "#4c6440", "#2a3d31", "#1f2e25", "#66804f"]))
        for k in range(L):
            px, py = int(x + k * 0.25), int(y - k)
            if 0 <= px < W and 0 <= py < H: arr[py, px] = c
    warm = glow(*sun, 140, 0.5) * 0.35
    def post(img): birds(img, r, 3, "#2b2a33", (30, 30, 80, 46))
    return done(arr, warm, cool=(0.88, 0.9, 0.94), tint=(0.5, 0.4, 0.25), post=post)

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
    cliff_shade(arr, rng, cliff, "#6e533a", "#36291f", "#15110e", light_from=-1, streak=10, strata=2, ridges=0.5, bulge=2.2, fine=0.3, scale=14)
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
    """On the deep sea floor: a field of pale mineral chimneys like stacked candle-wax, shimmering water rising off them, faint warm glow, fish passing."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#4b6680"), (40, "#33495f"), (90, "#243447"), (138, "#1a2433")])
    shafts = np.zeros((H, W))
    for x0, w in ((16, 8), (54, 6), (96, 10), (130, 6)):
        shafts += np.exp(-(((XX - x0) - YY * 0.25) / w) ** 2) * np.clip(1 - YY / 120, 0, 1)
    arr[:] = mix(arr, C("#7d9799"), (np.clip(shafts, 0, 1) * 0.28)[..., None])
    bed = below(110 + noise1(rng, W, ((24, 4), (8, 1.5))))
    land(arr, rng, bed, "#33495f", "#1a2433", sx=12, sy=3, tex=0.5)
    pebble = bed & (noise2(rng, 1.2, 2) > 0.9)
    arr[pebble] = mix(arr[pebble], C("#4b6680"), 0.5)
    emit = new_emit()
    chim = [(28, 78, 5, 0.55), (122, 82, 4, 0.55), (102, 70, 6, 0.8), (46, 58, 8, 1.0), (74, 44, 10, 1.0)]
    for cx, top, w, near in sorted(chim, key=lambda c: c[3]):
        base = 112 + (1 - near) * -4
        m = np.zeros((H, W), bool)
        y = base
        while y > top:                              # stacked lumpy tiers, each a little narrower
            t = (base - y) / (base - top); ww = w * (1.25 - t * 0.6) * r.uniform(0.85, 1.15)
            m |= blob(rng, cx + r.uniform(-1.5, 1.5), y, ww, r.uniform(3, 4.5), 0.08, 2.5)
            y -= r.uniform(3, 6)
        for _ in range(3):                          # flanges sticking out sideways
            fy = r.uniform(top + 6, base - 6); fs = r.choice((-1, 1))
            m |= blob(rng, cx + fs * w * 0.9, fy, w * 0.7, 1.6, 0.2, 1.2)
        cols = ["#243447", "#33495f", "#4b6680", "#6f8ba3", "#9fb6c8"] if near > 0.7 else ["#1a2433", "#243447", "#33495f", "#4b6680", "#6f8ba3"]
        facet_shade(arr, rng, m, ["#2b2a33", "#3d3b46", "#57545e", "#7a7680", "#a39fa3"] if near > 0.7 else
                    ["#1c1b22", "#2b2a33", "#3d3b46", "#57545e"], cell=3.5, normal=(0, -0.2, 1), jitter=0.5, light=(-0.4, -1.0, 0.5), warp=0.4)
        arr[m] = mix(arr[m], C("#33495f"), 0.25 + (1 - near) * 0.3)
        rim(arr, m, "#7d9799", 0.45)
        drip = m & (anoise(rng, 1.2, 4, 2) > 0.9)
        arr[drip] = mix(arr[drip], C("#33495f"), 0.4)
        shim = (np.abs(XX - cx - np.sin(YY * 0.8 + cx) * 1.5) < 1.5 + (top - YY) * 0.12) & (YY < top) & (YY > top - 26 * near)
        wav = shim & (np.sin(YY * 1.6 + XX * 0.5) > 0.85)
        arr[wav] = mix(arr[wav], C("#9fb6c8"), 0.2)
    fog_layer(arr, 60, 120, "#33495f", 0.25, rng)
    fish = []
    for gx_, gy_, n_ in ((24, 40, 6), (110, 30, 4)):
        for k in range(n_): fish.append((gx_ + r.uniform(-10, 10), gy_ + r.uniform(-5, 5)))
    for c_ in chim: lava(emit, blob(rng, c_[0], 112 - (1 - c_[3]) * 4, c_[2] * 0.4, 0.8, 0.2, 1), np.full((H, W), 0.15))
    warm = sum(glow(c[0], 112, 14, 0.5) for c in chim) * 0.35
    def post(img):
        d = ImageDraw.Draw(img); a = np.asarray(img).astype(float)
        for x, y in fish:                           # small dark fish, side-on
            x, y = int(x), int(y)
            for px, py in ((x, y), (x + 1, y), (x + 2, y), (x + 1, y - 1), (x + 1, y + 1), (x + 3, y - 1), (x + 3, y + 1)):
                if 0 <= px < W and 0 <= py < H: d.point((px, py), fill=(26, 36, 51))
        for _ in range(110):
            xi, yi = r.randrange(W), r.randrange(H)
            d.point((xi, yi), fill=tuple(int(v) for v in mix(a[yi, xi], C("#7d9799"), 0.3)))
    return done(arr, warm, cool=(0.84, 0.9, 1.0), tint=(0.9, 0.55, 0.35), emit=emit, post=post)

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
    cliff_shade(arr, rng, m, "#8a6a48", "#3d3b46", "#15110e", light_from=1, strata=3, streak=3, ridges=0.5, bulge=2.2, fine=0.3, scale=14)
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
    """On a flint beach under a chalk cliff: sharp knapped blades and a nodule split open, its glassy black heart inside a white crust."""
    rng, r = rngs(seed)
    arr = np.zeros((H, W, 3))
    clf = YY < 34 + noise1(rng, W, ((14, 3), (5, 1)))[None, :]
    n = anoise(rng, 24, 3, 3)
    arr[:] = ramp(np.clip(0.55 + n * 0.1, 0, 1), ["#57545e", "#7a7680", "#a39fa3", "#cfdbe2"])
    arr[clf] = ramp(np.clip(0.7 + anoise(rng, 2, 12, 2)[clf] * 0.08 - YY[clf] / 200, 0, 1), ["#a39fa3", "#cfdbe2", "#e8ede9"])
    bands = clf & (np.abs(np.sin(YY * 0.4 + anoise(rng, 30, 3, 2) * 1.2)) < 0.06)
    arr[bands] = mix(arr[bands], C("#3d3b46"), 0.6)
    for _ in range(110):                            # shingle: rounded grey pebbles, small to large toward us
        y = r.uniform(34, H); x = r.uniform(0, W); s = 0.6 + (y - 34) / 104 * 3.2
        b = blob(rng, x, y, s * 1.3, s * 0.8, 0.2, 1.2)
        c = r.choice([("#3d3b46", "#7a7680"), ("#57545e", "#a39fa3"), ("#2b2a33", "#57545e"), ("#a39fa3", "#cfdbe2")])
        arr[b] = C(c[0]); arr[b & ~np.roll(b, 1, 0)] = C(c[1])
    def flake(pts, ridge=None):
        m = poly_mask(pts)
        shd = np.roll(np.roll(m, 2, 0), 2, 1) & ~m
        arr[shd] = mix(arr[shd], C("#1c1b22"), 0.5)
        cx_ = np.mean([p[0] for p in pts]); cy_ = np.mean([p[1] for p in pts])
        if ridge:                                   # two faces either side of a sharp ridge: one catching light, one in shade
            (x0, y0), (x1, y1) = ridge
            side = (XX - x0) * (y1 - y0) - (YY - y0) * (x1 - x0)
            lit_f = m & (side > 0); dark_f = m & (side <= 0)
            arr[lit_f] = ramp(np.clip(0.55 + np.sin(np.hypot(XX - x0, YY - y0) * 0.9)[lit_f] * 0.06, 0, 1), ["#2b2a33", "#3d3b46", "#57545e"])
            arr[dark_f] = ramp(np.clip(0.4 + np.sin(np.hypot(XX - x1, YY - y1) * 0.9)[dark_f] * 0.06, 0, 1), ["#0b0908", "#15110e", "#1c1b22"])
            rl = m & (np.abs(side) < max(abs(x1 - x0), abs(y1 - y0)) * 0.7)
            arr[rl] = C("#7a7680")
        e = m & ~np.roll(m, 1, 0)
        arr[e] = mix(arr[e], C("#a39fa3"), 0.6)
        return m
    def shard(pts, ridge):
        m = flake(pts, ridge=ridge)
        thin = m & (distance_transform_edt(m) < 1.1)
        arr[thin] = mix(arr[thin], C("#7a7680"), 0.45)
        return m
    shard([(8, 98), (30, 84), (56, 82), (40, 96), (22, 104)], ((10, 98), (54, 83)))
    shard([(84, 126), (104, 104), (136, 96), (122, 114), (100, 128)], ((86, 125), (134, 97)))
    shard([(96, 74), (112, 60), (126, 64), (110, 76)], ((98, 74), (124, 63)))
    shard([(14, 134), (30, 118), (48, 120), (36, 132)], ((16, 133), (46, 121)))
    shard([(112, 88), (124, 80), (138, 86), (128, 92)], ((114, 88), (136, 86)))
    cx, cy, a, b = 70, 102, 18, 13                  # a nodule split open: knobbly white crust round a glassy black face
    outer = blob(rng, cx, cy, a, b, 0.18, 4)
    inner = blob(rng, cx + 1, cy - 1, a - 4, b - 3.5, 0.12, 4) & outer
    shd = np.roll(np.roll(outer, 3, 0), 3, 1) & ~outer
    arr[shd] = mix(arr[shd], C("#1c1b22"), 0.5)
    crust = outer & ~inner
    arr[crust] = ramp(np.clip(0.6 + noise2(rng, 1.2, 2)[crust] * 0.2 - (YY[crust] - cy) / 40, 0, 1), ["#7a7680", "#a39fa3", "#cfdbe2", "#e8ede9"])
    d = np.hypot(XX - cx + 6, YY - cy + 5)
    arr[inner] = ramp(np.clip(0.3 + np.sin(d * 0.7) * 0.06 - (YY - cy) / 60 + (cx - XX) / 120, 0, 1)[inner], ["#0b0908", "#15110e", "#1c1b22", "#2b2a33"])
    spec = inner & (np.abs(d - 7) < 0.7) & (XX < cx)
    arr[spec] = C("#7a7680")
    warm = glow(0, 0, 200, 0.8) * 0.2
    return done(arr, warm, cool=(0.88, 0.88, 0.94), tint=(0.45, 0.36, 0.22))

def pass_(seed=37):
    """Climbing toward a pass: a saddle of snow between two peaks, a trail winding up the stony slope, cairns marking the way."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (30, "#33495f"), (52, "#7e5f6c"), (60, "#a8807a")])
    sun = (74, 56)
    halo(arr, *sun, 40, "#e3bf7a", 0.4, 0.5)
    clouds(arr, rng, 2, 44, "#33495f", cover=0.0, sx=34, sy=4, alpha=0.7, lit="#c99f68", light=sun)
    pts = [(-6, 40), (6, 26), (14, 20), (20, 12), (26, 8), (32, 14), (38, 18), (44, 30), (52, 40), (60, 48), (68, 52), (76, 53),
           (84, 50), (92, 44), (98, 36), (104, 26), (110, 20), (116, 16), (122, 22), (130, 28), (138, 34), (150, 42)]
    prof = np.interp(xs, [p[0] for p in pts], [p[1] + r.uniform(-1, 1) for p in pts]) + _kinked(r, 0, 0, seg=(2, 6), jit=0.6, amp=0.6)
    m, t = profile_relief(arr, rng, prof, "#7a7680", "#3d3b46", "#15110e", light_from=-1, snow=("#cfdbe2", "#7a7680"), snow_depth=4, gully=1.1)
    rim(arr, m, "#e3bf7a", 0.5)
    col_ = m & (np.abs(XX - 76) < 22) & (YY < 64)
    sad = col_ & (YY < prof[None, :] + 8 + noise2(rng, 2, 2) * 2)
    arr[sad] = ramp(np.clip(0.6 + noise2(rng, 2, 2)[sad] * 0.15, 0, 1), ["#7a7680", "#a39fa3", "#cfdbe2"])
    fog_layer(arr, 54, 80, "#7e5f6c", 0.3, rng)
    slope = below(62 + np.abs(xs - 76) * 0.25 + noise1(rng, W, ((16, 2), (6, 1))))
    n = anoise(rng, 14, 3, 3)
    tt = np.clip((YY - 62) / 76, 0, 1)
    arr[slope] = ramp(np.clip(0.45 + n * 0.12 + tt * 0.2, 0, 1), ["#2b2a33", "#3d3b46", "#584230", "#3a5241", "#4c6440"])[slope]
    for _ in range(90):
        y = r.uniform(64, H); x = r.uniform(0, W); s = 0.5 + (y - 62) / 76 * 3
        b = blob(rng, x, y, s * 1.3, s * 0.8, 0.3, 1.2) & slope
        arr[b] = C("#2b2a33"); arr[b & ~np.roll(b, 1, 0)] = C("#7a7680")
    trail = [(76, 56)]; x, y = 76.0, 56.0
    for i in range(90):                             # the trail: long easy traverses, a few tighter bends where it steepens
        y += 0.95; tt_ = (y - 56) / 82
        x = 76 + math.sin(tt_ * 7.5 + 0.4) * (4 + tt_ * 26) + math.sin(tt_ * 19) * tt_ * 3
        trail.append((x, y))
    path = curve_mask(trail, [0.5 + (p[1] - 56) / 82 * 4 for p in trail]) & (slope | sad)
    arr[path] = ramp(np.clip(0.5 + noise2(rng, 1.5, 2)[path] * 0.2, 0, 1), ["#6e533a", "#8a6a48", "#a8845a"])
    pe = (distance_transform_edt(~path) < 1.4) & ~path & slope
    arr[pe] = mix(arr[pe], C("#15110e"), 0.55)
    for k, (fx, sc) in enumerate(((0.12, 0.7), (0.4, 1.4), (0.75, 2.4))):
        ix = int(fx * len(trail)); cx_, cy_ = trail[ix]; cx_ += 4 + sc * 2
        for j in range(3):
            st = blob(rng, cx_, cy_ - j * sc * 1.4, sc * (1.5 - j * 0.3), sc * 0.7, 0.2, 1.5)
            arr[st] = C("#2b2a33"); arr[st & ~np.roll(st, 1, axis=0)] = C("#a39fa3")
    grass_tufts(arr, r, slope & (YY > 90), 140, ["#3a5241", "#4c6440", "#584230"], (1, 3), 0.3)
    warm = glow(*sun, 120, 0.6) * 0.45
    def post(img): wind(img, r, 16, "#cfdbe2", (40, 40, 110, 70), (6, 14), 0.25)
    return done(arr, warm, cool=(0.84, 0.86, 0.96), tint=(0.6, 0.42, 0.24), post=post)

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
    pts = sorted((80 + (r.random() ** 1.5) * 58, r.uniform(-4, W + 4)) for _ in range(46))
    for y, x in pts:
        s = 0.8 + (y - 80) / 58 * 6 * r.uniform(0.6, 1.3)
        shadow = blob(rng, x + s * 1.6, y + 0.5, s * 2.2, s * 0.35, 0.2, 2)
        arr[shadow] = mix(arr[shadow], C("#2a2019"), 0.6)
        broadleaf(arr, rng, x, y - s * 0.6, s * 1.1, s * 0.75, "#1f2e25", "#3a5241", "#86995f" if False else "#66804f", light_from=-1, rough=0.45)
    grass_tufts(arr, r, g & (YY > 96), 160, ["#8a6a48", "#a8845a", "#6e533a"], (1, 3), 0.3)
    gx_, gy_ = 98, 112
    for k in range(26):
        x = gx_ + int(math.sin(k * 0.15) * 3 + k * 0.15)
        arr[gy_ - k, x:x + (2 if k < 16 else 1)] = C("#1f1813")
    for bx, by, rx, ry in ((92, 84, 12, 5), (108, 82, 13, 5), (100, 78, 10, 4)):
        broadleaf(arr, rng, bx, by, rx, ry, "#1f2e25", "#3a5241", "#66804f", light_from=-1, rough=0.5)
    sh_ = blob(rng, gx_ + 16, gy_ + 1, 22, 2, 0.2, 2); arr[sh_] = mix(arr[sh_], C("#2a2019"), 0.5)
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
    """From a hill at evening: a river fanning out across the marshes in a spread of channels to the sea, reeds in front."""
    rng, r = rngs(seed)
    hz = 36
    arr = vgrad([(0, "#243447"), (18, "#4b6680"), (30, "#a8807a"), (36, "#c99f68")])
    sun = (104, 34)
    halo(arr, *sun, 40, "#f4dca0", 0.4, 0.5)
    clouds(arr, rng, 4, 36, "#4b6680", cover=-0.05, sx=40, sy=3, alpha=0.6, lit="#e3bf7a", light=sun)
    dy = np.maximum(YY - hz, 0.3)
    K = 64.0
    z = K / dy; xw = (XX - 72) / dy
    coast = 4.2 + 0.7 * np.sin(xw * 1.3 + 1) + 0.4 * np.sin(xw * 3.1)
    ground = (YY > hz) & (z < coast)
    seaw = (YY > hz) & ~ground
    water(arr, rng, YY > hz, hz, "#6f8ba3", "#33495f", refl=0.6, wob=1.2)
    n = anoise(rng, 10, 3, 2)
    land_col = ramp(np.clip(0.45 + n * 0.15 - (1 - np.clip(dy / 60, 0, 1)) * 0.15, 0, 1), ["#1f2e25", "#2a3d31", "#3a5241", "#4c6440"])
    arr[ground] = land_col[ground]
    chans = []
    seglen = [0.6, 0.7, 0.9, 20.0]
    def add(x0, z0, slope, w, depth):
        L = seglen[depth]
        chans.append((x0, z0, slope, w, depth, L, r.uniform(0, 6)))
        if depth < 3:
            for s_ in (-1, 1):
                add(x0 + slope * L, z0 + L, slope * 0.45 + s_ * r.uniform(0.5, 1.2) * (1 + depth * 0.3), w * 0.75, depth + 1)
    add(-1.6, 0.6, 1.2, 0.09, 0)
    wm = np.zeros((H, W), bool)
    for x0, z0, slope, w, depth, L, ph in chans:
        zz = z - z0
        xc = x0 + slope * zz + 0.08 * (1 + depth) * np.sin(zz * 5 + ph) * np.clip(zz * 3, 0, 1)
        wm |= ground & (zz > -0.02) & (zz < L + 0.02) & (np.abs(xw - xc) < w * (1 + zz * 0.5))
    for _ in range(10):                             # cross-channels and side braids linking the distributaries
        z0 = r.uniform(1.0, 3.8); x0 = r.uniform(-2.5, 2.5); sl = r.uniform(-1.5, 1.5)
        zz = z - z0
        xc = x0 + sl * zz + 0.1 * np.sin(zz * 6)
        wm |= ground & (zz > 0) & (zz < r.uniform(0.4, 1.0)) & (np.abs(xw - xc) < 0.03 * (1 + zz))
    lag = ground & (z > coast - 0.8) & (anoise(rng, 20, 2, 2) > 0.1)
    wm |= lag
    wm = gaussian_filter(wm.astype(float), 0.5) > 0.45
    water(arr, rng, wm, hz, "#a8807a", "#4b6680", refl=0.85, wob=0.4, darken=0.95, ripples=0.03)
    bank = ground & ~wm & (distance_transform_edt(~wm) < 1.3)
    arr[bank] = mix(arr[bank], C("#a8845a"), 0.45)
    mouths = (np.abs(z - coast) < 0.4) & seaw
    arr[mouths] = mix(arr[mouths], C("#6e533a"), 0.3)
    fog_layer(arr, 40, 70, "#a8807a", 0.35, rng)
    glitter(arr, r, sun[0], hz + 1, 60, "#f4dca0", 1, 4, 0.5, 0.6)
    hill = below(120 + noise1(rng, W, ((20, 4), (6, 1.5))) + (xs - 72) ** 2 * 0.002)
    land(arr, rng, hill, "#2a3d31", "#121a15", sx=8, sy=3, tex=0.6)
    rim(arr, hill, "#a8845a", 0.5)
    for _ in range(340):                            # reeds in front, against the view
        x = r.uniform(-2, W + 2); yb = r.uniform(120, H + 4); L = int(r.uniform(6, 20) * (0.6 + (yb - 120) / 30))
        lean = r.uniform(-0.15, 0.1); c = r.choice(["#121a15", "#1f2e25", "#2a3d31", "#584230", "#36291f"])
        for k in range(L):
            px, py = int(x + lean * k), int(yb - k)
            if 0 <= px < W and 0 <= py < H: arr[py, px] = C(c)
        if r.random() < 0.3:
            for k in range(3):
                px, py = int(x + lean * L), int(yb - L - k)
                if 0 <= px < W and 0 <= py < H: arr[py, px] = C("#463426")
    warm = glow(*sun, 160, 0.5) * 0.45
    def post(img): birds(img, r, 6, "#1a2433", (30, 14, 110, 32))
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
    pool = blob(rng, 58, 104, 30, 10, 0.3, 4) | blob(rng, 88, 100, 20, 7, 0.35, 3) | blob(rng, 74, 110, 16, 5, 0.3, 3)
    d = np.clip(1 - distance_transform_edt(pool) / 9, 0, 1)
    dd = distance_transform_edt(~pool)
    lobes = (anoise(rng, 10, 3, 2) > -0.1) & (YY > 100)
    terr = (dd < 3 + noise2(rng, 2, 2) * 2.5) & ~pool & (lobes | (noise2(rng, 2, 2) > 0.6))
    arr[terr] = ramp(np.clip(dd / 5 + noise2(rng, 1.5, 2) * 0.25, 0, 1), ["#a8845a", "#8a6a48", "#6e533a", "#6f8ba3"])[terr]
    steps = terr & (np.sin(dd * 2.2 + noise2(rng, 2, 2)) > 0.7)
    arr[steps] = mix(arr[steps], C("#c99f68"), 0.4)
    arr[pool] = ramp(np.clip(0.7 - d * 0.6, 0, 1), ["#17242a", "#203239", "#2c434a", "#3d585e", "#587378"])[pool]
    water(arr, rng, pool, 90, "#2c434a", "#203239", refl=0.25, wob=1, darken=1.0, ripples=0.15, rip_col="#a9bcbc")
    for x, y, s in ((22, 100, 10), (108, 96, 8), (120, 120, 14), (14, 126, 12), (90, 124, 7), (40, 118, 6)):
        b = blob(rng, x, y, s, s * 0.7, 0.3, 2.5)
        shade_mask(arr, rng, b, "#57545e", "#2b2a33", "#10181a", light_from=1, bulge=2, ridges=2, scale=3)
        cap = b & (YY < y - s * 0.25 + noise2(rng, 1.5, 2) * 1.5)
        arr[cap] = ramp(noise2(rng, 2, 2)[cap] * 0.2 + 0.6, ["#6f8ba3", "#9fb6c8", "#cfdbe2"])
    for x in (46, 62, 78, 92):
        plume(arr, rng, x, 104, 76, 5, 18, "#cfdbe2", 0.5, lean=-0.1, wisp=1.0)
    hl = glow(66, 92, 40, 0.8) * (YY < 104)
    arr[:] = mix(arr, C("#c99f68"), (hl * 0.25)[..., None])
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
    """A great cone erupting on a dark plain at night: a dull fire in the crater, lava running down its flanks and out across the plain, ash over all of it."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#0b0908"), (40, "#15110e"), (80, "#1c1b22"), (104, "#2b2a33")])
    stars(arr, r, 18, 40, ("#57545e", "#7a7680"))
    hz = 104
    for i in range(18):                             # the ash column, leaning downwind, its underside lit dull red
        x = 70 + i * 2.6 + math.sin(i) * 3; y = 34 - i * 2.4; rad = 6 + i * 1.5
        bl = blob(rng, x, y, rad, rad * 0.7, 0.35, 3)
        sh_ = np.clip((YY - (y - rad * 0.4)) / (rad * 1.5), 0, 1)
        col = ramp(np.clip(0.3 + sh_ * 0.4 - i * 0.02 + noise2(rng, 2, 2) * 0.12, 0, 1), ["#15110e", "#1c1b22", "#2b2a33", "#3d3b46", "#3a1614"])
        arr[bl] = mix(arr[bl], col[bl], 0.85)
    ash = np.clip(anoise(rng, 20, 30, 2) * 0.5 + 0.5, 0, 1) * np.clip((XX - 60) / 80, 0, 1) * np.clip(1 - YY / 140, 0, 1)
    arr[:] = mix(arr, C("#2b2a33"), (ash * 0.45)[..., None])
    prof, m = mountain(arr, rng, 68, 38, hz + 2, 78, "#36291f", "#0b0908", light_from=-1, mid="#1c1b22", rough=2.2, soft=False)
    m &= YY <= hz + 2
    g = YY > hz + noise1(rng, W, ((20, 1),))[None, :] - 1
    n = anoise(rng, 20, 2, 3)
    arr[g] = ramp(np.clip(0.3 + n * 0.12 + (YY - hz) / 200, 0, 1), ["#0b0908", "#15110e", "#1c1b22", "#2b2a33"])[g]
    emit = new_emit()
    flows = np.zeros((H, W), bool)
    for x0, side, ph in ((66, -1, 0.5), (70, 1, 1.8)):
        pts = [(x0, 40)]
        x, y = float(x0), 40.0
        while y < H + 2:                            # down the flank, then spreading out over the plain toward us
            y += 1.0
            slope_dx = side * (0.55 if y < hz else 0.15) + math.sin(y * 0.15 + ph) * 0.5
            x += slope_dx
            pts.append((x, y))
        ws = [0.4 + max(0, (p[1] - 40)) / 100 * (1.4 if p[1] < hz else 3.0) for p in pts]
        flows |= curve_mask(pts, ws)
    crust = flows & (noise2(rng, 1.2, 2) > 0.4)
    t = np.clip((YY - 40) / 98, 0, 1)
    lava(emit, flows & ~crust, np.clip(0.42 - t * 0.2 + noise2(rng, 1.4, 1) * 0.06, 0.08, 1))
    arr[crust] = C("#15110e")
    lava(emit, blob(rng, 68, 39, 5, 2, 0.3, 2), np.full((H, W), 0.4))
    warm = gaussian_filter(flows.astype(float), 4) * 1.4 + glow(68, 36, 60) * 0.6 + glow(68, 36, 14) * 0.3
    def post(img):
        specks(img, r, 12, ["#742f26", "#8e3a22"], area=(54, 16, 86, 44), drift=1)
        specks(img, r, 120, ["#57545e", "#3d3b46", "#2b2a33"], area=(0, 0, W, H), drift=-1)
    return done(arr, warm, cool=(0.78, 0.76, 0.84), tint=(0.9, 0.48, 0.3), emit=emit, post=post)

def sea_cliff(seed=44):
    """A high headland in a gale: layered grey rock stepping in and out down its face, a grass lip on top, surf exploding at its foot."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#10181a"), (30, "#203239"), (60, "#3d585e"), (70, "#7d9799")])
    clouds(arr, rng, 0, 64, "#17242a", cover=0.35, sx=26, sy=6, alpha=0.9, lit="#587378", light=(126, 66), lit_a=0.6)
    halo(arr, 126, 68, 40, "#a9bcbc", 0.35, 0.4)
    hz = 70
    for x0, ht in ((112, 58), (134, 63)):
        m = (XX < x0 + (YY - ht) * 0.3) & (XX > x0 - 30) & (YY > ht + noise1(rng, W, ((8, 1.5),))[None, :]) & (YY <= hz)
        arr[m] = mix(arr[m], C("#2c434a"), 0.8)
    sea = YY > hz
    water(arr, rng, sea, hz, "#2c434a", "#10181a", refl=0.3, wob=3, ripples=0.5, rip_col="#7d9799")
    t = np.clip((YY - hz) / 68, 0, 1)
    for k in range(14):                             # crisp swell lines, longer close up
        y0 = hz + 2 + (k / 13) ** 1.6 * 64; x = -4.0; ph = r.uniform(0, 6)
        while x < W + 4:
            L = r.uniform(5, 12) * (1 + (y0 - hz) / 40)
            for j in range(int(L)):
                xx = int(x + j); yy = int(round(y0 + math.sin((x + j) * 0.09 + ph) * (0.5 + (y0 - hz) * 0.04)))
                if 0 <= xx < W and hz < yy < H:
                    arr[yy, xx] = mix(arr[yy, xx], C("#7d9799"), 0.55)
                    if yy + 1 < H: arr[yy + 1, xx] = mix(arr[yy + 1, xx], C("#10181a"), 0.35)
            x += L + r.uniform(6, 18)
    cy = np.arange(H, dtype=float)
    layer = np.floor((cy + noise1(rng, H, ((10, 2),))) / 9).astype(int)
    off = np.array([r.uniform(-5, 5) for _ in range(40)])[np.clip(layer, 0, 39)]
    edge = 56 + off + noise1(rng, H, ((6, 1.5), (3, 0.6))) + np.clip(cy - 112, 0, None) * 0.5 - np.clip(24 - cy, 0, None) * 0.6
    edge = gaussian_filter(edge, 0.8)
    topl = 14 + np.clip(xs - 20, 0, None) * 0.08 + noise1(rng, W, ((10, 2), (4, 0.8)))
    cliff = (XX < edge[:, None]) & below(topl)
    cliff_shade(arr, rng, cliff, "#57545e", "#2b2a33", "#0b0908", light_from=1, strata=0.7, gully=1.2, tex=2)
    lipm = cliff & ~np.roll(cliff, -1, 1)
    arr[lipm] = mix(arr[lipm], C("#7d9799"), 0.55)
    turf = cliff & (YY < topl[None, :] + 3 + noise2(rng, 2, 2) * 1.5)
    arr[turf] = ramp(noise2(rng, 1.5, 2)[turf] * 0.4 + 0.4, ["#16211b", "#2a3d31", "#3a5241"])
    rim(arr, turf, "#4c6440", 0.6)
    for _ in range(8):
        x = r.uniform(edge[124] - 4, edge[124] + 22); y = r.uniform(122, 136); s = r.uniform(2, 5)
        b = blob(rng, x, y, s * 1.3, s * 0.8, 0.3, 1.5) & ~cliff
        facet_shade(arr, rng, b, ["#0b0908", "#1c1b22", "#2b2a33", "#3d3b46"], cell=3, light=(0.8, -0.4, 0.5))
    surf = sea & ~cliff & (distance_transform_edt(~cliff) < 6 + noise2(rng, 2, 2) * 3) & (YY > 112)
    arr[surf] = mix(arr[surf], C("#cfdbe2"), 0.6)
    plume(arr, rng, 62, 132, 54, 6, 18, "#a9bcbc", 0.5, lean=-0.2, wisp=1.0)
    def post(img):
        wind(img, r, 40, "#a9bcbc", (0, 0, W, 130), (6, 18), 0.35, dy=0.08)
        birds(img, r, 4, "#cfdbe2", (70, 40, 110, 66))
    return done(arr, glow(126, 68, 80) * 0.2, cool=(0.86, 0.92, 0.96), tint=(0.3, 0.3, 0.3), post=post)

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
    """A young black cinder cone alone on a dark plain at dusk, its crater rim glowing faintly, a smaller older cone behind, cinders everywhere."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (28, "#3a3048"), (56, "#7e5f6c"), (70, "#c99f68")])
    sun = (20, 70)
    halo(arr, *sun, 50, "#e3bf7a", 0.4, 0.5)
    clouds(arr, rng, 4, 54, "#3a3048", cover=-0.15, sx=44, sy=3, alpha=0.55, lit="#c99f68", light=sun)
    hz = 80
    def cone(cx, top, rim_w, base_y, half, col, gloww=0.0):
        dx = np.abs(xs - cx)
        prof = np.where(dx < rim_w, top + (dx / rim_w) ** 2 * 1.2 - 1.2 + 1.2,
                        top + 1.2 + (np.clip(dx - rim_w, 0, None) / (half - rim_w)) ** 1.35 * (base_y - top))
        prof = gaussian_filter(prof + noise1(rng, W, ((6, 0.5),)) * np.clip((dx - rim_w) / 10, 0, 1), 0.6)
        m = below(prof) & (YY <= base_y)
        f = np.clip((YY - top) / (base_y - top), 0, 1)
        gul = np.sin(np.arctan2(XX - cx, YY - top + 6) * 40 + anoise(rng, 3, 10, 2) * 0.8)
        side = np.clip((cx - XX) / half, -1, 1)
        tone = np.clip(0.32 + side * 0.22 + gul * 0.06 + f * 0.06, 0, 0.999)
        pal = np.array([C(c) for c in col])
        arr[m] = pal[(tone * len(col)).astype(int)][m]
        rim(arr, m, "#7e5f6c", 0.5, side=1)
        return prof, m
    cone(112, 58, 6, hz + 1, 30, ["#1c1b22", "#2b2a33", "#3d3b46", "#57545e"])
    fog_layer(arr, 56, 84, "#7e5f6c", 0.35, rng)
    prof, m = cone(62, 40, 9, hz + 2, 50, ["#0b0908", "#15110e", "#1c1b22", "#2b2a33", "#3d3b46"])
    emit = new_emit()
    rimline = (np.abs(YY - prof[None, :]) < 0.8) & (np.abs(XX - 62) < 9)
    lava(emit, rimline & (noise2(rng, 1, 1) > -0.6), np.full((H, W), 0.35))
    halo(arr, 62, 38, 16, "#742f26", 0.4, 0.6)
    plume(arr, rng, 62, 39, 22, 3, 10, "#3d3b46", 0.4, lean=0.4)
    g = YY > hz + noise1(rng, W, ((24, 1),))[None, :]
    n = anoise(rng, 20, 2, 3)
    rip = np.sin(YY * 1.3 + n * 4 + XX * 0.02)
    arr[g & ~m] = ramp(np.clip(0.4 + rip * 0.1 + n * 0.1 - (YY - hz) / 220, 0, 1), ["#0b0908", "#15110e", "#1c1b22", "#2b2a33", "#3d3b46"])[g & ~m]
    for _ in range(70):
        y = r.uniform(hz + 2, H); x = r.uniform(0, W); s = 0.5 + (y - hz) / 58 * 2.8
        b = blob(rng, x, y, s * 1.3, s, 0.35, 1.2)
        arr[b] = C("#0b0908"); arr[b & ~np.roll(b, 1, 0)] = C("#57545e")
    warm = glow(62, 40, 26) * 0.7 + glow(*sun, 160, 0.5) * 0.35
    def post(img): specks(img, r, 10, ["#b8532c", "#d9783a"], area=(52, 28, 74, 42), drift=1)
    return done(arr, warm, cool=(0.84, 0.84, 0.94), tint=(0.9, 0.5, 0.3), emit=emit, post=post)

def canyon(seed=48):
    """From the rim of the great canyon: rows of stepped mesas and temples going back into the haze, cliff bands and slopes, the river far down."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (24, "#4b6680"), (44, "#a8807a"), (52, "#c99f68")])
    sun = (20, 46)
    halo(arr, *sun, 50, "#e3bf7a", 0.4, 0.6)
    clouds(arr, rng, 2, 40, "#6f8ba3", cover=-0.05, sx=30, sy=6, alpha=0.6, lit="#e3bf7a", light=sun, lit_a=0.7)
    rows = [(52, 0.6, 10), (66, 0.45, 16), (84, 0.25, 22), (104, 0.08, 28)]
    for ri, (base, haze, amp) in enumerate(rows):
        hump = np.zeros(W); x = r.uniform(-20, 0)
        while x < W + 20:
            w = r.uniform(10, 26) * (1 + ri * 0.3); h_ = amp * r.uniform(0.3, 1.0)
            hump = np.maximum(hump, h_ * np.clip(1 - np.abs(xs - x) / w, 0, 1) ** 0.5)
            x += w * r.uniform(0.8, 1.6)
        step = 3 + ri * 1.5
        fr = np.mod(hump, step) / step
        stairs = np.floor(hump / step) * step + step * np.clip((fr - 0.55) / 0.45, 0, 1)
        prof = base - stairs + noise1(rng, W, ((4, 0.4),))
        m = below(prof)
        band = np.sin((YY + anoise(rng, 40, 2, 2) * 1.2) * (2.2 / step) * math.pi * 0.5)
        cliffband = band > 0.1
        sl = np.gradient(gaussian_filter(prof, 1.0))
        face = np.tanh(-gaussian_filter(sl, 2)[np.clip(XX, 0, W - 1).astype(int)] * 1.0)
        lit = np.clip(0.5 + face * 0.3 + anoise(rng, 1.6, 8, 2) * 0.05, 0, 0.999)
        pal_c = np.array([C(c) for c in ["#463426", "#7e5f6c", "#a8807a", "#a8845a", "#c99f68"]])
        pal_s = np.array([C(c) for c in ["#2a2019", "#36291f", "#584230", "#6e533a", "#8a6a48"]])
        col = np.where(cliffband[..., None], pal_c[(lit * 5).astype(int)], pal_s[(lit * 5).astype(int)])
        col = mix(col, C("#a8807a"), haze)
        arr[m] = col[m]
        tops = m & ~np.roll(m, 1, 0)
        arr[tops] = mix(arr[tops], C("#e3bf7a"), 0.55 * (1 - haze))
        fog_layer(arr, base - 6, base + 6, "#a8807a", 0.28 - ri * 0.05, rng)
    gorge = (YY > 112) & (YY < 118 + noise1(rng, W, ((12, 2),))[None, :])
    arr[gorge] = ramp(np.clip(0.3 + noise2(rng, 2, 2)[gorge] * 0.1, 0, 1), ["#15110e", "#2a2019", "#36291f"])
    riv = (np.abs(YY - 115 - np.sin(xs * 0.07)[None, :] * 1.5) < 0.6) & gorge & (np.sin(xs * 0.3)[None, :] > -0.5)
    arr[riv] = C("#6f8ba3")
    nprof = 122 + noise1(rng, W, ((18, 4), (6, 1.5))) - np.clip(xs - 80, 0, None) * 0.2
    m, t = profile_relief(arr, rng, nprof, "#8a6a48", "#584230", "#2a2019", light_from=-1, gully=0.6)
    rim(arr, m, "#e3bf7a", 0.6)
    conifer(arr, r, 122, 130, 18, "#121a15", lit="#2a3d31", light_from=-1)
    grass_tufts(arr, r, m, 40, ["#3a5241", "#584230"], (1, 3), 0.2)
    warm = glow(*sun, 170, 0.6) * 0.5
    def post(img): birds(img, r, 2, "#2a2019", (60, 26, 100, 40))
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
    chain = [(144, 52, 30, 0.8), (124, 44, 34, 0.68), (100, 36, 40, 0.52), (74, 28, 46, 0.38), (44, 18, 56, 0.2)]
    for i, (px, py, hw, haze) in enumerate(chain):
        prof = np.full(W, 999.0)
        for k in range(4):                          # a summit and its shoulders, uneven, none of them a clean cone
            cx_ = px + r.uniform(-hw * 0.7, hw * 0.4) * (k > 0); cy_ = py + (k > 0) * r.uniform(4, 12) + 0
            w_ = hw * r.uniform(0.45, 1.0) * (1 if k else 1.1)
            prof = np.minimum(prof, cy_ + (np.abs(xs - cx_) / w_) ** r.uniform(1.1, 1.5) * w_ * 0.9)
        prof = prof + _kinked(r, 0, 0, seg=(2, 6), jit=0.6, amp=0.8) + noise1(rng, W, ((8, 1.2),))
        lit = ["#9fb6c8", "#7d9799", "#6f8ba3", "#587378", "#4b6680"][i]
        mid = ["#6f8ba3", "#587378", "#4b6680", "#33495f", "#243447"][i]
        dk = ["#4b6680", "#33495f", "#243447", "#1a2433", "#10181a"][i]
        m, _ = profile_relief(arr, rng, prof, lit, mid, dk, light_from=1, snow=("#cfdbe2", "#7d9799"), snow_depth=2 + i * 0.6, gully=0.9)
        rim(arr, m, "#e3bf7a" if i < 3 else "#a8807a", 0.4)
        fog_layer(arr, py + hw * 0.6, py + hw * 1.3, "#a8807a", haze, rng)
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
    """High on a volcano on a clear cold morning: jets of steam roaring out of vents ringed with sulphur crystals, the summit ridge above."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (30, "#33495f"), (70, "#7d9799"), (90, "#9fb6c8")])
    sun = (126, 30)
    halo(arr, *sun, 50, "#f4dca0", 0.35)
    mountain2(arr, rng, r, 30, 14, 70, 44, "#7a7680", "#2b2a33", light_from=1, mid="#57545e", rough=2.5,
              snow=("#cfdbe2", "#7a7680"), snow_depth=4, shoulders=3)
    slope = 46 + xs * 0.22 + noise1(rng, W, ((24, 5), (8, 1.5)))
    sm = below(slope)
    land(arr, rng, sm, "#7a7680", "#3d3b46", sx=10, sy=4, tex=0.6, dark="#2b2a33", dark_a=0.4)
    ochre = sm & (anoise(rng, 14, 5, 2) > 0.3)
    arr[ochre] = mix(arr[ochre], C("#8a6a48"), 0.35)
    vents = [(30, 68, 54, 4), (60, 76, 60, 5), (96, 82, 70, 6), (40, 104, 44, 6), (118, 100, 56, 7), (78, 120, 40, 8)]
    for x, y, h, w in vents:
        d = np.hypot((XX - x) / (w * 2.0), (YY - y) / (w * 0.8)) + noise2(rng, 1.2, 2) * 0.45
        crust = sm & (d < 1) & (noise2(rng, 1, 1) > -0.4)
        arr[crust] = mix(arr, ramp(np.clip(1 - d, 0, 1), ["#7a7680", "#8a6a48", "#a8845a", "#c99f68"]), 0.55)[crust]
        crys = crust & (noise2(rng, 0.8, 1) > 1.3)
        arr[crys] = C("#f4dca0")
        hole = blob(rng, x, y, w * 0.45, 1.3, 0.3, 1.5)
        arr[hole] = C("#15110e")
    for x, y, h, w in vents:                        # tight jets near the vent, opening out higher up and bending in the wind
        plume(arr, rng, x, y, h, 1.0, w * 1.6, "#e8ede9", 0.9, lean=0.1, wisp=0.5, curve=-0.5)
    warm = glow(*sun, 160) * 0.3
    def post(img): wind(img, r, 20, "#cfdbe2", (0, 0, W, 70), (8, 18), 0.25)
    return done(arr, warm, cool=(0.9, 0.92, 0.98), tint=(0.5, 0.42, 0.25), post=post)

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
    """Boulders of black volcanic glass under the moon, broken into curved shell-like faces that hold soft reflections."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#0b0908"), (40, "#1c1b22"), (70, "#3a3048")])
    stars(arr, r, 50, 54, ("#a39fa3", "#7a7680", "#cfdbe2"))
    moon = (30, 18)
    halo(arr, *moon, 40, "#a39fa3", 0.3)
    disc(arr, *moon, 5, "#e8ede9", "#cfdbe2")
    far = line(rng, 64, ((30, 4), (10, 1.5)))
    arr[below(far)] = C("#1c1b22")
    fog_layer(arr, 58, 78, "#3a3048", 0.35, rng)
    g = below(line(rng, 76, ((30, 2),)))
    land(arr, rng, g, "#1c1b22", "#0b0908", sx=10, sy=3, tex=0.5)
    rocks = [(118, 80, 14, 9), (22, 84, 16, 10), (72, 92, 30, 20), (124, 118, 26, 20), (22, 124, 26, 18)]
    for cx, cy, a, b in sorted(rocks, key=lambda t: t[1]):
        pts = []
        nv = r.randint(8, 12)
        for i in range(nv):
            t = i / nv * 2 * math.pi + r.uniform(-0.15, 0.15)
            rr = r.uniform(0.7, 1.05) * (1.25 if math.sin(t) < -0.6 and r.random() < 0.5 else 1)
            pts.append((cx + math.cos(t) * a * rr, cy - b * 0.5 + math.sin(t) * b * rr))
        m = poly_mask(pts, smooth=0.6) & (YY < cy + b * 0.5)
        sh = blob(rng, cx + a * 0.4, cy + b * 0.5, a * 1.1, 2.5, 0.2, 2) & ~m
        arr[sh] = C("#0b0908")
        _knapped(arr, rng, r, m, light=(-0.55, -0.7, 0.45), cols=("#0b0908", "#15110e", "#1c1b22", "#2b2a33", "#3d3b46"),
                 hi="#57545e", spec="#57545e", cell=max(6, a * 0.3), ripple=0.6, rip_amt=0.0, crest_at=0.995)
        upper = m & ~np.roll(m, 2, 0) & (XX < cx + a * 0.2)
        arr[upper] = mix(arr[upper], C("#57545e"), 0.5)
    def post(img):
        a = np.asarray(img).copy(); d = ImageDraw.Draw(img)
        for _ in range(40):
            x, y = r.randint(0, W - 1), r.randint(70, H - 1)
            if a[y, x].mean() > 70: d.point((x, y), fill=(122, 118, 128))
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
    """A table mountain standing alone above the forest: sheer buttressed walls, a flat green top, cloud caught at its waist."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (40, "#4b6680"), (78, "#9fb6c8")])
    sun = (130, 30)
    clouds(arr, rng, 6, 50, "#6f8ba3", cover=0.0, sx=26, sy=6, alpha=0.6, lit="#cfdbe2", light=sun)
    top = 34 + noise1(rng, W, ((18, 2.0), (6, 0.8), (3, 0.3)))
    cy = np.arange(H, dtype=float)
    lx_ = 26 + _kinked(r, 0, 0, seg=(3, 8), jit=0.25, amp=1.2)[:H] * 0 + noise1(rng, H, ((10, 2.5), (4, 1.0))) - np.clip(cy - 36, 0, None) * 0.12
    rx_ = 104 + noise1(rng, H, ((10, 2.5), (4, 1.0))) + np.clip(cy - 36, 0, None) * 0.12
    pl = (XX > lx_[:, None]) & (XX < rx_[:, None]) & below(top) & (YY < 92)
    buttress = np.sin((XX - 26) * 0.32 + anoise(rng, 2, 10, 2) * 1.2)
    f = np.clip((YY - top[None, :]) / 50, 0, 1)
    sun_side = np.clip((XX - 64) / 40, -1, 1)
    band = np.round(np.sin(YY * 0.8 + anoise(rng, 26, 2, 2) * 1.3) * 1.5) / 1.5
    tone = np.clip(0.5 + sun_side * 0.22 + buttress * 0.12 + band * 0.06 - f * 0.1, 0, 0.999)
    pal = np.array([C(c) for c in ["#1c1b22", "#2b2a33", "#3d3b46", "#57545e", "#7a7680", "#a39fa3"]])
    arr[pl] = pal[(tone * 6).astype(int)][pl]
    rim(arr, pl, "#cfdbe2", 0.5, side=-1)
    cap = pl & (YY < top[None, :] + 2.5 + noise2(rng, 2, 2))
    arr[cap] = ramp(noise2(rng, 1.4, 2)[cap] * 0.3 + 0.5, ["#1f2e25", "#3a5241", "#4c6440"])
    rim(arr, cap, "#86995f", 0.5)
    fall = (np.abs(XX - 92 - (YY - 38) * 0.03) < 0.7) & pl & (YY > 37) & (YY < 74)
    arr[fall] = mix(arr[fall], C("#cfdbe2"), 0.7)
    clouds(arr, rng, 58, 82, "#cfdbe2", cover=-0.25, sx=18, sy=4, alpha=0.45, lit="#e8ede9", light=sun)
    forest = below(76 + np.abs(xs - 64) * 0.35 + noise1(rng, W, ((14, 3), (5, 1)))) & ~(pl & (YY < 78))
    land(arr, rng, forest, "#2a3d31", "#121a15", sx=16, sy=3, tex=0.5)
    for _ in range(140):                            # the same forest on the slopes as on the plain in front
        y = r.uniform(72, 138); x = r.uniform(0, W)
        if not forest[int(min(y, H - 1)), int(x)]: continue
        s = 0.6 + (y - 72) / 66 * 3.5
        broadleaf(arr, rng, x, y, s * 1.3, s, "#121a15", "#1f2e25", "#3a5241", light_from=1, rough=0.3)
    fog_layer(arr, 80, 104, "#9fb6c8", 0.35, rng)
    warm = glow(*sun, 130) * 0.25
    def post(img): birds(img, r, 3, "#1a2433", (100, 50, 130, 66))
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
    """Inside the rainforest: a giant on buttress roots, lianas hanging, ferns at your feet, light coming down in shafts through the steaming air."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#2a3d31"), (40, "#3a5241"), (80, "#3d585e"), (138, "#121a15")])
    for k, (n, col, wr, fogs) in enumerate(((14, "#587378", (2, 5), 0.4), (10, "#3a5241", (4, 8), 0.3), (6, "#2a3d31", (6, 11), 0.2))):
        for _ in range(n):
            x = r.uniform(-4, W); w = r.uniform(*wr)
            arr[:120, int(max(0, x)):int(max(0, x + w))] = mix(arr[:120, int(max(0, x)):int(max(0, x + w))], C(col), 0.9)
        fog_layer(arr, 10, 120, "#7d9799", fogs, rng)
    sh = np.zeros((H, W))
    for x0 in (40, 64, 80, 104):
        u = (XX - x0) - YY * 0.35
        sh += np.exp(-(u / 3.5) ** 2) * np.clip(1 - YY / 120, 0, 1)
    arr[:] = mix(arr, C("#86995f"), (np.clip(sh, 0, 1) * 0.3)[..., None])
    can = noise2(rng, 9, 3) * 0.8 + (1 - YY / 24) * 1.6
    leaves = (can > 0.4) & (YY < 34)
    arr[leaves] = ramp(noise2(rng, 2, 2)[leaves] * 0.3 + 0.4, ["#121a15", "#1f2e25", "#2a3d31", "#3a5241"])
    tx, tw = 14, 24                                 # the giant: trunk with buttresses fanning out like walls
    trunk = (XX > tx + noise2(rng, 3, 2)) & (XX < tx + tw + noise2(rng, 3, 2))
    for k, (dx, spread) in enumerate(((-2, -1), (tw * 0.5, 0.3), (tw + 2, 1))):
        bx = tx + dx
        but = (np.abs(XX - bx - (YY - 84) * spread * 0.9) < 1.5 + np.clip(YY - 84, 0, None) * 0.12) & (YY > 70) & (YY < 132)
        trunk |= but & (YY > 84 + np.abs(XX - bx) * 0.2 * 0)
    trunk &= YY < 132
    cliff_shade(arr, rng, trunk, "#584230", "#2a2019", "#0b0908", light_from=1, strata=0.15, gully=1.6, tex=2)
    moss = trunk & (anoise(rng, 3, 8, 2) > 0.6)
    arr[moss] = mix(arr[moss], C("#3a5241"), 0.7)
    rim(arr, trunk, "#86995f", 0.45, side=-1)
    for _ in range(12):                             # lianas hanging in loops
        x0 = r.uniform(30, W); L = r.uniform(30, 90); sag = r.uniform(4, 14); x1 = x0 + r.uniform(-20, 20)
        for j in range(int(L)):
            t = j / L; x = x0 + (x1 - x0) * t; y = t * L
            px, py = int(x + math.sin(t * 5 + x0) * 3 + math.sin(t * math.pi) * sag * 0.4), int(y)
            if 0 <= px < W and 0 <= py < H: arr[py, px] = C("#16211b")
    for _ in range(10):                             # ferns: arching fronds at the front
        fx = r.uniform(-4, W + 4); fy = r.uniform(118, 140); s = r.uniform(10, 20)
        for a in np.linspace(-2.6, -0.5, 6):
            for j in range(int(s)):
                t = j / s
                px = fx + math.cos(a) * j; py = fy + math.sin(a) * j * 0.8 + t * t * s * 0.6
                if 0 <= int(px) < W and 0 <= int(py) < H:
                    arr[int(py), int(px)] = C("#2a3d31" if j < s * 0.6 else "#4c6440")
                    if j % 2 == 0 and int(py) + 1 < H: arr[int(py) + 1, int(px)] = C("#1f2e25")
    g = YY > 128 + noise1(rng, W, ((14, 2),))[None, :]
    arr[g] = ramp(np.clip(0.3 + noise2(rng, 1.5, 2)[g] * 0.2, 0, 1), ["#0b0908", "#121a15", "#1f2e25"])
    warm = np.clip(sh, 0, 1) * 0.4
    def post(img):
        specks(img, r, 30, ["#86995f", "#c99f68"], area=(30, 20, 130, 110))
        rain(img, r, 30, col="#7d9799", slant=10, length=(2, 4))
    return done(arr, warm, cool=(0.8, 0.86, 0.84), tint=(0.6, 0.55, 0.25), post=post)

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
    """Inside a winding red slot canyon: walls folding in from either side, overhangs, light falling from the crack of sky far above."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#cfdbe2"), (16, "#e3bf7a"), (60, "#c99f68"), (138, "#8a6a48")])
    rr = random.Random(seed + 1)
    y = np.arange(H, dtype=float)
    for k in range(7):                              # far to near, alternating sides; far walls glow, near walls are dark
        depth = 1 - k / 6
        side = -1 if k % 2 == 0 else 1
        bulge = (np.sin(y / H * math.pi * rr.uniform(1.0, 1.6) + rr.uniform(0, 6)) * 0.5 + 0.5) * (4 + k * 2)
        over = np.clip((36 - y) / 36, 0, 1) * (4 + k * 1.5) * rr.uniform(0.6, 1.2)
        edge = 72 + rr.uniform(-2, 2) + side * (5 + k * 6.5) - side * (bulge + over) + noise1(rng, H, ((8, 1.0 + k * 0.3),))
        m = (XX - edge[:, None]) * side > 0
        t = 0.82 - (1 - depth) * 0.62 + (1 - YY / H) * 0.12
        flow = np.sin(YY * 0.32 + (XX - edge[:, None]) * side * 0.22 + anoise(rng, 10, 3, 2) * 1.0)
        tone = np.clip(t + flow * 0.05, 0, 0.999)
        pal = np.array([C(c) for c in ["#15110e", "#2a1311", "#36291f", "#463426", "#584230", "#7e5f6c", "#a8807a", "#c99f68"]])
        col = mix(pal[(tone * 8).astype(int)], C("#742f26"), 0.16)
        arr[m] = col[m]
        lipm = m & ~np.roll(m, side, axis=1)
        arr[lipm] = mix(arr[lipm], C("#e3bf7a"), (np.clip(1 - YY / 80, 0, 1) * (0.3 + depth * 0.5))[lipm][..., None])
        shad = ~m & np.roll(m, -side * 2, axis=1) & np.roll(m, -side, axis=1)
    floor = YY > 120 + noise1(rng, W, ((14, 2),))[None, :]
    arr[floor] = ramp(np.clip(0.5 + noise2(rng, 2, 2)[floor] * 0.15, 0, 1), ["#2a2019", "#463426", "#6e533a", "#8a6a48"])
    beam = np.exp(-(((XX - 70) - (YY - 10) * 0.16) / (2.5 + YY * 0.04)) ** 2) * np.clip(YY / 30, 0, 1) * np.clip((134 - YY) / 40, 0, 1)
    arr[:] = mix(arr, C("#c99f68"), (beam * 0.2)[..., None])
    pool_ = blob(rng, 76, 128, 9, 2, 0.2, 2) & floor
    arr[pool_] = mix(arr[pool_], C("#e3bf7a"), 0.4)
    warm = beam * 0.5 + np.clip(1 - YY / 90, 0, 1) * 0.2
    def post(img): specks(img, r, 30, ["#e3bf7a", "#c99f68"], area=(60, 30, 92, 124), drift=1)
    return done(arr, warm, cool=(0.82, 0.78, 0.8), tint=(0.6, 0.38, 0.2), post=post)

def archipelago(seed=67):
    """Islands of every kind in an evening sea under breaking cloud: one high and forested, rocky stacks, low green keys, light falling in shafts."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (20, "#33495f"), (40, "#7e5f6c"), (48, "#c99f68")])
    sun = (96, 30)
    clouds(arr, rng, 0, 44, "#243447", cover=0.25, sx=30, sy=6, alpha=0.9, lit="#e3bf7a", light=sun, lit_a=0.8)
    halo(arr, *sun, 30, "#f4dca0", 0.35)
    sh = np.zeros((H, W))
    for a in (-0.5, -0.15, 0.25):
        u = (XX - sun[0]) - (YY - sun[1]) * a
        sh += np.exp(-(u / (1.5 + (YY - sun[1]).clip(0) * 0.08)) ** 2) * (YY > sun[1]) * np.clip(1 - (YY - sun[1]) / 90, 0, 1)
    hz = 50
    sea = YY > hz
    arr[sea] = mix(C("#6f8ba3"), C("#1a2433"), np.clip((YY - hz) / 88, 0, 1)[..., None])[sea]
    water(arr, rng, sea, hz, "#6f8ba3", "#1a2433", refl=0.6, wob=1.5, darken=0.85, ripples=0.15)
    def island(x, y, w, h, kind):
        if kind == "high":
            prof = y - h * np.exp(-((xs - x) / (w * 0.45)) ** 2) - h * 0.25 * np.exp(-((xs - x - w * 0.4) / (w * 0.3)) ** 2)
            prof = np.where(np.abs(xs - x) < w, prof, 999) + noise1(rng, W, ((5, 1.0),))
        elif kind == "stack":
            sm_ = spire_mask(rng, x, y - h, y, w * 0.55, w * 1.2, bend=r.uniform(-1, 1), wob=0.8, round_top=1.5)
            prof = np.where(sm_.any(0), np.argmax(sm_, 0).astype(float), 999)
        else:
            prof = np.where(np.abs(xs - x) < w, y - h * np.sqrt(np.clip(1 - ((xs - x) / w) ** 2, 0, 1)), 999) + noise1(rng, W, ((4, 0.6),))
        m = below(prof) & (YY <= y) & (np.abs(XX - x) < w)
        if kind == "stack":
            shade_mask(arr, rng, m, "#7a7680", "#3d3b46", "#15110e", light_from=1, streak=5, strata=2, ridges=1)
        else:
            shade_mask(arr, rng, m, "#4c6440", "#1f2e25", "#121a15", light_from=1, bulge=1.5, ridges=3, scale=3)
            if kind == "high":
                cliffm = m & (YY > y - h * 0.3) & (XX < x - w * 0.3)
                shade_mask(arr, rng, cliffm, "#7a7680", "#3d3b46", "#15110e", light_from=1, streak=5, ridges=1)
            tl = treeline(rng, prof + 1, 1 + h * 0.12, "conifer", (1, 3))
            arr[below(tl) & m & (YY < prof[None, :] + 3)] = C("#16211b")
        rim(arr, m, "#e3bf7a", 0.5, side=-1)
        arr[m & (YY > y - 1)] = C("#15110e")
        rf = (YY > y) & (YY < y + h * 0.7) & np.roll(m[::-1], 0, 0)[0:1].repeat(H, 0) if False else None
        return m
    for args in ((14, 52, 8, 2, "low"), (128, 53, 12, 3, "low"), (110, 56, 3, 9, "stack"), (116, 57, 2, 5, "stack"),
                 (34, 60, 30, 26, "high"), (88, 64, 16, 4, "low"), (60, 72, 4, 14, "stack"), (126, 82, 22, 8, "low"),
                 (20, 96, 12, 5, "low"), (98, 104, 5, 18, "stack")):
        island(*args)
    glitter(arr, r, sun[0], hz + 1, 96, "#f4dca0", 1, 8, 0.6, 0.6)
    arr[:] = mix(arr, C("#e3bf7a"), (np.clip(sh, 0, 1) * 0.18)[..., None])
    warm = glow(*sun, 160, 0.6) * 0.45 + np.clip(sh, 0, 1) * 0.3
    def post(img): birds(img, r, 5, "#1a2433", (40, 20, 90, 40))
    return done(arr, warm, cool=(0.84, 0.88, 0.96), tint=(0.6, 0.42, 0.24), post=post)

def boiling_lake(seed=68):
    """A grey-green crater lake at the boil, slow rings rolling out over its surface, soft banks of steam billowing off it into the rain."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#3d3b46"), (40, "#7a7680"), (70, "#a39fa3")])
    clouds(arr, rng, 0, 50, "#57545e", cover=0.2, sx=30, sy=6, alpha=0.7)
    for side in (-1, 1):
        wall = (XX - 72) * side > 40 - (YY - 30) * 0.25 + noise2(rng, 4, 2) * 3
        wall &= YY > 22 + noise1(rng, W, ((12, 3),))[None, :]
        shade_mask(arr, rng, wall, "#57545e", "#2b2a33", "#15110e", light_from=-side, streak=7, ridges=1, fine=0.5, scale=12)
        veg = wall & (anoise(rng, 6, 3, 2) > 0.5)
        arr[veg] = mix(arr, C("#3a5241"), 0.7)[veg]
    shore_y = 80 + noise1(rng, W, ((12, 2.5), (5, 1)))
    back = below(line(rng, 60, ((20, 3),))) & (YY < shore_y[None, :] + 1)
    shade_mask(arr, rng, back, "#57545e", "#3d3b46", "#2b2a33", light_from=1, streak=5, ridges=1, scale=12)
    lake = blob(rng, 72, 100, 58, 22, 0.12, 6) & (YY > shore_y[None, :])
    d = np.hypot((XX - 76) / 34, (YY - 98) / 11)
    churn = np.sin(d * 7 - gaussian_filter(noise2(rng, 4, 2), 1) * 1.0)
    tone = np.clip(0.48 + (1 - d) * 0.15 + np.round(churn * 1.5) / 1.5 * 0.08, 0, 0.999)
    pal = np.array([C(c) for c in ["#2c434a", "#3d585e", "#587378", "#7d9799"]])
    arr[lake] = pal[(tone * 4).astype(int)][lake]
    steam = np.zeros((H, W))
    for x, h, w, lean in ((54, 84, 30, 0.1), (78, 96, 40, 0.15), (100, 80, 28, 0.22), (70, 60, 50, 0.3)):
        steam = np.maximum(steam, plume(np.zeros((H, W, 3)), rng, x, 100, h, 14, w, "#ffffff", 1.0, lean=lean, wisp=0.5))
    steam = gaussian_filter(steam, 2.0)
    top = np.clip(1 - (YY - 20) / 90, 0, 1)
    scol = ramp(np.clip(0.45 + top * 0.4 + gaussian_filter(noise2(rng, 6, 2), 2) * 0.1, 0, 1), ["#7a7680", "#a39fa3", "#cfdbe2", "#e8ede9"])
    arr[:] = mix(arr, scol, (np.clip(steam * 1.1, 0, 0.85))[..., None])
    near = below(line(rng, 112, ((20, 4), (6, 1.5))) + np.abs(xs - 72) * 0.08)
    shade_mask(arr, rng, near, "#57545e", "#2b2a33", "#15110e", light_from=1, bulge=1, ridges=2, scale=6)
    def post(img): rain(img, r, 50, col="#a39fa3", slant=4, length=(3, 6))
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
    veg_all = np.zeros((H, W))
    for k, y in enumerate((68, 80, 98)):            # hedgerows half drowned: soft-edged, fading into their reflections
        hl = line(rng, y, ((30, 2 + k), (8, 1)))
        tops = treeline(rng, hl, 2 + k * 2.5, "round", (2, 4))
        keep = gaussian_filter((noise1(rng, W, ((14, 1),)) > -0.3).astype(float), 3)[None, :]
        m = (below(tops) & (YY <= hl[None, :] + 0.5)).astype(float) * keep
        a = np.clip(gaussian_filter(m, 0.9) * 1.3, 0, 1)
        col = ramp(np.clip(noise2(rng, 1.5, 2) * 0.3 + 0.4, 0, 1), ["#121a15", "#1f2e25", "#2a3d31"])
        arr[:] = mix(arr, col, a[..., None])
        h = (hl[None, :] - tops[None, :])
        rf = np.clip(1 - (YY - hl[None, :]) / np.maximum(h * 0.9, 1), 0, 1) * (YY > hl[None, :]) * keep
        rf = gaussian_filter(rf, (0.6, 1.2)) * (1 - a)
        arr[:] = mix(arr, C("#1c1b22"), (rf * 0.5)[..., None])
        edge = (a > 0.15) & (a < 0.7) & (YY > hl[None, :] - 1)
        reeds(arr, r, (0, int(y - 2), W, int(y + 2)), 30 + k * 20, ["#2a3d31", "#3a5241", "#584230"], h=(1, 2 + k), a=0.7)
    for x, y, s in ((26, 96, 14), (114, 110, 18), (78, 76, 8)):
        arr[int(y - s * 0.6):y, x:x + 2] = C("#15110e")
        tm = np.zeros((H, W, 3)); tmask = broadleaf(tm, rng, x + 1, y - s, s * 0.8, s * 0.6, "#121a15", "#1f2e25", "#3a5241", light_from=1, rough=0.4)
        a = np.clip(gaussian_filter(tmask.astype(float), 0.7) * 1.4, 0, 1)
        arr[:] = mix(arr, tm, a[..., None])
        refl = np.clip(1 - (YY - y) / (s * 1.2), 0, 1) * (YY > y) * np.exp(-((XX - x - 1) / (s * 0.5)) ** 2)
        arr[:] = mix(arr, C("#1c1b22"), (refl * 0.5)[..., None])
    glitter(arr, r, 110, hz + 1, 96, "#c99f68", 1, 5, 0.5, 0.5)
    def post(img): rain(img, r, 200, col="#7a7680", slant=3, length=(3, 7))
    return done(arr, glow(110, 58, 90) * 0.25, cool=(0.88, 0.9, 0.94), tint=(0.5, 0.38, 0.25), post=post)

def smoking_hills(seed=71):
    """Rolling hills at dusk going back ridge after ridge into a violet haze, smoke seeping out of long cracks along their sides."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (30, "#3a3048"), (56, "#7e5f6c"), (64, "#a8807a")])
    sun = (30, 62)
    halo(arr, *sun, 46, "#c99f68", 0.4, 0.5)
    clouds(arr, rng, 4, 50, "#3a3048", cover=-0.05, sx=36, sy=4, alpha=0.6, lit="#a8807a", light=sun)
    haze = C("#7e5f6c")
    emit = new_emit(); vents = []
    rows = [(60, 4, 96), (70, 6, 90), (82, 8, 84), (96, 10, 76), (114, 12, 70)]
    for k, (base, amp, wl) in enumerate(rows):
        f = k / (len(rows) - 1)                      # 0 far .. 1 near
        prof = gaussian_filter(base - amp * (0.5 + 0.5 * np.sin(xs / wl * 6.28 + k * 1.9)) + noise1(rng, W, ((14, 1.5),)), 2)
        m = below(prof)
        lit = mix(C("#4c6440"), C("#6e533a"), 0.4 + 0.2 * math.sin(k)); shd = mix(C("#1f2e25"), C("#2a2019"), 0.5)
        lit = mix(lit, haze, (1 - f) * 0.75); shd = mix(shd, mix(haze, C("#3a3048"), 0.5), (1 - f) * 0.8)
        d = YY - prof[None, :]
        sl = np.gradient(gaussian_filter(prof, 3))
        face = np.tanh(sl[np.clip(XX, 0, W - 1).astype(int)] * -2.0)
        tt = np.clip(0.55 + face * 0.25 - d / (40 + k * 20) + anoise(rng, 12, 3, 2) * 0.05, 0, 1)
        col = mix(shd, lit, tt[..., None])
        arr[m] = col[m]
        rim(arr, m, "#c99f68", 0.4 - (1 - f) * 0.2)
        if k >= 1:
            for _ in range(1 + k):
                x0 = r.uniform(6, W - 30); y0 = prof[int(x0)] + r.uniform(3, 6 + k * 3)
                pts = wander(r, x0, y0, x0 + r.uniform(16, 34), y0 + r.uniform(-3, 4), n=24, amp=2, freq=2)
                crack = curve_mask(pts, [0.5 + k * 0.12] * len(pts)) & m
                arr[crack] = mix(arr[crack], C("#15110e"), 0.7)
                lava(emit, crack & (noise2(rng, 1, 1) > 0.3), np.full((H, W), 0.22 + f * 0.1))
                for px, py in pts[::8]: vents.append((int(px), int(py), k))
    for x, y, k in vents:
        plume(arr, rng, x, y, 22 + k * 5, 1.0, 4 + k * 1.5, "#a39fa3", 0.32, lean=0.5, wisp=0.9)
    warm = glow(*sun, 140, 0.5) * 0.4 + sum(glow(x, y, 6) for x, y, _ in vents) * 0.25
    def post(img): specks(img, r, 20, ["#57545e", "#7a7680"], area=(0, 0, W, 90), drift=1)
    return done(arr, warm, cool=(0.82, 0.82, 0.92), tint=(0.9, 0.5, 0.3), emit=emit, post=post)

def highlands(seed=72):
    """Highland glen in a breaking storm: a great sky, light bursting through onto one sweep of heather, a long loch below, hills folding away."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (24, "#3d3b46"), (52, "#7a7680"), (60, "#a39fa3")])
    gap = (96, 26)
    clouds(arr, rng, 0, 56, "#2b2a33", cover=0.35, sx=30, sy=8, alpha=0.95, lit="#cfdbe2", light=gap, lit_a=0.8, under="#1c1b22", under_a=0.4)
    halo(arr, *gap, 26, "#f4dca0", 0.4, 0.8)
    rays = np.zeros((H, W))
    for a in (-0.55, -0.25, 0.05, 0.35):
        u = (XX - gap[0]) - (YY - gap[1]) * a
        rays += np.exp(-(u / (1.2 + np.clip(YY - gap[1], 0, None) * 0.08)) ** 2) * (YY > gap[1]) * np.clip(1 - (YY - gap[1]) / 100, 0, 1)
    rows = [(54, 6, "#587378", "#3d585e"), (64, 9, "#574660", "#3a3048"), (78, 14, "#7e5f6c", "#3a3048"), (98, 18, "#584230", "#2a2019")]
    loch = None
    for k, (base, amp, lt, dk) in enumerate(rows):
        prof = gaussian_filter(base - amp * (0.5 + 0.5 * np.sin(xs / (90 - k * 10) * 6.28 + k * 2.1)) + noise1(rng, W, ((14, 1.5),)), 2)
        m = below(prof)
        sl = np.gradient(gaussian_filter(prof, 3))
        face = np.tanh(sl[np.clip(XX, 0, W - 1).astype(int)] * 2.0)
        d = YY - prof[None, :]
        tt = np.clip(0.55 + face * 0.25 - d / (30 + k * 20) + anoise(rng, 10, 3, 2) * 0.06, 0, 1)
        arr[m] = mix(C(dk), C(lt), tt[..., None])[m]
        heather = m & (noise2(rng, 1.4, 2) > 0.4) & (k >= 1)
        arr[heather] = mix(arr[heather], C("#7e5f6c"), 0.35)
        rim(arr, m, "#a39fa3", 0.35)
        if k == 1:
            loch = (YY > 70) & (YY < 77 + np.sin(xs * 0.05)[None, :] * 2 + noise1(rng, W, ((14, 1),))[None, :])
            water(arr, rng, loch, 70, "#a39fa3", "#3d3b46", refl=0.7, wob=1, darken=0.95, ripples=0.1, rip_col="#cfdbe2")
        if k < 3: fog_layer(arr, base - 2, base + 14, "#7a7680", 0.3, rng)
    litpatch = np.exp(-((XX - 70 - (YY - 80) * 0.5) / 22) ** 2) * (YY > 76) * np.clip(1 - (YY - 76) / 50, 0, 1)
    arr[:] = mix(arr, arr * np.array([1.5, 1.35, 1.1]), (litpatch * 0.6)[..., None])
    arr[:] = mix(arr, C("#cfdbe2"), (np.clip(rays, 0, 1) * 0.15)[..., None])
    grass_tufts(arr, r, YY > 106, 200, ["#584230", "#463426", "#7e5f6c", "#6e533a"], (1, 4), 0.4)
    warm = litpatch * 0.6 + glow(*gap, 60) * 0.3
    def post(img): birds(img, r, 2, "#1c1b22", (40, 40, 70, 56))
    return done(arr, warm, cool=(0.88, 0.88, 0.94), tint=(0.6, 0.48, 0.26), post=post)

def lava_coast(seed=73):
    """Low on a new lava shore at dusk: glowing streams running over the black rock and pouring off its edge into the sea, steam bursting up lit from below."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (30, "#3a3048"), (52, "#7e5f6c"), (58, "#a8807a")])
    hz = 58
    sea = YY > hz
    water(arr, rng, sea, hz, "#574660", "#1a2433", refl=0.6, wob=2.5, ripples=0.35, rip_col="#a8807a")
    cy = np.arange(H, dtype=float)
    shore_x = 26 + (cy - 58) * 1.1 + noise1(rng, H, ((10, 4), (4, 1.5)))
    landm = (XX < shore_x[:, None]) & (YY > 56 + noise1(rng, W, ((10, 2),))[None, :])
    facet_shade(arr, rng, landm, ["#0b0908", "#0b0908", "#15110e", "#1c1b22", "#2b2a33"], cell=5, normal=(0.4, -0.6, 0.7),
                jitter=0.55, light=(0.5, -0.6, 0.5), warp=0.6)
    edgel = landm & ~np.roll(landm, -1, 1)
    arr[edgel] = mix(arr[edgel], C("#7e5f6c"), 0.6)
    emit = new_emit()
    streams = np.zeros((H, W), bool); entries = []
    for k, y0 in enumerate((66, 86, 108, 126)):     # streams wandering across the shore to its edge
        x, y = -2.0, float(y0 - 14 + k * 3)
        pts = [(x, y)]; dr = r.uniform(0.15, 0.45); wob_ = noise1(rng, W + 8, ((22, 5), (8, 1.6), (3, 0.4)))
        while x < shore_x[int(np.clip(y, 0, H - 1))] - 0.5 and x < W:
            x += 0.7; y = y0 - 14 + k * 3 + dr * (x + 2) + wob_[int(np.clip(x + 2, 0, W + 7))]
            pts.append((x, y))
        ws = [0.6 + k / max(1, len(pts)) * 1.8 for k in range(len(pts))]
        streams |= curve_mask(pts, ws) & landm
        entries.append((int(x), int(np.clip(y, 0, H - 1))))
    lava(emit, streams, np.clip(0.55 + noise2(rng, 1.2, 1) * 0.15, 0, 1))
    for ex, ey in entries:
        fall = (np.abs(XX - ex - 1) < 1.5) & (YY >= ey) & (YY < ey + 4) & ~landm
        lava(emit, fall, np.full((H, W), 0.7))
        gw = sea & ~landm & (np.hypot((XX - ex - 4) / 12, (YY - ey - 4) / 4) < 1)
        arr[gw] = mix(arr[gw], C("#b8532c"), 0.45)
        plume(arr, rng, ex + 4, ey + 2, 46 + ey * 0.3, 4, 18 + ey * 0.1, "#cfdbe2", 0.8, lean=0.4, wisp=0.6)
        under_ = np.exp(-((XX - ex - 6) / 9) ** 2) * np.exp(-((YY - ey + 6) / 7) ** 2)
        arr[:] = mix(arr, C("#d9783a"), (under_ * 0.4)[..., None])
    glitter(arr, r, 90, 70, 136, "#d9783a", 2, 9, 0.5, 0.6)
    warm = sum(glow(ex, ey, 26, 1.2) for ex, ey in entries) * 0.8 + gaussian_filter(streams.astype(float), 3) * 2.0
    def post(img): specks(img, r, 40, ["#eea24f", "#d9783a", "#e3bf7a"], area=(20, 50, 140, 130), drift=1)
    return done(arr, warm, cool=(0.82, 0.84, 0.94), tint=(1.0, 0.55, 0.32), emit=emit, post=post)

def lava_plain(seed=74):
    """A plain of new black lava at twilight, laid down in overlapping lobes of ropy pahoehoe, a few seams still glowing, a low shield far off."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (30, "#33495f"), (50, "#574660"), (58, "#7e5f6c")])
    clouds(arr, rng, 4, 46, "#33495f", cover=-0.1, sx=50, sy=2.5, alpha=0.6, lit="#7e5f6c", light=(100, 56))
    hz = 58
    shield = hz - 8 * np.exp(-((xs - 104) / 30) ** 2) + noise1(rng, W, ((10, 0.6),))
    arr[below(shield) & (YY <= hz)] = C("#2b2a33")
    emit = new_emit()
    lava(emit, blob(rng, 104, hz - 8, 2.5, 1, 0.1, 1), np.full((H, W), 0.5))
    g = YY > hz
    t = np.clip((YY - hz) / 80, 0, 1)
    arr[g] = ramp(np.clip(0.3 - t[g] * 0.15, 0, 1), ["#0b0908", "#15110e", "#1c1b22", "#2b2a33"])
    lobes = []
    for _ in range(70):
        y = hz + 1 + (r.random() ** 1.2) * 84; x = r.uniform(-12, W + 12); s = 2 + (y - hz) / 80 * 22
        lobes.append((y, x, s, r.uniform(-0.4, 0.4)))
    for y, x, s, tilt in sorted(lobes):
        m = blob(rng, x, y, s, s * 0.38, 0.2, max(1.5, s * 0.3))
        front = YY > y - s * 0.1 + (XX - x) * tilt * 0.3
        d = np.hypot((XX - x) / s, (YY - y + s * 0.5) / (s * 0.5))
        rope = np.sin(d * (5 + s * 0.25))
        tone = np.where(front, 0.5 + rope * 0.2, 0.45 + noise2(rng, 1.5, 1) * 0.04) - (YY - y) / (s * 2) * 0.15 - (1 - t) * 0.1
        pal = np.array([C(c) for c in ["#0b0908", "#15110e", "#1c1b22", "#2b2a33", "#3d3b46", "#574660"]])
        arr[m] = pal[(np.clip(tone, 0, 0.999) * 6).astype(int)][m]
        sheen = m & front & (rope > 0.88) & (YY < y + s * 0.2)
        arr[sheen] = mix(arr[sheen], C("#a8807a"), 0.5)
        edge = m & ~np.roll(m, -1, 0)
        arr[edge] = C("#0b0908")
    cracks = np.zeros((H, W), bool)
    for _ in range(6):
        x = r.uniform(10, 134); y = r.uniform(hz + 16, H - 4); ang = r.uniform(-0.4, 0.4)
        for j in range(int(r.uniform(14, 40))):
            ang += r.uniform(-0.35, 0.35); x += math.cos(ang); y += math.sin(ang) * 0.4
            if 0 <= int(x) < W and 0 <= int(y) < H: cracks[int(y), int(x)] = True
    lava(emit, cracks, np.clip(0.4 + noise2(rng, 1, 1) * 0.1, 0, 1))
    warm = gaussian_filter(cracks.astype(float), 3) * 2.2 + glow(104, hz - 8, 20) * 0.5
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
    """Close under a horn of rock and ice at noon: its ridges broken into towers and notches, snow lodged in every gully, spindrift streaming off."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#10181a"), (40, "#1a2433"), (100, "#4b6680"), (138, "#6f8ba3")])
    pts = [(-6, 80), (8, 70), (16, 66), (22, 58), (28, 54), (32, 46), (38, 42), (42, 34), (46, 30), (50, 22), (54, 16), (58, 10),
           (62, 6), (66, 9), (70, 14), (73, 12), (76, 18), (82, 26), (86, 24), (90, 32), (96, 40), (100, 38), (106, 48), (114, 56),
           (120, 54), (128, 64), (138, 70), (150, 78)]
    px_ = np.array([p[0] for p in pts], float); py_ = np.array([p[1] for p in pts], float)
    py_ = py_ + np.array([r.uniform(-1.5, 1.5) for _ in pts])
    prof = np.interp(xs, px_, py_) + _kinked(r, 0, 0, seg=(2, 5), jit=0.7, amp=0.6)
    m, t = profile_relief(arr, rng, prof, "#7d9799", "#33495f", "#10181a", light_from=1, snow=("#e8ede9", "#6f8ba3"), snow_depth=3,
                          gully=1.3)
    gul = anoise(rng, 1.6, 7, 2)
    couloir = m & (gul > 0.75) & (YY > prof[None, :] + 6)
    arr[couloir] = np.where((t[couloir] > 0.5)[..., None], C("#cfdbe2"), C("#6f8ba3"))
    ledge = m & (np.sin(YY * 0.7 + anoise(rng, 18, 3, 2) * 2.5) > 0.85) & (t > 0.4)
    arr[ledge] = mix(arr[ledge], C("#cfdbe2"), 0.7)
    rim(arr, m, "#e8ede9", 0.65)
    for x in (62, 73):
        y0 = prof[x]
        sp = (XX > x) & (np.abs(YY - y0 + 1 - (XX - x) * 0.14 - noise2(rng, 4, 2) * 2) < 1 + (XX - x) * 0.13)
        a = np.clip(0.8 - (XX - x) / 80, 0, 1) * np.clip(0.5 + anoise(rng, 8, 2, 2) * 0.7, 0, 1)
        arr[:] = mix(arr, C("#e8ede9"), (sp * a * 0.75)[..., None])
    near = below(118 + noise1(rng, W, ((16, 4), (5, 1.5))) - (xs - 72) * 0.25)
    n = anoise(rng, 12, 3, 2)
    arr[near] = ramp(np.clip(0.6 + n * 0.15 - (YY - 110) / 80, 0, 1), ["#33495f", "#6f8ba3", "#9fb6c8", "#cfdbe2"])[near]
    rim(arr, near, "#e8ede9", 0.6)
    def post(img):
        wind(img, r, 50, "#cfdbe2", (0, 0, W, H), (5, 16), 0.35, dy=0.1)
        specks(img, r, 70, ["#e8ede9", "#cfdbe2"], drift=1)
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
    """Eye-level at the edge of a thicket: bramble and blackthorn knotted into a wall, thorny arches, berries, a little light in the gaps."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#587378"), (50, "#7d9799"), (138, "#1f2e25")])
    sun = (96, 40)
    halo(arr, *sun, 40, "#e3bf7a", 0.45)
    back = below(line(rng, 34, ((20, 6), (8, 2))))
    arr[back] = mix(arr[back], C("#3d585e"), 0.85)
    fog_layer(arr, 20, 80, "#a9bcbc", 0.35, rng)
    for li, (n, cols, rad, stemc) in enumerate(((60, ["#2c434a", "#3d585e", "#587378"], (3, 6), "#2a2019"),
                                                 (70, ["#1f2e25", "#2a3d31", "#4c6440"], (3, 7), "#1f1813"),
                                                 (60, ["#121a15", "#1f2e25", "#3a5241"], (4, 8), "#15110e"))):
        for _ in range(n):                          # leaf clusters packed at eye height
            y = r.uniform(30, H + 4); x = r.uniform(-6, W + 6)
            rx = r.uniform(*rad); broadleaf(arr, rng, x, y, rx, rx * 0.7, *cols, light_from=1, rough=0.6)
        for _ in range(24 + li * 10):               # arching stems through the leaves
            x = r.uniform(-10, W + 10); y = r.uniform(40, H + 10); ang = r.uniform(-2.7, -0.4); L = r.uniform(20, 60); c = r.uniform(-0.05, 0.05)
            for k in range(int(L)):
                ang += c; x += math.cos(ang); y += math.sin(ang)
                if 0 <= int(x) < W and 0 <= int(y) < H:
                    arr[int(y), int(x)] = C(stemc)
                    if k % 4 == 0 and int(y) - 1 >= 0: arr[int(y) - 1, int(x)] = C(stemc)
        if li == 0: fog_layer(arr, 30, 138, "#7d9799", 0.25, rng)
    gaps = (noise2(rng, 4, 2) > 1.3) & (YY > 40) & (YY < 100)
    arr[gaps] = mix(arr[gaps], C("#a9bcbc"), 0.5)
    for _ in range(30):
        y, x = r.randint(50, 130), r.randint(2, W - 3)
        arr[y, x] = C("#3a1614"); arr[y, x + 1] = C("#742f26"); arr[y + 1, x] = C("#2a1311")
    ground = YY > 128 + noise1(rng, W, ((14, 2),))[None, :]
    arr[ground] = ramp(np.clip(0.3 + noise2(rng, 1.5, 2)[ground] * 0.2, 0, 1), ["#15110e", "#2a2019", "#36291f"])
    warm = glow(*sun, 80) * 0.45 + gaps * 0.3
    return done(arr, warm, cool=(0.78, 0.84, 0.82), tint=(0.6, 0.5, 0.25))

def badlands(seed=82):
    """Badlands at sundown: rows of sharp clay ridges cut by gullies, banded grey, buff and rust, every crest lit and every gully in shadow."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (24, "#574660"), (46, "#a8807a"), (54, "#c99f68")])
    sun = (126, 50)
    halo(arr, *sun, 40, "#e3bf7a", 0.45, 0.6)
    clouds(arr, rng, 4, 40, "#574660", cover=-0.1, sx=40, sy=3, alpha=0.6, lit="#e3bf7a", light=sun)
    bands = [C(c) for c in ("#a8845a", "#8a6a48", "#c99f68", "#7e5f6c", "#a39fa3", "#6e533a", "#a8807a")]
    for k, (base, amp, haze) in enumerate(((58, 8, 0.45), (76, 14, 0.28), (100, 20, 0.12), (128, 24, 0.0))):
        jag = np.zeros(W); x = r.uniform(-10, 0)
        while x < W + 10:
            w = r.uniform(12, 28) * (1 + k * 0.25); h = amp * r.uniform(0.35, 1.0)
            jag = np.maximum(jag, h * np.clip(1 - np.abs(xs - x) / w, 0, 1) ** r.uniform(0.6, 0.95))
            x += w * r.uniform(0.6, 1.3)
        prof = base - jag + _kinked(r, 0, 0, seg=(3, 7), jit=0.5, amp=0.6)
        m = below(prof)
        d = YY - prof[None, :]
        sl = np.gradient(gaussian_filter(prof, 1.2))
        wobx = np.clip(XX + (YY - prof[None, :]) * np.where(np.tile(sl, (H, 1)) > 0, -0.35, 0.35) + anoise(rng, 2, 6, 2) * 3, 0, W - 1).astype(int)
        t = 0.5 + 0.45 * np.tanh(sl[wobx] * 2.5) + anoise(rng, 3, 10, 2) * 0.06
        idx = np.floor((YY + anoise(rng, 30, 5, 2) * 2.5 + d * 0.15) / (2.5 + k * 1.3)).astype(int) % len(bands)
        base_c = np.stack(bands)[idx]
        lvl = np.where(t > 0.6, 1.1, np.where(t > 0.4, 0.78, 0.48)) * np.clip(1 - d / (70 + k * 20), 0.65, 1)
        col = base_c * lvl[..., None]
        arr[m] = col[m]
        rim(arr, m, "#e3bf7a", 0.65)
        for x in range(1, W - 1):                   # gullies: dark clefts running down from each notch in the skyline
            if prof[x] > prof[x - 1] and prof[x] >= prof[x + 1]:
                gx_ = float(x)
                for yy in range(int(prof[x]) + 1, min(H, int(prof[x] + amp * 1.6 + 8))):
                    gx_ += r.uniform(-0.5, 0.5)
                    if 0 <= int(gx_) < W and m[yy, int(gx_)]:
                        arr[yy, int(gx_)] = arr[yy, int(gx_)] * 0.5
        fog_layer(arr, base - 10, base + 8, "#a8807a", haze, rng)
    warm = glow(*sun, 170, 0.5) * 0.45
    return done(arr, warm, cool=(0.84, 0.84, 0.92), tint=(0.6, 0.42, 0.24))

def wind_gap(seed=83):
    """A notch in a long snowy ridge where all the weather goes through: cloud pouring over it, grass laid flat below."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (40, "#4b6680"), (66, "#9fb6c8")])
    halo(arr, 72, 64, 40, "#e8ede9", 0.4, 0.6)
    clouds(arr, rng, 0, 50, "#33495f", cover=0.1, sx=40, sy=4, alpha=0.8, lit="#9fb6c8", light=(72, 64))
    mountain(arr, rng, 72, 50, 74, 26, "#7d9799", "#4b6680", light_from=-1, mid="#587378", rough=1.5, soft=False,
             snow=("#cfdbe2", "#7d9799"), snow_depth=5)
    for px, py, hw, sk in ((18, 8, 56, 0.35), (130, 12, 56, -0.35)):
        mountain(arr, rng, px, py, 110, hw, "#6f8ba3", "#10181a", light_from=-1, mid="#33495f", rough=3.5, soft=False,
                 snow=("#cfdbe2", "#4b6680"), snow_depth=7, skew=sk)
    for k in range(3):
        plume(arr, rng, 72 + k * 6, 70 + k * 2, 30, 6, 18, "#cfdbe2", 0.55, lean=0.0, curve=0.6)
    cl = (np.abs(YY - (70 + (XX - 72) * 0.25)) < 5 + np.clip(XX - 72, 0, None) * 0.15 + noise2(rng, 3, 2) * 2) & (XX > 60)
    a = np.clip(1 - (XX - 60) / 84, 0, 1)
    arr[cl] = mix(arr[cl], C("#cfdbe2"), (a[cl] * 0.5)[..., None])
    g = below(line(rng, 102, ((30, 4), (9, 1.5))))
    land(arr, rng, g, "#3a5241", "#16211b", sx=6, sy=3, tex=0.5)
    rim(arr, g, "#86995f", 0.4)
    for _ in range(500):
        x = r.uniform(0, W); y = r.uniform(102, H); L = int(2 + (y - 100) / 10)
        c = C(r.choice(["#4c6440", "#3a5241", "#66804f", "#2a3d31"]))
        for k in range(L):
            px, py = int(x + k * 0.9), int(y - k * 0.45)
            if 0 <= px < W and 0 <= py < H and g[py, px]: arr[py, px] = c
    def post(img):
        wind(img, r, 50, "#cfdbe2", (0, 20, W, 130), (8, 20), 0.35, dy=0.1)
        birds(img, r, 2, "#1a2433", (90, 30, 120, 50))
    return done(arr, glow(72, 64, 80) * 0.15, cool=(0.88, 0.92, 0.98), tint=(0.3, 0.3, 0.25), post=post)

def ice_floe(seed=84):
    """Out on the pack at dusk: a big floe at your feet, snow-crusted and pressure-ridged, a field of floes and black leads going on to the horizon."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (30, "#33495f"), (50, "#7e5f6c"), (58, "#a8807a")])
    clouds(arr, rng, 0, 50, "#243447", cover=0.2, sx=40, sy=4, alpha=0.8, lit="#a8807a", light=(40, 58))
    hz = 58
    sea = YY > hz
    water(arr, rng, sea, hz, "#243447", "#0b0908", refl=0.55, wob=1.5, darken=0.8, ripples=0.12)
    gap, cid, g = ground_polys(rng, hz, spacing=0.9, K=30, warp=0.35, zmax=14, jitter=1.0)
    dy = np.maximum(YY - hz, 0.5)
    raw = (g & (gap > 0.6 + dy * 0.03) & ((cid * 7919 % 11) < 9)).astype(float)
    ice = (gaussian_filter(raw + noise2(rng, 1.5, 2) * 0.12, 0.9) > 0.5) & g
    thick = np.clip(dy * 0.05, 1, 4).astype(int)
    side = np.zeros((H, W), bool)
    for k in range(1, 5): side |= np.roll(ice, k, axis=0) & (k <= thick)
    side &= ~ice & g
    arr[side] = ramp(np.clip(0.5 + noise2(rng, 1.5, 2)[side] * 0.2, 0, 1), ["#1a2433", "#33495f", "#4b6680"])
    dist = distance_transform_edt(ice)
    hump = np.clip(dist / (2 + dy * 0.1), 0, 1)
    n = noise2(rng, 2.5, 2)
    tone = np.clip(0.4 + hump * 0.3 + n * 0.1 + ((cid % 4) / 4) * 0.08 - dy / 300, 0, 1)
    arr[ice] = ramp(tone, ["#33495f", "#4b6680", "#6f8ba3", "#9fb6c8", "#cfdbe2"])[ice]
    near = below(100 + noise1(rng, W, ((18, 5), (6, 2))) + np.clip(xs - 100, 0, None) * 0.4)
    nb = near & ~np.roll(near, 3, 0)
    arr[np.roll(nb, 2, 0) & ~near] = C("#1a2433")
    n2 = anoise(rng, 16, 3, 3)
    sas = np.sin(YY * 0.6 + n2 * 3 + XX * 0.05)
    arr[near] = ramp(np.clip(0.62 + n2[near] * 0.12 + sas[near] * 0.06 - (YY[near] - 100) / 200, 0, 1), ["#4b6680", "#6f8ba3", "#9fb6c8", "#cfdbe2", "#e8ede9"])
    for k in range(2):                              # pressure ridges of broken blocks across the near floe
        y0 = 112 + k * 14
        for x in range(0, W, 3):
            if r.random() < 0.6:
                yy = y0 + int(math.sin(x * 0.05 + k) * 4); s = r.uniform(1.5, 3.5) * (1 + k * 0.3)
                b = blob(rng, x, yy, s, s * 0.7, 0.3, 1.2) & near
                arr[b] = C("#6f8ba3"); arr[b & ~np.roll(b, 1, 0)] = C("#e8ede9"); arr[b & ~np.roll(b, -1, 1)] = C("#4b6680")
    crack = near & (np.abs(XX - 40 - np.sin(YY * 0.2) * 6 - (YY - 100) * 0.4) < 0.5)
    arr[crack] = C("#243447")
    rim(arr, near, "#e8ede9", 0.6); rim(arr, ice, "#cfdbe2", 0.35)
    glitter(arr, r, 40, hz + 1, 80, "#c99f68", 1, 4, 0.4, 0.5)
    warm = glow(40, 58, 100, 0.5) * 0.3
    def post(img): wind(img, r, 20, "#cfdbe2", (0, 96, W, H), (6, 14), 0.3)
    return done(arr, warm, cool=(0.88, 0.92, 1.0), tint=(0.5, 0.36, 0.3), post=post)

def shoal(seed=85):
    """A sandbank just breaking the surface in clear shallow water: pale sand under a skin of sea, small waves breaking along its edge, birds on it."""
    rng, r = rngs(seed)
    hz = 46
    arr = vgrad([(0, "#4b6680"), (30, "#9fb6c8"), (46, "#cfdbe2")])
    clouds(arr, rng, 4, 40, "#cfdbe2", cover=-0.2, sx=30, sy=5, alpha=0.6)
    sea = YY > hz
    t = np.clip((YY - hz) / 92, 0, 1)
    water(arr, rng, sea, hz, "#587378", "#2c434a", refl=0.35, wob=1.5, ripples=0.2, rip_col="#a9bcbc")
    bpts = [(-10 + k * 7.2, 92 - math.sin(k / 22 * math.pi) * 16 + math.sin(k * 0.6) * 1.0) for k in range(23)]
    bar = curve_mask(bpts, [1 + 6 * math.sin(k / 22 * math.pi) ** 0.8 for k in range(23)]) & sea
    dist_out = distance_transform_edt(~bar)
    shallow = sea & ~bar & (dist_out < 10 + noise2(rng, 3, 2) * 3)
    sh_t = np.clip(1 - dist_out / 12, 0, 1)
    arr[shallow] = mix(arr[shallow], ramp(np.clip(0.4 + sh_t * 0.5, 0, 1), ["#587378", "#7d9799", "#a9bcbc", "#a8845a"])[shallow], 0.7)
    ripple = shallow & (np.sin(dist_out * 1.4 + noise2(rng, 2, 2)) > 0.85)
    arr[ripple] = mix(arr[ripple], C("#cfdbe2"), 0.35)
    breaking = sea & ~bar & (np.abs(dist_out - 2) < 0.8) & (noise2(rng, 1.2, 1) > -0.3) & (YY > np.interp(XX, [p[0] for p in bpts], [p[1] for p in bpts]))
    arr[breaking] = C("#e8ede9")
    sand = mix(ramp(np.clip(0.55 + noise2(rng, 2, 2) * 0.12, 0, 1), ["#a8845a", "#c99f68", "#cfdbe2"]), C("#a9bcbc"), 0.25)
    arr[bar] = sand[bar]
    wet = bar & (distance_transform_edt(bar) < 1.6)
    arr[wet] = mix(arr[wet], C("#8a6a48"), 0.5)
    fog_layer(arr, 40, 70, "#cfdbe2", 0.35, rng)
    for x in (40, 46, 50, 58, 64, 88, 94):
        y = int(np.interp(x, [p[0] for p in bpts], [p[1] for p in bpts])) - 1
        arr[y - 3:y, x:x + 2] = C("#e8ede9"); arr[y - 3, x - 1] = C("#e8ede9"); arr[y - 2, x + 2] = C("#2b2a33")
        arr[y, x] = C("#584230")
    def post(img): birds(img, r, 6, "#33495f", (20, 14, 120, 40))
    return done(arr, glow(30, 20, 140) * 0.2, cool=(0.88, 0.92, 0.94), tint=(0.4, 0.36, 0.25), post=post)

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
    """A lone hill with a long easy shoulder and a steeper side, a knoll on its flank, rock breaking through, a path up to one tree."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#33495f"), (40, "#6f8ba3"), (76, "#a9bcbc")])
    sun = (116, 24)
    halo(arr, *sun, 40, "#f4dca0", 0.3)
    clouds(arr, rng, 6, 60, "#cfdbe2", cover=-0.1, sx=22, sy=8, alpha=0.7, lit="#f4dca0", light=sun, under="#6f8ba3", under_a=0.6)
    arr[below(line(rng, 90, ((40, 3), (12, 1))))] = C("#3d585e")
    fog_layer(arr, 80, 98, "#a9bcbc", 0.3, rng)
    h = 52 * np.exp(-((xs - 58) / 44) ** 2) + 18 * np.exp(-((xs - 104) / 16) ** 2) + 12 * np.exp(-((xs - 20) / 22) ** 2)
    h += 6 * np.exp(-((xs - 76) / 10) ** 2)
    prof = gaussian_filter(124 - h + noise1(rng, W, ((10, 1.0), (4, 0.4))), 1.5)
    hm = below(prof)
    sl = np.gradient(prof)
    face = np.tanh(gaussian_filter(sl, 3)[np.clip(XX, 0, W - 1).astype(int)] * 2.5)
    d = YY - prof[None, :]
    n = anoise(rng, 10, 3, 3)
    tone = np.clip(0.5 + face * 0.25 + n * 0.06 - d / 260 + np.exp(-d / 4) * 0.08, 0, 0.999)
    pal = np.array([C(c) for c in ["#16211b", "#1f2e25", "#2a3d31", "#3a5241", "#4c6440", "#66804f"]])
    arr[hm] = pal[(tone * 6).astype(int)][hm]
    for _ in range(520):
        x = r.uniform(0, W); y = prof[int(x)] + r.uniform(1, 70)
        if y >= H: continue
        L = 1 + int((y - 60) / 30); c = C(r.choice(["#3a5241", "#4c6440", "#2a3d31", "#66804f"]))
        for k in range(L):
            px, py = int(x + k * 0.3), int(y - k)
            if 0 <= px < W and 0 <= py < H and hm[py, px]: arr[py, px] = c
    rim(arr, hm, "#86995f", 0.5)
    for _ in range(9):
        x = r.uniform(30, 130); y = prof[int(x)] + r.uniform(5, 28); s = r.uniform(1.5, 3.5)
        st = blob(rng, x, y, s * 1.5, s * 0.8, 0.25, 1.5) & hm
        facet_shade(arr, rng, st, ["#3d3b46", "#57545e", "#7a7680", "#a39fa3"], cell=2.5, light=(0.6, -0.7, 0.5))
        under_ = np.roll(st, 1, 0) & ~st & hm; arr[under_] = mix(arr[under_], C("#16211b"), 0.6)
    tx = int(xs[np.argmin(prof[40:80]) + 40]); top_y = prof[tx]
    pts = [(tx - 1, top_y + 1)]; y = top_y + 1; x = float(tx)
    for i in range(70):
        y += 1.0; x += math.sin(i * 0.12 + 0.5) * 1.3 + 0.35
        pts.append((x, y))
    path = curve_mask(pts, [0.5 + (p[1] - top_y) / 70 * 3.5 for p in pts]) & hm
    arr[path] = ramp(np.clip(0.45 + noise2(rng, 1.5, 2)[path] * 0.2, 0, 1), ["#36291f", "#584230", "#6e533a", "#8a6a48"])
    pe = (distance_transform_edt(~path) < 1.2) & ~path & hm
    arr[pe] = mix(arr[pe], C("#16211b"), 0.4)
    ty = int(top_y) + 1
    for k in range(12):
        arr[ty - k, tx + int(k * 0.25):tx + int(k * 0.25) + 2] = C("#1f1813")
    for bx, by, L, d_ in ((tx + 2, ty - 9, 5, -1), (tx + 3, ty - 11, 6, 1)):
        for j in range(L): arr[by - j // 2, bx + d_ * j] = C("#1f1813")
    for bx, by, rx, ry in ((tx - 2, ty - 15, 6, 4), (tx + 6, ty - 15, 7, 4), (tx + 2, ty - 19, 6, 3.5), (tx + 10, ty - 12, 4, 3)):
        broadleaf(arr, rng, bx, by, rx, ry, "#121a15", "#2a3d31", "#4c6440", light_from=1, rough=0.45)
    warm = glow(*sun, 170) * 0.3
    def post(img): birds(img, r, 2, "#1a2433", (20, 30, 50, 44))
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
    arr = vgrad([(0, "#3d585e"), (40, "#7d9799"), (80, "#a8807a")])
    halo(arr, 130, 40, 70, "#e3bf7a", 0.45, 0.8)
    towers = [(14, 52, 5, 8), (38, 42, 6, 9), (60, 58, 4, 6), (98, 40, 5, 8), (122, 50, 4, 7), (140, 60, 4, 6),
              (26, 22, 8, 13), (78, 14, 10, 15), (124, 26, 8, 12)]
    for i, (x, top, wt, wb) in enumerate(towers):
        near = i >= 6
        m = spire_mask(rng, x, top, 140, wt, wb, bend=r.uniform(-3, 3), wob=1.6, round_top=3)
        cols = ("#8a6a48", "#463426", "#1f1813") if near else ("#a8807a", "#7e5f6c", "#587378")
        cliff_shade(arr, rng, m, *cols, light_from=1, strata=0.4, streak=8, ridges=0.5, fine=0.3, bulge=2.2, scale=14)
        for j in range(int(wt * 1.4)):
            px = x + r.uniform(-wt, wt); h = r.uniform(4, 8) * (1.4 if near else 0.9)
            conifer(arr, r, px, top + 3 + abs(px - x) * 0.4, h, "#16211b" if near else "#3a5241", w=h * 0.34, lit="#3a5241" if near else None, light_from=1)
        rim(arr, m, "#e3bf7a" if near else "#c99f68", 0.5, side=-1)
        if i == 5: fog_layer(arr, 46, 138, "#cfdbe2", 0.55, rng)
        if i < 6 and i % 2: fog_layer(arr, 60, 138, "#a9bcbc", 0.25, rng)
    clouds(arr, rng, 80, 138, "#cfdbe2", cover=0.2, sx=34, sy=4, alpha=0.6, lit="#e8ede9", light=(20, 40))
    def post(img):
        wind(img, r, 40, "#cfdbe2", (0, 0, W, H), (8, 20), 0.35, dy=0.05)
        birds(img, r, 2, "#2c434a", (50, 20, 70, 34))
    return done(arr, glow(130, 40, 140) * 0.35, cool=(0.86, 0.9, 0.92), tint=(0.6, 0.45, 0.25), post=post)

def high_desert(seed=92):
    """Mesa country under a breaking storm: rain hanging from the cloud, the low sun striking one dusty terracotta butte."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1c1b22"), (30, "#2b2a33"), (58, "#57545e"), (70, "#a8807a")])
    clouds(arr, rng, 0, 56, "#1c1b22", cover=0.45, sx=30, sy=6, alpha=0.9, lit="#7a7680", light=(10, 70))
    virga = np.clip(1 - np.abs(XX - 90) / 34, 0, 1) * np.clip((YY - 30) / 10, 0, 1) * np.clip((80 - YY) / 30, 0, 1)
    virga *= np.clip(0.5 + anoise(rng, 1.5, 14, 2) * 0.6, 0, 1)
    arr[:] = mix(arr, C("#3d3b46"), (virga * 0.45)[..., None])
    def butte(cx, top, hw, cap_h, lit):
        tp = top + noise1(rng, W, ((10, 1.0), (4, 0.4)))
        base_y = 80
        capm = (np.abs(XX - cx) < hw + (YY - top) * 0.12 + noise2(rng, 2, 2) * 1.5 + anoise(rng, 1.5, 6, 2) * 1.2) & below(tp) & (YY < top + cap_h)
        talus_w = hw + (YY - top - cap_h) * 0.9 + noise2(rng, 3, 2) * 2
        talus = (np.abs(XX - cx) < talus_w) & (YY >= top + cap_h - 1) & (YY < base_y)
        f = np.clip((YY - top) / (base_y - top), 0, 1)              # one gradient from the cap down through the talus
        side = np.clip((cx - XX) / (hw * 1.5), -1, 1)
        band = np.sin(YY * 0.9 + anoise(rng, 20, 2, 2) * 0.8)
        gul = anoise(rng, 1.6, 8, 2)
        if lit:
            tone = np.clip(0.72 + side * 0.15 + band * 0.06 + gul * 0.07 - f * 0.55, 0, 1)
            cols = ["#2a2019", "#36291f", "#463426", "#584230", "#7e5f6c", "#a8807a", "#c99f68"]
        else:
            tone = np.clip(0.5 + side * 0.1 + band * 0.05 + gul * 0.05 - f * 0.35, 0, 1)
            cols = ["#15110e", "#1c1b22", "#2a2019", "#36291f", "#463426", "#584230"]
        col = mix(ramp(tone, cols), C("#8e3a22"), 0.14)
        whole = capm | talus
        arr[whole] = col[whole]
        ribs = talus & (np.abs(gul) > 0.9)
        arr[ribs] = arr[ribs] * 0.8
        if lit: rim(arr, capm, "#e3bf7a", 0.6)
    butte(118, 58, 12, 10, False); butte(86, 64, 6, 6, False); butte(38, 46, 22, 18, True)
    fog_layer(arr, 66, 84, "#7e5f6c", 0.25, rng)
    hz = 78
    g = below(line(rng, hz, ((30, 1.5),)))
    land(arr, rng, g, "#6e533a", "#2a2019", sx=14, sy=3, tex=0.6, dark="#36291f", dark_a=0.4)
    for _ in range(46):
        y = r.uniform(80, H); x = r.uniform(0, W); s = 0.6 + (y - 76) / 60 * 3
        sh = blob(rng, x + s, y + 0.5, s * 1.4, s * 0.3, 0.2, 1.2); arr[sh] = mix(arr[sh], C("#2a2019"), 0.5)
        broadleaf(arr, rng, x, y - s * 0.4, s * 1.2, s * 0.7, "#1f2e25", "#3a5241", "#66804f", light_from=-1, rough=0.5)
    for x, y, s in ((24, 122, 1.4), (110, 110, 1.0)):
        for k in range(13):
            a = -math.pi / 2 + (k - 6) * 0.2
            L = (8 - abs(k - 6) * 0.6) * s
            for j in range(int(L)):
                px, py = int(x + math.cos(a) * j), int(y + math.sin(a) * j)
                arr[py, px] = C("#66804f" if j > L * 0.6 and k < 6 else "#3a5241")
        for j in range(int(16 * s)): arr[int(y - 6 * s - j), int(x)] = C("#584230")
    warm = glow(30, 60, 70) * 0.55
    def post(img): rain(img, r, 70, col="#57545e", slant=6, length=(3, 6))
    return done(arr, warm, cool=(0.84, 0.84, 0.9), tint=(0.6, 0.42, 0.24), post=post)

def lagoon(seed=93):
    """From a palm-fringed beach at golden hour: a calm lagoon of pale, muted turquoise, the reef line far out with surf breaking white."""
    rng, r = rngs(seed)
    hz = 52
    arr = vgrad([(0, "#243447"), (24, "#4b6680"), (44, "#a8807a"), (52, "#e3bf7a")])
    sun = (96, 48)
    halo(arr, *sun, 46, "#f4dca0", 0.5, 0.5)
    clouds(arr, rng, 4, 44, "#7e5f6c", cover=-0.1, sx=40, sy=3, alpha=0.6, lit="#e3bf7a", light=sun, lit_a=0.8)
    sea = YY > hz
    water(arr, rng, sea, hz, "#4b6680", "#243447", refl=0.5, wob=1.5, ripples=0.2)
    reef_y = 58 + noise1(rng, W, ((16, 1.2), (5, 0.4)))
    surf = (np.abs(YY - reef_y[None, :]) < 0.8) & (noise2(rng, 1.4, 1) > -0.5)
    arr[surf] = C("#e8ede9")
    surf2 = (np.abs(YY - reef_y[None, :] - 1.5) < 0.6) & (noise2(rng, 1.4, 1) > 0.3)
    arr[surf2] = mix(arr[surf2], C("#cfdbe2"), 0.6)
    lag = YY > reef_y[None, :] + 2
    t = np.clip((YY - 60) / 60, 0, 1)
    turq = ramp(np.clip(0.4 + t * 0.4 + anoise(rng, 24, 3, 2) * 0.06, 0, 1), ["#3d585e", "#587378", "#7d9799", "#a9bcbc"])
    arr[lag] = mix(arr[lag], turq[lag], 0.7)
    water(arr, rng, lag, hz, "#587378", "#3d585e", refl=0.35, wob=0.8, darken=1.0, ripples=0.05)
    glitter(arr, r, sun[0], hz + 1, 110, "#f4dca0", 1, 6, 0.5, 0.6)
    beach_edge = 112 + noise1(rng, W, ((20, 3), (6, 1))) - np.exp(-((xs - 20) / 30) ** 2) * 8
    beach = below(beach_edge)
    shallow = lag & ~beach & (YY > beach_edge[None, :] - 8)
    arr[shallow] = mix(arr[shallow], C("#a8845a"), 0.35)
    wash = (np.abs(YY - beach_edge[None, :]) < 0.8) & (noise2(rng, 1.5, 1) > -0.4)
    arr[wash] = C("#e8ede9")
    land(arr, rng, beach, "#c99f68", "#8a6a48", sx=12, sy=3, tex=0.4)
    for x, yb, h, lean in ((6, 134, 50, 0.22), (20, 126, 38, 0.3), (136, 132, 46, -0.25)):
        palm(arr, r, x, yb, h, lean=lean, col="#15110e", frond="#16211b", lit="#3a5241", nf=9, light_from=1)
    warm = glow(*sun, 160, 0.5) * 0.55
    def post(img): birds(img, r, 3, "#3a3048", (60, 24, 110, 40))
    return done(arr, warm, cool=(0.84, 0.88, 0.94), tint=(0.6, 0.42, 0.24), post=post)

def cavern(seed=94):
    """Inside a great cave, looking out of its mouth at a moonlit valley; a still pool inside, glow-worms on the roof."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (60, "#33495f"), (90, "#4b6680")])
    stars(arr, r, 30, 60)
    moon = (90, 30)
    halo(arr, *moon, 30, "#9fb6c8", 0.35)
    disc(arr, *moon, 4, "#e8ede9", "#cfdbe2")
    mountain(arr, rng, 60, 58, 96, 40, "#6f8ba3", "#243447", light_from=1, mid="#4b6680", rough=2, soft=False,
             snow=("#9fb6c8", "#4b6680"), snow_depth=4)
    fog_layer(arr, 84, 100, "#9fb6c8", 0.35, rng)
    mouth = blob(rng, 72, 70, 44, 40, 0.18, 6)
    rock = ~mouth
    facet_shade(arr, rng, rock, ["#0b0908", "#15110e", "#1c1b22", "#2b2a33"], cell=13, normal=(0, 0, 1), jitter=0.3,
                light=(0.0, -0.3, 0.6), warp=1.2)
    near_m = rock & (distance_transform_edt(rock) < 3)
    arr[near_m] = mix(arr[near_m], C("#243447"), 0.35)
    rim(arr, rock, "#6f8ba3", 0.45)
    edge = mouth & (distance_transform_edt(mouth) < 3)
    arr[edge] = mix(arr[edge], C("#1c1b22"), 0.5)
    for _ in range(18):                             # stalactites hanging in the mouth
        x = r.uniform(32, 112); ytop = np.nonzero(mouth[:, int(x)])[0]
        if len(ytop) == 0: continue
        y0 = ytop[0]; L = r.randint(4, 14); w = r.uniform(1, 2.5)
        for k in range(L):
            hw = w * (1 - k / L)
            arr[y0 + k, int(x - hw):int(x + hw) + 1] = C("#15110e")
            if hw > 0.8: arr[y0 + k, int(x - hw)] = C("#3d3b46")
    fl = YY > 110 + noise1(rng, W, ((20, 3),))[None, :]
    facet_shade(arr, rng, fl, ["#0b0908", "#15110e", "#1c1b22", "#2b2a33"], cell=6, normal=(0, -0.8, 0.6), jitter=0.5, light=(0.0, -0.4, 0.6))
    pool = blob(rng, 72, 122, 36, 7, 0.15, 4) & fl
    water(arr, rng, pool, 96, "#243447", "#0b0908", refl=0.9, wob=0.3, darken=0.95, ripples=0.02)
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
    """Barren ground to the edge of sight: dried mud cracked into curling plates, stones, one dead shrub, a white sky and nothing else."""
    rng, r = rngs(seed)
    hz = 60
    arr = vgrad([(0, "#7a7680"), (40, "#a39fa3"), (60, "#cfdbe2")])
    halo(arr, 96, 28, 24, "#e8ede9", 0.4)
    disc(arr, 96, 28, 4, "#e8ede9")
    clouds(arr, rng, 0, 54, "#a39fa3", cover=0.0, sx=40, sy=5, alpha=0.4)
    arr[(YY >= hz - 1) & (YY < hz + 1)] = C("#7a7680")
    gap, cid, g = ground_polys(rng, hz, spacing=0.32, K=30, warp=0.06, zmax=9, jitter=0.4)
    dy = np.maximum(YY - hz, 1)
    plate = 0.55 + ((cid * 7919 % 7) / 7 - 0.5) * 0.1 + anoise(rng, 20, 3, 2) * 0.06 - (1 - np.clip(dy / 60, 0, 1)) * 0.1
    curl = np.clip(1 - gap / (1.0 + dy * 0.03), 0, 1)
    tone = np.clip(plate + curl * 0.15, 0, 0.999)
    pal = np.array([C(c) for c in ["#584230", "#6e533a", "#8a6a48", "#a8845a", "#c99f68"]])
    arr[g] = pal[(tone * 5).astype(int)][g]
    crack = g & (gap < 0.25 + dy * 0.009)
    arr[crack] = ramp(np.clip(dy[crack] / 70, 0, 1), ["#6e533a", "#463426", "#2a2019"])
    shadow_side = g & ~crack & np.roll(crack, 1, 0) & (dy > 20)
    arr[shadow_side] = mix(arr[shadow_side], C("#463426"), 0.5)
    lit_lip = g & ~crack & np.roll(crack, -1, 0) & (dy > 14)
    arr[lit_lip] = mix(arr[lit_lip], C("#cfdbe2"), 0.45)
    fog_layer(arr, 54, 76, "#cfdbe2", 0.5, rng)
    for _ in range(26):
        y = r.uniform(66, H); x = r.uniform(0, W); s = 0.6 + (y - hz) / 78 * 3
        b = blob(rng, x, y, s * 1.2, s * 0.8, 0.3, 1.5)
        arr[b] = C("#3d3b46"); arr[b & ~np.roll(b, 1, axis=0)] = C("#a39fa3")
        sh = np.roll(np.roll(b, 1, 0), 2, 1) & ~b; arr[sh] = mix(arr[sh], C("#463426"), 0.5)
    bx, by = 34, 120                                # a dead shrub: a tangle of grey twigs
    for _ in range(14):
        x, y, a = float(bx), float(by), r.uniform(-2.6, -0.5)
        for j in range(r.randint(6, 16)):
            a += r.uniform(-0.3, 0.3); x += math.cos(a); y += math.sin(a)
            if 0 <= int(x) < W and 0 <= int(y) < H: arr[int(y), int(x)] = C("#3d3b46" if j < 6 else "#57545e")
    def post(img): wind(img, r, 26, "#cfdbe2", (0, 60, W, H), (6, 16), 0.3, dy=0.02)
    return done(arr, glow(96, 28, 140) * 0.15, cool=(0.9, 0.9, 0.9), tint=(0.4, 0.34, 0.2), post=post)

def crater(seed=97):
    """A great impact crater at dusk from high on its rim: the far wall lit raking-gold, the bowl black with its own shadow, blocks of ejecta all round."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (12, "#3a3048"), (20, "#7e5f6c"), (24, "#c99f68")])
    halo(arr, 8, 24, 40, "#e3bf7a", 0.45, 0.5)
    arr[below(line(rng, 23, ((24, 2), (8, 0.8))))] = C("#3a3048")
    us = np.linspace(-2.3, 2.3, 660); vs = np.linspace(-2.9, 2.6, 640)
    U, V = np.meshgrid(us, vs)
    ang = np.arctan2(V, U)
    big = gaussian_filter(rng.normal(size=U.shape), 25); big /= big.std()
    rho = np.hypot(U, V) * (1 + 0.035 * np.sin(ang * 5 + 1) + 0.025 * np.sin(ang * 9) + big * 0.02)
    rim_h = 0.42 + 0.08 * np.sin(ang * 3 + 2) + 0.05 * np.sin(ang * 7)
    depth = 1.2
    inner = rim_h - depth * (1 - rho ** 2) ** 0.55
    hgt = np.where(rho < 1, inner, rim_h * np.exp(-(rho - 1) * 3.2))
    hgt += np.where((rho > 0.7) & (rho < 1), 0.05 * np.round(np.sin(rho * 22 + big * 0.5) * 2) / 2, 0)
    blocks = np.zeros(U.shape)
    for _ in range(170):
        a_ = r.uniform(0, 2 * math.pi); rr_ = 1.08 + r.expovariate(1.8); bx, by = math.cos(a_) * rr_, math.sin(a_) * rr_
        s_ = r.uniform(0.02, 0.07)
        blocks = np.maximum(blocks, np.clip(1 - np.maximum(np.abs(U - bx), np.abs(V - by)) / s_, 0, 1) * s_ * 1.6)
    hgt += blocks + gaussian_filter(rng.normal(size=U.shape), 2) * 0.008
    def cols(h, sh, U_, V_):
        t = np.clip(0.5 + sh * 0.65, 0, 0.999)
        pal = np.array([C(c) for c in ["#0b0908", "#15110e", "#2a2019", "#463426", "#6e533a", "#a8845a", "#c99f68"]])
        base = pal[(t * 7).astype(int)]
        far = np.clip((-V_ - 1.7) / 1.3, 0, 1)
        return mix(base, C("#7e5f6c"), (far * 0.6)[..., None])
    canvas, cov, shp, hp = render_heightfield(hgt, us, vs, 72, 76, 44, 30, 22, cols, light=(-0.95, -0.15, 0.18), persp=0.1)
    arr[cov] = canvas[cov]
    holes = ~cov & (YY > 24)
    arr[holes] = gaussian_filter(arr, (1, 1, 0))[holes]
    warm = np.clip(shp, 0, 1) * cov * 0.6 + glow(8, 24, 120, 0.5) * 0.3
    return done(arr, warm, cool=(0.74, 0.74, 0.88), tint=(0.75, 0.48, 0.25))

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
    conifer(arr, r, 70, 116, 16, "#121a15", w=4, lit="#2a3d31", light_from=1, trunk="#1f1813")
    warm = glow(*sun, 150, 0.6) * 0.5
    def post(img):
        wind(img, r, 30, "#cfdbe2", (40, 30, W, 120), (5, 14), 0.3, dy=-0.2)
        birds(img, r, 2, "#243447", (70, 50, 110, 70))
    return done(arr, warm, cool=(0.84, 0.88, 0.96), tint=(0.6, 0.42, 0.24), post=post)

def ridge(seed=99):
    """On a knife-edge ridge: a thin path along the crest running away to the summit, rock falling sheer on both sides into blue shadow and cloud."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (30, "#33495f"), (58, "#7e5f6c"), (68, "#a8807a")])
    sun = (124, 50)
    halo(arr, *sun, 44, "#e3bf7a", 0.4, 0.5)
    clouds(arr, rng, 4, 50, "#33495f", cover=-0.1, sx=40, sy=3, alpha=0.5, lit="#a8807a", light=sun)
    far = line(rng, 62, ((26, 5), (8, 2)))
    profile_relief(arr, rng, far, "#7e5f6c", "#574660", "#3a3048", light_from=1, snow=("#a39fa3", "#574660"), snow_depth=1.5)
    fog_layer(arr, 56, 120, "#7e5f6c", 0.5, rng)
    clouds(arr, rng, 90, 138, "#a39fa3", cover=-0.05, sx=30, sy=4, alpha=0.5, lit="#cfdbe2", light=sun)
    cy = np.arange(H, dtype=float)
    t = np.clip((cy - 30) / 108, 0, 1)
    crest_x = 84 - t * 20 + np.sin(t * 5) * 5 + noise1(rng, H, ((6, 1.0),))
    crest_top = 30
    hw = 2 + t ** 1.6 * 70
    lflank = (XX < crest_x[:, None]) & (XX > crest_x[:, None] - hw[:, None] * (0.8 + noise1(rng, H, ((10, 0.15),))[:, None])) & (YY > crest_top)
    rflank = (XX >= crest_x[:, None]) & (XX < crest_x[:, None] + hw[:, None] * (0.9 + noise1(rng, H, ((10, 0.15),))[:, None])) & (YY > crest_top)
    summit = blob(rng, 84, 32, 6, 4, 0.3, 2) & (YY > 26)
    for m, lit_col, cols, lf in ((rflank | (summit & (XX >= 84)), True, ["#2b2a33", "#3d3b46", "#57545e", "#7e5f6c", "#a8807a"], 1),
                                 (lflank | (summit & (XX < 84)), False, ["#0b0908", "#15110e", "#1c1b22", "#2b2a33", "#3d3b46"], -1)):
        facet_shade(arr, rng, m, cols, cell=4, normal=(0.6 * lf, -0.2, 0.8), jitter=0.55, light=(0.8, -0.4, 0.4), warp=0.6,
                    crack="#0b0908", crack_a=0.3, squash=0.7)
    crestm = (np.abs(XX - crest_x[:, None]) < 0.6 + t[:, None] * 1.2) & (YY > crest_top)
    arr[crestm] = mix(arr[crestm], C("#e3bf7a"), 0.55)
    path = (np.abs(XX - crest_x[:, None] - 0.5) < 0.3 + t[:, None] * 1.6) & (YY > 40)
    arr[path] = ramp(np.clip(0.5 + noise2(rng, 1.5, 1)[path] * 0.2, 0, 1), ["#584230", "#8a6a48", "#a8845a"])
    for k, (fy, s_) in enumerate(((60, 0.8), (100, 1.8))):
        cx_ = crest_x[fy] + 2 + s_
        for j in range(3):
            st = blob(rng, cx_, fy - j * s_ * 1.3, s_ * (1.4 - j * 0.3), s_ * 0.7, 0.2, 1.5)
            arr[st] = C("#2b2a33"); arr[st & ~np.roll(st, 1, axis=0)] = C("#a39fa3")
    warm = glow(*sun, 140, 0.6) * 0.45 + rflank * 0.15
    def post(img): wind(img, r, 16, "#cfdbe2", (0, 40, W, 120), (5, 12), 0.2, dy=-0.05)
    return done(arr, warm, cool=(0.84, 0.86, 0.96), tint=(0.6, 0.4, 0.26), post=post)

def eyrie(seed=100):
    """High on a crag at sunset: a golden eagle perched on the edge, its small nest tucked in a crack behind, the drop and the cloud below."""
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
    cy = np.arange(H, dtype=float)
    crag_x = 76 + noise1(rng, H, ((10, 3), (4, 1.2))) + np.clip(70 - cy, 0, None) * 0.45
    crag = (XX > crag_x[:, None]) & (YY > 40 + noise1(rng, W, ((8, 3),))[None, :])
    cliff_shade(arr, rng, crag, "#6e533a", "#36291f", "#15110e", light_from=-1, strata=0.8, gully=1.2, tex=2)
    rim(arr, crag, "#e3bf7a", 0.7, side=-1)
    lx = int(crag_x[88])
    shelf = crag & (np.abs(YY - 88) < 1.5) & (XX < lx + 30)
    arr[shelf] = mix(arr[shelf], C("#a8845a"), 0.5)
    nx, ny = lx + 20, 86                            # a small nest in a crack, well back
    nest = blob(rng, nx, ny, 7, 2.2, 0.3, 1.5) & (YY > ny - 2)
    arr[nest] = C("#36291f")
    for k in range(50):
        a = r.uniform(-0.5, 0.5) + (math.pi if r.random() < 0.5 else 0); L = r.uniform(3, 7)
        x0 = nx + r.uniform(-7, 7); y0 = ny + r.uniform(-1.5, 1.5)
        for j in range(int(L)):
            px, py = int(x0 + math.cos(a) * (j - L / 2)), int(y0 + math.sin(a) * (j - L / 2))
            if 0 <= px < W and 0 <= py < H and nest[py, px]: arr[py, px] = C(r.choice(["#584230", "#6e533a", "#1f1813"]))
    ex, ey = lx + 6, 88                             # the eagle, perched on the edge, side-on, facing the drop
    body = (np.hypot((XX - ex) / 6, (YY - ey + 13) / 12) < 1) & (YY < ey - 1)
    tail = (np.abs(XX - ex - 3 - (YY - ey + 3) * 0.5) < 2.2) & (YY >= ey - 6) & (YY < ey + 5)
    head = np.hypot(XX - ex + 1.5, YY - (ey - 26)) < 4
    m_ = body | tail | head
    arr[m_] = C("#2a2019")
    wing = body & (XX > ex - 2) & (YY > ey - 22)
    arr[wing] = C("#1f1813")
    feathers = wing & (np.sin(YY * 1.3 + XX * 0.4) > 0.6)
    arr[feathers] = C("#36291f")
    nape = head & (YY < ey - 25)
    arr[nape] = C("#a8845a")
    arr[ey - 26, ex - 7:ex - 4] = C("#c99f68"); arr[ey - 25, ex - 7:ex - 5] = C("#c99f68"); arr[ey - 24, ex - 7] = C("#8a6a48")
    arr[ey - 27, ex - 3] = C("#0b0908")
    arr[ey - 1:ey + 1, ex - 3:ex + 3] = C("#c99f68")
    edge_lit = m_ & ~np.roll(m_, 1, 1)
    arr[edge_lit] = mix(arr[edge_lit], C("#e3bf7a"), 0.7)
    def post(img):
        d = ImageDraw.Draw(img)
        x, y = 40, 34
        for k in range(-7, 8):
            d.point((x + k, y + abs(k) // 2 - (1 if abs(k) < 3 else 0)), fill=(21, 17, 14))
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
    cliff_shade(arr, rng, cliff, "#587378", "#2c434a", "#10181a", light_from=-1, streak=11, strata=1.5, ridges=0.5, fine=0.3, bulge=2.2, scale=14)
    rim(arr, cliff, "#86995f", 0.6)
    y0 = lip[72] - 1
    fall = np.zeros((H, W), bool)
    stages = [(y0, 66, 72, 73, 1.2, 2.2), (66, 70, 73, 77, 2.4, 3.2), (70, 104, 77, 80, 1.0, 3.6), (70, 104, 74, 69, 0.8, 2.2)]
    for ya, yb, xa, xb, wa, wb in stages:           # free fall, a ledge where it spreads, then two strands
        t = np.clip((YY - ya) / max(1, yb - ya), 0, 1)
        cx_ = xa + (xb - xa) * t + np.sin(YY * 0.4 + xa) * 0.6
        wdt = wa + (wb - wa) * t + anoise(rng, 1.2, 4, 2) * 0.5
        fall |= (np.abs(XX - cx_) < wdt) & (YY >= ya) & (YY < yb)
    fall &= noise2(rng, 1.0, 1) > -1.3
    arr[fall] = ramp(np.clip(0.6 + anoise(rng, 1.4, 6, 2) * 0.3, 0, 1), ["#7d9799", "#a9bcbc", "#cfdbe2", "#e8ede9"])[fall]
    ledge_ = blob(rng, 75, 67, 6, 1.5, 0.3, 1.5)
    arr[ledge_ & ~fall] = C("#2c434a")
    plume(arr, rng, 75, 70, 10, 3, 8, "#cfdbe2", 0.4, wisp=1.0)
    for k in range(40):
        y = r.uniform(70, 104); x = 76 + r.gauss(0, 3) + (y - 70) * 0.05
        if 0 <= int(x) < W: arr[int(y), int(x)] = mix(arr[int(y), int(x)], C("#cfdbe2"), 0.5)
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
    """The first land at the first dawn: from a high cliff, one vast continent of plains and ranges, a great river leading off to the rising sun."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#1a2433"), (14, "#3a3048"), (30, "#7e5f6c"), (42, "#c99f68"), (48, "#f4dca0")])
    sun = (78, 47)
    halo(arr, *sun, 80, "#f4dca0", 0.6, 0.4)
    clouds(arr, rng, 4, 38, "#574660", cover=-0.15, sx=44, sy=3, alpha=0.6, lit="#e3bf7a", light=sun, lit_a=0.8)
    rays = np.zeros((H, W))
    for a in np.linspace(-1.3, 1.3, 9):
        u = (XX - sun[0]) * math.cos(a) + (YY - sun[1]) * math.sin(a)
        v_ = -(XX - sun[0]) * math.sin(a) + (YY - sun[1]) * math.cos(a)
        rays += np.exp(-(u / (1 + np.abs(v_) * 0.08)) ** 2) * (v_ < 0) * np.clip(1 + v_ / 60, 0, 1)
    arr[:] = mix(arr, C("#f4dca0"), (np.clip(rays, 0, 1) * 0.1)[..., None])
    disc(arr, sun[0], sun[1], 5, "#fbefcf")
    hz = 48
    seaband = (YY > hz) & (YY < hz + 2.5)
    arr[seaband] = mix(arr[seaband], C("#e3bf7a"), 0.6)
    landm = YY >= hz + 2
    t = np.clip((YY - hz) / 90, 0, 1)
    arr[landm] = ramp(np.clip(0.62 - t[landm] * 0.45 + anoise(rng, 26, 3, 2)[landm] * 0.04, 0, 1), ["#1f2e25", "#2a3d31", "#3a3048", "#574660", "#7e5f6c", "#a8807a"])
    rows = [(54, 3, "#a8807a", "#7e5f6c"), (62, 6, "#7e5f6c", "#574660"), (76, 10, "#574660", "#3a3048"), (92, 13, "#3a3048", "#1f2e25")]
    for k, (y0, amp, lit, dk) in enumerate(rows):
        prof = line(rng, y0, ((24, amp), (8, amp * 0.45), (3, amp * 0.15)))
        gapx = 78 + (k + 1) * 6 * (1 if k % 2 else -1)
        prof = prof + np.exp(-((xs - gapx) / (10 + k * 6)) ** 2) * amp * 1.4      # a gap in each range where the river runs through
        m, _ = profile_relief(arr, rng, prof, lit, dk, "#15110e", light_from=-1, snow=("#cfdbe2", lit) if k < 2 else None,
                              snow_depth=1.2, mask=below(prof) & (YY < y0 + amp * 1.5))
        rim(arr, m, "#e3bf7a", 0.6 - k * 0.1)
        fog_layer(arr, y0 - 2, y0 + amp * 2, "#c99f68", 0.32 - k * 0.06, rng)
    rv = [(64, 138), (58, 124), (70, 110), (62, 96), (74, 84), (70, 72), (78, 60), (78, 50)]
    sm = []
    for (x0, y0), (x1, y1) in zip(rv[:-1], rv[1:]):
        for i in range(10):
            tt = i / 10; sm.append((x0 + (x1 - x0) * tt + math.sin(tt * math.pi) * 2, y0 + (y1 - y0) * tt))
    riv = curve_mask(sm, [0.5 + (p[1] - 48) / 90 * 5 for p in sm]) & landm
    arr[riv] = mix(arr, ramp(np.clip(1 - (YY - 48) / 90, 0, 1), ["#7e5f6c", "#c99f68", "#f4dca0"]), 0.8)[riv]
    mountain(arr, rng, 122, 40, 52, 14, "#7e5f6c", "#3a3048", light_from=-1, mid="#574660", rough=1.2, soft=False)
    plume(arr, rng, 122, 41, 36, 2, 14, "#7a7680", 0.55, lean=0.6)
    emitc = new_emit()
    lava(emitc, blob(rng, 122, 41, 2, 0.8, 0.1, 1), np.full((H, W), 0.45))
    cl = 118 + noise1(rng, W, ((14, 4), (5, 1.5))) + np.clip(50 - xs, 0, None) * -0.5 + np.clip(xs - 100, 0, None) * -0.3
    m, _ = profile_relief(arr, rng, cl, "#57545e", "#2b2a33", "#0b0908", light_from=-1, gully=0.8)
    rim(arr, m, "#e3bf7a", 0.8)
    for x in (12, 20, 130):                         # primordial ferns at the cliff edge
        y = int(cl[x])
        for a in np.linspace(-2.6, -0.5, 6):
            for j in range(10):
                px, py = int(x + math.cos(a) * j), int(y + math.sin(a) * j * 0.8 + (j / 10) ** 2 * 5)
                if 0 <= px < W and 0 <= py < H: arr[py, px] = C("#16211b")
    warm = glow(*sun, 200, 0.45) * 0.65 + riv * 0.3
    def post(img): birds(img, r, 3, "#3a3048", (30, 40, 60, 50))
    return done(arr, warm, cool=(0.84, 0.86, 0.94), tint=(0.6, 0.42, 0.24), emit=emitc, post=post)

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
    """The trades over the open ocean: rank on rank of small fair-weather cumulus marching away to a curving horizon, a tiny sail for scale."""
    rng, r = rngs(seed)
    arr = vgrad([(0, "#243447"), (30, "#4b6680"), (58, "#9fb6c8"), (66, "#cfdbe2")])
    sun = (30, 18)
    halo(arr, *sun, 40, "#f4dca0", 0.3)
    hzc = 66 + ((xs - 72) / 72) ** 2 * 4
    for k in range(14):                             # rows of small cumulus, smaller and closer-set toward the horizon
        f = k / 13
        y = 64 - (1 - f) ** 1.6 * 58
        s = 0.8 + (1 - f) ** 1.4 * 6.5
        x = r.uniform(-12, 0)
        while x < W + 10:
            cw = s * r.uniform(1.4, 2.2); ch = s * r.uniform(0.55, 0.8)
            yy = y + ((x - 72) / 72) ** 2 * 4 * f
            cm = blob(rng, x, yy, cw, ch, 0.3, max(1.2, s * 0.4)) & (YY < yy + ch * 0.3)
            tone = np.clip(0.8 - (YY - (yy - ch)) / (ch * 2.4), 0, 1)
            cc = ramp(tone, ["#6f8ba3", "#9fb6c8", "#cfdbe2", "#e8ede9"])
            cc = mix(cc, C("#9fb6c8"), f * 0.5)
            arr[cm] = cc[cm]
            base = cm & ~np.roll(cm, -1, 0)
            arr[base] = mix(arr[base], C("#6f8ba3"), 0.5)
            x += cw * r.uniform(2.6, 3.8)
    sea = YY > hzc[None, :]
    t = np.clip((YY - 66) / 72, 0, 1)
    arr[sea] = ramp(np.clip(0.55 - t[sea] * 0.3, 0, 1), ["#1a2433", "#243447", "#33495f", "#4b6680", "#6f8ba3"])
    water(arr, rng, sea, 66, "#4b6680", "#1a2433", refl=0.3, wob=2.5, ripples=0.3, rip_col="#9fb6c8")
    for _ in range(26):                             # cloud shadows lying on the sea in rows
        y = r.uniform(70, H); x = r.uniform(0, W); s = 1 + (y - 66) / 72 * 12
        sh = blob(rng, x, y, s * 1.6, s * 0.35, 0.3, 2) & sea
        arr[sh] = mix(arr[sh], C("#1a2433"), 0.35)
    for _ in range(160):                            # small whitecaps, scattered
        y = 67 + r.random() ** 1.3 * 70; x = r.uniform(0, W); L = 1 + int((y - 66) / 30)
        for j in range(L):
            if 0 <= int(x) + j < W: arr[int(y), int(x) + j] = mix(arr[int(y), int(x) + j], C("#cfdbe2"), 0.55)
    sx_, sy_ = 98, 88                               # a tiny sail
    for j in range(5): arr[sy_ - j, sx_:sx_ + max(1, 3 - j // 2)] = C("#e8ede9")
    arr[sy_ + 1, sx_ - 1:sx_ + 3] = C("#15110e")
    def post(img):
        wind(img, r, 20, "#e8ede9", (0, 66, W, H), (6, 14), 0.18, dy=0.02)
        birds(img, r, 2, "#243447", (40, 50, 70, 60))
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

def _blown_palm(arr, r, x, yb, h, bend=0.6, col="#15110e", frond="#16211b", lit=None, wind=-1):
    """A palm bent hard by the wind: the trunk curving downwind, every frond streaming the same way."""
    tx, ty = float(x), float(yb)
    for k in range(int(h)):
        t = k / h
        tx += wind * bend * t * 1.4; ty -= 1 - t * 0.2
        for j in range(2 if t < 0.6 else 1):
            if 0 <= int(tx) + j < W and 0 <= int(ty) < H: arr[int(ty), int(tx) + j] = C(col)
    for f in range(9):
        base_a = (math.pi if wind < 0 else 0)
        a = base_a + wind * (-0.75 + f * 0.17) + r.uniform(-0.1, 0.1)
        L = h * r.uniform(0.4, 0.62)
        for j in range(int(L)):
            u = j / L
            px = tx + math.cos(a) * j; py = ty + math.sin(a) * j * 0.5 + u * u * L * 0.18 + math.sin(j * 0.7 + f) * 0.4
            c = lit if (lit and f % 3 == 0) else frond
            if 0 <= int(px) < W and 0 <= int(py) < H: arr[int(py), int(px)] = C(c)
            if j > 2 and j % 2 == 0 and 0 <= int(px) < W and 0 <= int(py) + 1 < H: arr[int(py) + 1, int(px)] = C(frond)

def grove(seed=7):
    """A small grove standing alone in open grass at rainy dusk: a dozen old trees on a rise, a lantern hung at its edge."""
    return _grove_scene(seed, breeze=False)

def _rockpoly(r, cx, cy, lx, ly, ang, n=9, jag=0.28):
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi + r.uniform(-0.2, 0.2)
        rr = 1 + r.uniform(-jag, jag)
        u, v = math.cos(a) * lx * rr, math.sin(a) * ly * rr
        pts.append((cx + u * math.cos(ang) - v * math.sin(ang), cy + u * math.sin(ang) * 0.45 + v * math.cos(ang)))
    return pts

def _branches(r, x, y, ang, w, depth, out, length=26):
    """Distributary channels: a curving trunk that forks, each fork narrower, ending at the coast."""
    pts = [(x, y)]; ws = [w]
    L = length * r.uniform(0.8, 1.2)
    for i in range(int(L)):
        ang += r.uniform(-0.12, 0.12)
        x += math.sin(ang) * 1.0; y -= math.cos(ang) * 1.0
        pts.append((x, y)); ws.append(w)
    out.append((pts, ws))
    if depth > 0 and y > 46:
        spread = r.uniform(0.35, 0.6)
        for s in (-1, 1):
            _branches(r, x, y, ang + s * spread * r.uniform(0.7, 1.2), w * r.uniform(0.6, 0.75), depth - 1, out, length * 0.85)
    elif y > 40:
        out.append(([(x, y), (x + math.sin(ang) * 14, y - math.cos(ang) * 14)], [w, w * 1.3]))

def _kinked(r, y0, slope, seg=(6, 18), jit=0.35, amp=1.5):
    """A line across the picture made of short straight runs at slightly different angles: a fracture edge."""
    out = np.zeros(W); x = 0; y = y0
    while x < W:
        L = r.randint(*seg); s_ = slope + r.uniform(-jit, jit)
        for k in range(L):
            if x + k < W: out[x + k] = y + s_ * k
        y += s_ * L + r.uniform(-amp, amp); x += L
    return out

def _knapped(arr, rng, r, mask, light=(-0.7, -0.6, 0.45), cols=("#15110e", "#1c1b22", "#2b2a33", "#3d3b46", "#57545e"),
             hi="#7a7680", spec="#a39fa3", cell=9.0, ripple=1.1, rip_amt=0.06, crest_at=0.92):
    """Glassy knapped stone: flake scars as facets, each rippled from its bulb, highlights only where light catches."""
    from scipy.spatial import cKDTree
    ys, xs_ = np.nonzero(mask)
    if len(ys) == 0: return
    n = max(3, int(len(ys) / cell ** 2)); pick = rng.integers(0, len(ys), n)
    pts = np.stack([xs_[pick], ys[pick]], -1).astype(float)
    cid = cKDTree(pts).query(np.stack([(XX + gaussian_filter(rng.normal(size=(H, W)), 2) * 2).ravel(),
                                        (YY + gaussian_filter(rng.normal(size=(H, W)), 2) * 2).ravel()], -1))[1].reshape(H, W)
    L = np.array(light, float); L /= np.linalg.norm(L)
    nrm = rng.normal(0, 0.55, (n, 3)) * np.array([1, 1, 0.3]) + np.array([0, 0, 1.0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    flat = (nrm @ L)[cid]
    bx = pts[:, 0] + rng.uniform(-cell, cell, n); by = pts[:, 1] + rng.uniform(-cell, cell, n)
    dist = np.hypot(XX - bx[cid], YY - by[cid])
    rip = np.sin(dist * ripple)
    curv = np.clip(dist / (cell * 1.6), 0, 1)
    t = np.clip(0.42 + flat * 0.35 + rip * rip_amt - curv * 0.12, 0, 0.999)
    pal = np.array([C(c) for c in cols])
    col = pal[(t * len(cols)).astype(int)]
    arr[mask] = col[mask]
    crest = mask & (rip > crest_at) & (flat > 0.25)
    arr[crest] = mix(arr[crest], C(hi), 0.45)
    sp = mask & (flat > 0.55) & (curv < 0.35) & (rip > 0.6)
    arr[sp] = mix(arr[sp], C(spec), 0.6)
    ridge_ = mask & ((cid != np.roll(cid, 1, 0)) | (cid != np.roll(cid, 1, 1))) & (flat > 0.1)
    arr[ridge_] = mix(arr[ridge_], C(hi), 0.35)

def _wall_strata(arr, rng, mask, vp, cols, lit_amt, horiz=False, gully=0.1):
    """Strata on a canyon wall in perspective: bands run toward the vanishing point (or level, on a wall facing us)."""
    if horiz: band = np.sin(YY * 0.9 + anoise(rng, 26, 2, 2) * 1.4)
    else:
        ang = np.arctan2(YY - vp[1], np.abs(XX - vp[0]) + 1)
        band = np.sin(ang * 26 + anoise(rng, 20, 3, 2) * 1.0)
    step = np.round(band * 1.5) / 1.5
    g = anoise(rng, 1.6, 10, 2)
    t = np.clip(lit_amt + step * 0.12 + g * gully, 0, 0.999)
    pal = np.array([C(c) for c in cols])
    col = pal[(t * len(cols)).astype(int)]
    arr[mask] = col[mask]
    ledge = mask & (np.abs(band - 0.97) < 0.04)
    arr[ledge] = mix(arr[ledge], C(cols[-1]), 0.5)

def _jagpoly(r, pts, j=2.0, sub=3):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        out.append((x0, y0))
        for k in range(1, sub):
            t = k / sub; out.append((x0 + (x1 - x0) * t + r.uniform(-j, j), y0 + (y1 - y0) * t + r.uniform(-j, j)))
    return out

def _grove_scene(seed=7, breeze=False):
    """A small grove standing alone in open grass at dusk, a lantern hung at its edge; in rain, or in a light breeze with flowers."""
    rng, r = rngs(seed)
    if breeze:
        arr = vgrad([(0, "#1a2433"), (36, "#33495f"), (70, "#7e5f6c"), (86, "#a8807a")])
        halo(arr, 30, 84, 50, "#c99f68", 0.35, 0.5)
        clouds(arr, rng, 0, 70, "#33495f", cover=-0.1, sx=40, sy=3, alpha=0.6, lit="#a8807a", light=(30, 84))
    else:
        arr = vgrad([(0, "#17242a"), (40, "#2c434a"), (78, "#587378"), (86, "#7d9799")])
        clouds(arr, rng, 0, 70, "#203239", cover=0.2, sx=34, sy=5, alpha=0.7, lit="#587378", light=(110, 80))
    hz = 86
    arr[below(line(rng, hz - 2, ((30, 2), (10, 0.8))))] = C("#2c434a" if not breeze else "#3a3048")
    fog_layer(arr, 74, 96, "#587378" if not breeze else "#7e5f6c", 0.5 if not breeze else 0.35, rng)
    rise = 92 - 8 * np.exp(-((xs - 70) / 34) ** 2) + noise1(rng, W, ((16, 1),))
    g = below(rise)
    n = anoise(rng, 16, 3, 3)
    arr[g] = ramp(np.clip(0.45 + n * 0.12 + (YY - 84) / 200, 0, 1), ["#16211b", "#1f2e25", "#2a3d31", "#3a5241"])[g]
    lean = 0.12 if breeze else 0.0
    trees = [(38, 84, 9), (48, 80, 12), (60, 78, 14), (72, 77, 16), (84, 78, 13), (96, 81, 11), (106, 84, 8),
             (54, 86, 9), (78, 86, 10), (90, 87, 8), (66, 87, 7)]
    for i, (x, yb, s) in enumerate(sorted(trees, key=lambda t: t[1])):
        ht = s * 2.3
        arr[int(yb - ht * 0.45):int(yb), int(x):int(x + max(1, s * 0.18))] = C("#121a15")
        for k in range(r.randint(3, 5)):
            bx = x + r.uniform(-s * 0.7, s * 0.7) + lean * s * 2; by = yb - ht * r.uniform(0.55, 0.95)
            broadleaf(arr, rng, bx, by, s * r.uniform(0.5, 0.8) * (1 + lean), s * r.uniform(0.4, 0.6), "#121a15", "#1f2e25", "#3a5241",
                      light_from=1, rough=0.45)
    emit = new_emit()
    lx, ly = 100, 90
    arr[ly - 3:104, lx + 4:lx + 6] = C("#36291f")
    arr[ly - 4, lx + 1:lx + 6] = C("#36291f")
    arr[ly - 2, lx:lx + 4] = C("#15110e"); arr[ly + 4, lx:lx + 4] = C("#15110e")
    arr[ly - 1:ly + 4, lx] = C("#1f1813"); arr[ly - 1:ly + 4, lx + 3] = C("#1f1813")
    for y in range(ly - 1, ly + 4):
        for x in range(lx + 1, lx + 3):
            emit[y, x] = list(C("#f4dca0" if y < ly + 3 else "#c99f68")) + [255]
    t = np.clip((YY - 92) / 46, 0, 1)
    pc = 101 - t * 24 + np.sin(t * 4) * 6
    path = g & (np.abs(XX - pc) < 0.6 + t * 6) & (YY > 93)
    arr[path] = ramp(np.clip(0.4 + noise2(rng, 2, 2)[path] * 0.2, 0, 1), ["#2a2019", "#36291f", "#584230"])
    grass_tufts(arr, r, g & (YY > 96), 220 if not breeze else 260, ["#2a3d31", "#3a5241", "#4c6440", "#1f2e25"] if not breeze else
                ["#16211b", "#1f2e25", "#2a3d31"], (1, 4) if not breeze else (2, 4), 0.2 if not breeze else 0.6)
    if breeze:                                      # a few wildflowers in the grass
        for _ in range(60):
            y = r.uniform(96, H); x = r.uniform(0, W)
            if not g[int(y), int(x)] or path[int(y), int(x)]: continue
            c = C(r.choice(["#a8807a", "#7e5f6c", "#cfdbe2", "#c99f68", "#574660"]))
            arr[int(y), int(x)] = c
            if y > 116 and int(x) + 1 < W: arr[int(y), int(x) + 1] = c
    warm = glow(lx + 1, ly + 1, 52, 0.75) * 1.2 + glow(lx + 1, ly + 1, 12) * 0.6
    if breeze: warm = warm + glow(30, 84, 120, 0.5) * 0.25
    petals = [(r.uniform(40, 144), r.uniform(50, 120)) for _ in range(18)] if breeze else []
    def post(img):
        if not breeze:
            rain(img, r, 140, col="#7d9799")
            specks(img, r, 8, ["#e3bf7a", "#f4dca0"], area=(40, 70, 110, 100))
        else:
            d = ImageDraw.Draw(img)
            for x, y in petals:                      # petals and leaves drifting downwind
                c = (168, 128, 122) if r.random() < 0.6 else (207, 219, 226)
                d.point((int(x), int(y)), fill=c)
                if r.random() < 0.5: d.point((int(x) + 1, int(y)), fill=c)
            wind(img, r, 14, "#a8807a", (0, 40, W, 110), (6, 14), 0.18, dy=0.05)
            specks(img, r, 6, ["#e3bf7a", "#f4dca0"], area=(60, 70, 110, 100))
    cool = (0.66, 0.72, 0.8) if not breeze else (0.74, 0.76, 0.84)
    return done(arr, warm, cool=cool, tint=(1.2, 0.9, 0.5), emit=emit, post=post)

def _grove_breeze(seed=7):
    return _grove_scene(seed, breeze=True)

SCENES = {"Glacier": L2.glacier, "Grove": L2.grove, "Lava Field": L2.lava_field, "Summit": L2.summit}
SCENES.update({k.rstrip("_").replace("_", " ").title(): v for k, v in list(globals().items())
               if callable(v) and getattr(v, "__module__", "") == __name__ and not k.startswith("_")})
