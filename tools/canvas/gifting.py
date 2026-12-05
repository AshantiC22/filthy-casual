"""Section 02 — two-tile category row (Women's Wear / Men's Wear) with the ransom-note tag button."""
import numpy as np
from motion import MOTION_CSS
WOMEN = '/_blob/2ebcd66a3f22de234c3ec8f9981db871'   # placeholder: reference photo (replace with FC product shot)
MEN = '/_blob/3e361ff07723ae0ad09b01e541241886'     # our two pieces: Signature Tee (black) + Signature Cutoff (coffee), backs
WALL_T = '/_blob/7e97e77ddad74a4be3618df3bd626b5c'   # women's is coming later: the bare wall stands in
GRIME = '/_blob/9870706837a97aa218bac3c6917546ad'
PAPER = '/_blob/efc3fc7402b92a4ff5ca1d65d00517f6'
RING = '/_blob/3fe6172dbff58c26381f5945b9c512c1'
VEINS = '/_blob/b6aa63a9f9692ffe0f8484174ed1c1dd'

def poly(r, top, right, bottom, left, amp):
    """ragged polygon: n points along each edge, jitter in px inward"""
    pts = [f'{x:.1f}% {r.uniform(0, amp):.1f}px' for x in np.linspace(0, 100, top)]
    pts += [f'calc(100% - {r.uniform(0, amp * .8):.1f}px) {y:.1f}%' for y in np.linspace(0, 100, right)[1:-1]]
    pts += [f'{x:.1f}% calc(100% - {r.uniform(0, amp):.1f}px)' for x in np.linspace(100, 0, bottom)]
    pts += [f'{r.uniform(0, amp * .8):.1f}px {y:.1f}%' for y in np.linspace(100, 0, left)[1:-1]]
    return 'polygon(' + ','.join(pts) + ')'

# scrap paper colourways (bg, ink) and cut-out typefaces (family, weight, size factor)
SCRAPS = [('#E3A51C', '#0B0A09'), ('#B3241B', '#EFE3C8'), ('#E9DCBE', '#0B0A09'), ('#15120F', '#E6D7B8'), ('#CFC5AE', '#8E1C14')]
FACES = [("'Anton',sans-serif", 400, 1.0), ("'Ultra',serif", 400, .76), ("'Courier Prime',monospace", 700, 1.0), ("'Barlow Condensed',sans-serif", 800, 1.1)]

def ransom(word, seed, z):
    r = np.random.default_rng(seed); out = []; last = (-1, -1); i = 0
    for ch in word:
        if ch == ' ':
            out.append(f'<span style="display: inline-block; width: {9 * z:.1f}px"></span>'); continue
        while True:
            c, f = r.integers(len(SCRAPS)), r.integers(len(FACES))
            if c != last[0] and f != last[1]: break
        last = (c, f); bg, ink = SCRAPS[c]; fam, wt, k = FACES[f]
        fs = 27 * z * k * (r.uniform(.9, 1.06) if ch not in "’'" else 1.05)
        rot = r.uniform(-7, 7); dy = r.uniform(-2.4, 2.4) * z
        px = r.uniform(3, 5.5) * z; pt = r.uniform(3, 5) * z; pb = r.uniform(1, 3) * z
        clip = poly(r, 5, 4, 5, 4, 2.2 * z)
        out.append(f'<span class="rl" style="transform: translateY({dy:.1f}px) rotate({rot:.1f}deg); margin-left: {r.uniform(-1, 1.5) * z:.1f}px">'
                   f'<span class="rj" style="padding: {pt:.1f}px {px:.1f}px {pb:.1f}px; background-color: {bg}; color: {ink}; font-family: {fam}; font-weight: {wt}; font-size: {fs:.1f}px; clip-path: {clip}; animation-delay: {i * .035:.3f}s">{ch}</span></span>')
        i += 1
    return ''.join(out)

