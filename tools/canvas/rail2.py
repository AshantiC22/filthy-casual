"""ProductRail.dc.html — stateful, data-driven product rail (child DC), imported by the Gifts for him / her boards and Home."""
import os
import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gifting import tag, DEFS, GIFT_CSS
from rails import HIM, HER, HIM_P, HER_P, M_SIZES, W_SIZES, WALL
P = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'canvas'), '')
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Anton&amp;family=Ultra&amp;family=Barlow+Condensed:wght@600;700;800&amp;family=Courier+Prime:wght@400;700&amp;display=swap" rel="stylesheet">'

def cat(rows, imgs, sizes, prefix):
    out = []
    for i, (r, im) in enumerate(zip(rows, imgs)):
        name, meta, rate, price, was, badge, kind, sold, alt = r
        out.append(dict(id=f'{prefix}{i + 1}', name=name, meta=meta, rate=rate, price=price, was=was, badge=badge, badgeKind=kind, sold=sold, alt=alt, img=im, sizes=sizes))
    return out
# only what FILTHY CASUAL actually has: the Signature Tee and the Signature Cutoff. Women's comes later.
CATALOG = {'him': [
    dict(id='sig-tee', name='Signature Tee', meta='Oversized fit · 4 colours', rate='', price='$26', was='', badge='Drop 01', badgeKind='tape', sold=['3XL'],
         alt='Black Signature Tee laid flat, front with small chest print', img='/_blob/00b2d5ed9d3dc69e78a87fd5b6e5eb9b', sizes=['S', 'M', 'L', 'XL', 'XXL', '3XL'], page='ProductPage'),
    dict(id='sig-cutoff', name='Signature Cutoff', meta='Regular fit · 5 colours', rate='', price='$24', was='', badge='New in', badgeKind='mustard', sold=[],
         alt='Black Signature Cutoff laid flat, front with small chest print', img='/_blob/0f8b7155f405c3e6dbbb0e21839d2f01', sizes=['S', 'M', 'L', 'XL', 'XXL'], page='ProductPageCutoff'),
], 'her': []}

