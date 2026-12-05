import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gifting import GIFT_CSS, gift_desktop, gift_mobile, DESK_H, MOB_H
import rail2
from rail2 import RAIL_H, RAIL_MH, import_block
import footer
from footer import FOOT_H, FOOT_MH
import store
import pdp
import shop
from motion import MOTION_CSS
P = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'canvas'), '')
WALL = '/_blob/7e97e77ddad74a4be3618df3bd626b5c'
GRIME = '/_blob/9870706837a97aa218bac3c6917546ad'
MASK = '/_blob/a05433edacfde1c339fdb07b39dc679c'
FRONT = '/_blob/35c024b9a8be84af859e41c91b3d7cd5'
BACK = '/_blob/e8fd71ec0953cd77f6afe53aa47517a0'
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Anton&amp;family=Ultra&amp;family=Barlow+Condensed:wght@600;700;800&amp;family=Courier+Prime:wght@400;700&amp;display=swap" rel="stylesheet">'
HERO_CSS = f'''.grime{{background-image:url({GRIME})}}
.worn{{-webkit-mask-image:url({MASK});mask-image:url({MASK});-webkit-mask-size:240px;mask-size:240px}}
.dust{{animation:dust .5s steps(3) infinite}}
@keyframes dust{{0%{{background-position:0 0}}33%{{background-position:-90px 40px}}66%{{background-position:60px -70px}}100%{{background-position:-30px 110px}}}}
.btn1,.btn2{{display:inline-flex;align-items:center;justify-content:center;height:56px;padding:0 28px;box-sizing:border-box;white-space:nowrap;flex:none;font:800 17px/1 'Barlow Condensed',sans-serif;letter-spacing:.06em;text-transform:uppercase;transition:background-color .15s,color .15s}}
.btn1{{background-color:#E6D7B8;color:#0B0A09;border:2px solid #E6D7B8}}.btn1:hover{{background-color:#E3A51C;border-color:#E3A51C;color:#0B0A09}}
.btn2{{background-color:transparent;color:#E6D7B8;border:2px solid #E6D7B8}}.btn2:hover{{background-color:#E6D7B8;color:#0B0A09}}
.hero a:focus-visible{{outline:2px solid #E3A51C;outline-offset:3px}}'''
HERO_CSS += '\n' + MOTION_CSS

def hero_desktop():
    return f'''<div class="hero" style="position: absolute; inset: 0; overflow: hidden; font-family: 'Barlow Condensed', sans-serif; color: #E6D7B8">
<img src="{WALL}" alt="" style="position: absolute; left: 0; top: 0; width: 1440px; height: 900px">
<div aria-hidden="true" style="position: absolute; left: 520px; top: 40px; width: 940px; height: 860px; background: radial-gradient(ellipse at 52% 42%, rgba(227,165,28,0.16), rgba(227,165,28,0) 62%); mix-blend-mode: screen"></div>
<img class="fc-par" src="{FRONT}" alt="Model wearing the FILTHY CASUAL Signature Tee, front view" style="position: absolute; left: 500px; top: 140px; width: 517px; height: 760px; filter: drop-shadow(18px 26px 22px rgba(0,0,0,0.75))">
<img class="fc-par slow" src="{BACK}" alt="Back view of the Signature Tee showing the large FILTHY CASUAL back print" style="position: absolute; left: 852px; top: 70px; width: 584px; height: 830px; filter: drop-shadow(18px 26px 22px rgba(0,0,0,0.75))">
<div aria-hidden="true" style="position: absolute; z-index: 3; left: 1120px; top: 760px; padding: 8px 12px 7px; border: 2.5px solid #E0392E; outline: 1px solid rgba(224,57,46,0.55); outline-offset: 3px; background-color: rgba(11,10,9,0.62); color: #E0392E; font-family: 'Courier Prime', monospace; font-weight: 700; text-transform: uppercase; transform: rotate(-5deg); pointer-events: none"><div style="font-size: 19px; letter-spacing: 0.14em; line-height: 1">Placeholder</div><div style="margin-top: 4px; font-size: 11px; letter-spacing: 0.1em; line-height: 1.2">Real photo shoot needed — model, front + back</div></div>
<div class="grime dust" aria-hidden="true" style="position: absolute; inset: 0; pointer-events: none; opacity: 0.5; mix-blend-mode: screen"></div>
<div aria-hidden="true" style="position: absolute; inset: 0; pointer-events: none; background: radial-gradient(ellipse at 55% 46%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.62) 100%)"></div>
<div style="position: absolute; left: 72px; top: 150px; width: 480px">
<p class="fc-in d1" style="margin: 0; font-family: 'Courier Prime', monospace; font-size: 13px; font-weight: 700; letter-spacing: 0.22em; text-transform: uppercase; color: #E3A51C">New in</p>
<h1 class="worn fc-in d2" style="margin: 10px 0 0; font-family: 'Anton', sans-serif; font-weight: 400; font-size: 68px; line-height: 0.96; letter-spacing: 0.01em; text-transform: uppercase; color: #E6D7B8">Drop 01:<br>Signature Tee</h1>
<p class="fc-in d3" style="margin: 16px 0 0; font-size: 19px; font-weight: 600; line-height: 1.35; color: #CFC3A8">Oversized black tee. 100% cotton.<br>Too filthy to be ordinary.</p>
<div class="fc-in d4" style="margin-top: 28px; display: flex; gap: 14px">
<a class="btn1" href="ProductPage.dc.html">Shop Drop 01</a>
<a class="btn2" href="ProductPage.dc.html">See the back print</a>
</div>
</div>
</div>'''