def blood_svg(z, seed):
    """wet blood that seeps out of the eye hole, runs over the paper edge and drips (shown on hover)"""
    r = np.random.default_rng(seed)
    tx = 30 + r.uniform(-1.5, 1.5); ty = 31 + 4  # trail end just past the tag's bottom edge (tag centre = y 0)
    return f'''<svg class="rn-blood" viewBox="0 -2 60 190" width="{60 * z:.0f}" height="{190 * z:.0f}" aria-hidden="true">
<g filter="url(#wetg)">
<ellipse class="rb-seep" cx="30" cy="15" rx="9" ry="4.5" fill="#000"></ellipse>
<path class="rb-trail" d="M27.6 14 C27.8 22 {tx - 2.6:.1f} 28 {tx - 2.2:.1f} {ty:.1f} L{tx + 2.2:.1f} {ty:.1f} C{tx + 2.6:.1f} 28 32.6 22 32.4 14 Z" fill="#000"></path>
<circle class="rb-bulb" cx="{tx:.1f}" cy="{ty + 1:.1f}" r="4.3" fill="#000"></circle>
<circle class="rb-drop rb-d1" cx="{tx:.1f}" cy="{ty + 1:.1f}" r="3.4" fill="#000"></circle>
<circle class="rb-drop rb-d2" cx="{tx:.1f}" cy="{ty + 1:.1f}" r="2.6" fill="#000"></circle>
</g>
</svg>'''

def tag(label, seed, z, iris):
    r = np.random.default_rng(seed + 100)
    h = 66 * z; eye = 46 * z
    clip = poly(r, 18, 4, 18, 4, 5 * z)
    stain_r = r.uniform(11, 15) * z
    return f'''<span class="rn" style="top: calc(50% - {h / 2:.1f}px)">
<span class="rn-body">
<span class="rn-shadow" aria-hidden="true"></span>
<span class="rn-tag" style="height: {h:.1f}px; padding: 0 {13 * z:.1f}px 0 {20 * z:.1f}px; clip-path: {clip}; background-image: radial-gradient(circle at 14% 78%, transparent {stain_r:.1f}px, rgba(120,78,28,.22) {stain_r + 1:.1f}px, rgba(120,78,28,.08) {stain_r + 3:.1f}px, transparent {stain_r + 5:.1f}px), url({PAPER})">
<span class="sr">{label}</span>
<span class="rn-word" aria-hidden="true">{ransom(label.upper(), seed, z)}</span>
<span class="rn-eye" aria-hidden="true" style="width: {eye:.1f}px; height: {eye:.1f}px; margin-left: {10 * z:.1f}px">
<span class="rn-sock"></span>
<span class="rn-ball"><span class="rn-veins"></span><span class="rn-look"><span class="rn-iris {iris}"></span><span class="rn-pup"></span></span><span class="rn-glint"></span><span class="rn-lid"></span></span>
<span class="rn-ring"></span>
</span>
<svg class="rn-soak" viewBox="0 0 60 70" width="{60 * z:.0f}" height="{70 * z:.0f}" aria-hidden="true" style="right: {(13 + 23 - 30) * z:.1f}px; top: {h / 2:.1f}px"><g filter="url(#soakg)"><path d="M24 8 C22 22 25 34 23 52 C29 60 35 58 37 50 C35 34 38 20 36 8 Z" fill="#7A1A0E" fill-opacity=".5"></path><circle cx="18" cy="30" r="1.6" fill="#6B120B"></circle><circle cx="43" cy="22" r="1.1" fill="#6B120B"></circle><circle cx="40" cy="44" r="2" fill="#6B120B" fill-opacity=".7"></circle></g></svg>
</span>
<span class="rn-tape" aria-hidden="true" style="left: {-18 * z:.1f}px; top: {-9 * z:.1f}px; width: {60 * z:.1f}px; height: {21 * z:.1f}px; transform: rotate(-31deg); clip-path: {poly(r, 3, 6, 3, 6, 3 * z)}"></span>
<span class="rn-tape" aria-hidden="true" style="right: {-12 * z:.1f}px; bottom: {-7 * z:.1f}px; width: {48 * z:.1f}px; height: {19 * z:.1f}px; transform: rotate(-24deg); clip-path: {poly(r, 3, 6, 3, 6, 3 * z)}"></span>
<span class="rn-bloodwrap" style="right: {(13 + 23 - 30) * z:.1f}px; top: {h / 2 - 2 * z:.1f}px">{blood_svg(z, seed)}</span>
</span>
</span>'''

