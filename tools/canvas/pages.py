"""Small pages: About, SizeGuide, Help (FAQ / shipping / returns), Contact, TrackOrder, NotFound (404).
Each is one stateful component (prop: layout) imported into a full page with the Watchers navbar + SiteFooter.
"""
import os
import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checkout as co
from checkout import TICK, CHEV_D, XS, LOCK, page, PAPER, LOGO
P = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'canvas'), '')
B = '/_blob/'
WALL = B + '7e97e77ddad74a4be3618df3bd626b5c'
MODEL_BACK = B + '2c28d6f08b0c99090d77773ff69db277'
FONTS = co.FONTS

# component heights (measured in the preview, then fixed here): desktop, mobile
H = {'About': (2740, 4070), 'SizeGuide': (1320, 1770), 'Help': (2300, 2740), 'Contact': (1040, 1680), 'TrackOrder': (1380, 1930), 'NotFound': (760, 760)}

SEARCH = '<svg class="ic" width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.4"></circle><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2.6"></path></svg>'
ARR = ' &#8594;'

HREFS_JS = '''  hrefs(m) {
    const x = m ? 'Mobile' : '', p = (n) => n + x + '.dc.html';
    return { homeHref: p('Home'), shopHref: p('ShopPage'), productHref: p('ProductPage'), helpHref: p('HelpPage'), contactHref: p('ContactPage'),
      trackHref: p('TrackOrderPage'), sizeHref: p('SizeGuidePage'), aboutHref: p('AboutPage'), cutoffHref: p('ProductPageCutoff') };
  }
  isMobile() { return (this.props.layout ?? 'desktop') === 'mobile'; }
  st(k, d) { const s = this.state; return s && s[k] !== undefined ? s[k] : d; }
  later(fn, ms) { this._timers = this._timers || new Set(); const id = setTimeout(() => { this._timers.delete(id); if (this._alive !== false) fn(); }, ms); this._timers.add(id); return id; }
  clearTimers() { this._alive = false; if (this._timers) { this._timers.forEach((t) => clearTimeout(t)); this._timers.clear(); } }
  read(key) { try { const r = window.localStorage.getItem(key); return r ? JSON.parse(r) : null; } catch (err) { return null; } }
  write(key, v) { try { window.localStorage.setItem(key, JSON.stringify(v)); } catch (err) {} }
  base(name) { const m = this.isMobile(), hh = __HEIGHTS__[name]; return Object.assign({ lay: m ? 'm' : 'd', sx: m ? 'm' : 'd', w: (m ? 390 : 1440) + 'px', h: hh[m ? 1 : 0] + 'px' }, this.hrefs(m)); }
'''

BASE_CSS = '''.sp{--sp-out:cubic-bezier(.2,.9,.25,1);--sp-spring:cubic-bezier(.3,1.5,.5,1);position:relative;overflow:hidden;background-color:#0B0A09;color:#E6D7B8;font-family:'Barlow Condensed',sans-serif}
.sp *,.sp *::before,.sp *::after{box-sizing:border-box}
.sp a{color:inherit}
.sp-in{position:relative}
.sp-wrap{padding:84px 120px 120px}
.m .sp-wrap{padding:40px 20px 72px}
.sp-kick{display:inline-block;font:700 11px/1 'Courier Prime',monospace;letter-spacing:.14em;text-transform:uppercase;color:#0B0A09;background-color:#E3A51C;padding:6px 8px 5px}
.sp-h1{margin:0;font:400 104px/.9 Anton,Impact,sans-serif;text-transform:uppercase;letter-spacing:.005em}
.m .sp-h1{font-size:58px}
.sp-kick+.sp-h1{margin-top:18px}
.sp-lead{margin:22px 0 0;max-width:620px;font-weight:600;font-size:23px;line-height:1.3;color:#CFC3A8}
.m .sp-lead{font-size:19px}
.sp-h2{margin:0;font:400 54px/.95 Anton,Impact,sans-serif;text-transform:uppercase}
.m .sp-h2{font-size:38px}
.sp-flag{display:inline-block;margin:18px 0 0;max-width:640px;border:1px dashed #C42E25;color:#E0574D;font:700 10.5px/1.5 'Courier Prime',monospace;letter-spacing:.08em;text-transform:uppercase;padding:7px 9px 6px}
.sp-stamp{position:absolute;left:18px;top:18px;z-index:3;font:700 12px/1.25 'Courier Prime',monospace;letter-spacing:.12em;text-transform:uppercase;color:#E0574D;border:2px solid #C42E25;background-color:rgba(11,10,9,.72);padding:8px 10px 7px;transform:rotate(-3deg)}
.sp-ctas{display:flex;gap:12px;flex-wrap:wrap;margin-top:34px}
.sp-b1,.sp-b2{display:inline-flex;align-items:center;justify-content:center;height:60px;padding:0 32px;font:800 19px/1 'Barlow Condensed',sans-serif;letter-spacing:.09em;text-transform:uppercase;text-decoration:none;white-space:nowrap;border:0;cursor:pointer;transition:background-color .15s,color .15s,border-color .15s,transform .12s}
.sp-b1{background-color:#E6D7B8;color:#0B0A09!important}
.sp-b1:hover{background-color:#E3A51C}
.sp-b2{border:1.5px solid rgba(230,215,184,.5);background:transparent;color:#E6D7B8}
.sp-b2:hover{border-color:#E6D7B8;background-color:#E6D7B8;color:#0B0A09}
.sp-b1:active,.sp-b2:active{transform:translate(2px,2px)}
.sp a:focus-visible,.sp button:focus-visible{outline:2px solid #E3A51C;outline-offset:3px}
.m .sp-ctas{flex-direction:column}
.m .sp-b1,.m .sp-b2{width:100%}
.sp-l{display:flex;align-items:baseline;gap:8px;margin-bottom:7px;font-weight:700;font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:#CFC3A8;white-space:nowrap}
.sp-l i{font-style:normal;font-weight:600;letter-spacing:.04em;text-transform:none;color:#8F8676}
.sp-l em{margin-left:auto;font-style:normal;font-weight:700;letter-spacing:.04em;text-transform:none;font-size:14px;color:#E0574D;overflow:hidden;text-overflow:ellipsis}
.sp-in-f{display:block;width:100%;height:54px;margin:0;padding:0 16px;border:1px solid rgba(230,215,184,.24);border-radius:0;background-color:#141210;color:#E6D7B8;font:600 19px/1 'Barlow Condensed',sans-serif;letter-spacing:.02em;outline:none;appearance:none;-webkit-appearance:none;transition:border-color .15s,box-shadow .15s}
.sp-in-f::placeholder{color:#5E574C}
.sp-in-f:hover{border-color:rgba(230,215,184,.42)}
.sp-in-f:focus{border-color:#E3A51C;box-shadow:0 0 0 1px #E3A51C}
.sp-f{position:relative;min-width:0}
.sp-f.bad .sp-in-f{border-color:#C42E25;box-shadow:0 0 0 1px #C42E25}
.sp-spin{display:none;width:20px;height:20px;border:2.5px solid rgba(11,10,9,.25);border-top-color:#0B0A09;border-radius:50%;animation:spspin .7s linear infinite}
.busy .sp-spin{display:block}
@keyframes spspin{to{transform:rotate(360deg)}}
.sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap;border:0}
.sp-paper{background-color:#E6D7B8;background-image:url(''' + PAPER + ''');box-shadow:inset 0 0 90px rgba(96,62,22,.28);color:#0B0A09}
.sp-tape{position:absolute;left:50%;top:-12px;z-index:3;width:120px;height:30px;margin-left:-60px;background-color:rgba(226,211,170,.82);box-shadow:0 1px 3px rgba(0,0,0,.25);transform:rotate(2deg);clip-path:polygon(2% 10%,98% 0,100% 85%,96% 100%,4% 92%,0 25%)}
@media (prefers-reduced-motion:reduce){.sp *{transition:none!important;animation:none!important}}
'''


def field(k, label, typ='text', ac='', im='', ph='', cls='sp-in-f', textarea=False):
    a = f' autoComplete="{ac}"' if ac else ''
    a += f' inputMode="{im}"' if im else ''
    a += f' placeholder="{ph}"' if ph else ''
    common = (f'id="f-{k}-{{{{sx}}}}" class="{cls}" name="{k}"{a} value="{{{{{k}_v}}}}" onChange="{{{{{k}_on}}}}" onBlur="{{{{{k}_blur}}}}" ref="{{{{{k}_ref}}}}" '
              f'aria-invalid="{{{{{k}_inv}}}}" aria-describedby="f-{k}-e{{{{sx}}}}"')
    ctl = f'<textarea {common} rows="6"></textarea>' if textarea else f'<input type="{typ}" {common}>'
    return (f'<div class="sp-f {{{{{k}_cls}}}}"><label class="sp-l" for="f-{k}-{{{{sx}}}}">{label}<em id="f-{k}-e{{{{sx}}}}">{{{{{k}_err}}}}</em></label>{ctl}</div>')


FORM_JS = '''  // shared form plumbing: values, touched, submitted, per-field errors
  formInit(fields, fmt) {
    this._els = this._els || {};
    const h = {};
    fields.forEach((k) => {
      h[k + '_on'] = (e) => { const f = Object.assign({}, this.st('f', {})); f[k] = fmt ? fmt(k, e.target.value) : e.target.value; this.setState({ f }); if (this.onEdit) this.onEdit(f); };
      h[k + '_blur'] = () => { const t = this.st('t', {}); if (!t[k] && this.val(k)) this.setState({ t: Object.assign({}, t, { [k]: true }) }); };
      h[k + '_ref'] = (el) => { if (el) this._els[k] = el; };
    });
    return h;
  }
  val(k) { return String(this.st('f', {})[k] || '').trim(); }
  formVals(fields, err) {
    const v = {}, tch = this.st('t', {}), subm = this.st('submitted', false), f = this.st('f', {});
    fields.forEach((k) => { const show = !!err[k] && (subm || !!tch[k]); v[k + '_v'] = f[k] || ''; v[k + '_err'] = show ? err[k] : ''; v[k + '_cls'] = show ? 'bad' : ''; v[k + '_inv'] = show ? 'true' : 'false'; });
    return v;
  }
  firstBad(fields, err) { const k = fields.find((x) => err[x]); if (k && this._els[k]) this._els[k].focus(); return k; }
  isEmail(v) { return /^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(v); }
'''


def doc(name, title, css, template, js):
    js = js.replace('__COMMON__', HREFS_JS).replace('__FORM__', FORM_JS).replace('__HEIGHTS__', json.dumps({k: list(v) for k, v in H.items()}))
    tpl = '<x-dc>\n<helmet>\n' + FONTS + '\n<style>\nbody{margin:0;background:#0B0A09}\n' + BASE_CSS + css + '\n</style>\n</helmet>\n' + template + '\n</x-dc>'
    props = '{"layout":{"editor":"enum","options":["desktop","mobile"],"default":"desktop"},"$preview":{"width":1440,"height":' + str(H[name][0]) + '}}'
    open(P + name + '.dc.html', 'w').write(page(title, tpl, js, props, 1440, H[name][0]))


def import_block(name, layout):
    w, h = (1440, H[name][0]) if layout == 'desktop' else (390, H[name][1])
    return f'<dc-import name="{name}" layout="{layout}" hint-size="{w}px,{h}px"></dc-import>'


