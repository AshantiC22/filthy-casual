import os
WORK = os.environ.get('FC_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'work'))  # raw photos + renders (not in the repo)
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from scene import studio_wall, paste, barbell, hook, wood_box, straps, shaker, finish
rng = np.random.default_rng(31); K = 2
W, H = 712 * K, 700 * K
img = studio_wall(W, H, rng)
from scene import grime_wall
img = grime_wall(img, rng, K, side='right')
bar_y = 58 * K
# front tee: hangs behind, trimmed hem
tf = Image.open(os.path.join(WORK, 'tiles/tee-front.png'))
tf = tf.crop((0, 0, tf.width, 652)); _a = np.asarray(tf).copy(); _a[560:, 470:, 3] = 0; tf = Image.fromarray(_a, 'RGBA'); tf = tf.resize((int(tf.width * .52 * K), int(tf.height * .52 * K)), Image.LANCZOS)
tb = Image.open(os.path.join(WORK, 'tiles/tee-back.png')); tb = tb.resize((int(tb.width * .56 * K), int(tb.height * .56 * K)), Image.LANCZOS)
fx_, fy_ = int(70 * K), int(116 * K); bx_, by_ = int(300 * K), int(100 * K)
for (im_, x, y) in ((tf, fx_, fy_), (tb, bx_, by_)):
    hk = hook(K, (y - bar_y) + 14 * K); paste(img, hk, x + im_.width // 2 - int(24 * K), int(bar_y - 14 * K))
paste(img, tf, fx_, fy_, shadow=(int(14 * K), int(22 * K), 16 * K, .55))
paste(img, tb, bx_, by_, shadow=(int(16 * K), int(24 * K), 18 * K, .6))
bb = barbell(W, bar_y, 28, K); paste(img, bb, 0, 0, shadow=(0, int(10 * K), 6 * K, .4))
# plyo box lower right with straps + shaker
box = wood_box(int(270 * K), int(118 * K), K, rng)
bxx, byy = int(420 * K), int(H - box.height + 2 * K)
paste(img, box, bxx, byy, shadow=(int(10 * K), int(14 * K), 14 * K, .55))
sk = shaker(K, 132); paste(img, sk, bxx + int(178 * K), byy - sk.height + int(30 * K), shadow=(int(10 * K), int(4 * K), 8 * K, .5))
img = finish(img, rng)
Image.fromarray(img.astype(np.uint8)).save(os.path.join(WORK, 'tiles/tile-men.webp'), 'WEBP', quality=88, method=6)
Image.fromarray(img.astype(np.uint8)).resize((W // 2, H // 2)).save('/tmp/tile_men.png')
print('ok')
