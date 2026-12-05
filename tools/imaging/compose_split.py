import os
WORK = os.environ.get('FC_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'work'))  # raw photos + renders (not in the repo)
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from stylize import stylize, gradmap
from fx import pnoise, blend
from gym_bg import gym_bg
OUT = os.path.join(WORK, 'split')
rng = np.random.default_rng(21)
SPLIT = 335
photo = np.asarray(Image.open(os.path.join(WORK, 'hero3/model-cut.png')).convert('RGBA').crop((29, 0, 726, 1024))).astype(np.float32)
graw = np.asarray(Image.open(f'{OUT}/gym_raw.png').convert('RGBA')).astype(np.float32)
street = stylize(photo)
street = gradmap(street, [(0, (16, 10, 8)), (.3, (72, 40, 24)), (.62, (178, 122, 56)), (1, (244, 232, 206))], .26)
gym = stylize(graw)
gl = np.asarray(Image.open(f'{OUT}/gym_layer.png').convert('RGBA')).astype(np.float32)
a_ = gl[..., 3:4] / 255
gym[..., :3] = gym[..., :3] * (1 - a_) + gl[..., :3] * a_; gym[..., 3] = np.maximum(gym[..., 3], gl[..., 3])
gym = gradmap(gym, [(0, (6, 7, 9)), (.3, (38, 44, 52)), (.65, (142, 152, 162)), (1, (238, 240, 240))], .42)
# crimson rim light on the gym figure's right edges
al = gym[..., 3] / 255
dx = al - np.roll(al, 5, axis=1)
rim = np.clip(cv2.GaussianBlur(np.clip(-dx, 0, 1), (0, 0), 2.5) * 1.6, 0, 1) * al
gym[..., :3] = np.clip(gym[..., :3] + rim[..., None] * np.array([170, 36, 26]), 0, 255)
# warm rim on the street figure's left edges
al2 = street[..., 3] / 255
dx2 = al2 - np.roll(al2, -5, axis=1)
rim2 = np.clip(cv2.GaussianBlur(np.clip(-dx2, 0, 1), (0, 0), 2.5) * 1.4, 0, 1) * al2
street[..., :3] = np.clip(street[..., :3] + rim2[..., None] * np.array([150, 104, 30]), 0, 255)
Image.fromarray(np.clip(street, 0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/fig_street.png')
Image.fromarray(np.clip(gym, 0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/fig_gym.png')

def over(dst, src_rgba, x, y):
    """alpha-composite float RGBA src onto float RGB dst at (x, y)"""
    h, w = src_rgba.shape[:2]; H, W = dst.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    s = src_rgba[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[..., 3:4] / 255
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - a) + s[..., :3] * a

def resize_rgba(arr, w, h):
    return np.asarray(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA').resize((w, h), Image.LANCZOS)).astype(np.float32)

def tear_profile(n, rng, amp):
    w = np.cumsum(rng.standard_normal(n)) * .9; w -= np.linspace(0, 1, n) * w[-1]
    w = np.convolve(w, np.ones(9) / 9, 'same'); w = w / (np.abs(w).max() + 1e-9) * amp
    spikes = (rng.random(n) < .03) * rng.normal(0, amp * .9, n)
    return w + np.convolve(spikes, np.ones(5) / 5, 'same') + rng.normal(0, amp * .12, n)

def compose(Wd, Ht, street_bg, gym_bg_img, fig_scale, fig_x, fig_y, tear_x, gym_off=(4, -8), fibers=1.0, K=1):
    left = street_bg.copy(); right = gym_bg_img.copy()
    fw, fh = int(697 * fig_scale), int(1024 * fig_scale)
    over(left, resize_rgba(street, fw, fh), fig_x, fig_y)
    over(right, resize_rgba(gym, fw, fh), fig_x + gym_off[0], fig_y + gym_off[1])
    prof = tear_x + tear_profile(Ht, rng, 6 * K)
    xx = np.arange(Wd)[None, :]
    gap = 2.2 * K
    lm = (xx < prof[:, None] - gap).astype(np.float32); rm = (xx > prof[:, None] + gap).astype(np.float32)
    out = np.zeros((Ht, Wd, 3), np.float32) + np.array([7, 6, 6])
    out = out * (1 - lm[..., None]) + left * lm[..., None]
    out = out * (1 - rm[..., None]) + right * rm[..., None]
    # lifted-paper shadow on the gym side
    sh = np.clip(1 - (xx - (prof[:, None] + gap)) / (10 * K), 0, 1) * rm
    out *= (1 - sh * .45)[..., None]
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(img)
    # torn paper fibres on both edges
    for y in range(0, Ht, max(1, int(2 / fibers))):
        for side in (-1, 1):
            if rng.random() < .55:
                x0 = prof[y] + side * gap; L = rng.uniform(1.5, 6) * K
                ang = rng.normal(0, .5) + (0 if side > 0 else np.pi)
                d.line([(x0, y), (x0 + np.cos(ang) * L, y + np.sin(ang) * L)], fill=(232, 222, 198, int(rng.uniform(120, 230))), width=1)
    arr = np.asarray(img).astype(np.float32)[..., :3]
    # unify: paper grain + soft vignette
    grain = pnoise(rng, Ht, Wd, 1.2 * K) * .04 + rng.standard_normal((Ht, Wd)) * .02
    arr *= (1 + grain[..., None])
    yy, xx2 = np.mgrid[0:Ht, 0:Wd].astype(np.float32)
    vig = np.clip(np.hypot((xx2 - Wd / 2) / (Wd * .62), (yy - Ht * .45) / (Ht * .7)), 0, 1.4)
    arr *= (1 - np.clip(vig - .6, 0, 1) * .75)[..., None]
    return np.clip(arr, 0, 255)

wall = np.asarray(Image.open(os.path.join(WORK, 'hero2/wall-bare.webp')).convert('RGB')).astype(np.float32)
# ---------- desktop 1440 x 900 at 1.5x ----------
K = 1.5; Wd, Ht = int(1440 * K), int(900 * K)
st_bg = np.asarray(Image.fromarray(wall.astype(np.uint8)).resize((Wd, Ht), Image.LANCZOS)).astype(np.float32)
g = gym_bg(720, 900, 2)
g_img = np.asarray(Image.fromarray(g.astype(np.uint8)).resize((int(720 * K), Ht), Image.LANCZOS)).astype(np.float32)
gy_bg = np.zeros((Ht, Wd, 3), np.float32); gy_bg[:, int(720 * K):] = g_img; gy_bg[:, :int(720 * K)] = g_img[:, :1].mean(axis=1, keepdims=True)
fs = .84 * K
desk = compose(Wd, Ht, st_bg, gy_bg, fs, int(720 * K - 335 * fs), int(40 * K), 720 * K, gym_off=(int(4 * K), int(-8 * K)), K=K)
Image.fromarray(desk.astype(np.uint8)).save(f'{OUT}/hero-split.webp', 'WEBP', quality=88, method=6)
# ---------- mobile 390 x 640 art at 2x ----------
K = 2; Wd, Ht = 390 * K, 640 * K
m_wall = np.asarray(Image.fromarray(wall.astype(np.uint8)).resize((int(1440 * .94 * K), int(900 * .94 * K)), Image.LANCZOS)).astype(np.float32)
st_bg = m_wall[:Ht, 300 * K:300 * K + Wd].copy()
# keep LET US OUT small at the top-left
let = np.asarray(Image.fromarray(wall.astype(np.uint8)).crop((50, 455, 260, 630)).resize((int(210 * .62 * K), int(175 * .62 * K)), Image.LANCZOS)).astype(np.float32)
lh, lw = let.shape[:2]
yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)
fm = np.clip(1.6 - np.hypot((xx - lw / 2) / (lw / 2), (yy - lh / 2) / (lh / 2)) * 1.4, 0, 1)[..., None]
oy, ox = 18 * K, 8 * K
st_bg[oy:oy + lh, ox:ox + lw] = st_bg[oy:oy + lh, ox:ox + lw] * (1 - fm) + let * fm
gm = np.asarray(Image.fromarray(g.astype(np.uint8)).resize((int(720 * .94 * K), int(900 * .94 * K)), Image.LANCZOS)).astype(np.float32)
gy_bg = gm[:Ht, 250 * K:250 * K + Wd].copy()
fs = .55 * K
mob = compose(Wd, Ht, st_bg, gy_bg, fs, int(195 * K - 335 * fs), int(78 * K), 195 * K, gym_off=(int(3 * K), int(-6 * K)), K=K)
Image.fromarray(mob.astype(np.uint8)).save(f'{OUT}/hero-split-m.webp', 'WEBP', quality=88, method=6)
print('ok', desk.shape, mob.shape)
