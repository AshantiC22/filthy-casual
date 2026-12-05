import os
import re, sys
mode = sys.argv[1]  # desktop | mobile
P = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'canvas'), '')
if mode == 'desktop':
    W = open(P + 'Watchers.dc.html').read(); Hh = open(P + 'Hero.dc.html').read()
    WID, NAV_H, HERO_TOP, HERO_H = 1440, 340, 140, 900
else:
    W = open(P + 'WatchersMobile.dc.html').read(); Hh = open(P + 'HeroMobile.dc.html').read()
    WID, NAV_H, HERO_TOP, HERO_H = 390, 250, 110, 844
PAGE_H = HERO_TOP + HERO_H

def style_lines(src):
    a = src.index('<style>') + 7; b = src.index('</style>')
    return [l for l in src[a:b].strip().split('\n') if l.strip()]
wl = style_lines(W); hl = style_lines(Hh)
drop_prefix = ('body{', 'a{', 'button{', '.grime{', '.bulb,.beadB,.drip{', '.bulb{', '@keyframes beadB', '@keyframes bulb', '@keyframes drip', ':focus-visible', '@media (prefers-reduced-motion')
hl2 = []
for l in hl:
    if l.startswith(drop_prefix): continue
    if l.startswith('.beadB{'): continue
    if l.startswith('.paper{'): l = l.replace('.paper{', '.paper2{')
    if l.startswith('.edge-p{') or l.startswith('.sc-m{'): continue
    hl2.append(l)
css = '\n'.join(wl + hl2 + ['.navwrap a,.navwrap button{pointer-events:auto}'])
if '@keyframes beadB' not in css:  # mobile navbar defines beadB already; desktop too
    pass

# ---- navbar inner markup (after its filter defs, up to the root close) ----
w_root = W.index('<div class="grime" onPointerMove="{{move}}"')
w_defs_a = W.index('<svg width="0" height="0"', w_root); w_defs_b = W.index('</svg>', w_defs_a) + 6
defs = W[w_defs_a:w_defs_b].replace('width="300" height="480"', 'width="480" height="480"')
w_end = W.index('</div>\n</x-dc>')
nav_inner = W[w_defs_b:w_end]

# ---- hero inner markup (after its defs, up to root close) ----
h_root = Hh.index('<div ref="{{rootRef}}"')
h_defs_a = Hh.index('<svg width="0" height="0"', h_root); h_defs_b = Hh.index('</svg>', h_defs_a) + 6
h_end = Hh.index('</div>\n</x-dc>')
hero_inner = Hh[h_defs_b:h_end].replace('class="tb paper"', 'class="tb paper2"')
if mode == 'desktop':
    old = '<img src="/_blob/2f36e4d5ba9243296c6cc729a2529e07" alt="" style="position: absolute; left: 0; top: 0; width: 1440px; height: 900px">'
    assert old in hero_inner
    hero_inner = hero_inner.replace(old, '<img src="/_blob/2f36e4d5ba9243296c6cc729a2529e07" alt="" style="position: absolute; left: 0; top: 0; width: 1440px; height: 900px; -webkit-mask-image: linear-gradient(to bottom, transparent 0, #000 130px); mask-image: linear-gradient(to bottom, transparent 0, #000 130px)">')
else:
    old = '<img src="/_blob/2f36e4d5ba9243296c6cc729a2529e07" alt="" style="position: absolute; left: -1552px; top: -140px; width: 1944px; height: 1215px">'
    assert old in hero_inner
    hero_inner = hero_inner.replace(old, '<img src="/_blob/2f36e4d5ba9243296c6cc729a2529e07" alt="" style="position: absolute; left: -1552px; top: -140px; width: 1944px; height: 1215px; -webkit-mask-image: linear-gradient(to bottom, transparent 150px, #000 250px); mask-image: linear-gradient(to bottom, transparent 150px, #000 250px)">')
    old = 'mask-image: linear-gradient(to bottom, #000 82%, transparent 100%)">'
    assert hero_inner.count(old) == 1
    hero_inner = hero_inner.replace('-webkit-mask-image: linear-gradient(to bottom, #000 82%, transparent 100%); mask-image: linear-gradient(to bottom, #000 82%, transparent 100%)">',
                                    '-webkit-mask-image: linear-gradient(to bottom, transparent 0, #000 12%, #000 82%, transparent 100%); mask-image: linear-gradient(to bottom, transparent 0, #000 12%, #000 82%, transparent 100%)">')