GIFT_CSS = f'''.gtile{{position:absolute;display:block;overflow:hidden;background-color:#1A1917;-webkit-tap-highlight-color:transparent}}
.gtile img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:saturate(.88) contrast(1.06) brightness(.9);transition:transform .8s cubic-bezier(.2,.7,.2,1)}}
.gtile:hover img,.gtile:focus-visible img{{transform:scale(1.035)}}
.gtile .gshade{{position:absolute;inset:0;pointer-events:none;box-shadow:inset 0 0 80px rgba(0,0,0,.5);background:radial-gradient(ellipse at 50% 50%,rgba(11,10,9,0) 40%,rgba(11,10,9,.32) 100%)}}
.gtile .ggrime{{position:absolute;inset:0;pointer-events:none;background-image:url({GRIME});opacity:.14;mix-blend-mode:screen}}
.gtile:focus-visible{{outline:2px solid #E3A51C;outline-offset:3px}}
.sr{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}
.rn{{position:absolute;left:50%;transform:translateX(-50%) rotate(-1deg)}}
.rn-body{{position:relative;display:block;transition:transform .45s cubic-bezier(.3,1.6,.45,1)}}
.gtile:hover .rn-body,.gtile:focus-visible .rn-body{{transform:translateY(-5px) rotate(-2.2deg)}}
.gtile:active .rn-body{{transform:translateY(1px) rotate(-.6deg) scale(.965);transition-duration:.07s}}
.rn-shadow{{position:absolute;left:4%;right:4%;top:14%;bottom:0;background:rgba(0,0,0,.62);filter:blur(9px);transform:translateY(7px);transition:transform .45s cubic-bezier(.3,1.6,.45,1),opacity .45s;opacity:.85}}
.gtile:hover .rn-shadow,.gtile:focus-visible .rn-shadow{{transform:translateY(15px) scale(1.04,1.08);opacity:.7}}
.rn-tag{{position:relative;display:flex;align-items:center;box-sizing:border-box;white-space:nowrap;background-color:#E2D3B1;background-size:auto,260px;box-shadow:inset 0 0 22px rgba(96,62,22,.38),inset 0 -6px 10px rgba(70,44,14,.18)}}
.rn-word{{display:flex;align-items:center;line-height:.95;text-transform:uppercase}}
.rl{{display:inline-block}}
.rj{{display:inline-block;background-image:url({PAPER});background-size:150px;background-blend-mode:multiply;box-shadow:0 1px 0 rgba(0,0,0,.12)}}
.gtile:hover .rj,.gtile:focus-visible .rj{{animation:rnjit .08s steps(2) 6}}
@keyframes rnjit{{0%{{transform:translate(0,0)}}50%{{transform:translate(-1px,1px) rotate(-3deg)}}100%{{transform:translate(1px,-1px) rotate(2deg)}}}}
.rn-eye{{position:relative;flex:none;display:block}}
.rn-sock{{position:absolute;inset:13%;border-radius:50%;background-color:#1A0605;box-shadow:inset 0 5px 9px rgba(0,0,0,.9)}}
.rn-ball{{position:absolute;inset:20%;border-radius:50%;overflow:hidden;background:radial-gradient(circle at 36% 30%,#FFFDF6 0 10%,#F1E7CF 36%,#D7C7A2 70%,#8C7752 100%)}}
.rn-veins{{position:absolute;inset:0;background:url({VEINS}) center/100% 100%;opacity:.35;transition:opacity .35s}}
.rn-look{{position:absolute;left:24%;top:24%;width:52%;height:52%}}
.rn-iris{{position:absolute;inset:0;border-radius:50%}}
.ir-m{{background:radial-gradient(circle,transparent 38%,rgba(0,0,0,.5) 70%,#140a02 75%),repeating-conic-gradient(#E3A51C 0 7deg,#B27408 7deg 13deg)}}
.ir-c{{background:radial-gradient(circle,transparent 38%,rgba(0,0,0,.5) 70%,#1a0302 75%),repeating-conic-gradient(#D8362C 0 7deg,#7D1410 7deg 13deg)}}
.rn-pup{{position:absolute;inset:30%;border-radius:50%;background-color:#050403;transform:scale(.8);transition:transform .3s}}
.rn-glint{{position:absolute;left:22%;top:15%;width:24%;height:15%;border-radius:50%;background-color:rgba(255,255,255,.9);filter:blur(.5px);transform:rotate(-32deg)}}
.rn-lid{{position:absolute;inset:-4%;border-radius:0 0 46% 46%;background-color:#1A0605;transform:translateY(-46%);animation:rnblink 5.5s infinite;transition:transform .18s}}
@keyframes rnblink{{0%,88%,100%{{transform:translateY(-46%)}}91.5%{{transform:translateY(0)}}95%{{transform:translateY(-46%)}}}}
.rn-ring{{position:absolute;inset:0;background:url({RING}) center/100% 100%}}
.gtile:hover .rn-lid,.gtile:focus-visible .rn-lid{{animation:none;transform:translateY(-104%)}}
.gtile:hover .rn-pup,.gtile:focus-visible .rn-pup{{transform:scale(1.4)}}
.gtile:hover .rn-veins,.gtile:focus-visible .rn-veins{{opacity:1}}
.gtile:hover .rn-look,.gtile:focus-visible .rn-look{{animation:rnwander 2.6s ease-in-out infinite}}
@keyframes rnwander{{0%,10%{{transform:translate(0,0)}}18%,34%{{transform:translate(-30%,-12%)}}42%,58%{{transform:translate(28%,14%)}}66%,84%{{transform:translate(4%,-26%)}}92%,100%{{transform:translate(0,0)}}}}
.rn-soak{{position:absolute;pointer-events:none;mix-blend-mode:multiply;opacity:.3;transition:opacity 1.2s .3s}}
.gtile:hover .rn-soak,.gtile:focus-visible .rn-soak{{opacity:.85}}
.rn-tape{{position:absolute;z-index:2;background-color:rgba(226,214,184,.74);background-image:url({PAPER});background-size:120px;background-blend-mode:multiply;box-shadow:0 1px 2px rgba(0,0,0,.25)}}
.rn-bloodwrap{{position:absolute;z-index:3;pointer-events:none}}
.rn-blood{{display:block;overflow:visible}}
.rb-seep,.rb-trail,.rb-bulb,.rb-drop{{transform-box:fill-box}}
.rb-seep{{transform-origin:50% 50%;transform:scale(0);transition:transform .35s cubic-bezier(.3,1.6,.5,1)}}
.rb-trail{{transform-origin:50% 0;transform:scaleY(0);transition:transform .6s cubic-bezier(.5,0,.3,1) .12s}}
.rb-bulb{{transform-origin:50% 20%;transform:scale(0);transition:transform .3s cubic-bezier(.3,1.7,.5,1) .55s}}
.rb-drop{{transform-origin:50% 0;opacity:0}}
.gtile:hover .rb-seep,.gtile:focus-visible .rb-seep{{transform:scale(1)}}
.gtile:hover .rb-trail,.gtile:focus-visible .rb-trail{{transform:scaleY(1)}}
.gtile:hover .rb-bulb,.gtile:focus-visible .rb-bulb{{transform:scale(1);animation:rnbulb 1.7s ease-in-out .9s infinite}}
.gtile:hover .rb-d1,.gtile:focus-visible .rb-d1{{animation:rndrip 1.7s cubic-bezier(.45,0,1,.55) .9s infinite}}
.gtile:hover .rb-d2,.gtile:focus-visible .rb-d2{{animation:rndrip 1.7s cubic-bezier(.45,0,1,.55) 1.75s infinite}}
@keyframes rnbulb{{0%,40%{{transform:scale(1)}}55%{{transform:scale(1.25,1.5)}}66%{{transform:scale(.82,.86)}}80%,100%{{transform:scale(1)}}}}
@keyframes rndrip{{0%,42%{{transform:translateY(0) scale(.6);opacity:1}}52%{{transform:translateY(5px) scale(1,1.4);opacity:1}}60%{{transform:translateY(14px) scale(1);opacity:1}}97%{{transform:translateY(140px) scale(.9,1.25);opacity:1}}100%{{transform:translateY(140px);opacity:0}}}}
.ph-stamp{{position:absolute;z-index:4;pointer-events:none;display:flex;flex-direction:column;align-items:flex-start;gap:3px;box-sizing:border-box;border:2.5px solid #E0392E;outline:1px solid rgba(224,57,46,.55);outline-offset:3px;background:rgba(11,10,9,.62);color:#E0392E;font-family:'Courier Prime',monospace;font-weight:700;text-transform:uppercase;transform:rotate(-5deg)}}
.ph-flag{{display:inline-flex;align-items:center;gap:8px;box-sizing:border-box;border:1.5px dashed #E0392E;color:#E0392E;font-family:'Courier Prime',monospace;font-weight:700;text-transform:uppercase;letter-spacing:.12em;background:rgba(224,57,46,.08)}}
.gall{{display:inline-flex;align-items:center;gap:8px;font:800 17px/1 'Barlow Condensed',sans-serif;letter-spacing:.07em;text-transform:uppercase;color:#E6D7B8;padding-bottom:4px;border-bottom:2px solid #E3A51C;transition:color .15s}}
.gall:hover{{color:#E3A51C}}
.gall:focus-visible{{outline:2px solid #E3A51C;outline-offset:4px}}'''
GIFT_CSS += '\n' + MOTION_CSS

