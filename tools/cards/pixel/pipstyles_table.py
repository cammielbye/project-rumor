# The affinity options at play size: two 2x2 worlds facing each other, at the cards' native pixel size (Dec 10).
# python3 pipstyles_table.py OUTDIR
import sys, json, pathlib
from PIL import Image, ImageDraw, ImageFont
from pipstyles import ROOT, opt_current, opt_bar, opt_grid, opt_rail, opt_overlay, CW, CH

OPTS = [("G  On the art, no ring", opt_overlay), ("G2 On the art, with ring", lambda c: opt_overlay(c, ring=True)), ("A  Today's place, bigger", opt_current), ("E  2x2 grid (Claude's)", opt_grid)]
THEIRS = ["Ocean", "Deep Lake", "Glacier", "Mangrove"]
YOURS = ["Origin", "Caldera Lake", "Volcano", "Twin Peaks"]

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "."); out.mkdir(parents=True, exist_ok=True)
    pool = {c["name"]: c for c in json.load(open(ROOT / "data" / "cards-branch-b.json"))["cards"] if not c.get("meta")}
    gap, pad, mid, top = 4, 24, 40, 44
    ww, wh = 2 * CW + gap, 2 * CH + gap
    pw = ww + 2 * pad
    sheet = Image.new("RGB", (len(OPTS) * pw, top + 2 * wh + mid + pad), (20, 24, 22))
    d = ImageDraw.Draw(sheet); f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    for k, (label, fn) in enumerate(OPTS):
        x0 = k * pw + pad
        d.text((x0, 12), label, font=f, fill=(220, 214, 196))
        for row, names in enumerate((THEIRS, YOURS)):
            y0 = top + row * (wh + mid)
            for i, n in enumerate(names):
                im = fn(pool[n]); sheet.paste(im, (x0 + (i % 2) * (CW + gap), y0 + (i // 2) * (CH + gap)), im)
        d.text((x0, top + wh + 10), "their world above, yours below", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13), fill=(120, 126, 118))
        if k: d.line([(k * pw, 0), (k * pw, sheet.height)], fill=(40, 46, 42), width=2)
    sheet.save(out / "pipstyles-table.png"); print(sheet.size)