# ====================================================================== ABOUT
ABOUT_CSS = '''
.ab .sp-in{padding-bottom:120px}
.m.ab .sp-in{padding-bottom:72px}
.ab-hero{display:grid;grid-template-columns:minmax(0,1fr) 520px;gap:80px;align-items:start;padding:84px 120px 0}
.ab-photo{position:relative;margin:0;height:660px;background-color:#141210;outline:1px solid rgba(230,215,184,.16)}
.ab-photo img{display:block;width:100%;height:100%;object-fit:cover;object-position:50% 20%}
.ab-sec{padding:130px 120px 0}
.ab-sub{margin:14px 0 0;font-weight:600;font-size:21px;color:#8F8676}
.ab-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:30px;margin-top:44px}
.ab-card{position:relative;padding:40px 34px 46px;clip-path:polygon(0 2%,8% 0,22% 1.5%,40% 0,58% 1.8%,77% .4%,92% 1.6%,100% 0,100% 98%,90% 100%,71% 98.4%,52% 100%,33% 98.6%,15% 100%,0 98.2%);transition:transform .35s var(--sp-spring)}
.ab-card:nth-child(1){transform:rotate(-1deg)}
.ab-card:nth-child(2){transform:rotate(.8deg) translateY(14px)}
.ab-card:nth-child(3){transform:rotate(-.6deg)}
.ab-card:hover{transform:rotate(0) translateY(-6px)}
.ab-n{display:block;font:800 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.14em;color:#B3241B}
.ab-card h3{margin:14px 0 0;font:400 72px/.95 Anton,Impact,sans-serif;text-transform:uppercase}
.ab-card p{margin:16px 0 0;font-weight:600;font-size:20px;line-height:1.35;color:#3E372D}
.ab-casual{display:grid;grid-template-columns:460px minmax(0,1fr);gap:60px;align-items:baseline;margin-top:70px;padding-top:40px;border-top:1px solid rgba(230,215,184,.16)}
.ab-casual h3{margin:0;font:400 44px/1 Anton,Impact,sans-serif;text-transform:uppercase}
.ab-casual p{margin:0;max-width:560px;font-weight:600;font-size:22px;line-height:1.35;color:#CFC3A8}
.ab-split{display:grid;grid-template-columns:1fr 1fr;gap:0}
.ab-line{display:block;padding:44px 40px 46px 0;border-top:1px solid rgba(230,215,184,.16);border-bottom:1px solid rgba(230,215,184,.16);text-decoration:none}
.ab-line+.ab-line{padding-left:40px;border-left:1px solid rgba(230,215,184,.16)}
.ab-big{display:block;font:400 132px/.85 Anton,Impact,sans-serif;text-transform:uppercase;color:transparent;-webkit-text-stroke:1.5px #E6D7B8;transition:color .25s}
.ab-line:hover .ab-big{color:#E3A51C;-webkit-text-stroke-color:#E3A51C}
.ab-line p{margin:20px 0 0;max-width:460px;font-weight:600;font-size:21px;line-height:1.35;color:#CFC3A8}
.ab-go{display:inline-flex;margin-top:22px;font-weight:800;font-size:17px;letter-spacing:.1em;text-transform:uppercase;color:#E3A51C}
.ab-made{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:40px;margin:44px 0 0;padding:0;list-style:none;counter-reset:mk}
.ab-made li{counter-increment:mk;padding-top:22px;border-top:3px solid #E3A51C}
.ab-made li::before{content:"0" counter(mk);display:block;font:800 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.14em;color:#E3A51C}
.ab-made b{display:block;margin-top:14px;font-weight:800;font-size:25px;letter-spacing:.03em;text-transform:uppercase}
.ab-made p{margin:10px 0 0;font-weight:600;font-size:20px;line-height:1.35;color:#CFC3A8}
.ab-uni{display:flex;align-items:center;gap:28px;margin:130px 120px 0;padding:40px 44px;border:1px dashed rgba(230,215,184,.3)}
.ab-soon{flex:none;font:700 11px/1 'Courier Prime',monospace;letter-spacing:.14em;text-transform:uppercase;color:#0B0A09;background-color:#B3241B;color:#E6D7B8;padding:6px 8px 5px}
.ab-uni h2{flex:none;margin:0;font:400 46px/1 Anton,Impact,sans-serif;text-transform:uppercase}
.ab-uni p{margin:0;font-weight:600;font-size:21px;line-height:1.35;color:#CFC3A8}
.m .ab-hero{grid-template-columns:1fr;gap:40px;padding:40px 20px 0}
.m .ab-photo{height:480px}
.m .ab-sec{padding:88px 20px 0}
.m .ab-cards{grid-template-columns:1fr;gap:22px;margin-top:30px}
.m .ab-card{padding:32px 26px 36px}
.m .ab-card:nth-child(2){transform:rotate(.8deg)}
.m .ab-card h3{font-size:58px}
.m .ab-card p{font-size:19px}
.m .ab-casual{grid-template-columns:1fr;gap:14px;margin-top:48px}
.m .ab-casual h3{font-size:36px}
.m .ab-casual p{font-size:19px}
.m .ab-split{grid-template-columns:1fr}
.m .ab-line{padding:34px 0}
.m .ab-line+.ab-line{padding-left:0;border-left:0;border-top:0}
.m .ab-big{font-size:96px}
.m .ab-line p{font-size:19px}
.m .ab-made{grid-template-columns:1fr;gap:30px;margin-top:30px}
.m .ab-uni{flex-direction:column;align-items:flex-start;gap:14px;margin:88px 20px 0;padding:28px 24px}
.m .ab-uni h2{font-size:38px}
.m .ab-uni p{font-size:19px}
'''
ABOUT_T = '''<div class="sp ab {{lay}}" style="width: {{w}}; height: {{h}}"><div class="sp-in">
<section class="ab-hero" aria-labelledby="ab-h1-{{sx}}">
<div>
<span class="sp-kick">About</span>
<h1 class="sp-h1" id="ab-h1-{{sx}}">Too filthy<br>to be<br>ordinary.</h1>
<p class="sp-lead">FILTHY CASUAL is an independent streetwear and gym wear brand for people who train hard, think differently and don&#8217;t fit the ordinary.</p>
<div class="sp-ctas"><a class="sp-b1" href="{{productHref}}">Shop Drop 01</a><a class="sp-b2" href="{{shopHref}}">Shop all</a></div>
</div>
<figure class="ab-photo"><img src="''' + MODEL_BACK + '''" alt="Model wearing the Signature Tee, back view"><span class="sp-stamp">Placeholder &#8212; Real photo needed</span></figure>
</section>
<section class="ab-sec" aria-labelledby="ab-h2a-{{sx}}">
<h2 class="sp-h2" id="ab-h2a-{{sx}}">What the name means</h2>
<p class="ab-sub">Three things at once.</p>
<div class="ab-cards">
<article class="ab-card sp-paper"><span class="ab-n">01</span><h3>Grimy</h3><p>Worn textures, aged graphics, torn paper and cracked lettering. Nothing looks fresh out of the packet.</p></article>
<article class="ab-card sp-paper"><span class="ab-n">02</span><h3>Loud</h3><p>Unfiltered expression, dark humour and bold statements. Designs that push back on ordinary fashion.</p></article>
<article class="ab-card sp-paper"><span class="ab-n">03</span><h3>Weird</h3><p>Original characters, distorted creatures and surreal artwork you won&#8217;t mistake for anyone else&#8217;s.</p></article>
</div>
<div class="ab-casual"><h3>Casual keeps it wearable.</h3><p>Relaxed, everyday clothes that go from the gym to the street. Outrageous to look at, easy to live in.</p></div>
</section>
<section class="ab-sec" aria-label="Gym and street">
<div class="ab-split">
<a class="ab-line" href="{{cutoffHref}}"><span class="ab-big">Gym</span><p>Built to train in. It starts with the Signature Cutoff.</p><span class="ab-go">Shop the Cutoff''' + ARR + '''</span></a>
<a class="ab-line" href="{{productHref}}"><span class="ab-big">Street</span><p>Built for everywhere else. It starts with the Signature Tee.</p><span class="ab-go">Shop the Tee''' + ARR + '''</span></a>
</div>
</section>
<section class="ab-sec" aria-labelledby="ab-h2b-{{sx}}">
<h2 class="sp-h2" id="ab-h2b-{{sx}}">Made properly</h2>
<ol class="ab-made">
<li><b>Tested before it&#8217;s sold</b><p>Every print is wash-tested on a real garment before it goes on sale.</p></li>
<li><b>Prints that hold up</b><p>We&#8217;re after soft, flexible prints that survive the wash, not just the photo.</p></li>
<li><b>Packed like a collectible</b><p>Black mailer, parchment tissue and a red wax seal.</p></li>
</ol>
</section>
<section class="ab-uni" aria-labelledby="ab-h2c-{{sx}}"><span class="ab-soon">Soon</span><h2 id="ab-h2c-{{sx}}">The Universe</h2><p>An original cast of characters is in the works, with limited drops to match.</p></section>
</div></div>'''
ABOUT_JS = '''class Component extends DCLogic {
__COMMON__
  renderVals() { return this.base('About'); }
}'''

# ====================================================================== SIZE GUIDE
SG_DATA = [
    {'id': 'tee', 'label': 'Signature Tee', 'noun': 'Signature Tee', 'kind': 'Garment measurements, laid flat. Oversized cut that runs a little small.', 'dia': 'tee',
     'cols': [{'id': 'chest', 'k': 'A', 'label': 'Chest width', 'how': 'Lay it flat. Measure straight across, armpit to armpit.'},
              {'id': 'length', 'k': 'B', 'label': 'Length', 'how': 'From the top of the shoulder, next to the collar, down to the hem.'}],
     'rows': [['S', 22, 28], ['M', 23.5, 29], ['L', 25, 30], ['XL', 26.5, 31], ['XXL', 28, 32], ['3XL', 29.5, 33]]},
    {'id': 'cutoff', 'label': 'Signature Cutoff', 'noun': 'Signature Cutoff', 'kind': 'Garment measurements, laid flat. Regular fit, true to size.', 'dia': 'tank',
     'cols': [{'id': 'chest', 'k': 'A', 'label': 'Chest width', 'how': 'Lay it flat. Measure straight across, just under the armholes.'},
              {'id': 'length', 'k': 'B', 'label': 'Length', 'how': 'From the top of the shoulder strap down to the hem.'}],
     'rows': [['S', 20, 27], ['M', 21.5, 28], ['L', 23, 29], ['XL', 24.5, 30], ['XXL', 26, 31]]},
]


def mline(cls, x1, y1, x2, y2, k, lx, ly):
    return (f'<g class="sg-ln {{{{{cls}}}}}"><line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"></line>'
            + (f'<line class="tk" x1="{x1}" y1="{y1 - 7}" x2="{x1}" y2="{y1 + 7}"></line><line class="tk" x1="{x2}" y1="{y2 - 7}" x2="{x2}" y2="{y2 + 7}"></line>' if y1 == y2 else
               f'<line class="tk" x1="{x1 - 7}" y1="{y1}" x2="{x1 + 7}" y2="{y1}"></line><line class="tk" x1="{x2 - 7}" y1="{y2}" x2="{x2 + 7}" y2="{y2}"></line>')
            + f'<circle cx="{lx}" cy="{ly}" r="13"></circle><text x="{lx}" y="{ly + 5}">{k}</text></g>')


TEE_SVG = ('<svg class="sg-svg" viewBox="0 0 360 380" role="img" aria-label="How to measure a tee: A chest width, B length">'
           '<path class="sg-out" d="M126 36 Q150 62 180 62 Q210 62 234 36 L306 66 L338 142 L280 162 L268 134 L268 352 L92 352 L92 134 L80 162 L22 142 L54 66 Z"></path>'
           '<path class="sg-out thin" d="M140 40 Q160 54 180 54 Q200 54 220 40"></path>'
           + mline('l_chest', 92, 150, 268, 150, 'A', 180, 128) + mline('l_length', 146, 42, 146, 352, 'B', 120, 250) + '</svg>')
TANK_SVG = ('<svg class="sg-svg" viewBox="0 0 360 380" role="img" aria-label="How to measure the cutoff: A chest width, B length">'
            '<path class="sg-out" d="M126 34 Q150 60 180 60 Q210 60 234 34 L250 37 Q254 98 286 132 L286 352 L74 352 L74 132 Q106 98 110 37 Z"></path>'
            '<path class="sg-out thin" d="M138 38 Q160 52 180 52 Q200 52 222 38"></path>'
            + mline('l_chest', 74, 148, 286, 148, 'A', 180, 126) + mline('l_length', 140, 40, 140, 352, 'B', 114, 250) + '</svg>')
SHORTS_SVG = ('<svg class="sg-svg" viewBox="0 0 360 380" role="img" aria-label="How to measure shorts: A waist, B inseam">'
              '<path class="sg-out" d="M84 80 L276 80 L296 300 L192 300 L180 196 L168 300 L64 300 Z"></path><path class="sg-out thin" d="M84 104 L276 104"></path>'
              + mline('l_waist', 84, 58, 276, 58, 'A', 180, 36) + mline('l_inseam', 180, 196, 180, 300, 'B', 210, 250) + '</svg>')
BODY_SVG = ('<svg class="sg-svg" viewBox="0 0 360 380" role="img" aria-label="How to measure your body: A bust, B waist, C hips">'
            '<path class="sg-out" d="M180 24 C196 24 204 36 204 50 C204 64 196 74 186 78 L188 90 C214 96 238 100 250 112 C262 124 262 150 254 176 C248 196 236 204 236 214 C236 230 252 250 258 280 C262 304 258 336 252 360 L108 360 C102 336 98 304 102 280 C108 250 124 230 124 214 C124 204 112 196 106 176 C98 150 98 124 110 112 C122 100 146 96 172 90 L174 78 C164 74 156 64 156 50 C156 36 164 24 180 24 Z"></path>'
            + mline('l_bust', 100, 150, 260, 150, 'A', 300, 150) + mline('l_waist', 122, 212, 238, 212, 'B', 300, 212) + mline('l_hips', 102, 280, 258, 280, 'C', 300, 280) + '</svg>')

