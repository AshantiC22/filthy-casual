import numpy as np, json, sys
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union
from shapely import affinity
OUT = sys.argv[1]
INK = '#0B0A09'; LIGHT = np.array([-0.6, -0.8])
rng = np.random.default_rng(9)

def chaikin(pts, it=3):
    P = np.array(pts, float)
    for _ in range(it):
        Q = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            Q += [a * .75 + b * .25, a * .25 + b * .75]
        P = np.array(Q)
    return P

def resample(pts, step=1.5):
    out = [np.array(pts[0], float)]
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.linalg.norm(b - a) / step))
        for k in range(1, n + 1): out.append(a + (b - a) * k / n)
    return np.array(out)

def tube(pts, radii):
    P = resample(pts); R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(radii)), radii)
    return unary_union([Point(p).buffer(r, 20) for p, r in zip(P, R)])

def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for q in getattr(g, 'geoms', []) for p in polys(q)]

def P(g):
    d = ''
    g = g.simplify(.3) if not g.is_empty else g
    for p in polys(g):
        for ring in [p.exterior] + list(p.interiors):
            c = np.array(ring.coords); d += 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in c) + 'Z'
    return d

def LP(pts):
    return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)

def shade(g, k):
    return g.difference(affinity.translate(g, LIGHT[0] * k, LIGHT[1] * k))

def rim(g, k=3.5, inset=2.5):
    s2 = g.buffer(-inset)
    return s2.difference(affinity.translate(s2, -LIGHT[0] * k, -LIGHT[1] * k))

def offset_line(pts, d):
    P_ = resample(pts, 3); out = []
    for i in range(len(P_)):
        a, b = P_[max(i - 1, 0)], P_[min(i + 1, len(P_) - 1)]
        t = b - a; t /= np.linalg.norm(t) + 1e-9; n = np.array([-t[1], t[0]])
        out.append(P_[i] + n * d)
    return np.array(out)

def jag(pts, amp=2.6, step=5):
    # torn-paper edge: uneven steps, a slow wander, and the odd deep tear
    P_ = resample(pts, 1.0); out = []; i = 0; wander = 0.0; sgn = 1
    while i < len(P_):
        p = P_[i]
        a, b = P_[max(i - 2, 0)], P_[min(i + 2, len(P_) - 1)]
        t = b - a; t /= np.linalg.norm(t) + 1e-9; n = np.array([-t[1], t[0]])
        wander = wander * .85 + rng.normal(0, .5)
        sp = amp * (2.2 if rng.random() < .08 else rng.uniform(.25, 1.0))
        out.append(p + n * (wander * .6 + sgn * sp))
        sgn = -sgn if rng.random() < .8 else sgn
        i += int(rng.integers(max(2, step - 3), step + 4))
    return out

# ---------------- body (front, 420 x 1000 space) ----------------
L = [(197, 150), (195, 170), (168, 177), (142, 182), (130, 196), (138, 232), (145, 254), (148, 274), (155, 294), (162, 320), (164, 345),
     (156, 372), (145, 400), (138, 432), (140, 470), (146, 520), (158, 585), (170, 648), (164, 700), (168, 760), (177, 830), (179, 878), (180, 896),
     (199, 896), (198, 878), (197, 820), (199, 760), (199, 700), (200, 650), (203, 590), (204, 530), (210, 486)]
L = [(x + (6 if 600 < y < 720 else 0), y) for x, y in L]   # relaxed knee turns in
R = [(420 - x, y) for x, y in reversed(L)][1:]
R = [(x + (7 if 360 < y < 500 else 0), y - (8 if 360 < y < 500 else 0)) for x, y in R]   # weight on the right hip
BODY = Polygon(chaikin(L + R)).buffer(0)
HEAD = affinity.rotate(affinity.scale(Point(210, 92).buffer(1, 48), 33, 43), -3, origin=(210, 92))
NECK = Polygon(chaikin([(197, 116), (223, 116), (225, 170), (195, 170)], 2))
ARM_L = dict(pts=[(142, 192), (126, 262), (118, 334), (113, 400), (115, 452)], r=[19, 17, 14, 12, 10])
ARM_R_HIP = dict(pts=[(278, 192), (306, 248), (326, 300), (312, 344), (298, 380)], r=[19, 17, 14.5, 12, 10.5])
ARM_R_DOWN = dict(pts=[(278, 192), (294, 262), (302, 334), (307, 400), (305, 452)], r=[19, 17, 14, 12, 10])
HAND_L = Polygon(chaikin([(105, 450), (100, 478), (101, 506), (107, 522), (116, 526), (124, 518), (127, 496), (130, 474), (126, 450)], 2)).union(
         Polygon(chaikin([(125, 462), (135, 474), (134, 490), (127, 488)], 2)))
