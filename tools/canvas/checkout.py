"""Checkout.dc.html + OrderConfirmed.dc.html — the bag -> pay -> order-confirmed flow (stateful, wired to the same browser store as the bag).

Real build: Stripe Checkout Sessions with ui_mode "elements" (Payment Element + Address Element + Express Checkout Element),
styled with Stripe's Appearance API so the fields match this design. Tax = Stripe Tax; shipping rates + promo codes live on the session.
"""
import os
import sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import store, footer
P = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'canvas'), '')
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Anton&amp;family=Barlow+Condensed:wght@500;600;700;800&amp;family=Courier+Prime:wght@400;700&amp;display=swap" rel="stylesheet">'
B = '/_blob/'
PAPER, LOGO = store.PAPER, footer.LOGO
SEAL = footer.PCT

# board sizes (measured in the preview, then fixed here)
CO_H, CO_MH = 2250, 2410
OC_H, OC_MH = 1200, 2040

SAMPLE_BAG = [
    {'id': 'sig-tee-black', 'name': 'Signature Tee', 'meta': 'Oversized fit · Black', 'size': 'L', 'img': B + '995eb9c774b99341bbccb9cec398632d', 'price': 26, 'qty': 1},
    {'id': 'sig-cutoff-coffee', 'name': 'Signature Cutoff', 'meta': 'Regular fit · Coffee', 'size': 'M', 'img': B + 'a6a2cb0170b38cae4758fd95205a0207', 'price': 24, 'qty': 1},
]
SAMPLE_ORDER = {
    'v': 1, 'num': 'FC-48213', 'items': SAMPLE_BAG,
    'totals': {'sub': 50, 'disc': 0, 'ship': 6, 'tax': 4.13, 'total': 60.13}, 'promo': '',
    'email': 'you@email.com', 'first': '', 'shipTo': ['Your Name', '123 Main Street', 'City, ST 00000'],
    'ship': {'id': 'std', 'label': 'Standard', 'days': [5, 8]}, 'paid': 'Visa ending 4242',
}
STATES = [('AL', 'Alabama'), ('AK', 'Alaska'), ('AZ', 'Arizona'), ('AR', 'Arkansas'), ('CA', 'California'), ('CO', 'Colorado'), ('CT', 'Connecticut'), ('DE', 'Delaware'), ('DC', 'District of Columbia'), ('FL', 'Florida'), ('GA', 'Georgia'), ('HI', 'Hawaii'), ('ID', 'Idaho'), ('IL', 'Illinois'), ('IN', 'Indiana'), ('IA', 'Iowa'), ('KS', 'Kansas'), ('KY', 'Kentucky'), ('LA', 'Louisiana'), ('ME', 'Maine'), ('MD', 'Maryland'), ('MA', 'Massachusetts'), ('MI', 'Michigan'), ('MN', 'Minnesota'), ('MS', 'Mississippi'), ('MO', 'Missouri'), ('MT', 'Montana'), ('NE', 'Nebraska'), ('NV', 'Nevada'), ('NH', 'New Hampshire'), ('NJ', 'New Jersey'), ('NM', 'New Mexico'), ('NY', 'New York'), ('NC', 'North Carolina'), ('ND', 'North Dakota'), ('OH', 'Ohio'), ('OK', 'Oklahoma'), ('OR', 'Oregon'), ('PA', 'Pennsylvania'), ('RI', 'Rhode Island'), ('SC', 'South Carolina'), ('SD', 'South Dakota'), ('TN', 'Tennessee'), ('TX', 'Texas'), ('UT', 'Utah'), ('VT', 'Vermont'), ('VA', 'Virginia'), ('WA', 'Washington'), ('WV', 'West Virginia'), ('WI', 'Wisconsin'), ('WY', 'Wyoming')]

LOCK = '<svg width="15" height="15" viewBox="0 0 24 24" aria-hidden="true"><rect x="4.5" y="10.5" width="15" height="10.5" fill="none" stroke="currentColor" stroke-width="2.2"></rect><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3" fill="none" stroke="currentColor" stroke-width="2.2"></path></svg>'
CHEV_L = '<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.6"></path></svg>'
CHEV_D = '<svg class="chev" width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 9l7 7 7-7" fill="none" stroke="currentColor" stroke-width="2.6"></path></svg>'
TICK = '<svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 12.5l5 5 10-11" fill="none" stroke="currentColor" stroke-width="3"></path></svg>'
XS = '<svg width="12" height="12" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" fill="none" stroke="currentColor" stroke-width="3"></path></svg>'


def torn_bottom(seed=11, n=46):
    r = np.random.default_rng(seed)
    ys = np.clip(94 + np.cumsum(r.normal(0, .9, n)) * .5, 90, 99.5)
    pts = ','.join(f'{x:.2f}% {y:.1f}%' for x, y in zip(np.linspace(100, 0, n), ys))
    return f'polygon(0 0,100% 0,{pts})'


def torn_zig(n=36):
    """receipt tear: small saw-tooth along the bottom"""
    pts = []
    for i in range(n + 1):
        x = 100 - i * 100 / n
        pts.append(f'{x:.2f}% {"100%" if i % 2 == 0 else "calc(100% - 9px)"}')
    return 'polygon(0 0,100% 0,' + ','.join(pts) + ')'


# ---------------------------------------------------------------- shared: slim checkout header + policy footer
HEAD_CSS = '''.ch{position:absolute;left:0;right:0;top:0;height:126px;z-index:20;pointer-events:none}
.ch>*{pointer-events:auto}
.ch-strip{position:absolute;left:0;right:0;top:0;height:92px;background-color:#E6D7B8;background-image:url(''' + PAPER + ''');box-shadow:inset 0 0 90px rgba(96,62,22,.28);clip-path:''' + torn_bottom() + '''}
.ch-logo{position:absolute;left:50%;top:6px;width:120px;transform:translateX(-50%) rotate(-2deg);display:block}
.ch-logo img{display:block;width:100%;height:auto;filter:drop-shadow(0 6px 8px rgba(0,0,0,.35))}
.ch-tape{position:absolute;z-index:2;width:46px;height:16px;background-color:rgba(226,211,170,.86);box-shadow:0 1px 2px rgba(0,0,0,.18);clip-path:polygon(3% 8%,97% 0,100% 88%,94% 100%,6% 92%,0 20%)}
.ch-tape.t1{left:-10px;top:12px;transform:rotate(-28deg)}
.ch-tape.t2{right:-12px;top:14px;transform:rotate(24deg)}
.ch-back,.ch-secure{position:absolute;top:30px;display:flex;align-items:center;gap:8px;margin:0;font:700 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#0B0A09;text-decoration:none}
.ch-back{left:48px;transition:color .15s}
.ch-back svg{transition:transform .25s var(--co-spring)}
.ch-back:hover{color:#B3241B}
.ch-back:hover svg{transform:translateX(-3px)}
.ch-back:focus-visible,.ch-logo:focus-visible{outline:2px solid #B3241B;outline-offset:4px}
.ch-secure{right:48px}
.m .ch{height:96px}
.m .ch-strip{height:64px}
.m .ch-logo{width:78px;top:4px}
.m .ch-tape{width:32px;height:12px}
.m .ch-back{left:10px;top:16px;width:44px;height:30px;justify-content:center}
.m .ch-back span,.m .ch-secure span{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.m .ch-secure{right:18px;top:24px}
.cf{position:absolute;bottom:0;display:flex;align-items:center;justify-content:space-between;gap:16px;box-sizing:border-box;padding:26px 0 30px;border-top:1px solid rgba(230,215,184,.14);font-weight:600;font-size:15px;letter-spacing:.04em;color:#8F8676}
.cf nav{display:flex;gap:20px;flex-wrap:wrap}
.cf a{color:#CFC3A8;text-decoration:none;transition:color .15s}
.cf a:hover{color:#E3A51C}
.cf a:focus-visible{outline:2px solid #E3A51C;outline-offset:3px}
.cf p{margin:0}
.m .cf{left:20px;right:20px;flex-direction:column;align-items:flex-start;gap:12px;padding:22px 0 26px}
.m .cf{font-size:14px}
.m .cf nav{gap:14px}
.sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap;border:0}
'''


def header(back=True):
    b = ('<a class="ch-back" href="{{shopHref}}">' + CHEV_L + '<span>Keep shopping</span></a>') if back else ''
    sec = ('<p class="ch-secure">' + LOCK + '<span>Secure checkout</span></p>') if back else ''
    return ('<header class="ch"><div class="ch-strip" aria-hidden="true"></div>' + b +
            '<a class="ch-logo" href="{{homeHref}}" aria-label="FILTHY CASUAL home"><span class="ch-tape t1" aria-hidden="true"></span><span class="ch-tape t2" aria-hidden="true"></span><img src="' + LOGO + '" alt=""></a>' + sec + '</header>')


FOOT = '<footer class="cf" style="{{footPos}}"><nav aria-label="Policies"><a href="{{helpHref}}">Shipping</a><a href="{{helpHref}}">Returns</a><a href="#">Privacy</a><a href="#">Terms</a><a href="{{contactHref}}">Contact</a></nav><p>&#169; 2026 FILTHY CASUAL</p></footer>'


def page(title, template, js, props, w, h):
    assert "'" not in props
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
{template}
<script type="text/x-dc" data-dc-script data-props='{props}'>
{js}
</script>
</body>
</html>
'''


def wrap_mobile(title, name, h):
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
<div style="position: relative; width: 390px; height: {h}px; overflow: hidden; background-color: #0B0A09">
<dc-import name="{name}" layout="mobile" hint-size="390px,{h}px"></dc-import>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":390,"height":{h}}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {{}};
  }}
}}
</script>
</body>
</html>
'''


