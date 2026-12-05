import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi
from fx import pnoise, blend, colonies, black_mold, specks
OUT = sys.argv[1]; rng = np.random.default_rng(77)
W, H = 1440, 900
yy, xx = np.mgrid[0:H, 0:W].astype(float)
# ---- plaster base ----
base = np.array([22, 19, 16], float)
n1 = pnoise(rng, H, W, 90); n2 = pnoise(rng, H, W, 22); n3 = pnoise(rng, H, W, 4); fine = rng.standard_normal((H, W))
rgb = base[None, None, :] * (1 + n1[..., None] * .22 + n2[..., None] * .12 + n3[..., None] * .06) + fine[..., None] * 2.2
# window zone (frame at 340..1100 x 110..790)
fx0, fy0, fx1, fy1 = 340, 110, 1100, 790
dx = np.maximum(np.maximum(fx0 - xx, xx - fx1), 0); dy = np.maximum(np.maximum(fy0 - yy, yy - fy1), 0)
dwin = np.hypot(dx, dy)
near = np.exp(-dwin / 140)
# damp / mould bloom around the window, heavier at the bottom
damp = np.clip(near * (.6 + .4 * np.clip((yy - 300) / 600, 0, 1)) + np.clip(pnoise(rng, H, W, 60), 0, None) * .25, 0, 1)
rgb = blend(rgb, (14, 18, 10), damp * .55)
rgb = blend(rgb, (30, 36, 20), np.clip(damp - .45, 0, 1) * .6 * (pnoise(rng, H, W, 10) > 0))
# drip streaks under the sill and frame corners
streak = np.zeros((H, W))
for x0 in list(rng.uniform(380, 1060, 22)) + list(rng.uniform(1100, 1180, 4)) + list(rng.uniform(270, 340, 4)):
    y0 = 780 if 360 < x0 < 1100 else rng.uniform(300, 700)
    L = rng.uniform(40, 200); wdt = rng.uniform(2, 7)
    m = (np.abs(xx - x0 - np.sin(yy / 23 + x0) * 1.5) < wdt * (1 - np.clip((yy - y0) / L, 0, 1) * .6)) & (yy > y0) & (yy < y0 + L)
    streak = np.maximum(streak, m * (1 - np.clip((yy - y0) / L, 0, 1)))
