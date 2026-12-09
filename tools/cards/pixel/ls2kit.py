# Helpers for the full landscape set (Dec 9), built on landscape2.py's palette, quantize and lighting.
# Everything paints into a float H x W x 3 array; done() lights it, adds emitters and dithers into PAL.
import math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from landscape2 import (W, H, YY, XX, PAL, P, hexrgb, quantize, vgrad, noise1, noise2, paint, mix, glow,
                        ridge_mask, mountain, fog_layer, light_scene, rain, specks, finish)

C = hexrgb
xs = np.arange(W, dtype=float)

def rngs(seed): return np.random.default_rng(seed), random.Random(seed)

def anoise(rng, sx, sy, octaves=3):
    """Anisotropic smooth noise: sx, sy are feature sizes across and down."""
    out = np.zeros((H, W)); amp = 1
    for o in range(octaves):
        s = (max(0.5, sy / 2 ** o / 2.2), max(0.5, sx / 2 ** o / 2.2))
        n = gaussian_filter(rng.normal(size=(H, W)), s, mode="wrap")
        out += n / (n.std() + 1e-9) * 0.6 * amp; amp *= 0.5
    return out

def ramp(t, cols):
    """t (array 0..1) through a list of hex colours, smoothly."""
    cs = np.array([C(c) for c in cols]); t = np.clip(t, 0, 1) * (len(cs) - 1)
    i = np.clip(np.floor(t).astype(int), 0, len(cs) - 2); f = (t - i)[..., None]
    return cs[i] * (1 - f) + cs[i + 1] * f

def put(arr, mask, colarr):
    arr[mask] = colarr[mask] if np.ndim(colarr) == 3 else colarr

def line(rng, base, amps=((24, 4), (9, 1.6), (4, 0.6))):
    return base + noise1(rng, W, amps)

def below(prof): return YY >= prof[None, :]

# ---------------------------------------------------------------- sky things

def stars(arr, r, n, ymax, cols=("#9fb6c8", "#cfdbe2", "#6f8ba3", "#587378"), xr=(0, W), ymin=0):
    for _ in range(n):
        x, y = r.randrange(*xr), r.randrange(ymin, ymax)
        arr[y, x] = mix(arr[y, x], C(r.choice(cols)), 0.85)

def disc(arr, x, y, rad, col, shade=None, off=(1.5, 1)):
    m = np.hypot(XX - x, YY - y) <= rad; arr[m] = C(col)
    if shade: arr[(np.hypot(XX - x + off[0], YY - y - off[1]) <= rad * 0.75) & m] = C(shade)
    return m

def halo(arr, x, y, rad, col, a, sy=1.0):
    arr[:] = mix(arr, C(col), (glow(x, y, rad, sy) * a)[..., None])

def clouds(arr, rng, y0, y1, col, cover=0.0, sx=16, sy=4, alpha=0.85, lit=None, light=(0, 0), lit_a=0.6,
           under=None, under_a=0.5, soft=2.5):
    """Banks of cloud between y0 and y1 (stretched noise), optionally rimmed by a light at `light`."""
    n = anoise(rng, sx, sy, 3)
    env = np.sin(np.clip((YY - y0) / max(1, y1 - y0), 0, 1) * math.pi)
    d = n * 0.9 + env * 1.2 - 1.0 + cover
    a = np.clip(d * soft, 0, 1) * (YY >= y0) * (YY <= y1)
    base = np.broadcast_to(C(col), arr.shape).copy()
    if lit is not None:
        gy = np.gradient(gaussian_filter(d, 1.2), axis=0); gx = np.gradient(gaussian_filter(d, 1.2), axis=1)
        lx, ly = light
        vx, vy = lx - XX, ly - YY; vn = np.hypot(vx, vy) + 1e-6
        face = np.clip((gx * vx + gy * vy) / vn * -3.0, 0, 1)
        base = mix(base, C(lit), (face * lit_a)[..., None])
    if under is not None:
        base = mix(base, C(under), (np.clip(1 - d * 1.5, 0, 1) * under_a)[..., None])
    arr[:] = mix(arr, base, (a * alpha)[..., None])
    return a

# ---------------------------------------------------------------- rock and land