def hero_mobile():
    return f'''<div class="hero" style="position: absolute; inset: 0; overflow: hidden; font-family: 'Barlow Condensed', sans-serif; color: #E6D7B8">
<img src="{WALL}" alt="" style="position: absolute; left: -520px; top: 0; width: 1350px; height: 844px">
<img src="{WALL}" alt="" style="position: absolute; left: -47px; top: -392px; width: 1350px; height: 844px; -webkit-mask-image: radial-gradient(ellipse 135px 95px at 142px 507px, #000 60%, transparent 100%); mask-image: radial-gradient(ellipse 135px 95px at 142px 507px, #000 60%, transparent 100%)">
<div aria-hidden="true" style="position: absolute; left: 60px; top: 90px; width: 400px; height: 620px; background: radial-gradient(ellipse at 52% 40%, rgba(227,165,28,0.16), rgba(227,165,28,0) 62%); mix-blend-mode: screen"></div>
<img class="fc-par slow" src="{BACK}" alt="Back view of the Signature Tee showing the large FILTHY CASUAL back print" style="position: absolute; left: 106px; top: 130px; width: 394px; height: 560px; filter: drop-shadow(12px 18px 16px rgba(0,0,0,0.75))">
<div aria-hidden="true" style="position: absolute; z-index: 3; left: 150px; top: 150px; padding: 8px 12px 7px; border: 2.5px solid #E0392E; outline: 1px solid rgba(224,57,46,0.55); outline-offset: 3px; background-color: rgba(11,10,9,0.62); color: #E0392E; font-family: 'Courier Prime', monospace; font-weight: 700; text-transform: uppercase; transform: rotate(-5deg); pointer-events: none"><div style="font-size: 15px; letter-spacing: 0.14em; line-height: 1">Placeholder</div><div style="margin-top: 4px; font-size: 9px; letter-spacing: 0.1em; line-height: 1.2">Real photo shoot needed</div></div>
<div aria-hidden="true" style="position: absolute; inset: 0; pointer-events: none; background: linear-gradient(to bottom, rgba(11,10,9,0) 54%, rgba(11,10,9,0.94) 74%)"></div>
<div class="grime dust" aria-hidden="true" style="position: absolute; inset: 0; pointer-events: none; opacity: 0.45; mix-blend-mode: screen"></div>
<div aria-hidden="true" style="position: absolute; inset: 0; pointer-events: none; background: radial-gradient(ellipse at 50% 40%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.55) 100%)"></div>
<div style="position: absolute; left: 20px; right: 20px; bottom: 30px">
<p class="fc-in d1" style="margin: 0; font-family: 'Courier Prime', monospace; font-size: 12px; font-weight: 700; letter-spacing: 0.22em; text-transform: uppercase; color: #E3A51C">New in</p>
<h1 class="worn fc-in d2" style="margin: 6px 0 0; font-family: 'Anton', sans-serif; font-weight: 400; font-size: 46px; line-height: 0.96; text-transform: uppercase; color: #E6D7B8">Drop 01:<br>Signature Tee</h1>
<p class="fc-in d3" style="margin: 12px 0 0; font-size: 16px; font-weight: 600; line-height: 1.35; color: #CFC3A8">Oversized black tee. 100% cotton. Too filthy to be ordinary.</p>
<div class="fc-in d4" style="margin-top: 20px; display: flex; flex-direction: column; gap: 10px">
<a class="btn1" href="ProductPageMobile.dc.html" style="height: 52px">Shop Drop 01</a>
<a class="btn2" href="ProductPageMobile.dc.html" style="height: 52px">See the back print</a>
</div>
</div>
</div>'''