# ---- JS pieces ----
blood = W[W.index('  blood(s, half, run, w0, seed) {'):W.index('  renderVals() {')]
specs = Hh[Hh.index('  specs() {'):Hh.index('  aim() {')]
w_rv = W[W.index('  renderVals() {'):]
h_rv = Hh[Hh.index('  renderVals() {'):]
if mode == 'desktop':
    eye_aim_k, eye_hot = 150, 120
    nav_init = "this._blood = [\n        this.blood(66, 50, 92, 7.5, 1.3), this.blood(34, 50, 0, 0, 2.1), this.blood(48, 50, 70, 6.5, 2.7),\n        this.blood(28, 50, 0, 0, 3.4), this.blood(42, 50, 92, 6, 4.1)\n      ];"
    n_eyes = 5
    nav_vals = w_rv[w_rv.index('    const look = this.state && this.state.look;'):w_rv.index('    return { groups: groups')]
    nav_ret = 'groups: groups'
    arm_map = "const r = el.getBoundingClientRect(), sc = r.width / 1440 || 1;\n    const px = (p.x - r.left) / sc, py = (p.y - r.top) / sc;"
else:
    eye_aim_k, eye_hot = 110, 70
    nav_init = "this._blood = [this.blood(46, 36, 70, 6.2, 1.8), this.blood(32, 36, 0, 0, 3.1)];"
    n_eyes = 2
    nav_vals = w_rv[w_rv.index('    const look = this.state && this.state.look;'):w_rv.index('    return { e0: eye(0)')]
    nav_ret = 'e0: eye(0), e1: eye(1)'
    arm_map = "const r = el.getBoundingClientRect(), sc = r.width / 390 || 1;\n    const px = ((p.x - r.left) / sc + 129) / 0.45, py = ((p.y - r.top) / sc + 9.5) / 0.45;"
