"""Navbar cart icon v2: an illustrated, glossy mouth (gold fang, missing tooth, lip ring with the cart-count tag)."""
import os
import re
P = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'canvas'), '')

def tooth(x0, x1, yb, kind='', top=23.5):
    if kind == 'fang':
        return f'M{x0} {top}L{x0} {yb - 2.4:.1f}Q{(x0 + x1) / 2:.1f} {yb + 1.6:.1f} {x1} {yb - 2.4:.1f}L{x1} {top}Z'
    if kind == 'chip':
        xm = x0 + (x1 - x0) * .55
        return f'M{x0} {top}L{x0} {yb - 1.4:.1f}Q{x0} {yb} {x0 + 1.4:.1f} {yb}L{xm:.1f} {yb}L{xm + 1.2:.1f} {yb - 1.6:.1f}L{x1} {yb - 1.1:.1f}L{x1} {top}Z'
    return f'M{x0} {top}L{x0} {yb - 1.5:.1f}Q{x0} {yb} {x0 + 1.5:.1f} {yb}L{x1 - 1.5:.1f} {yb}Q{x1} {yb} {x1} {yb - 1.5:.1f}L{x1} {top}Z'

def ltooth(x0, x1, yt, kind='', bot=40):
    if kind == 'fang':
        return f'M{x0} {bot}L{x0} {yt + 2.2:.1f}Q{(x0 + x1) / 2:.1f} {yt - 1.4:.1f} {x1} {yt + 2.2:.1f}L{x1} {bot}Z'
    return f'M{x0} {bot}L{x0} {yt + 1.3:.1f}Q{x0} {yt} {x0 + 1.3:.1f} {yt}L{x1 - 1.3:.1f} {yt}Q{x1} {yt} {x1} {yt + 1.3:.1f}L{x1} {bot}Z'

UPPER = [  # x0, x1, bottom, kind, fill
    (15.2, 19.4, 31.4, '', 'url(#mT)'), (19.6, 23.8, 31.9, '', 'url(#mT)'), (24.0, 28.6, 33.0, 'fang', 'url(#mG)'),
    (29.0, 33.8, 33.0, '', 'url(#mT)'), (34.2, 39.8, 33.8, 'chip', 'url(#mT)'), (40.2, 45.8, 33.8, '', 'url(#mT)'),
    # 46.2-51.0 knocked out
    (51.4, 55.8, 33.0, 'fang', 'url(#mG)'), (56.2, 60.4, 31.9, '', 'url(#mT)'), (60.6, 64.8, 31.4, '', 'url(#mT)'),
]
LOWER = [(24.2, 28.2, 32.6, ''), (28.4, 32.2, 31.4, 'fang'), (32.4, 36.0, 31.9, ''), (36.2, 39.8, 31.6, ''), (40.2, 43.8, 31.6, ''), (44.0, 47.6, 31.9, ''), (47.8, 51.6, 31.4, 'fang'), (51.8, 55.8, 32.6, '')]

UP_LIP = 'M6 30C10 22 19 14.5 29 15.5C33 15.9 36.5 18.2 40 18.6C43.5 18.2 47 15.9 51 15.5C61 14.5 70 22 74 30C66 27.2 54 25.4 40 26.4C26 25.4 14 27.2 6 30Z'
LO_LIP = 'M7.5 31C16 33.4 28 34.6 40 34.4C52 34.6 64 33.4 72.5 31C68 41.5 56 46.8 40 46.8C24 46.8 12 41.5 7.5 31Z'
CAVITY = 'M6 30C14 25.5 27 24.8 40 25.2C53 24.8 66 25.5 74 30L73 38.5C66 46 54 50 40 50C26 50 14 46 7 38.5Z'

