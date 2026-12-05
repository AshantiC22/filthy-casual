"""ShopGrid.dc.html — the shop / collection page body (stateful: collection tabs, filters, sort, active chips, quick add, wishlist)."""
import os
import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rail2
from rails import HIM, HER, HIM_P, HER_P, M_SIZES, W_SIZES
from motion import MOTION_CSS
P = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'canvas'), '')
SHOP_H, SHOP_MH = 1000, 780
B = '/_blob/'

META = {  # id: (category, collection, colour, new)
    'm1': ('Hoodies', 'gym', 'Ash', False), 'm2': ('Shorts', 'gym', 'Black', False), 'm3': ('Sweatpants', 'street', 'Black', False),
    'm4': ('Tees', 'gym', 'Black', False), 'm5': ('Shorts', 'gym', 'Black', False),
    'w1': ('Tanks', 'ripset', 'Black', False), 'w2': ('Bras', 'ripset', 'Bone', False), 'w3': ('Tees', 'ripset', 'Bone', False), 'w4': ('Tanks', 'ripset', 'Bone', True),
}
def products():   # only what exists: the Signature Tee and the Signature Cutoff
    out = [{'id': 'sig-tee', 'name': 'Signature Tee', 'meta': 'Oversized fit · 4 colours', 'rate': '', 'price': '$26', 'was': '', 'badge': 'New in', 'badgeKind': 'mustard',
            'sold': ['3XL'], 'alt': 'Signature Tee laid flat, front with chest print', 'img': B + '00b2d5ed9d3dc69e78a87fd5b6e5eb9b',
            'sizes': ['S', 'M', 'L', 'XL', 'XXL', '3XL'], 'cat': 'Tees', 'col': 'street', 'street': True, 'colour': ['Black', 'Grey', 'Coffee', 'Apricot'], 'isNew': True, 'sig': True, 'page': 'ProductPage'},
           {'id': 'sig-cutoff', 'name': 'Signature Cutoff', 'meta': 'Regular fit · 5 colours', 'rate': '', 'price': '$24', 'was': '', 'badge': 'New in', 'badgeKind': 'mustard',
            'sold': [], 'alt': 'Black Signature Cutoff laid flat, front with chest print', 'img': B + '0f8b7155f405c3e6dbbb0e21839d2f01',
            'sizes': ['S', 'M', 'L', 'XL', 'XXL'], 'cat': 'Tanks', 'col': 'gym', 'street': False, 'colour': ['Black', 'Grey', 'Coffee', 'Blue'], 'isNew': True, 'sig': True, 'page': 'ProductPageCutoff'}]
    for o in out: o['num'] = float(o['price'].replace('$', ''))
    return out