# ---------------------------------------------------------------- checkout
def field(k, label, typ='text', ac='', im='', ph='', extra=''):
    a = f' autoComplete="{ac}"' if ac else ''
    a += f' inputMode="{im}"' if im else ''
    a += f' placeholder="{ph}"' if ph else ''
    return (f'<div class="cx-f {{{{{k}_cls}}}}"{extra}><label class="cx-l" for="cx-{k}-{{{{sx}}}}">{label}<em id="cx-{k}-e{{{{sx}}}}">{{{{{k}_err}}}}</em></label>'
            f'<input id="cx-{k}-{{{{sx}}}}" class="cx-in" type="{typ}" name="{k}"{a} value="{{{{{k}_v}}}}" onChange="{{{{{k}_on}}}}" onBlur="{{{{{k}_blur}}}}" ref="{{{{{k}_ref}}}}" aria-invalid="{{{{{k}_inv}}}}" aria-describedby="cx-{k}-e{{{{sx}}}}"></div>')


STATE_SEL = ('<div class="cx-f {{state_cls}}"><label class="cx-l" for="cx-state-{{sx}}">State<em id="cx-state-e{{sx}}">{{state_err}}</em></label><span class="cx-sel">'
             '<select id="cx-state-{{sx}}" class="cx-in" name="state" autoComplete="address-level1" value="{{state_v}}" onChange="{{state_on}}" onBlur="{{state_blur}}" ref="{{state_ref}}" aria-invalid="{{state_inv}}" aria-describedby="cx-state-e{{sx}}">'
             '<option value="">Select</option>' + ''.join(f'<option value="{c}">{n}</option>' for c, n in STATES) + '</select>' + CHEV_D + '</span></div>')
COUNTRY = ('<div class="cx-f"><label class="cx-l" for="cx-country-{{sx}}">Country</label><span class="cx-sel"><select id="cx-country-{{sx}}" class="cx-in" name="country" autoComplete="country"><option value="US">United States</option></select>' + CHEV_D + '</span></div>')