SG_CSS = '''
.sg-bar{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;margin-top:46px;border-bottom:1px solid rgba(230,215,184,.16)}
.sg-tabs{display:flex;gap:0}
.sg-tab{position:relative;height:56px;padding:0 24px;border:0;background:transparent;color:#8F8676;font:800 18px/1 'Barlow Condensed',sans-serif;letter-spacing:.08em;text-transform:uppercase;cursor:pointer;transition:color .15s}
.sg-tab:first-child{padding-left:0}
.sg-tab:hover{color:#E6D7B8}
.sg-tab.on{color:#E6D7B8}
.sg-tab.on::after{content:"";position:absolute;left:24px;right:24px;bottom:-1px;height:3px;background-color:#E3A51C}
.sg-tab.on:first-child::after{left:0}
.sg-units{display:flex;margin-bottom:10px;border:1px solid rgba(230,215,184,.3)}
.sg-unit{width:58px;height:38px;border:0;background:transparent;color:#8F8676;font:800 15px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;cursor:pointer;transition:background-color .15s,color .15s}
.sg-unit.on{background-color:#E6D7B8;color:#0B0A09}
.sg-body{display:grid;grid-template-columns:minmax(0,1fr) 440px;gap:60px;margin-top:34px}
.sg-note{margin:0 0 16px;font-weight:600;font-size:18px;color:#8F8676}
.sg-table{border-top:2px solid #E6D7B8}
.sg-tr{display:grid;align-items:center;min-height:62px;border-bottom:1px solid rgba(230,215,184,.14);cursor:pointer;transition:background-color .15s}
.sg-tr:hover{background-color:#141210}
.sg-tr.on{background-color:#E6D7B8;color:#0B0A09}
.sg-tr.on .sg-c.hl{color:#0B0A09;background-color:#E3A51C}
.sg-th{min-height:64px;cursor:default}
.sg-th:hover{background:transparent}
.sg-c{display:flex;align-items:center;height:100%;padding:0 18px;font-weight:700;font-size:21px;transition:color .15s,background-color .15s}
.sg-c:first-child{font-weight:800;letter-spacing:.06em}
.sg-c.hl{color:#E3A51C}
.sg-colb{display:flex;flex-direction:column;align-items:flex-start;gap:3px;width:100%;height:100%;justify-content:center;padding:0 18px;border:0;background:transparent;color:#8F8676;font:800 15px/1 'Barlow Condensed',sans-serif;letter-spacing:.12em;text-transform:uppercase;text-align:left;cursor:pointer;transition:color .15s}
.sg-colb small{font-weight:600;font-size:13px;letter-spacing:.04em;text-transform:none;color:#5E574C}
.sg-colb:hover,.sg-colb.on{color:#E3A51C}
.sg-colh{font-weight:800;font-size:15px;letter-spacing:.12em;text-transform:uppercase;color:#8F8676;padding:0 18px}
.sg-tip{margin:16px 0 0;font-weight:600;font-size:16px;color:#8F8676}
.sg-dia{position:relative;padding:30px 30px 34px}
.sg-svg{display:block;width:100%;height:auto}
.sg-out{fill:rgba(11,10,9,.05);stroke:#0B0A09;stroke-width:2.5;stroke-linejoin:round}
.sg-out.thin{fill:none;stroke-width:1.5}
.sg-ln line{stroke:rgba(11,10,9,.35);stroke-width:2.5;stroke-dasharray:6 6;transition:stroke .2s}
.sg-ln line.tk{stroke-dasharray:none}
.sg-ln circle{fill:#E6D7B8;stroke:rgba(11,10,9,.45);stroke-width:2;transition:fill .2s,stroke .2s}
.sg-ln text{font:800 15px 'Barlow Condensed',sans-serif;text-anchor:middle;fill:#0B0A09}
.sg-ln.on line{stroke:#B3241B;stroke-width:3.5;stroke-dasharray:none}
.sg-ln.on circle{fill:#B3241B;stroke:#B3241B}
.sg-ln.on text{fill:#E6D7B8}
.sg-how{margin:18px 0 0;padding:0;list-style:none}
.sg-how li{display:grid;grid-template-columns:30px 1fr;gap:12px;padding:10px 0;border-top:1px dashed rgba(11,10,9,.3)}
.sg-how b{display:flex;align-items:center;justify-content:center;width:26px;height:26px;border:2px solid #0B0A09;font-weight:800;font-size:14px}
.sg-how li.on b{background-color:#B3241B;border-color:#B3241B;color:#E6D7B8}
.sg-how strong{display:block;font-weight:800;font-size:17px;text-transform:uppercase;letter-spacing:.04em}
.sg-how span{font-weight:600;font-size:16px;line-height:1.35;color:#3E372D}
.sg-help{margin:40px 0 0;font-weight:600;font-size:19px;color:#CFC3A8}
.sg-help a{color:#E3A51C;font-weight:700}
.m .sg-bar{flex-direction:column;align-items:stretch;gap:14px;margin-top:34px;border-bottom:0}
.m .sg-tabs{border-bottom:1px solid rgba(230,215,184,.16)}
.m .sg-tab{flex:1;padding:0 6px;font-size:14px;letter-spacing:.04em}
.m .sg-tab:first-child{padding-left:6px}
.m .sg-tab.on::after,.m .sg-tab.on:first-child::after{left:6px;right:6px}
.m .sg-units{align-self:flex-start}
.m .sg-body{grid-template-columns:1fr;gap:30px;margin-top:20px}
.m .sg-c{padding:0 10px;font-size:19px}
.m .sg-colb,.m .sg-colh{padding:0 10px;font-size:13px}
.m .sg-dia{padding:24px 20px 26px}
'''
SG_T = '''<div class="sp sg {{lay}}" style="width: {{w}}; height: {{h}}"><div class="sp-in sp-wrap">
<h1 class="sp-h1">Size guide</h1>
<p class="sp-lead">The Signature Tee is oversized but runs a little small, so between sizes, go up one. The Signature Cutoff is true to size.</p>
<p class="sp-flag">&#9888; Placeholder &#8212; these measurements are estimates. Measure the real samples before launch.</p>
<div class="sg-bar">
<div class="sg-tabs" role="tablist" aria-label="Product type" onKeyDown="{{tabKey}}"><sc-for list="{{tabs}}" as="t" hint-placeholder-count="3"><button class="sg-tab {{t.cls}}" type="button" role="tab" id="sg-tab-{{t.id}}-{{sx}}" aria-selected="{{t.sel}}" aria-controls="sg-panel-{{sx}}" tabIndex="{{t.ti}}" onClick="{{t.pick}}" ref="{{t.ref}}">{{t.label}}</button></sc-for></div>
<div class="sg-units" role="group" aria-label="Units"><sc-for list="{{units}}" as="u" hint-placeholder-count="2"><button class="sg-unit {{u.cls}}" type="button" aria-pressed="{{u.on}}" onClick="{{u.pick}}">{{u.label}}</button></sc-for></div>
</div>
<div class="sg-body" id="sg-panel-{{sx}}" role="tabpanel" aria-labelledby="{{panelBy}}">
<div>
<p class="sg-note">{{note}}</p>
<div class="sg-table" role="table" aria-label="{{tableLabel}}">
<div class="sg-tr sg-th" role="row" style="grid-template-columns: {{gridCols}}"><span class="sg-colh" role="columnheader">Size</span><sc-for list="{{cols}}" as="c" hint-placeholder-count="2"><span role="columnheader"><button class="sg-colb {{c.cls}}" type="button" aria-pressed="{{c.on}}" onClick="{{c.pick}}" onMouseEnter="{{c.pick}}" onFocus="{{c.pick}}"><span>{{c.k}} &#183; {{c.label}}</span><small>{{c.unit}}</small></button></span></sc-for></div>
<sc-for list="{{rows}}" as="r" hint-placeholder-count="6"><div class="sg-tr {{r.cls}}" role="row" style="grid-template-columns: {{gridCols}}" onClick="{{r.pick}}"><span class="sg-c" role="rowheader">{{r.size}}</span><sc-for list="{{r.cells}}" as="cl" hint-placeholder-count="2"><span class="sg-c {{cl.cls}}" role="cell">{{cl.v}}</span></sc-for></div></sc-for>
</div>
<p class="sg-tip">{{tip}}</p>
</div>
<aside class="sg-dia sp-paper" aria-label="How to measure">
<sc-if value="{{isTee}}" hint-placeholder-val="{{ true }}">''' + TEE_SVG + '''</sc-if>
<sc-if value="{{isTank}}" hint-placeholder-val="{{ false }}">''' + TANK_SVG + '''</sc-if>
<ol class="sg-how"><sc-for list="{{how}}" as="hw" hint-placeholder-count="2"><li class="{{hw.cls}}"><b>{{hw.k}}</b><span><strong>{{hw.label}}</strong>{{hw.text}}</span></li></sc-for></ol>
</aside>
</div>
<p class="sg-help">Still unsure? <a href="{{contactHref}}">Ask us</a> with your height and your usual size.</p>
</div></div>'''
SG_JS = '''class Component extends DCLogic {
__COMMON__
  data() { return this._data || (this._data = __DATA__); }
  componentDidMount() { const s = this.read('fc.size.v1'); if (s && typeof s === 'object') this.setState({ picked: s }); }
  componentWillUnmount() { this.clearTimers(); }
  handlers() {
    if (this._h) return this._h;
    this._tabs = {};
    this.data().forEach((t) => { t.pick = () => this.setState({ tab: t.id, col: t.cols[0].id }); t.ref = (el) => { if (el) this._tabs[t.id] = el; }; });
    this._h = {
      tabKey: (e) => {
        const ids = this.data().map((t) => t.id), i = ids.indexOf(this.st('tab', 'tee')), n = ids.length;
        const j = e.key === 'ArrowRight' ? (i + 1) % n : e.key === 'ArrowLeft' ? (i + n - 1) % n : e.key === 'Home' ? 0 : e.key === 'End' ? n - 1 : -1;
        if (j < 0) return;
        e.preventDefault(); const t = this.data()[j]; this.setState({ tab: t.id, col: t.cols[0].id }); if (this._tabs[t.id]) this._tabs[t.id].focus();
      }
    };
    return this._h;
  }
  fmt(v, unit) { return unit === 'cm' ? String(Math.round(v * 2.54)) : String(v); }
  renderVals() {
    const h = this.handlers(), D = this.data(), tabId = this.st('tab', 'tee'), t = D.find((x) => x.id === tabId) || D[0];
    const unit = this.st('unit', 'in'), col = this.st('col', t.cols[0].id), picked = this.st('picked', {}), sel = picked[t.id] || '';
    const lines = {}; ['l_chest', 'l_length', 'l_waist', 'l_inseam', 'l_bust', 'l_hips'].forEach((k) => { lines[k] = k === 'l_' + col ? 'on' : ''; });
    return Object.assign(this.base('SizeGuide'), h, lines, {
      tabs: D.map((x) => ({ id: x.id, label: x.label, pick: x.pick, ref: x.ref, sel: x.id === t.id ? 'true' : 'false', cls: x.id === t.id ? 'on' : '', ti: x.id === t.id ? '0' : '-1' })),
      panelBy: 'sg-tab-' + t.id + '-' + (this.isMobile() ? 'm' : 'd'),
      units: ['in', 'cm'].map((u) => ({ label: u.toUpperCase(), on: u === unit ? 'true' : 'false', cls: u === unit ? 'on' : '', pick: () => this.setState({ unit: u }) })),
      note: t.kind + (unit === 'cm' ? ' In centimetres.' : ' In inches.'), tableLabel: t.label + ' sizes',
      gridCols: '96px repeat(' + t.cols.length + ', minmax(0, 1fr))',
      cols: t.cols.map((c) => ({ k: c.k, label: c.label, unit: unit === 'cm' ? 'cm' : 'inches', on: c.id === col ? 'true' : 'false', cls: c.id === col ? 'on' : '', pick: () => { if (this.st('col', '') !== c.id) this.setState({ col: c.id }); } })),
      rows: t.rows.map((r) => ({ size: r[0], cls: r[0] === sel ? 'on' : '',
        cells: t.cols.map((c, i) => ({ v: this.fmt(r[i + 1], unit), cls: c.id === col ? 'hl' : '' })),
        pick: () => { const p = Object.assign({}, this.st('picked', {}), { [t.id]: r[0] === sel ? '' : r[0] }); this.setState({ picked: p }); this.write('fc.size.v1', p); } })),
      tip: sel ? 'Your ' + t.noun + ' size: ' + sel + '. Saved on this device.' : 'Tap a size to keep it highlighted.',
      isTee: t.dia === 'tee', isTank: t.dia === 'tank',
      how: t.cols.map((c) => ({ k: c.k, label: c.label, text: c.how, cls: c.id === col ? 'on' : '' }))
    });
  }
}'''

# ====================================================================== HELP
FAQ = [
    ('shipping', 'Where do you ship?', 'Within the US for now. International shipping is on the list.', None),
    ('shipping', 'How much is shipping?', 'Standard is $6, and free on orders over $100. Express is $15.', None),
    ('shipping', 'How long does delivery take?', 'We pack orders in [X] business days. Standard then takes 5–8 business days, Express 2–3.', None),
    ('shipping', 'How do I track my order?', 'You get a tracking link by email when it ships. You can also look it up with your order number and email.', ('Track your order', 'trackHref')),
    ('returns', 'What can I return?', 'Unworn, unwashed items with the tags still on, within [X] days of delivery.', None),
    ('returns', 'How do I start a return?', 'Send us your order number and what you’re sending back. We’ll reply with a return label and next steps.', ('Start a return', 'contactHref')),
    ('returns', 'Can I swap for a different size?', 'Yes. Tell us the size you want when you start the return and we’ll sort the swap.', None),
    ('returns', 'When do I get my refund?', 'Within [X] business days of your return reaching us, back to the card or account you paid with.', None),
    ('returns', 'Can I return limited drops?', '[Decide: final sale, or the same return window as everything else.]', None),
    ('orders', 'Can I change or cancel my order?', 'Message us within [X] hours of ordering. Once it’s packed, we can’t change it.', ('Contact us', 'contactHref')),
    ('orders', 'I didn’t get a confirmation email.', 'Check your spam for an email from [orders@yourdomain.com]. Still nothing? Contact us with the email you used.', None),
    ('orders', 'Something’s wrong with my order.', 'Sorry about that. Send us your order number and a photo, and we’ll make it right.', ('Contact us', 'contactHref')),
    ('care', 'How do they fit?', 'The Signature Tee is oversized but runs a little small, so between sizes, go up one. The Signature Cutoff is a regular fit and true to size.', ('Size guide', 'sizeHref')),
    ('care', 'What are they made of?', 'Both are 100% cotton with a vintage acid wash, so every one is a little different. The Tee is heavyweight, the Cutoff is lightweight.', None),
    ('care', 'How do I wash it?', 'Machine wash cold, inside out. Tumble dry low or hang dry. Don’t iron directly on the print, and don’t dry-clean.', None),
    ('care', 'Will the print crack?', 'Every print is wash-tested on a real garment before it goes on sale. Washing inside out and skipping the iron keeps it sharp.', None),
    ('payment', 'How can I pay?', 'Visa, Mastercard, Amex, Apple Pay, Google Pay, PayPal, Klarna and Afterpay.', None),
    ('payment', 'Is checkout secure?', 'Yes. Payments run through Stripe, and your card details never touch our servers.', None),
    ('payment', 'Do you have discount codes?', 'Codes go out with drops and early access. Sign up at the bottom of any page.', None),
]
TOPICS = [('all', 'All'), ('shipping', 'Shipping'), ('returns', 'Returns'), ('orders', 'Orders'), ('care', 'Fit & care'), ('payment', 'Payment')]
HP_CSS = '''
.hp-search{position:relative;max-width:640px;margin-top:40px}
.hp-search .ic{position:absolute;left:18px;top:19px;color:#8F8676;pointer-events:none}
.hp-in{display:block;width:100%;height:58px;margin:0;padding:0 56px 0 52px;border:1px solid rgba(230,215,184,.3);border-radius:0;background-color:#141210;color:#E6D7B8;font:600 20px/1 'Barlow Condensed',sans-serif;letter-spacing:.02em;outline:none;appearance:none;-webkit-appearance:none;transition:border-color .15s,box-shadow .15s}
.hp-in::-webkit-search-cancel-button{display:none}
.hp-in::placeholder{color:#5E574C}
.hp-in:focus{border-color:#E3A51C;box-shadow:0 0 0 1px #E3A51C}
.hp-clear{position:absolute;right:10px;top:12px;display:flex;align-items:center;justify-content:center;width:34px;height:34px;border:0;background:transparent;color:#CFC3A8;cursor:pointer}
.hp-clear:hover{color:#E3A51C}
.hp-topics{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
.hp-topic{display:inline-flex;align-items:center;gap:8px;height:42px;padding:0 16px;border:1px solid rgba(230,215,184,.3);background:transparent;color:#CFC3A8;font:800 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.08em;text-transform:uppercase;cursor:pointer;transition:background-color .15s,color .15s,border-color .15s}
.hp-topic span{font-weight:700;font-size:14px;color:#8F8676}
.hp-topic:hover{border-color:#E6D7B8;color:#E6D7B8}
.hp-topic.on{background-color:#E6D7B8;border-color:#E6D7B8;color:#0B0A09}
.hp-topic.on span{color:#5E5547}
.hp-count{margin:22px 0 0;font-weight:600;font-size:17px;color:#8F8676}
.hp-grid{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:70px;align-items:start;margin-top:18px}
.hp-group+.hp-group{margin-top:40px}
.hp-gh{margin:0 0 6px;font:400 30px/1 Anton,Impact,sans-serif;text-transform:uppercase;color:#E3A51C}
.hp-item{border-bottom:1px solid rgba(230,215,184,.14)}
.hp-item h3{margin:0}
.hp-q{display:flex;align-items:center;justify-content:space-between;gap:18px;width:100%;min-height:64px;padding:14px 0;border:0;background:transparent;color:#E6D7B8;font:700 21px/1.2 'Barlow Condensed',sans-serif;letter-spacing:.01em;text-align:left;cursor:pointer;transition:color .15s}
.hp-q:hover{color:#E3A51C}
.hp-q i{position:relative;flex:none;width:16px;height:16px}
.hp-q i::before,.hp-q i::after{content:"";position:absolute;left:0;top:7px;width:16px;height:2.5px;background-color:currentColor;transition:transform .3s var(--sp-out)}
.hp-q i::after{transform:rotate(90deg)}
.hp-item.open .hp-q i::after{transform:rotate(0)}
.hp-a{display:grid;grid-template-rows:0fr;visibility:hidden;transition:grid-template-rows .35s var(--sp-out),visibility 0s .35s}
.hp-a>div{overflow:hidden}
.hp-item.open .hp-a{grid-template-rows:1fr;visibility:visible;transition:grid-template-rows .35s var(--sp-out),visibility 0s}
.hp-a p{margin:0;max-width:680px;padding:0 0 6px;font-weight:600;font-size:19px;line-height:1.45;color:#CFC3A8}
.hp-a a{display:inline-flex;margin:6px 0 20px;font-weight:800;font-size:16px;letter-spacing:.1em;text-transform:uppercase;color:#E3A51C;text-decoration:none}
.hp-a p:last-child{padding-bottom:22px}
.hp-none{padding:30px 0}
.hp-none b{display:block;font:400 34px/1.05 Anton,Impact,sans-serif;text-transform:uppercase}
.hp-none p{margin:12px 0 0;font-weight:600;font-size:19px;color:#CFC3A8}
.hp-none a{color:#E3A51C;font-weight:700}
.hp-side{display:grid;gap:12px}
.hp-card{display:block;padding:22px 24px;border:1px solid rgba(230,215,184,.22);text-decoration:none;transition:border-color .15s,background-color .15s,transform .25s var(--sp-spring)}
.hp-card:hover{border-color:#E6D7B8;transform:translateY(-3px)}
.hp-card b{display:block;font-weight:800;font-size:21px;letter-spacing:.04em;text-transform:uppercase}
.hp-card span{display:block;margin-top:6px;font-weight:600;font-size:17px;line-height:1.35;color:#8F8676}
.hp-card.c{border:0;color:#0B0A09}
.hp-card.c span{color:#4A4237}
.m .hp-search{margin-top:30px}
.m .hp-topic{height:40px;padding:0 12px;font-size:15px}
.m .hp-grid{grid-template-columns:1fr;gap:44px}
.m .hp-q{font-size:19px}
.m .hp-a p{font-size:18px}
.m .hp-gh{font-size:26px}
'''
HP_T = '''<div class="sp hp {{lay}}" style="width: {{w}}; height: {{h}}"><div class="sp-in sp-wrap">
<h1 class="sp-h1">Help</h1>
<p class="sp-lead">Shipping, returns, orders and care. Search, or pick a topic.</p>
<div class="hp-search" role="search">''' + SEARCH + '''<label class="sr" for="hp-q-{{sx}}">Search help</label><input id="hp-q-{{sx}}" class="hp-in" type="search" placeholder="Search help" autoComplete="off" value="{{q}}" onChange="{{onQ}}" onKeyDown="{{qKey}}"><sc-if value="{{hasQ}}" hint-placeholder-val="{{ false }}"><button class="hp-clear" type="button" onClick="{{clearQ}}" aria-label="Clear search">''' + XS + '''</button></sc-if></div>
<div class="hp-topics" role="group" aria-label="Topics"><sc-for list="{{topics}}" as="tp" hint-placeholder-count="6"><button class="hp-topic {{tp.cls}}" type="button" aria-pressed="{{tp.on}}" onClick="{{tp.pick}}">{{tp.label}}<span>{{tp.n}}</span></button></sc-for></div>
<p class="hp-count" role="status">{{countMsg}}</p>
<div class="hp-grid">
<div>
<sc-for list="{{groups}}" as="g" hint-placeholder-count="2"><section class="hp-group" aria-label="{{g.label}}"><h2 class="hp-gh">{{g.label}}</h2>
<sc-for list="{{g.items}}" as="it" hint-placeholder-count="3"><div class="hp-item {{it.cls}}"><h3><button class="hp-q" type="button" id="hp-q{{it.id}}-{{sx}}" aria-expanded="{{it.open}}" aria-controls="hp-a{{it.id}}-{{sx}}" onClick="{{it.toggle}}"><span>{{it.q}}</span><i aria-hidden="true"></i></button></h3><div class="hp-a" id="hp-a{{it.id}}-{{sx}}" role="region" aria-labelledby="hp-q{{it.id}}-{{sx}}"><div><p>{{it.a}}</p><sc-if value="{{it.hasLink}}" hint-placeholder-val="{{ false }}"><a href="{{it.href}}">{{it.linkLabel}}''' + ARR + '''</a></sc-if></div></div></div></sc-for>
</section></sc-for>
<sc-if value="{{none}}" hint-placeholder-val="{{ false }}"><div class="hp-none"><b>No answers for &#8220;{{qShown}}&#8221;.</b><p>Try another word, or <a href="{{contactHref}}">ask us directly</a>.</p></div></sc-if>
</div>
<aside class="hp-side" aria-label="More help">
<a class="hp-card" href="{{trackHref}}"><b>Track your order</b><span>Order number and email, that&#8217;s it.</span></a>
<a class="hp-card" href="{{sizeHref}}"><b>Size guide</b><span>Measurements for every fit.</span></a>
<a class="hp-card c sp-paper" href="{{contactHref}}"><b>Still stuck?</b><span>Contact us. We reply within [X] business days.</span></a>
<p class="sp-flag">&#9888; Placeholder &#8212; every [X], shipping prices and the return policy.</p>
</aside>
</div>
</div></div>'''
HP_JS = '''class Component extends DCLogic {
__COMMON__
  faq() { return this._faq || (this._faq = __FAQ__); }
  topics() { return this._tp || (this._tp = __TOPICS__); }
  matches(it, q) { if (!q) return true; const hay = (it.q + ' ' + it.a).toLowerCase(); return q.toLowerCase().split(/\\s+/).filter(Boolean).every((w) => hay.indexOf(w) >= 0); }
  handlers() {
    if (this._h) return this._h;
    this.faq().forEach((it, i) => { it.id = String(i); it.toggle = () => this.setState({ open: this.st('open', '0') === it.id ? '' : it.id }); });
    this.topics().forEach((t) => { t.pick = () => this.setState({ topic: t.id }); });
    this._h = {
      onQ: (e) => this.setState({ q: String(e.target.value).slice(0, 60) }),
      qKey: (e) => { if (e.key === 'Escape' && this.st('q', '')) { e.preventDefault(); this.setState({ q: '' }); } },
      clearQ: () => this.setState({ q: '' })
    };
    return this._h;
  }
  renderVals() {
    const h = this.handlers(), m = this.isMobile(), L = this.hrefs(m), q = this.st('q', '').trim(), topic = this.st('topic', 'all'), open = this.st('open', '0');
    const F = this.faq(), T = this.topics(), hits = F.filter((it) => this.matches(it, q)), shown = hits.filter((it) => topic === 'all' || it.t === topic);
    const groups = T.filter((t) => t.id !== 'all').map((t) => ({ label: t.label, items: shown.filter((it) => it.t === t.id) })).filter((g) => g.items.length)
      .map((g) => ({ label: g.label, items: g.items.map((it) => ({ id: it.id, q: it.q, a: it.a, toggle: it.toggle, open: it.id === open ? 'true' : 'false', cls: it.id === open ? 'open' : '',
        hasLink: !!it.link, linkLabel: it.link ? it.link[0] : '', href: it.link ? L[it.link[1]] : '#' })) }));
    const n = shown.length;
    return Object.assign(this.base('Help'), h, {
      q: this.st('q', ''), hasQ: !!q, qShown: q, none: n === 0, groups,
      topics: T.map((t) => { const c = t.id === 'all' ? hits.length : hits.filter((it) => it.t === t.id).length; return { label: t.label, n: String(c), pick: t.pick, on: t.id === topic ? 'true' : 'false', cls: t.id === topic ? 'on' : '' }; }),
      countMsg: q ? n + (n === 1 ? ' answer' : ' answers') + ' for “' + q + '”' : n + ' answers'
    });
  }
}'''