CSS = '''.shop{position:relative}
.sh-crumb{position:absolute;display:flex;gap:8px;margin:0;padding:0;list-style:none;font-weight:600;font-size:14px;letter-spacing:.04em;color:#8F8676}
.sh-crumb a{color:inherit;text-decoration:none}.sh-crumb a:hover{color:#E6D7B8}
.sh-crumb li+li::before{content:"/";margin-right:8px;color:#4A443B}
.sh-title{position:absolute;margin:0;font-family:'Anton',sans-serif;font-weight:400;line-height:1;text-transform:uppercase;letter-spacing:.01em;color:#E6D7B8}
.sh-intro{position:absolute;margin:0;font-weight:600;font-size:17px;color:#8F8676}
.sh-tabs{position:absolute;display:flex;gap:6px;overflow-x:auto;scrollbar-width:none}
.sh-tabs::-webkit-scrollbar{display:none}
.sh-tab{flex:none;height:42px;padding:0 18px;border:1.5px solid rgba(230,215,184,.25);background:transparent;color:#CFC3A8;font:700 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.08em;text-transform:uppercase;cursor:pointer;transition:background-color .15s,border-color .15s,color .15s}
.sh-tab:hover{border-color:#E6D7B8;color:#E6D7B8}
.sh-tab.on{background-color:#E6D7B8;border-color:#E6D7B8;color:#0B0A09}
.sh-tab span{margin-left:6px;font-weight:600;opacity:.6}
.sh-bar{position:absolute;display:flex;align-items:center;gap:12px}
.sh-count{font-weight:700;font-size:15px;letter-spacing:.08em;text-transform:uppercase;color:#CFC3A8;white-space:nowrap}
.sh-chips{display:flex;flex-wrap:wrap;gap:6px}
.sh-chip{display:inline-flex;align-items:center;gap:6px;height:32px;padding:0 10px;border:0;background-color:rgba(230,215,184,.1);color:#E6D7B8;font:600 14px/1 'Barlow Condensed',sans-serif;letter-spacing:.03em;cursor:pointer;transition:background-color .15s}
.sh-chip:hover{background-color:rgba(230,215,184,.2)}
.sh-clear{border:0;padding:4px 2px;background:transparent;color:#E6D7B8;font:600 14px/1 'Barlow Condensed',sans-serif;text-decoration:underline;text-underline-offset:4px;text-decoration-color:#E3A51C;cursor:pointer}
.sh-sortwrap{position:relative;margin-left:auto}
.sh-sortwrap label{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.sh-sort{appearance:none;-webkit-appearance:none;height:44px;padding:0 40px 0 14px;border:1.5px solid rgba(230,215,184,.3);border-radius:0;background-color:#0B0A09;color:#E6D7B8;font:700 15px/1 'Barlow Condensed',sans-serif;letter-spacing:.06em;text-transform:uppercase;cursor:pointer}
.sh-sort:hover{border-color:#E6D7B8}
.sh-sortwrap svg{position:absolute;right:14px;top:50%;margin-top:-6px;pointer-events:none;color:#E6D7B8}
.sh-side{position:absolute;display:flex;flex-direction:column;gap:28px}
.sh-group h3{margin:0 0 12px;font-weight:700;font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:#8F8676}
.sh-check{display:flex;align-items:center;gap:12px;padding:6px 0;font-weight:600;font-size:17px;color:#E6D7B8;cursor:pointer}
.sh-check input{appearance:none;-webkit-appearance:none;flex:none;width:20px;height:20px;margin:0;border:1.5px solid rgba(230,215,184,.45);background-color:transparent;cursor:pointer;transition:background-color .12s,border-color .12s}
.sh-check input:checked{background-color:#E3A51C;border-color:#E3A51C;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M5 12.5 10 17.5 19 7' fill='none' stroke='%230B0A09' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");background-size:16px;background-position:center;background-repeat:no-repeat}
.sh-check input:focus-visible{outline:2px solid #E3A51C;outline-offset:2px}
.sh-check em{margin-left:auto;font-style:normal;font-size:14px;color:#6F685D}
.sh-sizes{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}
.sh-size{height:40px;border:1.5px solid rgba(230,215,184,.28);background:transparent;color:#E6D7B8;font:700 15px/1 'Barlow Condensed',sans-serif;cursor:pointer;transition:background-color .15s,border-color .15s,color .15s}
.sh-size:hover{border-color:#E6D7B8}
.sh-size.on{background-color:#E6D7B8;border-color:#E6D7B8;color:#0B0A09}
.sh-swatches{display:flex;gap:12px}
.sh-sw{display:flex;flex-direction:column;align-items:center;gap:6px;padding:0;border:0;background:transparent;color:#CFC3A8;font:600 13px/1 'Barlow Condensed',sans-serif;cursor:pointer}
.sh-sw i{display:block;width:30px;height:30px;box-shadow:0 0 0 1px rgba(230,215,184,.35);transition:box-shadow .15s}
.sh-sw.on i{box-shadow:0 0 0 2px #0B0A09,0 0 0 4px #E3A51C}
.sh-sw.on{color:#E6D7B8}
.sh-tab:focus-visible,.sh-chip:focus-visible,.sh-clear:focus-visible,.sh-sort:focus-visible,.sh-size:focus-visible,.sh-sw:focus-visible,.sh-fbtn:focus-visible,.sh-x:focus-visible,.sh-apply:focus-visible{outline:2px solid #E3A51C;outline-offset:3px}
.sh-grid{position:absolute;display:grid;align-content:start}
.sh-grid .pc2{width:auto}
.sh-grid.swap{animation:shswap .45s var(--fc-ease-out)}
.sh-grid.swap2{animation:shswap2 .45s var(--fc-ease-out)}
@keyframes shswap{from{transform:translateY(10px)}to{transform:none}}
@keyframes shswap2{from{transform:translateY(10px)}to{transform:none}}
.sh-empty{grid-column:1 / -1;padding:80px 0;text-align:center}
.sh-empty p{margin:0;font-family:'Anton',sans-serif;font-size:34px;text-transform:uppercase;color:#E6D7B8}
.sh-empty button{margin-top:18px;height:52px;padding:0 28px;border:0;background-color:#E6D7B8;color:#0B0A09;font:800 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.08em;text-transform:uppercase;cursor:pointer}
.sh-empty button:hover{background-color:#E3A51C}
.shop.m .pc2-plus,.shop.m .pc2-qa{display:none}
.sh-fbtn{display:inline-flex;align-items:center;gap:8px;height:44px;padding:0 16px;border:1.5px solid rgba(230,215,184,.3);background:transparent;color:#E6D7B8;font:700 15px/1 'Barlow Condensed',sans-serif;letter-spacing:.06em;text-transform:uppercase;cursor:pointer}
.sh-fbtn b{display:inline-flex;align-items:center;justify-content:center;min-width:20px;height:20px;padding:0 5px;box-sizing:border-box;background-color:#E3A51C;color:#0B0A09;font-size:13px}
.sh-sheet{position:absolute;left:0;right:0;top:0;height:844px;z-index:40;visibility:hidden;pointer-events:none;transition:visibility 0s .5s}
.sh-sheet.open{visibility:visible;pointer-events:auto;transition:visibility 0s}
.sh-scrim{position:absolute;inset:0;background-color:rgba(11,10,9,.65);opacity:0;transition:opacity .4s}
.sh-sheet.open .sh-scrim{opacity:1}
.sh-panel{position:absolute;left:0;right:0;bottom:0;max-height:86%;display:flex;flex-direction:column;box-sizing:border-box;padding:20px 20px 16px;background-color:#141210;box-shadow:0 -20px 40px rgba(0,0,0,.5);transform:translateY(104%);transition:transform .5s var(--fc-ease-out);outline:none}
.sh-sheet.open .sh-panel{transform:none}
.sh-panel .sh-side{position:static;overflow-y:auto;padding:4px 2px 12px}
.sh-phead{display:flex;align-items:center;justify-content:space-between;margin-bottom:14px}
.sh-phead h2{margin:0;font-family:'Anton',sans-serif;font-weight:400;font-size:28px;text-transform:uppercase;color:#E6D7B8}
.sh-x{width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border:0;border-radius:50%;padding:0;background:transparent;color:#E6D7B8;cursor:pointer}
.sh-apply{flex:none;height:54px;margin-top:10px;border:0;background-color:#E6D7B8;color:#0B0A09;font:800 17px/1 'Barlow Condensed',sans-serif;letter-spacing:.08em;text-transform:uppercase;cursor:pointer}
.sh-apply:hover{background-color:#E3A51C}
@media (prefers-reduced-motion:reduce){.shop *{animation:none!important;transition:none!important}}'''