DEFS = '''<svg width="0" height="0" aria-hidden="true" style="position: absolute">
<defs>
<filter id="wetg" filterUnits="userSpaceOnUse" x="-10" y="-20" width="80" height="230" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="2" seed="7" result="n"></feTurbulence>
<feDisplacementMap in="SourceAlpha" in2="n" scale="2.5" xChannelSelector="R" yChannelSelector="G" result="d"></feDisplacementMap>
<feGaussianBlur in="d" stdDeviation="1.7" result="b"></feGaussianBlur>
<feColorMatrix in="b" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 24 -10" result="goo"></feColorMatrix>
<feGaussianBlur in="goo" stdDeviation="1.4" result="h"></feGaussianBlur>
<feDiffuseLighting in="h" surfaceScale="3.5" diffuseConstant="1.15" lighting-color="#B8120B" result="diff"><feDistantLight azimuth="235" elevation="50"></feDistantLight></feDiffuseLighting>
<feSpecularLighting in="h" surfaceScale="4.5" specularConstant="1.35" specularExponent="36" lighting-color="#FFEDE8" result="spec"><feDistantLight azimuth="235" elevation="42"></feDistantLight></feSpecularLighting>
<feComposite in="diff" in2="goo" operator="in" result="body"></feComposite>
<feComposite in="spec" in2="goo" operator="in" result="shine"></feComposite>
<feComposite in="shine" in2="body" operator="arithmetic" k1="0" k2="0.9" k3="1" k4="0" result="wetc"></feComposite>
<feOffset in="goo" dx="1.2" dy="2" result="so"></feOffset>
<feGaussianBlur in="so" stdDeviation="1.3" result="sb"></feGaussianBlur>
<feColorMatrix in="sb" type="matrix" values="0 0 0 0 0.12  0 0 0 0 0.01  0 0 0 0 0  0 0 0 0.55 0" result="shadow"></feColorMatrix>
<feMerge><feMergeNode in="shadow"></feMergeNode><feMergeNode in="wetc"></feMergeNode></feMerge>
</filter>
<filter id="soakg" x="-40%" y="-20%" width="180%" height="140%">
<feTurbulence type="fractalNoise" baseFrequency="0.16" numOctaves="3" seed="3" result="n"></feTurbulence>
<feDisplacementMap in="SourceGraphic" in2="n" scale="5" xChannelSelector="R" yChannelSelector="G" result="d"></feDisplacementMap>
<feGaussianBlur in="d" stdDeviation="0.7"></feGaussianBlur>
</filter>
</defs>
</svg>'''