def shade_mask(arr, rng, mask, lit, mid, shade, light_from=-1, light_y=0.25, bulge=3.0, ridges=6.0, streak=0.0,
               strata=0.0, scale=7, soft=True, tex=6, sharp=0.0, fine=1.5):
    """Relief shading for any shape: rounded by distance from its edge, cut by ridged noise and optional streaks."""
    dist = distance_transform_edt(mask)
    rel = np.sqrt(np.clip(dist, 0, 14)) * bulge
    gul = 1 - np.abs(noise2(rng, scale, 3))
    rel = rel + gul * ridges + noise2(rng, 2.5, 2) * fine
    if streak: rel = rel + anoise(rng, 1.3, 9) * streak
    if strata: rel = rel + np.sin(YY * 1.1 + anoise(rng, 20, 3) * 2) * strata
    rel = gaussian_filter(rel, 0.7)
    gx = np.gradient(rel, axis=1); gy = np.gradient(rel, axis=0)
    illum = -light_from * gx * 0.9 - gy * light_y
    lc, mc, sc = C(lit), C(mid), C(shade)
    if soft:
        t2 = gaussian_filter(np.clip(illum * 0.9 + 0.55, 0, 1), 1.4 - sharp)[..., None]
        base = np.where(t2 > 0.5, mix(mc, lc, np.clip((t2 - 0.5) * 2, 0, 1)), mix(sc, mc, np.clip(t2 * 2, 0, 1)))
    else:
        t = np.clip(illum * 0.9 + 0.5, 0, 1)[..., None]
        base = np.where(t > 0.62, lc, np.where(t > 0.38, mc, sc))
    base = base + noise2(rng, 2, 2)[..., None] * tex
    arr[mask] = base[mask]
    return illum

def land(arr, rng, mask, cfar, cnear, y0=None, y1=H, tex=0.45, scale=3, sx=None, sy=None, dark=None, dark_a=0.0):
    """Ground: a far-to-near gradient broken by texture (stretched sideways for flat country)."""
    y0 = y0 if y0 is not None else int(np.argmax(mask.any(1)))
    t = np.clip((YY - y0) / max(1, y1 - y0), 0, 1)
    n = anoise(rng, sx, sy, 3) if sx else noise2(rng, scale, 3)
    col = mix(C(cfar), C(cnear), np.clip(t + n * tex * 0.5, 0, 1)[..., None])
    if dark: col = mix(col, C(dark), (np.clip(-n, 0, 1) * dark_a)[..., None])
    arr[mask] = col[mask]
    return n

def edge_of(mask, dy=1):
    """The top edge pixels of a mask (a rim to catch light)."""
    return mask & ~np.roll(mask, dy, axis=0)

def side_edge(mask, dx):
    return mask & ~np.roll(mask, dx, axis=1)

def rim(arr, mask, col, a=0.7, width=1, side=None):
    e = edge_of(mask) if side is None else side_edge(mask, side)
    for k in range(width):
        ek = np.roll(e, k, axis=0) & mask
        arr[ek] = mix(arr[ek], C(col), a * (1 - k / max(1, width)))

def spire_mask(rng, cx, top, base, w_top, w_base, bend=0.0, wob=1.2, round_top=2.5):
    t = np.clip((YY - top) / max(1, base - top), 0, 1)
    cxy = cx + np.sin(t * 2.4) * bend
    hw = w_top + (w_base - w_top) * t ** 1.4 + noise2(rng, 3, 2) * wob
    m = (np.abs(XX - cxy) < hw) & (YY >= top) & (YY <= base)
    cap = (YY < top + round_top * 2) & (np.hypot((XX - cxy) / max(1, w_top), (YY - top - round_top * 2) / (round_top * 2)) > 1.05)
    return m & ~cap

def blob(rng, cx, cy, rx, ry, rough=0.3, scale=3):
    d = np.hypot((XX - cx) / rx, (YY - cy) / ry)
    return d + noise2(rng, scale, 2) * rough < 1

# ---------------------------------------------------------------- water

def water(arr, rng, mask, axis_y, top, bot, refl=0.55, wob=1.5, ripples=0.25, rip_col=None, fade=0.6, darken=0.82):
    """Water inside `mask`: its own deep gradient mixed with a rippled mirror of whatever is above axis_y."""
    src = arr.copy()
    ys = np.nonzero(mask.any(1))[0]
    if len(ys) == 0: return
    y0, y1 = ys.min(), ys.max()
    t = np.clip((YY - y0) / max(1, y1 - y0), 0, 1)
    base = mix(C(top), C(bot), t[..., None])
    rn = anoise(rng, 14, 1.2, 2)
    off = rn * wob * (1 + (YY - axis_y).clip(0) * 0.04)
    sy = np.clip(2 * axis_y - YY - 1, 0, H - 1); sx = np.clip(XX + off, 0, W - 1)
    refc = np.stack([map_coordinates(src[..., k], [sy, sx], order=0) for k in range(3)], -1) * darken
    f = refl * (1 - t * fade)
    out = mix(base, refc, f[..., None])
    if ripples:
        rl = anoise(rng, 10, 0.8, 2)
        rc = C(rip_col) if rip_col else out * 1.25
        out = mix(out, rc, (np.clip(rl - 0.7, 0, 1) * ripples * 3)[..., None])
        out = out * (1 - np.clip(-rl - 0.8, 0, 1) * ripples * 1.5)[..., None]
    arr[mask] = out[mask]

