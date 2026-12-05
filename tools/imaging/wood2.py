import os
import numpy as np, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fx import pnoise as fpn, blend, colonies, black_mold, tide_stains, specks
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
OUT = sys.argv[1]; K = 2
rng = np.random.default_rng(21)
INK = (11, 10, 9)

def noise1d(n, scale, amp):
    w = np.cumsum(rng.standard_normal(n)) ; w -= np.linspace(w[0], w[-1], n)
    w = np.convolve(w, np.ones(scale) / scale, 'same')
    return (w - w.mean()) / (np.abs(w).max() + 1e-9) * amp

def periodic_noise(h, w, sigma):
    n = rng.standard_normal((h, w)); f = np.fft.fft2(n)
    ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.fftfreq(w)[None, :]
    r = np.real(np.fft.ifft2(f * np.exp(-2 * (np.pi * sigma) ** 2 * (kx**2 + ky**2))))
    return (r - r.mean()) / (r.std() + 1e-9)

def jag_profile(H, depth):
    ys = np.arange(H); prof = np.zeros(H)
    pts = sorted(set([0, H - 1] + list(rng.integers(1, H - 1, rng.integers(4, 8)))))
    vals = rng.uniform(0, depth, len(pts))
    k = rng.integers(1, len(pts) - 1); vals[k] = depth * rng.uniform(1.2, 2.0)  # long splinter
    prof = np.interp(ys, pts, vals)
    return prof + rng.normal(0, 1.2 * K, H)