def svg(w, h, count=1):
    up = ''.join(f'<path d="{tooth(a, b, y, k)}" fill="{f}"></path>' for a, b, y, k, f in UPPER)
    lo = ''.join(f'<path d="{ltooth(a, b, y, k)}" fill="url(#mT)"></path>' for a, b, y, k in LOWER)
    return f'''<svg class="m-svg" width="{w}" height="{h}" viewBox="0 0 80 64" aria-hidden="true" style="overflow: visible">
<defs>
<linearGradient id="mT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF9EA"></stop><stop offset=".55" stop-color="#EDE0BE"></stop><stop offset="1" stop-color="#C9B488"></stop></linearGradient>
<linearGradient id="mG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF0B8"></stop><stop offset=".45" stop-color="#E9B62E"></stop><stop offset="1" stop-color="#8E5E05"></stop></linearGradient>
<linearGradient id="mLu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E5493E"></stop><stop offset=".6" stop-color="#C02920"></stop><stop offset="1" stop-color="#861510"></stop></linearGradient>
<linearGradient id="mLl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8F1711"></stop><stop offset=".3" stop-color="#D3362C"></stop><stop offset=".75" stop-color="#B9251D"></stop><stop offset="1" stop-color="#6E0D09"></stop></linearGradient>
<radialGradient id="mC" cx=".5" cy=".55" r=".6"><stop offset="0" stop-color="#020000"></stop><stop offset=".6" stop-color="#1C0403"></stop><stop offset="1" stop-color="#4E0E0A"></stop></radialGradient>
<linearGradient id="mTg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F07A6C"></stop><stop offset="1" stop-color="#A82B23"></stop></linearGradient>
<linearGradient id="mR" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".5" stop-color="#9C9A97"></stop><stop offset="1" stop-color="#4A4846"></stop></linearGradient>
</defs>
<path d="{CAVITY}" fill="url(#mC)"></path>
<path d="M11 29.6C20 26.4 30 25.6 40 26C50 25.6 60 26.4 69 29.6L68.6 31.2C60 28.4 50 27.7 40 27.9C30 27.7 20 28.4 11.4 31.2Z" fill="#B4433B"></path>
<g class="m-tng"><path d="M27 36C27 32 33 30.4 40 30.4C47 30.4 53 32 53 36C53 42 47.5 46 40 46C32.5 46 27 42 27 36Z" fill="url(#mTg)" stroke="#0B0A09" stroke-width="1"></path><path d="M40 32C39.6 36 40.4 39.5 40 43" stroke="#8E1E18" stroke-width=".9" fill="none" stroke-linecap="round"></path><ellipse cx="34.6" cy="33.6" rx="3.4" ry="1.2" fill="#FFFFFF" opacity=".4"></ellipse></g>
<g class="m-jaw">
<g stroke="#0B0A09" stroke-width=".85">{lo}</g>
<path d="{LO_LIP}" fill="url(#mLl)" stroke="#0B0A09" stroke-width="1.6" stroke-linejoin="round"></path>
<path d="M28.5 37.6l.4 2.2M34.5 38.6l.2 2.4M45.4 38.6l-.2 2.4M51.4 37.6l-.4 2.2" stroke="#5E0B08" stroke-width=".55" stroke-linecap="round" opacity=".7"></path>
<ellipse cx="33.5" cy="41.4" rx="7.5" ry="1.5" fill="#FFFFFF" opacity=".32"></ellipse>
<circle cx="29" cy="40.6" r=".8" fill="#FFFFFF" opacity=".7"></circle>
<g class="m-ring">
<path d="M50.6 44.3A3.4 3.4 0 0 0 57.4 44.3" fill="none" stroke="#0B0A09" stroke-width="2.6" stroke-linecap="round"></path>
<path d="M50.6 44.3A3.4 3.4 0 0 0 57.4 44.3" fill="none" stroke="url(#mR)" stroke-width="1.5" stroke-linecap="round"></path>
<path d="M54 47.6V49.4" stroke="#6B6966" stroke-width="1.1"></path>
<g transform="rotate(7 54 49)"><rect x="48.6" y="49.2" width="10.8" height="10.4" rx="1.4" fill="#E3A51C" stroke="#0B0A09" stroke-width="1.2"></rect><circle cx="54" cy="50.9" r=".7" fill="#0B0A09"></circle><text x="54" y="58.7" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-weight="400" font-size="7.4" fill="#0B0A09">{count}</text></g>
</g>
</g>
<g class="m-spit" stroke="#FFF2EA" stroke-width=".7" fill="none" stroke-linecap="round" opacity=".85"><path d="M31.4 33C30.9 35 31.9 37 31.3 39.4" vector-effect="non-scaling-stroke"></path><path d="M44.6 33.8C45.2 35.6 44.3 37.4 44.8 39.6" vector-effect="non-scaling-stroke"></path></g>
<g class="m-up">
<g stroke="#0B0A09" stroke-width=".85">{up}</g>
<path d="M46.2 26.6h4.8v4.6c0 .9-.7 1.3-1.4 1.3h-2c-.8 0-1.4-.5-1.4-1.3z" fill="#120302"></path>
<path d="M25.2 25.4v5.2M52.6 25.4v5.2" stroke="#FFFFFF" stroke-width=".9" stroke-linecap="round" opacity=".85"></path>
<path d="M11 29.2C20 26.6 30 26 40 26.4C50 26 60 26.6 69 29.2" stroke="#5A0A07" stroke-width="1.2" fill="none" opacity=".55"></path>
<path d="{UP_LIP}" fill="url(#mLu)" stroke="#0B0A09" stroke-width="1.6" stroke-linejoin="round"></path>
<path d="M16.5 20.6C21.5 17.4 27.5 16.8 32 18.2" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" fill="none" opacity=".5"></path>
<path d="M50 18.6C54 17.4 58.5 17.8 62 19.6" stroke="#FFFFFF" stroke-width="1" stroke-linecap="round" fill="none" opacity=".3"></path>
</g>
<path class="m-spark" d="M26.6 26.2l.7 1.9 1.9.7-1.9.7-.7 1.9-.7-1.9-1.9-.7 1.9-.7z" fill="#FFFFFF"></path>
<g class="m-drool"><path d="M8.4 31.4C9.6 33.6 10.6 36.6 10.2 40.2C10 41.6 8.4 41.6 8.4 40.2C8.6 37.2 8 34.6 7.2 32.2Z" fill="#B3241B" stroke="#0B0A09" stroke-width=".7"></path><circle class="m-drop" cx="9.3" cy="41.4" r="1.7" fill="#B3241B" stroke="#0B0A09" stroke-width=".6"></circle><circle cx="9.9" cy="36" r=".5" fill="#FFFFFF" opacity=".7"></circle></g>
</svg>'''

