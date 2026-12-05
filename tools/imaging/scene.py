import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from fx import pnoise, blend
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def studio_wall(w, h, rng, tone=(46, 47, 49)):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n = pnoise(rng, h, w, w / 9) * .07 + pnoise(rng, h, w, w / 60) * .035 + rng.standard_normal((h, w)) * .012
    rgb = np.array(tone, np.float32)[None, None, :] * (1 + n[..., None])
    key = np.exp(-(((xx - w * .38) / (w * .7)) ** 2 + ((yy - h * .28) / (h * .75)) ** 2))
    rgb *= (.62 + .55 * key)[..., None]
    floor = np.clip((yy - h * .86) / (h * .14), 0, 1)
    rgb *= (1 - floor * .35)[..., None]
    return rgb
def paste(dst, img, x, y, shadow=None):
    """dst float RGB; img PIL RGBA; optional soft drop shadow (dx, dy, blur, alpha)"""
    H, W = dst.shape[:2]
    if shadow:
        dx, dy, bl, op = shadow
        a = np.asarray(img)[..., 3].astype(np.float32) / 255
        pad = int(bl * 3)
        sh = np.zeros((a.shape[0] + 2 * pad, a.shape[1] + 2 * pad), np.float32); sh[pad:-pad, pad:-pad] = a
        sh = cv2.GaussianBlur(sh, (0, 0), bl) * op
        sx, sy = x + dx - pad, y + dy - pad
        x0, y0, x1, y1 = max(0, sx), max(0, sy), min(W, sx + sh.shape[1]), min(H, sy + sh.shape[0])
        if x1 > x0 and y1 > y0:
            s = sh[y0 - sy:y1 - sy, x0 - sx:x1 - sx]; dst[y0:y1, x0:x1] *= (1 - s)[..., None]
    arr = np.asarray(img).astype(np.float32); h, w = arr.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    s = arr[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[..., 3:4] / 255
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - a) + s[..., :3] * a
def barbell(w, y, d, K):
    """chrome bar across the top: returns RGBA layer"""
    img = Image.new('RGBA', (w, int(y + 60 * K)), (0, 0, 0, 0)); a = np.zeros((img.height, w, 4), np.float32)
    r = 14 * K
    prof = [(-1, 60), (-.75, 120), (-.45, 230), (-.3, 250), (-.1, 170), (.2, 110), (.6, 70), (1, 40)]
    for yy in range(int(y - r), int(y + r)):
        t = (yy - y) / r; v = np.interp(t, [p for p, _ in prof], [c for _, c in prof])
        a[yy, :, :3] = (v, v + 2, v + 6); a[yy, :, 3] = 255
    # knurling on the middle section
    xs = np.arange(w); kn = ((np.sin(xs * .9 / K) > .3) ^ (np.sin(xs * .9 / K + 1.6) > .3)).astype(np.float32)
    zone = (xs > w * .1) & (xs < w * .9)
    for yy in range(int(y - r * .5), int(y + r * .6)):
        a[yy, zone, :3] *= (1 - kn[zone] * .25)[:, None]
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    dr = ImageDraw.Draw(out)
    # sleeve + collar at the right end
    sx = int(w * .9)
    for i, (x0, x1, rr) in enumerate(((sx, sx + 26 * K, 26), (sx + 26 * K, w, 21))):
        for yy in range(int(y - rr * K), int(y + rr * K)):
            t = (yy - y) / (rr * K); v = np.interp(t, [p for p, _ in prof], [c for _, c in prof]) * (1.05 if i == 0 else .95)
            dr.line([(x0, yy), (x1, yy)], fill=(int(v), int(v + 2), int(v + 6), 255))
    return out
