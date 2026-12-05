"""Render Rip Set pieces as soft, fabric-like product renders (no ink outlines) for the shop tiles."""
import os
WORK = os.environ.get('FC_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'work'))  # raw photos + renders (not in the repo)
import sys
sys.argv = ['x', '/tmp/gymtmp']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw
from shapely.geometry import Point, box, LineString
from shapely.ops import unary_union
from shapely import affinity
import gymset as gs
from fx import pnoise
OUT = os.path.join(WORK, 'tiles')
S = 2.5
rng = np.random.default_rng(4)
body = gs.BODY
armL, armR = gs.ARM_L, gs.ARM_R_DOWN
sleeveL = gs.tube(armL['pts'], [r + 2 for r in armL['r']]); sleeveR = gs.tube(armR['pts'], [r + 2 for r in armR['r']])
neck = affinity.scale(Point(210, 161).buffer(1, 40), 19, 13)
top = unary_union([body.intersection(box(0, 166, 420, 302)).buffer(1.6), sleeveL, sleeveR]).difference(neck)
band = body.intersection(box(0, 280, 420, 304)).buffer(1.6).intersection(box(0, 280, 420, 304)).difference(sleeveL.union(sleeveR))
cuffs = unary_union([sleeveL.intersection(Point(armL['pts'][-1]).buffer(15)), sleeveR.intersection(Point(armR['pts'][-1]).buffer(15))])
legs = body.intersection(box(0, 336, 420, 884)).buffer(1.3)
wband = legs.intersection(box(0, 330, 420, 366))
def raster(g, W, H, ox, oy):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for p in ([g] if g.geom_type == 'Polygon' else list(g.geoms)):
        d.polygon([((x - ox) * S, (y - oy) * S) for x, y in np.array(p.exterior.coords)], fill=255)
        for r in p.interiors: d.polygon([((x - ox) * S, (y - oy) * S) for x, y in np.array(r.coords)], fill=0)
    return np.asarray(m).astype(np.float32) / 255
def render(piece, col, rip, name):
    if piece == 'top':
        g = top; bands = [band, cuffs]; ripl = [gs.offset_line(armL['pts'], -armL['r'][0] * .45), gs.offset_line(armR['pts'], armR['r'][0] * .45)]
        extra = [[(156, 279), (264, 279)]]
    else:
        g = legs; bands = [wband]
        lo = [(154, 368), (142, 432), (145, 500), (157, 580), (175, 650), (166, 740), (175, 870)]
        ro = [(420 - x + (7 if y < 500 else 0) - (6 if 600 < y < 720 else 0), y - (8 if y < 500 else 0)) for x, y in lo]
        ripl = [gs.offset_line(lo, -9), gs.offset_line(ro, 9)]; extra = []
    x0, y0, x1, y1 = g.bounds; x0 -= 6; y0 -= 6; x1 += 6; y1 += 6
    W, H = int((x1 - x0) * S), int((y1 - y0) * S)
    M = raster(g, W, H, x0, y0)
    M = cv2.GaussianBlur(M, (0, 0), .7)
    inside = (M > .5).astype(np.uint8)
    dist = cv2.distanceTransform(inside, cv2.DIST_L2, 5)
    base = np.array(col, np.float32)
    rgb = np.zeros((H, W, 3), np.float32) + base
    # soft form: roll-off at the edges, light from upper-left, a little top-down falloff
    roll = 1 - np.exp(-dist / (4 * S)) * .3
    sh = cv2.GaussianBlur(np.roll(np.roll(inside.astype(np.float32), int(-6 * S), 0), int(-5 * S), 1), (0, 0), 7 * S)
    lit = .93 + .1 * sh
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    fall = 1.06 - .14 * (yy / H)
    rgb *= (roll * lit * fall)[..., None]
    # hanging drape folds: soft vertical creases
    folds = np.zeros((H, W), np.float32)
    for _ in range(int(W / (20 * S))):
        fx = rng.uniform(0, W); amp = rng.uniform(.04, .1); wd = rng.uniform(4, 10) * S
        wav = fx + np.sin(yy / (60 * S) + rng.uniform(0, 6)) * 6 * S
        folds += amp * 1.6 * np.exp(-((xx - wav) / wd) ** 2) * (1 if rng.random() < .5 else -1)
    rgb *= (1 + folds)[..., None]
    # compression-knit sheen: faint highlights riding the raised folds
    gloss = np.clip(folds, 0, None) * 1.4 * (inside > 0)
    rgb += gloss[..., None] * 70
    # knit texture
    knit = np.sin(xx * 1.5) * .014 + np.sin(yy * 3.1) * .006 + cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), .8) * .02 + pnoise(rng, H, W, 30 * S) * .035
    rgb *= (1 + knit)[..., None]
    # rib bands
    for b in bands:
        bm = raster(b, W, H, x0, y0)
        rib = (np.sin(xx * 1.9) * .5 + .5) * .08
        rgb *= (1 - bm[..., None] * (.06 + rib[..., None]))
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(img)
    # signature rip lines as raised silicone print
    for rp in ripl + extra:
        j = gs.jag(rp, 2.4, 5); jj = [((x - x0) * S, (y - y0) * S) for x, y in j]
        d.line([(x + 1.6 * S, y + 2 * S) for x, y in jj], fill=(0, 0, 0, 70), width=int(2.6 * S))
        d.line(jj, fill=rip + (255,), width=int(1.7 * S))
        j2 = gs.jag(gs.offset_line(rp, 5.5), 1.8, 5); d.line([((x - x0) * S, (y - y0) * S) for x, y in j2], fill=rip + (190,), width=int(1 * S))
    # FC badge
    bx, by = (240, 214) if piece == 'top' else (243, 400)
    bx, by = (bx - x0) * S, (by - y0) * S
    for (dx, c) in ((0, (227, 165, 28)), (11 * S, (198, 42, 34))):
        d.rectangle([bx + dx + 1.5 * S, by + 1.5 * S, bx + dx + 11 * S, by + 13 * S], fill=(0, 0, 0, 80))
        d.rectangle([bx + dx, by, bx + dx + 10 * S, by + 12 * S], fill=c + (255,))
    arr = np.asarray(img).astype(np.float32)
    arr[..., 3] = np.clip(M * 255, 0, 255) * (inside | (M > .02))
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
    out.save(f'{OUT}/{name}.png'); return out
CW = {'mustard': ((201, 146, 28), (16, 14, 13)), 'crimson': ((168, 35, 27), (16, 14, 13)), 'bone': ((214, 197, 162), (16, 14, 13)), 'black': ((30, 28, 26), (217, 200, 166))}
for k, (c, r) in CW.items():
    render('top', c, r, f'rs-top-{k}'); render('legs', c, r, f'rs-legs-{k}')
print('ok')
