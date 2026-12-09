# Build landscapes and contact sheets.  python3 ls2build.py OUTDIR [--sheet FILE] [Name ...]
import sys, json, pathlib
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from landscape2_set import SCENES
from landscape2 import W, H
ROOT = pathlib.Path(__file__).resolve().parents[3]
CARDS = [c for c in json.load(open(ROOT / "data/cards-branch-b.json"))["cards"] if not c.get("meta")]
NO = {c["name"]: c["no"] for c in CARDS}
slug = lambda n: n.lower().replace(" ", "-")

def render(names, out):
    out.mkdir(parents=True, exist_ok=True); ims = []
    for n in names:
        im = SCENES[n]()
        base = f"{NO[n]:03d}-{slug(n)}"
        im.save(out / f"{base}_1x.png"); big = im.resize((W * 2, H * 2), Image.NEAREST); big.save(out / f"{base}.png")
        ims.append((n, big)); print("ok", n, flush=True)
        if n == "Grove":                            # the first approved Grove, kept as an alternate (Cam, Dec 9)
            import landscape2 as L2
            alt = L2.grove(); alt.save(out / f"{base}-alt_1x.png"); alt.resize((W * 2, H * 2), Image.NEAREST).save(out / f"{base}-alt.png")
            from landscape2_set import _grove_breeze      # the lantern, no rain, a light breeze and flowers (Cam, Dec 9)
            br = _grove_breeze(); br.save(out / f"{base}-breeze_1x.png"); br.resize((W * 2, H * 2), Image.NEAREST).save(out / f"{base}-breeze.png")
    return ims

def sheet(ims, path, cols=5):
    rows = (len(ims) + cols - 1) // cols; pw, ph = W * 2 + 12, H * 2 + 26
    sh = Image.new("RGB", (cols * pw + 12, rows * ph + 12), (24, 24, 24)); d = ImageDraw.Draw(sh)
    try: f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except Exception: f = ImageFont.load_default()
    for i, (n, im) in enumerate(ims):
        x, y = 12 + (i % cols) * pw, 12 + (i // cols) * ph
        sh.paste(im, (x, y)); d.text((x, y + H * 2 + 4), f"{NO[n]}  {n}", fill=(200, 200, 200), font=f)
    sh.save(path)

if __name__ == "__main__":
    a = sys.argv[1:]; out = pathlib.Path(a.pop(0)); sp = None
    if "--sheet" in a: i = a.index("--sheet"); sp = a[i + 1]; del a[i:i + 2]
    names = a or [c["name"] for c in CARDS if c["name"] in SCENES]
    ims = render(names, out)
    if sp: sheet(ims, sp)