def hook(K, length, color=(150, 150, 154)):
    """chrome wire hanger hook, top at (24K, 0), bottom centred at (24K, length)"""
    img = Image.new('RGBA', (int(50 * K), int(length)), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    c = 24 * K
    d.arc([c - 16 * K, 0, c + 16 * K, 32 * K], 180, 380, fill=(40, 40, 42, 255), width=int(5 * K))
    d.arc([c - 16 * K, 0, c + 16 * K, 32 * K], 190, 370, fill=color + (255,), width=int(3 * K))
    d.line([(c + 15 * K, 18 * K), (c, 36 * K), (c, length)], fill=(40, 40, 42, 255), width=int(5 * K))
    d.line([(c + 15 * K, 18 * K), (c, 36 * K), (c, length)], fill=color + (255,), width=int(3 * K))
    d.line([(c - K, 38 * K), (c - K, length)], fill=(225, 225, 228, 255), width=max(1, int(K * .8)))
    return img
def wood_box(w, h, K, rng, stencil='FILTHY CASUAL'):
    """plywood plyo box: front face + top face; returns RGBA"""
    top = int(34 * K); img = np.zeros((h + top, w, 4), np.float32)
    yy, xx = np.mgrid[0:h + top, 0:w].astype(np.float32)
    grain = pnoise(rng, h + top, w, 6 * K) * .5 + np.sin(xx / (3 * K) + pnoise(rng, h + top, w, 30 * K) * 4) * .25
    base = np.array([148, 112, 74], np.float32)
    col = base[None, None, :] * (1 + grain[..., None] * .09)
    col *= (1 + pnoise(rng, h + top, w, 40 * K)[..., None] * .06)
    face = yy >= top
    col[face] *= (.86 - .18 * ((yy[face] - top) / h))[..., None] if False else 1
    shade = np.where(face, .82 - .22 * (yy - top) / h, 1.05)
    col *= shade[..., None]
    # top face is a parallelogram (perspective)
    inset = 22 * K
    topmask = (yy < top) & (xx > inset * (1 - yy / top)) & (xx < w - inset * (yy / top))
    mask = face | topmask
    img[..., :3] = col; img[..., 3] = mask * 255
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(out)
    d.line([(0, top), (w, top)], fill=(196, 160, 112, 255), width=int(2 * K))
    for x0 in (int(6 * K), w - int(6 * K)): d.line([(x0, top), (x0, h + top)], fill=(112, 82, 52, 255), width=int(2 * K))
    # handhold slot
    d.rounded_rectangle([w * .4, top + h * .12, w * .6, top + h * .12 + 20 * K], radius=10 * K, fill=(30, 22, 16, 255))
    # stencilled brand in worn black paint
    f = ImageFont.truetype(ANTON, int(h * .26)); tw = d.textlength(stencil, font=f)
    st = Image.new('L', out.size, 0); sd = ImageDraw.Draw(st); sd.text(((w - tw) / 2, top + h * .44), stencil, font=f, fill=235)
    sa = np.asarray(st).astype(np.float32) / 255
    wear = np.clip(pnoise(rng, *sa.shape, 2 * K) * .7 + .65, 0, 1) * (rng.random(sa.shape) > .08)
    o = np.asarray(out).astype(np.float32); al = sa * wear * .85
    o[..., :3] = o[..., :3] * (1 - al[..., None]) + np.array([16, 12, 10]) * al[..., None]
    return Image.fromarray(o.astype(np.uint8), 'RGBA')
def straps(K, rng, length=260):
    """black lifting strap draped vertically, cream stitching + crimson tag"""
    w = int(56 * K); h = int(length * K); img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([4 * K, 0, w - 4 * K, h], radius=6 * K, fill=(20, 19, 19, 255))
    for x in (11 * K, w - 11 * K):
        for y in range(0, h, int(9 * K)): d.line([(x, y), (x, y + 5 * K)], fill=(214, 200, 170, 255), width=max(1, int(1.2 * K)))
    d.rectangle([14 * K, h * .55, w - 14 * K, h * .55 + 30 * K], fill=(186, 38, 30, 255))
    d.rectangle([w * .5 - 7 * K, h * .55 + 8 * K, w * .5 + 7 * K, h * .55 + 22 * K], fill=(226, 164, 30, 255))
    a = np.asarray(img).astype(np.float32); xs = np.linspace(-1, 1, w)
    a[..., :3] *= (1 - np.abs(xs) ** 2 * .45)[None, :, None] * (1.08 - .2 * np.linspace(0, 1, h))[:, None, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
def shaker(K, h=170, body=(22, 21, 21)):
    w = int(74 * K); H = int(h * K); img = np.zeros((H, w, 4), np.float32)
    xs = np.linspace(-1, 1, w)
    light = .55 + .45 * np.exp(-((xs + .45) / .16) ** 2) + .25 * np.exp(-((xs - .55) / .2) ** 2)
    lid = int(42 * K)
    img[lid:, int(4 * K):w - int(4 * K), :3] = np.array(body, np.float32)[None, None, :] * light[int(4 * K):w - int(4 * K)][None, :, None] * 1.6
    img[lid:, int(4 * K):w - int(4 * K), 3] = 255
    img[:lid, int(10 * K):w - int(10 * K), :3] = np.array([16, 15, 15], np.float32) * light[int(10 * K):w - int(10 * K)][None, :, None] * 1.8
    img[:lid, int(10 * K):w - int(10 * K), 3] = 255
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(out)
    d.rectangle([w * .5 - 13 * K, H * .5, w * .5, H * .5 + 16 * K], fill=(226, 164, 30, 255))
    d.rectangle([w * .5, H * .5, w * .5 + 13 * K, H * .5 + 16 * K], fill=(196, 42, 34, 255))
    d.ellipse([10 * K, -6 * K, w - 10 * K, 12 * K], fill=(44, 43, 43, 255))
    d.rectangle([w * .5 - 4 * K, -14 * K, w * .5 + 14 * K, 0], fill=(28, 27, 27, 255))
    for i in range(5): d.line([(w - 18 * K, lid + 20 * K + i * 14 * K), (w - 10 * K, lid + 20 * K + i * 14 * K)], fill=(110, 108, 104, 255), width=max(1, int(1.5 * K)))
    d.line([(int(14 * K), lid + 6 * K), (int(14 * K), H - 8 * K)], fill=(150, 150, 150, 140), width=int(2 * K))
    a = np.asarray(out).copy(); a[:, :, 3] = np.where(np.arange(H)[:, None] < 0, 0, a[:, :, 3]); return Image.fromarray(a, 'RGBA')
def finish(rgb, rng, vig=.55):
    h, w = rgb.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.clip(np.hypot((xx - w / 2) / (w * .62), (yy - h * .45) / (h * .66)), 0, 1.5)
    rgb = rgb * (1 - np.clip(v - .55, 0, 1) * vig)[..., None]
    rgb = rgb * (1 + rng.standard_normal((h, w))[..., None] * .018)
    return np.clip(rgb, 0, 255)
def grime_wall(rgb, rng, K, side='left'):
    """light brand grime on the studio wall: tide stains low down, black mold creeping from one top corner"""
    from fx import tide_stains, black_mold, specks
    h, w = rgb.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    low = yy > h * .55
    damp = np.clip(pnoise(rng, h, w, 70 * K) * .5 + .2, 0, 1) * np.clip((yy - h * .5) / (h * .5), 0, 1)
    rgb = rgb * (1 - damp * .22)[..., None]
    cx = 0 if side == 'left' else w
    corner = np.hypot(xx - cx, yy) < w * .28
    rgb = black_mold(rgb, corner, rng, K, clusters=9, size=18)
    rgb = specks(rgb, np.ones((h, w), bool), rng, K, density=.0006, color=(18, 16, 14), amt=.5)
    return rgb
def hanger_black(K, neck_w, drop):
    """black plastic hanger hook + neck piece; hook top at (neck_w/2, 0)"""
    w = int(neck_w); img = Image.new('RGBA', (w, int(drop + 26 * K)), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    c = w / 2
    d.arc([c - 14 * K, 0, c + 14 * K, 28 * K], 180, 380, fill=(18, 18, 19, 255), width=int(4 * K))
    d.line([(c + 13 * K, 15 * K), (c, 30 * K), (c, drop)], fill=(18, 18, 19, 255), width=int(4 * K))
    d.line([(c - K, 32 * K), (c - K, drop)], fill=(70, 70, 74, 255), width=max(1, int(K)))
    d.rounded_rectangle([c - 12 * K, drop - 4 * K, c + 12 * K, drop + 20 * K], radius=4 * K, fill=(16, 16, 17, 255))
    d.line([(c - 8 * K, drop), (c - 8 * K, drop + 16 * K)], fill=(62, 62, 66, 255), width=max(1, int(K)))
    return img
def clip_hanger(K, bar_w, drop):
    """trouser clip hanger: hook, horizontal bar, two clips"""
    w = int(bar_w); img = Image.new('RGBA', (w, int(drop + 34 * K)), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    c = w / 2
    d.arc([c - 14 * K, 0, c + 14 * K, 28 * K], 180, 380, fill=(150, 150, 154, 255), width=int(3 * K))
    d.line([(c + 13 * K, 15 * K), (c, 30 * K), (c, drop - 10 * K)], fill=(150, 150, 154, 255), width=int(3 * K))
    d.rounded_rectangle([0, drop - 12 * K, w, drop], radius=5 * K, fill=(20, 20, 21, 255))
    d.line([(4 * K, drop - 10 * K), (w - 4 * K, drop - 10 * K)], fill=(70, 70, 74, 255), width=max(1, int(K)))
    for x in (8 * K, w - 26 * K):
        d.rounded_rectangle([x, drop - 4 * K, x + 18 * K, drop + 30 * K], radius=3 * K, fill=(26, 26, 27, 255))
        d.line([(x + 4 * K, drop), (x + 4 * K, drop + 26 * K)], fill=(80, 80, 84, 255), width=max(1, int(K)))
    return img
def bottle(K, h=150, body=(214, 197, 162)):
    """squeeze water bottle, bone body, black cap, FC tile"""
    w = int(62 * K); H = int(h * K); img = np.zeros((H, w, 4), np.float32)
    xs = np.linspace(-1, 1, w); light = .62 + .38 * np.exp(-((xs + .4) / .18) ** 2) + .18 * np.exp(-((xs - .6) / .2) ** 2)
    cap = int(34 * K)
    rows = np.arange(H)
    for y in range(cap, H):
        t = (y - cap) / (H - cap); inset = int(3 * K + (6 * K if t > .97 else 0))
        img[y, inset:w - inset, :3] = np.array(body, np.float32) * light[inset:w - inset, None] * (1 - .14 * t)
        img[y, inset:w - inset, 3] = 255
    img[:cap, int(14 * K):w - int(14 * K), :3] = np.array([24, 23, 23], np.float32) * light[int(14 * K):w - int(14 * K), None] * 1.6
    img[:cap, int(14 * K):w - int(14 * K), 3] = 255
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(out)
    d.rounded_rectangle([w * .5 - 7 * K, -4 * K, w * .5 + 7 * K, 8 * K], radius=3 * K, fill=(16, 16, 16, 255))
    d.line([(4 * K, cap + 22 * K), (w - 4 * K, cap + 22 * K)], fill=(0, 0, 0, 60), width=int(2 * K))
    d.rectangle([w * .5 - 12 * K, H * .52, w * .5, H * .52 + 15 * K], fill=(226, 164, 30, 255))
    d.rectangle([w * .5, H * .52, w * .5 + 12 * K, H * .52 + 15 * K], fill=(196, 42, 34, 255))
    return out