CSS = '''.pr{font-family:'Barlow Condensed',sans-serif;color:#E6D7B8;background-color:#0B0A09;overflow:hidden}
.pr a{color:inherit;text-decoration:none}
.pr-title{margin:0;font-family:'Anton',sans-serif;font-weight:400;line-height:1;text-transform:uppercase;letter-spacing:.01em;color:#E6D7B8}
.pr-flag{border:1px dashed #E0392E;color:#E0392E;font:700 10.5px/1 'Courier Prime',monospace;letter-spacing:.12em;text-transform:uppercase;padding:7px 9px 6px;white-space:nowrap}
.pr-count{font:700 14px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;color:#6F685D;margin-right:10px;font-variant-numeric:tabular-nums;white-space:nowrap}
.pr-count b{color:#E6D7B8;font-weight:700}
.pr-arr{position:relative;width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border:0;padding:0;background:transparent;color:#E6D7B8;cursor:pointer;border-radius:50%;transition:color .2s,opacity .3s}
.pr-arr::before{content:"";position:absolute;inset:0;border-radius:50%;background-color:#E6D7B8;transform:scale(.35);opacity:0;transition:transform .4s cubic-bezier(.2,.9,.3,1.25),opacity .25s}
.pr-arr::after{content:"";position:absolute;inset:0;border-radius:50%;box-shadow:inset 0 0 0 1px rgba(230,215,184,.28);transition:opacity .25s}
.pr-arr svg{position:relative;transition:transform .35s cubic-bezier(.2,.9,.3,1.3)}
.pr-arr:not(:disabled):hover{color:#0B0A09}
.pr-arr:not(:disabled):hover::before{transform:scale(1);opacity:1}
.pr-arr:not(:disabled):hover::after{opacity:0}
.pr-arr.nx:not(:disabled):hover svg{transform:translateX(2px)}
.pr-arr.pv:not(:disabled):hover svg{transform:translateX(-2px)}
.pr-arr:not(:disabled):active::before{transform:scale(.86)}
.pr-arr:disabled{opacity:.22;cursor:default}
.pr-arr:focus-visible{outline:2px solid #E3A51C;outline-offset:3px}
.pr-vp{position:absolute;left:0;right:0}
.pr-track{display:flex;height:100%;box-sizing:border-box;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:none;overscroll-behavior-x:contain;cursor:grab;outline:none}
.pr-track::-webkit-scrollbar{display:none}
.pr-track.drag{cursor:grabbing;user-select:none;-webkit-user-select:none}
.pr-track.drag .pc2{pointer-events:none}
.pr-track:focus-visible{box-shadow:inset 0 0 0 2px #E3A51C}
.pr-fade{position:absolute;top:0;bottom:0;width:80px;z-index:6;pointer-events:none;opacity:0;transition:opacity .4s}
.pr-fade.l{left:0;background:linear-gradient(to right,#0B0A09 8%,rgba(11,10,9,0))}
.pr-fade.r{right:0;background:linear-gradient(to left,#0B0A09 8%,rgba(11,10,9,0))}
.pr-fade.on{opacity:1}
.pc2{position:relative;flex:none;scroll-snap-align:start;opacity:0;transform:translateY(22px);transition:opacity .7s ease,transform .9s cubic-bezier(.2,.8,.2,1)}
.pr.rv .pc2{opacity:1;transform:none}
.pc2-img{position:relative;overflow:hidden;background-color:#E7E1D6;isolation:isolate}
.pc2-img img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;-webkit-user-drag:none;user-select:none;transition:transform 1s cubic-bezier(.2,.7,.2,1),transform-origin .5s ease-out}
.pr:not(.m) .pc2-img:hover img{transform:scale(1.08)}
.pc2-link{position:absolute;inset:0;z-index:1}
.pc2-link:focus-visible{outline:2px solid #E3A51C;outline-offset:-3px}
.pc2-ph{position:absolute;z-index:2;left:10px;top:10px;font:700 9.5px/1 'Courier Prime',monospace;letter-spacing:.14em;text-transform:uppercase;color:#B3241B;background-color:rgba(244,239,230,.9);border:1px solid rgba(179,36,27,.5);padding:5px 6px 4px;pointer-events:none}
.pc2-badge{position:absolute;z-index:2;left:10px;bottom:10px;font:700 10.5px/1 'Courier Prime',monospace;letter-spacing:.12em;text-transform:uppercase;padding:6px 8px 5px;pointer-events:none;transition:opacity .25s,transform .35s}
.pc2-badge.tape{background-color:#F2EBDD;color:#0B0A09}
.pc2-badge.sale{background-color:#B3241B;color:#F6EEDC}
.pc2-badge.mustard{background-color:#E3A51C;color:#0B0A09}
.pr:not(.m) .pc2:hover .pc2-badge,.pc2.qa-open .pc2-badge,.pc2.added .pc2-badge{opacity:0;transform:translateY(8px)}
.pc2-wish{position:absolute;z-index:3;top:6px;right:6px;width:40px;height:40px;border:0;padding:0;background-color:transparent;color:#0B0A09;cursor:pointer;display:flex;align-items:center;justify-content:center;border-radius:50%;transition:background-color .2s}
.pc2-wish:hover{background-color:rgba(255,255,255,.6)}
.pc2-wish:focus-visible{outline:2px solid #B3241B;outline-offset:-2px}
.pc2-wish svg{position:relative;overflow:visible;transition:transform .2s}
.pc2-wish:active svg{transform:scale(.82)}
.pc2-wish .hf{fill:#C42A20;transform-box:fill-box;transform-origin:center;transform:scale(0);transition:transform .4s cubic-bezier(.3,1.6,.5,1)}
.pc2-wish .ho{transition:stroke .2s}
.pc2-wish.on .hf{transform:scale(1)}
.pc2-wish.on .ho{stroke:#C42A20}
.pc2-wish.on svg{animation:hpop .5s cubic-bezier(.3,1.6,.5,1)}
@keyframes hpop{0%{transform:scale(.7)}55%{transform:scale(1.22)}100%{transform:scale(1)}}
.pc2-burst{position:absolute;left:50%;top:50%;width:0;height:0}
.pc2-burst i{position:absolute;left:-2px;top:-2px;width:4px;height:4px;border-radius:50%;background-color:#C42A20;opacity:0}
.pc2-burst i:nth-child(2n){background-color:#E3A51C;width:3px;height:3px}
.pc2-burst i:nth-child(1){--r:0deg}.pc2-burst i:nth-child(2){--r:51deg}.pc2-burst i:nth-child(3){--r:103deg}.pc2-burst i:nth-child(4){--r:154deg}.pc2-burst i:nth-child(5){--r:206deg}.pc2-burst i:nth-child(6){--r:257deg}.pc2-burst i:nth-child(7){--r:309deg}
.pc2-wish.on .pc2-burst i{animation:hburst .6s cubic-bezier(.2,.8,.3,1) forwards}
@keyframes hburst{0%{opacity:1;transform:rotate(var(--r)) translateY(-6px) scale(1)}100%{opacity:0;transform:rotate(var(--r)) translateY(-21px) scale(.3)}}
.pc2-qa{position:absolute;z-index:4;left:8px;right:8px;bottom:8px;box-sizing:border-box;padding:12px;background-color:rgba(14,12,11,.88);-webkit-backdrop-filter:blur(10px) saturate(1.2);backdrop-filter:blur(10px) saturate(1.2);color:#E6D7B8;transform:translateY(calc(100% + 14px));transition:transform .5s cubic-bezier(.2,.9,.25,1)}
.pr:not(.m) .pc2:hover .pc2-qa,.pr:not(.m) .pc2-img:has(:focus-visible) .pc2-qa,.pc2.qa-open .pc2-qa,.pc2.added .pc2-qa{transform:none}
.pc2-qa p{margin:0 0 10px;display:flex;justify-content:space-between;font:700 12.5px/1 'Barlow Condensed',sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#CFC3A8}
.pc2-qa p span:last-child{color:#6F685D}
.pc2-sizes{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}
.pc2-size{height:38px;border:1px solid rgba(230,215,184,.3);background-color:transparent;color:#E6D7B8;font:700 15px/1 'Barlow Condensed',sans-serif;letter-spacing:.04em;cursor:pointer;transition:background-color .15s,border-color .15s,color .15s,transform .15s}
.pc2-size:not(:disabled):hover{background-color:#E6D7B8;border-color:#E6D7B8;color:#0B0A09}
.pc2-size:not(:disabled):active{transform:scale(.93)}
.pc2-size:focus-visible{outline:2px solid #E3A51C;outline-offset:1px}
.pc2-size:disabled{opacity:.28;cursor:not-allowed;text-decoration:line-through;text-decoration-thickness:1.5px}
.pc2-done{display:flex;align-items:center;gap:10px;height:38px;font:800 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#E6D7B8}
.pc2-done svg{flex:none;color:#E3A51C}
.pc2-done b{margin-left:auto;font:800 14px/1 'Barlow Condensed',sans-serif;letter-spacing:.08em;color:#E3A51C}
.pc2-timer{display:block;height:2px;margin-top:10px;background-color:#E3A51C;transform-origin:left;animation:qtimer 1.9s linear forwards}
@keyframes qtimer{from{transform:scaleX(1)}to{transform:scaleX(0)}}
.pc2-plus{display:none}
.pr.m .pc2-plus{position:absolute;z-index:5;right:8px;bottom:8px;width:36px;height:36px;display:flex;align-items:center;justify-content:center;border:0;padding:0;border-radius:50%;background-color:rgba(14,12,11,.88);color:#E6D7B8;cursor:pointer;transition:transform .35s cubic-bezier(.2,.9,.3,1.3),background-color .2s}
.pr.m .pc2.qa-open .pc2-plus{transform:rotate(45deg);background-color:#E6D7B8;color:#0B0A09}
.pr.m .pc2-qa{right:50px;padding:10px}
.pr.m .pc2-size{height:34px;font-size:14px}
.pc2-info{display:grid;grid-template-columns:minmax(0,1fr) auto;column-gap:10px;align-items:baseline;margin-top:14px}
.pc2-name{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-weight:700;text-transform:uppercase;letter-spacing:.02em;color:#E6D7B8;transition:color .2s}
.pr:not(.m) .pc2:hover .pc2-name{color:#E3A51C}
.pc2-rate{font:700 14px/1 'Barlow Condensed',sans-serif;color:#CFC3A8;white-space:nowrap}
.pc2-rate b{color:#E3A51C;font-weight:400;margin-right:3px}
.pc2-meta{grid-column:1 / -1;margin:5px 0 0;font:600 15px/1.2 'Barlow Condensed',sans-serif;letter-spacing:.02em;color:#8F8676;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pc2-price{grid-column:1 / -1;margin:12px 0 0;display:flex;gap:10px;align-items:baseline;font-weight:800;letter-spacing:.02em;color:#E6D7B8}
.pc2-price .sale{color:#E3A51C}
.pc2-price s{color:#7D7568;font-weight:700;text-decoration-color:#C42A20;text-decoration-thickness:2px}
.pr-bar{position:absolute;height:2px;background-color:rgba(230,215,184,.12);overflow:hidden}
.pr-thumb{position:absolute;left:0;top:0;bottom:0;background-color:#E3A51C;transition:transform .14s linear,width .3s ease}
.pr-toast{position:absolute;z-index:8;display:flex;align-items:center;gap:10px;padding:10px 14px 9px;background-color:#E6D7B8;color:#0B0A09;font:800 14px/1 'Barlow Condensed',sans-serif;letter-spacing:.05em;text-transform:uppercase;white-space:nowrap;pointer-events:none;opacity:0;transform:translateY(-10px);transition:opacity .3s,transform .5s cubic-bezier(.2,.9,.25,1.25)}
.pr-toast.show{opacity:1;transform:none}
.pr-toast em{font-style:normal;color:#B3241B}
.pr-toast span{font:600 13px/1 'Barlow Condensed',sans-serif;letter-spacing:.06em;color:#5E574C}
.pend{position:relative!important;flex:none;scroll-snap-align:start;opacity:0;transition:opacity .9s ease .35s}
.pr.rv .pend{opacity:1}
.pend .pwall{position:absolute;inset:0;background:#141210 url(''' + WALL + ''') center/cover;filter:brightness(.85) contrast(1.08)}
.pend .pnote{position:absolute;left:0;right:0;text-align:center;font:700 12px/1.3 'Courier Prime',monospace;letter-spacing:.12em;text-transform:uppercase;color:#CFC3A8}
@media (prefers-reduced-motion:reduce){.pr *{animation:none!important;transition:none!important}.pc2,.pend{opacity:1;transform:none}}'''

