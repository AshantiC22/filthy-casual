import os
WORK = os.environ.get('FC_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'work'))  # raw photos + renders (not in the repo)
import numpy as np, cv2
from PIL import Image, ImageDraw
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
OUT = os.path.join(WORK, 'split')
rng = np.random.default_rng(5)
src = Image.open(os.path.join(WORK, 'hero3/model-cut.png')).convert('RGBA').crop((29, 0, 726, 1024))
A = np.asarray(src).astype(np.float32)
H, W = A.shape[:2]
SPLIT = 335

def chaikin(pts, it=3, closed=True):
    P = np.array(pts, float)
    for _ in range(it):
        Q = []; n = len(P)
        for i in range(n if closed else n - 1):
            a, b = P[i], P[(i + 1) % n]; Q += [a * .75 + b * .25, a * .25 + b * .75]
        if not closed: Q = [P[0]] + Q + [P[-1]]
        P = np.array(Q)
    return P

def mask_of(geom):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    gs = [geom] if geom.geom_type == 'Polygon' else list(geom.geoms)
    for g in gs:
        d.polygon([tuple(p) for p in np.array(g.exterior.coords)], fill=255)
        for r in g.interiors: d.polygon([tuple(p) for p in np.array(r.coords)], fill=0)
    return np.asarray(m).astype(np.float32) / 255

# ---- gym-side shapes (figure coords) ----
torso = Polygon(chaikin([(SPLIT - 20, 262), (360, 263), (385, 260), (412, 246), (452, 262), (498, 282), (516, 304), (514, 362),
                         (506, 425), (497, 520), (486, 620), (477, 720), (471, 800), (468, 868), (SPLIT - 20, 872)], 2))
arm = Polygon(chaikin([(498, 282), (532, 292), (558, 316), (572, 360), (578, 420), (579, 480), (576, 560), (573, 630), (578, 690),
                       (586, 760), (582, 830), (571, 890), (562, 912), (523, 912), (524, 860), (523, 790), (518, 722), (512, 690),
                       (505, 630), (500, 560), (498, 490), (498, 430), (500, 360)], 2))
joggers = Polygon(chaikin([(SPLIT - 20, 864), (462, 864), (478, 880), (522, 905), (562, 932), (575, 972), (581, 1030), (SPLIT - 20, 1030)], 2))
shirt = unary_union([torso, arm])
gymside = box(SPLIT, 0, W, H)
# ---- keep from photo: head/neck above the neckline, and the hand going into the pocket ----
rgb = A[..., :3]; al = A[..., 3] / 255
lum = rgb @ np.array([.299, .587, .114], np.float32)
yy, xx = np.mgrid[0:H, 0:W]
skin = (rgb[..., 0] > rgb[..., 2] + 12) & (lum > 28) & (al > .5)
hand_box = (xx > 495) & (xx < 590) & (yy > 900) & (yy < 968)
hand = (skin & hand_box).astype(np.uint8)
hand = cv2.morphologyEx(hand, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(np.float32)
neckline = mask_of(Polygon([(SPLIT - 20, 0), (W, 0), (W, 250), (412, 246), (385, 260), (360, 263), (SPLIT - 20, 262)]))
head = al * neckline
m_shirt = mask_of(shirt); m_jog = mask_of(joggers)
# ---- paint the gym half ----
G = np.zeros((H, W, 4), np.float32)
G[..., :3] = rgb; G[..., 3] = head * 255
def paint(mask, color, under=None):
    for c in range(3): G[..., c] = G[..., c] * (1 - mask) + color[c] * mask
    G[..., 3] = np.maximum(G[..., 3], mask * 255)
paint(m_jog, (46, 44, 42))
paint(m_shirt, (20, 19, 18))
for c in range(3): G[..., c] = G[..., c] * (1 - hand) + rgb[..., c] * hand
G[..., 3] = np.maximum(G[..., 3], hand * 255)
Image.fromarray(np.clip(G, 0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/gym_raw.png')
# composite: left = photo, right = gym
side = (xx >= SPLIT).astype(np.float32)[..., None]
C = A * (1 - side) + G * side
Image.fromarray(np.clip(C, 0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/split_raw.png')
np.save(f'{OUT}/masks.npy', np.stack([m_shirt, m_jog, hand, head]))
print('ok')