def glitter(arr, r, x, y0, y1, col, w0=1, w1=6, density=0.6, a=0.9, jitter=1.5):
    """A broken path of light on water under a low sun or moon."""
    for y in range(int(y0), int(y1)):
        t = (y - y0) / max(1, y1 - y0); w = w0 + (w1 - w0) * t
        if r.random() > density: continue
        L = max(1, int(r.uniform(0.3, 1.0) * w * 2)); x0 = int(x + r.uniform(-w, w) * 0.8 + r.uniform(-jitter, jitter) - L / 2)
        for k in range(L):
            if 0 <= x0 + k < W and 0 <= y < H: arr[y, x0 + k] = mix(arr[y, x0 + k], C(col), a)

def foam(arr, r, mask, n, col, length=(2, 6), a=0.7):
    pts = np.argwhere(mask)
    if len(pts) == 0: return
    for _ in range(n):
        y, x = pts[r.randrange(len(pts))]; L = r.randint(*length)
        for k in range(L):
            if x + k < W and mask[y, x + k]: arr[y, x + k] = mix(arr[y, x + k], C(col), a)

def waves(arr, rng, mask, y0, y1, crest, trough, density=0.5, sx=10, sy=1.4, a=0.6):
    n = anoise(rng, sx, sy, 2); t = np.clip((YY - y0) / max(1, y1 - y0), 0, 1)
    cr = (n > 1.1 - density * 0.6) & mask
    arr[cr] = mix(arr[cr], C(crest), a)
    tr = (n < -0.9) & mask
    arr[tr] = mix(arr[tr], C(trough), 0.5)

# ---------------------------------------------------------------- plants

def conifer(arr, r, x, yb, h, col, w=None, lit=None, light_from=-1, trunk=None):
    w = w if w is not None else h * 0.3
    tiers = max(2, int(h / 4)); top = yb - h
    for y in range(int(top), int(yb)):
        if y < 0 or y >= H: continue
        t = (y - top) / h
        tier = ((y - top) % (h / tiers)) / (h / tiers)
        hw = w * (0.15 + 0.85 * t) * (0.55 + 0.45 * tier) + r.uniform(-0.5, 0.5)
        x0, x1 = int(round(x - hw)), int(round(x + hw)) + 1
        for xx in range(max(0, x0), min(W, x1)):
            c = col
            if lit and ((xx - x) * light_from > hw * 0.2) and r.random() < 0.8: c = lit
            arr[y, xx] = C(c)
    if trunk:
        for y in range(int(yb), int(yb + max(1, h * 0.08))):
            if 0 <= y < H and 0 <= x < W: arr[y, int(x)] = C(trunk)

def treeline(rng, base, height, kind="conifer", spacing=(2, 4), r=None):
    """Top line of a band of trees, as W heights (smaller y = taller)."""
    r = r or random.Random(int(rng.integers(1 << 30)))
    top = np.full(W, 1e9); x = -4
    b = base if np.ndim(base) else np.full(W, float(base))
    while x < W + 4:
        h = height * r.uniform(0.6, 1.15); cx = x
        if kind == "conifer":
            prof = b - h + np.abs(xs - cx) * r.uniform(1.6, 2.6)
        else:
            rad = h * r.uniform(0.5, 0.8)
            prof = b - h + rad - np.sqrt(np.clip(rad ** 2 - (xs - cx) ** 2, 0, None))
            prof = np.where(np.abs(xs - cx) < rad, prof, 1e9)
        top = np.minimum(top, prof); x += r.randint(*spacing)
    top = np.minimum(top, b) + noise1(rng, W, ((3, 0.6),))
    return top

def broadleaf(arr, rng, cx, cy, rx, ry, dark, mid, lit, light_from=-1, rough=0.35, trunk=None, trunk_w=1, yb=None):
    if trunk and yb:
        arr[int(cy):int(yb), int(cx - trunk_w / 2):int(cx + trunk_w / 2 + 1)] = C(trunk)
    m = blob(rng, cx, cy, rx, ry, rough, 2)
    n = noise2(rng, 1.8, 2)
    t = 0.5 - light_from * (XX - cx) / rx * 0.35 - (YY - cy) / ry * 0.35 + n * 0.3
    col = ramp(t, [dark, mid, lit])
    arr[m] = col[m]
    return m

def reeds(arr, r, area, n, cols, h=(3, 8), lean=0.0, a=1.0):
    x0, y0, x1, y1 = area
    for _ in range(n):
        x = r.uniform(x0, x1); y = r.randint(y0, y1); L = r.randint(*h)
        c = C(r.choice(cols)); ln = lean + r.uniform(-0.15, 0.15)
        for k in range(L):
            px, py = int(round(x + ln * k)), y - k
            if 0 <= px < W and 0 <= py < H: arr[py, px] = mix(arr[py, px], c, a)

def grass_tufts(arr, r, mask, n, cols, h=(1, 3), lean=0.3):
    pts = np.argwhere(mask)
    for _ in range(n):
        y, x = pts[r.randrange(len(pts))]; c = C(r.choice(cols))
        for k in range(r.randint(*h)):
            px = int(round(x + lean * k)); py = y - k
            if 0 <= px < W and 0 <= py < H: arr[py, px] = c

# ---------------------------------------------------------------- air, smoke, fire