HEART, PLUS, CHECK = rail2.HEART, rail2.PLUS, rail2.CHECK
CHEV = '<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" stroke-width="2.2"></path></svg>'
XS = '<svg width="12" height="12" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"></path></svg>'
X = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"></path></svg>'
FILT = '<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M7 12h10M10 18h4" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"></path></svg>'

FILTERS = '''<div class="sh-side" style="{{sideStyle}}">
<div class="sh-group"><h3>Category</h3>
<sc-for list="{{cats}}" as="c" hint-placeholder-count="6"><label class="sh-check"><input type="checkbox" checked="{{c.on}}" onChange="{{c.toggle}}">{{c.label}}<em>{{c.n}}</em></label></sc-for>
</div>
<div class="sh-group"><h3>Size</h3><div class="sh-sizes">
<sc-for list="{{fsizes}}" as="z" hint-placeholder-count="8"><button class="sh-size {{z.cls}}" type="button" aria-pressed="{{z.on}}" onClick="{{z.toggle}}">{{z.label}}</button></sc-for>
</div></div>
<div class="sh-group"><h3>Colour</h3><div class="sh-swatches">
<sc-for list="{{colours}}" as="k" hint-placeholder-count="3"><button class="sh-sw {{k.cls}}" type="button" aria-pressed="{{k.on}}" onClick="{{k.toggle}}"><i style="background-color: {{k.hex}}"></i>{{k.label}}</button></sc-for>
</div></div>
<div class="sh-group"><h3>Offers</h3><label class="sh-check"><input type="checkbox" checked="{{saleOn}}" onChange="{{toggleSale}}">On sale<em>{{saleN}}</em></label></div>
</div>'''