CO_CSS = '''.co{--co-out:cubic-bezier(.2,.9,.25,1);--co-spring:cubic-bezier(.3,1.5,.5,1);position:relative;overflow:hidden;background-color:#0B0A09;color:#E6D7B8;font-family:'Barlow Condensed',sans-serif}
.co *,.co *::before,.co *::after{box-sizing:border-box}
''' + HEAD_CSS + '''
.cx{position:absolute;left:120px;top:150px;width:640px;margin:0}
.cx-t{margin:0;font:400 64px/.95 Anton,Impact,sans-serif;text-transform:uppercase;letter-spacing:.005em}
.cx-flag{margin:16px 0 0;max-width:600px;border:1px dashed #C42E25;color:#E0574D;font:700 10.5px/1.5 'Courier Prime',monospace;letter-spacing:.08em;text-transform:uppercase;padding:7px 9px 6px}
.cx-cap{margin:34px 0 12px;font-weight:700;font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:#8F8676}
.cx-exb{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.cx-wal{position:relative;height:54px;border:1px solid rgba(230,215,184,.32);background-color:#141210;color:#E6D7B8;font:800 18px/1 'Barlow Condensed',sans-serif;letter-spacing:.04em;cursor:pointer;transition:background-color .18s,border-color .18s,color .18s,transform .12s}
.cx-wal:hover{background-color:#E6D7B8;border-color:#E6D7B8;color:#0B0A09}
.cx-wal:active{transform:translate(2px,2px)}
.cx-wal:focus-visible,.cx-pay:focus-visible,.cx-tab:focus-visible{outline:2px solid #E3A51C;outline-offset:3px}
.cx-wal.busy{color:transparent;background-color:#E6D7B8}
.cx-wal.busy .cx-spin{display:block;border-color:rgba(11,10,9,.25);border-top-color:#0B0A09}
.cx-or{display:flex;align-items:center;gap:16px;margin:28px 0 0;font-weight:700;font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:#8F8676}
.cx-or::before,.cx-or::after{content:"";flex:1;height:1px;background-color:rgba(230,215,184,.16)}
.cx-sec{margin-top:44px}
.cx-h{display:flex;align-items:baseline;gap:14px;margin:0 0 18px;font:400 30px/1 Anton,Impact,sans-serif;text-transform:uppercase}
.cx-h span{font:800 15px/1 'Barlow Condensed',sans-serif;letter-spacing:.12em;color:#E3A51C}
.cx-row{display:grid;gap:14px;margin-top:14px}
.cx-row.c2{grid-template-columns:repeat(2,minmax(0,1fr))}
.cx-row.c3{grid-template-columns:1.35fr 1fr .8fr}
.cx-f{position:relative;min-width:0}
.cx-l{display:flex;justify-content:flex-start;align-items:baseline;gap:8px;margin-bottom:7px;font-weight:700;font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:#CFC3A8;white-space:nowrap}
.cx-l i{margin-left:6px;font-style:normal;font-weight:600;letter-spacing:.04em;text-transform:none;color:#8F8676}
.cx-l em{margin-left:auto;font-style:normal;font-weight:700;letter-spacing:.04em;text-transform:none;font-size:14px;color:#E0574D;overflow:hidden;text-overflow:ellipsis}
.cx-in{display:block;width:100%;height:54px;margin:0;padding:0 16px;border:1px solid rgba(230,215,184,.24);border-radius:0;background-color:#141210;color:#E6D7B8;font:600 19px/1 'Barlow Condensed',sans-serif;letter-spacing:.02em;outline:none;appearance:none;-webkit-appearance:none;transition:border-color .15s,box-shadow .15s,background-color .15s}
.cx-in::placeholder{color:#5E574C}
.cx-in:hover{border-color:rgba(230,215,184,.42)}
.cx-in:focus{border-color:#E3A51C;box-shadow:0 0 0 1px #E3A51C;background-color:#181613}
.cx-f.bad .cx-in{border-color:#C42E25;box-shadow:0 0 0 1px #C42E25}
.cx-sel{position:relative;display:block}
.cx-sel .chev{position:absolute;right:16px;top:20px;color:#CFC3A8;pointer-events:none}
.cx-sel select{padding-right:40px;cursor:pointer}
.cx-sel option{background-color:#141210;color:#E6D7B8}
.cx-note{margin:8px 0 0;font-weight:600;font-size:15px;color:#8F8676}
.cx-check{display:inline-flex;align-items:center;gap:12px;margin-top:16px;font-weight:600;font-size:17px;color:#CFC3A8;cursor:pointer}
.cx-check input{position:absolute;opacity:0;width:1px;height:1px}
.cx-check .box{display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;border:1.5px solid rgba(230,215,184,.5);color:#0B0A09;transition:background-color .15s,border-color .15s}
.cx-check .box svg{transform:scale(0);transition:transform .25s var(--co-spring)}
.cx-check input:checked+.box{background-color:#E3A51C;border-color:#E3A51C}
.cx-check input:checked+.box svg{transform:scale(1)}
.cx-check input:focus-visible+.box{outline:2px solid #E3A51C;outline-offset:3px}
.cx-on-list{display:inline-flex;align-items:center;gap:10px;margin:16px 0 0;font-weight:600;font-size:17px;color:#CFC3A8}
.cx-on-list svg{color:#E3A51C}
.cx-ship{margin:0;padding:0;border:0;display:grid;gap:10px}
.cx-rad{position:relative;display:grid;grid-template-columns:24px 1fr auto;align-items:center;gap:14px;height:76px;padding:0 20px;border:1px solid rgba(230,215,184,.24);background-color:#141210;cursor:pointer;transition:border-color .18s,background-color .18s}
.cx-rad:hover{border-color:rgba(230,215,184,.45)}
.cx-rad input{position:absolute;opacity:0;width:1px;height:1px}
.cx-rad .dot{width:20px;height:20px;border:1.5px solid rgba(230,215,184,.55);display:flex;align-items:center;justify-content:center}
.cx-rad .dot::after{content:"";width:10px;height:10px;background-color:#E3A51C;transform:scale(0);transition:transform .25s var(--co-spring)}
.cx-rad.on{border-color:#E6D7B8;background-color:#191714;box-shadow:inset 3px 0 0 #E3A51C}
.cx-rad.on .dot{border-color:#E3A51C}
.cx-rad.on .dot::after{transform:scale(1)}
.cx-rad input:focus-visible~.dot{outline:2px solid #E3A51C;outline-offset:3px}
.cx-rad b{display:block;font-weight:800;font-size:19px;letter-spacing:.03em;text-transform:uppercase}
.cx-rad small{display:block;margin-top:3px;font-weight:600;font-size:15px;color:#8F8676}
.cx-rad .p{font-weight:800;font-size:19px}
.cx-rad .p.free{color:#E3A51C}
.cx-sec-note{display:flex;align-items:center;gap:8px;margin:-6px 0 16px;font-weight:600;font-size:15px;color:#8F8676}
.cx-tabs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border:1px solid rgba(230,215,184,.24);border-bottom:0}
.cx-tab{position:relative;height:54px;border:0;border-right:1px solid rgba(230,215,184,.24);background-color:#0F0E0C;color:#8F8676;font:800 17px/1 'Barlow Condensed',sans-serif;letter-spacing:.08em;text-transform:uppercase;cursor:pointer;transition:color .15s,background-color .15s}
.cx-tab:last-child{border-right:0}
.cx-tab:hover{color:#E6D7B8}
.cx-tab.on{background-color:#141210;color:#E6D7B8}
.cx-tab.on::after{content:"";position:absolute;left:0;right:0;top:0;height:3px;background-color:#E3A51C}
.cx-panel{height:212px;padding:22px 20px;border:1px solid rgba(230,215,184,.24);background-color:#141210}
.cx-panel .cx-in{background-color:#0E0D0B}
.cx-panel .cx-row:first-child{margin-top:0}
.cx-card{position:relative}
.cx-brand{position:absolute;right:12px;bottom:15px;font:700 10px/1 'Courier Prime',monospace;letter-spacing:.12em;text-transform:uppercase;color:#0B0A09;background-color:#E6D7B8;padding:5px 6px 4px}
.cx-brand.off{display:none}
.cx-alt{display:flex;flex-direction:column;justify-content:center;height:100%}
.cx-demo{height:auto;padding:22px 24px;border:2px dashed #B3241B}
.cx-alt b{font:400 30px/1.05 Anton,Impact,sans-serif;text-transform:uppercase}
.cx-alt p{margin:12px 0 0;max-width:460px;font-weight:600;font-size:17px;line-height:1.35;color:#CFC3A8}
.cx-alert{min-height:24px;margin:30px 0 10px;font-weight:700;font-size:17px;color:#E0574D;visibility:hidden}
.cx-alert.on{visibility:visible}
.cx-pay{position:relative;display:flex;align-items:center;justify-content:center;gap:12px;width:100%;height:68px;border:0;background-color:#E6D7B8;color:#0B0A09;font:800 22px/1 'Barlow Condensed',sans-serif;letter-spacing:.09em;text-transform:uppercase;cursor:pointer;transition:background-color .15s,transform .12s}
.cx-pay:hover{background-color:#E3A51C}
.cx-pay:active{transform:translate(2px,2px)}
.cx-pay.busy{cursor:progress;background-color:#E6D7B8}
.cx-pay.done{background-color:#E3A51C}
.cx-pay.shA{animation:cxshA .42s var(--co-out)}
.cx-pay.shB{animation:cxshB .42s var(--co-out)}
@keyframes cxshA{20%{transform:translateX(-7px)}45%{transform:translateX(6px)}70%{transform:translateX(-3px)}100%{transform:none}}
@keyframes cxshB{20%{transform:translateX(-7px)}45%{transform:translateX(6px)}70%{transform:translateX(-3px)}100%{transform:none}}
.cx-spin{display:none;width:20px;height:20px;border:2.5px solid rgba(11,10,9,.25);border-top-color:#0B0A09;border-radius:50%;animation:cxspin .7s linear infinite}
.cx-wal .cx-spin{position:absolute;left:50%;top:50%;margin:-10px 0 0 -10px}
.cx-pay.busy .cx-spin{display:block}
@keyframes cxspin{to{transform:rotate(360deg)}}
.cx-legal{margin:14px 0 0;font-weight:600;font-size:15px;color:#8F8676}
.cx-legal a{color:#CFC3A8}
.cx-go{display:inline-flex;align-items:center;gap:8px;margin-top:12px;font-weight:800;font-size:17px;letter-spacing:.08em;text-transform:uppercase;color:#E3A51C;text-decoration:none;visibility:hidden}
.cx-go.on{visibility:visible}
.cx-stripe{min-height:150px;margin-top:4px}
.co-side{position:absolute;top:118px;right:0;bottom:0;width:560px;z-index:5;background-color:#E6D7B8;background-image:url(''' + PAPER + ''');box-shadow:inset 0 0 120px rgba(96,62,22,.3);color:#0B0A09;clip-path:''' + store.torn_left(9) + ''';outline:none}
.cs-in{position:sticky;top:0;padding:52px 80px 48px 64px}
.cs-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:22px}
.cs-head h2{margin:0;font:400 30px/1 Anton,Impact,sans-serif;text-transform:uppercase}
.cs-head h2 span{font:700 18px/1 'Barlow Condensed',sans-serif;color:#6E6456}
.cs-tag{font:700 10px/1 'Courier Prime',monospace;letter-spacing:.12em;text-transform:uppercase;color:#B3241B;border:1px solid rgba(179,36,27,.55);padding:5px 6px 4px}
.cs-list{margin:0;padding:0;list-style:none}
.cs-item{display:grid;grid-template-columns:72px 1fr auto;gap:16px;align-items:center;padding:12px 0}
.cs-thumb{position:relative;display:block;width:72px;height:90px;background-color:#D3C3A0;outline:1px solid rgba(11,10,9,.85);outline-offset:-1px}
.cs-thumb img{display:block;width:100%;height:100%;object-fit:cover}
.cs-thumb b{position:absolute;top:-9px;right:-9px;min-width:24px;height:24px;display:flex;align-items:center;justify-content:center;padding:0 6px;background-color:#0B0A09;color:#E6D7B8;font:800 14px/1 'Barlow Condensed',sans-serif}
.cs-name{display:block;font-weight:800;font-size:19px;line-height:1.1;text-transform:uppercase;letter-spacing:.02em}
.cs-meta{display:block;margin-top:4px;font-weight:600;font-size:16px;color:#5E5547}
.cs-price{font-weight:800;font-size:19px}
.cs-rule{height:0;margin:18px 0;border-top:1.5px dashed rgba(11,10,9,.38)}
.cs-promo{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px}
.cs-pin{width:100%;min-width:0;height:50px;margin:0;padding:0 14px;border:1.5px solid #0B0A09;border-radius:0;background-color:rgba(255,250,238,.45);color:#0B0A09;font:700 18px/1 'Barlow Condensed',sans-serif;letter-spacing:.08em;text-transform:uppercase;outline:none}
.cs-pin::placeholder{color:#7A705F;letter-spacing:.04em}
.cs-pin:focus{box-shadow:0 0 0 2px #E3A51C}
.cs-apply{height:50px;padding:0 22px;border:0;background-color:#0B0A09;color:#E6D7B8;font:800 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;text-transform:uppercase;cursor:pointer;transition:background-color .15s,color .15s,transform .12s}
.cs-apply:hover{background-color:#B3241B}
.cs-apply:active{transform:translate(2px,2px)}
.cs-apply:focus-visible,.cs-chip button:focus-visible{outline:2px solid #B3241B;outline-offset:3px}
.cs-perr{min-height:20px;margin:6px 0 0;font-weight:700;font-size:15px;color:#B3241B}
.cs-chip{display:inline-flex;align-items:center;gap:10px;height:40px;padding:0 6px 0 14px;background-color:#0B0A09;color:#E6D7B8;font:800 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;text-transform:uppercase}
.cs-chip button{display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border:0;background:transparent;color:#E6D7B8;cursor:pointer}
.cs-chip button:hover{color:#E3A51C}
.cs-free{margin-top:8px}
.cs-free p{margin:0 0 8px;font-weight:700;font-size:16px}
.cs-track{display:block;height:6px;background-color:rgba(11,10,9,.16)}
.cs-track span{display:block;height:100%;background-color:#0B0A09;transition:width .6s var(--co-out)}
.cs-tot{margin:0}
.cs-tot div{display:flex;justify-content:space-between;padding:6px 0;font-weight:700;font-size:18px}
.cs-tot dt{color:#4A4237}
.cs-tot dd{margin:0}
.cs-tot dd.mute{color:#7A705F;font-weight:600}
.cs-tot dd.disc{color:#B3241B}
.cs-total{display:flex;justify-content:space-between;align-items:flex-end;margin-top:10px;padding-top:16px;border-top:2px solid #0B0A09}
.cs-total>span:first-child{font-weight:800;font-size:20px;letter-spacing:.08em;text-transform:uppercase;padding-bottom:6px}
.cs-total b{font:400 44px/1 Anton,Impact,sans-serif}
.cs-total small{margin-right:10px;font-weight:700;font-size:14px;letter-spacing:.1em;color:#6E6456}
.cs-trust{margin:18px 0 0;font-weight:600;font-size:15px;color:#5E5547}
.co-bar{display:none}
.co-scrim{display:none}
.cx-empty{position:absolute;left:120px;top:190px}
.cx-empty p{margin:14px 0 28px;font-weight:600;font-size:20px;color:#CFC3A8}
.cx-empty a{display:inline-flex;align-items:center;height:60px;padding:0 34px;background-color:#E6D7B8;color:#0B0A09;font:800 19px/1 'Barlow Condensed',sans-serif;letter-spacing:.09em;text-transform:uppercase;text-decoration:none;transition:background-color .15s}
.cx-empty a:hover{background-color:#E3A51C}
.d .cf{left:120px;width:640px}
/* ---- mobile */
.m .cx{position:relative;left:auto;top:auto;width:auto;padding:24px 20px 0}
.m .cx-t{font-size:46px}
.m .cx-flag{font-size:10px}
.m .cx-cap{margin-top:26px}
.m .cx-wal{height:50px;font-size:16px}
.m .cx-sec{margin-top:38px}
.m .cx-h{font-size:27px}
.m .cx-row.c3{grid-template-columns:repeat(2,minmax(0,1fr))}
.m .cx-row.c3>:first-child{grid-column:1 / -1}
.m .cx-rad{height:72px;padding:0 16px;gap:12px}
.m .cx-rad b{font-size:18px}
.m .cx-tab{font-size:15px;letter-spacing:.06em}
.m .cx-panel{height:236px;padding:18px 16px}
.m .cx-alt b{font-size:26px}
.m .cx-pay{height:64px;font-size:20px}
.m .co-bar{position:relative;z-index:12;display:flex;align-items:center;justify-content:space-between;width:100%;height:58px;margin-top:96px;padding:0 20px;border:0;border-bottom:1px solid rgba(11,10,9,.25);background-color:#D9C8A3;background-image:url(''' + PAPER + ''');background-blend-mode:multiply;color:#0B0A09;font:800 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;text-transform:uppercase;cursor:pointer}
.m .co-bar .l{display:inline-flex;align-items:center;gap:8px}
.m .co-bar .chev{transition:transform .3s var(--co-out)}
.m .co-bar[aria-expanded="true"] .chev{transform:rotate(180deg)}
.m .co-bar b{font:400 24px/1 Anton,Impact,sans-serif;letter-spacing:.01em}
.m .co-bar:focus-visible{outline:2px solid #B3241B;outline-offset:-4px}
.m .co-scrim{display:block;position:absolute;left:0;right:0;top:154px;bottom:0;z-index:10;background-color:rgba(11,10,9,.66);visibility:hidden;transition:visibility 0s .4s}
.m .co-scrim.open{visibility:visible;transition:visibility 0s}
.m .co-side{top:154px;left:0;right:0;bottom:auto;width:auto;z-index:11;clip-path:'''  + torn_zig(30) + ''';transform:translateY(-14px);visibility:hidden;transition:transform .4s var(--co-out),visibility 0s .4s}
.m .co-side.open{transform:none;visibility:visible;transition:transform .4s var(--co-out),visibility 0s}
.m .cs-in{position:relative;padding:22px 20px 34px}
.m .cs-head{display:none}
.m .cs-total b{font-size:38px}
.m .cx-empty{left:20px;right:20px;top:180px}
@media (prefers-reduced-motion:reduce){.co *{transition:none!important;animation:none!important}}
'''

