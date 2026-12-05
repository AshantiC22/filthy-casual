"""Straight, symmetric flat-lay renders of the Signature Tee in any colourway, with the real logo printed on.
Fabric detail is the high-pass of real black cotton sampled from the product photo, so it reads as cloth, not CG."""
import os
WORK = os.environ.get('FC_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'work'))  # raw photos + renders (not in the repo)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
W, H = 1000, 1250
rng = np.random.default_rng(11)

def mirror(left):  # left-half points (x <= 500) -> full outline, clockwise from neck
    right = [(W - x, y) for x, y in reversed(left)]
    return left + right

# left half of the oversized tee, from centre-neck round the left side to centre-hem
def outline(back):
    neck_drop = 22 if back else 70
    pts = [(500, 214 + neck_drop)]
    for t in np.linspace(0, 1, 12)[1:]:  # neckline curve to the neck side point
        x = 500 - 108 * np.sin(t * np.pi / 2); y = 214 + neck_drop * np.cos(t * np.pi / 2) ** 1.6
        pts.append((x, y))
    pts += [(392, 214), (300, 236), (165, 282), (122, 352), (86, 432), (58, 500), (148, 576), (198, 532),
            (198, 720), (196, 900), (192, 1074)]
    pts += [(500 - (500 - 192) * (1 - t), 1074 + 10 * np.sin(t * np.pi / 2)) for t in np.linspace(0, 1, 8)[1:]]
    left = [(x, y) for x, y in pts]
    return [(float(x), float(y)) for x, y in left[:1]] + mirror(left[1:])[:-1] if False else left

ARM = [(322, 224), (326, 262), (324, 304), (316, 344), (300, 384), (278, 416), (250, 440), (222, 454), (204, 460)]   # left armhole, shoulder -> underarm
def outline_tank(back):
    neck_drop = 22 if back else 62
    pts = [(500, 214 + neck_drop)]
    for t in np.linspace(0, 1, 12)[1:]:
        x = 500 - 100 * np.sin(t * np.pi / 2); y = 214 + neck_drop * np.cos(t * np.pi / 2) ** 1.6
        pts.append((x, y))
    pts += [(400, 214)] + ARM + [(202, 560), (202, 820), (204, 1074)]
    pts += [(500 - (500 - 210) * (1 - t), 1074 + 10 * np.sin(t * np.pi / 2)) for t in np.linspace(0, 1, 8)[1:]]
    return [(float(x), float(y)) for x, y in pts]

def full_poly(back, kind='tee'):
    left = outline_tank(back) if kind == 'tank' else outline(back)
    # left goes: centre-neck -> neck side -> shoulder -> sleeve -> side -> hem -> centre-hem
    right = [(W - x, y) for x, y in reversed(left[1:-1])]
    return left + right

def fabric_detail():
    """synthetic cotton jersey: fine grain + faint vertical knit + soft mottling (no tiling, so no repeating pattern)"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    grain = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), .7)
    grain /= grain.std() + 1e-6
    knit = np.sin(xx * 2.3 + cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 3) * 2.5)
    mott = cv2.GaussianBlur(rng.standard_normal((H // 8, W // 8)).astype(np.float32), (0, 0), 3)
    mott = cv2.resize(mott / (mott.std() + 1e-6), (W, H), interpolation=cv2.INTER_CUBIC)
    d = grain * .75 + knit * .35 + mott * .5
    return d / (d.std() + 1e-6)

DETAIL = fabric_detail()

def acid_wash(seed):
    r = np.random.default_rng(seed)
    def field(div, blur):
        f = cv2.GaussianBlur(r.standard_normal((H // div, W // div)).astype(np.float32), (0, 0), blur)
        return cv2.resize(f / (f.std() + 1e-6), (W, H), interpolation=cv2.INTER_CUBIC)
    cloud = field(6, 2.2)                        # soft patches
    marb = np.abs(np.sin(field(6, 2.0) * 3.1))   # crinkle lines where the fabric was bunched in the wash
    marb = 1 - cv2.GaussianBlur(marb, (0, 0), 1.2)
    fine = field(2, 1.0)
    w = .42 * np.clip(cloud * .4 + .5, 0, 1) + .26 * marb ** 2.6 + .32 * np.clip(fine * .5 + .5, 0, 1)
    return np.clip((w - w.min()) / (w.max() - w.min() + 1e-6), 0, 1)
WASH = acid_wash(31)

def wobble(poly, amp=2.4, step=7):
    pts = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        n = max(1, int(np.hypot(x1 - x0, y1 - y0) / step))
        for t in np.linspace(0, 1, n, endpoint=False): pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    pts = np.array(pts, np.float32)
    nz = cv2.GaussianBlur(np.random.default_rng(5).standard_normal((len(pts), 1)).astype(np.float32), (1, 0), 6).ravel()
    nz = nz / (np.abs(nz).max() + 1e-6) * amp
    c = pts.mean(axis=0); v = pts - c; v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-6
    return [tuple(p) for p in pts + v * nz[:, None]]

def render(colour, back, out, wash=True, kind='tee', rgba=None):
    base = np.array(colour, np.float32)
    tank = kind == 'tank'
    poly = full_poly(True, kind)    # the silhouette is always the back neckline; the front adds its scoop on top
    back_neck = poly[:12]
    neck_pts = full_poly(back, kind)[:12]
    poly = wobble(poly)
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    mask = cv2.GaussianBlur(np.asarray(m).astype(np.float32) / 255, (0, 0), 1.4)
    inside = (np.asarray(m) > 128).astype(np.uint8)
    dist = cv2.distanceTransform(inside, cv2.DIST_L2, 5)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lum = base.mean() / 255
    # gentle form: edges roll off, a soft light from top-left, the sleeves sit a touch darker
    shade = 1 - np.exp(-dist / 26) * .22
    shade *= 1.04 - .1 * (yy / H) + .04 * np.exp(-(((xx - 380) / 300) ** 2 + ((yy - 380) / 380) ** 2))
    if not tank:
        sleeve = ((xx < 198) | (xx > W - 198)) & (yy < 600)
        shade = np.where(sleeve, shade * .96, shade)
    # a few long soft creases from lying flat
    folds = np.zeros((H, W), np.float32)
    FOLDS = ((330, 600, 372, 1040, .035), (668, 560, 640, 1030, -.03), (480, 820, 505, 1060, .025), (240, 960, 330, 1060, .02)) + (() if tank else ((150, 330, 236, 430, -.025), (850, 330, 764, 430, -.025)))
    for (x0, y0, x1, y1, a) in FOLDS:
        d = np.abs((y1 - y0) * xx - (x1 - x0) * yy + x1 * y0 - y1 * x0) / np.hypot(x1 - x0, y1 - y0)
        within = ((yy - min(y0, y1)) > -40) & ((yy - max(y0, y1)) < 40)
        folds += a * np.exp(-(d / 22) ** 2) * within
    shade *= (1 + folds)
    k = .045 if lum < .3 else .03
    img = np.clip(base[None, None, :] * shade[..., None], 0, 255)
    # rib collar + stitching
    cimg = Image.fromarray(img.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(cimg)
    curve = lambda pts: list(reversed(pts)) + [(W - x, y) for x, y in pts[1:]]   # left side -> centre -> right side
    neck = curve(neck_pts)
    darker = tuple(int(c * .78) for c in colour) + (255,)
    lighter = tuple(min(255, int(c * 1.12 + 6)) for c in colour) + (140,)
    stitch = tuple(min(255, int(c * 1.1 + 8)) for c in colour) + (120,)
    lighter = tuple(min(255, int(c * 1.06 + 4)) for c in colour) + (110,)
    if not back:   # through the front scoop you see the inside of the back: darker, with the back-neck rib and the FC tag
        d.polygon(curve(neck_pts), fill=tuple(int(c * .5) for c in colour) + (255,))   # area above the back curve is masked off
        d.line(curve(back_neck), fill=darker, width=12, joint='curve')
        d.rectangle([487, 240, 500, 256], fill=(227, 165, 28, 255)); d.rectangle([500, 240, 513, 256], fill=(196, 42, 34, 255))
    d.line(neck, fill=darker, width=24, joint='curve')
    d.line(neck, fill=lighter, width=2, joint='curve')
    for off in (13, 15):  # twin-needle stitching inside the collar
        d.line([(x, y + off * (1 if y > 216 else .4)) for x, y in neck], fill=stitch, width=1)
    if tank:   # armhole binding: a narrow band with its stitch line, both sides
        for sgn in (1, -1):
            arm = [(x if sgn > 0 else W - x, y) for x, y in ARM]
            d.line(arm, fill=darker, width=14, joint='curve')
            d.line([(x + 9 * sgn, y + 3) for x, y in arm], fill=stitch, width=1, joint='curve')
    for (a0, a1) in (() if tank else (((58, 500), (148, 576)), ((W - 58, 500), (W - 148, 576)))):  # sleeve hems
        vx, vy = a1[0] - a0[0], a1[1] - a0[1]; n = np.hypot(vx, vy); ux, uy = -vy / n, vx / n
        sgn = 1 if a0[0] < 500 else -1
        for off in (16, 20):
            d.line([(a0[0] + ux * off * sgn, a0[1] + uy * off * sgn), (a1[0] + ux * off * sgn, a1[1] + uy * off * sgn)], fill=stitch, width=1)
    for sgn in (() if tank else (1, -1)):  # dropped-shoulder armhole seams
        cx = lambda x: x if sgn > 0 else W - x
        d.line([(cx(166), 286), (cx(176), 360), (cx(188), 450), (cx(197), 528)], fill=tuple(int(c * .82) for c in colour) + (200,), width=2, joint='curve')
    for off in (20, 24):  # hem
        hx = 206 if tank else 196
        d.line([(hx, 1074 - off), (500, 1082 - off), (W - hx, 1074 - off)], fill=stitch, width=1)
    arr = np.asarray(cimg).astype(np.float32)
    if not back:   # the inside of the back, seen through the scoop, falls into shadow toward the front collar
        im_in = Image.new('L', (W, H), 0); ImageDraw.Draw(im_in).polygon(curve(neck_pts), fill=255)
        inn = cv2.GaussianBlur(np.asarray(im_in).astype(np.float32) / 255, (0, 0), 3)
        grad = np.clip((yy - 236) / 52, 0, 1)
        arr[..., :3] *= (1 - inn * (.12 + .4 * grad))[..., None]
    # rib knit on the collar: fine ridges across the band
    im_rib = Image.new('L', (W, H), 0); ImageDraw.Draw(im_rib).line(neck, fill=255, width=24, joint='curve')
    rib = np.asarray(im_rib).astype(np.float32) / 255
    ang = np.arctan2(yy - 150, xx - 500)
    arr[..., :3] *= (1 + rib * np.sin(ang * 260) * .06)[..., None]
    # vintage acid wash: lighter, mottled where the dye lifted; seams and edges fade the most
    if wash:
        lift = np.array([min(255, c * 2.1 + 40) for c in colour], np.float32) if lum < .55 else np.array([c * .86 for c in colour], np.float32)
        edge = np.exp(-dist / 18) * .35
        amt = np.clip(.12 + WASH * (.42 if lum < .3 else .3 if lum < .55 else .28) + edge, 0, .8)
        arr[..., :3] = arr[..., :3] * (1 - amt[..., None]) + lift[None, None, :] * shade[..., None] * amt[..., None]
    # cotton texture over the whole garment
    arr[..., :3] *= (1 + DETAIL[..., None] * k)
    if lum < .3: arr[..., :3] += DETAIL[..., None] * 2.4   # black cotton shows its grain as faint light flecks
    # print the real logo: soaked into the cotton (fabric texture shows through, slight soft edge)
    logo = Image.open(os.path.join(WORK, 'fc-assets/logo.webp')).convert('RGBA')
    lw = (400 if back else 136) if tank else (450 if back else 150)
    lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    la = np.asarray(lg).astype(np.float32)
    lx = (W - lw) // 2; ly = 345 if back else 345
    region = arr[ly:ly + la.shape[0], lx:lx + lw]
    al = la[..., 3:4] / 255 * .97
    ink = la[..., :3] * (1 + DETAIL[ly:ly + la.shape[0], lx:lx + lw, None] * .05) * .97
    region[..., :3] = region[..., :3] * (1 - al) + ink * al
    arr[ly:ly + la.shape[0], lx:lx + lw] = region
    garment = np.clip(arr, 0, 255)
    # backdrop: warm grey paper, soft contact shadow
    bg = np.zeros((H, W, 3), np.float32) + np.array([220, 214, 202], np.float32)
    bg *= (1.04 - .1 * np.hypot((xx - W / 2) / W, (yy - H * .45) / H))[..., None]
    bg += rng.standard_normal((H, W, 1)) * 1.4
    sh = cv2.GaussianBlur(np.roll(np.roll(mask, 14, 0), 8, 1), (0, 0), 16) * .32
    bg *= (1 - sh)[..., None]
    out_img = bg * (1 - mask[..., None]) + garment[..., :3] * mask[..., None]
    if rgba:
        Image.fromarray(np.dstack([np.clip(garment[..., :3], 0, 255), mask[..., None] * 255]).astype(np.uint8), 'RGBA').save(rgba)
    Image.fromarray(np.clip(out_img, 0, 255).astype(np.uint8)).save(out, 'WEBP', quality=90, method=6)

COLOURS = {'black': (26, 25, 24), 'grey': (84, 84, 82), 'coffee': (104, 79, 62), 'apricot': (226, 204, 176)}   # the Setwell 4-pack the founder owns
TANK_COLOURS = {'black': (28, 27, 26), 'grey': (88, 88, 86), 'coffee': (110, 82, 64)}   # the SnowElve 3-pack
if __name__ == '__main__':
    import sys
    if 'tank' in sys.argv:
        for k, c in TANK_COLOURS.items():
            for back in (True, False):
                render(c, back, f'{WORK}/flats/cut-{k}-{"back" if back else "front"}.webp', kind='tank')
        sys.exit(0)
    for k, c in COLOURS.items():
        for back in (True, False):
            render(c, back, f'{WORK}/flats/sig-{k}-{"back" if back else "front"}.webp')
    ims = [Image.open(f'{WORK}/flats/sig-{k}-{s}.webp') for k in COLOURS for s in ('back', 'front')]
    sheet = Image.new('RGB', (6 * 200 + 50, 250), 'white')
    for i, im in enumerate(ims): sheet.paste(im.resize((200, 250)), (i * 210, 0))
    sheet.save('/tmp/prev/flats.png'); print('ok')