ALT_W = 'Placeholder product photo: women’s training sets on hangers above a wooden plyo box'
ALT_M = 'The Signature Tee in black and the Signature Cutoff in coffee, laid flat, showing the back print'
ALT_WS = 'Women’s wear is coming soon'

def stamp(z, top='Placeholder', sub='Real photo needed'):
    return f'''<span class="ph-stamp worn" aria-hidden="true" style="left: {16 * z:.0f}px; top: {16 * z:.0f}px; padding: {7 * z:.1f}px {11 * z:.1f}px {6 * z:.1f}px"><span style="font-size: {19 * z:.1f}px; letter-spacing: 0.14em; line-height: 1">{top}</span><span style="font-size: {10.5 * z:.1f}px; letter-spacing: 0.1em; line-height: 1.1">{sub}</span></span>'''

def tile(x, y, w, h, img, alt, label, z, seed, iris, href='#', soon=False):
    dcls = ' d1' if x > 300 else ''
    st = stamp(max(z, .8), 'Coming soon', 'Women’s drop in the works') if soon else stamp(max(z, .8), 'Placeholder', 'Real photo needed')
    return f'''<a class="gtile fc-rv{dcls}" href="{href}" style="left: {x}px; top: {y}px; width: {w}px; height: {h}px">
<img src="{img}" alt="{alt}">
<div class="ggrime" aria-hidden="true"></div>
<div class="gshade" aria-hidden="true"></div>
{st}
{tag(label, seed, z, iris)}
</a>'''

