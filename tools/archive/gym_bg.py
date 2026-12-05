import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from fx import pnoise, blend, colonies, black_mold, specks
def gym_bg(Wd, Ht, K, seed=3):
    """underground gym in ink-print style; coords authored for a 720x900 panel, scaled by K"""
    rng = np.random.default_rng(seed)
    w, h = Wd * K, Ht * K
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    base = np.array([24, 27, 30], np.float32)
    n = pnoise(rng, h, w, 60 * K) * .18 + pnoise(rng, h, w, 14 * K) * .08 + rng.standard_normal((h, w)) * .025
    rgb = base[None, None, :] * (1 + n[..., None])
    # cage-light pool from above
    lx, ly = 420 * K, 40 * K
    pool = np.exp(-(((xx - lx) / (300 * K)) ** 2 + ((yy - ly - 260 * K) / (420 * K)) ** 2))
    rgb = rgb + pool[..., None] * np.array([46, 50, 54])
    # concrete form seams
    for x0 in (160, 380, 600):
        rgb[:, int(x0 * K):int(x0 * K) + K] *= .55
    for y0 in (260, 520):
        rgb[int(y0 * K):int(y0 * K) + K, :] *= .6
    # damp + mould low on the wall
    damp = np.clip((yy / h - .55) * 1.6, 0, 1) * np.clip(pnoise(rng, h, w, 40 * K) * .5 + .6, 0, 1)
    rgb = blend(rgb, (12, 16, 12), damp * .5)
    rgb = colonies(rgb, damp > .25, rng, K, n=40, rmin=2, rmax=10, bias=damp, cols=((10, 13, 9), (16, 22, 14), (46, 56, 34), (120, 128, 100)))
    # rubber floor
    floor = yy > 790 * K
    rgb[floor] = rgb[floor] * .45 + np.array([10, 10, 11]) * .55
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(img)
    S = lambda pts: [(x * K, y * K) for x, y in pts]
    INK = (6, 6, 7, 255)
    for x0 in range(-40, 760, 120): d.line(S([(x0, 790), (x0 - 60, 900)]), fill=(4, 4, 5, 255), width=2 * K)
    d.line(S([(0, 790), (720, 790)]), fill=INK, width=3 * K)
    d.line(S([(0, 846), (720, 846)]), fill=(4, 4, 5, 255), width=2 * K)
    # hanging cage lamp
    d.line(S([(420, 0), (420, 70)]), fill=INK, width=3 * K)
    d.polygon(S([(392, 70), (448, 70), (470, 104), (370, 104)]), fill=(34, 36, 38, 255), outline=INK, width=2 * K)
    d.ellipse(S([(404, 96), (436, 122)]), fill=(250, 246, 226, 255), outline=INK, width=2 * K)
    for x0 in (380, 400, 420, 440, 460): d.line(S([(x0, 104), (420 + (x0 - 420) * .6, 124)]), fill=INK, width=K)
    glow = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse(S([(360, 60), (480, 170)]), fill=(255, 240, 200, 80))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18 * K)))
    # squat rack
    for x0 in (470, 680):
        d.rectangle(S([(x0, 170), (x0 + 22, 790)]), fill=(30, 32, 35, 255), outline=INK, width=2 * K)
        d.line(S([(x0 + 4, 172), (x0 + 4, 788)]), fill=(70, 74, 78, 255), width=K)
        for y0 in range(200, 760, 26): d.ellipse(S([(x0 + 7, y0), (x0 + 15, y0 + 8)]), fill=(6, 6, 7, 255))
    d.rectangle(S([(462, 160), (712, 176)]), fill=(30, 32, 35, 255), outline=INK, width=2 * K)
    d.rectangle(S([(450, 560), (740, 572)]), fill=(36, 38, 41, 255), outline=INK, width=2 * K)
    # barbell racked, plates on the far end
    d.rectangle(S([(300, 418), (760, 430)]), fill=(140, 144, 148, 255), outline=INK, width=2 * K)
    d.line(S([(302, 421), (758, 421)]), fill=(220, 224, 226, 255), width=K)
    for (cx, r) in ((610, 120), (636, 120), (662, 92)):
        d.ellipse(S([(cx - 14, 424 - r), (cx + 14, 424 + r)]), fill=(24, 25, 27, 255), outline=INK, width=2 * K)
        d.ellipse(S([(cx - 9, 424 - r * .7), (cx + 9, 424 + r * .7)]), outline=(58, 60, 64, 255), width=K)
        d.line(S([(cx - 10, 424 - r * .9), (cx - 10, 424 + r * .9)]), fill=(80, 84, 88, 255), width=K)
    # plates leaning on the wall + dumbbell
    for (cx, cy, r, c) in ((70, 720, 72, (28, 29, 31)), (120, 734, 58, (40, 30, 28)), (165, 748, 44, (30, 31, 33))):
        d.ellipse(S([(cx - r * .32, cy - r), (cx + r * .32, cy + r)]), fill=c + (255,), outline=INK, width=2 * K)
        d.ellipse(S([(cx - r * .1, cy - r * .2), (cx + r * .1, cy + r * .2)]), fill=(8, 8, 9, 255))
    d.rectangle(S([(250, 812), (330, 822)]), fill=(120, 124, 128, 255), outline=INK, width=2 * K)
    for x0 in (236, 330):
        d.rounded_rectangle(S([(x0, 798), (x0 + 16, 836)]), radius=4 * K, fill=(26, 27, 29, 255), outline=INK, width=2 * K)
    # chalk handprints + dust
    for (cx, cy) in ((560, 300), (594, 340)):
        ch = Image.new('RGBA', img.size, (0, 0, 0, 0)); cd = ImageDraw.Draw(ch)
        cd.ellipse(S([(cx - 16, cy - 10), (cx + 16, cy + 18)]), fill=(232, 232, 226, 120))
        for k in range(5): cd.line(S([(cx - 14 + k * 7, cy - 8), (cx - 18 + k * 8, cy - 34 + abs(k - 2) * 5)]), fill=(232, 232, 226, 110), width=5 * K)
        img.alpha_composite(ch.filter(ImageFilter.GaussianBlur(2.2 * K)))
    arr = np.asarray(img).astype(np.float32)
    rgb = arr[..., :3]
    chalk = (rng.random((h, w)) < .0012) & (yy > 760 * K)
    rgb = blend(rgb, (220, 222, 216), cv2.dilate(chalk.astype(np.uint8), np.ones((K, K), np.uint8)).astype(np.float32) * .7)
    # halftone over the darks for print feel
    u = (xx * .707 + yy * .707) / (4.2 * K); v = (-xx * .707 + yy * .707) / (4.2 * K)
    dist = np.sqrt((u - np.round(u)) ** 2 + (v - np.round(v)) ** 2)
    lum = rgb @ np.array([.299, .587, .114], np.float32) / 255
    dots = dist < np.sqrt(np.clip((.25 - lum) / .25, 0, 1)) * .45
    rgb *= (1 - dots * .25)[..., None]
    return np.clip(rgb, 0, 255)
