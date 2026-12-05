"""Cut the Signature Tee off the model photos so it can be staged as a hanging garment."""
import os
WORK = os.environ.get('FC_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'work'))  # raw photos + renders (not in the repo)
import numpy as np, cv2
from PIL import Image
OUT = os.path.join(WORK, 'tiles')
src = np.asarray(Image.open(os.path.join(WORK, 'hero3/model-cut.png')).convert('RGBA'))
def extract(x0, x1, collar_y, hem_y, neck_box, arm_x, arm_y0, chain_box=None, name='tee', torso_x=None, inner=False):
    A = src[:, x0:x1].copy()
    rgb = A[..., :3].astype(np.float32); al = A[..., 3].astype(np.float32) / 255
    H, W = al.shape
    yy, xx = np.mgrid[0:H, 0:W]
    lum = rgb @ np.array([.299, .587, .114], np.float32)
    sat = rgb.max(-1) - rgb.min(-1)
    skin = (rgb[..., 0] > rgb[..., 2] + 10) & (lum > 24)
    keep = al > .5
    keep &= yy > collar_y                                  # head, hair, neck gone
    keep &= yy < hem_y                                     # jeans gone
    nx0, ny0, nx1, ny1 = neck_box
    keep &= ~(skin & (xx > nx0) & (xx < nx1) & (yy < ny1))  # neck skin in the collar
    keep &= ~(skin & ((xx < arm_x[0]) | (xx > arm_x[1])) & (yy > arm_y0))  # arms + hands
    if torso_x is not None:   # below the sleeve hems only the tee body survives
        keep &= ~((yy > torso_x[2]) & ((xx < torso_x[0]) | (xx > torso_x[1])))
    k = keep.astype(np.uint8)
    k = cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(k)
    big = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA]); k = (lab == big).astype(np.uint8)
    k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    rgb8 = rgb.astype(np.uint8)
    if chain_box is not None:   # paint the chain out of the fabric
        cx0, cy0, cx1, cy1 = chain_box
        ch = ((lum > 95) & (sat < 60) & (xx > cx0) & (xx < cx1) & (yy > cy0) & (yy < cy1)).astype(np.uint8)
        ch = cv2.dilate(ch, np.ones((5, 5), np.uint8))
        rgb8 = cv2.inpaint(rgb8, ch, 6, cv2.INPAINT_TELEA)
    if inner:   # show the inside back of the collar through the neck opening
        top = np.array([np.argmax(k[:, x] > 0) if k[:, x].any() else H for x in range(W)])
        xs_ = np.arange(nx0, nx1)
        ref = np.median(np.r_[top[nx0 - 30:nx0], top[nx1:nx1 + 30]])
        notch = [x for x in xs_ if top[x] > ref + 4]
        if notch:
            xa, xb = min(notch), max(notch); base = int(ref - 4)
            for x in range(xa, xb + 1):
                k[base:top[x] + 2, x] = 1
                rgb8[base:top[x] + 2, x] = (13, 12, 12)
                rgb8[base:base + 9, x] = (30, 29, 28)
            cxm = (xa + xb) // 2
            rgb8[base + 12:base + 26, cxm - 13:cxm] = (226, 164, 30); rgb8[base + 12:base + 26, cxm:cxm + 13] = (196, 42, 34)
    a = cv2.GaussianBlur(k.astype(np.float32), (0, 0), .8)
    out = np.dstack([rgb8, (a * 255).astype(np.uint8)])
    ys, xs = np.nonzero(a > .1)
    out = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    Image.fromarray(out, 'RGBA').save(f'{OUT}/{name}.png')
    print(name, out.shape, 'bbox', xs.min(), ys.min())
    return xs.min(), ys.min()
# front shot: original x 29..726 ; collar ~248 ; hem ~958
extract(29, 726, 238, 954, (250, 0, 430, 278), (165, 535), 640, chain_box=(240, 235, 440, 330), name='tee-front', torso_x=(166, 523, 728), inner=True)
# back shot: original x 803..1524 ; collar ~196 ; hem ~993
extract(803, 1524, 192, 993, (250, 0, 450, 222), (175, 560), 640, chain_box=(250, 185, 450, 230), name='tee-back', torso_x=(150, 598, 760))