# ====================================================================== CONTACT
CT_TOPICS = ['An order', 'Returns and exchanges', 'Sizing and fit', 'A product', 'Collabs and wholesale', 'Something else']
CT_CSS = '''
.ct-grid{display:grid;grid-template-columns:minmax(0,1fr) 600px;gap:90px;align-items:start;padding:84px 120px 120px}
.ct-dl{margin:40px 0 0;border-top:1px solid rgba(230,215,184,.16)}
.ct-dl div{display:grid;grid-template-columns:110px 1fr;gap:16px;padding:16px 0;border-bottom:1px solid rgba(230,215,184,.16)}
.ct-dl dt{font-weight:700;font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:#8F8676;padding-top:4px}
.ct-dl dd{margin:0;font-weight:700;font-size:20px}
.ct-dl a{color:#E3A51C;text-decoration:none}
.ct-qh{margin:40px 0 12px;font-weight:700;font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:#8F8676}
.ct-quick{display:grid;gap:8px;margin:0;padding:0;list-style:none}
.ct-quick a{display:flex;align-items:center;justify-content:space-between;height:58px;padding:0 20px;border:1px solid rgba(230,215,184,.22);font-weight:800;font-size:18px;letter-spacing:.06em;text-transform:uppercase;text-decoration:none;transition:border-color .15s,color .15s}
.ct-quick a:hover{border-color:#E6D7B8;color:#E3A51C}
.ct-sheetw{position:relative;transform:rotate(.8deg);filter:drop-shadow(0 26px 34px rgba(0,0,0,.55))}
.ct-sheet{position:relative;min-height:800px;padding:46px 44px 44px;clip-path:polygon(0 1%,6% 0,19% .8%,33% 0,48% .9%,63% .2%,79% .9%,92% 0,100% .6%,100% 100%,0 100%)}
.ct-h{margin:0;font:400 44px/1 Anton,Impact,sans-serif;text-transform:uppercase}
.ct-sub{margin:8px 0 0;font-weight:600;font-size:17px;color:#5E5547}
.ct-row{display:grid;gap:14px;margin-top:18px}
.ct-row.c2{grid-template-columns:repeat(2,minmax(0,1fr))}
.ct .sp-l{color:#3E372D}
.ct .sp-l i{color:#7A705F}
.ct .sp-l em{color:#B3241B}
.ct-in{display:block;width:100%;height:52px;margin:0;padding:0 14px;border:1.5px solid #0B0A09;border-radius:0;background-color:rgba(255,250,238,.5);color:#0B0A09;font:600 19px/1.2 'Barlow Condensed',sans-serif;letter-spacing:.02em;outline:none;appearance:none;-webkit-appearance:none;transition:box-shadow .15s,background-color .15s}
.ct-in::placeholder{color:#8A806E}
.ct-in:focus{box-shadow:0 0 0 3px #E3A51C;background-color:rgba(255,250,238,.75)}
textarea.ct-in{height:170px;padding:12px 14px;resize:none}
.sp-f.bad .ct-in{border-color:#B3241B;box-shadow:0 0 0 1px #B3241B}
.ct-sel{position:relative;display:block}
.ct-sel .chev{position:absolute;right:14px;top:20px;color:#0B0A09;pointer-events:none}
.ct-sel select{padding-right:40px;cursor:pointer}
.ct-count{display:block;margin-top:6px;text-align:right;font-weight:700;font-size:14px;color:#7A705F}
.ct-count.max{color:#B3241B}
.ct-use{margin:8px 0 0;padding:0;border:0;background:transparent;font:700 15px/1 'Barlow Condensed',sans-serif;letter-spacing:.04em;color:#B3241B;text-decoration:underline;cursor:pointer}
.ct-alert{min-height:22px;margin:16px 0 8px;font-weight:700;font-size:16px;color:#B3241B;visibility:hidden}
.ct-alert.on{visibility:visible}
.ct-send{display:flex;align-items:center;justify-content:center;gap:12px;width:100%;height:62px;border:0;background-color:#0B0A09;color:#E6D7B8;font:800 20px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;text-transform:uppercase;cursor:pointer;transition:background-color .15s,transform .12s}
.ct-send:hover{background-color:#B3241B}
.ct-send:active{transform:translate(2px,2px)}
.ct-send .sp-spin{border-color:rgba(230,215,184,.3);border-top-color:#E6D7B8}
.ct-send.busy{cursor:progress;background-color:#0B0A09}
.ct-send:focus-visible,.ct-again:focus-visible,.ct-use:focus-visible{outline:2px solid #B3241B;outline-offset:3px}
.ct-saved{min-height:20px;margin:12px 0 0;font-weight:600;font-size:15px;color:#7A705F}
.ct-done{display:flex;flex-direction:column;justify-content:center;min-height:710px}
.ct-done .ct-h{font-size:110px;line-height:.9}
.ct-done p{margin:20px 0 0;max-width:420px;font-weight:600;font-size:21px;line-height:1.35;color:#3E372D}
.ct-again{align-self:flex-start;margin-top:30px;height:54px;padding:0 26px;border:1.5px solid #0B0A09;background:transparent;color:#0B0A09;font:800 17px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;text-transform:uppercase;cursor:pointer;transition:background-color .15s,color .15s}
.ct-again:hover{background-color:#0B0A09;color:#E6D7B8}
.m .ct-grid{grid-template-columns:1fr;gap:50px;padding:40px 20px 72px}
.m .ct-sheetw{transform:rotate(.5deg);margin:0 -4px}
.m .ct-sheet{min-height:0;padding:36px 22px 30px}
.m .ct-row.c2{grid-template-columns:1fr}
.m .ct-done{min-height:600px}
.m .ct-done .ct-h{font-size:80px}
'''
CT_T = '''<div class="sp ct {{lay}}" style="width: {{w}}; height: {{h}}"><div class="sp-in ct-grid">
<div>
<h1 class="sp-h1">Contact</h1>
<p class="sp-lead">Questions about an order, sizing or a drop? Send it here. We reply within [X] business days.</p>
<dl class="ct-dl"><div><dt>Email</dt><dd><a href="#">[hello@yourdomain.com]</a></dd></div><div><dt>Hours</dt><dd>[Days and hours]</dd></div></dl>
<p class="ct-qh">Faster answers</p>
<ul class="ct-quick"><li><a href="{{trackHref}}">Track your order<span aria-hidden="true">''' + ARR + '''</span></a></li><li><a href="{{helpHref}}">Shipping and returns<span aria-hidden="true">''' + ARR + '''</span></a></li><li><a href="{{sizeHref}}">Size guide<span aria-hidden="true">''' + ARR + '''</span></a></li></ul>
<p class="sp-flag">&#9888; Placeholder &#8212; email, hours and reply time.</p>
</div>
<div class="ct-sheetw"><span class="sp-tape" aria-hidden="true"></span>
<section class="ct-sheet sp-paper" aria-labelledby="ct-h-{{sx}}">
<sc-if value="{{formOn}}" hint-placeholder-val="{{ true }}">
<h2 class="ct-h" id="ct-h-{{sx}}">Send a message</h2>
<p class="ct-sub">Order questions go fastest with your order number.</p>
<form novalidate onSubmit="{{submit}}" onKeyDown="{{formKey}}">
<div class="ct-row c2">''' + field('name', 'Name', ac='name', cls='ct-in') + field('email', 'Email', 'email', 'email', 'email', 'you@email.com', cls='ct-in') + '''</div>
<div class="ct-row"><div>''' + field('order', 'Order number <i>(optional)</i>', ph='FC-12345', cls='ct-in') + '''<sc-if value="{{recentOn}}" hint-placeholder-val="{{ false }}"><button class="ct-use" type="button" onClick="{{useRecent}}">Use my last order, {{recentNum}}</button></sc-if></div></div>
<div class="ct-row"><div class="sp-f {{topic_cls}}"><label class="sp-l" for="f-topic-{{sx}}">Topic<em id="f-topic-e{{sx}}">{{topic_err}}</em></label><span class="ct-sel"><select id="f-topic-{{sx}}" class="ct-in" name="topic" value="{{topic_v}}" onChange="{{topic_on}}" onBlur="{{topic_blur}}" ref="{{topic_ref}}" aria-invalid="{{topic_inv}}" aria-describedby="f-topic-e{{sx}}"><option value="">Pick one</option>''' + ''.join(f'<option value="{t}">{t}</option>' for t in CT_TOPICS) + '''</select>''' + CHEV_D + '''</span></div></div>
<div class="ct-row"><div>''' + field('msg', 'Message', ph='What can we help with?', cls='ct-in', textarea=True) + '''<span class="ct-count {{countCls}}" aria-live="polite">{{count}}</span></div></div>
<p class="ct-alert {{alertCls}}" role="status">{{alert}}</p>
<button class="ct-send {{sendCls}}" type="button" onClick="{{submit}}" aria-busy="{{busy}}"><span class="sp-spin"></span><span>{{sendLabel}}</span></button>
<p class="ct-saved" aria-live="polite">{{saved}}</p>
</form>
</sc-if>
<sc-if value="{{doneOn}}" hint-placeholder-val="{{ false }}"><div class="ct-done"><h2 class="ct-h" id="ct-h-{{sx}}">Sent.</h2><p>{{doneMsg}}</p><button class="ct-again" type="button" onClick="{{again}}" ref="{{againRef}}">Send another</button></div></sc-if>
</section>
</div>
</div></div>'''
CT_JS = '''class Component extends DCLogic {
__COMMON__
__FORM__
  componentDidMount() {
    this._alive = true;
    const d = this.read('fc.contact.v1'), o = this.read('fc.order.v1');
    this.setState({ f: d && d.f ? d.f : {}, recent: o && o.v === 1 && !o.sample ? o.num : '', savedAt: d && d.f && d.f.msg ? 'Draft restored from this device.' : '' });
  }
  componentWillUnmount() { this.clearTimers(); }
  componentDidUpdate(pp, ps) { if (this.st('status', '') === 'done' && (ps || {}).status !== 'done' && this._again) this._again.focus(); }
  onEdit(f) {   // persist the draft, debounced
    if (this._saveT) clearTimeout(this._saveT);
    this._saveT = this.later(() => { this.write('fc.contact.v1', { f }); this.setState({ savedAt: 'Draft saved on this device.' }); }, 400);
  }
  fmt(k, v) { if (k === 'order') { const d = String(v).toUpperCase().replace(/[^0-9]/g, '').slice(0, 5); return d ? 'FC-' + d : ''; } if (k === 'msg') return String(v).slice(0, 1000); return v; }
  errors() {
    const e = {}, g = (k) => this.val(k);
    if (!g('name')) e.name = 'Required';
    if (!g('email')) e.email = 'Required'; else if (!this.isEmail(g('email'))) e.email = 'Enter a valid email';
    if (g('order') && !/^FC-\\d{5}$/.test(g('order'))) e.order = 'Looks like FC-12345';
    if (!g('topic')) e.topic = 'Pick one';
    if (!g('msg')) e.msg = 'Required'; else if (g('msg').length < 10) e.msg = 'A bit more detail';
    return e;
  }
  send() {
    if (this.st('status', 'idle') !== 'idle') return;
    const err = this.errors(), F = this.F;
    if (F.some((k) => err[k])) { this.setState({ submitted: true }); this.firstBad(F, err); return; }
    this.setState({ status: 'busy' });
    const b = (() => { try { return window.FC_COMMERCE || null; } catch (err) { return null; } })();
    if (b && b.contact) {   // live site: POST /api/contact
      b.contact({ name: this.val('name'), email: this.val('email'), order: this.val('order'), topic: this.val('topic'), message: this.val('msg') })
        .then(() => { if (this._alive === false) return; this.write('fc.contact.v1', null); this.setState({ status: 'done', sentName: this.val('name').split(' ')[0], sentEmail: this.val('email') }); })
        .catch(() => { if (this._alive !== false) this.setState({ status: 'idle', sendErr: true }); });
      return;
    }
    this.later(() => {   // stand-in for POST /api/contact
      this.write('fc.contact.v1', null);
      this.setState({ status: 'done', sentName: this.val('name').split(' ')[0], sentEmail: this.val('email') });
    }, 1200);
  }
  handlers() {
    if (this._h) return this._h;
    this.F = ['name', 'email', 'order', 'topic', 'msg'];
    this._h = Object.assign(this.formInit(this.F, (k, v) => this.fmt(k, v)), {
      submit: (e) => { if (e && e.preventDefault) e.preventDefault(); this.send(); },
      formKey: (e) => { const t = e.target; if (e.key === 'Enter' && t && t.tagName === 'INPUT') { e.preventDefault(); this.send(); } },
      useRecent: () => { const f = Object.assign({}, this.st('f', {}), { order: this.st('recent', '') }); this.setState({ f }); this.onEdit(f); },
      again: () => this.setState({ status: 'idle', f: {}, t: {}, submitted: false, savedAt: '' }),
      againRef: (el) => { this._again = el; }
    });
    return this._h;
  }
  renderVals() {
    const h = this.handlers(), err = this.errors(), status = this.st('status', 'idle'), nBad = Object.keys(err).length, subm = this.st('submitted', false);
    const len = String(this.st('f', {}).msg || '').length, recent = this.st('recent', '');
    return Object.assign(this.base('Contact'), h, this.formVals(this.F, err), {
      formOn: status !== 'done', doneOn: status === 'done',
      recentOn: !!recent && this.val('order') !== recent, recentNum: recent,
      count: len + ' / 1000', countCls: len >= 1000 ? 'max' : '',
      alert: subm && nBad ? (nBad === 1 ? 'Fix 1 field above.' : 'Fix ' + nBad + ' fields above.') : '', alertCls: subm && nBad ? 'on' : '',
      sendCls: status === 'busy' ? 'busy' : '', busy: status === 'busy' ? 'true' : 'false', sendLabel: status === 'busy' ? 'Sending' : (this.st('sendErr', false) ? 'Couldn\u2019t send. Try again' : 'Send message'),
      saved: this.st('savedAt', ''),
      doneMsg: 'Thanks' + (this.st('sentName', '') ? ', ' + this.st('sentName', '') : '') + '. We’ll reply to ' + this.st('sentEmail', 'your email') + ' within [X] business days.'
    });
  }
}'''