def plume(arr, rng, x, y, h, w0, w1, col, alpha=0.7, lean=0.0, wisp=0.7, curve=0.0, dens=1.0):
    """A soft rising column of steam or smoke, widening and thinning upward."""
    t = np.clip((y - YY) / h, 0, 1)
    cx = x + lean * (y - YY) + curve * (y - YY) ** 2 / h + np.sin(t * 6 + x) * 1.2
    wdt = w0 + (w1 - w0) * t
    d = np.abs(XX - cx) / np.maximum(wdt, 0.5)
    n = anoise(rng, 5, 7, 3)
    a = np.exp(-d ** 2 * 1.6) * (1 - t) ** 0.8 * np.clip(0.55 + n * wisp, 0, 1.3) * (YY <= y) * (YY >= y - h) * dens
    a = np.clip(a, 0, 1)
    arr[:] = mix(arr, C(col), (a * alpha)[..., None])
    return a

def wind(img, r, n, col, area=(0, 0, W, H), length=(4, 12), a=0.45, dy=0.0):
    d = ImageDraw.Draw(img); cc = C(col)
    for _ in range(n):
        x = r.randint(area[0] - 10, area[2]); y = r.randint(area[1], area[3] - 1); L = r.randint(*length)
        for k in range(L):
            px, py = x + k, int(round(y + dy * k + math.sin(k * 0.4) * 0.6))
            if 0 <= px < W and 0 <= py < H:
                fa = a * math.sin(k / L * math.pi)
                b = img.getpixel((px, py)); d.point((px, py), fill=tuple(int(bb * (1 - fa) + v * fa) for bb, v in zip(b, cc)))

def birds(img, r, n, col, area):
    d = ImageDraw.Draw(img); c = tuple(C(col).astype(int))
    for _ in range(n):
        x = r.randint(area[0], area[2]); y = r.randint(area[1], area[3])
        for px, py in ((x - 1, y - 1), (x, y), (x + 1, y - 1)):
            if 0 <= px < W and 0 <= py < H: d.point((px, py), fill=c)
        if r.random() < 0.5: d.point((x - 2, y - 1), fill=c); d.point((x + 2, y - 1), fill=c)

LAVA = ["#2a1311", "#55211c", "#742f26", "#8e3a22", "#b8532c", "#d9783a", "#eea24f", "#e3bf7a", "#f4dca0"]

def lava(emit, mask, heat):
    """Molten rock: emitted colours (they skip the night lighting) from a heat field 0..1."""
    col = ramp(heat, LAVA)
    emit[mask, :3] = col[mask]; emit[mask, 3] = 255

def new_emit(): return np.zeros((H, W, 4))

def done(arr, warm=None, cool=(0.8, 0.86, 0.96), tint=(1.1, 0.8, 0.5), emit=None, post=None, spread=18):
    warm = np.zeros((H, W)) if warm is None else warm
    out = light_scene(arr, warm, cool=cool, tint=tint)
    img = finish(out, emit)
    if post: post(img)
    return Image.fromarray(quantize(np.asarray(img).astype(float), spread))