CARD = '''<sc-for list="{{items}}" as="it" hint-placeholder-count="9">
<article class="pc2 fc-rv {{it.cls}}">
<div class="pc2-img" style="height: {{imgH}}" onPointerMove="{{zoom}}" onPointerLeave="{{unzoom}}">
<img src="{{it.img}}" alt="{{it.alt}}" draggable="false">
<a class="pc2-link" href="{{it.href}}" aria-label="{{it.name}}"></a>
<span class="pc2-ph" aria-hidden="true">Photo placeholder</span>
<sc-if value="{{it.hasBadge}}" hint-placeholder-val="{{ false }}"><span class="pc2-badge {{it.badgeKind}}">{{it.badge}}</span></sc-if>
<button class="pc2-wish {{it.wishCls}}" type="button" aria-pressed="{{it.wished}}" aria-label="{{it.wishLabel}}" onClick="{{it.toggleWish}}">''' + HEART + '''</button>
<div class="pc2-qa">
<sc-if value="{{it.notAdded}}" hint-placeholder-val="{{ true }}">
<p><span>Quick add</span><span>Select size</span></p>
<div class="pc2-sizes"><sc-for list="{{it.sizes}}" as="s" hint-placeholder-count="6"><button class="pc2-size" type="button" disabled="{{s.out}}" aria-label="{{s.label}}" onClick="{{s.pick}}">{{s.size}}</button></sc-for></div>
</sc-if>
<sc-if value="{{it.isAdded}}" hint-placeholder-val="{{ false }}"><div class="pc2-done">''' + CHECK + '''Added to bag<b>Size {{it.addedSize}}</b></div><span class="pc2-timer"></span></sc-if>
</div>
</div>
<div class="pc2-info">
<a class="pc2-name" href="{{it.href}}" style="font-size: {{nameSize}}">{{it.name}}</a><sc-if value="{{it.hasRate}}" hint-placeholder-val="{{ true }}"><span class="pc2-rate"><b>&#9733;</b>{{it.rate}}</span></sc-if>
<p class="pc2-meta">{{it.meta}}</p>
<p class="pc2-price" style="font-size: {{priceSize}}"><sc-if value="{{it.sale}}" hint-placeholder-val="{{ false }}"><span class="sale">{{it.price}}</span><s>{{it.was}}</s></sc-if><sc-if value="{{it.full}}" hint-placeholder-val="{{ true }}"><span>{{it.price}}</span></sc-if></p>
</div>
</article>
</sc-for>
<sc-if value="{{empty}}" hint-placeholder-val="{{ false }}"><div class="sh-empty"><p>Nothing matches that.</p><button type="button" onClick="{{clearAll}}">Clear filters</button></div></sc-if>'''

