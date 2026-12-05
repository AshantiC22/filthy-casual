"""Sections 03 + 04 — 'Gifts for him' / 'Gifts for her' product rails (placeholder photos)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from gifting import tag, poly, DEFS, PAPER, GRIME
WALL = '/_blob/7e97e77ddad74a4be3618df3bd626b5c'
B = '/_blob/'
HIM = [B + x for x in ('187294f7cb0f3dfb1ae6a79e09c996c6', '98434d569a645ae5c87d79e788a174a1', '73bb08475f20bd3c36a9cf7fd06c3196', '0cb89ed5a7e1b6ae30c9b5bfe97ccee0', '2f404fc51fc41870df4322f20e880a31')]
HER = [B + x for x in ('cda954a6dcc5fc7a04d87f5b6776a8cf', 'fc9c04da762fdb9d1c71efea02c85979', '8c8e9a803ae9119ca718263058e2681a', '2bdc95c2795822b7ac0d926d7e81aa5e')]
M_SIZES = ['XS', 'S', 'M', 'L', 'XL', 'XXL', '3XL']
W_SIZES = ['XXS', 'XS', 'S', 'M', 'L', 'XL', 'XXL']
# (name, fit · colour, rating, price, was, badge, badge_kind, sold_out_sizes, alt)
HIM_P = [
    ('Rot Oversized Hoodie', 'Oversized fit · Ash Marl', '4.3', '$27.60', '$46', '', '', ['3XL'], 'Placeholder photo: model in a light grey oversized hoodie, back view'),
    ('Gutter 5" Shorts', 'Slim fit · Black', '4.3', '$26', '', 'Bestseller', 'tape', [], 'Placeholder photo: black 5 inch training shorts'),
    ('Crawlspace Straight Sweats', 'Regular fit · Black', '4.2', '$44', '', '', '', ['XS'], 'Placeholder photo: black straight leg sweatpants'),
    ('Oversized Pump Cover', 'Oversized fit · Black', '3.8', '$15.60', '$26', '40% off', 'sale', [], 'Placeholder photo: model in a black oversized tee and shorts'),
    ('Gutter 7" Shorts', 'Slim fit · Black', '4.2', '$26', '', 'Bestseller', 'tape', ['XXL', '3XL'], 'Placeholder photo: black 7 inch training shorts'),
]
HER_P = [
    ('Rip Set Shelf Tank', 'Black', '3.8', '$30', '', '', '', [], 'Placeholder photo: model in a black shelf tank and shorts'),
    ('Rip Set Halter Bra', 'Light support · Bone', '4.4', '$30', '', 'Rip Set match', 'tape', ['XXS'], 'Placeholder photo: model in a white halterneck sports bra'),
    ('Rip Set Baby Tee', 'Regular fit · Bone', '4.2', '$28', '', '', '', [], 'Placeholder photo: model in a white fitted baby tee'),
    ('Rip Set Racer Tank', 'Bone', '4.1', '$38', '', 'New drop', 'mustard', ['XXS', 'XS'], 'Placeholder photo: model in a white racer back tank, back view'),
]
SCRIBBLE = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 60 12' preserveAspectRatio='none'%3E%3Cpath d='M1 8 C10 4 16 9 24 6 S38 3 45 7 S55 5 59 4' fill='none' stroke='%23C9302A' stroke-width='2.2' stroke-linecap='round'/%3E%3C/svg%3E"
XMARK = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40' preserveAspectRatio='none'%3E%3Cpath d='M5 6 C14 15 25 25 35 34 M34 5 C25 15 15 24 6 35' fill='none' stroke='%23B3241B' stroke-width='2.4' stroke-linecap='round'/%3E%3C/svg%3E"
RAIL_CSS = f'''.rail-h{{margin:0;font-family:'Anton',sans-serif;font-weight:400;line-height:1;text-transform:uppercase;letter-spacing:.01em;color:#E6D7B8}}
.ptrack{{position:absolute;left:0;right:0;display:flex;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:none;overscroll-behavior-x:contain}}
.ptrack::-webkit-scrollbar{{display:none}}
.pc{{position:relative;flex:none;scroll-snap-align:start;font-family:'Barlow Condensed',sans-serif;color:#E6D7B8}}
.pc-img{{position:relative;overflow:hidden;background-color:#E7E1D6}}
.pc-img img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .8s cubic-bezier(.2,.7,.2,1)}}
.pc:hover .pc-img img{{transform:scale(1.03)}}
.pc-img::after{{content:"";position:absolute;inset:0;pointer-events:none;background-image:url({GRIME});opacity:.1;mix-blend-mode:multiply}}
.pc-link{{position:absolute;inset:0;z-index:1}}
.pc-link:focus-visible{{outline:2px solid #E3A51C;outline-offset:-4px}}
.pc-ph{{position:absolute;z-index:3;left:10px;top:10px;pointer-events:none;border:1.5px solid #D2342A;outline:1px solid rgba(210,52,42,.45);outline-offset:2px;background:rgba(231,225,214,.82);color:#C42E25;font:700 10px/1 'Courier Prime',monospace;letter-spacing:.14em;text-transform:uppercase;padding:5px 7px 4px;transform:rotate(-4deg)}}
.pc-badge{{position:absolute;z-index:2;left:10px;bottom:14px;pointer-events:none;font:700 11px/1 'Courier Prime',monospace;letter-spacing:.1em;text-transform:uppercase;padding:7px 11px 6px;transform:rotate(-2.5deg);background-image:url({PAPER});background-size:120px;background-blend-mode:multiply;box-shadow:0 1px 3px rgba(0,0,0,.25);transition:opacity .25s}}
.pc-badge.tape{{background-color:rgba(232,221,192,.92);color:#0B0A09}}
.pc-badge.sale{{background-color:#B3241B;color:#F2E6CC}}
.pc-badge.mustard{{background-color:#E3A51C;color:#0B0A09}}
.pc:hover .pc-badge,.pc:focus-within .pc-badge{{opacity:0}}
.pc-wish{{position:absolute;z-index:4;top:8px;right:8px;width:42px;height:42px;display:flex;align-items:center;justify-content:center;padding:0;border:0;background:transparent;color:#0B0A09;cursor:pointer}}
.pc-wish svg{{overflow:visible}}
.pc-wish .hfill{{fill:#B3241B;transform-box:fill-box;transform-origin:50% 60%;transform:scale(0);transition:transform .3s cubic-bezier(.3,1.7,.5,1)}}
.pc-wish .hdrop{{fill:#8E1510;opacity:0;transform-box:fill-box}}
.pc-wish:hover .hfill,.pc-wish:focus-visible .hfill{{transform:scale(1)}}
.pc-wish:hover svg,.pc-wish:focus-visible svg{{animation:beat 1.1s ease-in-out infinite}}
.pc-wish:hover .hdrop,.pc-wish:focus-visible .hdrop{{animation:hdrip 1.1s ease-in .35s infinite}}
.pc-wish:active svg{{transform:scale(.86)}}
.pc-wish:focus-visible{{outline:2px solid #B3241B;outline-offset:-2px;border-radius:50%}}
@keyframes beat{{0%,100%{{transform:scale(1)}}14%{{transform:scale(1.2)}}28%{{transform:scale(.96)}}42%{{transform:scale(1.12)}}60%{{transform:scale(1)}}}}
@keyframes hdrip{{0%{{opacity:0;transform:translateY(0) scale(.5)}}20%{{opacity:1;transform:translateY(1px) scale(1)}}100%{{opacity:0;transform:translateY(16px) scale(.8,1.2)}}}}
.pc-qa{{position:absolute;z-index:3;left:0;right:0;bottom:0;box-sizing:border-box;background-color:#E2D3B1;background-image:url({PAPER});background-size:260px;box-shadow:inset 0 0 18px rgba(96,62,22,.3);transform:translateY(102%);transition:transform .42s cubic-bezier(.2,.9,.25,1)}}
.pc:hover .pc-qa,.pc-img:focus-within .pc-qa{{transform:translateY(0)}}
.pc-qa p{{margin:0;display:flex;justify-content:space-between;font:700 11px/1 'Courier Prime',monospace;letter-spacing:.16em;text-transform:uppercase;color:#0B0A09}}
.pc-qa p span:last-child{{color:#8E1C14}}
.pc-sizes{{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}}
.pc-size{{position:relative;height:40px;border:1.5px solid #0B0A09;background:transparent;color:#0B0A09;font:800 15px/1 'Barlow Condensed',sans-serif;letter-spacing:.04em;cursor:pointer;transition:background-color .12s,transform .12s}}
.pc-size:hover,.pc-size:focus-visible{{background-color:#E3A51C;transform:rotate(-2deg)}}
.pc-size:focus-visible{{outline:2px solid #0B0A09;outline-offset:2px}}
.pc-size:active{{transform:scale(.94)}}
.pc-size[disabled]{{cursor:not-allowed;color:rgba(11,10,9,.35);border-color:rgba(11,10,9,.3);background:url("{XMARK}") center/100% 100% no-repeat}}
.pc-size[disabled]:hover{{transform:none}}
.pc-info{{display:grid;grid-template-columns:1fr auto;column-gap:10px;align-items:baseline}}
.pc-name{{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#E6D7B8;font-weight:700;text-transform:uppercase;letter-spacing:.02em;line-height:1.1;transition:color .15s}}
.pc:hover .pc-name{{color:#E3A51C}}
.pc-rate{{font:700 13px/1 'Courier Prime',monospace;color:#CFC3A8;white-space:nowrap}}
.pc-rate b{{color:#E3A51C;font-weight:400;margin-right:2px}}
.pc-meta{{grid-column:1 / -1;margin:6px 0 0;font:400 13px/1.2 'Courier Prime',monospace;color:#8F8676}}
.pc-price{{grid-column:1 / -1;margin:14px 0 0;display:flex;gap:10px;align-items:baseline;font-weight:800;letter-spacing:.02em}}
.pc-price .now{{color:#E6D7B8}}
.pc-price .now.sale{{color:#E3A51C}}
.pc-price s{{position:relative;text-decoration:none;color:#8F8676;font-weight:700}}
.pc-price s::after{{content:"";position:absolute;left:-3px;right:-3px;top:42%;height:9px;background:url("{SCRIBBLE}") center/100% 100% no-repeat}}
.rail-arr{{position:relative;width:46px;height:46px;display:inline-flex;align-items:center;justify-content:center;padding:0;border:0;background:transparent;color:#E6D7B8;cursor:pointer}}
.rail-arr::before{{content:"";position:absolute;inset:0;border:2px solid #E6D7B8;transition:background-color .15s}}
.rail-arr svg{{position:relative;transition:transform .2s}}
.rail-arr:hover::before,.rail-arr:focus-visible::before{{background-color:#E6D7B8}}
.rail-arr:hover,.rail-arr:focus-visible{{color:#0B0A09}}
.rail-arr:hover .fw,.rail-arr:focus-visible .fw{{transform:translateX(3px)}}
.rail-arr:hover .bw,.rail-arr:focus-visible .bw{{transform:translateX(-3px)}}
.rail-arr:active{{transform:scale(.93)}}
.rail-arr:focus-visible{{outline:2px solid #E3A51C;outline-offset:3px}}
.pend{{position:relative!important;flex:none;scroll-snap-align:start}}
.pend .pwall{{position:absolute;inset:0;background:#141210 url({WALL}) center/cover;filter:brightness(.85) contrast(1.08)}}
.pend .pnote{{position:absolute;left:0;right:0;text-align:center;font:700 12px/1.3 'Courier Prime',monospace;letter-spacing:.12em;text-transform:uppercase;color:#CFC3A8}}'''

HEART = '''<svg width="{s}" height="{s}" viewBox="0 0 24 24" aria-hidden="true"><path class="hfill" d="M12 20.6 C6.5 16.6 2.6 13.2 2.6 8.7 2.6 5.8 4.8 3.7 7.4 3.7 9.3 3.7 10.9 4.8 12 6.4 13.1 4.8 14.7 3.7 16.6 3.7 19.2 3.7 21.4 5.8 21.4 8.7 21.4 13.2 17.5 16.6 12 20.6Z"></path><path d="M12 20.6 C6.5 16.6 2.6 13.2 2.6 8.7 2.6 5.8 4.8 3.7 7.4 3.7 9.3 3.7 10.9 4.8 12 6.4 13.1 4.8 14.7 3.7 16.6 3.7 19.2 3.7 21.4 5.8 21.4 8.7 21.4 13.2 17.5 16.6 12 20.6Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"></path><path d="M12 6.6 C11.3 9.4 12.8 11.6 11.6 14.2 11.1 15.6 12.2 17.4 12 19.6" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round"></path><path d="M10.4 8.6 13.4 9.1 M10.2 11.7 13.2 12.1 M10.6 14.9 13.4 15.3 M10.8 17.6 13.1 17.9" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round"></path><ellipse class="hdrop" cx="12" cy="22.2" rx="1.2" ry="1.6"></ellipse></svg>'''
ARROW = '''<svg class="{c}" width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="{d}" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"></path></svg>'''
FW = 'M3.6 12.4 C8.6 11.6 13.4 12.3 19.2 11.8 M14.2 6.4 C16.1 8.4 17.8 10.2 19.6 11.9 17.6 13.8 15.9 15.6 13.9 17.7'
BW = 'M20.4 11.6 C15.4 12.4 10.6 11.7 4.8 12.2 M9.8 6.3 C7.9 8.3 6.2 10.1 4.4 12 6.4 13.9 8.1 15.7 10.1 17.8'

def qa_clip(seed):
    r = np.random.default_rng(seed)
    top = [f'{x:.1f}% {r.uniform(0, 6):.1f}px' for x in np.linspace(0, 100, 16)]
    return 'polygon(' + ','.join(top + ['100% 100%', '0% 100%']) + ')'

def card(p, img, w, ih, sizes, z):
    name, meta, rate, price, was, badge, kind, sold, alt = p
    nm = name.replace('"', '&quot;')
    sz = ''.join(f'<button class="pc-size" type="button"{" disabled" if s in sold else ""} aria-label="Add {nm}, size {s}{" (sold out)" if s in sold else ""}">{s}</button>' for s in sizes)
    bd = f'<span class="pc-badge {kind}">{badge}</span>' if badge else ''
    pr = (f'<span class="now sale">{price}</span><s aria-label="was {was}">{was}</s>' if was else f'<span class="now">{price}</span>')
    return f'''<article class="pc" style="width: {w}px">
<div class="pc-img" style="height: {ih}px">
<img src="{img}" alt="{alt}" loading="lazy">
<a class="pc-link" href="#" aria-label="{nm}"></a>
<span class="pc-ph" aria-hidden="true">Placeholder</span>
{bd}
<button class="pc-wish" type="button" aria-label="Save {nm} to wishlist">{HEART.format(s=int(24 * z + 2))}</button>
<div class="pc-qa" style="padding: {14 * z:.0f}px {12 * z:.0f}px {12 * z:.0f}px; clip-path: {qa_clip(len(name))}"><p style="margin-bottom: {10 * z:.0f}px"><span>Quick add</span><span>pick a size</span></p><div class="pc-sizes">{sz}</div></div>
</div>
<div class="pc-info" style="margin-top: {14 * z:.0f}px">
<a class="pc-name" href="#" style="font-size: {18 * z + 1:.0f}px">{name}</a><span class="pc-rate"><b>★</b>{rate}</span>
<p class="pc-meta">{meta}</p>
<p class="pc-price" style="font-size: {19 * z + 1:.0f}px">{pr}</p>
</div>
</article>'''

def end_card(label, note, w, ih, z, seed, iris):
    t = tag(label, seed, z, iris)
    return f'''<a class="gtile pend" href="#" style="width: {w}px; height: {ih}px">
<div class="pwall" aria-hidden="true"></div>
<div class="ggrime" aria-hidden="true"></div>
{t}
<span class="pnote" aria-hidden="true" style="bottom: {26 * z + 6:.0f}px">{note}</span>
</a>'''

def rail(key, title, products, imgs, sizes, end_label, end_note, iris, mobile=False, defs=True):
    if mobile:
        w, ih, gap, pad, z, top, hfs = 250, 312, 10, 12, .78, 92, 28
    else:
        w, ih, gap, pad, z, top, hfs = 330, 412, 12, 16, 1, 112, 34
    cards = ''.join(card(p, im, w, ih, sizes, z) for p, im in zip(products, imgs))
    cards += end_card(end_label, end_note, w, ih, .8 if not mobile else .6, len(key) * 7, iris)
    # trailing spacer so the last card can snap flush to the padding
    cards += f'<div aria-hidden="true" style="flex: none; width: {pad - gap if pad > gap else 1}px"></div>'
    if mobile:
        head = f'''<div style="position: absolute; left: {pad}px; right: {pad}px; top: 34px; display: flex; align-items: baseline; gap: 14px">
<h2 id="{key}-h" class="rail-h worn" style="font-size: {hfs}px">{title}</h2>
<a class="gall" href="#" style="font-size: 14px">View all</a>
</div>
<span class="ph-flag" style="position: absolute; right: {pad}px; top: 8px; height: 22px; padding: 0 8px; font-size: 9.5px; letter-spacing: 0.08em">&#9888; Placeholder section</span>'''
    else:
        head = f'''<div style="position: absolute; left: {pad}px; top: 50px; display: flex; align-items: baseline; gap: 22px">
<h2 id="{key}-h" class="rail-h worn" style="font-size: {hfs}px">{title}</h2>
<a class="gall" href="#" style="font-size: 16px">View all</a>
<span class="ph-flag" style="height: 28px; padding: 0 10px; font-size: 11.5px; align-self: center">&#9888; Placeholder section — replace photos, names + prices before launch</span>
</div>
<div style="position: absolute; right: {pad}px; top: 44px; display: flex; gap: 10px">
<button class="rail-arr" type="button" data-dir="-1" aria-label="Previous products" aria-controls="{key}-track" onClick="{{{{railGo}}}}">{ARROW.format(c='bw', d=BW)}</button>
<button class="rail-arr" type="button" data-dir="1" aria-label="Next products" aria-controls="{key}-track" onClick="{{{{railGo}}}}">{ARROW.format(c='fw', d=FW)}</button>
</div>'''
    return f'''<section class="rail" data-rail aria-labelledby="{key}-h" style="position: absolute; inset: 0; background-color: #0B0A09; color: #E6D7B8; font-family: 'Barlow Condensed', sans-serif">
{DEFS if defs else ''}
{head}
<div id="{key}-track" class="ptrack" style="top: {top}px; gap: {gap}px; padding: 0 {pad}px 8px; scroll-padding-left: {pad}px">
{cards}
</div>
</section>'''

RAIL_H, RAIL_MH = 660, 520
def him(mobile=False, defs=True): return rail('him' + ('m' if mobile else ''), 'Gifts for him', HIM_P, HIM, M_SIZES, 'Shop all his', 'the whole filthy lot', 'ir-c', mobile, defs)
def her(mobile=False, defs=True): return rail('her' + ('m' if mobile else ''), 'Gifts for her', HER_P, HER, W_SIZES, 'Shop all hers', 'the whole filthy lot', 'ir-m', mobile, defs)
RAIL_JS = "(e) => { const b = e.currentTarget; const t = b.closest('[data-rail]').querySelector('.ptrack'); if (t) t.scrollBy({ left: Number(b.getAttribute('data-dir')) * (t.clientWidth - 140), behavior: 'smooth' }); }"