def standalone(title, w, h, inner, extra_css='', js=False):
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
a{{color:inherit;text-decoration:none}}
{HERO_CSS}
{extra_css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}}}
</style>
</helmet>
<div style="position: relative; width: {w}px; height: {h}px; overflow: hidden; background-color: #0B0A09">
{inner}
</div>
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

def home(src_file, out, w, nav_h, hero_top, hero_h, inner, title, sections=()):
    s = open(P + src_file).read()
    total = hero_top + hero_h + sum(h for h, _ in sections)
    s = s.replace(s[s.index('<title>'):s.index('</title>') + 8], f'<title>{title}</title>')
    old_root = f'style="position: relative; width: {w}px; height: {nav_h}px; overflow: hidden;'
    assert old_root in s
    s = s.replace(old_root, f'style="position: relative; width: {w}px; height: {total}px; overflow: hidden;')
    la = s.index('<link href="https://fonts.googleapis.com'); lb = s.index('>', la) + 1
    s = s[:la] + FONTS + s[lb:]
    s = s.replace('</style>', HERO_CSS.replace('.grime{background-image:url(' + GRIME + ')}\n', '') + '\n' + GIFT_CSS + '\n</style>', 1)
    d_a = s.index('<svg width="0" height="0"'); d_b = s.index('</svg>', d_a) + 6
    fade = 'transparent 0, #000 130px' if w > 400 else 'transparent 0, #000 90px'
    if '<img src="' + WALL + '"' in inner:
        first = inner.index('<img src="' + WALL + '"'); end = inner.index('">', first)
        inner = inner[:end] + f'; -webkit-mask-image: linear-gradient(to bottom, {fade}); mask-image: linear-gradient(to bottom, {fade})' + inner[end:]
    block = f'''

<div style="position: absolute; left: 0; top: {hero_top}px; width: {w}px; height: {hero_h}px; z-index: 1">
{inner}
</div>
'''
    y = hero_top + hero_h
    for h, sec in sections:
        block += f'''
<div style="position: absolute; left: 0; top: {y}px; width: {w}px; height: {h}px; z-index: 1">
{sec}
</div>
'''
        y += h
    s = s[:d_b] + block + s[d_b:]
    s = s.replace(f'"$preview":{{"width":{w},"height":{nav_h}}}', f'"$preview":{{"width":{w},"height":{total}}}')
    assert f'"height":{total}' in s
    if w > 400:
        s = s.replace('<a href="#" class="logo"', '<a href="Home.dc.html" class="logo"', 1)
        old_link = "const link = (label, chev, soon) => ({ isEye: false, isLink: true, label: label, chev: !!chev, soon: !!soon });"
        assert old_link in s
        s = s.replace(old_link, "const link = (label, chev, soon) => ({ isEye: false, isLink: true, label: label, chev: !!chev, soon: !!soon, href: ['Shop', 'Streetwear', 'Gym Wear', 'Collections'].indexOf(label) >= 0 ? 'ShopPage.dc.html' : label === 'About' ? 'AboutPage.dc.html' : '#' });")
        assert '<a class="lk" href="#">{{it.label}}' in s
        s = s.replace('<a class="lk" href="#">{{it.label}}', '<a class="lk" href="{{it.href}}">{{it.label}}')
    s = store.apply(s, w < 400)
    open(P + out, 'w').write(s)

