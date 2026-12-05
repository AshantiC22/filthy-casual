"""Shared motion tokens: one easing family, load entrance for the hero, scroll-driven reveals + hero parallax.
Scroll effects use CSS scroll-driven animations (no JS, no library). Browsers without support, and anyone with
reduced motion on, simply get the static page."""
MOTION_CSS = '''
:root{--fc-ease-out:cubic-bezier(.2,.9,.25,1);--fc-ease-spring:cubic-bezier(.3,1.5,.5,1);--fc-ink:#0B0A09;--fc-paper:#E6D7B8;--fc-mustard:#E3A51C;--fc-crimson:#B3241B}
@media (prefers-reduced-motion:no-preference){
.fc-in{animation:fcIn0 0.90s var(--fc-ease-out)}
@keyframes fcIn0{0%{transform:translateY(26px)}100%{transform:none}}
.fc-in.d1{animation:fcIn1 0.98s var(--fc-ease-out)}
@keyframes fcIn1{0%,8.2%{transform:translateY(26px)}100%{transform:none}}
.fc-in.d2{animation:fcIn2 1.06s var(--fc-ease-out)}
@keyframes fcIn2{0%,15.1%{transform:translateY(26px)}100%{transform:none}}
.fc-in.d3{animation:fcIn3 1.14s var(--fc-ease-out)}
@keyframes fcIn3{0%,21.1%{transform:translateY(26px)}100%{transform:none}}
.fc-in.d4{animation:fcIn4 1.22s var(--fc-ease-out)}
@keyframes fcIn4{0%,26.2%{transform:translateY(26px)}100%{transform:none}}
@supports (animation-timeline:view()){
.fc-rv{animation:fcRv linear both;animation-timeline:view();animation-range:entry 0% entry 70%}
.fc-rv.d1{animation-range:entry 8% entry 78%}.fc-rv.d2{animation-range:entry 16% entry 86%}
@keyframes fcRv{from{opacity:0;transform:translateY(30px)}to{opacity:1;transform:none}}
.fc-par{animation:fcPar linear both;animation-timeline:scroll(root);animation-range:0 900px}
@keyframes fcPar{to{transform:translateY(90px)}}
.fc-par.slow{animation-name:fcPar2}
@keyframes fcPar2{to{transform:translateY(40px)}}
}
}'''