def gift_desktop():
    tw, th = 698, 527
    return f'''<section class="gifting" aria-labelledby="gift-h" style="position: absolute; inset: 0; background-color: #0B0A09; color: #E6D7B8; font-family: 'Barlow Condensed', sans-serif">
<div aria-hidden="true" style="position: absolute; left: 0; right: 0; top: -90px; height: 90px; pointer-events: none; background: linear-gradient(to bottom, rgba(11,10,9,0), #0B0A09)"></div>
{DEFS}
<div class="fc-rv" style="position: absolute; left: 16px; top: 74px">
<h2 id="gift-h" class="worn" style="margin: 0; font-family: 'Anton', sans-serif; font-weight: 400; font-size: 46px; line-height: 1; letter-spacing: 0.01em; text-transform: uppercase; color: #E6D7B8">Gym to street.</h2>
</div>
<span class="ph-flag" style="position: absolute; left: 470px; top: 98px; height: 30px; padding: 0 12px; font-size: 12px">&#9888; Placeholder — swap in real photos before launch</span>
<a class="gall" href="ShopPage.dc.html" style="position: absolute; right: 16px; top: 98px">Shop all</a>
{tile(16, 150, tw, th, WALL_T, ALT_WS, 'Women’s Wear', 1, 11, 'ir-m', soon=True)}
{tile(16 + tw + 12, 150, tw, th, MEN, ALT_M, 'Men’s Wear', 1, 23, 'ir-c', 'ShopPage.dc.html')}
</section>'''

def gift_mobile():
    tw, th = 366, 276
    return f'''<section class="gifting" aria-labelledby="gift-hm" style="position: absolute; inset: 0; background-color: #0B0A09; color: #E6D7B8; font-family: 'Barlow Condensed', sans-serif">
<div aria-hidden="true" style="position: absolute; left: 0; right: 0; top: -60px; height: 60px; pointer-events: none; background: linear-gradient(to bottom, rgba(11,10,9,0), #0B0A09)"></div>
{DEFS}
<div class="fc-rv" style="position: absolute; left: 12px; top: 44px; width: 366px">
<h2 id="gift-hm" class="worn" style="margin: 0; font-family: 'Anton', sans-serif; font-weight: 400; font-size: 34px; line-height: 1; letter-spacing: 0.01em; text-transform: uppercase; color: #E6D7B8">Gym to street.</h2>
</div>
<span class="ph-flag" style="position: absolute; right: 12px; top: 6px; height: 24px; padding: 0 8px; font-size: 9.5px; letter-spacing: 0.08em">&#9888; Placeholder section</span>
<a class="gall" href="ShopPageMobile.dc.html" style="position: absolute; left: 12px; top: 100px; font-size: 15px">Shop all</a>
{tile(12, 152, tw, th, WALL_T, ALT_WS, 'Women’s Wear', .74, 11, 'ir-m', soon=True)}
{tile(12, 152 + th + 10, tw, th, MEN, ALT_M, 'Men’s Wear', .74, 23, 'ir-c', 'ShopPageMobile.dc.html')}
</section>'''
DESK_H, MOB_H = 741, 762