CO_TEMPLATE = '''<x-dc>
<helmet>
''' + FONTS + '''
<style>
body{margin:0;background:#0B0A09}
''' + CO_CSS + '''
</style>
</helmet>
<div class="co {{lay}}" style="width: {{w}}; height: {{h}}">
''' + header(True) + '''
<sc-if value="{{hasItems}}" hint-placeholder-val="{{ true }}">
<button class="co-bar" type="button" aria-expanded="{{sumOpen}}" aria-controls="co-sum-{{sx}}" onClick="{{toggleSum}}" ref="{{sumBtnRef}}"><span class="l">{{sumBarLabel}}''' + CHEV_D + '''</span><b>{{total}}</b></button>
<div class="co-scrim {{sumCls}}" aria-hidden="true" onClick="{{closeSum}}"></div>
<form class="cx" novalidate onSubmit="{{submit}}" onKeyDown="{{formKey}}" aria-labelledby="cx-title-{{sx}}">
<h1 class="cx-t" id="cx-title-{{sx}}">Checkout</h1>
<p class="cx-flag">&#9888; Placeholder — shipping rates, tax, promo code. Card fields are Stripe&#8217;s, styled to match. Test card 4242 4242 4242 4242</p>
<sc-if value="{{showWallets}}" hint-placeholder-val="{{ true }}">
<p class="cx-cap">Express checkout</p>
<div class="cx-exb"><sc-for list="{{wallets}}" as="wl" hint-placeholder-count="3"><button class="cx-wal {{wl.cls}}" type="button" onClick="{{wl.go}}" aria-label="{{wl.aria}}"><span class="cx-spin"></span>{{wl.label}}</button></sc-for></div>
<p class="cx-or">or pay below</p>
</sc-if>
<section class="cx-sec" aria-labelledby="cx-h1-{{sx}}">
<h2 class="cx-h" id="cx-h1-{{sx}}"><span>01</span>Contact</h2>
''' + field('email', 'Email', 'email', 'email', 'email', 'you@email.com') + '''
<sc-if value="{{notSubbed}}" hint-placeholder-val="{{ true }}"><label class="cx-check"><input type="checkbox" checked="{{news}}" onChange="{{toggleNews}}"><span class="box">''' + TICK + '''</span>Email me early access to new drops</label></sc-if>
<sc-if value="{{subbed}}" hint-placeholder-val="{{ false }}"><p class="cx-on-list">''' + TICK + '''You&#8217;re on the early-access list.</p></sc-if>
</section>
<section class="cx-sec" aria-labelledby="cx-h2-{{sx}}">
<h2 class="cx-h" id="cx-h2-{{sx}}"><span>02</span>Delivery</h2>
''' + COUNTRY + '''
<div class="cx-row c2">''' + field('first', 'First name', ac='given-name') + field('last', 'Last name', ac='family-name') + '''</div>
<div class="cx-row">''' + field('addr', 'Address', ac='address-line1', ph='Street address') + '''</div>
<div class="cx-row">''' + field('apt', 'Apartment, suite <i>(optional)</i>', ac='address-line2') + '''</div>
<div class="cx-row c3">''' + field('city', 'City', ac='address-level2') + STATE_SEL + field('zip', 'ZIP', ac='postal-code', im='numeric') + '''</div>
<div class="cx-row">''' + field('phone', 'Phone <i>(optional)</i>', 'tel', 'tel', 'tel', '(555) 555-5555') + '''</div>
<p class="cx-note">Only used if the courier needs you.</p>
</section>
<section class="cx-sec" aria-labelledby="cx-h3-{{sx}}">
<h2 class="cx-h" id="cx-h3-{{sx}}"><span>03</span>Shipping</h2>
<fieldset class="cx-ship"><legend class="sr">Shipping method</legend>
<sc-for list="{{ships}}" as="r" hint-placeholder-count="2"><label class="cx-rad {{r.cls}}"><input type="radio" name="ship-{{sx}}" value="{{r.id}}" checked="{{r.on}}" onChange="{{r.pick}}"><span class="dot"></span><span class="t"><b>{{r.label}}</b><small>{{r.days}}</small></span><span class="p {{r.pcls}}">{{r.price}}</span></label></sc-for>
</fieldset>
</section>
<section class="cx-sec" aria-labelledby="cx-h4-{{sx}}">
<h2 class="cx-h" id="cx-h4-{{sx}}"><span>04</span>Payment</h2>
<p class="cx-sec-note">''' + LOCK + '''{{payNote}}</p>
<sc-if value="{{livePay}}" hint-placeholder-val="{{ false }}"><div class="cx-stripe" ref="{{stripeRef}}"></div></sc-if>
<sc-if value="{{demoPay}}" hint-placeholder-val="{{ false }}"><div class="cx-alt cx-demo"><b>Payments are off</b><p>This is a demo store. Pay places a sample order so you can see the confirmation. Nothing is charged and no card is needed.</p></div></sc-if>
<sc-if value="{{ownPay}}" hint-placeholder-val="{{ true }}">
<div class="cx-tabs" role="tablist" aria-label="Payment method" onKeyDown="{{tabKey}}"><sc-for list="{{tabs}}" as="tb" hint-placeholder-count="3"><button class="cx-tab {{tb.cls}}" type="button" role="tab" id="cx-tab-{{tb.id}}-{{sx}}" aria-selected="{{tb.sel}}" aria-controls="cx-pp-{{sx}}" tabIndex="{{tb.ti}}" onClick="{{tb.pick}}" ref="{{tb.ref}}">{{tb.label}}</button></sc-for></div>
<div class="cx-panel" role="tabpanel" id="cx-pp-{{sx}}" aria-labelledby="{{panelBy}}">
<sc-if value="{{payCard}}" hint-placeholder-val="{{ true }}">
<div class="cx-row"><div class="cx-card">''' + field('card', 'Card number', 'text', 'cc-number', 'numeric', '1234 1234 1234 1234') + '''<span class="cx-brand {{brandCls}}">{{brand}}</span></div></div>
<div class="cx-row c2">''' + field('exp', 'Expiry', 'text', 'cc-exp', 'numeric', 'MM / YY') + field('cvc', 'Security code', 'text', 'cc-csc', 'numeric', 'CVC') + '''</div>
</sc-if>
<sc-if value="{{payKlarna}}" hint-placeholder-val="{{ false }}"><div class="cx-alt"><b>4 payments of {{split}}</b><p>Interest-free. Klarna opens after you tap pay to finish up, no card needed here.</p></div></sc-if>
<sc-if value="{{payAfter}}" hint-placeholder-val="{{ false }}"><div class="cx-alt"><b>4 payments of {{split}}</b><p>Interest-free, every two weeks. Afterpay opens after you tap pay to finish up.</p></div></sc-if>
</div>
</sc-if>
</section>
<p class="cx-alert {{alertCls}}" role="status">{{alert}}</p>
<button class="cx-pay {{payCls}}" type="button" onClick="{{submit}}" aria-busy="{{busy}}"><span class="cx-spin"></span><span>{{payLabel}}</span></button>
<p class="cx-legal">By paying you agree to our <a href="#">Terms</a> and <a href="#">Privacy Policy</a>.</p>
<a class="cx-go {{goCls}}" href="{{doneHref}}" tabIndex="{{goTab}}" ref="{{goRef}}">View your order &#8594;</a>
</form>
<aside class="co-side {{sumCls}}" id="co-sum-{{sx}}" aria-label="Order summary" tabIndex="-1" ref="{{sumRef}}" onKeyDown="{{sumKey}}">
<div class="cs-in">
<div class="cs-head"><h2>Order summary <span>({{count}})</span></h2><sc-if value="{{sample}}" hint-placeholder-val="{{ true }}"><span class="cs-tag">Sample bag</span></sc-if></div>
<ul class="cs-list"><sc-for list="{{items}}" as="it" hint-placeholder-count="2"><li class="cs-item"><span class="cs-thumb"><img src="{{it.img}}" alt=""><b aria-label="{{it.qtyLabel}}">{{it.qty}}</b></span><span><span class="cs-name">{{it.name}}</span><span class="cs-meta">{{it.meta}}</span></span><span class="cs-price">{{it.line}}</span></li></sc-for></ul>
<div class="cs-rule"></div>
<sc-if value="{{promoOff}}" hint-placeholder-val="{{ true }}"><form class="cs-promo" novalidate onSubmit="{{applyPromo}}"><label class="sr" for="cs-pin-{{sx}}">Promo code</label><input id="cs-pin-{{sx}}" class="cs-pin" type="text" autoComplete="off" autoCapitalize="characters" placeholder="Promo code" value="{{promoIn}}" onChange="{{onPromo}}" onKeyDown="{{promoKey}}" aria-describedby="cs-perr-{{sx}}"><button class="cs-apply" type="button" onClick="{{applyPromo}}">Apply</button></form>
<p class="cs-perr" id="cs-perr-{{sx}}" role="status">{{promoErr}}</p></sc-if>
<sc-if value="{{promoOn}}" hint-placeholder-val="{{ false }}"><p class="cs-chip">{{promoCode}} &#183; 10% off<button type="button" onClick="{{removePromo}}" aria-label="Remove promo code">''' + XS + '''</button></p></sc-if>
<div class="cs-free"><p>{{freeMsg}}</p><span class="cs-track"><span style="width: {{freePct}}"></span></span></div>
<div class="cs-rule"></div>
<dl class="cs-tot">
<div><dt>Subtotal</dt><dd>{{subtotal}}</dd></div>
<sc-if value="{{discOn}}" hint-placeholder-val="{{ false }}"><div><dt>Discount</dt><dd class="disc">{{disc}}</dd></div></sc-if>
<div><dt>Shipping</dt><dd>{{shipLine}}</dd></div>
<div><dt>Tax</dt><dd class="{{taxCls}}">{{taxLine}}</dd></div>
</dl>
<div class="cs-total"><span>Total</span><span><small>USD</small><b>{{total}}</b></span></div>
<p class="cs-trust">Returns within [X] days &#183; Ships in [X] business days</p>
</div>
</aside>
</sc-if>
<sc-if value="{{noItems}}" hint-placeholder-val="{{ false }}">
<div class="cx-empty"><h1 class="cx-t">Your bag is empty.</h1><p>Add something first, then come back here to pay.</p><a href="{{shopHref}}">Shop all</a></div>
</sc-if>
''' + FOOT + '''
</div>
</x-dc>'''

