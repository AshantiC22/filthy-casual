import os
WORK = os.environ.get('FC_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'work'))  # raw photos + renders (not in the repo)
import numpy as np, cv2, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity
import split_build as sb   # reuses the shapes (runs the raw build too)
W, H, SPLIT = sb.W, sb.H, sb.SPLIT
rng = np.random.default_rng(12)
K = 2  # draw at 2x then downsample for clean lines
def S(pts): return [(x * K, y * K) for x, y in pts]
def poly_pts(g): return [(x * K, y * K) for x, y in np.array(g.exterior.coords)]
img = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
INK = (8, 7, 7, 255)
def fill(g, col):
    for p in ([g] if g.geom_type == 'Polygon' else list(g.geoms)):
        d.polygon(poly_pts(p), fill=col)
gym = box(SPLIT - 14, 0, W, H)
shirt = sb.shirt.intersection(gym); jog = sb.joggers.intersection(gym)
# ---- joggers ----
fill(jog, (44, 42, 40, 255))
band = jog.intersection(box(0, 862, W, 884)); fill(band, (60, 57, 54, 255))
for y in range(866, 884, 4): d.line(S([(SPLIT, y), (480, y)]), fill=(34, 32, 30, 255), width=K)
for pts in ([(392, 878), (388, 905), (392, 930)], [(408, 878), (414, 908), (409, 938)]):
    d.line(S(pts), fill=(214, 200, 168, 255), width=3 * K, joint='curve'); x, y = pts[-1]
    d.rounded_rectangle(S([(x - 3, y), (x + 3, y + 12)]), radius=2 * K, fill=(30, 28, 26, 255), outline=INK, width=K)
for pts in ([(450, 900), (470, 940), (472, 1000)], [(360, 930), (372, 980), (368, 1024)], [(420, 960), (436, 1000)], [(500, 930), (520, 970), (526, 1024)]):
    d.line(S(pts), fill=(18, 17, 16, 255), width=2 * K, joint='curve')
    d.line([(x + 2 * K, y) for x, y in S(pts)], fill=(84, 80, 76, 160), width=K, joint='curve')
# ---- compression top: base + form shading ----
fill(shirt, (22, 21, 20, 255))
lat = Polygon([(476, 430), (508, 430), (500, 600), (480, 760), (468, 866), (450, 866)]).intersection(sb.torso).intersection(gym)
fill(lat, (12, 11, 11, 255))
pec = Polygon([(SPLIT, 292), (420, 284), (470, 300), (494, 330), (490, 390), (440, 418), (390, 422), (SPLIT, 412)]).intersection(shirt)
fill(pec, (32, 31, 29, 255))
pec_hi = Polygon([(SPLIT, 296), (420, 290), (468, 304), (482, 326), (440, 318), (390, 312), (SPLIT, 314)]).intersection(shirt)
fill(pec_hi, (78, 74, 70, 255))
delt = affinity.rotate(affinity.scale(Point(533, 338).buffer(1, 40), 26, 48), -18, origin=(533, 338)).intersection(sb.arm)
fill(delt, (58, 55, 52, 255))
delt_hi = affinity.rotate(affinity.scale(Point(532, 318).buffer(1, 40), 15, 22), -20, origin=(532, 318)).intersection(sb.arm)
fill(delt_hi, (104, 100, 94, 255))
for (cx, cy, rx, ry, rot, col) in ((548, 500, 13, 64, -3, (52, 49, 46, 255)), (546, 470, 6, 34, -3, (96, 92, 86, 255)),
                                   (562, 790, 9, 52, 4, (50, 47, 44, 255)), (561, 770, 4, 26, 4, (92, 88, 82, 255))):
    fill(affinity.rotate(affinity.scale(Point(cx, cy).buffer(1, 40), rx, ry), rot, origin=(cx, cy)).intersection(sb.arm), col)
# definition lines (dark grooves with a lit edge)
grooves = [[(SPLIT, 418), (380, 428), (430, 426), (470, 410), (494, 388)], [(524, 300), (516, 350), (522, 412)], [(530, 450), (536, 540), (546, 630)],
           [(SPLIT + 2, 592), (370, 598), (408, 592)], [(SPLIT + 2, 660), (372, 665), (410, 659)], [(SPLIT + 2, 728), (374, 732), (412, 726)],
           [(428, 600), (444, 700), (454, 800), (456, 858)], [(560, 700), (568, 716), (580, 712)]]
for g in grooves:
    d.line(S(g), fill=(4, 4, 4, 255), width=3 * K, joint='curve'); d.line([(x - K, y - K) for x, y in S(g)], fill=(110, 106, 100, 170), width=K, joint='curve')
# collar rib + cuff
collar = sb.torso.intersection(box(0, 240, W, 276)).intersection(gym).difference(Polygon([(SPLIT, 268), (360, 272), (390, 268), (418, 256), (450, 270), (W, 270), (W, 400), (SPLIT, 400)]))
fill(collar, (34, 32, 31, 255))
cuff = sb.arm.intersection(box(0, 892, W, 915)); fill(cuff, (36, 34, 33, 255))
# raglan flatlock seams (dashed)
for g in ([(412, 250), (450, 300), (480, 360), (503, 428)], [(503, 428), (494, 560), (470, 740), (460, 862)]):
    P_ = sb.resample(g, 1.0) if hasattr(sb, 'resample') else np.array(g)
    pts = [tuple(p) for p in np.array(LineString(g).segmentize(1).coords)]
    for i in range(0, len(pts) - 6, 10): d.line(S(pts[i:i + 6]), fill=(120, 114, 106, 255), width=K)
# signature torn rip-line down the outer arm + side (Rip Set detail)
def jag(pts, amp=2.4):
    L = LineString(pts).segmentize(1); P_ = np.array(L.coords); out = []; i = 0; wander = 0; sgn = 1
    while i < len(P_):
        a, b = P_[max(i - 2, 0)], P_[min(i + 2, len(P_) - 1)]; t = b - a; t /= np.linalg.norm(t) + 1e-9; n = np.array([-t[1], t[0]])
        wander = wander * .85 + rng.normal(0, .5); sp = amp * (2.1 if rng.random() < .08 else rng.uniform(.3, 1))
        out.append(tuple((P_[i] + n * (wander * .6 + sgn * sp)) * K)); sgn = -sgn if rng.random() < .8 else sgn; i += int(rng.integers(2, 8))
    return out
for g, w_ in (([(548, 316), (566, 400), (570, 520), (570, 640), (578, 740), (572, 860), (562, 900)], 3), ([(544, 322), (560, 404), (563, 524), (563, 640), (571, 740), (565, 858)], 1)):
    d.line(jag(g, 2.2), fill=(217, 200, 166, 255), width=w_ * K, joint='curve')
# FC badge (mustard F + crimson C torn tiles) on the chest
bx, by = 418, 330
d.polygon(S([(bx, by), (bx + 13, by - 1), (bx + 14, by + 16), (bx + 1, by + 17)]), fill=(227, 165, 28, 255), outline=INK)
d.polygon(S([(bx + 14, by + 1), (bx + 27, by), (bx + 27, by + 16), (bx + 15, by + 17)]), fill=(198, 42, 34, 255), outline=INK)
d.line(S([(bx + 4, by + 13), (bx + 4, by + 4), (bx + 10, by + 4)]), fill=INK, width=2 * K); d.line(S([(bx + 4, by + 8), (bx + 9, by + 8)]), fill=INK, width=2 * K)
d.arc(S([(bx + 17, by + 4), (bx + 26, by + 13)]), 60, 300, fill=INK, width=2 * K)
# sweat on the gym-side face
for (x, y, s_) in ((384, 132, .8), (366, 224, .7), (392, 238, .6)):
    dr = [(x, y - 7 * s_), (x + 4 * s_, y + 1), (x, y + 5 * s_), (x - 4 * s_, y + 1)]
    d.polygon(S(dr), fill=(236, 240, 242, 235), outline=(20, 30, 40, 255))
    d.line(S([(x - 1 * s_, y - 2 * s_), (x - 1 * s_, y + 1)]), fill=(255, 255, 255, 255), width=K)
# outlines
for g in (shirt, jog):
    for p in ([g] if g.geom_type == 'Polygon' else list(g.geoms)):
        d.line(poly_pts(p) + [poly_pts(p)[0]], fill=INK, width=3 * K, joint='curve')
layer = img.resize((W, H), Image.LANCZOS)
layer.save(os.path.join(WORK, 'split/gym_layer.png'))
print('gym layer ok')
