# Pixel art for the Branch B table's 24 test cards (Dec 1 check-in), in the framework set's look.
# `python3 table_art.py` writes branch-b/img/pixel/table/NN-front.png and NN-back.png (NN = the card's number on the
# table, 01-24) and a contact sheet to review them. Cards whose names are in the 100-card pool reuse that pool card's
# scene; the nine names the pool doesn't have get scenes of their own below. Backs are the same place when the table
# card's own force is used. Placeholder art, like the framework set.
import json, re, sys, os
HERE = __file__.rsplit('/', 1)[0]; sys.path.insert(0, HERE); ROOT = HERE.rsplit('/', 3)[0]
import engine, specs, art_pixel
from PIL import Image
def save_grid(p, path):  # as in build.py
    h, w = len(p), len(p[0]); im = Image.new('RGB', (w, h))
    im.putdata([tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for row in p for c in row]); im.save(path, optimize=True)
from specs import F
OUT = ROOT + '/branch-b/img/pixel/table'

# The table's cards, read from the rules engine so the two never drift apart: [name, front pips, force, back pips, ...]
SRC = open(ROOT + '/branch-b/js/rules-b.js').read()
BLOCK = SRC[SRC.index('export const CARDS = ['):SRC.index('].map(')]
CARDS = [(m[0], re.findall(r'"(\w+)"', m[1]), m[2]) for m in re.findall(r'\["([^"]+)", \[([^\]]*)\], "([^"]*)"', BLOCK)]

# Scenes for the table's names that the pool doesn't have.
OWN = {
 'Lake': dict(sky='day', far='mountains', farcol='#4E6278', ground='grass', gtop=0.6, water=[F('lake', pal='blue', rx=19, ry=5)], feats2=[F('trees', n=4, size=4, y0=29)], extras=[F('clouds', n=2), F('birds', n=2)]),
 'Hills': dict(sky='day', feats=[F('hill', cx=10, w=16, h=8), F('hill', cx=36, w=20, h=11), F('hill', cx=22, w=18, h=6)], ground='grass', gtop=0.74, extras=[F('clouds', n=3), F('sun', x=40, y=6, r=3)]),
 'Forest': dict(sky='day', ground='moss', gtop=0.64, feats2=[F('trees', n=12, size=6, y0=34), F('trees', n=9, size=5, y0=42)], extras=[F('birds', n=2), F('clouds', n=2)]),
 'Fault Line': dict(sky='dusk', far='ridges', farcol='#2A2632', ground='rock', gtop=0.58, extras=[F('rift'), F('boulders', n=3)]),
 'Ash Plain': dict(sky='overcast', far='hills', farcol='#3A3638', ground='ash', gtop=0.6, feats2=[F('trees', n=5, pal='black', size=4, y0=33)], extras=[F('smoke', x=36, y=26, n=6), F('embers', n=5)]),
 'Hot Springs': dict(sky='dawn', far='mountains', farcol='#4A5468', ground='moss', gtop=0.6, water=[F('lake', pal='hot', rx=8, cx=12, cy=36), F('lake', pal='hot', rx=9, cx=32, cy=40), F('lake', pal='hot', rx=5, cx=38, cy=31)], extras=[F('steam', xs=[12, 32, 38], y=34)]),
 'Caldera': dict(sky='dusk', feats=[F('cone', h=11, crater=30, pal='dark', lake='#C2542E')], ground='ash', gtop=0.78, extras=[F('smoke', x=18, y=17, n=5), F('embers', n=10)]),
 'Cliffs': dict(sky='day', hz=0.52, water_far=[F('sea')], feats=[F('cliff', side='left', top=10), F('cliff', side='right', top=20)], extras=[F('birds', n=4), F('clouds', n=2)]),
 'Dunes': dict(sky='dusk', hz=0.5, feats=[F('dunes', n=5)], extras=[F('stars', n=14), F('moon', x=10, y=6)]),
}
# Table forces whose weather the pool's list doesn't name, read as the closest one it does.
LIKE = {'Seedwind': 'Gust', 'Wandering Dunes': 'Sandstorm', 'Mirage': 'Heat Shimmer'}
def e_rift(g, rnd, hz):  # one clear split across the ground, glowing in places (Fault Line)
    y = hz + 6
    for x in range(48):
        y = max(hz + 3, min(g.h - 3, y + rnd.choice((-1, 0, 0, 1))))
        for dy in (0, 1): g.set(x, y + dy, '#0E0A08')
        if rnd.random() < 0.25: g.set(x, y + 1, '#D0663F')
        g.set(x, y - 1, '#6A6A6E')
engine.EXTRAS['rift'] = e_rift
def dominant(pips):
    import collections
    c = collections.Counter(p for p in pips if p != 'any')
    return c.most_common(1)[0][0] if c else None

def main():
    os.makedirs(OUT, exist_ok=True)
    assert len(CARDS) == 24, len(CARDS)
    made = {}
    for i, (n, pips, force) in enumerate(CARDS):
        no = i + 1; f, b = OUT + '/%02d-front.png' % no, OUT + '/%02d-back.png' % no
        if n == 'Volcano':  # the hand-made pair from the card-style canvas
            save_grid(art_pixel.volcano_front().p, f); save_grid(art_pixel.volcano_back().p, b); made[n] = 'hand-made'; continue
        sp = OWN.get(n) or specs.L[n]
        engine.render(sp, 46, 500 + no).png(f)
        bs, kind = specs.back_spec(sp, LIKE.get(force, force), dominant(pips))
        engine.render(bs, 31, 1500 + no).png(b)
        made[n] = ('own scene' if n in OWN else 'pool scene') + ', back: ' + kind
    json.dump(made, open(OUT + '/scenes.json', 'w'), indent=0)
    if '--sheet' in sys.argv: sheet(sys.argv[sys.argv.index('--sheet') + 1])
    print('ok', len(made))

def sheet(path):  # a contact sheet: front over back, six cards a row, scaled up 4x
    from PIL import Image
    W, S = 48 * 4, 4; rows = 4
    im = Image.new('RGB', (6 * (W + 12) + 12, rows * ((46 + 31) * S + 24) + 12), '#1A1D1B')
    for i in range(24):
        x, y = 12 + (i % 6) * (W + 12), 12 + (i // 6) * ((46 + 31) * S + 24)
        fr = Image.open(OUT + '/%02d-front.png' % (i + 1)).resize((W, 46 * S), Image.NEAREST)
        bk = Image.open(OUT + '/%02d-back.png' % (i + 1)).resize((W, 31 * S), Image.NEAREST)
        im.paste(fr, (x, y)); im.paste(bk, (x, y + 46 * S + 4))
    im.save(path)

if __name__ == '__main__': main()