# ====================================================================== TRACK ORDER
TR_CSS = '''
.tr-form{display:grid;grid-template-columns:300px minmax(0,1fr) 200px;gap:14px;align-items:end;max-width:1000px;margin-top:40px}
.tr-go{display:flex;align-items:center;justify-content:center;gap:12px;height:54px;border:0;background-color:#E6D7B8;color:#0B0A09;font:800 19px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;text-transform:uppercase;cursor:pointer;transition:background-color .15s,transform .12s}
.tr-go:hover{background-color:#E3A51C}
.tr-go:active{transform:translate(2px,2px)}
.tr-go.busy{cursor:progress}
.tr-err{min-height:24px;margin:14px 0 0;font-weight:700;font-size:17px;color:#E0574D;visibility:hidden}
.tr-err.on{visibility:visible}
.tr-recent{display:flex;align-items:center;flex-wrap:wrap;gap:10px;margin:6px 0 0;font-weight:600;font-size:17px;color:#CFC3A8}
.tr-recent b{color:#E6D7B8}
.tr-recent button{height:36px;padding:0 14px;border:1px solid #E3A51C;background:transparent;color:#E3A51C;font:800 14px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;text-transform:uppercase;cursor:pointer;transition:background-color .15s,color .15s}
.tr-recent button:hover{background-color:#E3A51C;color:#0B0A09}
.tr-stages{margin-top:64px;padding-top:40px;border-top:1px solid rgba(230,215,184,.16)}
.tr-sh{margin:0;font-weight:700;font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:#8F8676}
.tr-prog.off{margin-top:26px;--p:0}
.tr-prog.off small{padding-right:24px;line-height:1.35}
.tr-prog.off b{color:#E6D7B8!important}
.tr-idle{margin-top:64px;padding-top:44px;border-top:1px solid rgba(230,215,184,.16)}
.tr-faq{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:40px;margin-top:30px}
.tr-faq b{display:block;font-weight:800;font-size:23px;letter-spacing:.03em;text-transform:uppercase}
.tr-faq p{margin:10px 0 0;font-weight:600;font-size:19px;line-height:1.4;color:#CFC3A8}
.tr-faq a{display:inline-flex;margin-top:12px;font-weight:800;font-size:16px;letter-spacing:.1em;text-transform:uppercase;color:#E3A51C;text-decoration:none}
.tr-res:focus{outline:none}
.tr-res{margin-top:44px;padding-top:40px;border-top:1px solid rgba(230,215,184,.16)}
.tr-top{display:flex;justify-content:space-between;align-items:flex-start;gap:30px}
.tr-tags{display:flex;gap:8px;margin:0}
.tr-tag{font:700 11px/1 'Courier Prime',monospace;letter-spacing:.14em;text-transform:uppercase;color:#0B0A09;background-color:#E3A51C;padding:6px 8px 5px}
.tr-tag.s{background-color:transparent;color:#E0574D;border:1px solid rgba(224,87,77,.6)}
.tr-st{margin:16px 0 0;font:400 84px/.9 Anton,Impact,sans-serif;text-transform:uppercase}
.tr-eta{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;margin:16px 0 0}
.tr-eta span{font-weight:700;font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:#8F8676}
.tr-eta b{font:400 30px/1 Anton,Impact,sans-serif;text-transform:uppercase}
.tr-prog{position:relative;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin:44px 0 0;padding:0;list-style:none}
.tr-prog::before,.tr-prog::after{content:"";position:absolute;left:12px;right:calc(25% - 12px);top:11px;height:3px;background-color:rgba(230,215,184,.16)}
.tr-prog::after{background-color:#E3A51C;transform:scaleX(var(--p));transform-origin:left;transition:transform .9s var(--sp-out)}
.tr-prog li{position:relative;z-index:1}
.tr-prog .mk{display:flex;align-items:center;justify-content:center;width:25px;height:25px;border:2px solid rgba(230,215,184,.4);background-color:#0B0A09;color:#0B0A09}
.tr-prog li.done .mk{background-color:#E3A51C;border-color:#E3A51C}
.tr-prog li.now .mk{box-shadow:0 0 0 6px rgba(227,165,28,.22)}
.tr-prog b{display:block;margin-top:14px;font-weight:800;font-size:20px;letter-spacing:.04em;text-transform:uppercase}
.tr-prog li:not(.done) b{color:#8F8676}
.tr-prog small{display:block;margin-top:4px;font-weight:600;font-size:16px;color:#8F8676}
.tr-cols{display:grid;grid-template-columns:minmax(0,1fr) 460px;gap:70px;align-items:start;margin-top:54px}
.tr-upd h3,.tr-slip h3{margin:0 0 14px;font:400 30px/1 Anton,Impact,sans-serif;text-transform:uppercase}
.tr-upd ol{margin:0;padding:0;list-style:none}
.tr-upd li{display:grid;grid-template-columns:170px 1fr;gap:20px;padding:16px 0;border-bottom:1px solid rgba(230,215,184,.14)}
.tr-upd li:first-child b{color:#E3A51C}
.tr-upd time{font-weight:700;font-size:16px;color:#8F8676}
.tr-upd b{display:block;font-weight:800;font-size:19px;letter-spacing:.03em;text-transform:uppercase}
.tr-upd span span{display:block;margin-top:3px;font-weight:600;font-size:17px;color:#CFC3A8}
.tr-slip{position:relative;padding:32px 30px 34px;transform:rotate(-.8deg)}
.tr-dl{margin:0}
.tr-dl div{display:flex;justify-content:space-between;gap:12px;padding:5px 0;font-weight:700;font-size:17px}
.tr-dl dt{color:#4A4237}
.tr-dl dd{margin:0;text-align:right}
.tr-car{display:inline-flex;margin-top:12px;font-weight:800;font-size:15px;letter-spacing:.1em;text-transform:uppercase;color:#B3241B;text-decoration:none}
.tr-car.off{color:#7A705F;pointer-events:none}
.tr-rule{height:0;margin:18px 0;border-top:1.5px dashed rgba(11,10,9,.38)}
.tr-items{margin:0;padding:0;list-style:none}
.tr-items li{display:grid;grid-template-columns:46px 1fr auto;gap:12px;align-items:center;padding:6px 0}
.tr-items img{display:block;width:46px;height:58px;object-fit:cover;outline:1px solid rgba(11,10,9,.85);outline-offset:-1px;background-color:#D3C3A0}
.tr-items b{display:block;font-weight:800;font-size:16px;text-transform:uppercase}
.tr-items small{display:block;font-weight:600;font-size:14px;color:#5E5547}
.tr-items em{font-style:normal;font-weight:700;font-size:15px;color:#5E5547}
.tr-to{margin:0;font-weight:600;font-size:16px;line-height:1.35}
.tr-to b{display:block;margin-bottom:4px;font-weight:800;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#5E5547}
.tr-help{margin:40px 0 0;font-weight:600;font-size:19px;color:#CFC3A8}
.tr-help a{color:#E3A51C;font-weight:700}
.tr-reset{flex:none;height:50px;padding:0 22px;border:1.5px solid rgba(230,215,184,.5);background:transparent;color:#E6D7B8;font:800 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;text-transform:uppercase;cursor:pointer;transition:background-color .15s,color .15s,border-color .15s}
.tr-reset:hover{background-color:#E6D7B8;border-color:#E6D7B8;color:#0B0A09}
.m .tr-form{grid-template-columns:1fr;margin-top:30px}
.m .tr-go{height:58px}
.m .tr-idle{margin-top:44px}
.m .tr-stages{margin-top:44px;padding-top:30px}
.m .tr-faq{grid-template-columns:1fr;gap:30px}
.m .tr-top{flex-direction:column;gap:20px}
.m .tr-st{font-size:56px}
.m .tr-eta b{font-size:24px}
.m .tr-prog{grid-template-columns:1fr;gap:0;margin-top:34px}
.m .tr-prog::before,.m .tr-prog::after{left:11px;right:auto;top:12px;bottom:40px;width:3px;height:auto}
.m .tr-prog::after{transform:scaleY(var(--p));transform-origin:top}
.m .tr-prog li{display:grid;grid-template-columns:25px 1fr;column-gap:16px;padding-bottom:20px}
.m .tr-prog .mk{grid-row:1 / span 2}
.m .tr-prog b{margin-top:0}
.m .tr-cols{grid-template-columns:1fr;gap:44px;margin-top:30px}
.m .tr-upd li{grid-template-columns:1fr;gap:4px}
.m .tr-slip{padding:28px 22px 30px;transform:rotate(-.5deg)}
'''
TR_T = '''<div class="sp tr {{lay}}" style="width: {{w}}; height: {{h}}"><div class="sp-in sp-wrap">
<h1 class="sp-h1">Track your order</h1>
<p class="sp-lead">Use the order number from your receipt email.</p>
<sc-if value="{{idle}}" hint-placeholder-val="{{ true }}">
<form class="tr-form" novalidate onSubmit="{{submit}}" onKeyDown="{{formKey}}" aria-label="Find your order">
''' + field('num', 'Order number', ph='FC-12345') + field('email', 'Email', 'email', 'email', 'email', 'you@email.com') + '''
<button class="tr-go {{goCls}}" type="button" onClick="{{submit}}" aria-busy="{{busy}}"><span class="sp-spin"></span><span>{{goLabel}}</span></button>
</form>
<p class="tr-err {{errCls}}" role="status">{{err}}</p>
<sc-if value="{{recentOn}}" hint-placeholder-val="{{ false }}"><p class="tr-recent">Recent order on this device: <b>{{recentNum}}</b> &#183; {{recentDate}}<button type="button" onClick="{{useRecent}}">Track it</button></p></sc-if>
<p class="sp-flag">&#9888; Demo &#8212; try FC-48213 with you@email.com. Live updates come from the carrier once real orders ship.</p>
</sc-if>
<sc-if value="{{idle}}" hint-placeholder-val="{{ true }}">
<section class="tr-stages" aria-labelledby="tr-sh-{{sx}}"><h2 class="tr-sh" id="tr-sh-{{sx}}">What each step means</h2>
<ol class="tr-prog off"><li><span class="mk"></span><b>Confirmed</b><small>Payment&#8217;s in and your receipt is sent.</small></li><li><span class="mk"></span><b>Packed</b><small>Black mailer, parchment tissue, wax seal.</small></li><li><span class="mk"></span><b>Shipped</b><small>Tracking goes live with the carrier.</small></li><li><span class="mk"></span><b>Delivered</b><small>At your door.</small></li></ol>
</section>
<section class="tr-idle" aria-labelledby="tr-ih-{{sx}}"><h2 class="sp-h2" id="tr-ih-{{sx}}">Where&#8217;s my order?</h2>
<div class="tr-faq">
<div><b>When does it ship?</b><p>We pack orders in [X] business days. The tracking email goes out the moment it leaves.</p></div>
<div><b>No tracking email?</b><p>Check spam for [orders@yourdomain.com]. Still nothing after [X] days? Get in touch.</p><a href="{{contactHref}}">Contact us''' + ARR + '''</a></div>
<div><b>Wrong address?</b><p>Message us fast with your order number. Once it&#8217;s shipped, we can&#8217;t change it.</p><a href="{{helpHref}}">Shipping help''' + ARR + '''</a></div>
</div></section>
</sc-if>
<sc-if value="{{found}}" hint-placeholder-val="{{ false }}">
<section class="tr-res" aria-labelledby="tr-st-{{sx}}" tabIndex="-1" ref="{{resRef}}">
<div class="tr-top"><div><p class="tr-tags"><span class="tr-tag">Order {{num}}</span><sc-if value="{{sample}}" hint-placeholder-val="{{ true }}"><span class="tr-tag s">Sample order</span></sc-if></p><h2 class="tr-st" id="tr-st-{{sx}}">{{statusTitle}}</h2><p class="tr-eta"><span>{{etaLabel}}</span><b>{{eta}}</b></p></div><button class="tr-reset" type="button" onClick="{{reset}}">Track another order</button></div>
<ol class="tr-prog" style="--p: {{prog}}" aria-label="Order progress"><sc-for list="{{steps}}" as="s" hint-placeholder-count="4"><li class="{{s.cls}}" aria-current="{{s.cur}}"><span class="mk"><sc-if value="{{s.done}}" hint-placeholder-val="{{ true }}">''' + TICK + '''</sc-if></span><b>{{s.label}}</b><small>{{s.when}}</small></li></sc-for></ol>
<div class="tr-cols">
<div class="tr-upd"><h3>Updates</h3><ol><sc-for list="{{events}}" as="ev" hint-placeholder-count="3"><li><time>{{ev.when}}</time><span><b>{{ev.title}}</b><span>{{ev.text}}</span></span></li></sc-for></ol></div>
<aside class="tr-slip sp-paper" aria-label="Shipment"><span class="sp-tape" aria-hidden="true"></span><h3>Shipment</h3>
<dl class="tr-dl"><div><dt>Carrier</dt><dd>{{carrier}}</dd></div><div><dt>Tracking</dt><dd>{{tracking}}</dd></div><div><dt>Service</dt><dd>{{service}}</dd></div></dl>
<a class="tr-car {{carCls}}" href="#">Open carrier tracking &#8599;</a>
<div class="tr-rule"></div>
<ul class="tr-items"><sc-for list="{{items}}" as="it" hint-placeholder-count="2"><li><img src="{{it.img}}" alt=""><span><b>{{it.name}}</b><small>{{it.meta}}</small></span><em>&#215;{{it.qty}}</em></li></sc-for></ul>
<div class="tr-rule"></div>
<p class="tr-to"><b>Ship to</b><sc-for list="{{shipTo}}" as="ln" hint-placeholder-count="3">{{ln.t}}<br></sc-for></p>
</aside>
</div>
<p class="tr-help">Something wrong? <a href="{{contactHref}}">Contact us about this order</a>.</p>
</section>
</sc-if>
</div></div>'''
TR_JS = '''class Component extends DCLogic {
__COMMON__
__FORM__
  sample() { return __SAMPLE__; }
  componentDidMount() {
    this._alive = true;
    const o = this.read('fc.order.v1'), last = this.read('fc.track.v1');
    this.setState({ recent: o && o.v === 1 ? o : null, f: last && last.num ? { num: last.num, email: last.email || '' } : {} });
  }
  componentWillUnmount() { this.clearTimers(); }
  componentDidUpdate(pp, ps) { if (this.st('order', null) && !(ps || {}).order && this._res) this._res.focus(); }
  fmt(k, v) { if (k === 'num') { const d = String(v).toUpperCase().replace(/[^0-9]/g, '').slice(0, 5); return d ? 'FC-' + d : ''; } return v; }
  errors() {
    const e = {}, g = (k) => this.val(k);
    if (!g('num')) e.num = 'Required'; else if (!/^FC-\\d{5}$/.test(g('num'))) e.num = 'Looks like FC-12345';
    if (!g('email')) e.email = 'Required'; else if (!this.isEmail(g('email'))) e.email = 'Enter a valid email';
    return e;
  }
  lookup() {   // stand-in for GET /api/orders/lookup?num&email (server checks both match)
    const num = this.val('num'), email = this.val('email').toLowerCase(), r = this.st('recent', null), s = this.sample();
    if (r && r.num === num && String(r.email || '').toLowerCase() === email) return r;
    if (num === s.num && email === s.email) return Object.assign({}, s, { at: Date.now() - 30 * 36e5, sample: true, demoStage: 2 });
    return null;
  }
  find() {
    if (this.st('status', 'idle') === 'busy') return;
    const err = this.errors(), F = this.F;
    if (F.some((k) => err[k])) { this.setState({ submitted: true, miss: '' }); this.firstBad(F, err); return; }
    this.setState({ status: 'busy', miss: '' });
    const b = (() => { try { return window.FC_COMMERCE || null; } catch (err) { return null; } })();
    const local = this.lookup();
    if (b && b.lookup && !(local && !local.sample)) {   // live site: GET /api/orders/lookup (number + email must both match)
      const miss = 'We can\u2019t find an order with that number and email. Check your receipt email, or contact us.';
      b.lookup(this.val('num'), this.val('email')).then((o) => {
        if (this._alive === false) return;
        if (o) { this.write('fc.track.v1', { num: this.val('num'), email: this.val('email') }); this.setState({ status: 'idle', order: o }); }
        else this.setState({ status: 'idle', miss });
      }).catch(() => { if (this._alive !== false) this.setState({ status: 'idle', miss: 'Tracking is having a moment. Try again shortly.' }); });
      return;
    }
    this.later(() => {
      const o = this.lookup();
      if (o) { this.write('fc.track.v1', { num: this.val('num'), email: this.val('email') }); this.setState({ status: 'idle', order: o }); }
      else this.setState({ status: 'idle', miss: 'We can’t find an order with that number and email. Check your receipt email, or contact us.' });
    }, 900);
  }
  handlers() {
    if (this._h) return this._h;
    this.F = ['num', 'email'];
    this._h = Object.assign(this.formInit(this.F, (k, v) => this.fmt(k, v)), {
      submit: (e) => { if (e && e.preventDefault) e.preventDefault(); this.find(); },
      formKey: (e) => { const t = e.target; if (e.key === 'Enter' && t && t.tagName === 'INPUT') { e.preventDefault(); this.find(); } },
      useRecent: () => { const r = this.st('recent', null); if (!r) return; this.setState({ f: { num: r.num, email: r.email || '' }, t: {}, submitted: false }); this.later(() => this.find(), 0); },
      reset: () => { this.setState({ order: null, miss: '', submitted: false, t: {} }); if (this._els.num) this._els.num.focus(); },
      resRef: (el) => { this._res = el; }
    });
    return this._h;
  }
  money(n) { return '$' + (Math.round(n * 100) / 100).toFixed(2); }
  addBiz(at, n) { const d = new Date(at); let k = 0; while (k < n) { d.setDate(d.getDate() + 1); const w = d.getDay(); if (w !== 0 && w !== 6) k++; } return d; }
  day(d) { return d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }); }
  stamp(t) { const d = new Date(t); return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) + ', ' + d.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }); }
  stage(o) {   // real build: status comes from the order + carrier webhooks. Here: time since the order.
    if (o.demoStage !== undefined) return o.demoStage;
    const h = (Date.now() - o.at) / 36e5, days = (o.ship && o.ship.days) || [5, 8];
    if (h < 2) return 0; if (h < 20) return 1; return Date.now() < this.addBiz(o.at, days[0]).getTime() ? 2 : 3;
  }
  renderVals() {
    const h = this.handlers(), err = this.errors(), status = this.st('status', 'idle'), o = this.st('order', null), r = this.st('recent', null);
    const v = Object.assign(this.base('TrackOrder'), h, this.formVals(this.F, err), {
      goCls: status === 'busy' ? 'busy' : '', busy: status === 'busy' ? 'true' : 'false', goLabel: status === 'busy' ? 'Finding' : 'Track',
      err: this.st('miss', ''), errCls: this.st('miss', '') ? 'on' : '',
      recentOn: !!r && !o, recentNum: r ? r.num : '', recentDate: r ? new Date(r.at).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) : '',
      idle: !o, found: !!o
    });
    if (!o) return Object.assign(v, { steps: [], events: [], items: [], shipTo: [] });
    const st = this.stage(o), days = (o.ship && o.ship.days) || [5, 8], at = o.at;
    const times = [at, at + 18 * 36e5, at + 28 * 36e5, this.addBiz(at, days[0]).getTime()];
    const labels = ['Confirmed', 'Packed', 'Shipped', 'Delivered'];
    const ev = [
      { title: 'Order confirmed', text: 'Payment received. Your receipt went to ' + (o.email || 'your email') + '.' },
      { title: 'Packed', text: 'Black mailer, parchment tissue, wax seal.' },
      { title: 'Shipped', text: 'Handed to [carrier]. Tracking is live.' },
      { title: 'Delivered', text: 'Left at the delivery address.' }
    ];
    const eta = this.day(this.addBiz(at, days[0])) + ' – ' + this.day(this.addBiz(at, days[1]));
    return Object.assign(v, {
      num: o.num, sample: !!o.sample, statusTitle: ['Order confirmed.', 'Packed.', 'On its way.', 'Delivered.'][st],
      etaLabel: st === 3 ? 'Delivered' : 'Arrives', eta: st === 3 ? this.day(new Date(times[3])) : eta, prog: String(st / 3),
      steps: labels.map((l, i) => ({ label: l, done: i <= st, cls: (i <= st ? 'done' : '') + (i === st ? ' now' : ''), cur: i === st ? 'step' : 'false', when: i <= st ? this.stamp(times[i]) : (i === 3 ? eta : 'Pending') })),
      events: ev.slice(0, st + 1).map((e, i) => Object.assign({ when: this.stamp(times[i]) }, e)).reverse(),
      carrier: st >= 2 ? '[Carrier]' : 'Assigned when it ships', tracking: st >= 2 ? '[Tracking number]' : '—', service: ((o.ship && o.ship.label) || 'Standard') + ' shipping',
      carCls: st >= 2 ? '' : 'off',
      items: (o.items || []).map((b) => ({ name: b.name, img: b.img, qty: String(b.qty), meta: (b.meta ? b.meta.split(' · ').pop() + ' · ' : '') + 'Size ' + b.size })),
      shipTo: (o.shipTo || []).map((x) => ({ t: x }))
    });
  }
}'''