def board(L, H, T, base=(200, 182, 144), broken=(True, True), nails=True, knots=1, horizontal=True, paint=None, rot=1.0, gouge=False, paint_thr=.75):
    """returns RGBA image of a plank with front face (H tall) and side face (T tall) below"""
    Wd, Ht = L * K, (H + T) * K
    h, t = H * K, T * K
    img = np.zeros((Ht, Wd, 4), float)
    # face mask with jagged ends
    jl = jag_profile(h, 22 * K) if broken[0] else np.full(h, 2.0 * K)
    jr = jag_profile(h, 22 * K) if broken[1] else np.full(h, 2.0 * K)
    top = noise1d(Wd, 40, 1.6 * K)
    ys, xs = np.mgrid[0:Ht, 0:Wd]
    face = np.zeros((Ht, Wd), bool)
    for y in range(h):
        face[y, int(jl[y]) + 6 * K: Wd - int(jr[y]) - 6 * K] = True
    face &= ys >= (2 * K + top[None, :])
    side = np.zeros((Ht, Wd), bool)
    for y in range(h, Ht):
        yy = h - 1
        side[y, int(jl[yy]) + 6 * K + (y - h) // 2: Wd - int(jr[yy]) - 6 * K - (y - h) // 3] = True
    # wood color + grain
    col = np.array(base, float)[None, None, :] + (periodic_noise(Ht, Wd, 30)[..., None] * 7 + rng.standard_normal((Ht, Wd))[..., None] * 5) * np.array([1, .95, .8])
    # long tone streaks along grain
    streak = np.repeat(noise1d(Ht, 6, 1.0)[:, None], Wd, 1)
    col += streak[..., None] * 10
    img[..., :3] = col
    img[face, 3] = 255
    sc = np.array(base) * .62
    img[side, :3] = sc + rng.standard_normal((side.sum(), 1)) * 4
    img[side, 3] = 255
    blot = np.clip(periodic_noise(Ht, Wd, 22) - .7, 0, None) * .12 + np.clip(periodic_noise(Ht, Wd, 3) - 2.1, 0, None) * .18
    endd = np.minimum(xs, Wd - xs) / (70 * K); endshade = .78 + .22 * np.clip(endd, 0, 1)
    img[..., :3] *= ((1 - blot) * endshade)[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    # knots
    kn = []
    for _ in range(knots):
        kx = rng.uniform(.18, .82) * Wd; ky = rng.uniform(.3, .7) * h; kr = rng.uniform(7, 12) * K
        kn.append((kx, ky, kr))
    # grain lines
    fmask = Image.fromarray((face * 255).astype(np.uint8))
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    nlines = int(h / (4.2 * K))
    for i in range(nlines):
        y0 = (i + rng.uniform(.2, .8)) * h / nlines
        xsamp = np.arange(0, Wd, 3 * K)
        f1, f2 = rng.uniform(.002, .006) / K, rng.uniform(.01, .02) / K
        y = y0 + np.sin(xsamp * f1 + rng.uniform(0, 6)) * 2.2 * K + np.sin(xsamp * f2 + rng.uniform(0, 6)) * .8 * K
        for kx, ky, kr in kn:
            sgn = 1 if y0 > ky else -1
            y += sgn * kr * 1.5 * np.exp(-((xsamp - kx) / (kr * 2.6)) ** 2) * np.exp(-abs(y0 - ky) / (kr * 2.2))
        w = rng.choice([1, 1, 2, 2, 3]) * K * .6
        a = int(rng.uniform(110, 230))
        seg_on = True; start = 0
        pts = list(zip(xsamp, y))
        # break into dashes randomly
        cur = [pts[0]]
        for p in pts[1:]:
            if rng.random() < .015: seg_on = not seg_on
            if seg_on: cur.append(p)
            else:
                if len(cur) > 1: gd.line(cur, fill=INK + (a,), width=max(1, int(w)))
                cur = [p]
        if len(cur) > 1: gd.line(cur, fill=INK + (a,), width=max(1, int(w)))
    for kx, ky, kr in kn:
        for j, s in enumerate((1.0, .72, .45)):
            gd.ellipse([kx - kr * 1.5 * s, ky - kr * s, kx + kr * 1.5 * s, ky + kr * s], outline=INK + (230,), width=int(1.6 * K))
        gd.ellipse([kx - kr * .45, ky - kr * .3, kx + kr * .45, ky + kr * .3], fill=(60, 44, 28, 255))
    # crack
    if rng.random() < .8:
        cx = rng.uniform(.25, .75) * Wd; cy = rng.uniform(.25, .75) * h; L2 = rng.uniform(.15, .35) * Wd
        xs2 = np.linspace(cx, cx + L2, 40); ys2 = cy + np.cumsum(rng.normal(0, .8 * K, 40))
        gd.line(list(zip(xs2, ys2)), fill=INK + (255,), width=int(2.2 * K))
        gd.line(list(zip(xs2, ys2 + 2 * K)), fill=(250, 240, 215, 120), width=int(1 * K))
    gl.putalpha(Image.fromarray(np.minimum(np.asarray(gl)[..., 3], np.asarray(fmask)).astype(np.uint8)))
    im.alpha_composite(gl)
    # side-face hatching
    hl = Image.new('RGBA', im.size, (0, 0, 0, 0)); hd = ImageDraw.Draw(hl)
    for x in range(0, Wd, int(5 * K)):
        hd.line([(x, h + 2 * K), (x - 4 * K, Ht)], fill=INK + (120,), width=int(1 * K))
    smask = Image.fromarray((side * 255).astype(np.uint8))
    hl.putalpha(Image.fromarray(np.minimum(np.asarray(hl)[..., 3], np.asarray(smask)).astype(np.uint8)))
    im.alpha_composite(hl)

    # ---- age: grime, water stains, rot, mould, worm holes, paint chips, gouges ----
    arr = np.asarray(im).astype(float); rgbA = arr[..., :3]
    reg = face | side
    endp = 1 - np.clip(np.minimum(xs, Wd - xs) / (170 * K), 0, 1)
    botp = np.clip((ys - h * .35) / (h * .65), 0, 1) * face
    if paint is not None:
        pm = ((fpn(rng, Ht, Wd, 7 * K) + fpn(rng, Ht, Wd, 1.6 * K) * .5) > paint_thr) & (fpn(rng, Ht, Wd, 30 * K) > (-.2 if paint_thr > 0 else -9))
        pm &= face
        ptx = np.array(paint, float)[None, None, :] * (1 + fpn(rng, Ht, Wd, 4 * K)[..., None] * .08)
        rgbA = np.where(pm[..., None], rgbA * .5 + ptx * .5, rgbA)
        edge_ = pm ^ ndi.binary_erosion(pm, iterations=K)
        rgbA = blend(rgbA, (30, 22, 14), edge_ * .6)
    rgbA = tide_stains(rgbA, face, rng, K, n=3, scale=26, dark=(86, 62, 36))
    rgbA = rgbA * (1 - (np.clip(fpn(rng, Ht, Wd, 26 * K) * .5 + .45, 0, 1) * .3 * rot)[..., None])
    rgbA = blend(rgbA, (62, 46, 28), (endp ** 2 * .5 * rot) * reg)
    rgbA = blend(rgbA, (56, 42, 26), botp * .3 * rot)
    rgbA = colonies(rgbA, face, rng, K, n=int(Wd / (34 * K) * rot), rmin=3, rmax=17, bias=endp * .9 + botp * .5,
                    cols=((46, 48, 28), (30, 40, 22), (98, 112, 58), (220, 222, 192)))
    rgbA = black_mold(rgbA, face, rng, K, clusters=int(4 * rot) + 1, size=9)
    wy, wx = np.nonzero(face)
    for _ in range(int(3 * rot)):
        i = rng.integers(len(wy)); cy, cx = wy[i], wx[i]
        for _ in range(rng.integers(5, 12)):
            hy, hx = int(cy + rng.normal(0, 9 * K)), int(cx + rng.normal(0, 14 * K))
            if 0 <= hy < Ht and 0 <= hx < Wd and face[hy, hx]:
                rr_ = rng.uniform(1, 2.2) * K
                yy0, xx0 = np.ogrid[-hy:Ht - hy, -hx:Wd - hx]
                dd = yy0 * yy0 + xx0 * xx0
                rgbA[(dd < (rr_ * 1.8) ** 2) & face] *= .82
                rgbA[(dd < rr_ ** 2) & face] = (16, 12, 8)
    rgbA = specks(rgbA, face, rng, K, density=.0015, color=(24, 18, 12), amt=.7)
    im = Image.fromarray(np.dstack([np.clip(rgbA, 0, 255), arr[..., 3]]).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    if gouge:
        gx = rng.uniform(.3, .7) * Wd; gy = rng.uniform(.15, .3) * h; ang = rng.uniform(.25, .6)
        for k in range(4):
            ox, oy = gx + k * 11 * K, gy + k * 2 * K
            L2 = rng.uniform(.55, .8) * h / np.sin(ang + .9)
            pts = [(ox + np.cos(ang + .9) * t + rng.normal(0, .7 * K), oy + np.sin(ang + .9) * t + rng.normal(0, .7 * K)) for t in np.linspace(0, L2, 14)]
            d.line(pts, fill=(18, 12, 8, 255), width=int(3.4 * K))
            d.line([(px + 1.6 * K, py) for px, py in pts], fill=(236, 222, 186, 210), width=int(1.3 * K))
    # edge shading: darken face near bottom & ends
    a = np.asarray(im).astype(float)
    dist_b = np.clip((h - ys) / (14 * K), 0, 1)
    shade = .82 + .18 * dist_b
    lit = np.clip(1 + .06 * (1 - np.clip(ys / (10 * K), 0, 1)), 1, 1.06)
    a[..., :3] *= np.where(face[..., None], (shade * lit)[..., None], 1)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    # nails
    if nails:
        for nx in (rng.uniform(26, 40) * K, Wd - rng.uniform(26, 40) * K):
            for ny in (h * .3, h * .7):
                nx2 = nx + rng.normal(0, 3 * K); r = 6.5 * K
                st = Image.new('RGBA', im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
                Ls = rng.uniform(3.5, 7) * r
                for j in range(14):
                    tt = j / 14; yy_ = ny + tt * Ls; ww_ = r * (1.05 - .6 * tt)
                    sd.ellipse([nx2 - ww_ + rng.normal(0, .8 * K), yy_ - ww_ * .5, nx2 + ww_, yy_ + ww_ * .5], fill=(128, 58, 22, int(150 * (1 - tt))))
                st = st.filter(ImageFilter.GaussianBlur(1.8 * K)); im.alpha_composite(st)
                d.ellipse([nx2 - r, ny - r, nx2 + r, ny + r], fill=(92, 50, 26, 255), outline=INK + (255,), width=int(2 * K))
                d.arc([nx2 - r * .65, ny - r * .65, nx2 + r * .65, ny + r * .65], 190, 300, fill=(200, 190, 170, 255), width=int(1.6 * K))
                d.line([(nx2 - r * .5, ny), (nx2 + r * .5, ny)], fill=INK + (200,), width=int(1 * K))
    # outlines: trace mask edges thick
    m = (face | side).astype(np.uint8) * 255
    mi = Image.fromarray(m)
    edge = np.asarray(mi.filter(ImageFilter.MaxFilter(7 if K == 2 else 5))).astype(int) - np.asarray(mi.filter(ImageFilter.MinFilter(5 if K == 2 else 3))).astype(int)
    edge = np.clip(edge, 0, 255).astype(np.uint8)
    # seam between face and side
    seam = np.zeros_like(edge); seam[h - 2 * K:h + 1 * K, :] = 255; seam = np.minimum(seam, m)
    ink = Image.new('RGBA', im.size, INK + (255,))
    al = np.maximum(edge, seam)
    ink.putalpha(Image.fromarray(al))
    base_al = Image.fromarray(np.maximum(np.asarray(im)[..., 3], al))
    im.alpha_composite(ink)
    im.putalpha(base_al)
    return im

if __name__ == '__main__':
    specs = [(900, 80, 14, (True, True), 1, None, True), (960, 82, 14, (True, False), 2, None, False), (920, 78, 14, (False, True), 1, None, True), (880, 80, 14, (True, True), 1, (196, 146, 42), False)]
    for i, (L, H, T, br, kn, pt, gg) in enumerate(specs, 1):
        im = board(L, H, T, broken=br, knots=kn, paint=pt, gouge=gg, base=(178 + i * 3, 158 + i * 2, 120), rot=1.25)
        im.save(f'{OUT}/plank{i}.webp', 'WEBP', quality=88, method=6)
        print('plank', i, im.size)

    # ---- window frame (760 x 680) ----
    FW, FH = 760, 680
    fr = Image.new('RGBA', (FW * K, FH * K), (0, 0, 0, 0))
    topb = board(FW, 56, 10, broken=(False, False), nails=False, knots=1, base=(182, 164, 128), rot=1.5)
    fr.alpha_composite(topb, (0, 0))
    jl = board(FH - 56 - 60, 52, 8, broken=(False, False), nails=False, knots=1, base=(178, 160, 124), rot=1.6).rotate(90, expand=True)
    jr = board(FH - 56 - 60, 52, 8, broken=(False, False), nails=False, knots=1, base=(178, 160, 124), rot=1.6).rotate(-90, expand=True)
    fr.alpha_composite(jl, (0, 56 * K)); fr.alpha_composite(jr, (FW * K - jr.width, 56 * K))
    sill = board(FW, 62, 16, broken=(False, False), nails=False, knots=1, base=(186, 168, 132), rot=1.8)
    fr.alpha_composite(sill, (0, (FH - 78) * K))
    d = ImageDraw.Draw(fr)
    ox0, oy0, ox1, oy1 = 60 * K, 64 * K, (FW - 60) * K, (FH - 78) * K
    # inner bevel shadow
    sh = Image.new('RGBA', fr.size, (0, 0, 0, 0)); sdd = ImageDraw.Draw(sh)
    sdd.rectangle([ox0, oy0, ox1, oy0 + 14 * K], fill=(0, 0, 0, 170)); sdd.rectangle([ox0, oy0, ox0 + 10 * K, oy1], fill=(0, 0, 0, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(5 * K)); fr.alpha_composite(sh)
    # glass shards
    def shard(pts, glare=True):
        g = Image.new('RGBA', fr.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.polygon(pts, fill=(222, 228, 220, 120))
        gd.line(pts + [pts[0]], fill=INK + (255,), width=int(2.6 * K), joint='curve')
        if glare:
            p0, p1 = np.array(pts[0]), np.array(pts[1]); c = np.mean(pts, 0)
            a0 = c + (p0 - c) * .5; a1 = c + (p1 - c) * .35
            gd.line([tuple(a0), tuple(a1)], fill=(255, 255, 255, 220), width=int(2 * K))
        fr.alpha_composite(g)
    S = lambda *p: [(x * K, y * K) for x, y in p]
    shard(S((60, 64), (178, 64), (122, 100), (96, 92), (84, 150), (60, 210)))
    shard(S((700, 64), (612, 64), (650, 96), (676, 132), (688, 118), (700, 178)))
    shard(S((60, 602), (60, 520), (82, 560), (104, 548), (128, 602)))
    shard(S((700, 602), (640, 602), (668, 580), (700, 540)))
    # claw gouges on right jamb and top board
    def gouge(x, y, ang, L, n=3, gap=9):
        for i in range(n):
            ox = x + np.cos(ang + 1.57) * gap * i; oy = y + np.sin(ang + 1.57) * gap * i
            pts = [(ox + np.cos(ang) * t + rng.normal(0, .8), oy + np.sin(ang) * t + rng.normal(0, .8)) for t in np.linspace(0, L * (1 - .12 * i), 12)]
            d.line([(px * K, py * K) for px, py in pts], fill=INK + (255,), width=int(3.2 * K))
            d.line([((px + 1.5) * K, (py + 1.5) * K) for px, py in pts], fill=(245, 236, 214, 200), width=int(1.2 * K))
    gouge(712, 180, 1.25, 120); gouge(20, 300, 1.4, 90); gouge(280, 14, .12, 110, gap=8)
    fr.save(f'{OUT}/frame.webp', 'WEBP', quality=88, method=6)
    print('frame', fr.size)

    # ---- worn paint mask ----
    M = 512
    m = np.ones((M, M)) * 255
    holes = periodic_noise(M, M, 2.5) > 1.55
    m[holes] = 0
    specks = rng.random((M, M)) < .012; m[specks] = 0
    mi = Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7))
    md = ImageDraw.Draw(mi)
    for _ in range(14):
        x, y = rng.uniform(0, M, 2); L2 = rng.uniform(20, 90); a = rng.uniform(-.3, .3)
        md.line([(x, y), (x + np.cos(a) * L2, y + np.sin(a) * L2)], fill=0, width=int(rng.integers(1, 3)))
    rgba = Image.new('RGBA', (M, M), (255, 255, 255, 255)); rgba.putalpha(mi)
    rgba.save(f'{OUT}/paint-mask.png')
    print('mask ok')

