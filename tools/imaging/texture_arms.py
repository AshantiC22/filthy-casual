import os
import sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from fx import pnoise, blend, mold, black_mold, halftone, specks, wobble, colonies
D = sys.argv[1]; K = 2
meta = json.load(open(f'{D}/arms.json'))
CFG = {
 'boil': dict(seed=31, desat=.22, tint=(.96, .9, .78), n=34, rmax=16, cols=((40, 44, 26), (30, 40, 24), (96, 110, 52), (220, 222, 188)), bm=5, ht=.30),
 'raze': dict(seed=32, desat=.08, tint=(1, .96, .92), n=22, rmax=13, cols=((26, 24, 22), (64, 60, 56), (128, 122, 114), (222, 218, 208)), bm=0, ht=.22),
 'grub': dict(seed=33, desat=.12, tint=(.97, .92, .86), n=30, rmax=15, cols=((90, 84, 62), (44, 52, 30), (110, 120, 76), (226, 226, 202)), bm=4, ht=.26),
 'muck': dict(seed=34, desat=.05, tint=(1, .97, .9), n=30, rmax=17, cols=((34, 30, 18), (40, 50, 28), (112, 122, 70), (224, 226, 196)), bm=3, ht=.2),
 'trip': dict(seed=35, desat=.18, tint=(.95, .9, .86), n=26, rmax=14, cols=((50, 20, 16), (28, 36, 22), (90, 104, 56), (214, 216, 186)), bm=4, ht=.3),
}
for name, c in CFG.items():
    rng = np.random.default_rng(c['seed'])
    subprocess.run(['rsvg-convert', '-z', str(K), f'{D}/arm-{name}.svg', '-o', f'/tmp/{name}_raw.png'], check=True)
    im = np.asarray(Image.open(f'/tmp/{name}_raw.png').convert('RGBA')).astype(float)
    im = wobble(im, rng, K, amp=1.1, scale=14)
    rgb, a = im[..., :3].copy(), im[..., 3] / 255
    h, w = a.shape
    vx, vy = meta[name]['vb'][:2]
    sy_, sx_ = -vy * K, -vx * K
    yy, xx = np.mgrid[0:h, 0:w]
    vis = np.clip((np.hypot(xx - sx_, yy - sy_) - 60 * K) / (120 * K), 0, 1)       # 0 near shoulder (in the dark)
    inside = a > .6
    lum = rgb @ np.array([.299, .587, .114]) / 255
    ink = (lum < .1) & inside
    body = inside & ~ndi.binary_dilation(ink, iterations=1)
    dist = ndi.distance_transform_edt(inside)
    orig = rgb.copy()
    # grade
    g = rgb @ np.array([.299, .587, .114])
    rgb = rgb * (1 - c['desat']) + g[..., None] * c['desat']
    rgb *= np.array(c['tint'])[None, None, :]
    # mottled skin + pores
    mot = pnoise(rng, h, w, 22 * K) * .10 + pnoise(rng, h, w, 6 * K) * .07 + rng.standard_normal((h, w)) * .035
    rgb *= (1 + mot * vis)[..., None]
    rgb = specks(rgb, body & (vis > .2), rng, K, density=.004, color=(40, 30, 20), amt=.35)
    # grime in the creases / edges (ambient occlusion)
    ao = np.exp(-dist / (8 * K)) * .38 + np.clip(pnoise(rng, h, w, 9 * K) - .4, 0, None) * .18
    rgb *= (1 - ao * body)[..., None]
    # mould, heavier toward the damp shoulder end
    bias = (1 - vis) * .6 + np.clip(pnoise(rng, h, w, 40 * K), 0, None) * .4
    region = body & (dist > 2.5 * K)
    rgb = colonies(rgb, region, rng, K, n=c['n'], rmin=2.5, rmax=c['rmax'], bias=bias, cols=c['cols'])
    if c['bm']: rgb = black_mold(rgb, region & (vis > .3), rng, K, clusters=c['bm'], size=7)
    # old print halftone in the shadows
    rgb = halftone(rgb, body, K, strength=c['ht'] * .7, spacing=4, thresh=.42)
    # scratches
    for _ in range(6):
        ys_, xs_ = np.nonzero(region)
        if not len(ys_): break
        i = rng.integers(len(ys_)); y0, x0 = ys_[i], xs_[i]; ang = rng.uniform(0, 6.28); L = rng.uniform(6, 22) * K
        for t in np.linspace(0, L, int(L)):
            y1, x1 = int(y0 + np.sin(ang) * t), int(x0 + np.cos(ang) * t)
            if 0 <= y1 < h and 0 <= x1 < w and region[y1, x1]: rgb[y1, x1] = rgb[y1, x1] * .78 + np.array([235, 225, 200]) * .22
    # keep the ink lines and the dark fade at the shoulder
    keep = np.clip(ink * .88 + (1 - vis) * .85, 0, 1)
    rgb = rgb * (1 - keep[..., None]) + orig * keep[..., None]
    out = np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8)
    Image.fromarray(out, 'RGBA').save(f'{D}/arm-{name}.webp', 'WEBP', quality=86, method=6)
    print(name, out.shape)