CO_JS = r'''class Component extends DCLogic {
  sample() { return __SAMPLE__; }
  isMobile() { return (this.props.layout ?? 'desktop') === 'mobile'; }
  st(k, d) { const s = this.state; return s && s[k] !== undefined ? s[k] : d; }
  bridge() { try { return window.FC_COMMERCE || null; } catch (err) { return null; } }   // the live site's API + Stripe; absent on the canvas
  live() { const b = this.bridge(); return !!(b && b.card); }   // Stripe's Payment Element replaces our card fields
  showcase() { const b = this.bridge(); return !!(b && b.showcase); }   // public demo build: no payments, no card fields
  syncBridge(p) { const b = this.bridge(); if (b && b.update) b.update(p); }
  // ---- lifecycle: load -> render -> mutate -> persist -> sync
  componentDidMount() {
    this._alive = true; this._timers = this._timers || new Set();
    this.load();
    this._onStorage = (e) => { if (e.key === 'fc.store.v1' && this.st('status', 'idle') === 'idle') this.load(); };
    try { window.addEventListener('storage', this._onStorage); } catch (err) {}
  }
  componentWillUnmount() {
    this._alive = false; this._timers.forEach((t) => clearTimeout(t)); this._timers.clear();
    try { window.removeEventListener('storage', this._onStorage); } catch (err) {}
  }
  componentDidUpdate(pp, ps) {
    const s = this.state || {}, p = ps || {};
    if (s.sumOpen && !p.sumOpen && this._sum) this._sum.focus();
    if (!s.sumOpen && p.sumOpen && this._sumBtn) this._sumBtn.focus();
  }
  later(fn, ms) { this._timers = this._timers || new Set(); const id = setTimeout(() => { this._timers.delete(id); if (this._alive) fn(); }, ms); this._timers.add(id); return id; }
  readStore() { try { const raw = window.localStorage.getItem('fc.store.v1'); const d = raw ? JSON.parse(raw) : null; return d && d.v === 1 ? d : null; } catch (err) { return null; } }
  load() { const d = this.readStore() || {}; this.setState({ bag: Array.isArray(d.bag) ? d.bag : [], sub: d.sub || '' }); }
  demoOn() { const d = this.props.demo; return !(d === false || d === 'false'); }
  cart() {
    const b = this.st('bag', []);
    if (b.length) return { items: b, sample: false };
    return this.demoOn() ? { items: this.sample(), sample: true } : { items: [], sample: false };
  }
  money(n) { return '$' + (Math.round(n * 100) / 100).toFixed(2); }
  val(k) { return String(this.st('f', {})[k] || '').trim(); }
  // ---- input formatting (the real build gets this from Stripe's fields)
  fmt(k, raw) {
    const v = String(raw);
    if (k === 'card') {
      const d = v.replace(/\D/g, '');
      if (/^3[47]/.test(d)) { const x = d.slice(0, 15); return [x.slice(0, 4), x.slice(4, 10), x.slice(10)].filter(Boolean).join(' '); }
      return d.slice(0, 16).replace(/(\d{4})(?=\d)/g, '$1 ');
    }
    if (k === 'exp') { let d = v.replace(/\D/g, '').slice(0, 4); if (d.length === 1 && d > '1') d = '0' + d; return d.length > 2 ? d.slice(0, 2) + ' / ' + d.slice(2) : d; }
    if (k === 'cvc') return v.replace(/\D/g, '').slice(0, 4);
    if (k === 'zip') return v.replace(/[^\d-]/g, '').slice(0, 10);
    if (k === 'phone') {
      const d = v.replace(/\D/g, '').slice(0, 10);
      if (d.length < 4) return d;
      if (d.length < 7) return '(' + d.slice(0, 3) + ') ' + d.slice(3);
      return '(' + d.slice(0, 3) + ') ' + d.slice(3, 6) + '-' + d.slice(6);
    }
    return v;
  }
  luhn(d) { let s = 0, alt = false; for (let i = d.length - 1; i >= 0; i--) { let n = +d[i]; if (alt) { n *= 2; if (n > 9) n -= 9; } s += n; alt = !alt; } return s % 10 === 0; }
  brand(d) { if (/^4/.test(d)) return 'Visa'; if (/^(5[1-5]|2[2-7])/.test(d)) return 'Mastercard'; if (/^3[47]/.test(d)) return 'Amex'; if (/^6(011|5)/.test(d)) return 'Discover'; return ''; }
  errors() {
    const g = (k) => this.val(k), e = {};
    ['email', 'first', 'last', 'addr', 'city', 'state', 'zip'].forEach((k) => { if (!g(k)) e[k] = k === 'state' ? 'Pick one' : 'Required'; });
    if (g('email') && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(g('email'))) e.email = 'Enter a valid email';
    if (g('zip') && !/^\d{5}(-\d{4})?$/.test(g('zip'))) e.zip = '5 digits';
    if (g('phone') && g('phone').replace(/\D/g, '').length < 10) e.phone = 'Enter the full number';
    if (this.st('pay', 'card') === 'card' && !this.live() && !this.showcase()) {
      const d = g('card').replace(/\D/g, ''), amex = /^3[47]/.test(d);
      if (!d) e.card = 'Required'; else if (d.length !== (amex ? 15 : 16) || !this.luhn(d)) e.card = 'Check the number';
      const m = g('exp').match(/^(\d{2}) \/ (\d{2})$/);
      if (!g('exp')) e.exp = 'Required';
      else if (!m || +m[1] < 1 || +m[1] > 12) e.exp = 'MM / YY';
      else { const now = new Date(), y = 2000 + +m[2]; if (y < now.getFullYear() || (y === now.getFullYear() && +m[1] < now.getMonth() + 1)) e.exp = 'Expired'; }
      const c = g('cvc'); if (!c) e.cvc = 'Required'; else if (c.length !== (amex ? 4 : 3)) e.cvc = amex ? '4 digits' : '3 digits';
    }
    return e;
  }
  totals(items) {
    const sub = items.reduce((n, b) => n + b.qty * b.price, 0), promo = this.st('promo', null);
    const disc = promo ? Math.round(sub * promo.pct) / 100 : 0, net = sub - disc, FREE = 100, freeStd = net >= FREE;
    const shipId = this.st('ship', 'std'), ship = shipId === 'exp' ? 15 : (freeStd ? 0 : 6);
    const st = this.val('state'), zp = this.val('zip'), addrOk = !!st && /^\d{5}(-\d{4})?$/.test(zp);
    let tax = addrOk ? Math.round(net * 8.25) / 100 : null;   // stand-in rate; Stripe Tax returns the real amount for the address
    const ext = this.st('ext', null);   // live site: Stripe's own tax once the session knows the address
    if (ext && ext.tax !== undefined) tax = ext.tax;
    return { sub, disc, net, ship, shipId, freeStd, tax, total: net + ship + (tax || 0), left: Math.max(0, FREE - net) };
  }
  // ---- placing the order (stand-in for confirming the Stripe Checkout Session)
  checkoutPayload() {
    const { items } = this.cart(), g = (k) => this.val(k), t = this.totals(items);
    return { items: items.map((b) => ({ id: b.id, size: b.size, qty: b.qty, name: b.name, meta: b.meta || '', img: b.img, price: b.price })),
      email: g('email'), address: { first: g('first'), last: g('last'), line1: g('addr'), line2: g('apt'), city: g('city'), state: g('state'), zip: g('zip'), phone: g('phone') },
      ship: t.shipId, promo: (this.st('promo', null) || {}).code || '', news: !!this.st('news', false) };
  }
  // ---- live site: the bridge creates the order on the server and confirms the Stripe session
  placeLive() {
    const b = this.bridge();
    this.setState({ status: 'busy', busyBy: 'pay', payErr: '' });
    Promise.resolve(b.pay(this.checkoutPayload())).then((r) => {
      if (!this._alive || !r || !r.order) return;   // no order back = Stripe is redirecting to the return page
      try { window.localStorage.setItem('fc.order.v1', JSON.stringify(Object.assign({ v: 1, sample: false }, r.order))); } catch (err) {}
      const d = this.readStore() || {};
      try { window.localStorage.setItem('fc.store.v1', JSON.stringify({ v: 1, bag: [], wish: d.wish || {}, sub: d.sub || '' })); } catch (err) {}
      this.setState({ status: 'done' });
      this.later(() => { if (this._go) this._go.click(); }, 650);
    }).catch((err) => { if (this._alive) this.setState({ status: 'idle', busyBy: '', payErr: (err && err.message) || 'Payment didn\u2019t go through. Try again.' }); });
  }
  place(paid, wallet) {
    if (this.bridge() && !this.showcase()) return this.placeLive();
    const { items, sample } = this.cart(), t = this.totals(items), g = (k) => this.val(k);
    this.setState({ status: 'busy', busyBy: wallet || 'pay' });
    this.later(() => {
      const ship = t.shipId === 'exp' ? { id: 'exp', label: 'Express', days: [2, 3] } : { id: 'std', label: 'Standard', days: [5, 8] };
      const filled = g('first') && g('addr') && g('city') && g('state') && g('zip');
      const order = {
        v: 1, num: 'FC-' + String(Math.floor(10000 + Math.random() * 90000)), at: Date.now(), sample,
        items: items.map((b) => ({ name: b.name, meta: b.meta || '', size: b.size, img: b.img, price: b.price, qty: b.qty })),
        totals: { sub: t.sub, disc: t.disc, ship: t.ship, tax: t.tax || 0, total: t.total }, promo: (this.st('promo', null) || {}).code || '',
        email: g('email'), first: g('first'),
        shipTo: filled ? [g('first') + ' ' + g('last'), g('addr') + (g('apt') ? ', ' + g('apt') : ''), g('city') + ', ' + g('state') + ' ' + g('zip')] : ['Address from ' + wallet],
        ship, paid
      };
      try { window.localStorage.setItem('fc.order.v1', JSON.stringify(order)); } catch (err) {}
      const d = this.readStore() || {}, sub = d.sub || (this.st('news', false) && /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(g('email')) ? g('email') : '');
      try { window.localStorage.setItem('fc.store.v1', JSON.stringify({ v: 1, bag: [], wish: d.wish || {}, sub })); } catch (err) {}
      this.setState({ status: 'done' });
      this.later(() => { if (this._go) this._go.click(); }, 650);
    }, 1400);
  }
  pay(e) {
    if (e && e.preventDefault) e.preventDefault();
    if (this.st('status', 'idle') !== 'idle') return;
    const err = this.errors(), bad = this.F.filter((k) => err[k]);
    if (bad.length) {
      this.setState({ submitted: true, shake: this.st('shake', 0) + 1 });
      const el = this._els[bad[0]]; if (el) el.focus();
      return;
    }
    const pm = this.st('pay', 'card'), d = this.val('card').replace(/\D/g, '');
    if (this.showcase()) return this.place('Demo order, nothing charged');
    this.place(pm === 'card' ? (this.brand(d) || 'Card') + ' ending ' + d.slice(-4) : pm === 'klarna' ? 'Klarna, 4 payments' : 'Afterpay, 4 payments');
  }
  handlers() {
    if (this._h) return this._h;
    this.F = ['email', 'first', 'last', 'addr', 'apt', 'city', 'state', 'zip', 'phone', 'card', 'exp', 'cvc'];
    this._els = {}; this._tabs = {};
    const h = {};
    this.F.forEach((k) => {
      h[k + '_on'] = (e) => { const f = Object.assign({}, this.st('f', {})); f[k] = this.fmt(k, e.target.value); this.setState({ f }); };
      // a field shows its error once you leave it with something typed, or after you try to pay
      h[k + '_blur'] = () => { const t = this.st('t', {}); if (!t[k] && this.val(k)) this.setState({ t: Object.assign({}, t, { [k]: true }) }); };
      h[k + '_ref'] = (el) => { if (el) this._els[k] = el; };
    });
    this.PAYS = [{ id: 'card', label: 'Card' }, { id: 'klarna', label: 'Klarna' }, { id: 'afterpay', label: 'Afterpay' }];
    this.PAYS.forEach((p) => { p.pick = () => this.setState({ pay: p.id }); p.ref = (el) => { if (el) this._tabs[p.id] = el; }; });
    this.SHIPS = [{ id: 'std', label: 'Standard', days: '5–8 business days' }, { id: 'exp', label: 'Express', days: '2–3 business days' }];
    this.SHIPS.forEach((r) => { r.pick = () => { this.setState({ ship: r.id }); this.syncBridge({ ship: r.id }); }; });
    this.WALLETS = ['Apple Pay', 'Google Pay', 'PayPal'].map((label) => ({ label, go: () => { if (this.st('status', 'idle') === 'idle') this.place(label, label); } }));
    this._h = Object.assign(h, {
      submit: (e) => this.pay(e),
      formKey: (e) => { const t = e.target; if (e.key === 'Enter' && t && t.tagName === 'INPUT' && t.type !== 'checkbox' && t.type !== 'radio') { e.preventDefault(); this.pay(); } },
      promoKey: (e) => { if (e.key === 'Enter') { e.preventDefault(); this._h.applyPromo(); } },
      toggleNews: () => this.setState({ news: !this.st('news', false) }),
      onPromo: (e) => this.setState({ promoIn: String(e.target.value).toUpperCase().slice(0, 20), promoErr: '' }),
      applyPromo: (e) => {
        if (e && e.preventDefault) e.preventDefault();
        const c = this.st('promoIn', '').trim();
        if (!c) { this.setState({ promoErr: 'Enter a code first.' }); return; }
        if (c === 'DROP01') { this.setState({ promo: { code: c, pct: 10 }, promoIn: '', promoErr: '' }); this.syncBridge({ promo: c }); }
        else this.setState({ promoErr: 'That code doesn’t work.' });
      },
      removePromo: () => { this.setState({ promo: null }); this.syncBridge({ promo: '' }); },
      toggleSum: () => this.setState({ sumOpen: !this.st('sumOpen', false) }),
      closeSum: () => this.setState({ sumOpen: false }),
      sumKey: (e) => { if (e.key === 'Escape' && this.st('sumOpen', false)) { e.preventDefault(); this.setState({ sumOpen: false }); } },
      tabKey: (e) => {
        const ids = this.PAYS.map((p) => p.id), i = ids.indexOf(this.st('pay', 'card'));
        const j = e.key === 'ArrowRight' ? (i + 1) % 3 : e.key === 'ArrowLeft' ? (i + 2) % 3 : e.key === 'Home' ? 0 : e.key === 'End' ? 2 : -1;
        if (j < 0) return;
        e.preventDefault(); this.setState({ pay: ids[j] });
        const el = this._tabs[ids[j]]; if (el) el.focus();
      },
      stripeRef: (el) => { const b = this.bridge(); if (el && b && b.mount) b.mount(el, { getCheckout: () => this.checkoutPayload(), onTotals: (x) => { if (this._alive) this.setState({ ext: x }); }, onError: (m) => { if (this._alive) this.setState({ payErr: m }); } }); },
      sumRef: (el) => { this._sum = el; }, sumBtnRef: (el) => { this._sumBtn = el; }, goRef: (el) => { this._go = el; }
    });
    return this._h;
  }
  renderVals() {
    const h = this.handlers(), m = this.isMobile(), { items, sample } = this.cart(), t = this.totals(items);
    const err = this.errors(), tch = this.st('t', {}), subm = this.st('submitted', false), f = this.st('f', {});
    const status = this.st('status', 'idle'), busyBy = this.st('busyBy', ''), pay = this.st('pay', 'card'), sh = this.st('shake', 0);
    const promo = this.st('promo', null), open = this.st('sumOpen', false), subEmail = this.st('sub', '');
    const v = Object.assign({}, h);
    this.F.forEach((k) => {
      const show = !!err[k] && (subm || !!tch[k]);
      v[k + '_v'] = f[k] || ''; v[k + '_err'] = show ? err[k] : ''; v[k + '_cls'] = show ? 'bad' : ''; v[k + '_inv'] = show ? 'true' : 'false';
    });
    const nBad = Object.keys(err).length, d = String(f.card || '').replace(/\D/g, '');
    return Object.assign(v, {
      lay: m ? 'm' : 'd', sx: m ? 'm' : 'd', w: (m ? 390 : 1440) + 'px', h: (m ? __MH__ : __H__) + 'px',
      footPos: m ? '' : 'left: 120px; width: 640px',
      homeHref: m ? 'HomeMobile.dc.html' : 'Home.dc.html', shopHref: m ? 'ShopPageMobile.dc.html' : 'ShopPage.dc.html',
      doneHref: m ? 'OrderConfirmedMobile.dc.html' : 'OrderConfirmed.dc.html', helpHref: m ? 'HelpPageMobile.dc.html' : 'HelpPage.dc.html', contactHref: m ? 'ContactPageMobile.dc.html' : 'ContactPage.dc.html',
      hasItems: items.length > 0, noItems: items.length === 0, sample,
      count: String(items.reduce((n, b) => n + b.qty, 0)),
      items: items.map((b) => ({ name: b.name, img: b.img, qty: String(b.qty), qtyLabel: 'Quantity ' + b.qty, line: this.money(b.qty * b.price),
        meta: (b.meta ? b.meta.split(' · ').pop() + ' · ' : '') + 'Size ' + b.size })),
      subtotal: this.money(t.sub), discOn: t.disc > 0, disc: '−' + this.money(t.disc),
      shipLine: t.ship === 0 ? 'Free' : this.money(t.ship), taxLine: t.tax === null ? 'Added with your address' : this.money(t.tax), taxCls: t.tax === null ? 'mute' : '',
      total: this.money(t.total),
      freeMsg: t.freeStd ? 'Free standard shipping unlocked' : this.money(t.left) + ' away from free shipping', freePct: Math.min(100, t.net).toFixed(1) + '%',
      ships: this.SHIPS.map((r) => { const price = r.id === 'exp' ? 15 : (t.freeStd ? 0 : 6);
        return { id: r.id, label: r.label, days: r.days, pick: r.pick, on: t.shipId === r.id, cls: t.shipId === r.id ? 'on' : '', price: price ? this.money(price) : 'Free', pcls: price ? '' : 'free' }; }),
      news: this.st('news', false), subbed: !!subEmail, notSubbed: !subEmail,
      tabs: this.PAYS.map((p) => ({ id: p.id, label: p.label, pick: p.pick, ref: p.ref, sel: p.id === pay ? 'true' : 'false', cls: p.id === pay ? 'on' : '', ti: p.id === pay ? '0' : '-1' })),
      panelBy: 'cx-tab-' + pay + '-' + (m ? 'm' : 'd'),
      payCard: pay === 'card', payKlarna: pay === 'klarna', payAfter: pay === 'afterpay',
      split: this.money(Math.ceil(t.total * 100 / 4) / 100), brand: this.brand(d), brandCls: this.brand(d) ? '' : 'off',
      wallets: this.WALLETS.map((w) => ({ label: w.label, go: w.go, aria: 'Pay with ' + w.label, cls: status === 'busy' && busyBy === w.label ? 'busy' : '' })),
      alert: this.st('payErr', '') || (subm && nBad ? (nBad === 1 ? 'Fix 1 field above.' : 'Fix ' + nBad + ' fields above.') : ''), alertCls: this.st('payErr', '') || (subm && nBad) ? 'on' : '',
      livePay: this.live(), ownPay: !this.live() && !this.showcase(), showWallets: !this.live() && !this.showcase(), demoPay: this.showcase(),
      payNote: this.showcase() ? 'Payments are switched off on this demo store.' : 'Card details go straight to Stripe. We never see or store them.',
      payCls: [status === 'busy' && busyBy === 'pay' ? 'busy' : status === 'done' ? 'done' : '', sh ? (sh % 2 ? 'shA' : 'shB') : ''].join(' '),
      payLabel: status === 'busy' && busyBy === 'pay' ? 'Processing' : status === 'done' ? 'Paid' : 'Pay ' + this.money(t.total),
      busy: status === 'busy' ? 'true' : 'false', goCls: status === 'done' ? 'on' : '', goTab: status === 'done' ? '0' : '-1',
      sumOpen: open ? 'true' : 'false', sumCls: open ? 'open' : '', sumBarLabel: open ? 'Hide order summary' : 'Show order summary',
      promoOn: !!promo, promoOff: !promo, promoCode: promo ? promo.code : '', promoIn: this.st('promoIn', ''), promoErr: this.st('promoErr', '')
    });
  }
}'''