open(P + 'Hero.dc.html', 'w').write(standalone('Hero — Drop 01', 1440, 900, hero_desktop()))
open(P + 'HeroMobile.dc.html', 'w').write(standalone('Hero — Drop 01 (mobile)', 390, 844, hero_mobile()))
open(P + 'Gifting.dc.html', 'w').write(standalone('Gifting — two-tile', 1440, DESK_H, gift_desktop(), GIFT_CSS))
open(P + 'GiftingMobile.dc.html', 'w').write(standalone('Gifting — two-tile (mobile)', 390, MOB_H, gift_mobile(), GIFT_CSS))
rail2.build()
home('Watchers.dc.html', 'Home.dc.html', 1440, 340, 140, 900, hero_desktop(), 'Home — full page', [(DESK_H, gift_desktop()), (RAIL_H, import_block('him', 'desktop', True)), (FOOT_H, footer.import_block('desktop', True))])
home('WatchersMobile.dc.html', 'HomeMobile.dc.html', 390, 250, 110, 844, hero_mobile(), 'Home — full page (mobile)', [(MOB_H, gift_mobile()), (RAIL_MH, import_block('him', 'mobile', True)), (FOOT_MH, footer.import_block('mobile', True))])
print('ok')

# ---- Product page (Signature Tee): navbar + product detail + "Complete the look" rail + footer
pdp.build()
home('Watchers.dc.html', 'ProductPage.dc.html', 1440, 340, 140, pdp.PDP_H, pdp.import_block('desktop', True), 'Product — Signature Tee',
     [(RAIL_H, import_block('him', 'desktop', True, 'Pair it with', 'sig-tee')), (FOOT_H, footer.import_block('desktop', True))])
home('Watchers.dc.html', 'ProductPageCutoff.dc.html', 1440, 340, 140, pdp.PDP_H, pdp.import_block('desktop', True, 'sig-cutoff'), 'Product — Signature Cutoff',
     [(RAIL_H, import_block('him', 'desktop', True, 'Pair it with', 'sig-cutoff')), (FOOT_H, footer.import_block('desktop', True))])
home('WatchersMobile.dc.html', 'ProductPageMobile.dc.html', 390, 250, 110, pdp.PDP_MH, pdp.import_block('mobile', True), 'Product — Signature Tee (mobile)',
     [(RAIL_MH, import_block('him', 'mobile', True, 'Pair it with', 'sig-tee')), (FOOT_MH, footer.import_block('mobile', True))])
home('WatchersMobile.dc.html', 'ProductPageCutoffMobile.dc.html', 390, 250, 110, pdp.PDP_MH, pdp.import_block('mobile', True, 'sig-cutoff'), 'Product — Signature Cutoff (mobile)',
     [(RAIL_MH, import_block('him', 'mobile', True, 'Pair it with', 'sig-cutoff')), (FOOT_MH, footer.import_block('mobile', True))])
open(P + 'ProductDetailMobile.dc.html', 'w').write(rail2.wrapper('Product detail (mobile)', 390, pdp.PDP_MH, 'x', 'x').replace('<dc-import name="ProductRail" collection="x" layout="x"', '<dc-import name="ProductDetail" layout="mobile"'))

# ---- Shop page: navbar + shop grid + footer
shop.build()
home('Watchers.dc.html', 'ShopPage.dc.html', 1440, 340, 140, shop.SHOP_H, shop.import_block('desktop', True), 'Shop — all products', [(FOOT_H, footer.import_block('desktop', True))])
home('WatchersMobile.dc.html', 'ShopPageMobile.dc.html', 390, 250, 110, shop.SHOP_MH, shop.import_block('mobile', True), 'Shop — all products (mobile)', [(FOOT_MH, footer.import_block('mobile', True))])
open(P + 'ShopGridMobile.dc.html', 'w').write(rail2.wrapper('Shop grid (mobile)', 390, shop.SHOP_MH, 'x', 'x').replace('<dc-import name="ProductRail" collection="x" layout="x"', '<dc-import name="ShopGrid" layout="mobile"'))

import checkout
checkout.build()

import pages
pages.build()
for _n, _f in pages.PAGE_FILES.items():
    _d, _m = pages.H[_n]
    home('Watchers.dc.html', _f + '.dc.html', 1440, 340, 140, _d, pages.import_block(_n, 'desktop'), pages.PAGE_TITLES[_n], [(FOOT_H, footer.import_block('desktop', True))])
    home('WatchersMobile.dc.html', _f + 'Mobile.dc.html', 390, 250, 110, _m, pages.import_block(_n, 'mobile'), pages.PAGE_TITLES[_n] + ' (mobile)', [(FOOT_MH, footer.import_block('mobile', True))])
