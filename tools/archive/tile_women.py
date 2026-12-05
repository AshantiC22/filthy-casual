import os
WORK = os.environ.get('FC_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'work'))  # raw photos + renders (not in the repo)
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scene import studio_wall, paste, barbell, wood_box, straps, finish, grime_wall, hanger_black, clip_hanger, bottle
rng = np.random.default_rng(57); K = 2
W, H = 712 * K, 700 * K
img = studio_wall(W, H, rng, tone=(52, 50, 47))
img = grime_wall(img, rng, K, side='left')
bar_y = 58 * K
def load(n, sc):
    im = Image.open(f'{WORK}/tiles/{n}.png'); return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
legs = load('rs-legs-black', .66); top_c = load('rs-top-crimson', .72); top_m = load('rs-top-mustard', .76)
# leggings: far right on a clip hanger
lx, ly = int(W - legs.width - 34 * K), int(150 * K)
ch = clip_hanger(K, legs.width * .78, ly - bar_y + 14 * K + 6 * K); paste(img, ch, lx + int(legs.width * .11), int(bar_y - 14 * K))
paste(img, legs, lx, ly, shadow=(int(14 * K), int(20 * K), 16 * K, .55))
# tops: crimson behind, mustard in front
for t, x, y in ((top_c, int(236 * K), int(104 * K)), (top_m, int(28 * K), int(116 * K))):
    hb = hanger_black(K, 60 * K, y - bar_y + 20 * K); paste(img, hb, x + t.width // 2 - int(30 * K), int(bar_y - 14 * K))
    paste(img, t, x, y, shadow=(int(14 * K), int(22 * K), 16 * K, .55))
bb = barbell(W, bar_y, 28, K).transpose(Image.FLIP_LEFT_RIGHT); paste(img, bb, 0, 0, shadow=(0, int(10 * K), 6 * K, .4))
# low plyo box bottom-left with draped straps + bottle
box = wood_box(int(250 * K), int(110 * K), K, rng)
bxx, byy = int(40 * K), int(H - box.height + 2 * K)
paste(img, box, bxx, byy, shadow=(int(10 * K), int(14 * K), 14 * K, .55))
st = straps(K, rng, 96); paste(img, st, bxx + int(150 * K), byy + int(4 * K), shadow=(int(4 * K), int(6 * K), 4 * K, .5))
bt = bottle(K, 128); paste(img, bt, bxx + int(48 * K), byy - bt.height + int(30 * K), shadow=(int(10 * K), int(4 * K), 8 * K, .5))
img = finish(img, rng)
out = Image.fromarray(img.astype(np.uint8))
out.save(os.path.join(WORK, 'tiles/tile-women.webp'), 'WEBP', quality=88, method=6)
out.resize((W // 2, H // 2)).save('/tmp/tile_women.png')
print('ok')