# ---------------------------------------------------------------- order confirmed
OC_CSS = '''.oc{--co-out:cubic-bezier(.2,.9,.25,1);--co-spring:cubic-bezier(.3,1.5,.5,1);position:relative;overflow:hidden;background-color:#0B0A09;color:#E6D7B8;font-family:'Barlow Condensed',sans-serif}
.oc *,.oc *::before,.oc *::after{box-sizing:border-box}
''' + HEAD_CSS + '''
.ocm{position:absolute;left:120px;top:170px;width:600px}
.oc-tags{display:flex;gap:8px;margin:0}
.oc-tag{font:700 11px/1 'Courier Prime',monospace;letter-spacing:.14em;text-transform:uppercase;color:#0B0A09;background-color:#E3A51C;padding:6px 8px 5px}
.oc-tag.s{background-color:transparent;color:#E0574D;border:1px solid rgba(224,87,77,.6)}
.oc-h{margin:18px 0 0;font:400 96px/.9 Anton,Impact,sans-serif;text-transform:uppercase}
.oc-sub{margin:20px 0 0;max-width:520px;font-weight:600;font-size:22px;line-height:1.3;color:#CFC3A8}
.oc-sub b{color:#E6D7B8;font-weight:700}
.oc-eta{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;margin:36px 0 0;padding:18px 0;border-top:1px solid rgba(230,215,184,.16);border-bottom:1px solid rgba(230,215,184,.16)}
.oc-eta span{font-weight:700;font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:#8F8676}
.oc-eta b{font:400 32px/1 Anton,Impact,sans-serif;text-transform:uppercase}
.oc-eta small{font-weight:600;font-size:16px;color:#8F8676}
.oc-steps{position:relative;margin:30px 0 0;padding:0;list-style:none}
.oc-steps::before{content:"";position:absolute;left:11px;top:14px;bottom:14px;width:2px;background-color:rgba(230,215,184,.16)}
.oc-steps li{position:relative;display:grid;grid-template-columns:24px 1fr;gap:18px;padding:9px 0}
.oc-steps .mk{position:relative;z-index:1;display:flex;align-items:center;justify-content:center;width:24px;height:24px;margin-top:1px;border:1.5px solid rgba(230,215,184,.4);background-color:#0B0A09;color:#0B0A09}
.oc-steps li.done .mk{background-color:#E3A51C;border-color:#E3A51C}
.oc-steps b{display:block;font-weight:800;font-size:20px;letter-spacing:.04em;text-transform:uppercase}
.oc-steps li:not(.done) b{color:#CFC3A8}
.oc-steps small{display:block;margin-top:3px;font-weight:600;font-size:16px;color:#8F8676}
.oc-cta{display:flex;gap:12px;margin-top:34px}
.oc-b1,.oc-b2{display:inline-flex;align-items:center;justify-content:center;height:60px;padding:0 32px;font:800 19px/1 'Barlow Condensed',sans-serif;letter-spacing:.09em;text-transform:uppercase;text-decoration:none;white-space:nowrap;transition:background-color .15s,color .15s,border-color .15s,transform .12s}
.oc-b1{background-color:#E6D7B8;color:#0B0A09}
.oc-b1:hover{background-color:#E3A51C}
.oc-b2{border:1.5px solid rgba(230,215,184,.5);color:#E6D7B8}
.oc-b2:hover{border-color:#E6D7B8;background-color:#E6D7B8;color:#0B0A09}
.oc-b1:active,.oc-b2:active,.oc-eab:active{transform:translate(2px,2px)}
.oc-b1:focus-visible,.oc-b2:focus-visible,.oc-eab:focus-visible{outline:2px solid #E3A51C;outline-offset:3px}
.oc-ea{display:flex;align-items:center;justify-content:space-between;gap:18px;margin-top:30px;padding:18px 20px;border:1px dashed rgba(230,215,184,.3)}
.oc-ea p{margin:0;font-weight:600;font-size:17px;line-height:1.3;color:#CFC3A8}
.oc-ea p b{display:block;font-weight:800;font-size:19px;letter-spacing:.04em;text-transform:uppercase;color:#E6D7B8}
.oc-eab{flex:none;display:inline-flex;align-items:center;gap:8px;height:46px;padding:0 18px;border:0;background-color:#E3A51C;color:#0B0A09;font:800 16px/1 'Barlow Condensed',sans-serif;letter-spacing:.09em;text-transform:uppercase;cursor:pointer;transition:background-color .15s,transform .12s}
.oc-eab:hover{background-color:#E6D7B8}
.oc-eab.on{background-color:transparent;color:#E3A51C;cursor:default}
.oc-slip{position:absolute;left:810px;top:150px;width:500px;padding:46px 40px 58px;background-color:#E6D7B8;background-image:url(''' + PAPER + ''');box-shadow:inset 0 0 90px rgba(96,62,22,.28);color:#0B0A09;clip-path:''' + torn_zig(40) + '''}
.oc-slipw{position:absolute;left:810px;top:150px;width:500px;transform:rotate(-1.4deg);filter:drop-shadow(0 26px 34px rgba(0,0,0,.55))}
.oc-slipw .oc-slip{position:relative;left:auto;top:auto;width:100%}
.oc-tape{position:absolute;left:50%;top:-12px;z-index:3;width:120px;height:30px;margin-left:-60px;background-color:rgba(226,211,170,.82);box-shadow:0 1px 3px rgba(0,0,0,.25);transform:rotate(2deg);clip-path:polygon(2% 10%,98% 0,100% 85%,96% 100%,4% 92%,0 25%)}
.os-head{display:flex;align-items:center;gap:16px}
.os-head img{width:70px;height:auto}
.os-head h2{margin:0;font:400 30px/1 Anton,Impact,sans-serif;text-transform:uppercase}
.os-head p{margin:4px 0 0;font-weight:700;font-size:15px;letter-spacing:.06em;color:#5E5547}
.os-rule{height:0;margin:20px 0;border-top:1.5px dashed rgba(11,10,9,.38)}
.os-list{margin:0;padding:0;list-style:none}
.os-item{display:grid;grid-template-columns:52px 1fr auto;gap:14px;align-items:center;padding:7px 0}
.os-item img{display:block;width:52px;height:65px;object-fit:cover;outline:1px solid rgba(11,10,9,.85);outline-offset:-1px;background-color:#D3C3A0}
.os-name{display:block;font-weight:800;font-size:17px;line-height:1.1;text-transform:uppercase}
.os-meta{display:block;margin-top:3px;font-weight:600;font-size:15px;color:#5E5547}
.os-price{font-weight:800;font-size:17px;text-align:right}
.os-price small{display:block;font-weight:600;font-size:14px;color:#5E5547}
.os-tot{margin:0}
.os-tot div{display:flex;justify-content:space-between;padding:4px 0;font-weight:700;font-size:17px}
.os-tot dt{color:#4A4237}
.os-tot dd{margin:0}
.os-tot dd.disc{color:#B3241B}
.os-total{display:flex;justify-content:space-between;align-items:flex-end;margin-top:8px;padding-top:12px;border-top:2px solid #0B0A09}
.os-total span{font-weight:800;font-size:18px;letter-spacing:.08em;text-transform:uppercase;padding-bottom:4px}
.os-total b{font:400 38px/1 Anton,Impact,sans-serif}
.os-two{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.os-two h3{margin:0 0 6px;font-weight:800;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#5E5547}
.os-two p{margin:0;font-weight:600;font-size:16px;line-height:1.35}
.oc-seal{position:absolute;z-index:4;right:-34px;bottom:-40px;width:136px;height:136px;transform:rotate(-12deg);filter:drop-shadow(0 4px 3px rgba(60,10,6,.45));animation:ocSeal .95s var(--co-out) both}
.oc-seal svg{display:block;width:100%;height:100%}
@keyframes ocSeal{0%{transform:translate(18px,-60px) scale(1.9) rotate(-34deg)}55%{transform:translate(0,0) scale(.9) rotate(-10deg)}75%{transform:scale(1.05) rotate(-13deg)}100%{transform:scale(1) rotate(-12deg)}}
.d .cf{left:120px;right:120px}
/* ---- mobile */
.m .ocm{position:relative;left:auto;top:auto;width:auto;padding:118px 20px 0}
.m .oc-h{font-size:62px}
.m .oc-sub{font-size:19px}
.m .oc-slipw{position:relative;left:auto;top:auto;width:auto;margin:34px -4px 0;transform:rotate(-.8deg)}
.m .oc-slip{padding:40px 22px 54px}
.m .os-head img{width:56px}
.m .os-head h2{font-size:26px}
.m .os-two{grid-template-columns:1fr;gap:14px}
.m .oc-seal{width:100px;height:100px;right:-6px;bottom:-34px}
.m .oc-eta b{font-size:27px}
.m .oc-cta{flex-direction:column}
.m .oc-b1,.m .oc-b2{width:100%}
.m .oc-ea{flex-direction:column;align-items:flex-start}
@media (prefers-reduced-motion:reduce){.oc *{transition:none!important;animation:none!important}}
'''