def bolt(arr, r, x, y0, y1, col, glow_col=None, branch=2):
    pts = []; x = float(x)
    for y in range(int(y0), int(y1)):
        x += r.choice((-1, 0, 0, 1)) * r.uniform(0.5, 1.5); pts.append((y, int(x)))
    for y, xx in pts:
        if 0 <= xx < W and 0 <= y < H: arr[y, xx] = C(col)
    for _ in range(branch):
        y, xx = pts[r.randrange(len(pts) // 2, len(pts))]; d = r.choice((-1, 1)); xx = float(xx)
        for k in range(r.randint(4, 10)):
            xx += d * r.uniform(0.3, 1.2); y += 1
            if 0 <= int(xx) < W and 0 <= y < H: arr[y, int(xx)] = mix(arr[y, int(xx)], C(col), 0.8)
    return pts

def persp_cells(rng, hz, n=40, k=40.0, depth=6.0, warp=0.25):
    """Voronoi cells laid flat on the ground in perspective: returns (gap in pixels, cell id, inside-ground mask)."""
    g = YY > hz + 0.5
    dy = np.maximum(YY - hz, 0.5)
    u = (XX - W / 2) / dy * (k / 20); v = k / dy
    u = u + gaussian_filter(rng.normal(size=(H, W)), 4) * warp * 8; v = v + gaussian_filter(rng.normal(size=(H, W)), 4) * warp * 4
    pts = np.stack([rng.uniform(-6, 6, n * 4), rng.uniform(k / 74, depth * 1.2, n * 4)], -1)
    d = np.sqrt((u[..., None] - pts[:, 0]) ** 2 + (v[..., None] - pts[:, 1]) ** 2)
    o = np.argsort(d, -1)
    d0 = np.take_along_axis(d, o[..., :1], -1)[..., 0]; d1 = np.take_along_axis(d, o[..., 1:2], -1)[..., 0]
    guv = d1 - d0
    gy, gx = np.gradient(gaussian_filter(guv, 0.6))
    gap = guv / (np.hypot(gx, gy) + 1e-3)          # distance to the nearest seam, in pixels
    return gap, o[..., 0], g

def channels(arr_mask_shape, r, starts, y_end, spread=0.6, split=0.05, w0=4.0, w1=0.4, wander=0.9, max_n=40):
    """Branching channels drawn from the bottom of the picture upward (toward the horizon), narrowing with distance."""
    m = np.zeros((H, W), bool); live = [(float(x), float(H + 2), 0.0, w0) for x in starts]; n = 0
    while live and n < 4000:
        x, y, dx, w = live.pop(); n += 1
        while y > y_end:
            t = (H - y) / max(1, H - y_end); ww = w * (1 - t) + w1 * t
            dx = dx * 0.85 + r.uniform(-wander, wander) * 0.5
            x += dx * (0.4 + (1 - t)); y -= 1
            if 0 <= int(y) < H:
                a, b = int(round(x - ww)), int(round(x + ww)) + 1
                m[int(y), max(0, a):max(0, min(W, b))] = True
            if r.random() < split and len(live) < max_n:
                live.append((x, y, dx + r.choice((-1, 1)) * spread * 2, w * 0.75)); w *= 0.85
    return m

def ledges(arr, rng, tops, top_cols, face_cols, rim_col=None, rim_a=0.5, strata=True):
    """Shelves of rock seen from the front, far to near: each a lit top band then a darker face with bedding lines."""
    masks = []
    for (prof, thick), tc, fc in zip(tops, top_cols, face_cols):
        top = below(prof); face = below(prof + thick)
        n = anoise(rng, 14, 2, 3)
        arr[top] = mix(C(tc[0]), C(tc[1]), np.clip(0.5 + n * 0.4, 0, 1)[..., None])[top]
        nf = anoise(rng, 20, 1.2, 2) if strata else noise2(rng, 2, 2)
        vf = anoise(rng, 1.5, 8, 2)
        tf = np.clip(0.5 + nf * 0.3 + vf * 0.25 - (YY - prof[None, :]) * 0.02, 0, 1)
        arr[face] = ramp(tf, fc)[face]
        if rim_col: rim(arr, top, rim_col, rim_a)
        masks.append(top)
    return masks

def warped_gap(rng, n, box, warp=40, warp_y=16, squash=2.2, fine=6):
    """Distance to the nearest seam between plates, with the plates domain-warped so seams wander (as in lava_field)."""
    cells = rng.uniform([box[0], box[1]], [box[2], box[3]], (n, 2))
    wx = XX + gaussian_filter(rng.normal(size=(H, W)), 5) * warp + gaussian_filter(rng.normal(size=(H, W)), 2.5) * fine
    wy = YY + gaussian_filter(rng.normal(size=(H, W)), 5) * warp_y + gaussian_filter(rng.normal(size=(H, W)), 2.5) * fine * 0.4
    d = np.sqrt((wx[..., None] - cells[:, 0]) ** 2 + ((wy[..., None] - cells[:, 1]) * squash) ** 2)
    ds = np.sort(d, -1)
    return ds[..., 1] - ds[..., 0], np.argmin(d, -1)

def ground_polys(rng, hz, spacing=0.25, K=30.0, warp=0.12, zmax=8.0, jitter=0.4):
    """Polygons lying flat on the ground in true perspective (jittered grid in world space).
    Returns (seam width in pixels, cell id, ground mask)."""
    from scipy.spatial import cKDTree
    g = YY > hz + 0.5
    dy = np.maximum(YY - hz, 0.5)
    z = K / dy; xw = (XX - W / 2) / dy
    xw = xw + gaussian_filter(rng.normal(size=(H, W)), 3) * warp * spacing * 4 / np.maximum(dy, 1) * 8
    zw = z + gaussian_filter(rng.normal(size=(H, W)), 3) * warp * spacing * 4 / np.maximum(dy, 1) * 8
    zs = np.arange(K / 80, zmax, spacing); pts = []
    for zz in zs:
        xr = (W / 2) / max(K / zz, 0.5) + spacing * 2
        for xx in np.arange(-xr, xr, spacing):
            pts.append((xx + rng.uniform(-jitter, jitter) * spacing, zz + rng.uniform(-jitter, jitter) * spacing))
    tree = cKDTree(np.array(pts))
    q = np.stack([xw.ravel(), zw.ravel()], -1)
    d, i = tree.query(q, k=2)
    gap = ((d[:, 1] - d[:, 0]) * 0.5).reshape(H, W) * dy
    return gap, i[:, 0].reshape(H, W), g

def palm(arr, r, x, yb, h, lean=0.2, col="#0b0908", frond="#121a15", lit=None, nf=8, light_from=-1):
    """A palm: a curving ringed trunk and drooping fronds with leaflets."""
    tx, ty = float(x), float(yb)
    for k in range(int(h)):
        t = k / h
        tx += lean * (0.4 + t * 1.6); ty -= 1
        w = 2 if t < 0.6 else 1
        for j in range(w):
            if 0 <= int(tx) + j < W and 0 <= int(ty) < H: arr[int(ty), int(tx) + j] = C(col)
    for f in range(nf):
        a = -math.pi + (f + 0.5) / nf * math.pi + r.uniform(-0.15, 0.15)
        L = h * r.uniform(0.38, 0.55); px, py = tx, ty
        for j in range(int(L)):
            u = j / L
            px = tx + math.cos(a) * j; py = ty + math.sin(a) * j * 0.6 + (u ** 2) * L * 0.55
            c = lit if (lit and math.cos(a) * light_from > 0 and r.random() < 0.6) else frond
            if 0 <= int(px) < W and 0 <= int(py) < H: arr[int(py), int(px)] = C(c)
            if j > 2 and j % 2 == 0:               # leaflets hanging off the rib
                for q in (1, 2):
                    qy = int(py) + q
                    if 0 <= int(px) < W and 0 <= qy < H: arr[qy, int(px)] = C(frond)
    if 0 <= int(tx) < W and 0 <= int(ty) < H: arr[int(ty), int(tx)] = C(frond)

def poly_mask(pts, smooth=0.0, rng=None, rough=0.0):
    """Filled polygon as a mask (drawn at 4x then reduced), optionally rounded and roughened."""
    im = Image.new("L", (W * 4, H * 4), 0)
    ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in pts], fill=255)
    a = np.asarray(im.resize((W, H), Image.BILINEAR)) / 255.0
    if smooth: a = gaussian_filter(a, smooth)
    if rough and rng is not None: a = a + noise2(rng, 1.5, 2) * rough
    return a > 0.5

