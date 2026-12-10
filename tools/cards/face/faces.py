# Rumor card face experiments, crisp edition (Cam, Dec 10): only the art is pixelated; names in Cinzel like the back;
# affinity discs on the art's foot (G2). Five ways for the art to meet the text box, from framed to full art.
# python3 faces.py OUTDIR   -> OUTDIR/faces.html and OUTDIR/faces-sheet.png (screenshot at 2x)
import sys, json, pathlib, html
ROOT = pathlib.Path(__file__).resolve().parents[3]
PIX = ROOT / "tools" / "cards" / "pixel"
sys.path.insert(0, str(PIX))
from common import GLYPH

ORDER = ["water", "earth", "fire", "air"]
RAR = {"C": "#85837D", "B": "#86A08C", "A": "#A88FB0", "S": "#C99C62"}
SAMPLE = ["Glacier", "Volcano", "Caldera Lake", "Ocean", "Origin"]
TEXT = "Rules text goes here, eight words or fewer."

def disc(el, size=50):
    d, c = GLYPH[el]; sc = 0.78
    t = "translate(%.2f %.2f) scale(%.3f)" % (16 - 12 * sc, 16.4 - 12 * sc, sc)
    return ('<svg class="disc" width="%d" height="%d" viewBox="0 0 32 32" role="img" aria-label="%s">'
            '<circle cx="16" cy="16" r="15.4" fill="rgba(10,11,10,0.84)"/>'
            '<circle cx="16" cy="16" r="14.6" fill="none" stroke="#E6E1D3" stroke-width="1.1"/>'
            '<g transform="%s" fill="none" stroke="%s" stroke-width="2.1" stroke-linejoin="miter" stroke-miterlimit="10" stroke-linecap="butt"><path d="%s"/></g></svg>'
            % (size, size, el, t, c, d))

def pips(card):
    return "".join(disc(p) for p in sorted(card["front"]["pips"], key=ORDER.index))

def art_src(card):
    return "../../../img/landscapes/%03d-%s_1x.png" % (card["no"], card["name"].lower().replace(" ", "-"))

def face(card, style):
    r = RAR[card["rarity"]]; nm = html.escape(card["name"])
    return ('<div class="card %s" style="--rc:%s"><div class="art"><img src="%s" alt="%s"></div>'
            '<div class="nm">%s</div><div class="pips">%s</div><div class="tb"><span>%s</span></div><div class="ring"></div></div>'
            % (style, r, art_src(card), nm, nm, pips(card), TEXT))

STYLES = [("framed", "1  Framed, for comparison: today's frame"),
          ("extended", "2  Extended, for comparison: art edge to edge, box below"),
          ("inset", "3  Full art, solid box: the art runs round the text box"),
          ("glass", "4  Full art, see-through box: the art shows behind the text"),
          ("fade", "5  Full art, fade: the art fades to dark behind the text")]

