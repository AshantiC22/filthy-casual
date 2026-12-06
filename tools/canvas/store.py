"""Page-level store for Home: bag, wishlist and newsletter state (load -> render -> mutate -> persist -> sync) + the bag drawer."""
import re
import numpy as np
PAPER = '/_blob/efc3fc7402b92a4ff5ca1d65d00517f6'

def torn_left(seed=5):
    r = np.random.default_rng(seed)
    left = [f'{r.uniform(0, 9):.1f}px {y:.1f}%' for y in np.linspace(100, 0, 40)]
    return 'polygon(100% 0,100% 100%,' + ','.join(left) + ')'

STORE_JS = r'''
  // ===== Page store (the site's data layer): load -> render -> mutate -> persist -> sync =====
  componentDidMount() {
    this.storeInit();
    const saved = this.storeRead();
    if (saved) this.setState({ bag: saved.bag || [], wish: saved.wish || {}, sub: saved.sub || '' });
    this._onStorage = (e) => {
      if (e.key !== 'fc.store.v1') return;
      const s = this.storeRead();
      if (s) this.setState({ bag: s.bag || [], wish: s.wish || {}, sub: s.sub || '' });
    };
    try { window.addEventListener('storage', this._onStorage); } catch (err) {}
  }
  componentDidUpdate(prevProps, prevState) {
    const s = this.state || {}, p = prevState || {};
    if (s.bag !== p.bag || s.wish !== p.wish || s.sub !== p.sub) {
      clearTimeout(this._saveT);
      this._saveT = setTimeout(() => this.storeWrite(), 250);
    }
    if (s.bagOpen && !p.bagOpen && this._bagPanel) this._bagPanel.focus();
    if (!s.bagOpen && p.bagOpen && this._mouthEl) this._mouthEl.focus();
  }
  storeStop() {
    clearTimeout(this._saveT);
    try { window.removeEventListener('storage', this._onStorage); } catch (err) {}
  }
  storeRead() {
    try { const raw = window.localStorage.getItem('fc.store.v1'); const d = raw ? JSON.parse(raw) : null; return d && d.v === 1 ? d : null; } catch (err) { return null; }
  }
  storeWrite() {
    try {
      const s = this.state || {};
      window.localStorage.setItem('fc.store.v1', JSON.stringify({ v: 1, bag: s.bag || [], wish: s.wish || {}, sub: s.sub || '' }));
    } catch (err) {}
  }
  sget(k, d) { const s = this.state; return s && s[k] !== undefined ? s[k] : d; }
  storeInit() {
    if (this._sh) return this._sh;
    this._money = (n) => '$' + n.toFixed(2).replace(/\.00$/, '');
    this._sh = {
      storeAdd: (item) => {
        const bag = this.sget('bag', []).slice();
        const i = bag.findIndex((b) => b.id === item.id && b.size === item.size);
        if (i >= 0) bag[i] = Object.assign({}, bag[i], { qty: bag[i].qty + 1 });
        else bag.push(Object.assign({ qty: 1 }, item));
        this.setState({ bag, chomp: this.sget('chomp', 0) + 1 });
      },
      storeWish: (id, on) => {
        const wish = Object.assign({}, this.sget('wish', {}));
        if (on) wish[id] = true; else delete wish[id];
        this.setState({ wish });
      },
      storeSub: (email) => { this.setState({ sub: email }); try { const b = window.FC_COMMERCE; if (b && b.subscribe) b.subscribe(email); } catch (err) {} },
      openBag: (e) => { if (e) e.preventDefault(); this.setState({ bagOpen: true }); },
      closeBag: (e) => { if (e && e.preventDefault) e.preventDefault(); this.setState({ bagOpen: false }); },
      bagKey: (e) => { if (e.key === 'Escape') { e.preventDefault(); this.setState({ bagOpen: false }); } },
      bagPanelRef: (el) => { this._bagPanel = el; },
      mouthRef: (el) => { if (el) this._mouthEl = el; }
    };
    return this._sh;
  }
  bagSet(i, qty) {
    const bag = this.sget('bag', []).slice();
    if (qty <= 0) bag.splice(i, 1); else bag[i] = Object.assign({}, bag[i], { qty });
    this.setState({ bag });
  }
  storeVals() {
    const h = this.storeInit(), bag = this.sget('bag', []), FREE = 100, open = this.sget('bagOpen', false);
    const count = bag.reduce((n, b) => n + b.qty, 0);
    const sub = bag.reduce((n, b) => n + b.qty * b.price, 0);
    const left = Math.max(0, FREE - sub), ck = this.sget('chomp', 0);
    const items = bag.map((b, i) => ({
      name: b.name, img: b.img, qty: String(b.qty), line: this._money(b.qty * b.price),
      meta: (b.meta ? b.meta.split(' · ').pop() + ' · ' : '') + 'Size ' + b.size,
      inc: () => this.bagSet(i, b.qty + 1), dec: () => this.bagSet(i, b.qty - 1), remove: () => this.bagSet(i, 0),
      decLabel: 'One less ' + b.name, incLabel: 'One more ' + b.name, rmLabel: 'Remove ' + b.name + ' from bag'
    }));
    return Object.assign({}, h, {
      bagCount: String(count), bagLabel: 'Bag, ' + count + (count === 1 ? ' item' : ' items'),
      chompCls: ck ? (ck % 2 ? 'chA' : 'chB') : '',
      bagOpenCls: open ? 'open' : '', bagHidden: !open,
      bagItems: items, bagHas: items.length > 0, bagEmpty: items.length === 0,
      subtotal: this._money(sub), shipPct: Math.min(100, sub / FREE * 100).toFixed(1) + '%',
      shipMsg: left > 0 ? this._money(left) + ' away from free shipping' : 'Free shipping unlocked',
      wishMap: this.sget('wish', {}), subscribed: this.sget('sub', '')
    });
  }
'''

X = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"></path></svg>'

def bag_html(mobile):
    h = 844 if mobile else 900
    href = 'CheckoutMobile.dc.html' if mobile else 'Checkout.dc.html'
    w = '100%' if mobile else '440px'
    return f'''
<div class="bag {{{{bagOpenCls}}}}" style="height: {h}px">
<div class="bag-scrim" aria-hidden="true" onClick="{{{{closeBag}}}}"></div>
<aside class="bag-panel" role="dialog" aria-modal="true" aria-labelledby="bag-h" aria-hidden="{{{{bagHidden}}}}" tabIndex="-1" ref="{{{{bagPanelRef}}}}" onKeyDown="{{{{bagKey}}}}" style="width: {w}; clip-path: {torn_left() if not mobile else 'none'}">
<div class="bag-head"><h2 id="bag-h">Your bag <span>({{{{bagCount}}}})</span></h2><button class="bag-x" type="button" aria-label="Close bag" onClick="{{{{closeBag}}}}">{X}</button></div>
<div class="bag-ship"><p>{{{{shipMsg}}}}</p><span class="bag-track"><span style="width: {{{{shipPct}}}}"></span></span></div>
<sc-if value="{{{{bagEmpty}}}}" hint-placeholder-val="{{{{ true }}}}">
<div class="bag-empty"><p class="bag-empty-h">Your bag is empty.</p><a class="bag-cta" href="#" onClick="{{{{closeBag}}}}">Keep shopping</a></div>
</sc-if>
<sc-if value="{{{{bagHas}}}}" hint-placeholder-val="{{{{ false }}}}">
<ul class="bag-list">
<sc-for list="{{{{bagItems}}}}" as="b" hint-placeholder-count="2">
<li class="bag-item"><img src="{{{{b.img}}}}" alt=""><div class="bag-info"><p class="bag-name">{{{{b.name}}}}</p><p class="bag-meta">{{{{b.meta}}}}</p><div class="bag-row"><div class="bag-qty"><button type="button" aria-label="{{{{b.decLabel}}}}" onClick="{{{{b.dec}}}}">&#8722;</button><span>{{{{b.qty}}}}</span><button type="button" aria-label="{{{{b.incLabel}}}}" onClick="{{{{b.inc}}}}">+</button></div><button class="bag-rm" type="button" aria-label="{{{{b.rmLabel}}}}" onClick="{{{{b.remove}}}}">Remove</button><span class="bag-line">{{{{b.line}}}}</span></div></div></li>
</sc-for>
</ul>
<div class="bag-foot"><p class="bag-sub"><span>Subtotal</span><b>{{{{subtotal}}}}</b></p><p class="bag-note">Shipping and taxes at checkout</p><a class="bag-checkout" href="{href}">Checkout</a><span class="bag-flag">&#9888; Placeholder — $100 free-shipping threshold</span></div>
</sc-if>
</aside>
</div>
'''