HAND_R_DOWN = affinity.scale(HAND_L, -1, 1, origin=(210, 0))
HAND_R_HIP = Polygon(chaikin([(306, 372), (296, 376), (284, 382), (276, 394), (281, 408), (294, 406), (306, 394)], 2))

def sneaker(cx):
    s = Polygon(chaikin([(cx - 20, 882), (cx + 20, 882), (cx + 28, 910), (cx + 28, 938), (cx - 28, 938), (cx - 28, 910)], 2))
    sole = s.intersection(box(0, 921, 420, 1000))
    return s, sole

def figure(view='front', pose='hip', cw=None, skin=True):
    cw = cw or CW['blackbone']
    mir = (lambda g: affinity.scale(g, -1, 1, origin=(210, 0))) if view == 'back' else (lambda g: g)
    arm_r = ARM_R_HIP if pose == 'hip' else ARM_R_DOWN
    hand_r = HAND_R_HIP if pose == 'hip' else HAND_R_DOWN
    body = BODY
    armL = tube(ARM_L['pts'], ARM_L['r']); armR = tube(arm_r['pts'], arm_r['r'])
    sleeveL = tube(ARM_L['pts'], [r + 2 for r in ARM_L['r']]); sleeveR = tube(arm_r['pts'], [r + 2 for r in arm_r['r']])
    neckhole = Point(210, 161).buffer(1, 40); neckhole = affinity.scale(neckhole, 19 if view == 'front' else 17, 13 if view == 'front' else 8)
    top = unary_union([body.intersection(box(0, 166, 420, 302)).buffer(1.6), sleeveL, sleeveR]).difference(neckhole)
    if view == 'back': top = top.union(body.intersection(box(0, 160, 420, 175)).buffer(1.2)).difference(neckhole)
    band = body.intersection(box(0, 280, 420, 304)).buffer(1.6).intersection(box(0, 280, 420, 304)).difference(sleeveL.union(sleeveR))
    cuffs = unary_union([sleeveL.intersection(Point(ARM_L['pts'][-1]).buffer(15)), sleeveR.intersection(Point(arm_r['pts'][-1]).buffer(15))])
    legs = body.intersection(box(0, 336, 420, 884)).buffer(1.3)
    wband = legs.intersection(box(0, 330, 420, 366))
    midriff = body.intersection(box(0, 296, 420, 342))
    sL, soleL = sneaker(190); sR, soleR = sneaker(231)
    parts = {}
    G = []   # svg layers
    def fillshape(g, base, sh, hl, k=9, hatch=False):
        g = mir(g)
        s = f'<path d="{P(g)}" fill="{base}"/>'
        s += f'<path d="{P(shade(g, k).intersection(g))}" fill="{sh}"/>'
        s += f'<path d="{P(rim(g))}" fill="{hl}" opacity=".9"/>'
        return s
    skin_c = ('#6A3E27', '#48281A', '#8F5B3A')
    # ---- skin ----
    if skin:
        G.append(fillshape(midriff.union(NECK), *skin_c, k=6))
        G.append(fillshape(armL.difference(sleeveL).union(HAND_L), *skin_c, k=5))
        G.append(fillshape(armR.difference(sleeveR).union(hand_r) if pose != 'hip' else hand_r, *skin_c, k=5))
        G.append(fillshape(HEAD, *skin_c, k=7))
        # navel + collarbones (front)
        if view == 'front':
            G.append(f'<path d="M209 322 Q211 327 213 322" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/>')
    # ---- garments ----
    G.append(fillshape(legs, cw['base'], cw['sh'], cw['hl'], k=10))
    G.append(fillshape(wband, cw['band'], cw['sh'], cw['hl'], k=5))
    rib = ''.join(f'M{x0:.0f} {y:.0f} L{x1:.0f} {y:.0f}' for y in (340, 346, 352, 358) for x0, x1 in [(160, 262)])
    G.append(f'<g clip-path="url(#wb{view})"><path d="{rib}" stroke="{cw["rib"]}" stroke-width="1" opacity=".6"/></g>')
    G.append(fillshape(top, cw['base'], cw['sh'], cw['hl'], k=9))
    G.append(fillshape(band, cw['band'], cw['sh'], cw['hl'], k=4))
    G.append(fillshape(cuffs, cw['band'], cw['sh'], cw['hl'], k=3))
    rib2 = ''.join(f'M140 {y} L280 {y}' for y in (285, 290, 295, 300))
    G.append(f'<g clip-path="url(#bd{view})"><path d="{rib2}" stroke="{cw["rib"]}" stroke-width="1" opacity=".6"/></g>')
    # ---- fabric: sheen streaks on the legs, creases at elbow/knees/ankles/waist ----
    sheen = ''
    for leg in ([(176, 400), (172, 480), (176, 560), (184, 640), (180, 720), (186, 840)], [(246, 392), (250, 470), (246, 560), (238, 640), (241, 720), (234, 840)]):
        for w_, o_ in ((9, .07), (5, .1), (2.2, .14)):
            sheen += f'<path d="{LP(resample(leg, 6))}" fill="none" stroke="#FFFFFF" stroke-width="{w_}" stroke-linecap="round" opacity="{o_}"/>'
    G.append(f'<g clip-path="url(#cl{view})"{" transform=\"translate(420 0) scale(-1 1)\"" if view == "back" else ""}>{sheen}</g>')
    cr = ('M168 655 Q180 660 192 654 M171 664 Q181 668 190 663 M229 652 Q240 657 252 651 M184 868 Q192 872 200 867 M222 868 Q231 872 239 867 '
          'M188 876 Q193 879 199 876 M223 876 Q229 879 235 876 M180 372 Q186 378 184 386 M240 368 Q236 376 238 384')
    if pose == 'hip': cr += ' M312 292 Q318 300 326 302 M306 298 Q312 304 318 306'
    cr += ' M116 330 Q124 336 132 333 M117 340 Q123 343 129 341'
    G.append(f'<path d="{cr}" fill="none" stroke="{INK}" stroke-width="1.3" stroke-linecap="round" opacity=".55"{" transform=\"translate(420 0) scale(-1 1)\"" if view == "back" else ""}/>')
    # ---- rip-line contours (the signature detail) ----
    rips = []
    def side_off(pts, sign, d):
        return offset_line(pts, sign * d)
    rips.append(offset_line(ARM_L['pts'], -ARM_L['r'][0] * .45))
    rips.append(offset_line(arm_r['pts'], arm_r['r'][0] * .45))
    legLo = [(154, 368), (142, 432), (145, 500), (157, 580), (175, 650), (166, 740), (175, 870)]
    legRo = [(420 - x + (7 if y < 500 else 0) - (6 if 600 < y < 720 else 0), y - (8 if y < 500 else 0)) for x, y in legLo]
    rips.append(offset_line(legLo, -9)); rips.append(offset_line(legRo, 9))
    jl = ''; jl2 = ''
    for rp in rips:
        j = jag(rp, 2.4, 5); jl += LP(j)
        j2 = jag(offset_line(rp, 5.5), 1.8, 5); jl2 += LP(j2)
    jl += LP(jag([(156, 279), (264, 279)], 2.2, 5))
    if view == 'back':
        jl += LP(jag([(160, 472), (176, 484), (196, 490), (208, 488)], 2, 5)) + LP(jag([(212, 488), (226, 490), (246, 484), (262, 472)], 2, 5))
        jl2 += f'M210 368 L210 478'
    clip_all = mir(unary_union([top, legs]))
    # speckle "grime knit" between the double rips
    spk = ''
    for rp in rips:
        band_ = LineString(offset_line(rp, 2.8)).buffer(2.6)
        for _ in range(90):
            x0, y0, x1, y1 = band_.bounds; pt = (rng.uniform(x0, x1), rng.uniform(y0, y1))
            if band_.contains(Point(pt)): spk += f'<circle cx="{pt[0]:.1f}" cy="{pt[1]:.1f}" r="{rng.uniform(.5, 1.1):.1f}"/>'
    tf = ' transform="translate(420 0) scale(-1 1)"' if view == 'back' else ''
    G.append(f'<g clip-path="url(#cl{view})"><g{tf}><path d="{jl}" fill="none" stroke="{cw["rip"]}" stroke-width="2.4" stroke-linejoin="round"/>'
             f'<path d="{jl2}" fill="none" stroke="{cw["rip"]}" stroke-width="1.1" stroke-linejoin="round" opacity=".75"/>'
             f'<g fill="{cw["rip"]}" opacity=".55">{spk}</g></g></g>')
    # thumbholes / cuff seam lines
    for (wx, wy) in (ARM_L['pts'][-1], arm_r['pts'][-1]):
        if pose == 'hip' and (wx, wy) == arm_r['pts'][-1]: continue
        G.append(f'<path d="M{wx-9} {wy-6} Q{wx} {wy-2} {wx+9} {wy-6}" fill="none" stroke="{cw["rib"]}" stroke-width="1" opacity=".7"{tf}/>')
    # ---- badges (front: chest + hip) ----
    if view == 'front':
        for (bx, by, s_) in ((240, 214, 1.0), (243, 400, .85)):
            G.append(f'<g transform="translate({bx} {by}) rotate(-6) scale({s_})"><rect x="-1" y="-1" width="11" height="13" fill="#E3A51C" stroke="{INK}" stroke-width="1"/>'
                     f'<rect x="10" y="1" width="10" height="12" fill="#C62A22" stroke="{INK}" stroke-width="1"/>'
                     f'<path d="M2.5 2 V10 M2.5 2 H7 M2.5 6 H6" stroke="{INK}" stroke-width="1.6" fill="none"/><path d="M18 4 Q13 2 13 7 Q13 12 18 10" stroke="{INK}" stroke-width="1.6" fill="none"/></g>')
    # ---- sneakers ----
    for s_, sole in ((sL, soleL), (sR, soleR)):
        G.append(f'<path d="{P(s_)}" fill="#161413"/><path d="{P(sole)}" fill="#D9C8A6"/>'
                 f'<path d="{P(s_)}" fill="none" stroke="{INK}" stroke-width="2.4"/>')
    G.append(f'<path d="M182 896 h14 M182 903 h14 M225 896 h14 M225 903 h14" stroke="#D9C8A6" stroke-width="1.4"/>'
             f'<rect x="185" y="880" width="8" height="7" fill="#C62A22"/><rect x="228" y="880" width="8" height="7" fill="#C62A22"/>')
    # ---- face / hair ----
    hairpuff = unary_union([Point(210 + 52 * np.cos(t), 34 + 38 * np.sin(t)).buffer(15, 16) for t in np.linspace(0, 2 * np.pi, 22)] + [affinity.scale(Point(210, 34).buffer(1, 32), 50, 36)])
    cap = HEAD.intersection(box(0, 0, 420, 70 if view == 'front' else 140)).buffer(2)
    if view == 'back': cap = cap.union(HEAD.buffer(2)).union(Polygon(chaikin([(186, 110), (234, 110), (230, 140), (190, 140)], 2)))
    hair = hairpuff.union(cap)
    if skin:
        curls = ''
        for _ in range(70):
            x0, y0, x1, y1 = hair.bounds; pt = (rng.uniform(x0, x1), rng.uniform(y0, y1))
            if hair.buffer(-4).contains(Point(pt)):
                a0 = rng.uniform(0, 6.3); r_ = rng.uniform(2.5, 5)
                curls += f'M{pt[0]+r_*np.cos(a0):.1f} {pt[1]+r_*np.sin(a0):.1f} A{r_:.1f} {r_:.1f} 0 1 1 {pt[0]+r_*np.cos(a0+2.4):.1f} {pt[1]+r_*np.sin(a0+2.4):.1f}'
        G.append(f'<path d="{P(hair)}" fill="#15100D"/><path d="{P(rim(hair, 4, 3))}" fill="#3B2A1F"/>'
                 f'<path d="{curls}" fill="none" stroke="#4A3626" stroke-width="1.3" opacity=".9"/>')
        G.append(f'<path d="M168 70 Q210 58 252 70 L250 78 Q210 66 170 78Z" fill="#C62A22" stroke="{INK}" stroke-width="1.6"/>')
        if view == 'front':
            G.append(f'<path d="M188 80 Q197 75 205 79 M215 79 Q223 75 232 80" fill="none" stroke="#15100D" stroke-width="2.6" stroke-linecap="round"/>'
                     f'<path d="M190 91 Q197 86 205 91 Q197 94 190 91Z M215 91 Q223 86 230 91 Q223 94 215 91Z" fill="#1A120D"/>'
                     f'<path d="M189 90 Q197 84 206 90 M214 90 Q223 84 231 90" fill="none" stroke="{INK}" stroke-width="1.4"/>'
                     f'<path d="M211 96 Q214 104 210 109 Q206 110 204 107" fill="none" stroke="#3A2015" stroke-width="1.6" stroke-linecap="round"/>'
                     f'<path d="M199 119 Q205 115 210 117 Q215 115 221 119 Q215 120 210 120 Q205 120 199 119Z" fill="#5C1D22"/>'
                     f'<path d="M199 119 Q210 128 221 119 Q210 121 199 119Z" fill="#7A2A2E"/>'
                     f'<ellipse cx="214" cy="123" rx="3" ry="1.2" fill="#C98A7A" opacity=".7"/>'
                     f'<circle cx="177" cy="106" r="7" fill="none" stroke="#E3A51C" stroke-width="2"/><circle cx="243" cy="106" r="7" fill="none" stroke="#E3A51C" stroke-width="2"/>')
    # ---- outlines ----
    sil_parts = [top, legs, sL, sR]
    if skin: sil_parts += [midriff, NECK, HEAD, HAND_L, hand_r, armL.difference(sleeveL), hair]
    outline = ''.join(f'<path d="{P(mir(g))}" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>' for g in [legs, top] + ([HEAD, hair, HAND_L, hand_r] if skin else []))
    seams = f'<path d="{P(mir(band))}{P(mir(wband))}{P(mir(cuffs))}" fill="none" stroke="{INK}" stroke-width="1.4"/>'
    allg = unary_union([mir(g) for g in sil_parts])
    x0, y0, x1, y1 = allg.bounds
    defs = (f'<defs><clipPath id="wb{view}"><path d="{P(mir(wband))}"/></clipPath><clipPath id="bd{view}"><path d="{P(mir(band))}"/></clipPath>'
            f'<clipPath id="cl{view}"><path d="{P(clip_all)}"/></clipPath></defs>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 1000" width="420" height="1000">{defs}' + ''.join(G) + seams + outline + '</svg>'
    return svg

CW = {
 'blackbone': dict(base='#1D1B19', sh='#0F0E0D', hl='#45403A', band='#262321', rib='#4D4741', rip='#D9C8A6'),
 'mustard':   dict(base='#C9921C', sh='#93650C', hl='#E8B84E', band='#B8841A', rib='#8A5F0E', rip='#0B0A09'),
 'crimson':   dict(base='#A3231B', sh='#6E1611', hl='#C9483E', band='#931F18', rib='#5E120E', rip='#0B0A09'),
 'bone':      dict(base='#D6C5A2', sh='#AE9C78', hl='#EEE3C8', band='#CBB994', rib='#9E8C6A', rip='#0B0A09'),
}
open(f'{OUT}/fig-front.svg', 'w').write(figure('front', 'hip'))
open(f'{OUT}/fig-back.svg', 'w').write(figure('back', 'hip'))
for k in CW:
    open(f'{OUT}/flat-front-{k}.svg', 'w').write(figure('front', 'down', CW[k], skin=False))
open(f'{OUT}/flat-back-blackbone.svg', 'w').write(figure('back', 'down', CW['blackbone'], skin=False))
print('ok')