SLIP = '''<div class="oc-slipw"><span class="oc-tape" aria-hidden="true"></span>
<section class="oc-slip" aria-labelledby="os-h-{{sx}}">
<div class="os-head"><img src="''' + LOGO + '''" alt=""><div><h2 id="os-h-{{sx}}">Receipt</h2><p>{{num}} &#183; {{date}}</p></div></div>
<div class="os-rule"></div>
<ul class="os-list"><sc-for list="{{items}}" as="it" hint-placeholder-count="2"><li class="os-item"><img src="{{it.img}}" alt=""><span><span class="os-name">{{it.name}}</span><span class="os-meta">{{it.meta}}</span></span><span class="os-price">{{it.line}}<small>{{it.qty}}</small></span></li></sc-for></ul>
<div class="os-rule"></div>
<dl class="os-tot">
<div><dt>Subtotal</dt><dd>{{subtotal}}</dd></div>
<sc-if value="{{discOn}}" hint-placeholder-val="{{ false }}"><div><dt>Discount {{promo}}</dt><dd class="disc">{{disc}}</dd></div></sc-if>
<div><dt>Shipping</dt><dd>{{shipLine}}</dd></div>
<div><dt>Tax</dt><dd>{{tax}}</dd></div>
</dl>
<div class="os-total"><span>Paid</span><b>{{total}}</b></div>
<div class="os-rule"></div>
<div class="os-two"><div><h3>Ship to</h3><p><sc-for list="{{shipTo}}" as="ln" hint-placeholder-count="3">{{ln.t}}<br></sc-for></p></div><div><h3>Paid with</h3><p>{{paid}}</p></div></div>
</section>
<span class="oc-seal" aria-hidden="true">''' + SEAL.replace('class="seal" width="{s}" height="{s}"', '') + '''</span>
</div>'''

