import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
import sys
out = sys.argv[2]
rng = np.random.default_rng(7)

# ---------- 1. Logo cutout (transparent) ----------
src = Image.open(sys.argv[1]).convert('RGB')
a = np.asarray(src).astype(np.int16)
m = a.max(axis=2)
bgmask = m <= 6
lab, n = ndi.label(bgmask)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(border))
bg = ndi.binary_opening(bg, iterations=1)
alpha = np.where(bg, 0, 255).astype(np.uint8)
al = Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.8))
rgba = src.convert('RGBA'); rgba.putalpha(al)
bbox = rgba.getbbox()
rgba = rgba.crop(bbox)
print('logo crop', rgba.size)
w = 420; h = round(rgba.size[1] * w / rgba.size[0])
small = rgba.resize((w, h), Image.LANCZOS)
small.save(f'{out}/logo.webp', 'WEBP', quality=90, method=6)
# preview over parchment to check cutout
prev = Image.new('RGBA', small.size, (230, 215, 184, 255)); prev.alpha_composite(small)
prev.convert('RGB').save(f'{out}/_logo_check.png')

# ---------- helpers ----------
def periodic_noise(h, w, sigma):
    n = rng.standard_normal((h, w))
    f = np.fft.fft2(n)
    ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.fftfreq(w)[None, :]
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (kx ** 2 + ky ** 2))
    r = np.real(np.fft.ifft2(f * g))
    return (r - r.mean()) / (r.std() + 1e-9)

def paper_rgb(h, w, base, var=1.0):
    base = np.array(base, float)
    lo = periodic_noise(h, w, 60) * 10 * var
    mid = periodic_noise(h, w, 8) * 5 * var
    fine = rng.standard_normal((h, w)) * 6 * var
    shade = (lo + mid + fine)[..., None]
    img = base[None, None, :] + shade * np.array([1.0, 0.95, 0.8])
    # dark specks
    specks = rng.random((h, w)) < 0.0025
    specks = ndi.binary_dilation(specks, iterations=1) & (rng.random((h, w)) < 0.7)
    img[specks] *= 0.55
    # stain blotches
    st = periodic_noise(h, w, 30)
    stain = np.clip(st - 1.2, 0, None)[..., None] * 28
    img -= stain * np.array([0.6, 0.8, 1.2])
    return np.clip(img, 0, 255)

def torn_profile(n, amp, rough):
    walk = np.cumsum(rng.standard_normal(n)) * rough
    walk -= np.linspace(walk[0], walk[-1], n)
    jag = rng.standard_normal(n) * amp * 0.35
    p = walk + jag
    return (p - p.min()) / (p.max() - p.min() + 1e-9) * amp

# ---------- 2. Parchment tile (seamless) ----------
P = paper_rgb(512, 512, (230, 215, 184))
Image.fromarray(P.astype(np.uint8)).save(f'{out}/paper.jpg', quality=82)

# ---------- 3. Torn edge strips (repeat-x), solid at top, ragged below ----------
def edge_strip(base, fname, W=640, H=18, fringe=(245, 236, 214)):
    img = paper_rgb(H, W, base, 0.8)
    prof = torn_profile(W + 1, H - 6, 0.9)[:W]
    # make seamless: blend ends
    k = 40; t = np.linspace(0, 1, k)
    prof[-k:] = prof[-k:] * (1 - t) + prof[:k][::-1] * 0 + prof[0] * t
    ys = np.arange(H)[:, None]
    cut = 4 + prof[None, :]
    alpha = np.clip((cut - ys) * 255, 0, 255)
    # fibrous fringe band just above the cut
    band = (ys > cut - 2.2) & (ys <= cut)
    rgb = img.copy()
    rgb[band] = rgb[band] * 0.35 + np.array(fringe) * 0.65
    rgba = np.dstack([rgb, alpha]).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(f'{out}/{fname}')

edge_strip((227, 165, 28), 'edge-mustard.png', fringe=(244, 214, 140))
edge_strip((230, 215, 184), 'edge-paper.png')

# ---------- 4. Torn scraps (all edges ragged) ----------
def scrap(base, fname, W=360, H=120, fringe=(246, 238, 218)):
    img = paper_rgb(H, W, base, 1.1)
    m = 10
    top = torn_profile(W, 7, 1.0); bot = torn_profile(W, 7, 1.0)
    lef = torn_profile(H, 6, 0.8); rig = torn_profile(H, 6, 0.8)
    ys, xs = np.mgrid[0:H, 0:W]
    d = np.minimum.reduce([
        ys - (m - 6 + top[None, :].repeat(H, 0)),
        (H - m + 6 - bot[None, :].repeat(H, 0)) - ys,
        xs - (m - 6 + lef[:, None].repeat(W, 1)),
        (W - m + 6 - rig[:, None].repeat(W, 1)) - xs,
    ])
    alpha = np.clip(d * 255, 0, 255)
    band = (d >= 0) & (d < 2.5)
    rgb = img.copy(); rgb[band] = rgb[band] * 0.3 + np.array(fringe) * 0.7
    # a crease
    cx = rng.integers(W // 4, 3 * W // 4)
    crease = np.abs(xs - cx - (ys - H / 2) * 0.25) < 1.2
    rgb[crease] *= 0.85
    rgba = np.dstack([rgb, alpha]).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(f'{out}/{fname}')

scrap((230, 215, 184), 'scrap-paper.png')
scrap((227, 165, 28), 'scrap-mustard.png', fringe=(244, 214, 140))
scrap((198, 42, 34), 'scrap-crimson.png', fringe=(232, 150, 140))

# ---------- 5. Grime overlay for black surfaces (transparent) ----------
G = 320
alpha = np.zeros((G, G))
specks = rng.random((G, G)) < 0.004
alpha[specks] = rng.uniform(20, 60, specks.sum())
dust = np.clip(periodic_noise(G, G, 3) - 1.6, 0, None) * 30
alpha = np.clip(alpha + dust, 0, 70)
for _ in range(5):  # faint scratches
    x0, y0 = rng.integers(0, G, 2); L = rng.integers(30, 120); ang = rng.uniform(0, np.pi)
    for t in range(L):
        x = int(x0 + t * np.cos(ang)) % G; y = int(y0 + t * np.sin(ang)) % G
        alpha[y, x] = max(alpha[y, x], 28)
rgb = np.zeros((G, G, 3)) + np.array([230, 215, 184])
Image.fromarray(np.dstack([rgb, alpha]).astype(np.uint8), 'RGBA').save(f'{out}/grime.png')
print('done')
