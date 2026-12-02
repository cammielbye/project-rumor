#!/usr/bin/env python3
"""The hollow mountain, inside, second pass (Dec 2).

Cam on the first pass: "The houses, taverns, shops, etc shouldn't just be neatly around the edges of the inside
of the mountain. It should feel more dense and full of trees and walking paths and lanterns and docks and
multi-tiered", laid out like Shipwreck Cove or Booty Bay, with the mood of Tortuga.

So: a cove town stacked up both walls in uneven tiers, houses on stilts over the houses below, boardwalks,
ladders and stairs, rope bridges across the cove, trees and vines on every ledge the light reaches, a wrecked
hull turned into a tavern, piers and moored ships, and lanterns everywhere. Same palette, dithering and
lighting as gen_hollow.py (360x200, scaled x4).

Run: python3 gen_hollow_cove.py <out folder>   writes hollow_inside_cove.png (and _1x)"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from gen_hollow import W, H, C, mix, vgrad, vignette, finish, XX, YY, OUT

r = random.Random(12)
rng = np.random.default_rng(5)
HOLE_X = 150


def roof_y(x):
    u = (x - HOLE_X) / 180
    return 26 + 30 * u * u


def left_edge(y):          # the left town's outer edge, widening toward the water
    return 30 + (y - 40) * 1.12


def right_edge(y):         # the right town's inner edge
    return 336 - (y - 40) * 0.62


def main():
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    emit = Image.new("RGBA", (W, H), (0, 0, 0, 0)); e = ImageDraw.Draw(emit)
    lamps = []

    # the back wall
    vgrad(img, 0, 156, "#1a1410", "#2e2119")
    arr = np.asarray(img).astype(float)
    tex = gaussian_filter(rng.random((H, W)), 1.3); tex = (tex - tex.mean()) / tex.std()
    strata = np.sin(YY / 2.6 + 2.2 * np.sin(XX / 15.0)) * 0.06
    arr *= (0.92 + 0.08 * tex + strata)[..., None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)

    # the sea gate low on the back wall: daylight from outside
    gx = 262
    gate = [(gx - 18, 156), (gx - 17, 146), (gx - 14, 137), (gx - 10, 131), (gx - 5, 127), (gx, 126), (gx + 5, 128),
            (gx + 10, 132), (gx + 14, 138), (gx + 17, 147), (gx + 18, 156)]
    e.polygon(gate, fill=C("#a9bcc4") + (255,))
    e.polygon([(x, max(y, 145)) for x, y in gate], fill=C("#6f8794") + (255,))
    d.line(gate[1:-1], fill=C("#55534e"), width=2)
    lamps.append((gx, 146, 44, 0.45))

    def tree(x, y, size, d_=None):
        d_ = d_ or d
        d_.line([(x, y), (x, y - size)], fill=C("#4a3424"), width=2 if size >= 6 else 1)
        for _ in range(size + 3):
            cx = x + r.randint(-size, size) * 0.7; cy = y - size - r.randint(-size // 2, size // 2) * 0.8
            rr = r.randint(2, max(2, size // 2 + 1))
            d_.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=C(r.choice(["#25332b", "#314237", "#3e5530", "#3e5530", "#5a7344"])))
        for _ in range(size + 2):
            cx = x + r.randint(-size, size) * 0.5; cy = y - size - size * 0.5 + r.randint(-1, 2)
            d_.point((cx, cy), fill=C(r.choice(["#5a7344", "#56685a"])))

    def lantern(x, y, s=0.32, rad=15):
        d.line([(x, y - 2), (x, y - 1)], fill=C("#1a1410"))
        e.point((x, y), fill=C("#f4dca0") + (255,)); e.point((x, y + 1), fill=C("#c99a55") + (255,))
        lamps.append((x, y + 1, rad, s))

    def house(x, yb, w, h, kind=None):
        kind = kind or r.choices(["gable", "flat", "hull", "tower"], [5, 3, 2, 1])[0]
        body = C(r.choice(["#4a3424", "#3b2a1e", "#5b402b", "#55534e", "#3a3a38", "#6e4e33"]))
        top = yb - h
        if kind == "tower":
            h += 6; top = yb - h; w = min(w, 9)
        d.rectangle((x, top, x + w, yb), fill=body)
        d.line([(x, top), (x, yb)], fill=mix(body, C("#0f0c0a"), 0.4))
        if kind == "gable" or kind == "tower":
            rc = C(r.choice(["#4a1c1a", "#6e2a24", "#2e2119", "#314237", "#5b402b", "#93392d"]))
            peak = top - max(3, w // 3)
            d.polygon([(x - 1, top + 1), (x + w / 2, peak), (x + w + 1, top + 1)], fill=rc)
            d.line([(x - 1, top + 1), (x + w / 2, peak)], fill=mix(rc, C("#e3bf7a"), 0.25))
        elif kind == "hull":                    # an upturned boat for a roof
            hc = C(r.choice(["#3b2a1e", "#5b402b", "#4a3424"]))
            d.chord((x - 2, top - 5, x + w + 2, top + 4), 180, 360, fill=hc)
            for k in range(x, x + w, 3):
                d.point((k, top - 1), fill=C("#241a14"))
        else:
            d.line([(x - 1, top), (x + w + 1, top)], fill=C("#77736a"))
            if r.random() < 0.4:                 # a little roof garden
                for k in range(x + 1, x + w, 3):
                    d.point((k, top - 1), fill=C(r.choice(["#3e5530", "#314237"])))
        # windows, mostly lit
        for wy in range(top + 2, yb - 3, 5):
            for wx in range(x + 2, x + w - 2, 4):
                if r.random() < 0.5:
                    continue
                if r.random() < 0.6:
                    e.rectangle((wx, wy, wx + 1, wy + 1), fill=C("#c99a55") + (255,))
                    lamps.append((wx + 1, wy + 1, 10, 0.15))
                else:
                    d.rectangle((wx, wy, wx + 1, wy + 1), fill=C("#0f0c0a"))
        if w >= 7 and r.random() < 0.7:          # a door onto the walkway
            dx = x + r.randint(1, w - 4)
            d.rectangle((dx, yb - 4, dx + 2, yb), fill=C("#0f0c0a"))
        if r.random() < 0.35:                     # a chimney with smoke
            cx = x + r.randint(1, max(1, w - 2))
            d.rectangle((cx, top - 4, cx + 1, top), fill=C("#3a3a38"))
            for k in range(r.randint(4, 9)):
                d.point((cx + int(math.sin(k * 0.8) * 1.5) + k // 3, top - 6 - k * 2), fill=C("#55534e" if k < 4 else "#3a3a38"))
        bw0, bw1 = x - r.randint(1, 3), x + w + r.randint(1, 4)     # its own bit of boardwalk
        d.line([(bw0, yb + 1), (bw1, yb + 1)], fill=C("#a07a4c")); d.line([(bw0, yb + 2), (bw1, yb + 2)], fill=C("#3b2a1e"))
        for px in range(bw0 + 1, bw1, 4):
            d.line([(px, yb + 3), (px, yb + 5)], fill=C("#241a14"))
        if r.random() < 0.25:
            px = r.randint(bw0 + 1, bw1 - 1)
            d.rectangle((px, yb - 3, px, yb), fill=C(r.choice(["#6e2a24", "#314237", "#2b3a44", "#85613f", "#93392d"]))); d.point((px, yb - 4), fill=C("#e0bc98"))
        if r.random() < 0.3:                      # a hanging sign
            sx = x + w; sy = top + 3
            d.line([(sx, sy), (sx + 3, sy)], fill=C("#241a14"))
            d.rectangle((sx + 1, sy + 1, sx + 4, sy + 4), fill=C(r.choice(["#85613f", "#6e2a24", "#314237"])))
        return top

    # tiers, top first, so the nearer, lower tiers overlap the ones above
    tiers = list(range(52, 151, 11))
    walk_levels = []
    for ty in tiers:
        ranges = [(4, int(left_edge(ty)))]
        if ty < 132:
            ranges.append((int(right_edge(ty)), 356))
        else:
            ranges.append((gx + 34, 356))
        if 72 <= ty <= 112:
            ranges.append((int(left_edge(ty)) + 4, int(right_edge(ty)) - 4))   # the town over the sea gate
        elif 118 <= ty <= 129:
            ranges.append((int(left_edge(ty)) + 4, gx - 46))                    # and down toward the water
        if ty >= 118:
            ranges.append((gx - 42, gx - 21)); ranges.append((gx + 21, gx + 30))   # around the sea gate
        for (x0, x1) in ranges:
            if x1 - x0 < 6:
                continue
            x = x0 + r.randint(-3, 3)
            while x < x1 - 5:
                if r.random() < 0.22 + 0.12 * (ty < 90) + 0.25 * (abs(x - HOLE_X - 15) < 40):
                    tree(x + 5, ty, r.randint(5, 9)); x += r.randint(9, 14); continue
                w = r.randint(7, 15); h = r.randint(8, 13)
                yb = ty + r.choice([0, 0, 0, -2, 1])
                if r.random() < 0.3:              # on stilts over the houses below
                    for px in (x + 1, x + w - 1):
                        d.line([(px, yb), (px, yb + r.randint(5, 9))], fill=C("#2e2119"))
                    d.line([(x + 1, yb + 3), (x + w - 1, yb + 6)], fill=C("#2e2119"))
                house(x, yb, w, h)
                if r.random() < 0.3:
                    lantern(x + w + 1, yb - h + 2)
                x += w + r.randint(0, 3)
            walk_levels.append((x0, x1, ty))
    # zigzag stairs linking the tiers, a lantern post at each landing
    for (sx, ty, dirn) in ((24, 140, 1), (70, 118, 1), (40, 96, -1), (96, 85, 1), (300, 140, -1), (330, 118, -1), (310, 85, 1), (200, 107, 1), (120, 74, -1)):
        x, y = sx, ty
        for leg in range(2):
            for k in range(5):
                d.line([(x, y), (x + dirn * 2, y)], fill=C("#a07a4c")); d.point((x, y + 1), fill=C("#3b2a1e"))
                x += dirn * 2; y -= 2
            d.line([(x, y - 6), (x, y)], fill=C("#241a14")); lantern(x, y - 7, 0.3, 14)
            dirn = -dirn
    # ladders
    for _ in range(10):
        ty = r.choice(tiers[1:]); x = r.randint(8, int(left_edge(ty)) - 4) if r.random() < 0.5 else r.randint(int(right_edge(ty)) + 4, 352)
        d.line([(x, ty - 11), (x, ty)], fill=C("#6e4e33")); d.line([(x + 2, ty - 11), (x + 2, ty)], fill=C("#6e4e33"))
        for k in range(ty - 10, ty, 2):
            d.point((x + 1, k), fill=C("#a07a4c"))

    # the wreck: a hull on its side in the water at the right, a tavern now, with houses built on it
    cx, cy, ang = 318, 150, math.radians(-14)
    def rot(px, py):
        dx, dy = px - cx, py - cy
        return (cx + dx * math.cos(ang) - dy * math.sin(ang), cy + dx * math.sin(ang) + dy * math.cos(ang))
    hull = [rot(x, y) for x, y in ((280, 168), (276, 156), (280, 144), (292, 136), (310, 133), (332, 135), (350, 142), (362, 154), (366, 168))]
    d.polygon(hull, fill=C("#4a3424"))
    for k in range(4):
        d.line([rot(282 + k * 2, 164 - k * 7), rot(362 - k * 3, 164 - k * 7)], fill=C("#3b2a1e"))
    d.line(hull, fill=C("#85613f"))
    for wx in range(288, 356, 6):
        for wy in (159, 150):
            if r.random() < 0.85:
                qx, qy = rot(wx, wy)
                e.rectangle((qx, qy, qx + 2, qy + 2), fill=C("#f4dca0") + (255,)); lamps.append((qx + 1, qy + 1, 14, 0.3))
    for (hx_, w_, h_) in ((296, 10, 9), (312, 12, 11), (330, 9, 8)):     # houses on the wreck's side
        tx, ty_ = rot(hx_, 134)
        house(int(tx), int(ty_) + 1, w_, h_)
    d.line([rot(340, 136), rot(352, 104)], fill=C("#2e2119"), width=2)   # the broken mast
    sxy = rot(292, 128)
    d.rectangle((sxy[0], sxy[1] - 6, sxy[0] + 10, sxy[1]), fill=C("#85613f"))
    d.rectangle((sxy[0] + 3, sxy[1] - 4, sxy[0] + 5, sxy[1] - 1), fill=C("#e8dfc8")); d.point((sxy[0] + 6, sxy[1] - 3), fill=C("#e8dfc8"))
    lantern(278, 150, 0.45, 22)

    # rope bridges across the cove, with lanterns
    for (x0, y0, x1, y1, sag) in ((int(left_edge(63)) - 2, 63, int(right_edge(63)) + 2, 63, 9),
                                  (int(left_edge(52)) - 2, 52, int(right_edge(52)) + 2, 52, 7),
                                  (int(left_edge(118)) - 4, 118, 152, 119, 5),
                                  (226, 118, int(right_edge(118)) + 2, 118, 6)):
        prev = None
        for i in range(61):
            t = i / 60; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            if prev:
                d.line([prev, (x, y)], fill=C("#85613f"))
                d.line([(prev[0], prev[1] - 3), (x, y - 3)], fill=C("#5b402b"))
            if i % 3 == 0:
                d.line([(x, y - 3), (x, y)], fill=C("#5b402b"))
            if i % 10 == 5:
                lantern(int(x), int(y) + 2, 0.3, 14)
            prev = (x, y)
        for i in (12, 37):
            t = i / 60; px = x0 + (x1 - x0) * t; py = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            d.rectangle((px, py - 3, px, py), fill=C(r.choice(["#6e2a24", "#2b3a44"]))); d.point((px, py - 4), fill=C("#e0bc98"))

    # strings of lanterns between the tiers
    for _ in range(14):
        side = r.random() < 0.5; ty = r.choice(tiers[:-1])
        if side:
            x0 = r.randint(6, int(left_edge(ty)) - 10); x1 = x0 + r.randint(14, 30)
        else:
            x1 = r.randint(int(right_edge(ty)) + 10, 354); x0 = x1 - r.randint(14, 30)
        y0 = ty - r.randint(8, 12); y1 = y0 + r.randint(-3, 3); sag = r.randint(3, 6)
        prev = None
        for i in range(21):
            t = i / 20; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            if prev: d.line([prev, (x, y)], fill=C("#241a14"))
            prev = (x, y)
            if i % 4 == 2:
                e.point((int(x), int(y) + 1), fill=C(r.choice(["#f4dca0", "#e3bf7a", "#c99a55"])) + (255,))
                lamps.append((x, y + 1, 10, 0.18))

    # the harbour water
    vgrad(img, 156, H, "#1f3a3e", "#15262a")
    for _ in range(240):
        y = r.randint(158, H - 1); x = r.randint(0, W); L = r.randint(2, 7)
        d.line([(x, y), (x + L, y)], fill=C("#2d5250") if r.random() < 0.7 else C("#15262a"))
    e.rectangle((gx - 17, 156, gx + 17, 160), fill=C("#6f8794") + (255,))
    # the waterline quays and piers on stilts
    for (x0, x1, y) in ((0, int(left_edge(156)) + 4, 156), (int(right_edge(150)) + 30, W, 156), (150, gx - 20, 156), (gx + 20, gx + 34, 156)):
        d.rectangle((x0, y - 2, x1, y), fill=C("#3b2a1e")); d.line([(x0, y - 2), (x1, y - 2)], fill=C("#85613f"))
        for px in range(x0 + 2, x1, 5):
            d.line([(px, y + 1), (px, y + 5)], fill=C("#241a14"))
    for (x0, w_, h_) in ((96, 11, 10), (110, 9, 8), (122, 12, 11), (138, 9, 9)):   # houses on stilts over the water
        for px in (x0 + 1, x0 + w_ // 2, x0 + w_ - 1):
            d.line([(px, 160), (px, 174)], fill=C("#241a14"))
        d.line([(x0 - 1, 172), (x0 + w_ + 1, 172)], fill=C("#2e2119"))
        house(x0, 160, w_, h_)
    for (x0, x1, y) in ((60, 160, 161), (232, 286, 168)):          # piers reaching into the cove
        d.line([(x0, y), (x1, y)], fill=C("#85613f")); d.line([(x0, y + 1), (x1, y + 1)], fill=C("#3b2a1e"))
        for px in range(x0 + 1, x1, 4):
            d.line([(px, y + 2), (px, y + 7)], fill=C("#241a14"))
        lantern(x1 - 1, y - 4, 0.4, 18)
        for _ in range(3):
            px = r.randint(x0 + 3, x1 - 3)
            d.rectangle((px, y - 3, px, y), fill=C(r.choice(["#6e2a24", "#314237", "#85613f"]))); d.point((px, y - 4), fill=C("#e0bc98"))

    # the big ship moored at the right pier, sails furled
    sx0, sx1, sy = 170, 238, 186
    d.polygon([(sx0, sy - 9), (sx1 - 6, sy - 9), (sx1 + 2, sy - 18), (sx1 + 4, sy - 18), (sx1, sy + 3), (sx0 + 7, sy + 3)], fill=C("#4a3424"))
    d.line([(sx0 + 2, sy - 8), (sx1 - 7, sy - 8)], fill=C("#a07a4c"))
    d.line([(sx0 + 4, sy - 2), (sx1 - 3, sy - 2)], fill=C("#241a14"))
    for k in range(sx0 + 10, sx1 - 8, 7):
        e.point((k, sy - 4), fill=C("#e3bf7a") + (255,))
    d.line([(sx0 - 12, sy - 15), (sx0 + 2, sy - 9)], fill=C("#3b2a1e"))
    for mx, mt in ((192, 112), (218, 100)):
        d.line([(mx, sy - 9), (mx, mt)], fill=C("#5b402b"), width=2)
        d.line([(mx + 1, sy - 9), (mx + 1, mt)], fill=C("#85613f"))
        for yy, half in ((mt + 8, 10), (mt + 22, 13), (mt + 38, 15)):
            if yy < sy - 12:
                d.line([(mx - half, yy), (mx + half, yy)], fill=C("#5b402b"))
                for k in range(mx - half + 2, mx + half - 1, 3):
                    d.line([(k, yy + 1), (k + 1, yy + 1)], fill=C("#9e988b"))
                    d.point((k, yy + 2), fill=C("#77736a"))
        d.line([(mx, mt), (sx0 - 10, sy - 14)], fill=C("#3b2a1e")); d.line([(mx, mt), (sx1, sy - 17)], fill=C("#3b2a1e"))
    lantern(sx1 + 1, sy - 21, 0.55, 28); lantern(sx0 + 12, sy - 12, 0.4, 22)
    # rowing boats
    for (bx, by) in ((140, 180), (246, 178), (96, 190)):
        d.polygon([(bx, by), (bx + 16, by), (bx + 14, by + 3), (bx + 2, by + 3)], fill=C("#3b2a1e"))
        d.line([(bx + 1, by), (bx + 15, by)], fill=C("#6e4e33")); d.point((bx + 8, by - 2), fill=C("#e0bc98"))
        d.rectangle((bx + 7, by - 1, bx + 9, by), fill=C("#2b3a44"))

    # the tavern on the lower-left quay: the loudest, warmest place in the cove
    tx0, tyb, tw, th = 8, 188, 50, 22
    d.rectangle((tx0, tyb - th, tx0 + tw, tyb), fill=C("#4a3424"))
    d.polygon([(tx0 - 3, tyb - th + 1), (tx0 + tw / 2, tyb - th - 13), (tx0 + tw + 3, tyb - th + 1)], fill=C("#6e2a24"))
    d.line([(tx0 - 3, tyb - th + 1), (tx0 + tw / 2, tyb - th - 13)], fill=C("#93392d"))
    for wx in range(tx0 + 4, tx0 + tw - 4, 7):
        for wy in (tyb - th + 4, tyb - th + 11):
            e.rectangle((wx, wy, wx + 3, wy + 3), fill=C("#f4dca0") + (255,))
    e.rectangle((tx0 + 21, tyb - 7, tx0 + 27, tyb), fill=C("#f4dca0") + (255,))      # the open door
    lamps += [(tx0 + 24, tyb - 6, 46, 0.95), (tx0 + 24, tyb - 16, 34, 0.6)]
    d.line([(tx0 + tw, tyb - th + 3), (tx0 + tw + 6, tyb - th + 3)], fill=C("#241a14"))
    d.rectangle((tx0 + tw + 1, tyb - th + 4, tx0 + tw + 8, tyb - th + 11), fill=C("#85613f"))
    d.rectangle((tx0 + tw + 3, tyb - th + 6, tx0 + tw + 5, tyb - th + 9), fill=C("#e8dfc8")); d.point((tx0 + tw + 6, tyb - th + 7), fill=C("#e8dfc8"))
    prev = None
    for i in range(21):                                           # a string of lanterns over the door
        t = i / 20; x = tx0 + 2 + (tw + 20) * t; y = tyb - th - 1 + 6 * 4 * t * (1 - t) + 6 * t
        if prev: d.line([prev, (x, y)], fill=C("#241a14"))
        prev = (x, y)
        if i % 3 == 1:
            e.point((int(x), int(y) + 1), fill=C(r.choice(["#f4dca0", "#e3bf7a"])) + (255,)); lamps.append((x, y + 1, 12, 0.25))
    # foreground docks with crates, barrels, nets, posts with lanterns
    d.polygon([(0, 188), (78, 188), (84, 200), (0, 200)], fill=C("#3b2a1e")); d.line([(0, 188), (78, 188)], fill=C("#85613f"))
    d.polygon([(304, 190), (360, 190), (360, 200), (298, 200)], fill=C("#3b2a1e")); d.line([(304, 190), (360, 190)], fill=C("#85613f"))
    for (x, y, w_, c) in ((64, 182, 7, "#5b402b"), (316, 183, 8, "#6e4e33"), (328, 185, 5, "#85613f")):
        d.rectangle((x, y, x + w_, 188 if x < 200 else 190), fill=C(c)); d.line([(x, y), (x + w_, y)], fill=C("#a07a4c"))
    for (lx, ly) in ((72, 176), (344, 178)):
        d.line([(lx, ly + 1), (lx, ly + 12)], fill=C("#241a14"))
        e.rectangle((lx - 1, ly - 1, lx + 1, ly + 1), fill=C("#f4dca0") + (255,))
        lamps.append((lx, ly, 42, 0.8))
    for (x, c) in ((4, "#6e2a24"), (62, "#2b3a44"), (66, "#93392d"), (76, "#314237"), (80, "#85613f"), (338, "#3f5345")):
        yb = 188 if x < 200 else 190
        d.rectangle((x, yb - 7, x + 2, yb - 1), fill=C(c)); d.point((x + 1, yb - 8), fill=C("#e0bc98")); d.point((x, yb - 8), fill=C("#c9a07c"))

    # the near rock: the vault, with the hole, and the walls closing in at the edges
    near = Image.new("L", (W, H)); nd = ImageDraw.Draw(near)
    roofp = [(0, 0), (W, 0)] + [(x, int(roof_y(x) + r.randint(-2, 2))) for x in range(W, -1, -3)]
    nd.polygon(roofp, fill=255)
    for _ in range(40):
        x = r.randint(4, W - 4); y = int(roof_y(x))
        if abs(x - HOLE_X) < 42: continue
        L = r.randint(3, 12); w_ = r.randint(1, 2)
        nd.polygon([(x - w_, y - 1), (x + w_, y - 1), (x, y + L)], fill=255)
    nd.polygon([(0, 0), (12, 46), (6, 92), (14, 130), (0, 160)], fill=255)
    nd.polygon([(W, 0), (W - 10, 52), (W - 4, 96), (W - 12, 126), (W, 150)], fill=255)
    hole = Image.new("L", (W, H)); ImageDraw.Draw(hole).ellipse((HOLE_X - 30, -4, HOLE_X + 30, 20), fill=255)
    nm = (np.asarray(near) > 0) & ~(np.asarray(hole) > 0)
    arr = np.asarray(img).astype(float)
    rt = gaussian_filter(rng.random((H, W)), 1.4); rt = (rt - rt.mean()) / rt.std()
    arr[nm] = np.array(C("#2e2119"), float) * np.clip(0.85 + 0.12 * rt[nm] + 0.1 * np.sin(YY[nm] / 3.0), 0.5, 1.3)[:, None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    e.ellipse((HOLE_X - 30, -4, HOLE_X + 30, 20), fill=C("#e8dfc8") + (255,))
    e.ellipse((HOLE_X - 18, -4, HOLE_X + 18, 12), fill=C("#f4dca0") + (255,))
    for _ in range(80):                                      # the canopy over the rim
        ang = r.uniform(0, math.pi); x = int(HOLE_X + math.cos(ang) * r.uniform(26, 36)); y = int(8 + math.sin(ang) * r.uniform(8, 14) - r.randint(0, 6))
        rr = r.randint(1, 3)
        e.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(C("#1c2620") if r.random() < .6 else C("#25332b")) + (255,))
    for _ in range(70):                                      # vines down from the hole and the vault
        x = r.randint(8, W - 8)
        near_hole = abs(x - HOLE_X) < 34
        if not near_hole and r.random() < 0.55: continue
        y0 = (14 + int(6 * math.sin((x - HOLE_X + 30) / 60 * math.pi))) if near_hole else int(roof_y(x)) - 1
        L = r.randint(10, 70) if near_hole else r.randint(4, 26)
        sway = r.uniform(-0.12, 0.12)
        for k in range(L):
            col = C("#1c2620") if k % 5 else C("#314237")
            (e if near_hole else d).point((int(x + sway * k + math.sin(k / 6) * 0.8), y0 + k), fill=col + ((255,) if near_hole else ()))
    for (x, y) in ((136, 74), (172, 85), (150, 107), (234, 142), (290, 142), (16, 63), (330, 63)):   # trees in the light and on the high ledges
        tree(x, y, r.randint(6, 9))

    # light: low ambient, warm lamps everywhere, the cool shaft from the hole
    arr = np.asarray(img).astype(float)
    warm = np.zeros((H, W))
    for (lx, ly, rad, s) in lamps:
        dd = np.hypot(XX - lx, (YY - ly) * 1.15) / rad
        warm += np.clip(1 - dd, 0, 1) ** 1.6 * s
    warm = np.clip(warm, 0, 1.6)
    shaft = Image.new("L", (W, H)); ImageDraw.Draw(shaft).polygon([(HOLE_X - 26, 10), (HOLE_X + 26, 10), (HOLE_X + 104, 184), (HOLE_X - 24, 184)], fill=255)
    sh = gaussian_filter(np.asarray(shaft).astype(float) / 255, 5) * np.clip(1 - (YY - 6) / 280, 0.35, 1)
    pool = np.exp(-(((XX - HOLE_X - 42) / 52) ** 2 + ((YY - 180) / 8) ** 2))
    glow = np.exp(-(((XX - HOLE_X) / 80) ** 2 + ((YY - 18) / 40) ** 2)) * 0.4
    cool = np.clip(sh * 0.9 + pool * 0.8 + glow, 0, 2)
    lit = arr * 0.58 + arr * warm[..., None] * np.array([1.35, 1.0, 0.62])
    lit = lit + arr * cool[..., None] * np.array([0.9, 0.98, 1.05]) + cool[..., None] * np.array([34, 38, 36])
    lit = vignette(lit, 0.2, 0.12)
    em = np.asarray(emit).astype(float); ea = em[..., 3] > 0
    lit[ea] = em[ea][:, :3]
    out = Image.fromarray(np.clip(lit, 0, 255).astype(np.uint8)); od = ImageDraw.Draw(out)
    ys, xs = np.nonzero(ea & (YY < 190) & (YY > 100) & (em[..., 0] > 200))   # lantern light on the water
    for i in r.sample(range(len(xs)), min(18, len(xs))):
        x = xs[i]; c = mix(C("#c99a55"), C("#1f3a3e"), 0.3)
        y0 = 160 + r.randint(0, 8)
        for k, y in enumerate(range(y0, y0 + r.randint(8, 18), 3)):
            p = lit[min(H - 1, y), min(W - 1, x)]
            xx = x + (k % 2)
            if r.random() < 0.8 and p[2] > p[0]: od.line([(xx, y), (xx + r.randint(1, 2), y)], fill=c)
    for _ in range(80):                                      # motes in the shaft
        y = r.randint(16, 170); half = 26 + (y - 10) * 0.2; x = int(HOLE_X + (y - 10) * 0.23 + r.uniform(-half, half) * 0.8)
        if not nm[y, x] and r.random() < 0.6: od.point((x, y), fill=C("#e8dfc8"))
    finish(np.asarray(out).astype(float), "hollow_inside_cove", 24)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    main()
    print("wrote", OUT / "hollow_inside_cove.png")