hero_vals = h_rv[h_rv.index('    const st = this.state || {};'):h_rv.index('    return {\n      arms: arms')]
hero_vals = hero_vals.replace('const look = st.look, down = st.down', 'const reach = st.reach, down = st.down').replace('const l = look && look[i];\n      const rot', 'const l = reach && reach[i];\n      const rot')
assert 'reach && reach[i]' in hero_vals
js = f'''<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{WID},"height":{PAGE_H}}}}}'>
class Component extends DCLogic {{
  componentWillUnmount() {{
    if (this._raf) cancelAnimationFrame(this._raf);
    clearTimeout(this._idle);
    (this._tm || []).forEach(clearTimeout);
  }}
  aimEyes(p) {{
    return (this._els || []).map(function (el) {{
      if (!el) return null;
      const r = el.getBoundingClientRect();
      const dx = p.x - (r.left + r.width / 2), dy = p.y - (r.top + r.height / 2);
      const d = Math.hypot(dx, dy) || 1, m = r.width * 0.15, k = Math.min(1, d / {eye_aim_k});
      return {{ x: dx / d * m * k, y: dy / d * m * k, hot: d < {eye_hot} }};
    }});
  }}
  aimArms(p) {{
    const el = this._hero;
    if (!el) return null;
    {arm_map}
    return this._A.map(function (A) {{
      const a0 = Math.atan2(A.w[1], A.w[0]), a = Math.atan2(py - A.sy, px - A.sx);
      let d = a - a0;
      while (d > Math.PI) d -= 2 * Math.PI;
      while (d < -Math.PI) d += 2 * Math.PI;
      const dist = Math.hypot(px - A.sx, py - A.sy);
      const rot = dist < 820 ? Math.max(-16, Math.min(16, d * 57.3 * 0.45)) : 0;
      const hx = A.sx + A.palm[0] * A.k, hy = A.sy + A.palm[1] * A.k;
      const lunge = 1 + 0.08 * Math.max(0, 1 - Math.hypot(px - hx, py - hy) / 240);
      return {{ rot: rot, lunge: lunge }};
    }});
  }}
  frame() {{
    this._raf = 0;
    const p = this._pt;
    if (!p) return;
    this.setState({{ look: this._eyesIdle ? null : this.aimEyes(p), reach: this.aimArms(p) }});
  }}
{blood}{specs}  renderVals() {{
    if (!this._init) {{
      this._init = true;
      this._els = [];
      this._refs = [{', '.join(str(i) for i in range(n_eyes))}].map((i) => (el) => {{ this._els[i] = el; }});
      {nav_init}
      this._A = this.specs();
      this._tm = [];
      this._heroRef = (el) => {{ this._hero = el; }};
      this._move = (e) => {{
        this._pt = {{ x: e.clientX, y: e.clientY }};
        this._eyesIdle = false;
        if (!this._raf) this._raf = requestAnimationFrame(() => this.frame());
        clearTimeout(this._idle);
        this._idle = setTimeout(() => {{ this._eyesIdle = true; this.setState({{ look: null }}); }}, 2600);
      }};
      this._leave = () => {{ this._pt = null; clearTimeout(this._idle); this.setState({{ look: null, reach: null }}); }};
      this._knock = [0, 1, 2, 3].map((i) => () => {{
        const cur = (this.state && this.state.down) || [false, false, false, false];
        if (cur[i]) return;
        const down = cur.slice(); down[i] = true;
        this.setState({{ down: down }});
        this._tm.push(setTimeout(() => {{
          const d2 = ((this.state && this.state.down) || [false, false, false, false]).slice(); d2[i] = false;
          this.setState({{ down: d2, thud: true }});
          this._tm.push(setTimeout(() => this.setState({{ thud: false }}), 340));
        }}, 2600));
      }});
    }}
{nav_vals}{hero_vals}    return {{
      {nav_ret}, arms: arms, heroRef: this._heroRef, move: this._move, leave: this._leave,
      thudCls: st.thud ? 'thud' : '',
      knock0: this._knock[0], knock1: this._knock[1], knock2: this._knock[2], knock3: this._knock[3],
      cls0: cls(0), cls1: cls(1), cls2: cls(2), cls3: cls(3)
    }};
  }}
}}
</script>
</body>
</html>
'''
title = 'Home — Navbar + Hero' + (' (mobile)' if mode == 'mobile' else '')
html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Ultra&amp;family=Barlow+Condensed:wght@600;700;800&amp;family=Courier+Prime:wght@400;700&amp;display=swap" rel="stylesheet">
<style>
{css}
</style>
</helmet>
<div class="grime" onPointerMove="{{{{move}}}}" onPointerLeave="{{{{leave}}}}" style="position: relative; width: {WID}px; height: {PAGE_H}px; overflow: hidden; background-color: #0B0A09; font-family: 'Barlow Condensed', sans-serif; color: #E6D7B8">

{defs}

<div ref="{{{{heroRef}}}}" style="position: absolute; left: 0; top: {HERO_TOP}px; width: {WID}px; height: {HERO_H}px; z-index: 1">
{hero_inner}</div>

<div class="navwrap" style="position: absolute; left: 0; top: 0; width: {WID}px; height: {NAV_H}px; z-index: 10; pointer-events: none">
{nav_inner}</div>

</div>
</x-dc>
{js}'''
out = P + ('Home.dc.html' if mode == 'desktop' else 'HomeMobile.dc.html')
open(out, 'w').write(html)
print(out, len(html))