# ====================================================================== 404
NF_CSS = '''
.nf-wall{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 40%}
.nf-shade{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 42%,rgba(11,10,9,.15) 0,rgba(11,10,9,.62) 55%,rgba(11,10,9,.94) 100%),linear-gradient(to bottom,rgba(11,10,9,.85) 0,rgba(11,10,9,0) 22%,rgba(11,10,9,0) 75%,#0B0A09 100%)}
.nf-in{position:relative;z-index:2;display:flex;flex-direction:column;align-items:center;padding:96px 40px 0;text-align:center}
.nf-404{display:flex;align-items:center;gap:22px;font:400 300px/.82 Anton,Impact,sans-serif;color:#E6D7B8;text-shadow:0 8px 0 rgba(0,0,0,.45),0 0 60px rgba(0,0,0,.6)}
.nf-404>span:first-child{transform:rotate(-3deg)}
.nf-404>span:last-child{transform:rotate(2.5deg)}
.nf-holew{position:relative;flex:none;width:190px;height:246px}
.nf-hole{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,#050404 55%,#1A120C 100%);box-shadow:inset 0 0 26px 10px rgba(0,0,0,.95);clip-path:polygon(18% 2%,40% 6%,57% 0,78% 5%,96% 16%,92% 34%,100% 52%,93% 70%,98% 88%,78% 97%,58% 93%,40% 100%,20% 94%,4% 84%,8% 64%,0 46%,6% 26%,2% 10%)}
.nf-rim{position:absolute;left:50%;top:50%;width:230px;height:236px;margin:-118px 0 0 -115px;border-radius:48% 52% 50% 50%;background:radial-gradient(ellipse,#E2788A 0 52%,#C24660 60%,#8E2038 68%,rgba(90,14,30,.75) 73%,rgba(60,8,18,0) 80%);filter:blur(1.5px)}
.nf-ball{position:absolute;left:50%;top:50%;width:200px;height:200px;margin:-100px 0 0 -100px;border-radius:50%;overflow:hidden;background:radial-gradient(circle at 38% 32%,#FFF2F2 0,#FAD0D5 18%,#F2A5B0 40%,#E07487 62%,#B9405A 82%,#6A1426 100%);box-shadow:0 22px 34px rgba(0,0,0,.65),0 0 0 3px rgba(130,22,40,.6),inset -20px -26px 38px rgba(80,8,24,.6),inset 12px 14px 22px rgba(255,230,234,.4);animation:nfThrob 1.5s ease-in-out infinite}
@keyframes nfThrob{0%,100%{transform:scale(1)}10%{transform:scale(1.045)}22%{transform:scale(1)}34%{transform:scale(1.025)}46%{transform:scale(1)}}
.nf-veins{position:absolute;inset:0;width:100%;height:100%}
.nf-iris{position:absolute;left:50%;top:50%;width:70px;height:70px;margin:-35px 0 0 -35px;border-radius:50%;background:radial-gradient(circle,#0B0A09 0 34%,#5A3C06 35%,#E3A51C 48%,#B07A0E 72%,#3A2704 100%);box-shadow:0 0 0 3px rgba(150,30,50,.45),0 0 14px rgba(120,10,30,.55);transition:transform .12s linear}
.nf-pup{position:absolute;left:50%;top:50%;width:30px;height:30px;margin:-15px 0 0 -15px;border-radius:50%;background-color:#050404}
.nf-glint{position:absolute;left:60%;top:20%;width:13px;height:13px;border-radius:50%;background-color:rgba(255,255,255,.85)}
.nf-shine{position:absolute;left:16%;top:9%;width:40%;height:22%;border-radius:50%;background:radial-gradient(ellipse,rgba(255,255,255,.7),rgba(255,255,255,0) 70%);transform:rotate(-26deg);pointer-events:none}
.nf-ball.idle .nf-iris{animation:nfLook 7s var(--sp-out) infinite}
@keyframes nfLook{0%,12%{transform:translate(0,0)}18%,34%{transform:translate(-38px,8px)}40%,56%{transform:translate(36px,-10px)}62%,78%{transform:translate(10px,32px)}84%,100%{transform:translate(0,0)}}
.nf-lid{position:absolute;left:-6px;right:-6px;height:52%;background:linear-gradient(#6A1E2A,#3E0E17);transform:scaleY(0);animation:nfBlink 5.5s infinite}
.nf-lid.t{top:-2px;transform-origin:top;box-shadow:0 3px 0 #D2506A}
.nf-lid.b{bottom:-2px;transform-origin:bottom;box-shadow:0 -3px 0 #D2506A}
@keyframes nfBlink{0%,93%,100%{transform:scaleY(0)}96%{transform:scaleY(1)}}
.nf-h{margin:34px 0 0;font:400 64px/.95 Anton,Impact,sans-serif;text-transform:uppercase}
.nf-p{margin:16px 0 0;font-weight:600;font-size:22px;color:#CFC3A8}
.nf .sp-ctas{justify-content:center}
.m .nf-in{padding:70px 20px 0}
.m .nf-404{gap:10px;font-size:150px}
.m .nf-holew{width:96px;height:124px}
.m .nf-rim{width:118px;height:122px;margin:-61px 0 0 -59px}
.m .nf-ball{width:104px;height:104px;margin:-52px 0 0 -52px;box-shadow:0 12px 20px rgba(0,0,0,.65),0 0 0 2px rgba(130,22,40,.6),inset -10px -14px 20px rgba(80,8,24,.6),inset 6px 8px 12px rgba(255,230,234,.4)}
.m .nf-iris{width:36px;height:36px;margin:-18px 0 0 -18px}
.m .nf-pup{width:16px;height:16px;margin:-8px 0 0 -8px}
.m .nf-glint{width:6px;height:6px}
.m .nf-h{font-size:44px}
.m .nf-p{font-size:19px}
.m .sp-ctas{width:100%}
@keyframes nfLookM{0%,12%{transform:translate(0,0)}18%,34%{transform:translate(-19px,4px)}40%,56%{transform:translate(18px,-5px)}62%,78%{transform:translate(5px,16px)}84%,100%{transform:translate(0,0)}}
.m .nf-ball.idle .nf-iris{animation-name:nfLookM}
'''
NF_T = '''<div class="sp nf {{lay}}" style="width: {{w}}; height: {{h}}" onPointerMove="{{onMove}}" onPointerLeave="{{onLeave}}"><div class="sp-in" style="position: absolute; inset: 0">
<img class="nf-wall" src="''' + WALL + '''" alt="">
<div class="nf-shade" aria-hidden="true"></div>
<div class="nf-in">
<div class="nf-404" aria-hidden="true"><span>4</span><span class="nf-holew"><span class="nf-hole"></span><span class="nf-rim"></span><span class="nf-ball idle" ref="{{ballRef}}"><svg class="nf-veins" viewBox="0 0 200 200" aria-hidden="true"><defs><filter id="nfvb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation=".6"></feGaussianBlur></filter></defs><g filter="url(#nfvb)" fill="none" stroke-linecap="round"><path d="M202.9 104.6L194.0 108.6" stroke="#6E0818" stroke-opacity="0.9" stroke-width="3.17"></path><path d="M194.0 108.6L180.7 115.7" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.54"></path><path d="M175.4 67.3L166.8 73.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.39"></path><path d="M166.8 73.6L156.9 75.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.12"></path><path d="M138.8 51.5L129.8 58.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.61"></path><path d="M129.8 58.1L130.9 74.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M111.8 61.5L107.5 71.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M156.9 75.3L145.5 80.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.89"></path><path d="M180.7 115.7L168.8 124.0" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.03"></path><path d="M168.8 124.0L149.3 137.1" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.62"></path><path d="M149.3 137.1L145.7 123.1" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.30"></path><path d="M201.1 119.5L189.8 123.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="3.00"></path><path d="M189.8 123.2L182.6 115.7" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.40"></path><path d="M156.9 161.9L147.3 155.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.32"></path><path d="M147.3 155.0L130.2 154.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.06"></path><path d="M100.9 162.6L108.0 149.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.58"></path><path d="M108.0 149.0L105.1 137.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M121.5 130.9L115.5 123.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M130.2 154.8L119.5 145.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.84"></path><path d="M93.8 149.5L95.4 141.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.46"></path><path d="M182.6 115.7L168.9 122.7" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.92"></path><path d="M138.8 161.3L137.1 151.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.06"></path><path d="M137.1 151.1L146.6 126.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.84"></path><path d="M128.0 145.7L119.5 137.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.46"></path><path d="M119.5 137.2L115.9 127.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M128.4 114.2L122.1 106.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M146.6 126.6L140.2 120.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.68"></path><path d="M119.6 140.4L108.9 131.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.37"></path><path d="M168.9 122.7L155.5 130.1" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.53"></path><path d="M155.5 130.1L142.0 127.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.23"></path><path d="M142.0 127.9L135.2 115.8" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="0.98"></path><path d="M193.7 142.7L189.2 131.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.44"></path><path d="M189.2 131.9L180.3 124.1" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.95"></path><path d="M154.4 163.8L154.7 145.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.07"></path><path d="M154.7 145.4L147.9 136.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.86"></path><path d="M147.9 136.5L142.8 128.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.69"></path><path d="M151.5 100.3L140.5 93.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.38"></path><path d="M180.3 124.1L170.7 118.0" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.56"></path><path d="M166.0 68.8L156.5 76.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.86"></path><path d="M156.5 76.6L145.2 81.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.69"></path><path d="M145.2 81.1L136.3 81.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.55"></path><path d="M122.5 66.2L120.1 75.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.30"></path><path d="M170.7 118.0L159.0 119.4" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.25"></path><path d="M159.0 119.4L147.4 120.6" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.00"></path><path d="M179.3 165.8L162.1 166.9" stroke="#6E0818" stroke-opacity="0.9" stroke-width="3.46"></path><path d="M162.1 166.9L150.7 159.8" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.77"></path><path d="M107.4 178.1L106.3 170.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.52"></path><path d="M106.3 170.1L100.9 159.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.22"></path><path d="M66.6 148.9L74.0 142.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.67"></path><path d="M74.0 142.1L78.0 134.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.54"></path><path d="M91.9 139.8L100.3 130.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.29"></path><path d="M100.9 159.2L98.9 146.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.97"></path><path d="M122.4 140.7L119.3 131.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.54"></path><path d="M150.7 159.8L151.8 144.9" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.22"></path><path d="M151.8 144.9L150.7 130.6" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.77"></path><path d="M150.7 130.6L143.6 118.3" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.42"></path><path d="M143.6 118.3L133.4 114.5" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.13"></path><path d="M158.0 185.1L145.4 182.6" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.99"></path><path d="M145.4 182.6L127.9 177.0" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.39"></path><path d="M127.9 177.0L120.4 169.5" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.91"></path><path d="M148.6 153.8L144.6 141.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.05"></path><path d="M144.6 141.7L134.1 138.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.84"></path><path d="M113.3 149.4L111.2 136.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.46"></path><path d="M134.1 138.2L124.5 133.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.67"></path><path d="M120.4 169.5L107.6 159.4" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.53"></path><path d="M107.6 159.4L112.2 146.3" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.23"></path><path d="M112.2 146.3L103.3 136.5" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="0.98"></path><path d="M157.8 185.3L156.4 175.4" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.47"></path><path d="M156.4 175.4L156.9 163.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.98"></path><path d="M116.0 183.5L121.3 169.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.09"></path><path d="M121.3 169.3L117.0 157.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.87"></path><path d="M117.0 157.9L119.0 145.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.70"></path><path d="M142.3 124.9L133.5 119.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.38"></path><path d="M156.9 163.2L141.2 160.6" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.58"></path><path d="M108.0 172.9L99.8 161.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.87"></path><path d="M99.8 161.9L98.2 152.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.70"></path><path d="M130.3 143.0L121.9 138.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.38"></path><path d="M121.9 138.4L113.4 128.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M94.7 131.0L97.5 119.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M98.2 152.6L100.5 141.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.56"></path><path d="M82.4 137.8L85.6 128.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.31"></path><path d="M141.2 160.6L125.9 159.6" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.27"></path><path d="M125.9 159.6L116.2 153.3" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.01"></path><path d="M116.2 153.3L101.4 146.7" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="0.81"></path><path d="M109.4 202.6L110.5 189.9" stroke="#6E0818" stroke-opacity="0.9" stroke-width="3.23"></path><path d="M110.5 189.9L109.4 179.0" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.58"></path><path d="M157.5 155.1L153.9 141.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.42"></path><path d="M153.9 141.3L146.5 135.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.14"></path><path d="M131.3 149.2L118.6 143.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.63"></path><path d="M118.6 143.5L118.4 133.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M96.2 138.3L94.9 129.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M146.5 135.1L140.9 123.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.91"></path><path d="M146.6 94.4L136.1 101.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M109.4 179.0L96.5 169.6" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.07"></path><path d="M136.5 159.3L130.9 151.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.14"></path><path d="M130.9 151.6L120.9 143.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.91"></path><path d="M120.9 143.7L112.8 134.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.73"></path><path d="M129.0 122.8L116.6 117.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.40"></path><path d="M96.5 169.6L96.2 160.3" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.65"></path><path d="M96.2 160.3L98.9 149.4" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.32"></path><path d="M98.9 149.4L103.0 138.6" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.06"></path><path d="M84.2 201.8L80.7 192.5" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="3.55"></path><path d="M80.7 192.5L71.8 179.8" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.84"></path><path d="M33.2 151.9L48.5 150.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.56"></path><path d="M48.5 150.1L55.4 144.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.25"></path><path d="M42.9 125.8L53.8 123.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.69"></path><path d="M53.8 123.9L63.6 117.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.55"></path><path d="M59.5 101.8L72.3 100.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.30"></path><path d="M55.4 144.0L64.8 135.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.00"></path><path d="M71.8 179.8L56.9 160.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.27"></path><path d="M35.6 136.5L46.6 136.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.25"></path><path d="M46.6 136.5L64.9 140.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.00"></path><path d="M53.1 125.6L62.4 125.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.55"></path><path d="M62.4 125.1L71.3 117.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M66.3 100.4L79.0 103.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M64.9 140.2L71.8 130.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.80"></path><path d="M60.5 112.1L72.0 108.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.44"></path><path d="M56.9 160.2L62.6 149.1" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.82"></path><path d="M62.6 149.1L65.0 136.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.46"></path><path d="M72.5 199.3L94.6 190.7" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="3.15"></path><path d="M94.6 190.7L94.4 182.6" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.52"></path><path d="M132.8 176.0L135.2 163.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.38"></path><path d="M135.2 163.3L129.7 154.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.11"></path><path d="M154.8 128.7L138.0 131.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.61"></path><path d="M138.0 131.4L123.6 127.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M134.9 110.7L123.4 109.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M129.7 154.3L130.0 141.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.89"></path><path d="M146.4 122.4L139.4 115.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.49"></path><path d="M139.4 115.2L130.2 111.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M132.4 98.2L124.1 100.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M94.4 182.6L92.2 170.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.01"></path><path d="M124.7 166.9L113.0 161.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.11"></path><path d="M113.0 161.8L105.0 150.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.89"></path><path d="M105.0 150.0L111.9 135.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.71"></path><path d="M92.2 170.9L105.1 160.1" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.61"></path><path d="M105.1 160.1L108.0 147.7" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.29"></path><path d="M108.0 147.7L102.2 139.1" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.03"></path><path d="M55.5 192.9L67.6 186.3" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.55"></path><path d="M67.6 186.3L75.4 178.6" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.04"></path><path d="M42.8 159.2L54.7 157.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.12"></path><path d="M54.7 157.7L59.6 148.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.90"></path><path d="M96.3 162.9L89.9 150.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.49"></path><path d="M89.9 150.8L89.0 139.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M74.5 131.7L82.2 122.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M59.6 148.4L64.7 136.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.72"></path><path d="M75.4 178.6L74.1 169.3" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.63"></path><path d="M105.4 173.8L101.5 163.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.90"></path><path d="M101.5 163.6L102.7 152.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.72"></path><path d="M102.7 152.0L102.2 139.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.57"></path><path d="M126.5 130.0L118.9 119.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.32"></path><path d="M74.1 169.3L76.1 158.8" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.31"></path><path d="M76.1 158.8L79.7 151.4" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.04"></path><path d="M41.9 185.0L55.1 183.0" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="3.08"></path><path d="M55.1 183.0L45.2 165.3" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.47"></path><path d="M16.6 117.4L24.9 102.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.36"></path><path d="M24.9 102.5L35.1 105.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.09"></path><path d="M51.4 143.3L65.8 142.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.60"></path><path d="M65.8 142.0L72.6 135.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M60.7 122.0L71.5 115.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M72.6 135.8L81.0 127.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M71.5 116.9L82.6 114.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M35.1 105.0L44.8 101.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.87"></path><path d="M45.2 165.3L44.8 151.0" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.97"></path><path d="M29.3 125.4L36.7 114.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.09"></path><path d="M36.7 114.7L45.7 111.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.87"></path><path d="M45.7 111.2L54.4 105.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.69"></path><path d="M58.8 79.8L69.2 78.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.38"></path><path d="M44.8 151.0L56.4 146.7" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.58"></path><path d="M56.4 146.7L69.4 142.0" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.26"></path><path d="M69.4 142.0L71.9 133.7" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.01"></path><path d="M71.9 133.7L79.2 124.0" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="0.81"></path><path d="M22.8 168.1L24.5 153.3" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="3.18"></path><path d="M24.5 153.3L27.3 141.6" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.54"></path><path d="M17.0 89.1L25.2 92.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.40"></path><path d="M25.2 92.9L34.9 86.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.12"></path><path d="M34.9 86.8L45.2 80.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.90"></path><path d="M43.0 110.8L53.6 117.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.49"></path><path d="M53.6 117.8L67.2 117.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M62.9 102.3L74.9 101.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M27.3 141.6L45.1 149.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.03"></path><path d="M71.7 168.0L64.9 153.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.12"></path><path d="M64.9 153.6L71.9 143.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.90"></path><path d="M100.4 151.8L93.8 141.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.49"></path><path d="M93.8 141.8L98.2 130.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M79.2 122.5L87.4 116.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M71.9 143.5L77.6 133.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.72"></path><path d="M65.1 120.6L70.6 112.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.39"></path><path d="M45.1 149.2L50.5 142.4" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.63"></path><path d="M50.5 142.4L59.1 133.5" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.30"></path><path d="M9.7 149.5L20.8 149.6" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.97"></path><path d="M20.8 149.6L30.6 141.0" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.37"></path><path d="M30.6 141.0L45.6 143.6" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.90"></path><path d="M33.2 120.0L44.0 116.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.04"></path><path d="M44.0 116.2L54.4 104.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.84"></path><path d="M60.2 122.9L67.1 115.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.46"></path><path d="M54.4 104.7L64.8 106.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.67"></path><path d="M66.4 87.6L77.0 94.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.37"></path><path d="M45.6 143.6L61.3 145.2" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.52"></path><path d="M61.3 145.2L69.0 139.5" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.22"></path><path d="M69.0 139.5L76.1 129.5" stroke="#6E0818" stroke-opacity="0.9" stroke-width="0.97"></path><path d="M0.6 127.1L7.6 119.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.75"></path><path d="M7.6 119.9L20.2 128.4" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.20"></path><path d="M16.8 84.0L25.3 93.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.21"></path><path d="M25.3 93.3L34.1 94.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.97"></path><path d="M34.1 94.2L45.5 87.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.77"></path><path d="M20.2 128.4L29.0 119.5" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.76"></path><path d="M29.0 119.5L40.3 119.4" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.41"></path><path d="M40.3 119.4L49.3 111.8" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.13"></path><path d="M-2.8 106.7L8.7 120.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="3.35"></path><path d="M8.7 120.9L21.0 125.5" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.68"></path><path d="M21.0 125.5L28.7 120.5" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.15"></path><path d="M28.7 120.5L46.3 130.0" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.72"></path><path d="M46.3 130.0L53.7 120.5" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.37"></path><path d="M53.7 120.5L62.7 111.8" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.10"></path><path d="M-0.8 78.9L10.3 70.2" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.63"></path><path d="M10.3 70.2L15.9 81.4" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.10"></path><path d="M34.1 44.5L39.9 55.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.16"></path><path d="M39.9 55.9L52.1 55.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.93"></path><path d="M91.7 35.5L91.5 44.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.51"></path><path d="M91.5 44.9L91.0 58.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M69.3 70.1L81.4 76.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M91.0 58.1L88.4 71.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M77.6 78.7L83.5 86.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M52.1 55.9L67.3 53.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.74"></path><path d="M48.0 77.4L59.3 84.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.41"></path><path d="M59.3 84.2L66.4 91.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M72.1 79.2L79.3 85.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M15.9 81.4L24.2 83.0" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.68"></path><path d="M49.7 40.9L55.6 50.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.93"></path><path d="M55.6 50.1L68.5 55.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.74"></path><path d="M50.6 77.0L62.7 75.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.41"></path><path d="M62.7 75.4L74.6 81.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M68.3 101.5L80.9 99.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M68.5 55.5L70.8 70.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.59"></path><path d="M24.2 83.0L35.7 90.6" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.35"></path><path d="M35.7 90.6L46.4 88.4" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.08"></path><path d="M46.4 88.4L56.8 94.3" stroke="#6E0818" stroke-opacity="0.9" stroke-width="0.86"></path><path d="M56.8 94.3L68.4 92.3" stroke="#6E0818" stroke-opacity="0.9" stroke-width="0.69"></path><path d="M12.6 45.5L22.6 46.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="3.20"></path><path d="M22.6 46.9L30.0 53.3" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.56"></path><path d="M18.0 81.0L26.5 88.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.41"></path><path d="M26.5 88.9L35.4 87.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.13"></path><path d="M41.1 129.3L46.7 117.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.62"></path><path d="M46.7 117.4L57.0 112.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M55.8 92.5L64.5 93.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M57.0 112.6L66.6 106.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M71.4 118.5L82.0 111.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M35.4 87.8L49.9 82.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.90"></path><path d="M72.4 54.6L85.7 57.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M85.7 57.5L90.5 65.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M104.5 64.8L102.9 75.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M30.0 53.3L33.3 72.1" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.05"></path><path d="M27.8 97.6L37.3 98.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.13"></path><path d="M37.3 98.1L46.9 102.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.90"></path><path d="M54.8 127.9L63.1 124.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M63.1 124.6L68.2 113.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M46.9 102.6L59.2 94.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.72"></path><path d="M69.6 72.4L74.4 82.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.40"></path><path d="M33.3 72.1L44.9 69.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.64"></path><path d="M44.9 69.2L50.3 80.4" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.31"></path><path d="M15.8 40.7L26.2 46.1" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="3.06"></path><path d="M26.2 46.1L39.6 48.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.45"></path><path d="M39.6 48.2L44.5 58.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.96"></path><path d="M32.4 83.6L42.0 94.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.08"></path><path d="M42.0 94.0L50.7 101.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.86"></path><path d="M50.7 101.0L61.5 112.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.69"></path><path d="M59.7 95.2L72.0 99.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.38"></path><path d="M44.5 58.2L53.0 66.5" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.57"></path><path d="M53.0 66.5L60.4 71.3" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.26"></path><path d="M60.4 71.3L67.7 75.6" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.00"></path><path d="M26.9 27.5L32.5 34.2" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.47"></path><path d="M32.5 34.2L34.8 46.3" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.98"></path><path d="M19.5 74.4L27.9 88.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.09"></path><path d="M27.9 88.8L39.0 88.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.87"></path><path d="M39.0 88.9L50.8 85.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.70"></path><path d="M50.9 115.1L63.2 113.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.38"></path><path d="M34.8 46.3L41.3 56.3" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.58"></path><path d="M26.9 95.1L35.4 101.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.87"></path><path d="M35.4 101.8L44.1 109.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.70"></path><path d="M48.1 77.5L56.8 84.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.38"></path><path d="M56.8 84.0L68.4 87.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M65.9 100.9L76.2 101.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M44.1 109.1L51.6 103.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.56"></path><path d="M56.5 121.4L67.1 116.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.31"></path><path d="M41.3 56.3L53.3 59.4" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.27"></path><path d="M53.3 59.4L65.5 64.9" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.01"></path><path d="M65.5 64.9L73.4 75.4" stroke="#6E0818" stroke-opacity="0.9" stroke-width="0.81"></path><path d="M59.5 5.3L69.9 9.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="3.10"></path><path d="M69.9 9.9L73.1 19.5" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.48"></path><path d="M46.9 33.8L45.1 51.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.36"></path><path d="M45.1 51.6L56.0 55.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.09"></path><path d="M82.6 39.6L88.2 47.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.60"></path><path d="M88.2 47.4L94.6 59.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M121.1 64.6L118.6 78.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M56.0 55.0L61.2 62.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.87"></path><path d="M73.1 19.5L80.8 30.8" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.98"></path><path d="M56.6 42.7L62.1 52.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.09"></path><path d="M62.1 52.2L68.6 62.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.87"></path><path d="M68.6 62.2L80.5 67.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.70"></path><path d="M80.8 30.8L73.8 42.6" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.59"></path><path d="M73.8 42.6L82.2 53.1" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.27"></path><path d="M82.2 53.1L86.5 61.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.02"></path><path d="M86.0 -2.0L78.5 7.5" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.64"></path><path d="M78.5 7.5L83.3 18.6" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.11"></path><path d="M114.4 18.1L114.4 26.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.16"></path><path d="M114.4 26.8L106.9 35.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.93"></path><path d="M141.6 50.6L133.1 56.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.51"></path><path d="M133.1 56.9L129.2 69.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M106.9 35.8L111.8 47.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.74"></path><path d="M135.7 59.9L121.7 63.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.41"></path><path d="M121.7 63.3L113.6 73.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M126.7 86.7L115.1 87.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M83.3 18.6L84.9 30.0" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.69"></path><path d="M114.7 29.9L114.0 39.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.93"></path><path d="M114.0 39.6L115.7 50.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.74"></path><path d="M87.5 49.1L85.5 60.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.41"></path><path d="M85.5 60.3L87.8 72.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M75.8 82.7L85.1 88.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M115.7 50.0L104.2 58.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.59"></path><path d="M127.5 68.3L120.2 76.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.33"></path><path d="M84.9 30.0L84.3 40.0" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.35"></path><path d="M84.3 40.0L90.7 49.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.08"></path><path d="M96.1 -2.9L93.4 7.5" stroke="#6E0818" stroke-opacity="0.9" stroke-width="3.18"></path><path d="M93.4 7.5L87.5 18.9" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.54"></path><path d="M132.0 24.4L141.7 39.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.40"></path><path d="M141.7 39.8L136.8 47.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.12"></path><path d="M162.2 83.0L150.3 84.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.62"></path><path d="M150.3 84.0L141.5 85.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M129.2 67.2L118.4 74.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M141.5 85.7L133.3 86.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M136.8 47.0L136.7 60.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.89"></path><path d="M153.3 91.4L144.2 93.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.49"></path><path d="M144.2 93.3L133.2 90.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M124.4 75.6L116.3 83.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M87.5 18.9L103.7 28.4" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.03"></path><path d="M103.7 28.4L109.6 38.2" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.63"></path><path d="M109.6 38.2L93.9 48.0" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.30"></path><path d="M93.9 48.0L95.2 58.5" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.04"></path><path d="M120.3 -1.0L125.6 10.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.80"></path><path d="M125.6 10.2L117.4 20.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.24"></path><path d="M82.2 21.0L72.8 34.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.23"></path><path d="M72.8 34.9L75.5 46.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.98"></path><path d="M58.2 58.4L64.6 63.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.54"></path><path d="M64.6 63.4L66.4 76.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M76.6 66.5L80.7 78.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M75.5 46.4L80.4 56.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.79"></path><path d="M117.4 20.9L115.9 33.0" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.79"></path><path d="M76.2 35.4L86.6 42.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.98"></path><path d="M86.6 42.2L85.9 53.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.79"></path><path d="M85.9 53.3L78.8 69.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.63"></path><path d="M66.9 82.3L75.6 87.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.35"></path><path d="M115.9 33.0L109.2 44.4" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.43"></path><path d="M109.2 44.4L106.8 56.7" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.15"></path><path d="M106.8 56.7L105.5 65.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="0.92"></path><path d="M132.0 2.1L134.8 15.8" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.91"></path><path d="M134.8 15.8L142.8 29.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.33"></path><path d="M105.4 18.1L113.2 31.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.28"></path><path d="M113.2 31.0L111.6 39.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.03"></path><path d="M111.6 39.7L118.6 54.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.82"></path><path d="M133.8 64.8L126.9 73.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.45"></path><path d="M142.8 29.9L138.8 40.6" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.87"></path><path d="M165.7 73.1L157.5 78.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.03"></path><path d="M157.5 78.9L150.7 86.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.82"></path><path d="M136.1 61.9L130.8 70.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.45"></path><path d="M130.8 70.4L125.7 78.4" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M112.3 68.8L108.9 80.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M150.7 86.3L141.0 90.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.66"></path><path d="M138.8 40.6L124.3 43.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.49"></path><path d="M124.3 43.9L118.0 54.1" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.19"></path><path d="M170.0 24.4L159.3 26.6" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.74"></path><path d="M159.3 26.6L153.2 32.1" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.20"></path><path d="M153.2 32.1L139.7 32.6" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.76"></path><path d="M139.7 32.6L135.6 42.9" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.41"></path><path d="M135.6 42.9L137.8 54.4" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.12"></path><path d="M137.8 54.4L137.1 69.0" stroke="#6E0818" stroke-opacity="0.9" stroke-width="0.90"></path><path d="M184.0 40.4L168.8 36.8" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="3.51"></path><path d="M168.8 36.8L160.7 46.0" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.81"></path><path d="M132.1 25.4L128.4 36.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.55"></path><path d="M128.4 36.1L122.6 44.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.24"></path><path d="M82.9 42.6L88.6 52.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.68"></path><path d="M88.6 52.5L91.2 60.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.54"></path><path d="M122.6 44.5L121.3 52.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.99"></path><path d="M139.4 66.2L125.8 65.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.54"></path><path d="M125.8 65.3L112.7 72.1" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.50"></path><path d="M121.9 78.6L115.7 88.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.28"></path><path d="M160.7 46.0L168.7 77.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.25"></path><path d="M171.0 114.2L161.5 112.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.24"></path><path d="M161.5 112.5L152.0 110.3" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.99"></path><path d="M152.0 110.3L143.9 108.7" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.79"></path><path d="M135.1 127.8L129.0 114.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.44"></path><path d="M168.7 77.2L152.1 68.4" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.80"></path><path d="M152.1 68.4L136.5 64.0" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.44"></path><path d="M136.5 64.0L122.2 67.5" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.15"></path><path d="M200.5 77.3L189.4 82.6" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.98"></path><path d="M189.4 82.6L180.9 91.3" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="2.39"></path><path d="M180.9 91.3L171.9 92.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.91"></path><path d="M171.9 92.9L161.2 96.2" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.53"></path><path d="M161.2 96.2L149.8 98.9" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="1.22"></path><path d="M149.8 98.9L137.2 108.7" stroke="#9E0F26" stroke-opacity="0.9" stroke-width="0.98"></path><path d="M199.5 73.4L190.0 78.6" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.58"></path><path d="M190.0 78.6L178.5 81.9" stroke="#6E0818" stroke-opacity="0.9" stroke-width="2.06"></path><path d="M177.3 122.7L165.7 118.9" stroke="#C42A42" stroke-opacity="0.7" stroke-width="1.13"></path><path d="M165.7 118.9L154.6 115.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.91"></path><path d="M154.6 115.5L144.3 109.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.73"></path><path d="M140.5 79.9L133.7 86.6" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.40"></path><path d="M178.5 81.9L170.1 88.3" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.65"></path><path d="M152.8 52.5L144.2 59.2" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.91"></path><path d="M144.2 59.2L140.4 72.8" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.73"></path><path d="M126.7 59.3L124.8 70.0" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.40"></path><path d="M140.4 72.8L132.9 79.5" stroke="#C42A42" stroke-opacity="0.7" stroke-width="0.58"></path><path d="M170.1 88.3L160.9 90.8" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.32"></path><path d="M160.9 90.8L148.4 89.9" stroke="#6E0818" stroke-opacity="0.9" stroke-width="1.06"></path><path d="M148.4 89.9L139.9 90.8" stroke="#6E0818" stroke-opacity="0.9" stroke-width="0.84"></path></g></svg><span class="nf-iris" ref="{{irisRef}}"><span class="nf-pup"></span><span class="nf-glint"></span></span><span class="nf-shine"></span><span class="nf-lid t"></span><span class="nf-lid b"></span></span></span><span>4</span></div>
<h1 class="nf-h"><span class="sr">404. </span>Nothing here but the walls.</h1>
<p class="nf-p">This page moved, or it never existed.</p>
<div class="sp-ctas"><a class="sp-b1" href="{{productHref}}">Shop Drop 01</a><a class="sp-b2" href="{{homeHref}}">Back home</a></div>
</div>
</div></div>'''
NF_JS = '''class Component extends DCLogic {
__COMMON__
  componentDidMount() { this._alive = true; }
  componentWillUnmount() { this.clearTimers(); if (this._raf) cancelAnimationFrame(this._raf); }
  // the eye follows the pointer: positions are written straight to the iris (no re-render), once per frame
  aim() {
    this._raf = 0;
    const iris = this._iris, ball = this._ball, pt = this._pt;
    if (!iris || !ball || !pt) return;
    const r = ball.getBoundingClientRect(), dx = pt.x - (r.left + r.width / 2), dy = pt.y - (r.top + r.height / 2), d = Math.hypot(dx, dy) || 1;
    const k = Math.min(1, d / 360), max = r.width * 0.22;
    iris.style.transform = 'translate(' + (dx / d * max * k).toFixed(1) + 'px,' + (dy / d * max * k * 0.85).toFixed(1) + 'px)';
  }
  handlers() {
    if (this._h) return this._h;
    this._h = {
      onMove: (e) => {
        this._pt = { x: e.clientX, y: e.clientY };
        if (this._ball) this._ball.classList.remove('idle');
        if (!this._raf) this._raf = requestAnimationFrame(() => this.aim());
        if (this._idleT) clearTimeout(this._idleT);
        this._idleT = this.later(() => { if (this._iris) this._iris.style.transform = ''; if (this._ball) this._ball.classList.add('idle'); }, 2600);
      },
      onLeave: () => { if (this._idleT) clearTimeout(this._idleT); this._idleT = this.later(() => { if (this._iris) this._iris.style.transform = ''; if (this._ball) this._ball.classList.add('idle'); }, 600); },
      irisRef: (el) => { this._iris = el; }, ballRef: (el) => { this._ball = el; }
    };
    return this._h;
  }
  renderVals() { return Object.assign(this.base('NotFound'), this.handlers()); }
}'''

