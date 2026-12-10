# Rules text versus rumor text on the full-art fade face (Cam, Dec 10): four ways to tell them apart.
# Rules and rumors here are Claude's placeholders, not card designs.
# python3 faces_text.py OUTDIR
import sys, json, pathlib, html
import faces
from faces import ROOT, RAR, disc, art_src, CSS
faces.ORDER.append("any")

CARDS = [("Lava Flow", "rules", "Can be played on an opponent's world."),
         ("Meadow", "rules", "Persists between rounds."),
         ("Deep Lake", "rumor", "They say the lake has no bottom, only a door."),
         ("Wilderness", "rumor", "No two maps of the Wilderness ever agree.")]

TREAT = [("plate", "A  Rules on a plate; the rumor floats, in italic quotes"),
         ("dim", "B  Both float; the rumor is smaller, dimmer, italic, in quotes"),
         ("fell", "C  Both float; the rumor is set in an old printed italic"),
         ("top", "D  The rumor moves up under the name; rules stay low")]

EXTRA = """
@font-face { font-family: Fell; src: url('../pixel/fonts/im-fell-english-latin-400-italic.woff'); font-style: italic; }
.txt { text-wrap: balance; position: absolute; left: 26px; right: 26px; top: 330px; height: 94px; display: flex; align-items: center; justify-content: center; text-align: center; padding: 0 10px; }
.rules { font-family: 'DejaVu Serif', serif; font-size: 16px; line-height: 1.3; color: #EDE6D2; }
.rumor { font-family: 'DejaVu Serif', serif; font-style: italic; }
.plate .rules { background: rgba(30,34,31,0.95); border-radius: 6px; box-shadow: 0 0 0 1px rgba(232,226,207,0.18); }
.plate .rumor { font-size: 15px; color: #BDB5A0; }
.dim .rumor { font-size: 14px; color: #B3AB98; letter-spacing: 0.01em; }
.fell .rumor { font-family: Fell, serif; font-size: 18px; color: #C9BFA6; text-wrap: balance; padding: 0 18px; }
.top .rumor { top: 50px; height: 40px; font-size: 13.5px; color: #B8B09C; align-items: flex-start; }
.top .nm { background: linear-gradient(rgba(11,11,11,0.92) 55%, rgba(11,11,11,0)) !important; height: 96px !important; align-items: flex-start; padding-top: 10px; }
"""

def card(name, kind, text, treat, pool):
    c = pool[name]; nm = html.escape(name)
    body = ('&ldquo;%s&rdquo;' % html.escape(text)) if kind == "rumor" else html.escape(text)
    ps = "".join(disc(p) for p in sorted(c["front"]["pips"], key=faces.ORDER.index))
    return ('<div class="card fade %s" style="--rc:%s"><div class="art"><img src="%s" alt="%s"></div><div class="nm">%s</div>'
            '<div class="pips">%s</div><div class="txt %s">%s</div><div class="ring"></div></div>'
            % (treat, RAR[c["rarity"]], art_src(c), nm, nm, ps, kind, body))

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "."); out.mkdir(parents=True, exist_ok=True)
    pool = {c["name"]: c for c in json.load(open(ROOT / "data" / "cards-branch-b.json"))["cards"] if not c.get("meta")}
    rows = "".join('<div class="row"><div class="lab">%s</div>%s</div>' % (html.escape(lab), "".join(card(n, k, t, tr, pool) for n, k, t in CARDS)) for tr, lab in TREAT)
    hp = pathlib.Path(__file__).parent / "_faces_text.html"
    hp.write_text('<!doctype html><html><head><meta charset="utf-8"><style>%s%s</style></head><body>%s</body></html>' % (CSS, EXTRA, rows))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1700, "height": 600}, device_scale_factor=2)
        pg.goto(hp.as_uri()); pg.wait_for_timeout(400); pg.screenshot(path=str(out / "rules-vs-rumor.png"), full_page=True); b.close()
    print("ok")