TEMPLATE = '''<x-dc>
<helmet>
''' + rail2.FONTS + '''
<style>
body{margin:0;background:#0B0A09}
''' + rail2.CSS + '\n' + MOTION_CSS + '\n' + CSS + '''
</style>
</helmet>
<section class="pr shop rv {{mCls}}" aria-labelledby="sh-h" style="width: {{w}}; height: {{h}}">
<ol class="sh-crumb" style="left: {{pad}}; top: {{crumbTop}}"><li><a href="{{homeHref}}">Home</a></li><li aria-current="page">Shop</li></ol>
<h1 id="sh-h" class="sh-title worn" style="left: {{pad}}; top: {{titleTop}}; font-size: {{titleSize}}">{{title}}</h1>
<p class="sh-intro" style="left: {{pad}}; top: {{introTop}}; right: {{pad}}">{{intro}}</p>
<div class="sh-tabs" role="tablist" aria-label="Collections" style="left: {{pad}}; right: {{pad}}; top: {{tabsTop}}">
<sc-for list="{{tabs}}" as="t" hint-placeholder-count="5"><button class="sh-tab {{t.cls}}" type="button" role="tab" aria-selected="{{t.on}}" onClick="{{t.pick}}">{{t.label}}<span>{{t.n}}</span></button></sc-for>
</div>
<div class="pr-toast {{toastCls}}" role="status" aria-live="polite" style="{{toastPos}}">{{toastLead}} <em>{{toastName}}</em> <span>{{toastTail}}</span></div>
<sc-if value="{{desktop}}" hint-placeholder-val="{{ true }}">
<div class="sh-bar" style="left: {{gridX}}; right: {{pad}}; top: {{barTop}}">
<span class="sh-count" aria-live="polite">{{countLabel}}</span>
<div class="sh-chips"><sc-for list="{{chips}}" as="c" hint-placeholder-count="0"><button class="sh-chip" type="button" aria-label="{{c.aria}}" onClick="{{c.remove}}">{{c.label}}''' + XS + '''</button></sc-for></div>
<sc-if value="{{hasChips}}" hint-placeholder-val="{{ false }}"><button class="sh-clear" type="button" onClick="{{clearAll}}">Clear all</button></sc-if>
<div class="sh-sortwrap"><label for="sh-sort">Sort by</label><select id="sh-sort" class="sh-sort" value="{{sort}}" onChange="{{onSort}}"><option value="featured">Sort: Featured</option><option value="new">Sort: Newest</option><option value="low">Price: low to high</option><option value="high">Price: high to low</option></select>''' + CHEV + '''</div>
</div>
''' + FILTERS + '''
</sc-if>
<sc-if value="{{mobile}}" hint-placeholder-val="{{ false }}">
<div class="sh-bar" style="left: {{pad}}; right: {{pad}}; top: {{barTop}}">
<button class="sh-fbtn" type="button" aria-haspopup="dialog" ref="{{fbtnRef}}" onClick="{{openSheet}}">''' + FILT + '''Filter<sc-if value="{{hasChips}}" hint-placeholder-val="{{ false }}"><b>{{chipCount}}</b></sc-if></button>
<div class="sh-sortwrap"><label for="sh-sort-m">Sort by</label><select id="sh-sort-m" class="sh-sort" value="{{sort}}" onChange="{{onSort}}"><option value="featured">Featured</option><option value="new">Newest</option><option value="low">Price: low</option><option value="high">Price: high</option></select>''' + CHEV + '''</div>
</div>
<p class="sh-count" style="position: absolute; left: {{pad}}; top: {{countTop}}; margin: 0">{{countLabel}}</p>
<div class="sh-sheet {{sheetCls}}">
<div class="sh-scrim" aria-hidden="true" onClick="{{closeSheet}}"></div>
<div class="sh-panel" role="dialog" aria-modal="true" aria-labelledby="sh-fh" aria-hidden="{{sheetHidden}}" tabIndex="-1" ref="{{sheetRef}}" onKeyDown="{{sheetKey}}">
<div class="sh-phead"><h2 id="sh-fh">Filter</h2><button class="sh-x" type="button" aria-label="Close filters" onClick="{{closeSheet}}">''' + X + '''</button></div>
''' + FILTERS + '''
<button class="sh-apply" type="button" onClick="{{closeSheet}}">{{applyLabel}}</button>
</div>
</div>
</sc-if>
<div class="sh-grid {{gridCls}}" style="left: {{gridX}}; right: {{pad}}; top: {{gridTop}}; grid-template-columns: {{cols}}; column-gap: {{gapX}}; row-gap: {{gapY}}">
''' + CARD + '''
</div>
</section>
</x-dc>'''