HEART = '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path class="hf" d="M12 20.4C6.6 16.5 2.8 13.1 2.8 8.8c0-2.8 2.1-4.9 4.7-4.9 1.8 0 3.4 1 4.5 2.6 1.1-1.6 2.7-2.6 4.5-2.6 2.6 0 4.7 2.1 4.7 4.9 0 4.3-3.8 7.7-9.2 11.6Z"></path><path class="ho" d="M12 20.4C6.6 16.5 2.8 13.1 2.8 8.8c0-2.8 2.1-4.9 4.7-4.9 1.8 0 3.4 1 4.5 2.6 1.1-1.6 2.7-2.6 4.5-2.6 2.6 0 4.7 2.1 4.7 4.9 0 4.3-3.8 7.7-9.2 11.6Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"></path></svg><span class="pc2-burst" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></span>'
CHEV_L = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M14.6 5.4 8 12l6.6 6.6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
CHEV_R = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M9.4 5.4 16 12l-6.6 6.6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
CHECK = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 12.5 9.5 17.5 19.5 6.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
PLUS = '<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"></path></svg>'

def end_block(flag, label, w, ih, z, seed, iris):
    return f'''<sc-if value="{{{{{flag}}}}}" hint-placeholder-val="{{{{ false }}}}">
<a class="gtile pend" href="{{{{shopHref}}}}" draggable="false" style="width: {w}px; height: {ih}px">
<div class="pwall" aria-hidden="true"></div>
<div class="ggrime" aria-hidden="true"></div>
{tag(label, seed, z, iris)}
</a>
</sc-if>'''

