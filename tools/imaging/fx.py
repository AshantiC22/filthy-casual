"""Shared texture helpers: noise, mold, stains, halftone, wobble."""
import numpy as np
from scipy import ndimage as ndi

def pnoise(rng, h, w, sigma):
    n = rng.standard_normal((h, w)); f = np.fft.fft2(n)
    ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.fftfreq(w)[None, :]
    r = np.real(np.fft.ifft2(f * np.exp(-2 * (np.pi * sigma) ** 2 * (kx**2 + ky**2))))
    return (r - r.mean()) / (r.std() + 1e-9)

def blend(rgb, color, amt):
    """rgb float 0-255 (H,W,3); amt (H,W) 0-1"""
    return rgb * (1 - amt[..., None]) + np.array(color, float)[None, None, :] * amt[..., None]

def mold(rgb, region, rng, K, coverage=.25, scale=26, colors=((44, 52, 30), (104, 116, 66), (186, 192, 146)), bias=None, fuzz=.35):
    """fuzzy mold colonies. region: bool mask where mold may grow. bias: optional (H,W) 0-1 favouring areas."""
    h, w = region.shape
    n = pnoise(rng, h, w, scale * K) * .75 + pnoise(rng, h, w, scale * K * .3) * .45 + pnoise(rng, h, w, 2.5 * K) * .25
    if bias is not None: n = n + bias * 1.6
    thr = np.quantile(n[region], 1 - coverage) if region.any() else 9
    core = np.clip((n - thr) / .5, 0, 1) * region
    edge = np.clip((n - thr + .35) / .35, 0, 1) * region
    rgb = blend(rgb, colors[0], edge * .55)                       # dark damp halo
    rgb = blend(rgb, colors[1], core * .8)                        # colony body
    sp = (rng.random((h, w)) < fuzz) & (core > .15)
    sp = ndi.binary_dilation(sp, iterations=max(1, K // 2)) & (rng.random((h, w)) < .6)
    rgb = blend(rgb, colors[2], sp * core * .9)                   # fuzzy spores
    rim = (edge > .1) & (edge < .6) & (rng.random((h, w)) < .08)
    rgb = blend(rgb, colors[2], rim * .7)
    return rgb

def black_mold(rgb, region, rng, K, clusters=6, size=14):
    h, w = region.shape
    ys, xs = np.nonzero(region)
    if len(ys) == 0: return rgb
    acc = np.zeros((h, w))
    for _ in range(clusters):
        i = rng.integers(len(ys)); cy, cx = ys[i], xs[i]
        r = rng.uniform(.5, 1.3) * size * K
        nd = int(r * r * .05) + 20
        py = (cy + rng.normal(0, r * .5, nd)).astype(int).clip(0, h - 1)
        px = (cx + rng.normal(0, r * .5, nd)).astype(int).clip(0, w - 1)
        acc[py, px] += 1
    acc = ndi.gaussian_filter(acc, .8 * K)
    acc = np.clip(acc / (acc.max() + 1e-9) * 3, 0, 1) * region
    halo = ndi.gaussian_filter(acc, 3 * K)
    rgb = blend(rgb, (34, 30, 22), np.clip(halo * 1.2, 0, .35))
    return blend(rgb, (14, 12, 9), acc * .95)

def tide_stains(rgb, region, rng, K, n=3, scale=40, dark=(96, 72, 44)):
    h, w = region.shape
    f = pnoise(rng, h, w, scale * K)
    out = rgb
    for lv in rng.uniform(.3, 1.4, n):
        ring = np.exp(-((f - lv) / .05) ** 2) * region
        inside = np.clip((f - lv) * 2, 0, 1) * region
        out = blend(out, dark, ring * .42 + inside * .10)
    return out

def halftone(rgb, region, K, strength=.32, spacing=6, thresh=.48):
    h, w = region.shape
    lum = (rgb @ np.array([.299, .587, .114])) / 255
    d = np.clip((thresh - lum) / thresh, 0, 1) * region
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    s = spacing * K; c, si = np.cos(.785), np.sin(.785)
    u = (xx * c + yy * si) / s; v = (-xx * si + yy * c) / s
    du = u - np.round(u); dv = v - np.round(v)
    dist = np.sqrt(du ** 2 + dv ** 2)
    dot = dist < np.sqrt(d) * .55
    return rgb * (1 - (dot * strength)[..., None])

def specks(rgb, region, rng, K, density=.002, color=(20, 16, 12), amt=.8):
    h, w = region.shape
    sp = (rng.random((h, w)) < density) & region
    sp = ndi.binary_dilation(sp, iterations=max(1, K // 2))
    return blend(rgb, color, sp * amt)

def wobble(arr, rng, K, amp=1.2, scale=18):
    """displace an (H,W,C) array by a smooth noise field -> hand-drawn wobble"""
    h, w = arr.shape[:2]
    dx = pnoise(rng, h, w, scale * K) * amp * K; dy = pnoise(rng, h, w, scale * K) * amp * K
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    out = np.empty_like(arr)
    for c in range(arr.shape[2]):
        out[..., c] = ndi.map_coordinates(arr[..., c], [yy + dy, xx + dx], order=1, mode='nearest')
    return out

def colonies(rgb, region, rng, K, n=24, rmin=2.5, rmax=15, bias=None,
             cols=((40, 44, 26), (30, 40, 24), (92, 108, 58), (216, 218, 192))):
    """round fuzzy mould colonies: damp halo, dark core, olive ring, white spore rim"""
    h, w = region.shape
    ys, xs = np.nonzero(region)
    if not len(ys): return rgb
    wts = np.ones(len(ys)) if bias is None else (bias[ys, xs] + .05)
    wts = wts / wts.sum()
    wx = pnoise(rng, h, w, 3 * K) * 2.2 * K; wy = pnoise(rng, h, w, 3 * K) * 2.2 * K
    halo = np.zeros((h, w)); core = np.zeros((h, w)); mid = np.zeros((h, w)); rim = np.zeros((h, w))
    for _ in range(n):
        i = rng.choice(len(ys), p=wts); cy, cx = ys[i], xs[i]
        r = (rmin + (rmax - rmin) * rng.random() ** 2.4) * K
        R = int(r * 2.2) + 2
        y0, y1, x0, x1 = max(0, cy - R), min(h, cy + R), max(0, cx - R), min(w, cx + R)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
        d = np.hypot(yy + wy[y0:y1, x0:x1] - cy, xx + wx[y0:y1, x0:x1] - cx) / r
        halo[y0:y1, x0:x1] = np.maximum(halo[y0:y1, x0:x1], np.clip(1 - (d - 1) / .9, 0, 1) * (d > .7))
        core[y0:y1, x0:x1] = np.maximum(core[y0:y1, x0:x1], np.clip(1 - d / .42, 0, 1))
        mid[y0:y1, x0:x1] = np.maximum(mid[y0:y1, x0:x1], np.clip(1 - np.abs(d - .62) / .26, 0, 1))
        rim[y0:y1, x0:x1] = np.maximum(rim[y0:y1, x0:x1], np.clip(1 - np.abs(d - .93) / .14, 0, 1))
    m = region.astype(float)
    rgb = blend(rgb, cols[0], halo * .32 * m)
    rgb = blend(rgb, cols[2], mid * .85 * m)
    rgb = blend(rgb, cols[1], core * .9 * m)
    sp = rng.random((h, w))
    fuzz = (sp < .55) * rim + (sp < .18) * mid
    fuzz = ndi.gaussian_filter(fuzz, .5 * K)
    rgb = blend(rgb, cols[3], np.clip(fuzz * 1.4, 0, .95) * m)
    return rgb