CSS = '''.mouth.chA .m-jaw{animation:mchompA .55s cubic-bezier(.3,1.4,.5,1)}
.mouth.chB .m-jaw{animation:mchompB .55s cubic-bezier(.3,1.4,.5,1)}
.mouth.chA .m-ring,.mouth.chB .m-ring{animation:mswing .35s ease-in-out 2 alternate}
@keyframes mchompA{0%{transform:translateY(0)}25%{transform:translateY(8px)}45%{transform:translateY(0)}65%{transform:translateY(5px)}100%{transform:translateY(0)}}
@keyframes mchompB{0%{transform:translateY(0)}25%{transform:translateY(8px)}45%{transform:translateY(0)}65%{transform:translateY(5px)}100%{transform:translateY(0)}}
.bag{position:absolute;left:0;right:0;top:0;z-index:80;pointer-events:none;visibility:hidden;transition:visibility 0s .55s}
.bag.open{pointer-events:auto;visibility:visible;transition:visibility 0s}
.bag-scrim{position:absolute;inset:0;background-color:rgba(11,10,9,.62);opacity:0;transition:opacity .45s ease}
.bag.open .bag-scrim{opacity:1}
.bag-panel{position:absolute;top:0;right:0;bottom:0;display:flex;flex-direction:column;box-sizing:border-box;padding:26px 26px 22px 34px;background-color:#E6D7B8;background-image:url(''' + PAPER + ''');box-shadow:inset 0 0 90px rgba(96,62,22,.3);color:#0B0A09;font-family:'Barlow Condensed',sans-serif;transform:translateX(104%);transition:transform .55s cubic-bezier(.2,.9,.25,1);outline:none}
.bag.open .bag-panel{transform:none}
.bag-head{display:flex;align-items:center;justify-content:space-between}
.bag-head h2{margin:0;font-family:'Anton',sans-serif;font-weight:400;font-size:30px;line-height:1;text-transform:uppercase;letter-spacing:.01em}
.bag-head h2 span{font-family:'Barlow Condensed',sans-serif;font-weight:700;font-size:20px;color:#6B6052;vertical-align:4px}
.bag-x{width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border:0;border-radius:50%;padding:0;background:transparent;color:#0B0A09;cursor:pointer;transition:background-color .2s,transform .3s cubic-bezier(.3,1.6,.5,1)}
.bag-x:hover{background-color:rgba(11,10,9,.08);transform:rotate(90deg)}
.bag-x:focus-visible,.bag-qty button:focus-visible,.bag-rm:focus-visible,.bag-checkout:focus-visible,.bag-cta:focus-visible{outline:2px solid #9E1F19;outline-offset:2px}
.bag-ship{margin-top:18px;padding:12px 14px;background-color:rgba(11,10,9,.06)}
.bag-ship p{margin:0 0 8px;font:700 14px/1.2 'Barlow Condensed',sans-serif;letter-spacing:.06em;text-transform:uppercase}
.bag-track{display:block;height:4px;background-color:rgba(11,10,9,.14);overflow:hidden}
.bag-track span{display:block;height:100%;background-color:#E3A51C;transition:width .7s cubic-bezier(.2,.9,.25,1)}
.bag-empty{margin:auto 0;text-align:center;padding-bottom:80px}
.bag-empty p{margin:6px 0 0;font:600 16px/1.4 'Barlow Condensed',sans-serif;color:#4E453B}
.bag-empty .bag-empty-h{font:400 34px/1 'Anton',sans-serif;text-transform:uppercase;color:#0B0A09}
.bag-cta,.bag-checkout{display:flex;align-items:center;justify-content:center;height:54px;margin-top:22px;background-color:#0B0A09;color:#E6D7B8;font:800 17px/1 'Barlow Condensed',sans-serif;letter-spacing:.08em;text-transform:uppercase;text-decoration:none;transition:background-color .15s,color .15s,transform .12s}
.bag-cta:hover,.bag-checkout:hover{background-color:#E3A51C;color:#0B0A09}
.bag-cta:active,.bag-checkout:active{transform:translate(2px,2px)}
.bag-list{list-style:none;margin:18px -8px 0 0;padding:0 8px 0 0;flex:1;overflow-y:auto;overscroll-behavior:contain}
.bag-item{display:flex;gap:14px;padding:14px 0;border-bottom:1.5px dashed rgba(11,10,9,.28);animation:bagin .45s cubic-bezier(.2,.9,.25,1) both}
@keyframes bagin{from{opacity:0;transform:translateX(18px)}to{opacity:1;transform:none}}
.bag-item img{flex:none;width:76px;height:96px;object-fit:cover;background-color:#D9CFBF}
.bag-info{flex:1;min-width:0;display:flex;flex-direction:column}
.bag-name{margin:0;font-weight:700;font-size:18px;line-height:1.1;text-transform:uppercase;letter-spacing:.02em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bag-meta{margin:5px 0 0;font:600 15px/1.2 'Barlow Condensed',sans-serif;color:#5E554A}
.bag-row{display:flex;align-items:center;gap:14px;margin-top:auto}
.bag-qty{display:inline-flex;align-items:center;border:1.5px solid #0B0A09}
.bag-qty button{width:32px;height:32px;border:0;padding:0;background:transparent;color:#0B0A09;font:700 18px/1 'Barlow Condensed',sans-serif;cursor:pointer;transition:background-color .12s}
.bag-qty button:hover{background-color:#E3A51C}
.bag-qty span{min-width:22px;text-align:center;font:700 16px/1 'Barlow Condensed',sans-serif}
.bag-rm{border:0;padding:4px 0;background:transparent;color:#4E453B;font:600 14px/1 'Barlow Condensed',sans-serif;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.bag-rm:hover{color:#9E1F19}
.bag-line{margin-left:auto;font-weight:800;font-size:18px}
.bag-foot{padding-top:16px;border-top:2px solid #0B0A09}
.bag-sub{display:flex;justify-content:space-between;align-items:baseline;margin:0;font-weight:800;font-size:20px;text-transform:uppercase;letter-spacing:.03em}
.bag-note{margin:4px 0 0;font:600 14px/1.2 'Barlow Condensed',sans-serif;color:#5E554A}
.bag-checkout{margin-top:14px}
.bag-flag{display:inline-block;margin-top:12px;border:1px dashed #C42E25;color:#C42E25;font:700 9.5px/1 'Courier Prime',monospace;letter-spacing:.1em;text-transform:uppercase;padding:5px 7px 4px}
@media (prefers-reduced-motion:reduce){.bag *,.bag{transition:none!important;animation:none!important}}'''