TEMPLATE = '''<x-dc>
<helmet>
''' + FONTS + '''
<style>
body{margin:0;background:#0B0A09}
''' + GIFT_CSS + '\n' + CSS + '''
</style>
</helmet>
<section class="pr {{rootCls}}" ref="{{rootRef}}" aria-labelledby="{{hid}}" style="position: relative; width: {{w}}; height: {{h}}">
''' + DEFS + '''
<div class="fc-rv" style="position: absolute; left: {{pad}}; top: {{headTop}}; display: flex; align-items: center; gap: {{headGap}}">
<h2 id="{{hid}}" class="pr-title worn" style="font-size: {{titleSize}}">{{title}}</h2>
<a class="gall" href="{{shopHref}}" style="font-size: {{allSize}}">View all</a>
<sc-if value="{{desktop}}" hint-placeholder-val="{{ true }}"><span class="pr-flag">&#9888; Placeholder — swap photos + prices</span></sc-if>
</div>
<sc-if value="{{mobile}}" hint-placeholder-val="{{ false }}"><span class="pr-flag" style="position: absolute; right: 12px; top: 8px; font-size: 9px; padding: 5px 7px 4px">&#9888; Placeholder</span></sc-if>
<sc-if value="{{desktop}}" hint-placeholder-val="{{ true }}">
<div class="fc-rv d1" style="position: absolute; right: 12px; top: 40px; display: flex; align-items: center; gap: 4px">
<span class="pr-count" aria-hidden="true"><b>{{countA}}</b> / {{countB}}</span>
<button class="pr-arr pv" type="button" aria-label="Previous products" aria-controls="{{tid}}" disabled="{{prevOff}}" onClick="{{prev}}">''' + CHEV_L + '''</button>
<button class="pr-arr nx" type="button" aria-label="Next products" aria-controls="{{tid}}" disabled="{{nextOff}}" onClick="{{next}}">''' + CHEV_R + '''</button>
</div>
</sc-if>
<div class="pr-toast {{toastCls}}" role="status" aria-live="polite" style="{{toastPos}}">{{toastLead}} <em>{{toastName}}</em> <span>{{toastTail}}</span></div>
<div class="pr-vp" style="top: {{trackTop}}; height: {{trackH}}">
<div id="{{tid}}" class="pr-track" ref="{{trackRef}}" tabIndex="0" role="region" aria-roledescription="carousel" aria-label="{{title}}, use left and right arrow keys to scroll" style="gap: {{gap}}; padding: 0 {{pad}} 8px; scroll-padding-left: {{pad}}" onScroll="{{onScroll}}" onPointerDown="{{onDown}}" onPointerMove="{{onMove}}" onPointerUp="{{onUp}}" onPointerCancel="{{onUp}}" onClickCapture="{{onClickCap}}" onKeyDown="{{onKey}}">
<sc-for list="{{items}}" as="it" hint-placeholder-count="4">
<article class="pc2 {{it.cls}}" style="width: {{cardW}}; transition-delay: {{it.delay}}">
<div class="pc2-img" style="height: {{imgH}}" onPointerMove="{{zoom}}" onPointerLeave="{{unzoom}}">
<img src="{{it.img}}" alt="{{it.alt}}" draggable="false">
<a class="pc2-link" href="{{it.href}}" aria-label="{{it.name}}" draggable="false"></a>
<span class="pc2-ph" aria-hidden="true">Photo placeholder</span>
<sc-if value="{{it.hasBadge}}" hint-placeholder-val="{{ false }}"><span class="pc2-badge {{it.badgeKind}}">{{it.badge}}</span></sc-if>
<button class="pc2-wish {{it.wishCls}}" type="button" aria-pressed="{{it.wished}}" aria-label="{{it.wishLabel}}" onClick="{{it.toggleWish}}">''' + HEART + '''</button>
<button class="pc2-plus" type="button" aria-expanded="{{it.qaOpen}}" aria-label="{{it.qaLabel}}" onClick="{{it.toggleQa}}">''' + PLUS + '''</button>
<div class="pc2-qa">
<sc-if value="{{it.notAdded}}" hint-placeholder-val="{{ true }}">
<p><span>Quick add</span><span>Select size</span></p>
<div class="pc2-sizes">
<sc-for list="{{it.sizes}}" as="s" hint-placeholder-count="7"><button class="pc2-size" type="button" disabled="{{s.out}}" aria-label="{{s.label}}" onClick="{{s.pick}}">{{s.size}}</button></sc-for>
</div>
</sc-if>
<sc-if value="{{it.isAdded}}" hint-placeholder-val="{{ false }}">
<div class="pc2-done">''' + CHECK + '''Added to bag<b>Size {{it.addedSize}}</b></div><span class="pc2-timer"></span>
</sc-if>
</div>
</div>
<div class="pc2-info">
<a class="pc2-name" href="{{it.href}}" draggable="false" style="font-size: {{nameSize}}">{{it.name}}</a><sc-if value="{{it.hasRate}}" hint-placeholder-val="{{ false }}"><span class="pc2-rate"><b>&#9733;</b>{{it.rate}}</span></sc-if>
<p class="pc2-meta">{{it.meta}}</p>
<p class="pc2-price" style="font-size: {{priceSize}}"><sc-if value="{{it.sale}}" hint-placeholder-val="{{ false }}"><span class="sale">{{it.price}}</span><s>{{it.was}}</s></sc-if><sc-if value="{{it.full}}" hint-placeholder-val="{{ true }}"><span>{{it.price}}</span></sc-if></p>
</div>
</article>
</sc-for>
''' + end_block('endHimD', 'Shop all', 330, 412, .8, 21, 'ir-c') + end_block('endHerD', 'Shop the set', 330, 412, .8, 21, 'ir-m') + end_block('endHimM', 'Shop all', 250, 312, .6, 21, 'ir-c') + end_block('endHerM', 'Shop the set', 250, 312, .6, 21, 'ir-m') + '''
<div aria-hidden="true" style="flex: none; width: 4px"></div>
</div>
<div class="pr-fade l {{fadeL}}" aria-hidden="true"></div>
<div class="pr-fade r {{fadeR}}" aria-hidden="true"></div>
</div>
<div class="pr-bar" aria-hidden="true" style="left: {{pad}}; right: {{pad}}; top: {{barTop}}"><span class="pr-thumb" style="width: {{thumbW}}; transform: translateX({{thumbX}})"></span></div>
</section>
</x-dc>'''