COMPONENTS = [
    ('About', 'About', ABOUT_CSS, ABOUT_T, ABOUT_JS),
    ('SizeGuide', 'Size guide', SG_CSS, SG_T, SG_JS.replace('__DATA__', json.dumps(SG_DATA, ensure_ascii=False))),
    ('Help', 'Help — FAQ, shipping, returns', HP_CSS, HP_T, HP_JS.replace('__FAQ__', json.dumps([{'t': t, 'q': q, 'a': a, 'link': l} for t, q, a, l in FAQ], ensure_ascii=False)).replace('__TOPICS__', json.dumps([{'id': i, 'label': l} for i, l in TOPICS]))),
    ('Contact', 'Contact', CT_CSS, CT_T, CT_JS),
    ('TrackOrder', 'Track your order', TR_CSS, TR_T, TR_JS.replace('__SAMPLE__', json.dumps(co.SAMPLE_ORDER, ensure_ascii=False))),
    ('NotFound', '404 — Page not found', NF_CSS, NF_T, NF_JS),
]
PAGE_TITLES = {'About': 'About', 'SizeGuide': 'Size guide', 'Help': 'Help', 'Contact': 'Contact', 'TrackOrder': 'Track your order', 'NotFound': '404'}
PAGE_FILES = {'About': 'AboutPage', 'SizeGuide': 'SizeGuidePage', 'Help': 'HelpPage', 'Contact': 'ContactPage', 'TrackOrder': 'TrackOrderPage', 'NotFound': 'NotFoundPage'}


def build():
    for name, title, css, tpl, js in COMPONENTS:
        doc(name, title, css, tpl, js)


if __name__ == '__main__':
    build(); print('ok')