def apply(s, mobile):
    """patch a built Home page: store logic in the navbar's component, live bag count on the mouth, the bag drawer."""
    # 1) logic: store methods + lifecycle; unmount cleanup; store values merged into what the template sees
    s = s.replace('  componentWillUnmount() {', STORE_JS + '  componentWillUnmount() {\n    this.storeStop();', 1)
    if mobile:
        old = 'return { e0: eye(0), e1: eye(1), move: this._move, leave: this._leave };'
        new = 'return Object.assign(this.storeVals(), { e0: eye(0), e1: eye(1), move: this._move, leave: this._leave });'
    else:
        old = 'return { groups: groups, move: this._move, leave: this._leave };'
        new = 'const sv = this.storeVals();\n    return Object.assign(sv, { groups: groups.map((g) => Object.assign({}, g, sv)), move: this._move, leave: this._leave });'
    assert old in s, 'return statement not found'
    s = s.replace(old, new)
    # 2) the mouth: live count, label, chomp on add, opens the bag
    p = '' if mobile else 'g.'
    m = re.search(r'<a class="ic mouth" href="#" aria-label="Cart, 1 item" style="width: (\d+)px">', s)
    assert m, 'mouth tag not found'
    s = s.replace(m.group(0), f'<a class="ic mouth {{{{{p}chompCls}}}}" href="#" aria-label="{{{{{p}bagLabel}}}}" aria-haspopup="dialog" ref="{{{{{p}mouthRef}}}}" onClick="{{{{{p}openBag}}}}" style="width: {m.group(1)}px">')
    a = s.index('class="ic mouth'); b = s.index('</a>', a)
    seg = s[a:b]
    seg2 = re.sub(r'fill="#0B0A09">1</text>', f'fill="#0B0A09">{{{{{p}bagCount}}}}</text>', seg)
    assert seg2 != seg, 'count text not found'
    s = s[:a] + seg2 + s[b:]
    # 3) styles + drawer markup at the end of the page root
    s = s.replace('</style>', CSS + '\n</style>', 1)
    k = s.rindex('</div>\n</x-dc>')
    s = s[:k] + bag_html(mobile) + s[k:]
    return s