JS = r'''class Component extends DCLogic {
  catalog() { return __CATALOG__; }
  cfg() {
    const m = (this.props.layout ?? 'desktop') === 'mobile';
    return m
      ? { m, w: 390, h: 534, cw: 250, ih: 312, gap: 10, pad: 12, top: 78, th: 408, bar: 498 }
      : { m, w: 1440, h: 660, cw: 330, ih: 412, gap: 12, pad: 16, top: 104, th: 512, bar: 630 };
  }
  products() { const ex = this.props.exclude; return this.catalog()[(this.props.collection ?? 'him') === 'her' ? 'her' : 'him'].filter((p) => !ex || p.id !== ex); }
  st(k, d) { const s = this.state; return s && s[k] !== undefined ? s[k] : d; }

  // ---- lifecycle: the class-component equivalent of useEffect(() => { ...; return cleanup }, [])
  componentDidMount() {
    this._alive = true;
    this._timers = new Set();
    this._reduced = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
    const reveal = () => { if (!this.st('rv', false)) this.setState({ rv: true }); };
    if (typeof IntersectionObserver === 'function' && this._root) {
      this._io = new IntersectionObserver((es) => {
        if (es.some((e) => e.isIntersecting)) { reveal(); this._io.disconnect(); }
      }, { threshold: 0.12 });
      this._io.observe(this._root);
    } else reveal();
    this.later(reveal, 1500);
    if (typeof ResizeObserver === 'function' && this._track) {
      this._ro = new ResizeObserver(() => this.schedule());
      this._ro.observe(this._track);
    }
    this.measure();
  }
  componentWillUnmount() {
    this._alive = false;
    cancelAnimationFrame(this._anim); cancelAnimationFrame(this._raf);
    if (this._io) this._io.disconnect();
    if (this._ro) this._ro.disconnect();
    this._timers.forEach((t) => clearTimeout(t)); this._timers.clear();
  }
  later(fn, ms) {
    const id = setTimeout(() => { this._timers.delete(id); if (this._alive) fn(); }, ms);
    this._timers.add(id); return id;
  }
  drop(id) { if (id) { clearTimeout(id); this._timers.delete(id); } }

  // ---- scroll model: derived state only (progress, edges, visible window)
  step() { const c = this.cfg(); return c.cw + c.gap; }
  maxScroll() { const t = this._track; return t ? Math.max(0, t.scrollWidth - t.clientWidth) : 0; }
  schedule() { if (!this._raf) this._raf = requestAnimationFrame(() => this.measure()); }
  measure() {
    this._raf = 0;
    const t = this._track; if (!t || !this._alive) return;
    const c = this.cfg(), s = this.step(), max = this.maxScroll(), x = t.scrollLeft, n = this.products().length;
    const next = {
      prog: max ? x / max : 0,
      frac: Math.min(1, t.clientWidth / t.scrollWidth),
      canPrev: x > 4,
      canNext: x < max - 4,
      first: Math.min(n - 1, Math.round(x / s)),
      vis: Math.max(1, Math.floor((t.clientWidth - c.pad + c.gap) / s))
    };
    const o = this.state || {};
    const same = o.canPrev === next.canPrev && o.canNext === next.canNext && o.first === next.first && o.vis === next.vis &&
      Math.abs((o.prog ?? -1) - next.prog) < 0.002 && Math.abs((o.frac ?? -1) - next.frac) < 0.002;
    if (!same) this.setState(next);
  }

  // ---- motion: eased programmatic scrolling (snap off while animating, back on after)
  animateTo(target, dur) {
    const t = this._track; if (!t) return;
    cancelAnimationFrame(this._anim);
    const from = t.scrollLeft, d = target - from;
    if (Math.abs(d) < 1) { t.style.scrollSnapType = ''; return; }
    if (this._reduced) { t.scrollLeft = target; t.style.scrollSnapType = ''; return; }
    const ms = dur || Math.min(950, 420 + Math.abs(d) * 0.32), t0 = performance.now();
    const ease = (p) => 1 - Math.pow(1 - p, 4);
    t.style.scrollSnapType = 'none';
    const tick = (now) => {
      const p = Math.min(1, (now - t0) / ms);
      t.scrollLeft = from + d * ease(p);
      if (p < 1) this._anim = requestAnimationFrame(tick);
      else { this._anim = 0; t.style.scrollSnapType = ''; this.schedule(); }
    };
    this._anim = requestAnimationFrame(tick);
  }
  go(dir) {
    const t = this._track; if (!t) return;
    const s = this.step(), page = Math.max(1, this.st('vis', 4) - 1);
    const cur = Math.round(t.scrollLeft / s);
    this.animateTo(Math.max(0, Math.min(this.maxScroll(), (cur + dir * page) * s)));
  }
  snap() {
    const t = this._track; if (!t) return;
    const s = this.step();
    this.animateTo(Math.min(this.maxScroll(), Math.round(t.scrollLeft / s) * s), 480);
  }

  // ---- mouse drag with velocity tracking + inertia, then snap to the nearest card
  down(e) {
    if (e.pointerType !== 'mouse' || e.button !== 0) return;
    cancelAnimationFrame(this._anim);
    const t = this._track;
    this._drag = { x: e.clientX, sl: t.scrollLeft, moved: false, v: 0, lx: e.clientX, lt: e.timeStamp, id: e.pointerId };
  }
  move(e) {
    const d = this._drag, t = this._track; if (!d || !t) return;
    const dx = e.clientX - d.x;
    if (!d.moved) {
      if (Math.abs(dx) < 6) return;
      d.moved = true;
      try { t.setPointerCapture(d.id); } catch (err) {}
      t.style.scrollSnapType = 'none'; t.classList.add('drag');
    }
    t.scrollLeft = d.sl - dx;
    const dt = Math.max(1, e.timeStamp - d.lt);
    d.v = 0.75 * ((e.clientX - d.lx) / dt) + 0.25 * d.v;
    d.lx = e.clientX; d.lt = e.timeStamp;
  }
  up() {
    const d = this._drag, t = this._track; this._drag = null;
    if (!d || !d.moved || !t) return;
    t.classList.remove('drag');
    this._suppress = true; this.later(() => { this._suppress = false; }, 80);
    let v = -d.v * 16;
    if (this._reduced || Math.abs(v) < 1.5) { this.snap(); return; }
    const glide = () => {
      v *= 0.93; t.scrollLeft += v;
      if (Math.abs(v) > 0.7 && t.scrollLeft > 0 && t.scrollLeft < this.maxScroll()) this._anim = requestAnimationFrame(glide);
      else this.snap();
    };
    this._anim = requestAnimationFrame(glide);
  }

  // ---- product state: wishlist, quick add, add-to-bag feedback, toast
  toast(lead, name, tail) {
    this.drop(this._toastT);
    this.setState({ toastOn: true, toastLead: lead, toastName: name, toastTail: tail });
    this._toastT = this.later(() => this.setState({ toastOn: false }), 2600);
  }
  toggleWish(p) {
    if (typeof this.props.onWish === 'function') {
      const on = !(this.props.wished || {})[p.id];
      this.props.onWish(p.id, on);
      if (on) this.toast('Saved', p.name, 'to wishlist');
      return;
    }
    const wish = Object.assign({}, this.st('wish', {}));
    wish[p.id] = !wish[p.id];
    this.setState({ wish });
    if (wish[p.id]) this.toast('Saved', p.name, 'to wishlist');
  }
  toggleQa(p) {
    const qa = Object.assign({}, this.st('qa', {}));
    qa[p.id] = !qa[p.id];
    this.setState({ qa });
  }
  pick(p, size) {
    const added = Object.assign({}, this.st('added', {}), { [p.id]: size });
    const qa = Object.assign({}, this.st('qa', {}), { [p.id]: false });
    this.setState({ added, qa, bag: this.st('bag', 0) + 1 });
    this.toast('Added', p.name, 'size ' + size);
    if (typeof this.props.onAdd === 'function') {
      this.props.onAdd({ id: p.id, name: p.name, meta: p.meta, size, img: p.img, price: parseFloat(String(p.price).replace(/[^0-9.]/g, '')) || 0 });
    }
    this._addT = this._addT || {};
    this.drop(this._addT[p.id]);
    this._addT[p.id] = this.later(() => {
      const a = Object.assign({}, this.st('added', {})); delete a[p.id]; this.setState({ added: a });
    }, 1900);
  }

  handlers() {
    if (this._h) return this._h;
    const pad2 = (n) => (n < 10 ? '0' : '') + n;
    this._pad2 = pad2;
    this._h = {
      rootRef: (el) => { this._root = el; },
      trackRef: (el) => { this._track = el; },
      onScroll: () => this.schedule(),
      onDown: (e) => this.down(e),
      onMove: (e) => this.move(e),
      onUp: (e) => this.up(e),
      onClickCap: (e) => { if (this._suppress) { e.preventDefault(); e.stopPropagation(); } },
      onKey: (e) => {
        if (e.key === 'ArrowRight') { e.preventDefault(); this.go(1); }
        else if (e.key === 'ArrowLeft') { e.preventDefault(); this.go(-1); }
      },
      prev: () => this.go(-1),
      next: () => this.go(1),
      // pointer-follow zoom: written straight to the element (no re-render per mousemove)
      zoom: (e) => {
        if (e.pointerType !== 'mouse' || this._drag) return;
        const box = e.currentTarget, img = box.querySelector('img'); if (!img) return;
        const r = box.getBoundingClientRect();
        img.style.transformOrigin = ((e.clientX - r.left) / r.width * 100).toFixed(1) + '% ' + ((e.clientY - r.top) / r.height * 100).toFixed(1) + '%';
      },
      unzoom: (e) => { const img = e.currentTarget.querySelector('img'); if (img) img.style.transformOrigin = ''; }
    };
    return this._h;
  }

  renderVals() {
    const c = this.cfg(), h = this.handlers(), px = (v) => v + 'px';
    const col = (this.props.collection ?? 'him') === 'her' ? 'her' : 'him';
    const ps = this.products(), n = ps.length;
    const wish = this.props.wished || this.st('wish', {}), qa = this.st('qa', {}), added = this.st('added', {});
    const first = this.st('first', 0), vis = this.st('vis', c.m ? 1 : 4);
    const frac = this.st('frac', c.m ? 0.4 : 0.66), prog = this.st('prog', 0);
    const items = ps.map((p, i) => {
      const w = !!wish[p.id], open = !!qa[p.id], a = added[p.id];
      return {
        id: p.id, name: p.name, meta: p.meta, rate: p.rate, hasRate: !!p.rate, price: p.price, was: p.was, img: p.img, alt: p.alt,
        href: p.page ? p.page + (c.m ? 'Mobile' : '') + '.dc.html' : '#',
        badge: p.badge, badgeKind: p.badgeKind, hasBadge: !!p.badge,
        sale: !!p.was, full: !p.was,
        delay: (i * 70) + 'ms',
        cls: (open ? 'qa-open ' : '') + (a ? 'added' : ''),
        wished: w, wishCls: w ? 'on' : '',
        wishLabel: (w ? 'Remove ' : 'Save ') + p.name + (w ? ' from wishlist' : ' to wishlist'),
        qaOpen: open, qaLabel: (open ? 'Close quick add for ' : 'Quick add ') + p.name,
        isAdded: !!a, notAdded: !a, addedSize: a || '',
        toggleWish: () => this.toggleWish(p),
        toggleQa: () => this.toggleQa(p),
        sizes: p.sizes.map((sz) => {
          const out = p.sold.indexOf(sz) >= 0;
          return { size: sz, out, label: 'Add ' + p.name + ', size ' + sz + (out ? ', sold out' : ''), pick: () => this.pick(p, sz) };
        })
      };
    });
    return Object.assign({}, h, {
      rootCls: (c.m ? 'm ' : '') + (this.st('rv', false) ? 'rv' : ''),
      w: px(c.w), h: px(c.h), pad: px(c.pad), gap: px(c.gap),
      cardW: px(c.cw), imgH: px(c.ih), trackTop: px(c.top), trackH: px(c.th), barTop: px(c.bar),
      headTop: px(c.m ? 30 : 46), headGap: px(c.m ? 14 : 22),
      titleSize: px(c.m ? 28 : 34), allSize: px(c.m ? 14 : 16), nameSize: px(c.m ? 15 : 18), priceSize: px(c.m ? 16 : 19),
      desktop: !c.m, mobile: c.m, shopHref: c.m ? 'ShopPageMobile.dc.html' : 'ShopPage.dc.html',
      title: this.props.title || (col === 'her' ? 'Women’s Wear' : 'Men’s Wear'),
      hid: 'pr-' + col + (c.m ? '-m' : '') + '-h', tid: 'pr-' + col + (c.m ? '-m' : '') + '-track',
      items,
      countA: this._pad2(first + 1) + '–' + this._pad2(Math.min(n, first + vis)), countB: this._pad2(n),
      prevOff: !this.st('canPrev', false), nextOff: !this.st('canNext', true),
      fadeL: this.st('canPrev', false) ? 'on' : '', fadeR: this.st('canNext', true) ? 'on' : '',
      thumbW: (frac * 100).toFixed(2) + '%',
      thumbX: (frac < 1 ? prog * (1 - frac) / frac * 100 : 0).toFixed(2) + '%',
      toastCls: this.st('toastOn', false) ? 'show' : '',
      toastLead: this.st('toastLead', 'Added'), toastName: this.st('toastName', ''), toastTail: this.st('toastTail', ''),
      toastPos: c.m ? 'left: 12px; bottom: 6px' : 'right: 150px; top: 44px',
      endHimD: !c.m && col === 'him', endHerD: !c.m && col === 'her', endHimM: c.m && col === 'him', endHerM: c.m && col === 'her'
    });
  }
}'''