def curve_mask(pts, widths, smooth=0.6):
    """A smooth thick curve through pts with per-point widths (pixels), drawn at 4x for natural edges."""
    im = Image.new("L", (W * 4, H * 4), 0); d = ImageDraw.Draw(im)
    for (x0, y0), (x1, y1), w0, w1 in zip(pts[:-1], pts[1:], widths[:-1], widths[1:]):
        w = max(1, int(round((w0 + w1) / 2 * 4)))
        d.line([(x0 * 4, y0 * 4), (x1 * 4, y1 * 4)], fill=255, width=w)
        rr = w / 2; d.ellipse([x1 * 4 - rr, y1 * 4 - rr, x1 * 4 + rr, y1 * 4 + rr], fill=255)
    a = np.asarray(im.resize((W, H), Image.BILINEAR)) / 255.0
    return gaussian_filter(a, smooth) > 0.45

def wander(r, x0, y0, x1, y1, n=60, amp=6.0, freq=2.0, ph=None):
    """Points along a wandering line from (x0,y0) to (x1,y1)."""
    ph = r.uniform(0, 6.28) if ph is None else ph
    out = []
    for i in range(n + 1):
        t = i / n
        nx, ny = -(y1 - y0), (x1 - x0); L = math.hypot(nx, ny) + 1e-9
        o = math.sin(t * math.pi * freq + ph) * amp * math.sin(t * math.pi) + math.sin(t * 13 + ph * 2) * amp * 0.15
        out.append((x0 + (x1 - x0) * t + nx / L * o, y0 + (y1 - y0) * t + ny / L * o))
    return out

def render_heightfield(hgt, us, vs, cx, cy, sx, sy, hk, cols, light=(-0.8, -0.35, 0.6), persp=0.12, shadow=True,
                       extra=None):
    """Paint a ground height field (rows vs far-to-near, cols us) onto the screen, far rows first.
    cols: function(h, shade, U, V) -> rgb array. Returns (rgb canvas, coverage mask, shade at pixel, h at pixel)."""
    du = us[1] - us[0]; dv = vs[1] - vs[0]
    gv, gu = np.gradient(hgt, dv, du)
    L = np.array(light, float); L /= np.linalg.norm(L)
    nrm = np.sqrt(gu ** 2 + gv ** 2 + 1)
    shade = (-gu * L[0] - gv * L[1] + L[2]) / nrm
    if shadow:                                      # march toward the light across the field
        lit = np.ones_like(hgt, bool); tanel = L[2] / math.hypot(L[0], L[1])
        stepu, stepv = -L[0] / math.hypot(L[0], L[1]), -L[1] / math.hypot(L[0], L[1])
        for k in range(1, 60):
            su = int(round(stepu * k * 0.02 / du)); sv = int(round(stepv * k * 0.02 / dv))
            sh = np.roll(np.roll(hgt, -sv, 0), -su, 1)
            lit &= ~(sh > hgt + k * 0.02 * tanel)
        shade = np.where(lit, shade, shade * 0.25 - 0.1)
    U, V = np.meshgrid(us, vs)
    col = cols(hgt, shade, U, V)
    s = 1 + V * persp
    X = np.round(cx + U * sx * s).astype(int); Y = np.round(cy + V * sy * s - hgt * hk * s).astype(int)
    canvas = np.zeros((H, W, 3)); cov = np.zeros((H, W), bool); sh_px = np.zeros((H, W)); h_px = np.zeros((H, W))
    ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
    for i in range(len(vs)):                        # far to near: nearer rows overwrite
        m = ok[i]
        canvas[Y[i, m], X[i, m]] = col[i, m]; cov[Y[i, m], X[i, m]] = True
        sh_px[Y[i, m], X[i, m]] = shade[i, m]; h_px[Y[i, m], X[i, m]] = hgt[i, m]
    return canvas, cov, sh_px, h_px