CSS = '''.mouth .m-svg{filter:drop-shadow(0 2px 1.5px rgba(0,0,0,.35));transition:transform .2s cubic-bezier(.3,1.6,.5,1)}
.mouth .m-jaw,.mouth .m-up,.mouth .m-tng,.mouth .m-spit,.mouth .m-ring,.mouth .m-drop{transform-box:view-box}
.mouth .m-jaw{transition:transform .38s cubic-bezier(.3,1.5,.5,1);animation:mchat 6.5s infinite}
.mouth .m-up{transition:transform .3s cubic-bezier(.3,1.5,.5,1)}
.mouth .m-tng{transform-origin:40px 46px;transition:transform .38s cubic-bezier(.3,1.5,.5,1)}
.mouth .m-spit{transform-origin:0 33px;transform:scaleY(.08);opacity:0;transition:transform .38s cubic-bezier(.3,1.5,.5,1),opacity .2s}
.mouth .m-ring{transform-origin:54px 44px}
.mouth .m-spark{transform-box:view-box;transform-origin:26.6px 28.8px;animation:mspark 3.4s ease-in-out infinite}
@keyframes mspark{0%,62%,100%{transform:scale(0) rotate(0)}74%{transform:scale(1.25) rotate(45deg)}86%{transform:scale(0) rotate(90deg)}}
.mouth .m-drop{transform-origin:9px 41px;animation:mdrop 5.8s cubic-bezier(.45,0,1,.55) infinite}
@keyframes mchat{0%,86%,100%{transform:translateY(0)}88%{transform:translateY(2.2px)}90%{transform:translateY(0)}92%{transform:translateY(2.2px)}94%{transform:translateY(0)}}
@keyframes mdrop{0%,60%{transform:translateY(0) scale(.6);opacity:1}70%{transform:translateY(1.5px) scale(1,1.3)}99%{transform:translateY(120px) scale(.9,1.2);opacity:1}100%{transform:translateY(120px);opacity:0}}
@keyframes mlick{from{transform:translateY(3.8px) rotate(-9deg)}to{transform:translateY(1.6px) rotate(9deg)}}
@keyframes mswing{from{transform:rotate(-16deg)}to{transform:rotate(14deg)}}
.mouth:hover .m-jaw,.mouth:focus-visible .m-jaw{animation:none;transform:translateY(7px)}
.mouth:hover .m-up,.mouth:focus-visible .m-up{transform:translateY(-1.4px)}
.mouth:hover .m-tng,.mouth:focus-visible .m-tng{transform:translateY(4.5px)}
.mouth:hover .m-tng,.mouth:focus-visible .m-tng{animation:mlick .42s ease-in-out .3s infinite alternate}
.mouth:hover .m-spit,.mouth:focus-visible .m-spit{transform:scaleY(1);opacity:.85}
.mouth:hover .m-ring,.mouth:focus-visible .m-ring{animation:mswing .7s ease-in-out infinite alternate}
.mouth:active .m-jaw{transform:translateY(0);transition-duration:.06s}
.mouth:active .m-svg{transform:scale(.92)}
.mouth:focus-visible{outline:2px solid #9E1F19;outline-offset:2px}'''

def patch(fn, w, h):
    s = open(P + fn).read()
    a = s.index('<a class="ic mouth"'); b = s.index('</a>', a) + 4
    tag = s[a:s.index('>', a) + 1]
    s = s[:a] + tag + '\n' + svg(w, h) + '\n</a>' + s[b:]
    # drop the v1 mouth rules, add v2
    s = re.sub(r'\.mouth \.jaw,\.mouth \.gap,\.mouth \.tongue\{[^}]*\}\s*', '', s)
    s = re.sub(r'\.mouth:hover \.(jaw|gap|tongue)\{[^}]*\}\s*', '', s)
    if '.mouth .m-svg' not in s:
        s = s.replace('</style>', CSS + '\n</style>', 1)
    open(P + fn, 'w').write(s)

patch('Watchers.dc.html', 64, 51)
patch('WatchersMobile.dc.html', 56, 45)
print('ok')
