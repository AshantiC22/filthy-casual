import os
P = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'canvas'), '')
U = dict(front='/_blob/2c4675f868c2d79d92c10793b59100eb', back='/_blob/f27ef8f59604d1f1fd896680cd8823e1',
         ffront='/_blob/1f7581c47eedcbd8a4474256d16387c1', fback='/_blob/878ba4ebfdbea506d9e0eb0aa8f28d0d',
         mustard='/_blob/1a702a227f673ac04085a77bacd55f5d', crimson='/_blob/110d4607f0bf0f8ce49d4c94cbc93828', bone='/_blob/2cef2550499656fa55ae98f893dbb67b',
         logo='/_blob/779f18fb7fa68f8cac575eb21e5b6f13', wall='/_blob/7e97e77ddad74a4be3618df3bd626b5c', grime='/_blob/9870706837a97aa218bac3c6917546ad',
         paper='/_blob/efc3fc7402b92a4ff5ca1d65d00517f6')
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Anton&amp;family=Ultra&amp;family=Barlow+Condensed:wght@500;600;700;800&amp;family=Courier+Prime:wght@400;700&amp;display=swap" rel="stylesheet">'
def page(title, w, h, css, body):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONTS}
<style>
body{{margin:0;background:#0B0A09}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {{}};
  }}
}}
</script>
</body>
</html>
'''
S = .88
def fx(x, L): return L + x * S
look_css = f'''.grime{{background-image:url({U['grime']})}}
.dust{{animation:dust .5s steps(3) infinite}}
@keyframes dust{{0%{{background-position:0 0}}33%{{background-position:-90px 40px}}66%{{background-position:60px -70px}}100%{{background-position:-30px 110px}}}}
.chip{{display:flex;align-items:center;gap:8px;font-family:'Courier Prime',monospace;font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#CFC3A8}}'''
FL, BL, TOP = 500, 870, 70
look = f'''<div style="position: relative; width: 1440px; height: 1000px; overflow: hidden; background-color: #0B0A09; font-family: 'Barlow Condensed', sans-serif; color: #E6D7B8">
<img src="{U['wall']}" alt="" style="position: absolute; left: -300px; top: 0; width: 1740px; height: 1088px">
<div aria-hidden="true" style="position: absolute; left: 480px; top: 30px; width: 900px; height: 960px; background: radial-gradient(ellipse at 50% 46%, rgba(227,165,28,0.15), rgba(227,165,28,0) 62%); mix-blend-mode: screen"></div>
<img src="{U['front']}" alt="Illustration of a Black woman wearing the FILTHY CASUAL Rip Set, front view, hand on hip" style="position: absolute; left: {FL}px; top: {TOP}px; width: {420*S:.0f}px; height: {1000*S:.0f}px; filter: drop-shadow(16px 22px 18px rgba(0,0,0,0.75))">
<img src="{U['back']}" alt="Back view of the Rip Set showing the torn-paper logo, waistband and glute contour line" style="position: absolute; left: {BL}px; top: {TOP}px; width: {420*S:.0f}px; height: {1000*S:.0f}px; filter: drop-shadow(16px 22px 18px rgba(0,0,0,0.75))">
<img src="{U['logo']}" alt="" style="position: absolute; left: {fx(210, BL) - 18:.0f}px; top: {TOP + 196*S:.0f}px; width: 36px; height: auto; opacity: 0.95">
<p aria-hidden="true" style="position: absolute; left: {fx(210, BL) - 50:.0f}px; top: {TOP + 344*S:.0f}px; width: 100px; margin: 0; text-align: center; font-family: 'Ultra', serif; font-size: 7px; letter-spacing: 0.12em; color: #6A625A">FILTHY CASUAL</p>
<div class="grime dust" aria-hidden="true" style="position: absolute; inset: 0; pointer-events: none; opacity: 0.45; mix-blend-mode: screen"></div>
<div aria-hidden="true" style="position: absolute; inset: 0; pointer-events: none; background: radial-gradient(ellipse at 55% 46%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.6) 100%)"></div>
<div style="position: absolute; left: 72px; top: 150px; width: 390px">
<p style="margin: 0; font-family: 'Courier Prime', monospace; font-size: 13px; font-weight: 700; letter-spacing: 0.2em; text-transform: uppercase; color: #E3A51C">Gym collection · Concept 01</p>
<h1 style="margin: 10px 0 0; font-family: 'Anton', sans-serif; font-weight: 400; font-size: 76px; line-height: 0.95; text-transform: uppercase; color: #E6D7B8">The Rip Set</h1>
<p style="margin: 16px 0 0; font-size: 19px; font-weight: 600; line-height: 1.4; color: #CFC3A8">Long-sleeve crop top and high-waist leggings. Torn-edge contour lines, a ransom-letter waistband, and a fit built to lift in.</p>
<ul style="margin: 26px 0 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 12px; font-size: 17px; font-weight: 700; letter-spacing: 0.04em; text-transform: uppercase">
<li style="display: flex; gap: 12px; align-items: baseline"><span style="font-family: 'Courier Prime', monospace; font-size: 13px; color: #E3A51C">01</span>Rip-line contours down arms and legs</li>
<li style="display: flex; gap: 12px; align-items: baseline"><span style="font-family: 'Courier Prime', monospace; font-size: 13px; color: #E3A51C">02</span>Torn-paper FC badges, chest and hip</li>
<li style="display: flex; gap: 12px; align-items: baseline"><span style="font-family: 'Courier Prime', monospace; font-size: 13px; color: #E3A51C">03</span>Logo on the upper back, wordmark waistband</li>
<li style="display: flex; gap: 12px; align-items: baseline"><span style="font-family: 'Courier Prime', monospace; font-size: 13px; color: #E3A51C">04</span>Thumbhole cuffs, ribbed underband</li>
</ul>
<p style="margin: 34px 0 10px; font-family: 'Courier Prime', monospace; font-size: 12px; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase; color: #8F897E">Colourways</p>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px 18px">
<span class="chip"><span style="width: 22px; height: 22px; background-color: #1D1B19; border: 2px solid #D9C8A6"></span>Black / Bone</span>
<span class="chip"><span style="width: 22px; height: 22px; background-color: #C9921C; border: 2px solid #0B0A09; outline: 1px solid #3A3733"></span>Mustard / Black</span>
<span class="chip"><span style="width: 22px; height: 22px; background-color: #A3231B; border: 2px solid #0B0A09; outline: 1px solid #3A3733"></span>Crimson / Black</span>
<span class="chip"><span style="width: 22px; height: 22px; background-color: #D6C5A2; border: 2px solid #0B0A09"></span>Bone / Black</span>
</div>
</div>
</div>'''
open(P + 'GymLookbook.dc.html', 'w').write(page('The Rip Set — lookbook', 1440, 1000, look_css, look))

# ---------------- tech sheet ----------------
TS = .82
tech_css = f'''.paper{{background:#E6D7B8 url({U['paper']})}}
.num{{position:absolute;width:24px;height:24px;margin:-12px 0 0 -12px;border-radius:50%;background-color:#C62A22;color:#F4EAD2;display:flex;align-items:center;justify-content:center;font:700 12px/1 'Courier Prime',monospace;box-shadow:0 0 0 2px #0B0A09}}
.spec li{{display:grid;grid-template-columns:28px minmax(0,1fr);gap:8px;align-items:baseline}}
.spec b{{font-family:'Courier Prime',monospace;font-size:12px;color:#9E1F19}}'''
FA, BA, TT = 40, 380, 110
def num(n, x, y, L): return f'<span class="num" style="left: {L + x*TS:.0f}px; top: {TT + y*TS:.0f}px">{n}</span>'
nums_f = [(1, 124, 300), (2, 262, 214), (3, 210, 292), (4, 108, 458), (5, 210, 351), (6, 156, 560), (7, 262, 402)]
nums_b = [(8, 210, 214), (9, 210, 351), (10, 186, 494), (11, 232, 362)]
tech = f'''<div class="paper" style="position: relative; width: 1440px; height: 1000px; overflow: hidden; color: #0B0A09; font-family: 'Barlow Condensed', sans-serif">
<p style="position: absolute; left: 48px; top: 36px; margin: 0; font-family: 'Courier Prime', monospace; font-size: 13px; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase">Front</p>
<p style="position: absolute; left: 388px; top: 36px; margin: 0; font-family: 'Courier Prime', monospace; font-size: 13px; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase">Back</p>
<img src="{U['ffront']}" alt="Technical drawing of the Rip Set, front" style="position: absolute; left: {FA}px; top: {TT}px; width: {420*TS:.0f}px; height: {1000*TS:.0f}px">
<img src="{U['fback']}" alt="Technical drawing of the Rip Set, back" style="position: absolute; left: {BA}px; top: {TT}px; width: {420*TS:.0f}px; height: {1000*TS:.0f}px">
<img src="{U['logo']}" alt="" style="position: absolute; left: {BA + 210*TS - 17:.0f}px; top: {TT + 196*TS:.0f}px; width: 34px; height: auto">
<p aria-hidden="true" style="position: absolute; left: {BA + 210*TS - 50:.0f}px; top: {TT + 345*TS:.0f}px; width: 100px; margin: 0; text-align: center; font-family: 'Ultra', serif; font-size: 7px; letter-spacing: 0.12em; color: #6A625A">FILTHY CASUAL</p>
{''.join(num(n, x, y, FA) for n, x, y in nums_f)}
{''.join(num(n, x, y, BA) for n, x, y in nums_b)}
<div style="position: absolute; left: 760px; top: 36px; width: 630px">
<p style="margin: 0; font-family: 'Courier Prime', monospace; font-size: 13px; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase; color: #9E1F19">Tech sheet · concept, not production-ready</p>
<h2 style="margin: 6px 0 0; font-family: 'Anton', sans-serif; font-weight: 400; font-size: 46px; line-height: 1; text-transform: uppercase">The Rip Set</h2>
<p style="margin: 8px 0 0; font-size: 17px; font-weight: 600; line-height: 1.4">Long-sleeve crop top + high-waist full-length leggings. Matte 4-way-stretch nylon/elastane, squat-proof weight. Sizes [SIZE RANGE].</p>
<ol class="spec" style="margin: 18px 0 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 6px; font-size: 16px; font-weight: 600; line-height: 1.3">
<li><b>01</b><span><strong>Rip-line contours</strong> — torn-edge double line + grime speckle, outer arms</span></li>
<li><b>02</b><span><strong>Chest badge</strong> — mini torn-paper FC tiles, silicone heat transfer</span></li>
<li><b>03</b><span><strong>Underband</strong> — ribbed, torn top edge, tonal slogan text</span></li>
<li><b>04</b><span><strong>Cuffs</strong> — ribbed, with thumbholes</span></li>
<li><b>05</b><span><strong>Waistband</strong> — high-rise, double-layer, ribbed, no-dig</span></li>
<li><b>06</b><span><strong>Leg rip-lines</strong> — torn-edge detail down the outer leg, waist to ankle</span></li>
<li><b>07</b><span><strong>Hip badge</strong> — smaller FC badge, left hip</span></li>
<li><b>08</b><span><strong>Upper-back logo</strong> — torn-paper mark, silicone transfer or woven patch</span></li>
<li><b>09</b><span><strong>Back waistband</strong> — tonal FILTHY CASUAL wordmark</span></li>
<li><b>10</b><span><strong>Glute contour</strong> — torn-edge sculpt line + centre-back seam</span></li>
<li><b>11</b><span><strong>Key pocket</strong> — hidden in the back waistband</span></li>
</ol>
<p style="margin: 16px 0 0; padding-top: 12px; border-top: 2px dashed #0B0A09; font-size: 15px; font-weight: 600; line-height: 1.4"><strong>Decoration:</strong> on 4-way stretch, use silicone heat transfers or flock for the badges and rip lines. Standard DTF can crack when the fabric stretches, so stretch-test any transfer on real samples first. A seamless (circular-knit) version could knit the rip lines in, but factory minimums are much higher.</p>
</div>
<p style="position: absolute; left: 760px; top: 706px; margin: 0; font-family: 'Courier Prime', monospace; font-size: 13px; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase">Colourways</p>
<div style="position: absolute; left: 760px; top: 730px; width: 630px; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px">
<figure style="margin: 0; display: flex; flex-direction: column; align-items: center"><img src="{U['ffront']}" alt="Black and Bone colourway" style="width: 104px; height: 248px; object-fit: cover; object-position: 50% 0"><figcaption style="margin-top: -12px; font-family: 'Courier Prime', monospace; font-size: 11px; font-weight: 700; text-transform: uppercase">Black / Bone</figcaption></figure>
<figure style="margin: 0; display: flex; flex-direction: column; align-items: center"><img src="{U['mustard']}" alt="Mustard and Black colourway" style="width: 104px; height: 248px; object-fit: cover; object-position: 50% 0"><figcaption style="margin-top: -12px; font-family: 'Courier Prime', monospace; font-size: 11px; font-weight: 700; text-transform: uppercase">Mustard / Black</figcaption></figure>
<figure style="margin: 0; display: flex; flex-direction: column; align-items: center"><img src="{U['crimson']}" alt="Crimson and Black colourway" style="width: 104px; height: 248px; object-fit: cover; object-position: 50% 0"><figcaption style="margin-top: -12px; font-family: 'Courier Prime', monospace; font-size: 11px; font-weight: 700; text-transform: uppercase">Crimson / Black</figcaption></figure>
<figure style="margin: 0; display: flex; flex-direction: column; align-items: center"><img src="{U['bone']}" alt="Bone and Black colourway" style="width: 104px; height: 248px; object-fit: cover; object-position: 50% 0"><figcaption style="margin-top: -12px; font-family: 'Courier Prime', monospace; font-size: 11px; font-weight: 700; text-transform: uppercase">Bone / Black</figcaption></figure>
</div>
</div>'''
open(P + 'GymTech.dc.html', 'w').write(page('The Rip Set — tech sheet', 1440, 1000, tech_css, tech))
print('ok')