CSS = """
@font-face { font-family: Cinzel; src: url('../pixel/fonts/cinzel-400.woff'); }
* { box-sizing: border-box; }
body { margin: 0; background: #1A1D1B; color: #E8E2CF; font-family: 'DejaVu Sans', sans-serif; }
.row { display: flex; align-items: center; gap: 18px; padding: 18px 24px; }
.lab { width: 250px; font-size: 18px; line-height: 1.35; color: #D8D2BE; }
.card { position: relative; width: 320px; height: 448px; border-radius: 15px; background: #0B0B0B; overflow: hidden; flex: none; }
.ring { position: absolute; inset: 6px; border-radius: 10px; border: 1.5px solid var(--rc); pointer-events: none; }
.art { position: absolute; overflow: hidden; }
.art img { position: absolute; image-rendering: pixelated; }
.nm { position: absolute; left: 0; right: 0; top: 14px; height: 34px; display: flex; align-items: center; justify-content: center;
      font-family: Cinzel, serif; font-size: 22px; letter-spacing: 0.06em; color: #EDE3CC; }
.pips { position: absolute; left: 0; right: 0; display: flex; justify-content: center; gap: 7px; }
.disc { display: block; }
.tb { position: absolute; left: 22px; right: 22px; display: flex; align-items: center; justify-content: center; text-align: center;
      font-family: 'DejaVu Serif', serif; font-size: 15px; line-height: 1.3; color: #CFC8B4; padding: 0 14px; }
/* 1 framed */
.framed { background: #1E221F; }
.framed::before { content: ''; position: absolute; inset: 0; border: 8px solid #0B0B0B; border-radius: 15px; }
.framed .art { left: 16px; top: 52px; width: 288px; height: 276px; border-radius: 4px; }
.framed .art img { width: 288px; height: 276px; left: 0; top: 0; }
.framed .pips { top: 270px; }
.framed .tb { top: 340px; height: 86px; background: #262B27; border-radius: 4px; }
/* 2 extended */
.extended { background: #1E221F; }
.extended .art { left: 8px; right: 8px; top: 8px; height: 320px; border-radius: 9px 9px 0 0; }
.extended .art img { width: 334px; height: 320px; left: -15px; top: 0; }
.extended .nm { background: linear-gradient(rgba(11,11,11,0.9) 30%, rgba(11,11,11,0)); top: 8px; height: 50px; left: 8px; right: 8px; border-radius: 9px 9px 0 0; }
.extended .pips { top: 266px; }
.extended .tb { top: 340px; height: 86px; background: #262B27; border-radius: 4px; }
/* full-art family: the art fills the card inside a thin black border */
.inset .art, .glass .art, .fade .art { inset: 6px; border-radius: 10px; }
.inset .art img, .glass .art img, .fade .art img { height: 436px; width: 455px; top: 0; left: -71px; }
.inset .nm, .glass .nm, .fade .nm { top: 6px; height: 54px; left: 6px; right: 6px; border-radius: 10px 10px 0 0;
      background: linear-gradient(rgba(11,11,11,0.9) 30%, rgba(11,11,11,0)); }
.inset .pips, .glass .pips, .fade .pips { top: 268px; }
.inset .tb { top: 330px; height: 94px; background: #1C201D; border-radius: 6px; box-shadow: 0 0 0 1.5px rgba(11,11,11,0.9); }
.glass .tb { top: 330px; height: 94px; background: rgba(14,16,15,0.8); border-radius: 6px; }
.fade .tb { top: 330px; height: 94px; }
.fade .art::after { content: ''; position: absolute; inset: 0; background: linear-gradient(rgba(14,16,15,0) 58%, rgba(14,16,15,0.92) 76%, rgba(14,16,15,0.97) 100%); }
"""

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "."); out.mkdir(parents=True, exist_ok=True)
    pool = {c["name"]: c for c in json.load(open(ROOT / "data" / "cards-branch-b.json"))["cards"] if not c.get("meta")}
    cards = [pool[n] for n in SAMPLE]
    rows = "".join('<div class="row"><div class="lab">%s</div>%s</div>' % (html.escape(lab), "".join(face(c, st) for c in cards)) for st, lab in STYLES)
    page = '<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body>%s</body></html>' % (CSS, rows)
    here = pathlib.Path(__file__).parent; hp = here / "_faces.html"; hp.write_text(page)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 2050, "height": 600}, device_scale_factor=2)
        pg.goto(hp.as_uri()); pg.wait_for_timeout(400)
        pg.screenshot(path=str(out / "faces-sheet.png"), full_page=True)
        for i, (st, _) in enumerate(STYLES):
            for j, c in enumerate(cards):
                pg.locator(".row").nth(i).locator(".card").nth(j).screenshot(path=str(out / ("%d-%s.png" % (i + 1, c["name"].lower().replace(" ", "-")))), omit_background=True)
        b.close()
    print("ok")
