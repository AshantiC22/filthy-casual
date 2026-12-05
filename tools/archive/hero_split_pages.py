import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hero_model as hm   # reuses FONTS, HERO_CSS, standalone(), P
ART = '/_blob/0d89cd30d07fe8723259911948f1ef01'
ART_M = '/_blob/a5fc1a9b2237de9cbf47e1644f9138b4'
GRIME = hm.GRIME
EXTRA_CSS = '''.btn3{display:inline-flex;align-items:center;justify-content:center;height:56px;padding:0 28px;box-sizing:border-box;font:800 17px/1 'Barlow Condensed',sans-serif;letter-spacing:.06em;text-transform:uppercase;background-color:#C62A22;color:#F4EAD2;border:2px solid #C62A22;transition:background-color .15s,border-color .15s}
.btn3:hover{background-color:#E3A51C;border-color:#E3A51C;color:#0B0A09}'''
H1 = '<h1 style="position: absolute; width: 1px; height: 1px; margin: -1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap">FILTHY CASUAL — streetwear and gym wear. Too filthy to be ordinary.</h1>'
def desktop():
    return f'''<div class="hero" style="position: absolute; inset: 0; overflow: hidden; font-family: 'Barlow Condensed', sans-serif; color: #E6D7B8">
<img src="{ART}" alt="Split-personality artwork: the same model torn down the middle — on the left in the street wearing the oversized FILTHY CASUAL tee, on the right in an underground gym wearing a FILTHY CASUAL compression top" style="position: absolute; left: 0; top: 0; width: 1440px; height: 900px">
<div class="grime dust" aria-hidden="true" style="position: absolute; inset: 0; pointer-events: none; opacity: 0.4; mix-blend-mode: screen"></div>
{H1}
<div style="position: absolute; left: 72px; top: 118px; width: 330px">
<p style="margin: 0; font-family: 'Courier Prime', monospace; font-size: 13px; font-weight: 700; letter-spacing: 0.22em; text-transform: uppercase; color: #E3A51C">Side A</p>
<p class="worn" style="margin: 4px 0 0; font-family: 'Anton', sans-serif; font-size: 104px; line-height: 0.92; text-transform: uppercase; color: #E6D7B8">Street</p>
<p style="margin: 14px 0 0; font-size: 19px; font-weight: 600; line-height: 1.35; color: #CFC3A8">Oversized tees. Loud backs.<br>Built for the block.</p>
<a class="btn1" href="#" style="margin-top: 22px">Shop streetwear</a>
</div>
<div style="position: absolute; right: 72px; top: 560px; width: 330px; text-align: right">
<p style="margin: 0; font-family: 'Courier Prime', monospace; font-size: 13px; font-weight: 700; letter-spacing: 0.22em; text-transform: uppercase; color: #E8564A">Side B</p>
<p class="worn" style="margin: 4px 0 0; font-family: 'Anton', sans-serif; font-size: 104px; line-height: 0.92; text-transform: uppercase; color: #E6D7B8">Gym</p>
<p style="margin: 14px 0 0; font-size: 19px; font-weight: 600; line-height: 1.35; color: #CFC3A8">Compression. Rip-line detail.<br>Built to train in.</p>
<a class="btn3" href="#" style="margin-top: 22px">Shop gym wear</a>
</div>
</div>'''
def mobile():
    return f'''<div class="hero" style="position: absolute; inset: 0; overflow: hidden; font-family: 'Barlow Condensed', sans-serif; color: #E6D7B8; background-color: #0B0A09">
<img src="{ART_M}" alt="Split-personality artwork: the same model torn down the middle — street side in the oversized FILTHY CASUAL tee, gym side in a FILTHY CASUAL compression top" style="position: absolute; left: 0; top: 0; width: 390px; height: 640px">
<div aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 500px; height: 142px; background: linear-gradient(to bottom, rgba(11,10,9,0), #0B0A09)"></div>
<div class="grime dust" aria-hidden="true" style="position: absolute; inset: 0; pointer-events: none; opacity: 0.4; mix-blend-mode: screen"></div>
{H1}
<div style="position: absolute; left: 20px; right: 20px; bottom: 24px; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px">
<div>
<p style="margin: 0; font-family: 'Courier Prime', monospace; font-size: 11px; font-weight: 700; letter-spacing: 0.2em; text-transform: uppercase; color: #E3A51C">Side A</p>
<p class="worn" style="margin: 2px 0 0; font-family: 'Anton', sans-serif; font-size: 46px; line-height: 0.95; text-transform: uppercase; color: #E6D7B8">Street</p>
<p style="margin: 8px 0 0; font-size: 15px; font-weight: 600; line-height: 1.3; color: #CFC3A8">Oversized tees. Loud backs.</p>
<a class="btn1" href="#" style="margin-top: 12px; width: 100%; height: 48px; padding: 0 8px; font-size: 15px">Shop street</a>
</div>
<div style="text-align: right">
<p style="margin: 0; font-family: 'Courier Prime', monospace; font-size: 11px; font-weight: 700; letter-spacing: 0.2em; text-transform: uppercase; color: #E8564A">Side B</p>
<p class="worn" style="margin: 2px 0 0; font-family: 'Anton', sans-serif; font-size: 46px; line-height: 0.95; text-transform: uppercase; color: #E6D7B8">Gym</p>
<p style="margin: 8px 0 0; font-size: 15px; font-weight: 600; line-height: 1.3; color: #CFC3A8">Compression. Built to train.</p>
<a class="btn3" href="#" style="margin-top: 12px; width: 100%; height: 48px; padding: 0 8px; font-size: 15px">Shop gym</a>
</div>
</div>
</div>'''
hm.HERO_CSS = hm.HERO_CSS + '\n' + EXTRA_CSS
P = hm.P
open(P + 'Hero.dc.html', 'w').write(hm.standalone('Hero — Street / Gym', 1440, 900, desktop()))
open(P + 'HeroMobile.dc.html', 'w').write(hm.standalone('Hero — Street / Gym (mobile)', 390, 844, mobile()))
# combined pages: navbar on top, hero below (no fade over the art)
def home(src_file, out, w, nav_h, hero_top, hero_h, inner, title):
    s = open(P + src_file).read()
    total = hero_top + hero_h
    s = s.replace(s[s.index('<title>'):s.index('</title>') + 8], f'<title>{title}</title>')
    old_root = f'style="position: relative; width: {w}px; height: {nav_h}px; overflow: hidden;'
    assert old_root in s
    s = s.replace(old_root, f'style="position: relative; width: {w}px; height: {total}px; overflow: hidden;')
    la = s.index('<link href="https://fonts.googleapis.com'); lb = s.index('>', la) + 1
    s = s[:la] + hm.FONTS + s[lb:]
    s = s.replace('</style>', hm.HERO_CSS.replace('.grime{background-image:url(' + GRIME + ')}\n', '') + '\n</style>', 1)
    d_a = s.index('<svg width="0" height="0"'); d_b = s.index('</svg>', d_a) + 6
    block = f'\n\n<div style="position: absolute; left: 0; top: {hero_top}px; width: {w}px; height: {hero_h}px; z-index: 1">\n{inner}\n</div>\n'
    s = s[:d_b] + block + s[d_b:]
    s = s.replace(f'"$preview":{{"width":{w},"height":{nav_h}}}', f'"$preview":{{"width":{w},"height":{total}}}')
    assert f'"height":{total}' in s
    open(P + out, 'w').write(s)
home('Watchers.dc.html', 'Home.dc.html', 1440, 340, 140, 900, desktop(), 'Home — Navbar + Hero')
home('WatchersMobile.dc.html', 'HomeMobile.dc.html', 390, 250, 110, 844, mobile(), 'Home — Navbar + Hero (mobile)')
print('ok')