OC_TEMPLATE = '''<x-dc>
<helmet>
''' + FONTS + '''
<style>
body{margin:0;background:#0B0A09}
''' + OC_CSS + '''
</style>
</helmet>
<div class="oc {{lay}}" style="width: {{w}}; height: {{h}}">
''' + header(False) + '''
<main class="ocm">
<p class="oc-tags"><span class="oc-tag">Order {{num}}</span><sc-if value="{{sample}}" hint-placeholder-val="{{ true }}"><span class="oc-tag s">Sample order</span></sc-if></p>
<h1 class="oc-h">Order<br>confirmed.</h1>
<p class="oc-sub">{{thanks}}</p>
<sc-if value="{{m}}" hint-placeholder-val="{{ false }}">''' + SLIP + '''</sc-if>
<div class="oc-after">
<p class="oc-eta"><span>Arrives</span><b>{{eta}}</b><small>{{shipLabel}}</small></p>
<ol class="oc-steps">
<li class="done"><span class="mk">''' + TICK + '''</span><span><b>Confirmed</b><small>Just now</small></span></li>
<li><span class="mk"></span><span><b>Packed</b><small>Black mailer, parchment tissue, wax seal.</small></span></li>
<li><span class="mk"></span><span><b>Shipped</b><small>Your tracking link comes by email.</small></span></li>
<li><span class="mk"></span><span><b>Delivered</b><small>{{eta}}</small></span></li>
</ol>
<div class="oc-cta"><a class="oc-b1" href="{{shopHref}}">Keep shopping</a><a class="oc-b2" href="{{trackHref}}">Track your order</a></div>
<sc-if value="{{eaShow}}" hint-placeholder-val="{{ true }}"><div class="oc-ea"><p><b>Next drop, first.</b>Early access goes to {{eaEmail}}.</p><button class="oc-eab {{eaCls}}" type="button" onClick="{{join}}" aria-disabled="{{eaDone}}">{{eaLabel}}</button></div></sc-if>
</div>
</main>
<sc-if value="{{d}}" hint-placeholder-val="{{ true }}">''' + SLIP + '''</sc-if>
''' + FOOT + '''
</div>
</x-dc>'''

OC_JS = r'''class Component extends DCLogic {
  sample() { return __SAMPLE__; }
  isMobile() { return (this.props.layout ?? 'desktop') === 'mobile'; }
  st(k, d) { const s = this.state; return s && s[k] !== undefined ? s[k] : d; }
  componentDidMount() {
    this.load();
    this._onStorage = (e) => { if (e.key === 'fc.order.v1' || e.key === 'fc.store.v1') this.load(); };
    try { window.addEventListener('storage', this._onStorage); } catch (err) {}
  }
  componentWillUnmount() { try { window.removeEventListener('storage', this._onStorage); } catch (err) {} }
  read(key) { try { const r = window.localStorage.getItem(key); const d = r ? JSON.parse(r) : null; return d && d.v === 1 ? d : null; } catch (err) { return null; } }
  load() { const o = this.read('fc.order.v1'), s = this.read('fc.store.v1'); this.setState({ order: o, sub: (s && s.sub) || '' }); }
  order() {
    const o = this.st('order', null);
    if (o) return o;
    if (!this._at) this._at = Date.now();
    return Object.assign({}, this.sample(), { at: this._at, sample: true });
  }
  money(n) { return '$' + (Math.round(n * 100) / 100).toFixed(2); }
  addBiz(at, n) { const d = new Date(at); let k = 0; while (k < n) { d.setDate(d.getDate() + 1); const w = d.getDay(); if (w !== 0 && w !== 6) k++; } return d; }
  day(d) { return d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }); }
  join() {
    const o = this.order();
    if (!o.email || this.st('sub', '')) return;
    if (!o.sample) {
      const s = this.read('fc.store.v1') || { v: 1, bag: [], wish: {} };
      try { window.localStorage.setItem('fc.store.v1', JSON.stringify(Object.assign({}, s, { v: 1, sub: o.email }))); } catch (err) {}
    }
    this.setState({ sub: o.email, joined: true });
  }
  renderVals() {
    if (!this._join) this._join = () => this.join();
    const m = this.isMobile(), o = this.order(), t = o.totals || {}, days = (o.ship && o.ship.days) || [5, 8];
    const eta = this.day(this.addBiz(o.at, days[0])) + ' – ' + this.day(this.addBiz(o.at, days[1]));
    const sub = this.st('sub', ''), joined = this.st('joined', false);
    return {
      lay: m ? 'm' : 'd', sx: m ? 'm' : 'd', m, d: !m, w: (m ? 390 : 1440) + 'px', h: (m ? __MH__ : __H__) + 'px',
      footPos: m ? '' : 'left: 120px; right: 120px',
      homeHref: m ? 'HomeMobile.dc.html' : 'Home.dc.html', shopHref: m ? 'ShopPageMobile.dc.html' : 'ShopPage.dc.html',
      helpHref: m ? 'HelpPageMobile.dc.html' : 'HelpPage.dc.html', contactHref: m ? 'ContactPageMobile.dc.html' : 'ContactPage.dc.html', trackHref: m ? 'TrackOrderPageMobile.dc.html' : 'TrackOrderPage.dc.html',
      num: o.num, sample: !!o.sample, date: new Date(o.at).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }),
      thanks: (o.first ? 'Thanks, ' + o.first + '. ' : 'Thanks. ') + (o.email ? 'Your receipt is on its way to ' + o.email + '.' : 'Your receipt is on its way.'),
      eta, shipLabel: ((o.ship && o.ship.label) || 'Standard') + ' shipping',
      items: (o.items || []).map((b) => ({ name: b.name, img: b.img, line: this.money(b.qty * b.price), qty: b.qty > 1 ? b.qty + ' × ' + this.money(b.price) : 'Qty 1',
        meta: (b.meta ? b.meta.split(' · ').pop() + ' · ' : '') + 'Size ' + b.size })),
      subtotal: this.money(t.sub || 0), discOn: (t.disc || 0) > 0, disc: '−' + this.money(t.disc || 0), promo: o.promo ? '(' + o.promo + ')' : '',
      shipLine: t.ship ? this.money(t.ship) : 'Free', tax: this.money(t.tax || 0), total: this.money(t.total || 0),
      shipTo: (o.shipTo || []).map((x) => ({ t: x })), paid: o.paid || '',
      eaShow: !!o.email && (!sub || joined), eaEmail: o.email || '', eaCls: joined ? 'on' : '', eaDone: joined ? 'true' : 'false',
      eaLabel: joined ? 'You’re on the list' : 'Get early access', join: this._join
    };
  }
}'''


def build():
    co_js = CO_JS.replace('__SAMPLE__', json.dumps(SAMPLE_BAG, ensure_ascii=False)).replace('__H__', str(CO_H)).replace('__MH__', str(CO_MH))
    co_props = '{"layout":{"editor":"enum","options":["desktop","mobile"],"default":"desktop"},"demo":{"editor":"boolean","default":true},"$preview":{"width":1440,"height":' + str(CO_H) + '}}'
    open(P + 'Checkout.dc.html', 'w').write(page('Checkout', CO_TEMPLATE, co_js, co_props, 1440, CO_H))
    open(P + 'CheckoutMobile.dc.html', 'w').write(wrap_mobile('Checkout (mobile)', 'Checkout', CO_MH))
    oc_js = OC_JS.replace('__SAMPLE__', json.dumps(SAMPLE_ORDER, ensure_ascii=False)).replace('__H__', str(OC_H)).replace('__MH__', str(OC_MH))
    oc_props = '{"layout":{"editor":"enum","options":["desktop","mobile"],"default":"desktop"},"$preview":{"width":1440,"height":' + str(OC_H) + '}}'
    open(P + 'OrderConfirmed.dc.html', 'w').write(page('Order confirmed', OC_TEMPLATE, oc_js, oc_props, 1440, OC_H))
    open(P + 'OrderConfirmedMobile.dc.html', 'w').write(wrap_mobile('Order confirmed (mobile)', 'OrderConfirmed', OC_MH))


if __name__ == '__main__':
    build(); print('ok')