def mountain2(arr, rng, r, peak_x, peak_y, base_y, half_w, lit, shade, light_from=-1, mid=None, snow=None, snow_depth=0,
              shoulders=3, rough=2.0, soft=True, crisp=False):
    """Like landscape2.mountain, but the outline is built from a main summit plus offset shoulders and notches,
    so ridgelines step and break instead of running straight."""
    prof = np.full(W, 1e9)
    cones = [(peak_x, peak_y, half_w, 1.0)]
    for i in range(shoulders):
        side = r.choice((-1, 1)); dx = side * half_w * r.uniform(0.25, 0.7)
        cones.append((peak_x + dx, peak_y + abs(dx) * (base_y - peak_y) / half_w * r.uniform(0.45, 0.85), half_w * r.uniform(0.35, 0.6),
                      r.uniform(0.9, 1.4)))
    for cx, cy, hw, p in cones:
        k = (base_y - peak_y) / half_w
        prof = np.minimum(prof, cy + (np.abs(xs - cx) * k) ** p / max(1e-6, k ** (p - 1)) if p != 1 else cy + np.abs(xs - cx) * k)
    prof += noise1(rng, W, ((14, rough * 1.4), (6, rough * 0.8), (3, rough * 0.35))) * np.clip(np.abs(xs - peak_x) / 6, 0.3, 1.5)
    m = below(prof) & (YY <= base_y + 40)
    rel = -np.abs(XX - peak_x) * 0.6
    gul = 1 - np.abs(noise2(rng, 7, 3))
    stretch = Image.fromarray(((gul + 1) * 100).clip(0, 255).astype(np.uint8)).resize((W, H * 3)).crop((0, 0, W, H))
    gul2 = np.asarray(stretch) / 100 - 1
    for cx, cy, hw, p in cones[1:]:
        rel = rel + np.clip(1 - np.abs(XX - cx) / hw, 0, 1) * 6
    rel = gaussian_filter(rel + gul * 6 + gul2 * 5 + noise2(rng, 2.5, 2) * 1.0, 0.8)
    gx = np.gradient(rel, axis=1); gy = np.gradient(rel, axis=0)
    illum = -light_from * gx * 0.9 - gy * 0.25
    lit_c, shade_c = C(lit), C(shade); mid_c = C(mid) if mid else (lit_c + shade_c) / 2
    t2 = gaussian_filter(np.clip(illum * 0.9 + 0.55, 0, 1), 1.4 if not crisp else 0.5)[..., None]
    if crisp:
        base = np.where(t2 > 0.62, lit_c, np.where(t2 > 0.4, mid_c, shade_c))
    else:
        base = np.where(t2 > 0.5, mix(mid_c, lit_c, np.clip((t2 - 0.5) * 2, 0, 1)), mix(shade_c, mid_c, np.clip(t2 * 2, 0, 1)))
    base = base + noise2(rng, 2, 2)[..., None] * (4 if not crisp else 2)
    if snow:
        depth = snow_depth + gul2 * 5 + noise2(rng, 3, 2) * 3
        sl = ((YY - prof[None, :]) < depth) | ((gul2 > 0.45) & (YY < peak_y + (base_y - peak_y) * 0.45))
        sl &= YY < peak_y + (base_y - peak_y) * 0.62
        sc = np.where(t2 > 0.5, C(snow[0]), C(snow[1]))
        base = np.where(sl[..., None], sc, base)
    arr[m] = base[m]
    return prof, m

def cliff_shade(arr, rng, mask, lit, mid, shade, light_from=-1, strata=0.9, gully=1.0, tex=3, round_edge=2.5, **_):
    """Rock faces without blotches: light falls off across the face, strata run in warped bands, gullies run down it."""
    if not mask.any(): return
    idx = np.where(mask, XX, np.nan)
    with np.errstate(all="ignore"):
        lo = np.nanmin(idx, 1); hi = np.nanmax(idx, 1)
    lo = np.nan_to_num(lo, nan=0)[:, None]; hi = np.nan_to_num(hi, nan=W)[:, None]
    u = np.clip((XX - lo) / np.maximum(hi - lo, 1), 0, 1)
    across = (0.5 - u) * (-light_from)
    edge = np.clip(distance_transform_edt(mask) / round_edge, 0, 1)
    band = np.sin(YY * strata + anoise(rng, 28, 3, 2) * 1.6)
    step = np.round(band * 1.5) / 1.5
    gul = anoise(rng, 1.8, 12, 2)
    t = np.clip(0.5 + across * 0.55 + step * 0.08 + gul * 0.1 * gully + noise2(rng, 2, 2) * 0.03 - (1 - edge) * 0.08, 0, 1)
    col = ramp(t, [shade, mid, lit])
    col = col + noise2(rng, 1.5, 1)[..., None] * tex
    ledge = (np.abs(band - 0.95) < 0.05)
    col = np.where(ledge[..., None], mix(col, C(lit), 0.25), col)
    arr[mask] = col[mask]