JS = r'''class Component extends DCLogic {
  data() { return __DATA__; }
  isMobile() { return (this.props.layout ?? 'desktop') === 'mobile'; }
  st(k, d) { const s = this.state; return s && s[k] !== undefined ? s[k] : d; }
  componentDidMount() { this._alive = true; this._timers = new Set(); }
  componentWillUnmount() { this._alive = false; this._timers.forEach((t) => clearTimeout(t)); this._timers.clear(); }
  componentDidUpdate(pp, ps) {
    const s = this.state || {}, p = ps || {};
    if (s.sheet && !p.sheet && this._sheet) this._sheet.focus();
    if (!s.sheet && p.sheet && this._fbtn) this._fbtn.focus();
  }
  later(fn, ms) { const id = setTimeout(() => { this._timers.delete(id); if (this._alive) fn(); }, ms); this._timers.add(id); return id; }
  drop(id) { if (id) { clearTimeout(id); this._timers.delete(id); } }
  // every filter change goes through here: one state write, and the grid replays its settle animation
  setF(patch) { this.setState(Object.assign({ swap: this.st('swap', 0) + 1 }, patch)); }
  toggleIn(key, v) { const a = this.st(key, []).slice(); const i = a.indexOf(v); if (i >= 0) a.splice(i, 1); else a.push(v); const o = {}; o[key] = a; this.setF(o); }
  toast(lead, name, tail) {
    this.drop(this._toastT);
    this.setState({ toastOn: true, toastLead: lead, toastName: name, toastTail: tail });
    this._toastT = this.later(() => this.setState({ toastOn: false }), 2600);
  }
  toggleWish(p) {
    if (typeof this.props.onWish === 'function') {
      const on = !(this.props.wished || {})[p.id]; this.props.onWish(p.id, on); if (on) this.toast('Saved', p.name, 'to wishlist'); return;
    }
    const w = Object.assign({}, this.st('wish', {})); w[p.id] = !w[p.id]; this.setState({ wish: w }); if (w[p.id]) this.toast('Saved', p.name, 'to wishlist');
  }
  pick(p, size) {
    const added = Object.assign({}, this.st('added', {})); added[p.id] = size;
    this.setState({ added }); this.toast('Added', p.name, 'size ' + size);
    if (typeof this.props.onAdd === 'function') this.props.onAdd({ id: p.id, name: p.name, meta: p.meta, size, img: p.img, price: p.num });
    this._addT = this._addT || {}; this.drop(this._addT[p.id]);
    this._addT[p.id] = this.later(() => { const a = Object.assign({}, this.st('added', {})); delete a[p.id]; this.setState({ added: a }); }, 1900);
  }
  handlers() {
    if (this._h) return this._h;
    this._h = {
      onSort: (e) => this.setF({ sort: e.target.value }),
      toggleSale: () => this.setF({ sale: !this.st('sale', false) }),
      clearAll: () => this.setF({ cats: [], sizes: [], colours: [], sale: false }),
      openSheet: () => this.setState({ sheet: true }),
      closeSheet: () => this.setState({ sheet: false }),
      sheetKey: (e) => { if (e.key === 'Escape') { e.preventDefault(); this.setState({ sheet: false }); } },
      sheetRef: (el) => { this._sheet = el; },
      fbtnRef: (el) => { if (el) this._fbtn = el; },
      zoom: (e) => {
        if (e.pointerType !== 'mouse') return;
        const box = e.currentTarget, img = box.querySelector('img'); if (!img) return;
        const r = box.getBoundingClientRect();
        img.style.transformOrigin = ((e.clientX - r.left) / r.width * 100).toFixed(1) + '% ' + ((e.clientY - r.top) / r.height * 100).toFixed(1) + '%';
      },
      unzoom: (e) => { const img = e.currentTarget.querySelector('img'); if (img) img.style.transformOrigin = ''; }
    };
    return this._h;
  }
  renderVals() {
    const m = this.isMobile(), h = this.handlers(), all = this.data();
    const col = this.st('col', 'all'), cats = this.st('cats', []), sizes = this.st('sizes', []), colours = this.st('colours', []);
    const sale = this.st('sale', false), sort = this.st('sort', 'featured');
    const inCol = (p, c) => c === 'all' || p.col === c || (c === 'street' && p.street) || (c === 'signature' && p.sig);
    const avail = (p, z) => p.sizes.indexOf(z) >= 0 && p.sold.indexOf(z) < 0;
    const base = all.filter((p) => inCol(p, col));
    const match = (p, skip) => (skip === 'cats' || !cats.length || cats.indexOf(p.cat) >= 0) &&
      (skip === 'sizes' || !sizes.length || sizes.some((z) => avail(p, z))) &&
      (skip === 'colours' || !colours.length || [].concat(p.colour).some((c) => colours.indexOf(c) >= 0)) &&
      (skip === 'sale' || !sale || !!p.was);
    let list = base.filter((p) => match(p));
    const order = all.map((p) => p.id);
    if (sort === 'low') list = list.slice().sort((a, b) => a.num - b.num);
    else if (sort === 'high') list = list.slice().sort((a, b) => b.num - a.num);
    else if (sort === 'new') list = list.slice().sort((a, b) => (b.isNew - a.isNew) || (order.indexOf(a.id) - order.indexOf(b.id)));
    const wish = typeof this.props.onWish === 'function' ? (this.props.wished || {}) : this.st('wish', {});
    const added = this.st('added', {});
    const TABS = [['all', 'All'], ['gym', 'Gym'], ['street', 'Street'], ['signature', 'Signature']];
    const TITLES = { all: 'Shop all', gym: 'Gym Collection', street: 'Street Collection', signature: 'Signature', ripset: 'The Rip Set' };
    const INTROS = { all: 'Everything we make, gym to street.', gym: 'Built to train in.', street: 'Built for everywhere else.', signature: 'Where it started: the Signature print, front and back.' };
    const CATS = ['Tees', 'Tanks'];
    const SIZES = ['XXS', 'XS', 'S', 'M', 'L', 'XL', 'XXL', '3XL'];
    const COLOURS = [['Black', '#141210'], ['Grey', '#6A6A68'], ['Coffee', '#7A5C47'], ['Apricot', '#E3CDB0'], ['Blue', '#3C6BB4'], ['Bone', '#E2D6BC'], ['Ash', '#B9B6B0']];
    const chips = [];
    cats.forEach((c) => chips.push({ label: c, aria: 'Remove filter ' + c, remove: () => this.toggleIn('cats', c) }));
    sizes.forEach((z) => chips.push({ label: 'Size ' + z, aria: 'Remove filter size ' + z, remove: () => this.toggleIn('sizes', z) }));
    colours.forEach((k) => chips.push({ label: k, aria: 'Remove filter ' + k, remove: () => this.toggleIn('colours', k) }));
    if (sale) chips.push({ label: 'On sale', aria: 'Remove filter on sale', remove: () => this.setF({ sale: false }) });
    const sw = this.st('swap', 0);
    return Object.assign({}, h, {
      desktop: !m, mobile: m, mCls: m ? 'm' : '',
      w: m ? '390px' : '1440px', h: m ? '__MH__px' : '__H__px', pad: m ? '12px' : '48px',
      crumbTop: m ? '14px' : '24px', titleTop: m ? '40px' : '58px', titleSize: m ? '40px' : '64px', introTop: m ? '86px' : '128px', tabsTop: m ? '118px' : '170px',
      barTop: m ? '174px' : '236px', countTop: m ? '230px' : '0', gridTop: m ? '262px' : '300px', gridX: m ? '12px' : '348px',
      cols: m ? 'repeat(2, minmax(0, 1fr))' : 'repeat(3, minmax(0, 1fr))', gapX: m ? '10px' : '16px', gapY: m ? '26px' : '40px',
      imgH: m ? '222px' : '421px', nameSize: m ? '15px' : '18px', priceSize: m ? '16px' : '19px',
      sideStyle: m ? '' : 'left: 48px; top: 300px; width: 260px',
      homeHref: m ? 'HomeMobile.dc.html' : 'Home.dc.html',
      title: TITLES[col], intro: INTROS[col],
      tabs: TABS.map(([id, label]) => ({ label, n: String(all.filter((p) => inCol(p, id)).length), on: col === id, cls: col === id ? 'on' : '', pick: () => this.setF({ col: id }) })),
      cats: CATS.filter((c) => base.some((p) => p.cat === c) || cats.indexOf(c) >= 0).map((c) => ({ label: c, on: cats.indexOf(c) >= 0, n: String(base.filter((p) => p.cat === c && match(p, 'cats')).length), toggle: () => this.toggleIn('cats', c) })),
      fsizes: SIZES.filter((z) => base.some((p) => p.sizes.indexOf(z) >= 0)).map((z) => ({ label: z, on: sizes.indexOf(z) >= 0, cls: sizes.indexOf(z) >= 0 ? 'on' : '', toggle: () => this.toggleIn('sizes', z) })),
      colours: COLOURS.filter(([k]) => base.some((p) => [].concat(p.colour).indexOf(k) >= 0)).map(([k, hex]) => ({ label: k, hex, on: colours.indexOf(k) >= 0, cls: colours.indexOf(k) >= 0 ? 'on' : '', toggle: () => this.toggleIn('colours', k) })),
      saleOn: sale, saleN: String(base.filter((p) => p.was && match(p, 'sale')).length),
      chips, hasChips: chips.length > 0, chipCount: String(chips.length),
      countLabel: list.length + (list.length === 1 ? ' product' : ' products'),
      applyLabel: 'Show ' + list.length + (list.length === 1 ? ' product' : ' products'),
      sort, sheetCls: this.st('sheet', false) ? 'open' : '', sheetHidden: !this.st('sheet', false),
      gridCls: sw ? (sw % 2 ? 'swap' : 'swap2') : '',
      empty: list.length === 0,
      toastCls: this.st('toastOn', false) ? 'show' : '', toastLead: this.st('toastLead', 'Added'), toastName: this.st('toastName', ''), toastTail: this.st('toastTail', ''),
      toastPos: m ? 'left: 12px; top: 210px' : 'right: 48px; top: 172px',
      items: list.map((p) => {
        const w = !!wish[p.id], a = added[p.id];
        return { id: p.id, name: p.name, meta: p.meta, rate: p.rate, price: p.price, was: p.was, img: p.img, alt: p.alt,
          href: p.page ? p.page + (m ? 'Mobile' : '') + '.dc.html' : '#',
          badge: p.badge, badgeKind: p.badgeKind, hasBadge: !!p.badge, hasRate: !!p.rate, sale: !!p.was, full: !p.was,
          cls: a ? 'added' : '', wished: w, wishCls: w ? 'on' : '', wishLabel: (w ? 'Remove ' : 'Save ') + p.name + (w ? ' from wishlist' : ' to wishlist'),
          isAdded: !!a, notAdded: !a, addedSize: a || '', toggleWish: () => this.toggleWish(p),
          sizes: p.sizes.map((s) => { const out = p.sold.indexOf(s) >= 0; return { size: s, out, label: 'Add ' + p.name + ', size ' + s + (out ? ', sold out' : ''), pick: () => this.pick(p, s) }; }) };
      })
    });
  }
}'''

def build():
    js = JS.replace('__DATA__', json.dumps(products(), ensure_ascii=False)).replace('__MH__', str(SHOP_MH)).replace('__H__', str(SHOP_H))
    props = '{"layout":{"editor":"enum","options":["desktop","mobile"],"default":"desktop"},"onAdd":{"editor":null},"onWish":{"editor":null},"wished":{"editor":null},"$preview":{"width":1440,"height":' + str(SHOP_H) + '}}'
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Shop — all products</title>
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
    open(P + 'ShopGrid.dc.html', 'w').write(html)

def import_block(layout, store=False):
    w, h = (1440, SHOP_H) if layout == 'desktop' else (390, SHOP_MH)
    hooks = ' on-add="{{storeAdd}}" on-wish="{{storeWish}}" wished="{{wishMap}}"' if store else ''
    return f'<dc-import name="ShopGrid" layout="{layout}"{hooks} hint-size="{w}px,{h}px"></dc-import>'

if __name__ == '__main__':
    build(); print('ok')