def build():
    js = JS.replace('__CATALOG__', json.dumps(CATALOG, ensure_ascii=False))
    props = '{"collection":{"editor":"enum","options":["him","her"],"default":"him"},"layout":{"editor":"enum","options":["desktop","mobile"],"default":"desktop"},"onAdd":{"editor":null},"onWish":{"editor":null},"wished":{"editor":null},"exclude":{"editor":"text","default":""},"title":{"editor":null},"$preview":{"width":1440,"height":660}}'
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Product rail</title>
<script src="./support.js"></script>
</head>
<body>
{TEMPLATE}
<script type="text/x-dc" data-dc-script data-props='{props}'>
{js}
</script>
</body>
</html>
'''
    assert "'" not in props
    open(P + 'ProductRail.dc.html', 'w').write(html)

def wrapper(title, w, h, collection, layout):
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
<style>
body{{margin:0;background:#0B0A09}}
</style>
</helmet>
<div style="position: relative; width: {w}px; height: {h}px; overflow: hidden; background-color: #0B0A09">
<dc-import name="ProductRail" collection="{collection}" layout="{layout}" hint-size="{w}px,{h}px"></dc-import>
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
RAIL_H, RAIL_MH = 660, 534
def import_block(collection, layout, store=False, title=None, exclude=None):
    w, h = (1440, RAIL_H) if layout == 'desktop' else (390, RAIL_MH)
    hooks = ' on-add="{{storeAdd}}" on-wish="{{storeWish}}" wished="{{wishMap}}"' if store else ''
    t = f' title="{title}"' if title else ''
    t += f' exclude="{exclude}"' if exclude else ''
    return f'<dc-import name="ProductRail" collection="{collection}" layout="{layout}"{t}{hooks} hint-size="{w}px,{h}px"></dc-import>'

if __name__ == '__main__':
    build()
    for f, t, w, h, c, l in (('GiftsHim', 'Men’s Wear — rail', 1440, RAIL_H, 'him', 'desktop'), ('GiftsHimMobile', 'Men’s Wear — rail (mobile)', 390, RAIL_MH, 'him', 'mobile')):
        open(P + f + '.dc.html', 'w').write(wrapper(t, w, h, c, l))
    print('ok')
