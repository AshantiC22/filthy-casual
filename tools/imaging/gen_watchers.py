import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]
rng = np.random.default_rng(11)

def periodic_noise(h, w, sigma):
    n = rng.standard_normal((h, w)); f = np.fft.fft2(n)
    ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.fftfreq(w)[None, :]
    r = np.real(np.fft.ifft2(f * np.exp(-2 * (np.pi * sigma) ** 2 * (kx**2 + ky**2))))
    return (r - r.mean()) / (r.std() + 1e-9)

def paper(h, w, base=(230, 215, 184)):
    img = np.array(base, float)[None, None, :] + (periodic_noise(h, w, 30) * 9 + periodic_noise(h, w, 5) * 5 + rng.standard_normal((h, w)) * 6)[..., None] * np.array([1, .95, .8])
    sp = rng.random((h, w)) < 0.003; img[sp] *= 0.55
    return img

def circ_profile(n, amp, rough, jag):
    w = np.cumsum(rng.standard_normal(n)) * rough
    w -= np.linspace(0, 1, n) * (w[-1] - w[0])
    w += rng.standard_normal(n) * jag
    w = np.convolve(np.r_[w[-3:], w, w[:3]], np.ones(3) / 3, 'same')[3:-3]
    return (w - w.mean()) / (np.abs(w - w.mean()).max() + 1e-9) * amp

