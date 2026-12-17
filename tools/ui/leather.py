"""Worn dark leather for the binder pages (Cam, Dec 16: "update it to rougher darker colored leather with a lot of wear
and tear. the binder shouldn't have rings or anything in the middle, the pages hold cards with see-through material
attached to the leather pages and the cards slide in from the sides like modern collectible trade binders in magic.")
Writes img/binder-leather-worn.jpg, which tiles seamlessly (all noise is filtered in the frequency domain, so it wraps).
Run: python3 tools/ui/leather.py"""
import numpy as np, pathlib
from PIL import Image

N = 768
rng = np.random.default_rng(1216)
fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.fftfreq(N)[None, :]
R = np.sqrt(fx ** 2 + fy ** 2)

def band(lo, hi, aniso=None):
    """White noise kept between two spatial frequencies (cycles per pixel); wraps at the edges."""
    w = rng.normal(size=(N, N))
    f = np.fft.fft2(w)
    m = np.exp(-((R - (lo + hi) / 2) / ((hi - lo) / 2 + 1e-9)) ** 2)
    if aniso is not None:  # stretch along an angle: creases tend to run one way
        ang, k = aniso
        u = fx * np.cos(ang) + fy * np.sin(ang)
        m *= np.exp(-(u / (k + 1e-9)) ** 2)
    out = np.real(np.fft.ifft2(f * m))
    return (out - out.mean()) / (out.std() + 1e-9)

def low(cut):
    w = rng.normal(size=(N, N))
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * np.exp(-(R / cut) ** 2)))
    return (out - out.mean()) / (out.std() + 1e-9)

# pebble grain: tight bumps, a little irregular
grain = band(0.09, 0.2) * 0.7 + band(0.2, 0.35) * 0.3
# mottling and big rubbed patches where the hide has worn pale
mott = low(0.006)
wear = np.clip((low(0.005) + 0.45 * band(0.008, 0.03) + 0.2 * grain - 0.75) * 0.9, 0, 1) ** 1.2  # ragged, not round
# creases: ridged noise (thin lines where a band-passed field crosses zero), mostly running one way, some across
def ridges(lo, hi, ang, k, sharp):
    n = band(lo, hi, (ang, k))
    return np.exp(-(n / sharp) ** 2)
crease = 0.75 * ridges(0.004, 0.02, 0.4, 0.006, 0.16) + 0.45 * ridges(0.006, 0.03, 2.1, 0.01, 0.14)
crease *= 0.4 + 0.8 * np.clip(low(0.005) + 0.6, 0, 1)
# fine crackle where the hide has dried out, strongest in the worn patches
crackle = np.exp(-(band(0.035, 0.07) / 0.18) ** 2) * (0.35 + 0.9 * np.clip(low(0.006) + 0.3, 0, 1))
# fine scuffs: short pale nicks, only where the surface is rubbed
scuff = sum(np.clip(band(0.05, 0.12, (a, 0.04)) - 2.4, 0, None) for a in (0.3, 1.25, 2.2, 2.8)) * (0.4 + 1.4 * wear)  # nicks running every which way

base = np.array([36, 24, 17], float)        # dark, slightly warm brown-black
pale = np.array([96, 74, 56], float)        # the lighter hide that shows through where it's worn
L = 1.0 + 0.14 * mott + 0.2 * grain
rgb = base[None, None] * L[..., None]
rgb = rgb * (1 - 0.38 * wear[..., None]) + pale[None, None] * (0.38 * wear[..., None]) * (0.85 + 0.08 * grain[..., None])
rgb *= (1 - 0.4 * crease)[..., None]                               # creases sit dark
rgb *= (1 - 0.3 * crackle)[..., None]                              # crackle
rgb += np.array([40, 30, 22])[None, None] * (0.5 * np.roll(crease, 1, 0) - 0.5 * crease).clip(0)[..., None]  # a lit edge beside each crease
rgb += np.array([80, 62, 48])[None, None] * np.clip(scuff, 0, 1)[..., None] * 0.9
rgb = np.clip(rgb, 0, 255).astype(np.uint8)
out = pathlib.Path(__file__).resolve().parents[2] / "img" / "binder-leather-worn.jpg"
Image.fromarray(rgb).save(out, quality=86)
print("wrote", out)
