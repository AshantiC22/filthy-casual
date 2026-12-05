"""SiteFooter.dc.html — the closing section (stateful: newsletter form, mobile accordions, back to top)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gifting import GIFT_CSS
P = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'canvas'), '')
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Anton&amp;family=Ultra&amp;family=Barlow+Condensed:wght@600;700;800&amp;family=Courier+Prime:wght@400;700&amp;display=swap" rel="stylesheet">'
PAPER = '/_blob/efc3fc7402b92a4ff5ca1d65d00517f6'
EDGE = '/_blob/6814b11300f1c491beda6b9c5fb7cf1b'
LOGO = '/_blob/779f18fb7fa68f8cac575eb21e5b6f13'
FOOT_H, FOOT_MH = 640, 1320

CSS = '''.ft{position:relative;font-family:'Barlow Condensed',sans-serif;color:#0B0A09;background-color:#0B0A09}
.ft a{color:inherit;text-decoration:none}
.ft-paper{position:absolute;left:0;right:0;bottom:0;background-color:#E6D7B8;background-image:url(''' + PAPER + ''');box-shadow:inset 0 0 140px rgba(96,62,22,.32),inset 0 30px 40px -30px rgba(60,38,14,.35)}
.ft-edge{position:absolute;left:0;right:0;top:-14px;height:18px;background:url(''' + EDGE + ''') repeat-x;background-size:640px 18px;transform:scaleY(-1)}
.ft-h{margin:0 0 14px;font-family:'Anton',sans-serif;font-weight:400;font-size:17px;line-height:1;letter-spacing:.05em;text-transform:uppercase;color:#0B0A09}
.ft-links{list-style:none;margin:0;padding:0}
.ft-links a{display:inline-block;font-weight:600;font-size:18px;line-height:1.15;padding:6px 0;color:#3A322A;transition:color .15s}
.ft-links a:hover{color:#9E1F19;animation:ftjit .09s steps(2) 4}
.ft-links a:focus-visible,.ft-soc a:focus-visible,.ft-legal a:focus-visible,.ft-top:focus-visible{outline:2px solid #9E1F19;outline-offset:3px}
.ft-soon{margin-left:6px;font:700 9.5px/1 'Courier Prime',monospace;letter-spacing:.12em;text-transform:uppercase;color:#9E1F19;vertical-align:2px}
@keyframes ftjit{0%{transform:translate(0,0)}50%{transform:translate(-1px,1px) rotate(-1.2deg)}100%{transform:translate(1px,-1px) rotate(.8deg)}}
.fcard{position:relative;display:flex;flex-direction:column;background-color:#0B0A09;box-shadow:0 2px 0 rgba(0,0,0,.18);transition:transform .4s cubic-bezier(.2,.9,.3,1.25),box-shadow .4s}
.fcard:hover,.fcard:focus-visible{transform:translateY(-5px) rotate(-.5deg);box-shadow:0 16px 26px rgba(40,24,8,.32)}
.fcard:focus-visible{outline:2px solid #9E1F19;outline-offset:3px}
.fcard-top{flex:1;display:flex;align-items:center;justify-content:center;background-image:radial-gradient(ellipse at 50% 40%,rgba(227,165,28,.12),rgba(227,165,28,0) 65%)}
.fcard-lab{display:flex;align-items:flex-end;justify-content:space-between;gap:10px;box-sizing:border-box;padding:14px 16px 15px;background-color:#D6C49D;background-image:url(''' + PAPER + ''');background-blend-mode:multiply;font-weight:700;font-size:17px;line-height:1.1;color:#0B0A09}
.fcard-lab svg{flex:none;transition:transform .35s cubic-bezier(.2,.9,.3,1.3)}
.fcard:hover .fcard-lab svg{transform:translateX(4px)}
.fcard .seal{transition:transform .5s cubic-bezier(.2,.9,.3,1.4)}
.fcard:hover .seal{transform:rotate(-14deg) scale(1.08)}
.fcard .flogo{width:62%;height:auto;transition:transform .4s cubic-bezier(.2,.9,.3,1.3)}
.fcard:hover .flogo{transform:rotate(-3deg) scale(1.05)}
.fcard:hover .rn-lid,.fcard:focus-visible .rn-lid{animation:none;transform:translateY(-104%)}
.fcard:hover .rn-pup{transform:scale(1.4)}
.fcard:hover .rn-veins{opacity:1}
.fcard:hover .rn-look{animation:rnwander 2.6s ease-in-out infinite}
.ft-news h3{margin:0;font-family:'Anton',sans-serif;font-weight:400;font-size:26px;line-height:1;letter-spacing:.01em;text-transform:uppercase}
.ft-news p{margin:6px 0 0;font:600 16px/1.35 'Barlow Condensed',sans-serif;color:#4E453B}
.ft-form{display:flex;gap:8px;margin-top:14px}
.ft-in{flex:1;min-width:0;height:48px;box-sizing:border-box;padding:0 14px;border:2px solid #0B0A09;background-color:rgba(255,255,255,.35);color:#0B0A09;font:600 17px/1 'Barlow Condensed',sans-serif;letter-spacing:.02em;outline:none;border-radius:0;transition:border-color .15s,background-color .15s,box-shadow .15s}
.ft-in::placeholder{color:#7A6F60;font-weight:400}
.ft-in:focus{background-color:rgba(255,255,255,.6);box-shadow:4px 4px 0 #0B0A09}
.ft-in.bad{border-color:#B3241B;box-shadow:4px 4px 0 #B3241B;animation:ftshake .32s}
@keyframes ftshake{0%,100%{transform:translateX(0)}25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}
.ft-in.bad.b2{animation-name:ftshake2}
@keyframes ftshake2{0%,100%{transform:translateX(0)}25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}
.ft-btn{position:relative;flex:none;height:48px;padding:0 24px;border:2px solid #0B0A09;background-color:#0B0A09;color:#E6D7B8;font:800 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.08em;text-transform:uppercase;cursor:pointer;transition:background-color .15s,color .15s,transform .12s}
.ft-btn:hover{background-color:#E3A51C;color:#0B0A09}
.ft-btn:active{transform:translate(2px,2px)}
.ft-btn:focus-visible{outline:2px solid #9E1F19;outline-offset:3px}
.ft-btn[disabled]{cursor:progress;background-color:#3A322A;border-color:#3A322A;color:#E6D7B8}
.ft-spin{display:inline-block;width:12px;height:12px;margin-right:8px;border:2px solid rgba(230,215,184,.35);border-top-color:#E6D7B8;border-radius:50%;vertical-align:-1px;animation:ftspin .7s linear infinite}
@keyframes ftspin{to{transform:rotate(360deg)}}
.ft-msg{margin-top:8px;min-height:16px;font:700 14px/1.3 'Barlow Condensed',sans-serif;letter-spacing:.03em}
.ft-msg.err{color:#B3241B}
.ft-done{display:flex;align-items:center;gap:12px;margin-top:14px;height:48px;padding:0 14px;background-color:#0B0A09;color:#E6D7B8;font:800 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.06em;text-transform:uppercase;animation:ftin .5s cubic-bezier(.2,.9,.3,1.2)}
.ft-done svg{color:#E3A51C;flex:none}
.ft-done span{font:600 14px/1.2 'Barlow Condensed',sans-serif;letter-spacing:.02em;text-transform:none;color:#CFC3A8}
@keyframes ftin{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.ft-rule{height:0;border-top:1.5px dashed rgba(11,10,9,.35)}
.ft-pay{display:flex;flex-wrap:wrap;gap:6px}
.ft-pay span{display:inline-flex;align-items:center;height:28px;padding:0 10px;background-color:#0B0A09;color:#E6D7B8;font:700 10.5px/1 'Courier Prime',monospace;letter-spacing:.1em;text-transform:uppercase}
.ft-soc{display:flex;flex-wrap:wrap;gap:6px 18px}
.ft-soc a{display:inline-flex;align-items:center;gap:5px;font-weight:800;font-size:16px;letter-spacing:.07em;text-transform:uppercase;transition:color .15s}
.ft-soc a svg{transition:transform .25s cubic-bezier(.2,.9,.3,1.3)}
.ft-soc a:hover{color:#9E1F19}
.ft-soc a:hover svg{transform:translate(2px,-2px)}
.ft-legal{display:flex;flex-wrap:wrap;align-items:center;gap:6px 18px;font:600 14px/1.3 'Barlow Condensed',sans-serif;letter-spacing:.03em;color:#4E453B}
.ft-legal a{text-decoration:underline;text-decoration-color:rgba(11,10,9,.3);text-underline-offset:3px}
.ft-legal a:hover{color:#9E1F19;text-decoration-color:#9E1F19}
.ft-top{display:inline-flex;align-items:center;gap:8px;height:40px;padding:0 4px;border:0;background:transparent;color:#0B0A09;font:800 15px/1 'Barlow Condensed',sans-serif;letter-spacing:.08em;text-transform:uppercase;cursor:pointer}
.ft-top svg{transition:transform .3s cubic-bezier(.2,.9,.3,1.3)}
.ft-top:hover{color:#9E1F19}
.ft-top:hover svg{transform:translateY(-3px)}
.ft-flag{border:1px dashed #C42E25;color:#C42E25;font:700 10px/1 'Courier Prime',monospace;letter-spacing:.12em;text-transform:uppercase;padding:6px 8px 5px;white-space:nowrap}
.ft-rows{display:flex;flex-direction:column;gap:8px}
.ft-rows .fcard{flex-direction:row}
.ft-rows .fcard-top{flex:none;width:76px}
.ft-rows .fcard-lab{flex:1;align-items:center;font-size:17px;padding:0 14px}
.ft-rows .fcard:hover,.ft-rows .fcard:focus-visible{transform:translateX(3px)}
.ft-rows .flogo{width:64px}
.ft-acc{border-bottom:1.5px dashed rgba(11,10,9,.3)}
.ft-acc button{display:flex;align-items:center;justify-content:space-between;width:100%;height:56px;padding:0;border:0;background:transparent;color:#0B0A09;font-family:'Anton',sans-serif;font-size:18px;letter-spacing:.05em;text-transform:uppercase;cursor:pointer}
.ft-acc button svg{transition:transform .35s cubic-bezier(.2,.9,.3,1.2)}
.ft-acc.open button svg{transform:rotate(45deg)}
.ft-acc button:focus-visible{outline:2px solid #9E1F19;outline-offset:2px}
.ft-panel{display:grid;grid-template-rows:0fr;transition:grid-template-rows .45s cubic-bezier(.2,.9,.25,1)}
.ft-acc.open .ft-panel{grid-template-rows:1fr}
.ft-panel>div{overflow:hidden}
.ft-panel ul{padding-bottom:12px}
@media (prefers-reduced-motion:reduce){.ft *{animation:none!important;transition:none!important}}'''

ARR = '<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
OUT = '<svg width="12" height="12" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
UP = '<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V6M6 11l6-6 6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
CHECK = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 12.5 9.5 17.5 19.5 6.5" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
PLUS = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"></path></svg>'
PCT = '''<svg class="seal" width="{s}" height="{s}" viewBox="0 0 48 48" aria-hidden="true"><path d="M24 3.5c3 0 4.2 2.3 6.8 3 2.8.8 5.3-.6 7.3 1.5 2 2 .8 4.6 1.6 7.2.8 2.7 3.6 3.9 3.6 6.8s-2.6 4.3-3.4 7c-.8 2.6.5 5.3-1.5 7.3s-4.7.7-7.3 1.5c-2.7.8-3.9 3.7-6.9 3.7s-4.2-2.8-6.9-3.6c-2.6-.8-5.4.5-7.4-1.5s-.6-4.7-1.4-7.3C5.7 28.4 3 27.2 3 24.2s2.8-4.1 3.6-6.8c.8-2.6-.5-5.3 1.5-7.3s4.7-.7 7.3-1.5C18.1 7.8 21 3.5 24 3.5Z" fill="#B3241B" stroke="#0B0A09" stroke-width="1.6"></path><circle cx="24" cy="24.2" r="13.2" fill="none" stroke="#7E120D" stroke-width="2"></circle><path d="M15.5 16.5c3-2.6 7-3.6 10.6-2.8" stroke="#E8574C" stroke-width="1.6" stroke-linecap="round" fill="none" opacity=".8"></path><text x="24" y="30" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="15" fill="#F2E6CC" letter-spacing=".5">FC</text></svg>'''
EYE = '''<span class="rn-eye" aria-hidden="true" style="width: {s}px; height: {s}px"><span class="rn-sock"></span><span class="rn-ball"><span class="rn-veins"></span><span class="rn-look"><span class="rn-iris ir-c"></span><span class="rn-pup"></span></span><span class="rn-glint"></span><span class="rn-lid"></span></span><span class="rn-ring"></span></span>'''

def cards(w, h, s):
    return f'''<a class="fcard" href="#" style="width: {w}px; height: {h}px"><span class="fcard-top"><img class="flogo" src="{LOGO}" alt="FILTHY CASUAL logo"></span><span class="fcard-lab">Blog{ARR}</span></a>
<a class="fcard" href="#" style="width: {w}px; height: {h}px"><span class="fcard-top">{PCT.format(s=s)}</span><span class="fcard-lab">Limited drops{ARR}</span></a>
<a class="fcard" href="#" style="width: {w}px; height: {h}px"><span class="fcard-top">{EYE.format(s=s + 14)}</span><span class="fcard-lab">The Universe — coming soon{ARR}</span></a>'''

NEWS = '''<div class="ft-news">
<h3>Early access</h3>
<p>New drops and restocks before anyone else.</p>
<sc-if value="{{notDone}}" hint-placeholder-val="{{ true }}">
<form class="ft-form" novalidate onSubmit="{{submit}}">
<label class="sr" for="{{inId}}">Email address</label>
<input id="{{inId}}" class="ft-in {{inCls}}" type="email" inputMode="email" autoComplete="email" placeholder="you@email.com" value="{{email}}" onChange="{{onEmail}}" onKeyDown="{{emailKey}}" aria-invalid="{{bad}}" aria-describedby="{{msgId}}">
<button class="ft-btn" type="button" onClick="{{submit}}" disabled="{{sending}}"><sc-if value="{{sending}}" hint-placeholder-val="{{ false }}"><span class="ft-spin" aria-hidden="true"></span>Sending</sc-if><sc-if value="{{notSending}}" hint-placeholder-val="{{ true }}">Sign up</sc-if></button>
</form>
<div id="{{msgId}}" class="ft-msg {{msgCls}}" role="status" aria-live="polite">{{msg}}</div>
</sc-if>
<sc-if value="{{done}}" hint-placeholder-val="{{ false }}">
<div class="ft-done" role="status">''' + CHECK + '''<div>You’re on the list<br><span>We’ll email {{doneTo}} before the next drop.</span></div></div>
</sc-if>
</div>'''

PAY = '<div class="ft-pay" aria-label="Payment methods accepted"><span>Visa</span><span>Mastercard</span><span>Amex</span><span>PayPal</span><span>Apple Pay</span><span>Klarna</span><span>Afterpay</span></div>'
SOC = '<nav class="ft-soc" aria-label="Social"><a href="#">Instagram' + OUT + '</a><a href="#">TikTok' + OUT + '</a><a href="#">YouTube' + OUT + '</a><a href="#">X' + OUT + '</a><a href="#">Discord' + OUT + '</a></nav>'
LEGAL = '<div class="ft-legal"><span>© 2026 FILTHY CASUAL</span><a href="#">Terms</a><a href="#">Privacy</a><a href="#">Cookie settings</a></div>'
TOP = '<button class="ft-top" type="button" onClick="{{toTop}}">Back to top' + UP + '</button>'

COLS = '''<sc-for list="{{cols}}" as="c" hint-placeholder-count="3">
<nav aria-label="{{c.title}}" style="width: {{c.w}}">
<h4 class="ft-h">{{c.title}}</h4>
<ul class="ft-links"><sc-for list="{{c.links}}" as="l" hint-placeholder-count="6"><li><a href="{{l.href}}">{{l.t}}<sc-if value="{{l.soon}}" hint-placeholder-val="{{ false }}"><span class="ft-soon">Soon</span></sc-if></a></li></sc-for></ul>
</nav>
</sc-for>'''

ACC = '''<sc-for list="{{cols}}" as="c" hint-placeholder-count="3">
<div class="ft-acc {{c.cls}}">
<button type="button" aria-expanded="{{c.open}}" aria-controls="{{c.pid}}" onClick="{{c.toggle}}">{{c.title}}''' + PLUS + '''</button>
<div id="{{c.pid}}" class="ft-panel"><div><ul class="ft-links"><sc-for list="{{c.links}}" as="l" hint-placeholder-count="6"><li><a href="{{l.href}}">{{l.t}}<sc-if value="{{l.soon}}" hint-placeholder-val="{{ false }}"><span class="ft-soon">Soon</span></sc-if></a></li></sc-for></ul></div></div>
</div>
</sc-for>'''

DESKTOP = f'''<sc-if value="{{{{desktop}}}}" hint-placeholder-val="{{{{ true }}}}">
<div class="ft-paper" style="top: 22px"><div class="ft-edge"></div></div>
<div class="fc-rv" style="position: absolute; left: 64px; top: 84px; display: flex; gap: 24px">
{COLS}
</div>
<div class="fc-rv d1" style="position: absolute; left: 816px; top: 80px; width: 560px">
<h4 class="ft-h" style="font-size: 22px; margin-bottom: 16px">More about FILTHY CASUAL</h4>
<div style="display: flex; gap: 12px">
{cards(178, 196, 46)}
</div>
<div style="margin-top: 30px">{NEWS}</div>
</div>
<div class="ft-rule" style="position: absolute; left: 64px; right: 64px; top: 498px"></div>
<div style="position: absolute; left: 64px; right: 64px; top: 520px; display: flex; align-items: center; justify-content: space-between">
{PAY}
{SOC}
</div>
<div style="position: absolute; left: 64px; right: 64px; top: 580px; display: flex; align-items: center; justify-content: space-between; gap: 20px">
<div style="display: flex; align-items: center; gap: 18px">{LEGAL}<span class="ft-flag">&#9888; Placeholder — links + legal copy</span></div>
{TOP}
</div>
</sc-if>'''

MOBILE = f'''<sc-if value="{{{{mobile}}}}" hint-placeholder-val="{{{{ false }}}}">
<div class="ft-paper" style="top: 18px"><div class="ft-edge"></div></div>
<div class="fc-rv" style="position: absolute; left: 20px; right: 20px; top: 54px">
{NEWS}
<h4 class="ft-h" style="margin-top: 34px">More about FILTHY CASUAL</h4>
<div class="ft-rows">
{cards(350, 64, 30)}
</div>
<div style="margin-top: 26px; border-top: 1.5px dashed rgba(11,10,9,.3)">
{ACC}
</div>
<div style="margin-top: 28px; display: flex; flex-direction: column; gap: 18px">
{SOC}
{PAY}
<div class="ft-rule"></div>
{LEGAL}
<div style="display: flex; align-items: center; justify-content: space-between"><span class="ft-flag">&#9888; Placeholder</span>{TOP}</div>
</div>
</sc-if>'''

JS = r'''class Component extends DCLogic {
  isMobile() { return (this.props.layout ?? 'desktop') === 'mobile'; }
  st(k, d) { const s = this.state; return s && s[k] !== undefined ? s[k] : d; }
  componentDidMount() { this._alive = true; this._timers = new Set(); }
  componentWillUnmount() { this._alive = false; this._timers.forEach((t) => clearTimeout(t)); this._timers.clear(); }
  later(fn, ms) { const id = setTimeout(() => { this._timers.delete(id); if (this._alive) fn(); }, ms); this._timers.add(id); return id; }
  get LINKS() { return { 'FAQ': 'HelpPage', 'Track your order': 'TrackOrderPage', 'Delivery information': 'HelpPage', 'Returns policy': 'HelpPage', 'Make a return': 'ContactPage', 'Orders': 'TrackOrderPage', 'Size guide': 'SizeGuidePage', 'Contact us': 'ContactPage', 'About us': 'AboutPage', 'Collections': 'ShopPage', 'Streetwear': 'ShopPage', 'Gym wear': 'ShopPage', 'The Rip Set': 'ShopPage', 'Limited drops': 'ShopPage' }; }
  columns() {
    return [
      { id: 'help', title: 'Help', w: '210px', links: ['FAQ', 'Track your order', 'Delivery information', 'Returns policy', 'Make a return', 'Orders', 'Size guide', 'Contact us'] },
      { id: 'account', title: 'My account', w: '170px', links: ['Login', 'Register', 'Wishlist'] },
      { id: 'pages', title: 'Pages', w: '260px', links: ['About us', 'Collections', 'Streetwear', 'Gym wear', 'The Universe|soon', 'Limited drops', 'Refer a friend', 'Accessibility statement'] }
    ];
  }
  handlers() {
    if (this._h) return this._h;
    const valid = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim());
    this._h = {
      onEmail: (e) => {
        const email = e.target.value;
        // clear the error as soon as the address becomes valid
        this.setState({ email, status: this.st('status', 'idle') === 'error' && valid(email) ? 'idle' : this.st('status', 'idle') });
      },
      submit: (e) => {
        e.preventDefault();
        if (this.st('status', 'idle') === 'sending') return;
        const email = this.st('email', '');
        if (!valid(email)) { this.setState({ status: 'error', shake: this.st('shake', 0) + 1 }); return; }
        this.setState({ status: 'sending' });
        // stand-in for the real signup request; the page's store persists the result
        this.later(() => {
          this.setState({ status: 'done' });
          if (typeof this.props.onSubscribe === 'function') this.props.onSubscribe(email.trim());
        }, 1100);
      },
      emailKey: (e) => { if (e.key === 'Enter') this._h.submit(e); },
      toTop: () => {
        const se = document.scrollingElement || document.documentElement;
        if (se) se.scrollTo({ top: 0, behavior: 'smooth' });
        if (window.parent && window.parent !== window) { try { window.scrollTo({ top: 0, behavior: 'smooth' }); } catch (err) {} }
      }
    };
    return this._h;
  }
  renderVals() {
    const m = this.isMobile(), h = this.handlers();
    const saved = typeof this.props.subscribed === 'string' ? this.props.subscribed : '';
    const local = this.st('status', 'idle');
    const status = local === 'idle' && saved ? 'done' : local;
    const email = local === 'idle' && saved ? saved : this.st('email', ''), open = this.st('open', m ? 'help' : null);
    const cols = this.columns().map((c) => ({
      title: c.title, w: c.w, pid: 'ft-p-' + c.id,
      links: c.links.map((l) => { const [t, f] = l.split('|'), to = this.LINKS[t]; return { t, soon: f === 'soon', href: to ? to + (this.isMobile() ? 'Mobile' : '') + '.dc.html' : '#' }; }),
      open: open === c.id, cls: open === c.id ? 'open' : '',
      toggle: () => this.setState({ open: open === c.id ? null : c.id })
    }));
    const err = status === 'error';
    return Object.assign({}, h, {
      desktop: !m, mobile: m, cols,
      w: m ? '390px' : '1440px', hgt: m ? '__MH__px' : '__H__px',
      email, inId: m ? 'ft-email-m' : 'ft-email', msgId: m ? 'ft-msg-m' : 'ft-msg',
      inCls: err ? (this.st('shake', 0) % 2 ? 'bad' : 'bad b2') : '', bad: err,
      // re-keying the class restarts the shake animation on every failed attempt
      msg: err ? 'That email looks off. Check it and try again.' : '', msgCls: err ? 'err' : '',
      sending: status === 'sending', notSending: status !== 'sending',
      done: status === 'done', notDone: status !== 'done', doneTo: email.trim()
    });
  }
}'''

def build():
    css = GIFT_CSS + '\n' + CSS + '\n.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}'
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Site footer</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONTS}
<style>
body{{margin:0;background:#0B0A09}}
{css}
</style>
</helmet>
<footer class="ft" style="width: {{{{w}}}}; height: {{{{hgt}}}}">
{DESKTOP}
{MOBILE}
</footer>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"layout":{{"editor":"enum","options":["desktop","mobile"],"default":"desktop"}},"onSubscribe":{{"editor":null}},"subscribed":{{"editor":null}},"$preview":{{"width":1440,"height":{FOOT_H}}}}}'>
{JS.replace('__MH__', str(FOOT_MH)).replace('__H__', str(FOOT_H))}
</script>
</body>
</html>
'''
    open(P + 'SiteFooter.dc.html', 'w').write(html)

def wrapper(title, w, h, layout):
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
<dc-import name="SiteFooter" layout="{layout}" hint-size="{w}px,{h}px"></dc-import>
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
def import_block(layout, store=False):
    w, h = (1440, FOOT_H) if layout == 'desktop' else (390, FOOT_MH)
    hooks = ' on-subscribe="{{storeSub}}" subscribed="{{subscribed}}"' if store else ''
    return f'<dc-import name="SiteFooter" layout="{layout}"{hooks} hint-size="{w}px,{h}px"></dc-import>'

if __name__ == '__main__':
    build()
    open(P + 'Footer.dc.html', 'w').write(wrapper('Footer', 1440, FOOT_H, 'desktop'))
    open(P + 'FooterMobile.dc.html', 'w').write(wrapper('Footer (mobile)', 390, FOOT_MH, 'mobile'))
    print('ok')