# ---- torn holes (ring) ----
def ring(fname):
    S = 256; c = (S - 1) / 2
    yy, xx = np.mgrid[0:S, 0:S]; dx, dy = xx - c, yy - c
    r = np.hypot(dx, dy); th = np.arctan2(dy, dx)
    N = 720; idx = ((th + np.pi) / (2 * np.pi) * N).astype(int) % N
    rin = 0.37 * S + circ_profile(N, 13, 1.0, 2.6)[idx]
    rout = 0.475 * S + circ_profile(N, 6, 1.0, 0.8)[idx]
    a = np.clip((r - rin) * 255, 0, 255) * np.clip((rout - r) / 9, 0, 1)
    rgb = paper(S, S)
    e = r - rin
    fringe = np.exp(-np.clip(e, 0, None) / 1.6)
    rgb = rgb * (1 - fringe[..., None] * .7) + np.array([248, 242, 226]) * fringe[..., None] * .7
    grime = np.exp(-np.clip(e - 2, 0, None) / 9) * (e > 1.5)
    rgb *= (1 - grime[..., None] * 0.5)
    blood = np.exp(-np.clip(e, 0, None) / 6) * np.clip(np.sin(th), 0, None) ** 2 * (0.55 + 0.45 * (periodic_noise(S, S, 4) > 0))
    rgb = rgb * (1 - blood[..., None] * .75) + np.array([150, 18, 14]) * blood[..., None] * .75
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    for _ in range(110):  # overhanging fibers
        t = rng.uniform(-np.pi, np.pi); k = int(((t + np.pi) / (2 * np.pi) * N)) % N
        r0 = 0.355 * S + circ_profile.__defaults__[0] if False else None
        rr = rin[int(c + np.sin(t) * 60) % S, int(c + np.cos(t) * 60) % S] if False else None
        base_r = np.hypot(*(np.array([np.cos(t), np.sin(t)]) * 1)) * 0
        # sample local inner radius along this angle
        rad = 0.355 * S
        for s in np.arange(0.30 * S, 0.45 * S, 0.5):
            x, y = int(c + np.cos(t) * s), int(c + np.sin(t) * s)
            if a[y, x] > 128: rad = s; break
        L = rng.uniform(2, 7)
        p0 = (c + np.cos(t) * (rad + 2), c + np.sin(t) * (rad + 2))
        t2 = t + rng.normal(0, 0.15)
        p1 = (c + np.cos(t2) * (rad - L), c + np.sin(t2) * (rad - L))
        d.line([p0, p1], fill=(246, 238, 220, int(rng.uniform(120, 230))), width=1)
    sh = Image.new('RGBA', (S, S), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    fm = Image.new('L', (S, S), 0); dm = ImageDraw.Draw(fm)
    for t in rng.uniform(-np.pi, np.pi, 3):
        rad = 0.37 * S
        for q in np.arange(0.28 * S, 0.47 * S, 0.5):
            x, y = int(c + np.cos(t) * q), int(c + np.sin(t) * q)
            if a[y, x] > 128: rad = q; break
        hw = rng.uniform(0.12, 0.2); tip = rng.uniform(12, 22); tw = t + rng.normal(0, 0.3)
        pts = [(c + np.cos(t - hw) * (rad + 2), c + np.sin(t - hw) * (rad + 2)),
               (c + np.cos(t - hw * 0.4) * (rad - tip * 0.55), c + np.sin(t - hw * 0.4) * (rad - tip * 0.55)),
               (c + np.cos(tw) * (rad - tip), c + np.sin(tw) * (rad - tip)),
               (c + np.cos(t + hw * 0.5) * (rad - tip * 0.4), c + np.sin(t + hw * 0.5) * (rad - tip * 0.4)),
               (c + np.cos(t + hw) * (rad + 2), c + np.sin(t + hw) * (rad + 2))]
        pts = [(x + rng.normal(0, 0.8), y + rng.normal(0, 0.8)) for x, y in pts]
        ds.polygon([(x + 3, y + 4) for x, y in pts], fill=(0, 0, 0, 140))
        dm.polygon(pts, fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(2.5))
    fmask = np.asarray(fm).astype(float) / 255
    edge = np.asarray(fm.filter(ImageFilter.FIND_EDGES)).astype(float) / 255
    ftex = paper(S, S, (238, 228, 205)) * (1 - edge[..., None] * 0.45)
    fl = Image.fromarray(np.dstack([np.clip(ftex, 0, 255), fmask * 255]).astype(np.uint8), 'RGBA')
    base = Image.new('RGBA', (S, S), (0, 0, 0, 0)); base.alpha_composite(im); base.alpha_composite(sh); base.alpha_composite(fl)
    im = base
    im.save(f'{out}/{fname}')

for i in (1, 2, 3): ring(f'ring{i}.png')

# ---- veins ----
S = 512; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2
def vein(x, y, ang, w, L):
    for _ in range(int(L)):
        nx, ny = x + np.cos(ang) * 3, y + np.sin(ang) * 3
        d.line([(x, y), (nx, ny)], fill=(170, 20, 18, 230), width=max(1, int(round(w))))
        x, y = nx, ny; ang += rng.normal(0, 0.28); w *= 0.975
        if rng.random() < 0.06 and w > 1.2: vein(x, y, ang + rng.choice([-1, 1]) * rng.uniform(0.4, 0.9), w * 0.7, L * 0.45)
for k in range(18):
    t = k / 18 * 2 * np.pi + rng.normal(0, 0.15)
    vein(c + np.cos(t) * c, c + np.sin(t) * c, t + np.pi + rng.normal(0, 0.3), rng.uniform(3, 6), rng.uniform(22, 48))
im = im.filter(ImageFilter.GaussianBlur(1.1))
mask = Image.new('L', (S, S), 0); ImageDraw.Draw(mask).ellipse([0, 0, S - 1, S - 1], fill=255)
al = Image.fromarray((np.asarray(im)[..., 3].astype(float) * np.asarray(mask) / 255).astype(np.uint8))
im.putalpha(al); im.resize((256, 256), Image.LANCZOS).save(f'{out}/veins.png')

# ---- drip underline tile (repeat-x) ----
K = 4; W, H = 96 * K, 30 * K
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
red = (176, 26, 20, 255)
xs = np.arange(W + 1); band = 3.5 * K + np.sin(xs / W * 2 * np.pi * 2) * 0.6 * K
d.polygon([(0, 0)] + [(x, band[x]) for x in xs] + [(W, 0)], fill=red)
for x0, L, w in ((22, 15, 5), (64, 23, 4), (84, 8, 3.5)):
    x0, L, w = x0 * K, L * K, w * K
    d.rounded_rectangle([x0 - w / 2, 0, x0 + w / 2, L], radius=w / 2, fill=red)
    d.ellipse([x0 - w * 0.75, L - w * 0.9, x0 + w * 0.75, L + w * 0.6], fill=red)
    d.line([(x0 - w * 0.18, 4 * K), (x0 - w * 0.18, L - w * 0.4)], fill=(240, 120, 108, 170), width=int(K * 0.9))
im.resize((96, 30), Image.LANCZOS).save(f'{out}/dripline.png')
print('ok')