streak = ndi.gaussian_filter(streak, 1.2)
rgb = blend(rgb, (34, 16, 9), streak * .7)
# peeling paint flakes (lighter old layer with dark lifted edge)
flake = (pnoise(rng, H, W, 14) + pnoise(rng, H, W, 3) * .4) > 1.55
flake &= (pnoise(rng, H, W, 80) > .2)
edge = flake ^ ndi.binary_erosion(flake, iterations=2)
rgb = np.where(flake[..., None], rgb * .55 + np.array([58, 52, 44]) * .45, rgb)
rgb = blend(rgb, (6, 5, 4), edge * .9)
sh = ndi.shift(flake.astype(float), (3, 2), order=0) * (~flake)
rgb = blend(rgb, (4, 3, 2), ndi.gaussian_filter(sh, 1) * .6)
# cracks
img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
def crack(x, y, a, n, w):
    pts = [(x, y)]
    for _ in range(n):
        a += rng.normal(0, .35); x += np.cos(a) * 6; y += np.sin(a) * 6; pts.append((x, y))
        if rng.random() < .08 and w > 1: crack(x, y, a + rng.choice([-1, 1]) * .8, n // 2, w - 1)
    d.line(pts, fill=(4, 3, 2), width=w); d.line([(p[0] + 1, p[1] + 1) for p in pts], fill=(52, 46, 40), width=1)
for (x, y, a) in [(1100, 300, .3), (1110, 700, 1.0), (340, 640, 2.6), (340, 200, 3.4), (760, 795, 1.5), (60, 120, .8), (1380, 820, -2.2)]:
    crack(x, y, a, int(rng.integers(14, 30)), 2)
# ---- scratched message + tally marks (left wall) ----
G = {'L': [[(0, 0), (0, 1), (.55, 1)]], 'E': [[(.55, 0), (0, 0), (0, 1), (.55, 1)], [(0, .5), (.42, .5)]],
     'T': [[(0, 0), (.62, 0)], [(.31, 0), (.31, 1)]], 'U': [[(0, 0), (0, .82), (.1, 1), (.45, 1), (.56, .82), (.56, 0)]],
     'S': [[(.56, .12), (.45, 0), (.1, 0), (0, .14), (0, .38), (.1, .5), (.46, .5), (.56, .62), (.56, .88), (.45, 1), (.08, 1), (0, .9)]],
     'O': [[(.1, 0), (.46, 0), (.56, .15), (.56, .85), (.46, 1), (.1, 1), (0, .85), (0, .15), (.1, 0)]], ' ': []}
def gouge(pts, passes=2):
    for k in range(passes):
        j = [(px + rng.normal(0, 1.1) + k * 1.4, py + rng.normal(0, 1.1) + k * .8) for px, py in pts]
        d.line(j, fill=(5, 4, 3), width=4, joint='curve')
        d.line([(px - 1, py - 1) for px, py in j], fill=(120, 108, 92), width=2, joint='curve')
def scratch_text(txt, x, y, hgt, ang):
    ca, sa = np.cos(ang), np.sin(ang); cx = 0
    for ch in txt:
        for stroke in G[ch]:
            pts = []
            for u, v in stroke:
                px, py = cx + u * hgt * .62, v * hgt
                pts.append((x + px * ca - py * sa, y + px * sa + py * ca))
            gouge(pts)
        cx += hgt * .62 * (.75 if ch != ' ' else .6) + hgt * .14
scratch_text('LET US', 72, 482, 44, -.06)
scratch_text('OUT', 92, 540, 62, -.03)
for g in range(5):
    gx = 74 + g * 44; gy = 640 + g * 1.5
    for k in range(4): gouge([(gx + k * 8, gy), (gx + k * 8 + rng.normal(0, 1.5), gy + 42)], 1)
    gouge([(gx - 5, gy + 34), (gx + 32, gy + 6)], 1)
for k in range(3): gouge([(74 + k * 8, 700), (74 + k * 8 + rng.normal(0, 1.5), 742)], 1)
# claw gouges by the window
for (x, y, a) in [(1128, 230, 1.35), (300, 300, 1.2), (1150, 760, 1.7)]:
    for k in range(3):
        L = rng.uniform(70, 110)
        gouge([(x + k * 10 + np.cos(a) * t + rng.normal(0, .8), y + np.sin(a) * t) for t in np.linspace(0, L, 10)], 1)
rgb = np.asarray(img).astype(float)
# sparse mould colonies on the wall near the window
reg = (near > .25) & ~((xx > fx0) & (xx < fx1) & (yy > fy0) & (yy < fy1))
rgb = colonies(rgb, reg, rng, 1, n=70, rmin=3, rmax=14, bias=near,
               cols=((10, 13, 8), (18, 24, 14), (52, 62, 34), (130, 136, 104)))
rgb = black_mold(rgb, reg, rng, 1, clusters=10, size=16)
# vignette + window shadow
vig = np.clip(np.hypot((xx - 720) / 820, (yy - 430) / 560), 0, 1.4)
rgb *= (1 - np.clip(vig - .55, 0, 1) * .8)[..., None]
rgb *= (1 - np.exp(-dwin / 22) * .35 * (dwin > 0))[..., None]
Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(f'{OUT}/wall.webp', 'WEBP', quality=84, method=6)
print('wall ok')

# ---- spray-painted graffiti ----
K = 2; SW, SH = 300 * K, 170 * K
font = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf' if __import__('os').path.exists('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf') else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 74 * K)
def spray_layer(text, xy, color, rot):
    m = Image.new('L', (SW, SH), 0); md = ImageDraw.Draw(m)
    md.text(xy, text, font=font, fill=255)
    m = m.rotate(rot, resample=Image.BICUBIC, center=(xy[0], xy[1] + 40 * K))
    a = np.asarray(m).astype(float) / 255
    hh, ww = a.shape
    nn = pnoise(rng, hh, ww, 1.5 * K) * .25
    core = np.clip((ndi.gaussian_filter(a, 1.6 * K) + nn - .45) * 6, 0, 1)
    halo = ndi.gaussian_filter(a, 7 * K) * .9
    spk = (rng.random((hh, ww)) < halo * .35).astype(float)
    over = np.clip(halo * .22 + spk * .8, 0, 1)
    # drips from the bottoms of strokes
    drip = np.zeros_like(a)
    cols = np.nonzero(core.max(0) > .5)[0]
    for x in rng.choice(cols, size=min(len(cols), 14), replace=False):
        ys_ = np.nonzero(core[:, x] > .5)[0]
        if not len(ys_): continue
        y0 = ys_.max(); L = int(rng.uniform(10, 46) * K); wd = rng.uniform(1.2, 2.4) * K
        y1 = min(hh - 6, y0 + L)
        yy2, xx2 = np.mgrid[0:hh, 0:ww]
        drip = np.maximum(drip, ((np.abs(xx2 - x) < wd * (1 - .3 * (yy2 - y0) / max(1, L))) & (yy2 >= y0) & (yy2 <= y1)).astype(float))
        drip = np.maximum(drip, ((xx2 - x) ** 2 + (yy2 - y1) ** 2 < (wd * 1.5) ** 2).astype(float))
    alpha = np.clip(np.maximum(core * (.86 + pnoise(rng, hh, ww, 6 * K) * .1), over) + drip * .9, 0, 1)
    rgbl = np.zeros((hh, ww, 3)) + np.array(color, float)
    rgbl *= (1 + pnoise(rng, hh, ww, 8 * K)[..., None] * .07)
    return np.dstack([rgbl, alpha * 255])
l1 = spray_layer('DROP 01', (8 * K, -6 * K), (226, 164, 30), 3)
l2 = spray_layer('INSIDE', (14 * K, 70 * K), (214, 44, 34), 2)
out = Image.fromarray(np.clip(l1, 0, 255).astype(np.uint8), 'RGBA')
out.alpha_composite(Image.fromarray(np.clip(l2, 0, 255).astype(np.uint8), 'RGBA'))
out.save(f'{OUT}/spray.webp', 'WEBP', quality=88, method=6)
print('spray ok')

# ---- tag stain overlay ----
TW, TH = 52 * K, 84 * K
f = pnoise(rng, TH, TW, 8 * K)
a = np.zeros((TH, TW))
for lv in (.4, .9):
    a += np.exp(-((f - lv) / .07) ** 2) * .55 + np.clip((f - lv) * .8, 0, .25)
a += (rng.random((TH, TW)) < .01) * .8
yy3, xx3 = np.mgrid[0:TH, 0:TW]
tp = np.exp(-(((xx3 - 34 * K) / (7 * K)) ** 2 + ((yy3 - 66 * K) / (9 * K)) ** 2))
ridge = (np.sin(np.hypot(xx3 - 34 * K, yy3 - 66 * K) / (1.1 * K)) > .2)
rgbt = np.zeros((TH, TW, 3)) + np.array([92, 60, 30], float)
rgbt = np.where((tp > .25)[..., None] & ridge[..., None], np.array([150, 24, 18], float), rgbt)
a = np.where((tp > .25) & ridge, .75, np.clip(a, 0, .7))
Image.fromarray(np.dstack([rgbt, a * 255]).astype(np.uint8), 'RGBA').save(f'{OUT}/tag-stain.png')
print('tag ok')
