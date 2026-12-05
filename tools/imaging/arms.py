import numpy as np, json, sys
from shapely.geometry import Point, LineString, Polygon, MultiPolygon, GeometryCollection
from shapely.ops import unary_union
from shapely import affinity

OUT = sys.argv[1]
INK = '#0B0A09'
LIGHT = np.array([-0.6, -0.8])

def cubic(P, n):
    P = np.array(P, float); t = np.linspace(0, 1, n)[:, None]
    return (1-t)**3*P[0] + 3*(1-t)**2*t*P[1] + 3*(1-t)*t**2*P[2] + t**3*P[3]

def tube(pts, radii, res=20):
    return unary_union([Point(p).buffer(max(r, .5), res) for p, r in zip(pts, radii)])

def resample(pts, step=2.0):
    out = [np.array(pts[0], float)]
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, float), np.array(b, float); d = np.linalg.norm(b - a); n = max(1, int(d / step))
        for k in range(1, n + 1): out.append(a + (b - a) * k / n)
    return np.array(out)

def polyline(start, ang, segs):
    pts = [np.array(start, float)]; a = ang
    for L, da in segs:
        a += da; pts.append(pts[-1] + L * np.array([np.cos(a), np.sin(a)]))
    return pts, a

def finger(base, ang, segs, r0, r1, knob=0):
    pts, a = polyline(base, ang, segs)
    P = resample(pts, 1.5); rr = np.linspace(r0, r1, len(P))
    shp = tube(P, rr)
    for j in pts[1:-1]:
        if knob: shp = shp.union(Point(j).buffer(r0 * knob, 20))
    return shp, pts, a

def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    if hasattr(g, 'geoms'): return [p for q in g.geoms for p in polys(q)]
    return []

def lines(g):
    if g.is_empty: return []
    if g.geom_type == 'LineString': return [g]
    if hasattr(g, 'geoms'): return [p for q in g.geoms for p in lines(q)]
    return []

def P(g):
    d = ''
    g = g.simplify(0.35, preserve_topology=True) if not g.is_empty else g
    for p in polys(g):
        for ring in [p.exterior] + list(p.interiors):
            c = np.array(ring.coords)
            d += 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in c) + 'Z'
    return d

def LP(ls):
    d = ''
    for l in ls:
        c = np.array(l.coords); d += 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in c)
    return d

def hatch(region, spacing=5.5, ang=-0.85):
    if region.is_empty: return []
    minx, miny, maxx, maxy = region.bounds
    cx, cy = (minx + maxx) / 2, (miny + maxy) / 2; D = np.hypot(maxx - minx, maxy - miny)
    u = np.array([np.cos(ang), np.sin(ang)]); v = np.array([-u[1], u[0]])
    out = []
    for c in np.arange(-D / 2, D / 2, spacing):
        o = np.array([cx, cy]) + v * c
        out += lines(LineString([o - u * D, o + u * D]).intersection(region))
    return out

def hand(W, d_ang, palm_len, palm_w, fingers, thumb, rf, taper=.78, knob=0):
    d = np.array([np.cos(d_ang), np.sin(d_ang)]); n = np.array([-d[1], d[0]])
    C = W + d * palm_len * .5
    palm = affinity.rotate(affinity.scale(Point(0, 0).buffer(1, 48), palm_len * .55, palm_w * .5), d_ang, origin=(0, 0), use_radians=True)
    palm = affinity.translate(palm, *C)
    shapes = [palm]; tips = []; joints = []
    for f in fingers:
        r = rf * f.get('r', 1)
        base = W + d * palm_len * (.86 - .1 * abs(f['t'])) + n * (f['t'] * palm_w * .40)
        shp, pts, a = finger(base, d_ang + f['a'], f['segs'], r, r * taper, knob)
        shapes.append(shp); tips.append((pts[-1], a, r * taper)); joints.append((pts, r))
    tb = W + d * palm_len * thumb['along'] + n * (thumb['side'] * palm_w * .42)
    r = rf * thumb.get('r', 1.12)
    shp, pts, a = finger(tb, d_ang + thumb['a'], thumb['segs'], r, r * .85, knob)
    shapes.append(shp); tips.append((pts[-1], a, r * .85)); joints.append((pts, r))
    return unary_union(shapes), tips, joints, C