def facet_shade(arr, rng, mask, cols, cell=8.0, normal=(0.0, 0.0, 1.0), jitter=0.55, light=(-0.6, -0.6, 0.55), warp=1.2,
                crack=None, crack_a=0.6, edge_lit=None, normal_fn=None, squash=1.0, inner=0.0):
    """Crisp faceted rock: the mask is broken into irregular facets, each lit flat from its own tilted normal and
    stepped onto a few palette tones. Returns (cell id, per-pixel shade)."""
    from scipy.spatial import cKDTree
    if not mask.any(): return None, None
    ys, xs_ = np.nonzero(mask)
    area = len(ys); n = max(3, int(area / (cell * cell)))
    pick = rng.integers(0, area, n)
    pts = np.stack([xs_[pick] + rng.uniform(-0.5, 0.5, n), (ys[pick] + rng.uniform(-0.5, 0.5, n)) * squash], -1)
    wx = XX + gaussian_filter(rng.normal(size=(H, W)), 2) * warp * 3
    wy = (YY + gaussian_filter(rng.normal(size=(H, W)), 2) * warp * 3) * squash
    cid = cKDTree(pts).query(np.stack([wx.ravel(), wy.ravel()], -1))[1].reshape(H, W)
    L = np.array(light, float); L /= np.linalg.norm(L)
    base = np.array(normal, float)
    nrm = np.zeros((n, 3))
    for i in range(n):
        b = normal_fn(pts[i, 0], pts[i, 1] / squash) if normal_fn else base
        v = np.array(b, float) + rng.normal(0, jitter, 3) * np.array([1, 1, 0.3])
        nrm[i] = v / (np.linalg.norm(v) + 1e-9)
    sh = (nrm @ L)[cid]
    if inner: sh = sh + noise2(rng, 2, 2) * inner
    t = np.clip(sh * 0.5 + 0.5, 0, 0.999)
    idx = (t * len(cols)).astype(int)
    pal = np.array([C(c) for c in cols])
    col = pal[np.clip(idx, 0, len(cols) - 1)]
    arr[mask] = col[mask]
    if crack is not None:
        edge = mask & ((cid != np.roll(cid, 1, 0)) | (cid != np.roll(cid, 1, 1)))
        arr[edge] = mix(arr[edge], C(crack), crack_a)
    if edge_lit is not None:
        e2 = mask & (cid != np.roll(cid, 1, 0)) & (sh > 0.3)
        arr[e2] = mix(arr[e2], C(edge_lit), 0.5)
    return cid, sh

def profile_relief(arr, rng, prof, lit, mid, shade, light_from=-1, snow=None, snow_depth=4, crisp=True, mask=None, gully=1.0,
                   ymax=None):
    """Mountain-style relief under any skyline: faces turn toward or away from the light with the skyline's own slopes,
    cut by spurs and couloirs; crisp three-tone like Glacier and Summit."""
    m = below(prof) if mask is None else mask
    if ymax is not None: m &= YY <= ymax
    sm = gaussian_filter(prof, 3)
    rel = -np.tile(sm, (H, 1)) * 0.9
    gul = 1 - np.abs(noise2(rng, 7, 3))
    stretch = Image.fromarray(((gul + 1) * 100).clip(0, 255).astype(np.uint8)).resize((W, H * 3)).crop((0, 0, W, H))
    gul2 = np.asarray(stretch) / 100 - 1
    rel = gaussian_filter(rel + (gul * 6 + gul2 * 5) * gully + noise2(rng, 2.5, 2) * 1.0, 0.7)
    gx = np.gradient(rel, axis=1); gy = np.gradient(rel, axis=0)
    illum = -light_from * gx * 0.9 - gy * 0.25
    t = np.clip(illum * 0.9 + 0.5, 0, 1)[..., None]
    lc, mc, sc = C(lit), C(mid), C(shade)
    if crisp: base = np.where(t > 0.62, lc, np.where(t > 0.4, mc, sc))
    else: base = mix(sc, lc, t)
    base = base + noise2(rng, 2, 2)[..., None] * 2
    if snow:
        depth = snow_depth + gul2 * 4 + noise2(rng, 3, 2) * 2
        sl = ((YY - prof[None, :]) < depth) | ((gul2 > 0.5) & ((YY - prof[None, :]) < snow_depth * 4))
        base = np.where(sl[..., None], np.where(t > 0.5, C(snow[0]), C(snow[1])), base)
    arr[m] = base[m]
    return m, t[..., 0]
