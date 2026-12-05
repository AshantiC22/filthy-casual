import numpy as np, cv2
def stylize(rgba, levels=6, chroma=.8, line_amt=.92, ht=.28, gamma=.62):
    rgb = np.clip(rgba[..., :3], 0, 255).astype(np.uint8); a = rgba[..., 3]
    sm = cv2.bilateralFilter(rgb, 9, 60, 7); sm = cv2.bilateralFilter(sm, 9, 40, 5); sm = cv2.bilateralFilter(sm, 7, 30, 4)
    lab = cv2.cvtColor(sm, cv2.COLOR_RGB2LAB).astype(np.float32)
    L = (lab[..., 0] / 255) ** gamma
    Lq = np.floor(L * levels + .35) / levels
    Lq = cv2.GaussianBlur(Lq, (0, 0), .7)
    lab[..., 0] = np.clip(Lq * .86 + L * .14, 0, 1) ** (1 / gamma * .8) * 255
    lab[..., 1:] = 128 + (lab[..., 1:] - 128) * chroma
    out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
    # hand-inked line work (XDoG)
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    g1 = cv2.GaussianBlur(g, (0, 0), 1.1); g2 = cv2.GaussianBlur(g, (0, 0), 1.8)
    D = g1 - .985 * g2
    E = np.where(D >= -.006, 1.0, 1 + np.tanh(55 * (D + .006)))
    lines = np.clip(1 - E, 0, 1)
    lines = cv2.GaussianBlur(lines, (0, 0), .45)
    out *= (1 - lines * line_amt)[..., None]
    # halftone dots in the mid-shadows
    h, w = g.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx * .707 + yy * .707) / 4.2; v = (-xx * .707 + yy * .707) / 4.2
    dist = np.sqrt((u - np.round(u)) ** 2 + (v - np.round(v)) ** 2)
    lum = out @ np.array([.299, .587, .114], np.float32) / 255
    dark = np.clip((.42 - lum) / .32, 0, 1) * (lum > .05)
    dots = (dist < np.sqrt(dark) * .5).astype(np.float32)
    out *= (1 - dots * ht)[..., None]
    return np.dstack([out, a])

def gradmap(rgba, stops, amt):
    """blend a luminance gradient map (list of (pos, (r,g,b))) into the image"""
    rgb = rgba[..., :3]; lum = rgb @ np.array([.299, .587, .114], np.float32) / 255
    pos = np.array([p for p, _ in stops]); cols = np.array([c for _, c in stops], np.float32)
    mapped = np.stack([np.interp(lum, pos, cols[:, k]) for k in range(3)], -1)
    out = rgb * (1 - amt) + mapped * amt
    return np.dstack([out, rgba[..., 3]])