def creases(joints):
    out = []
    for pts, r in joints:
        for j in range(1, len(pts) - 1):
            a, b, c = pts[j - 1], pts[j], pts[j + 1]
            dirv = (c - a); dirv /= np.linalg.norm(dirv); nv = np.array([-dirv[1], dirv[0]])
            p0, p1 = b - nv * r * .55, b + nv * r * .55; m = b - dirv * r * .25
            out.append(f'M{p0[0]:.1f} {p0[1]:.1f} Q{m[0]:.1f} {m[1]:.1f} {p1[0]:.1f} {p1[1]:.1f}')
    return ''.join(out)

def build(cfg):
    rng = np.random.default_rng(cfg['seed'])
    S = np.array([0., 0.]); W = np.array(cfg['wrist'], float)
    L = np.linalg.norm(W - S); dv = (W - S) / L; nv = np.array([-dv[1], dv[0]])
    b = cfg.get('bend', 30)
    C1 = S + dv * L * .35 + nv * b; C2 = S + dv * L * .72 + nv * b * .55
    Pc = cubic([S, C1, C2, W], 90); t = np.linspace(0, 1, 90)
    rr = cfg['r0'] + (cfg['r1'] - cfg['r0']) * t
    if cfg.get('segments'): rr = rr * (1 + .13 * np.abs(np.sin(t * np.pi * cfg['segments'])))
    armg = tube(Pc, rr)
    endd = Pc[-1] - Pc[-6]; hang = np.arctan2(endd[1], endd[0]) + cfg.get('wrist_bend', 0)
    hs = cfg.get('hs', 1.0)
    fings = [dict(f, segs=[(Lq * hs, da) for Lq, da in f['segs']]) for f in cfg['fingers']]
    thb = dict(cfg['thumb'], segs=[(Lq * hs, da) for Lq, da in cfg['thumb']['segs']])
    hg, tips, joints, palmC = hand(W, hang, cfg['palm_len'] * hs, cfg['palm_w'] * hs, fings, thb, cfg['rf'] * hs, cfg.get('taper', .78), cfg.get('knob', 1.13))
    sil = unary_union([armg, hg]).buffer(2.5, 24).buffer(-2.5, 24)
    extra = []  # (svg string) layered details
    pre = []    # drawn under shading (on base)
    kind = cfg['kind']
    if kind == 'boil':
        inner = sil.buffer(-3)
        boils = []
        tries = 0
        while len(boils) < cfg['n_boils'] and tries < 4000:
            tries += 1
            minx, miny, maxx, maxy = inner.bounds
            p = np.array([rng.uniform(minx, maxx), rng.uniform(miny, maxy)])
            if not inner.contains(Point(p)): continue
            r = rng.uniform(5, 13)
            if any(np.linalg.norm(p - q) < r + rq + 2 for q, rq in boils): continue
            if any(np.linalg.norm(p - tp) < 14 for tp, _, _ in tips): continue
            boils.append((p, r))
        bumps = [Point(p).buffer(r * .85, 24) for p, r in boils if sil.exterior.distance(Point(p)) < r]
        if bumps: sil = sil.union(unary_union(bumps)).buffer(1.5).buffer(-1.5)
    if kind == 'muck':
        ext = np.array(sil.exterior.coords)[:-1]
        nP = len(ext); ph = rng.uniform(0, 6.28, 4)
        k = np.arange(nP) / nP * 2 * np.pi
        noise = sum(np.sin(k * f + ph[i]) * a for i, (f, a) in enumerate([(9, 1.6), (23, 1.2), (51, .7), (97, .4)]))
        cen = np.array(sil.centroid.coords[0])
        prev = np.roll(ext, 1, 0); nxt = np.roll(ext, -1, 0); tg = nxt - prev
        nrm = np.stack([tg[:, 1], -tg[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-9
        sil = Polygon(ext + nrm * noise[:, None]).buffer(0)
        drips = []
        for x in cfg['drip_x']:
            ln = LineString([(x, -2000), (x, 2000)]).intersection(sil)
            ys = [c[1] for l in lines(ln) for c in l.coords]
            if not ys: continue
            y0 = max(ys) - 4; Ld = rng.uniform(14, 40)
            pts = resample([(x, y0), (x + rng.normal(0, 1.5), y0 + Ld)], 1.5)
            drips.append(tube(pts, np.linspace(6, 3.2, len(pts))).union(Point(pts[-1]).buffer(5.8, 20)))
        for tp, a, r in tips[1:3]:
            pts = resample([tp, tp + np.array([0, 22])], 1.5)
            drips.append(tube(pts, np.linspace(r * .9, 2.6, len(pts))).union(Point(pts[-1]).buffer(4.6, 20)))
        sil = sil.union(unary_union(drips)).buffer(1.2).buffer(-1.2)
    # shading geometry
    sh = sil.difference(affinity.translate(sil, LIGHT[0] * cfg.get('shade', 10), LIGHT[1] * cfg.get('shade', 10)))
    deep = sil.difference(affinity.translate(sil, LIGHT[0] * cfg.get('shade', 10) * 1.9, LIGHT[1] * cfg.get('shade', 10) * 1.9))
    s2 = sil.buffer(-3.2)
    hl = s2.difference(affinity.translate(s2, -LIGHT[0] * 4.5, -LIGHT[1] * 4.5))
    col = cfg['colors']
    # details
    if kind == 'boil':
        for i, (p, r) in enumerate(boils):
            c = Point(p).buffer(r, 32)
            cs = c.difference(affinity.translate(c, LIGHT[0] * r * .5, LIGHT[1] * r * .5))
            s = f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r:.1f}" fill="{col["boil"]}"/>'
            s += f'<path d="{P(cs)}" fill="{col["boilsh"]}"/>'
            if i % 3 == 0:
                s += f'<circle cx="{p[0]+r*.08:.1f}" cy="{p[1]+r*.1:.1f}" r="{r*.42:.1f}" fill="#C62A22"/><circle cx="{p[0]+r*.08:.1f}" cy="{p[1]+r*.1:.1f}" r="{r*.2:.1f}" fill="#F6E7B0"/>'
            s += f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r:.1f}" fill="none" stroke="{INK}" stroke-width="1.8"/>'
            s += f'<ellipse cx="{p[0]-r*.38:.1f}" cy="{p[1]-r*.42:.1f}" rx="{r*.28:.1f}" ry="{r*.18:.1f}" fill="#FFF8E0" opacity=".9" transform="rotate(-35 {p[0]-r*.38:.1f} {p[1]-r*.42:.1f})"/>'
            extra.append(s)
        p, r = max(boils, key=lambda b: b[1])
        x, y = p[0], p[1] + r * .6
        extra.append(f'<path d="M{x-3.5:.1f} {y:.1f} C{x-4:.1f} {y+10:.1f} {x-6:.1f} {y+16:.1f} {x:.1f} {y+22:.1f} C{x+6:.1f} {y+16:.1f} {x+4:.1f} {y+10:.1f} {x+3.5:.1f} {y:.1f}Z" fill="#EBC85A" stroke="{INK}" stroke-width="1.6"/><ellipse cx="{x-1.4:.1f}" cy="{y+15:.1f}" rx="1.2" ry="2.4" fill="#FFF8E0"/>')
    if kind == 'raze':
        inner = sil.buffer(-4.5); cracks = []
        def walk(p, a, n, w):
            pts = [p]
            for _ in range(n):
                a += rng.normal(0, .5); q = pts[-1] + 4.2 * np.array([np.cos(a), np.sin(a)])
                if not inner.contains(Point(q)): break
                pts.append(q)
                if rng.random() < .1 and w > 1.2: walk(q, a + rng.choice([-1, 1]) * rng.uniform(.6, 1.3), max(3, n // 2), w * .6)
            if len(pts) > 2: cracks.append((pts, w))
        minx, miny, maxx, maxy = inner.bounds
        for _ in range(cfg['n_cracks']):
            for _ in range(200):
                p = np.array([rng.uniform(minx, maxx), rng.uniform(miny, maxy)])
                if inner.contains(Point(p)): break
            walk(p, rng.uniform(0, 6.28), int(rng.integers(8, 20)), 1.0)
        for w_, c_, o_ in ((7.5, '#C62A22', .35), (4, '#FF5A1F', .85), (1.4, '#FFD27A', 1)):
            d = ''.join('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) for pts, w in cracks)
            extra.append(f'<path d="{d}" fill="none" stroke="{c_}" stroke-width="{w_}" stroke-linecap="round" stroke-linejoin="round" opacity="{o_}"/>')
        emb = ''
        for pts, w in cracks:
            for q in pts[::4]:
                if rng.random() < .35:
                    o = q + rng.normal(0, 4, 2); emb += f'<circle cx="{o[0]:.1f}" cy="{o[1]:.1f}" r="{rng.uniform(.7, 1.6):.1f}" fill="#FFB347"/>'
        extra.append(emb)
        rim = sil.buffer(-1).difference(sil.buffer(-4.5)).intersection(sh)
        extra.append(f'<path d="{P(rim)}" fill="#E0451E" opacity=".8"/>')
    if kind == 'grub':
        seg = cfg['segments']; out = ''
        for k in range(1, seg):
            tk = k / seg; i = int(tk * 89); p = Pc[i]; dd = Pc[min(i + 1, 89)] - Pc[max(i - 1, 0)]; dd /= np.linalg.norm(dd); nn = np.array([-dd[1], dd[0]])
            r = rr[i] * 1.3; m = p + dd * rr[i] * .28
            ln = LineString(list(map(tuple, [p - nn * r, m, p + nn * r]))).intersection(sil.buffer(-1.5))
            out += LP(lines(ln))
        for pts, r in joints:
            for j in range(1, len(pts) - 1):
                a, b_, c = pts[j - 1], pts[j], pts[j + 1]; dd = (c - a) / np.linalg.norm(c - a); nn = np.array([-dd[1], dd[0]])
                out += f'M{(b_-nn*r*.8)[0]:.1f} {(b_-nn*r*.8)[1]:.1f} Q{(b_+dd*r*.3)[0]:.1f} {(b_+dd*r*.3)[1]:.1f} {(b_+nn*r*.8)[0]:.1f} {(b_+nn*r*.8)[1]:.1f}'
        extra.append(f'<path d="{out}" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" opacity=".85"/>')
        sp = ''
        for k in range(1, seg):
            tk = (k - .5) / seg; i = int(tk * 89); p = Pc[i]; dd = Pc[min(i + 1, 89)] - Pc[max(i - 1, 0)]; dd /= np.linalg.norm(dd); nn = np.array([-dd[1], dd[0]])
            q = p + nn * rr[i] * .62
            sp += f'<ellipse cx="{q[0]:.1f}" cy="{q[1]:.1f}" rx="2.6" ry="1.5" fill="#5A2E22" transform="rotate({np.degrees(np.arctan2(dd[1], dd[0])):.0f} {q[0]:.1f} {q[1]:.1f})"/>'
        extra.append(sp)
    if kind == 'trip':
        eyes = cfg['eyes']; s_out = ''
        for (tt, off, sz, lid, irc) in eyes:
            if tt == 'palm': p = palmC; ang = hang
            else:
                i = int(tt * 89); p = Pc[i] + np.array([-(Pc[min(i+1,89)]-Pc[i])[1], (Pc[min(i+1,89)]-Pc[i])[0]]) / (np.linalg.norm(Pc[min(i+1,89)]-Pc[i]) + 1e-9) * rr[i] * off
                dd = Pc[min(i + 1, 89)] - Pc[max(i - 1, 0)]; ang = np.arctan2(dd[1], dd[0])
            deg = np.degrees(ang) + 90
            x, y = p
            s_out += f'<g transform="translate({x:.1f} {y:.1f}) rotate({deg:.0f})">'
            s_out += f'<ellipse rx="{sz:.1f}" ry="{sz*.72:.1f}" fill="#F4EAD2" stroke="{INK}" stroke-width="1.8"/>'
            s_out += f'<circle cx="{sz*.08:.1f}" cy="{sz*.05:.1f}" r="{sz*.48:.1f}" fill="{irc}" stroke="{INK}" stroke-width="1"/><circle cx="{sz*.08:.1f}" cy="{sz*.05:.1f}" r="{sz*.22:.1f}" fill="{INK}"/>'
            s_out += f'<circle cx="{-sz*.2:.1f}" cy="{-sz*.18:.1f}" r="{sz*.13:.1f}" fill="#fff"/>'
            if lid:
                s_out += f'<path d="M{-sz*1.05:.1f} 0 C{-sz*.6:.1f} {-sz*1.0:.1f} {sz*.6:.1f} {-sz*1.0:.1f} {sz*1.05:.1f} 0 C{sz*.5:.1f} {-sz*lid:.1f} {-sz*.5:.1f} {-sz*lid:.1f} {-sz*1.05:.1f} 0Z" fill="{col["base"]}" stroke="{INK}" stroke-width="1.8"/>'
            s_out += '</g>'
        extra.append(s_out)
    claws = ''
    if cfg.get('claw'):
        cf, cs_ = cfg['claw']
        for tp, a, r in tips:
            dvv = np.array([np.cos(a), np.sin(a)]); nvv = np.array([-dvv[1], dvv[0]])
            b0 = tp - dvv * r * .2 - nvv * r * .62; b1 = tp - dvv * r * .2 + nvv * r * .62
            ap = tp + dvv * r * cfg.get('claw_len', 1.7) + nvv * r * .35
            q0 = tp + dvv * r * 1.0 - nvv * r * .3
            claws += f'<path d="M{b0[0]:.1f} {b0[1]:.1f} Q{q0[0]:.1f} {q0[1]:.1f} {ap[0]:.1f} {ap[1]:.1f} L{b1[0]:.1f} {b1[1]:.1f}Z" fill="{cf}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
    gloss = ''
    if kind in ('muck', 'grub'):
        g2 = sil.buffer(-6)
        gl = g2.difference(affinity.translate(g2, -LIGHT[0] * 3, -LIGHT[1] * 3))
        gloss = f'<path d="{P(gl)}" fill="#FFFFFF" opacity="{0.55 if kind=="muck" else 0.6}"/>'
        dots = ''
        for _ in range(cfg.get('n_spec', 6)):
            for _ in range(100):
                minx, miny, maxx, maxy = g2.bounds; p = np.array([rng.uniform(minx, maxx), rng.uniform(miny, maxy)])
                if g2.contains(Point(p)) and not sh.contains(Point(p)): break
            dots += f'<ellipse cx="{p[0]:.1f}" cy="{p[1]:.1f}" rx="{rng.uniform(1.2, 2.6):.1f}" ry="{rng.uniform(.8, 1.4):.1f}" fill="#fff" opacity=".85" transform="rotate(-35 {p[0]:.1f} {p[1]:.1f})"/>'
        gloss += dots
        if kind == 'muck':
            bub = ''
            for _ in range(7):
                for _ in range(100):
                    minx, miny, maxx, maxy = g2.bounds; p = np.array([rng.uniform(minx, maxx), rng.uniform(miny, maxy)])
                    if g2.contains(Point(p)): break
                r = rng.uniform(2, 4.5)
                bub += f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r:.1f}" fill="none" stroke="{col["hl"]}" stroke-width="1.4"/><circle cx="{p[0]-r*.35:.1f}" cy="{p[1]-r*.35:.1f}" r="{r*.25:.1f}" fill="#fff" opacity=".8"/>'
            gloss += bub

    # ---- anatomy: tendons, veins, wrist wrinkles, nails ----
    hd = np.array([np.cos(hang), np.sin(hang)]); hn = np.array([-hd[1], hd[0]])
    tsh = ''; thi = ''
    if cfg.get('tendons', True):
        for pts, r in joints[:-1]:
            b0 = pts[0]; st = W + (b0 - W) * .12 + hd * 2
            mid = (st + b0) / 2 + hn * rng.normal(0, 1.5)
            tsh += f'M{st[0]+1.6:.1f} {st[1]+2.2:.1f} Q{mid[0]+1.6:.1f} {mid[1]+2.2:.1f} {b0[0]+1.6:.1f} {b0[1]+2.2:.1f}'
            thi += f'M{st[0]-.6:.1f} {st[1]-.8:.1f} Q{mid[0]-.6:.1f} {mid[1]-.8:.1f} {b0[0]-.6:.1f} {b0[1]-.8:.1f}'
    vsh = ''; vhi = ''
    if cfg.get('veins', True):
        for side, t0, t1 in ((1, .3, .97), (-1, .55, .9)):
            ii = np.arange(int(t0 * 89), int(t1 * 89))
            dd = np.gradient(Pc, axis=0)[ii]; dd /= np.linalg.norm(dd, axis=1)[:, None]; nn = np.stack([-dd[:, 1], dd[:, 0]], 1)
            wig = np.sin(np.linspace(0, rng.uniform(5, 9), len(ii)) + rng.uniform(0, 6)) * .12 + side * .32
            vp = Pc[ii] + nn * (rr[ii] * wig)[:, None]
            vsh += 'M' + ' L'.join(f'{x+1.4:.1f} {y+2:.1f}' for x, y in vp)
            vhi += 'M' + ' L'.join(f'{x-.6:.1f} {y-.8:.1f}' for x, y in vp)
    wr = ''
    for k in (5, 11, 17):
        c0 = W - hd * k; ww = cfg['r1'] * .85
        a_ = c0 - hn * ww; b_ = c0 + hn * ww; m_ = c0 + hd * 3.5
        wr += f'M{a_[0]:.1f} {a_[1]:.1f} Q{m_[0]:.1f} {m_[1]:.1f} {b_[0]:.1f} {b_[1]:.1f}'
    anat_svg = (f'<path d="{tsh}" fill="none" stroke="{INK}" stroke-width="2.2" opacity=".35" stroke-linecap="round"/>'
                f'<path d="{thi}" fill="none" stroke="#FFF6E0" stroke-width="1.8" opacity=".35" stroke-linecap="round"/>'
                f'<path d="{vsh}" fill="none" stroke="{INK}" stroke-width="3" opacity=".3" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{vhi}" fill="none" stroke="#FFF6E0" stroke-width="1.6" opacity=".3" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{wr}" fill="none" stroke="{INK}" stroke-width="1.6" opacity=".55" stroke-linecap="round"/>')
    nails = ''
    if cfg.get('nail'):
        nc, nd_ = cfg['nail']
        for tp, a, r in tips:
            dv_ = np.array([np.cos(a), np.sin(a)]); c_ = tp - dv_ * r * .5
            deg = np.degrees(a); L_ = r * 1.15; Wn = r * .95
            nails += f'<g transform="translate({c_[0]:.1f} {c_[1]:.1f}) rotate({deg:.0f})">'
            nails += f'<path d="M{-L_/2:.1f} {-Wn*.38:.1f} Q{-L_*.1:.1f} {-Wn*.55:.1f} {L_*.32:.1f} {-Wn*.42:.1f} Q{L_*.72:.1f} {-Wn*.1:.1f} {L_*.55:.1f} {Wn*.2:.1f} Q{L_*.4:.1f} {Wn*.5:.1f} {-L_*.05:.1f} {Wn*.46:.1f} Q{-L_*.45:.1f} {Wn*.4:.1f} {-L_/2:.1f} {-Wn*.38:.1f}Z" fill="{nc}" stroke="{INK}" stroke-width="1.4"/><path d="M{-L_*.3:.1f} {-Wn*.25:.1f} Q{L_*.05:.1f} {-Wn*.34:.1f} {L_*.3:.1f} {-Wn*.22:.1f}" fill="none" stroke="#FFF4D8" stroke-width="1.1" opacity=".75"/>'
            nails += f'<path d="M{L_*.18:.1f} {-Wn*.42:.1f} Q{L_*.5:.1f} 0 {L_*.18:.1f} {Wn*.42:.1f}" fill="none" stroke="{nd_}" stroke-width="{max(1.6, r*.28):.1f}" stroke-linecap="round"/>'
            nails += f'<path d="M{-L_*.3:.1f} {-Wn*.15:.1f} L{L_*.05:.1f} {Wn*.1:.1f}" stroke="{INK}" stroke-width=".9" opacity=".7"/>'
            nails += '</g>'
    # assemble
    minx, miny, maxx, maxy = sil.buffer(16).bounds
    for tp, a, r in tips:
        minx, miny = min(minx, tp[0] - 30), min(miny, tp[1] - 30); maxx, maxy = max(maxx, tp[0] + 30), max(maxy, tp[1] + 30)
    vx, vy, vw, vh = np.floor(minx), np.floor(miny), np.ceil(maxx - minx), np.ceil(maxy - miny)
    fe = S + dv * 150
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.0f} {vy:.0f} {vw:.0f} {vh:.0f}" width="{vw:.0f}" height="{vh:.0f}">',
           '<defs>', f'<clipPath id="c"><path d="{P(sil)}"/></clipPath>',
           f'<linearGradient id="f" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{fe[0]:.1f}" y2="{fe[1]:.1f}"><stop offset="0" stop-color="{INK}" stop-opacity="1"/><stop offset=".45" stop-color="{INK}" stop-opacity=".82"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient>',
           '</defs>',
           f'<path d="{P(sil)}" fill="{col["base"]}"/>',
           '<g clip-path="url(#c)">',
           f'<path d="{P(sh)}" fill="{col["sh"]}"/>',
           f'<path d="{LP(hatch(deep.buffer(-1.5), cfg.get("hatch", 5.5)))}" fill="none" stroke="{INK}" stroke-width="1.3" opacity=".75" stroke-linecap="round"/>',
           f'<path d="{P(hl)}" fill="{col["hl"]}" opacity=".95"/>',
           *extra, gloss,
           anat_svg,
           f'<path d="{creases(joints)}" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round" opacity=".8"/>',
           '</g>', claws, nails,
           f'<path d="{P(sil)}" fill="none" stroke="{INK}" stroke-width="{cfg.get("ink", 4.5)}" stroke-linejoin="round"/>',
           f'<path d="{P(sil)}" fill="url(#f)"/>',
           '</svg>']
    meta = {'vb': [float(vx), float(vy), float(vw), float(vh)], 'wrist': [float(W[0]), float(W[1])], 'tips': [[round(float(tp[0]), 1), round(float(tp[1]), 1)] for tp, a, r in tips], 'palm': [round(float(palmC[0]), 1), round(float(palmC[1]), 1)]}
    return '\n'.join(svg), meta

CFG = {
 'boil': dict(kind='boil', seed=3, wrist=(190, -128), bend=-26, r0=33, r1=25, hs=1.75, palm_len=46, palm_w=50, rf=9.5, n_boils=24,
              fingers=[dict(t=-1, a=-.5, segs=[(22, -.08), (16, -.15), (11, -.2)]), dict(t=-.35, a=-.16, segs=[(25, -.04), (18, -.1), (12, -.15)]),
                       dict(t=.35, a=.14, segs=[(24, .04), (17, .1), (12, .14)]), dict(t=1, a=.46, segs=[(19, .1), (14, .16), (10, .2)])],
              thumb=dict(along=.32, side=-1, a=-1.25, segs=[(20, .25), (15, .3)]),
              colors=dict(base='#D99C1E', sh='#9A6408', hl='#F2C862', boil='#F7D774', boilsh='#A8700E'), nail=('#D2AE5E', '#3A2410')),
 'raze': dict(kind='raze', seed=8, wrist=(215, 34), bend=-22, r0=31, r1=23, hs=1.75, palm_len=44, palm_w=46, rf=8.5, n_cracks=16,
              fingers=[dict(t=-1, a=-.52, segs=[(23, -.06), (17, -.12), (12, -.1)]), dict(t=-.35, a=-.17, segs=[(26, -.05), (19, -.08), (13, -.06)]),
                       dict(t=.35, a=.16, segs=[(25, .06), (18, .1), (12, .1)]), dict(t=1, a=.5, segs=[(20, .12), (15, .2), (10, .2)])],
              thumb=dict(along=.3, side=-1, a=-1.3, segs=[(20, .2), (15, .28)]),
              colors=dict(base='#2E2925', sh='#151210', hl='#6E6258'), claw=('#151110', 1), claw_len=2.2),
 'grub': dict(kind='grub', seed=5, veins=False, tendons=False, wrist=(-190, -66), bend=24, r0=35, r1=28, segments=6, hs=1.6, palm_len=40, palm_w=54, rf=13, taper=.85, n_spec=8,
              fingers=[dict(t=-1, a=-.45, segs=[(19, -.1), (14, -.18)]), dict(t=0, a=0, segs=[(22, .02), (16, .05)]), dict(t=1, a=.45, segs=[(18, .12), (13, .2)])],
              thumb=dict(along=.3, side=1, a=1.2, segs=[(16, -.2), (12, -.3)], r=1.0),
              colors=dict(base='#F0D9C0', sh='#C29A80', hl='#FFF6EA')),
 'muck': dict(kind='muck', seed=11, wrist=(-165, 66), bend=-18, r0=33, r1=25, hs=1.7, palm_len=44, palm_w=50, rf=9.5, n_spec=7, drip_x=[-36, -70, -104, -136],
              fingers=[dict(t=-1, a=-.5, segs=[(22, -.05), (16, -.1), (11, -.1)]), dict(t=-.35, a=-.15, segs=[(25, -.02), (18, -.05), (12, -.05)]),
                       dict(t=.35, a=.15, segs=[(24, .03), (17, .06), (12, .08)]), dict(t=1, a=.48, segs=[(19, .08), (14, .12), (10, .14)])],
              thumb=dict(along=.3, side=1, a=1.25, segs=[(20, -.22), (15, -.28)]),
              colors=dict(base='#5C4B30', sh='#3A2E1C', hl='#94805A')),
 'trip': dict(kind='trip', seed=2, wrist=(-150, -64), bend=20, r0=23, r1=16, hs=1.65, palm_len=34, palm_w=40, rf=6.2, knob=1.32, taper=.72, shade=7, hatch=5,
              fingers=[dict(t=-1, a=-.7, segs=[(24, -.12), (19, -.18), (15, -.2)]), dict(t=-.5, a=-.32, segs=[(28, -.06), (22, -.1), (17, -.12)]),
                       dict(t=0, a=0, segs=[(30, 0), (24, .02), (18, .04)]), dict(t=.5, a=.32, segs=[(28, .06), (22, .1), (17, .12)]), dict(t=1, a=.68, segs=[(23, .14), (18, .2), (14, .22)])],
              thumb=dict(along=.25, side=1, a=1.35, segs=[(20, -.2), (16, -.28)], r=1.15),
              eyes=[(.28, -.1, 10, 0, '#E3A51C'), (.5, .22, 12, .25, '#A8A294'), (.72, -.22, 9.5, 0, '#E3A51C'), ('palm', 0, 15, 0, '#E3A51C')],
              colors=dict(base='#C62A22', sh='#86140F', hl='#EE6B5F'), claw=('#F4EAD2', 1), claw_len=1.2),
}
meta = {}
for name, cfg in CFG.items():
    svg, m = build(cfg)
    open(f'{OUT}/arm-{name}.svg', 'w').write(svg); meta[name] = m
json.dump(meta, open(f'{OUT}/arms.json', 'w'), indent=1)
print(json.dumps(meta))
