"""ProductDetail.dc.html — the product page body for the Signature Tee (stateful: gallery, size, add to bag, size guide, accordions)."""
import os
import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'canvas'), '')
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Anton&amp;family=Ultra&amp;family=Barlow+Condensed:wght@600;700;800&amp;family=Courier+Prime:wght@400;700&amp;display=swap" rel="stylesheet">'
B = '/_blob/'
PDP_H, PDP_MH = 1180, 1770

PRODUCT = {
    'id': 'sig-tee', 'name': 'Signature Tee', 'fit': 'Oversized fit', 'price': '$26', 'priceNum': 26,
    'fitNote': 'Oversized, boxy fit. Runs a little small, so between sizes, go up one.', 'guideNote': 'Cut oversized but runs a little small.',
    'colours': [   # the Setwell LTX006 blank in the four washed colours the founder owns
        {'id': 'black', 'label': 'Black', 'hex': '#232120', 'imgs': [
            {'src': B + 'ad4f12f815951f63631001f567ae706e', 'alt': 'Model wearing the black Signature Tee, front view, small FILTHY CASUAL chest print'},
            {'src': B + 'f80acbc084f80a7b135036e50228ddd6', 'alt': 'Model wearing the black Signature Tee, back view, large FILTHY CASUAL back print'},
            {'src': B + 'f9560adbd25dfc3baaf86e862ac2d499', 'alt': 'Black Signature Tee laid flat, back print'},
            {'src': B + '00b2d5ed9d3dc69e78a87fd5b6e5eb9b', 'alt': 'Black Signature Tee laid flat, front with chest print'}]},
        {'id': 'grey', 'label': 'Grey', 'hex': '#6A6A68', 'imgs': [
            {'src': B + '80c75bff7aea0594e44cdf67537d621a', 'alt': 'Model wearing the grey Signature Tee, front view, small FILTHY CASUAL chest print'},
            {'src': B + 'e7b52022c0784ee4c648346a430c77d9', 'alt': 'Model wearing the grey Signature Tee, back view, large FILTHY CASUAL back print'},
            {'src': B + 'b45591c7ab8b528bc935b5d629fb15cf', 'alt': 'Grey Signature Tee laid flat, back print'},
            {'src': B + 'ac2a91e587b36ce5ca6c46c83998fcda', 'alt': 'Grey Signature Tee laid flat, front with chest print'}]},
        {'id': 'coffee', 'label': 'Coffee', 'hex': '#7A5C47', 'imgs': [
            {'src': B + 'aa74228a682898583a35456cc6065b8a', 'alt': 'Model wearing the coffee Signature Tee, front view, small FILTHY CASUAL chest print'},
            {'src': B + 'a92a4416094ffaeb159af885a4ab755f', 'alt': 'Model wearing the coffee Signature Tee, back view, large FILTHY CASUAL back print'},
            {'src': B + '4c0c179ba8d3a46bc67665c541717869', 'alt': 'Coffee Signature Tee laid flat, back print'},
            {'src': B + '6c77c22b89a860ed2188e1b718a0f3f2', 'alt': 'Coffee Signature Tee laid flat, front with chest print'}]},
        {'id': 'apricot', 'label': 'Apricot', 'hex': '#E3CDB0', 'imgs': [
            {'src': B + 'bd6865960338f46fa5f0d4a711e50948', 'alt': 'Model wearing the apricot Signature Tee, front view, small FILTHY CASUAL chest print'},
            {'src': B + 'b37f7bcbe5f5ecef06c334d4eb87535a', 'alt': 'Model wearing the apricot Signature Tee, back view, large FILTHY CASUAL back print'},
            {'src': B + '9e3e722f4a71df3a6a97d0b51742eec1', 'alt': 'Apricot Signature Tee laid flat, back print'},
            {'src': B + 'b88bb51704aee3796fac84ba75b6d182', 'alt': 'Apricot Signature Tee laid flat, front with chest print'}]},
    ],
    'sizes': ['S', 'M', 'L', 'XL', 'XXL', '3XL'], 'sold': ['3XL'],
    'chart': [['S', '22', '28'], ['M', '23.5', '29'], ['L', '25', '30'], ['XL', '26.5', '31'], ['XXL', '28', '32'], ['3XL', '29.5', '33']],
    'acc': [
        {'id': 'details', 'title': 'Details', 'lines': ['100% cotton, heavyweight feel, no stretch', 'Vintage acid wash, so no two are exactly alike', 'Loose, oversized fit with dropped shoulders', 'Crew neck, short sleeves, straight hem', 'Front: small FILTHY CASUAL chest print', 'Back: large FILTHY CASUAL print']},
        {'id': 'fit', 'title': 'Fit', 'lines': ['Cut oversized and boxy on purpose', 'Runs a little small. Between sizes? Go up one', 'Model size info arrives with the photoshoot']},
        {'id': 'care', 'title': 'Care', 'lines': ['Machine wash cold, inside out', 'Tumble dry low or hang dry', 'Don’t iron directly on the print', 'Don’t dry-clean']},
        {'id': 'ship', 'title': 'Shipping & returns', 'lines': ['Ships in [X] business days', 'Free shipping on orders over $100', 'Returns accepted within [X] days of delivery']},
    ],
}

CUTOFF = {   # the SnowElve CLWX230 cutoff: solid black, plus acid-wash washed black, grey, coffee, blue
    'id': 'sig-cutoff', 'name': 'Signature Cutoff', 'fit': 'Regular fit', 'price': '$24', 'priceNum': 24,
    'fitNote': 'Regular fit, true to size. Take your usual.', 'guideNote': 'Regular fit, true to size.',
    'colours': [   # Black is the solid (unwashed) cutoff; the rest are acid-washed
        {'id': 'black', 'label': 'Black', 'hex': '#121110', 'imgs': [
            {'src': B + '300a8fb99fe5f6900ec85bd4aa1b342d', 'alt': 'Model wearing the black Signature Cutoff, front view, small FILTHY CASUAL chest print'},
            {'src': B + 'd04000846991e7aabef5143df56f5406', 'alt': 'Model wearing the black Signature Cutoff, back view, large FILTHY CASUAL back print'},
            {'src': B + 'be4cc26ec0e56ea29a5ce811dea65a0f', 'alt': 'Black Signature Cutoff laid flat, back print'},
            {'src': B + '0f8b7155f405c3e6dbbb0e21839d2f01', 'alt': 'Black Signature Cutoff laid flat, front with chest print'}]},
        {'id': 'washed-black', 'label': 'Washed Black', 'hex': '#2E2C2B', 'imgs': [
            {'src': B + 'c1c4495b829af5898258a581601405c2', 'alt': 'Model wearing the washed black Signature Cutoff, front view, small FILTHY CASUAL chest print'},
            {'src': B + '2fe9f645bdb92642468f6f60239f14c1', 'alt': 'Model wearing the washed black Signature Cutoff, back view, large FILTHY CASUAL back print'},
            {'src': B + 'ef35dfba939226a9360f550ed03624ea', 'alt': 'Washed Black Signature Cutoff laid flat, back print'},
            {'src': B + '617854863f85b9cb462cb4445249acb9', 'alt': 'Washed Black Signature Cutoff laid flat, front with chest print'}]},
        {'id': 'grey', 'label': 'Grey', 'hex': '#7E7E7C', 'imgs': [
            {'src': B + '5581ae6df9c3bd3cff4c9e40ff7fcc08', 'alt': 'Model wearing the grey Signature Cutoff, front view, small FILTHY CASUAL chest print'},
            {'src': B + '19cac4391d016b8c32b9660df3bca668', 'alt': 'Model wearing the grey Signature Cutoff, back view, large FILTHY CASUAL back print'},
            {'src': B + '09ed3b89112772ca5acd9eec1acb75f8', 'alt': 'Grey Signature Cutoff laid flat, back print'},
            {'src': B + 'faf1edafc7afd5e693b3219959dee9d6', 'alt': 'Grey Signature Cutoff laid flat, front with chest print'}]},
        {'id': 'coffee', 'label': 'Coffee', 'hex': '#80584A', 'imgs': [
            {'src': B + '1794e2cfa7b72b94b43c6795e057c749', 'alt': 'Model wearing the coffee Signature Cutoff, front view, small FILTHY CASUAL chest print'},
            {'src': B + '62936c9dc0ef32e0906a332d6d1b7058', 'alt': 'Model wearing the coffee Signature Cutoff, back view, large FILTHY CASUAL back print'},
            {'src': B + '306aceba3036d4aaac417e0495a68018', 'alt': 'Coffee Signature Cutoff laid flat, back print'},
            {'src': B + 'a6a2cb0170b38cae4758fd95205a0207', 'alt': 'Coffee Signature Cutoff laid flat, front with chest print'}]},
        {'id': 'blue', 'label': 'Blue', 'hex': '#3C6BB4', 'imgs': [
            {'src': B + '7d28ef1d701c52f7c35cf8f247e2217a', 'alt': 'Model wearing the blue Signature Cutoff, front view, small FILTHY CASUAL chest print'},
            {'src': B + 'e71fdce35018c917df8db5bc43436ccb', 'alt': 'Model wearing the blue Signature Cutoff, back view, large FILTHY CASUAL back print'},
            {'src': B + 'e662935d239da338fe1c053ff19e8608', 'alt': 'Blue Signature Cutoff laid flat, back print'},
            {'src': B + '358585c37605ed9c360c3fcc8d4e2af2', 'alt': 'Blue Signature Cutoff laid flat, front with chest print'}]},
    ],
    'sizes': ['S', 'M', 'L', 'XL', 'XXL'], 'sold': [],
    'chart': [['S', '20', '27'], ['M', '21.5', '28'], ['L', '23', '29'], ['XL', '24.5', '30'], ['XXL', '26', '31']],
    'acc': [
        {'id': 'details', 'title': 'Details', 'lines': ['100% cotton, lightweight, no stretch', 'Vintage acid wash, so no two are exactly alike', 'Sleeveless with deep, open armholes', 'Crew neck, straight hem', 'Front: small FILTHY CASUAL chest print', 'Back: large FILTHY CASUAL print']},
        {'id': 'fit', 'title': 'Fit', 'lines': ['Regular fit, cut to train in', 'True to size, so take your usual', 'Model size info arrives with the photoshoot']},
        {'id': 'care', 'title': 'Care', 'lines': ['Machine wash cold, inside out', 'Tumble dry low or hang dry', 'Don’t iron directly on the print', 'Don’t dry-clean']},
        {'id': 'ship', 'title': 'Shipping & returns', 'lines': ['Ships in [X] business days', 'Free shipping on orders over $100', 'Returns accepted within [X] days of delivery']},
    ],
}
PRODUCTS = {'sig-tee': PRODUCT, 'sig-cutoff': CUTOFF}

CSS = '''.pd{--pd-spring:cubic-bezier(.3,1.5,.5,1);position:relative;font-family:'Barlow Condensed',sans-serif;color:#E6D7B8;background-color:#0B0A09}
.pd a{color:inherit}
.pd-crumb{position:absolute;display:flex;gap:8px;margin:0;padding:0;list-style:none;font-weight:600;font-size:14px;letter-spacing:.04em;color:#8F8676}
.pd-crumb a{text-decoration:none;transition:color .15s}
.pd-crumb a:hover{color:#E6D7B8}
.pd-crumb li+li::before{content:"/";margin-right:8px;color:#4A443B}
.pd-grid{position:absolute;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.pd-shot{position:relative;margin:0;overflow:hidden;background-color:#1A1917;cursor:zoom-in}
.pd-shot img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .9s cubic-bezier(.2,.7,.2,1),transform-origin .5s ease-out}
.pd-shot:hover img{transform:scale(1.6)}
.pd-ph{position:absolute;z-index:2;left:10px;top:10px;font:700 9.5px/1 'Courier Prime',monospace;letter-spacing:.14em;text-transform:uppercase;color:#B3241B;background-color:rgba(244,239,230,.9);border:1px solid rgba(179,36,27,.5);padding:5px 6px 4px;pointer-events:none}
.pd-need{position:relative;margin:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;background-color:#141210;box-shadow:inset 0 0 0 1px rgba(230,215,184,.1)}
.pd-need b{font:700 12px/1 'Courier Prime',monospace;letter-spacing:.16em;text-transform:uppercase;color:#B3241B;border:2px solid #B3241B;padding:9px 12px 8px;transform:rotate(-4deg)}
.pd-need span{font-weight:600;font-size:14px;letter-spacing:.06em;text-transform:uppercase;color:#8F8676}
.pd-car{position:absolute;display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;overscroll-behavior-x:contain}
.pd-car::-webkit-scrollbar{display:none}
.pd-car .pd-shot{flex:none;scroll-snap-align:start;cursor:default}
.pd-car .pd-shot:hover img{transform:none}
.pd-dots{position:absolute;display:flex;align-items:center;gap:6px}
.pd-dot{width:28px;height:28px;padding:0;border:0;background:transparent;cursor:pointer;display:inline-flex;align-items:center;justify-content:center}
.pd-dot span{display:block;width:18px;height:3px;background-color:rgba(230,215,184,.25);transition:background-color .25s,width .35s cubic-bezier(.2,.9,.25,1)}
.pd-dot.on span{width:30px;background-color:#E3A51C}
.pd-count{font:700 14px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;color:#8F8676;margin-left:auto}
.pd-panel{position:absolute;display:flex;flex-direction:column}
.pd-tags{display:flex;gap:8px}
.pd-tag{font:700 10.5px/1 'Courier Prime',monospace;letter-spacing:.14em;text-transform:uppercase;padding:6px 8px 5px;background-color:#E3A51C;color:#0B0A09}
.pd-tag.ghost{background-color:transparent;color:#CFC3A8;box-shadow:inset 0 0 0 1px rgba(230,215,184,.35)}
.pd-title{margin:14px 0 0;font-family:'Anton',sans-serif;font-weight:400;line-height:.95;text-transform:uppercase;letter-spacing:.01em;color:#E6D7B8}
.pd-meta{margin:8px 0 0;font-weight:600;font-size:17px;color:#8F8676}
.pd-rev{display:flex;align-items:center;gap:10px;margin-top:12px;font-weight:600;font-size:15px;color:#CFC3A8}
.pd-rev svg{color:#5E574C}
.pd-rev a{text-decoration:underline;text-underline-offset:3px;text-decoration-color:rgba(230,215,184,.35)}
.pd-rev a:hover{color:#E3A51C}
.pd-price{margin:18px 0 0;font-weight:800;font-size:28px;letter-spacing:.02em}
.pd-flag{align-self:flex-start;margin-top:10px;border:1px dashed #E0392E;color:#E0392E;font:700 10px/1 'Courier Prime',monospace;letter-spacing:.12em;text-transform:uppercase;padding:6px 8px 5px}
.pd-rule{height:0;margin:24px 0;border-top:1px solid rgba(230,215,184,.14)}
.pd-row{display:flex;align-items:baseline;justify-content:space-between}
.pd-lab{font-weight:700;font-size:15px;letter-spacing:.1em;text-transform:uppercase;color:#CFC3A8}
.pd-lab b{font-weight:600;letter-spacing:.03em;text-transform:none;color:#E6D7B8;margin-left:6px}
.pd-swatches{display:flex;gap:14px;margin-top:12px}
.pd-swatch{width:40px;height:40px;padding:0;border:0;box-shadow:0 0 0 1px rgba(230,215,184,.3);cursor:pointer;transition:box-shadow .2s,transform .2s var(--pd-spring)}
.pd-swatch:hover{transform:translateY(-2px)}
.pd-swatch.on{box-shadow:0 0 0 2px #0B0A09,0 0 0 4px #E6D7B8}
.pd-swatch:focus-visible{outline:2px solid #E3A51C;outline-offset:6px}
.pd-grid.swap,.pd-car.swap{animation:pdswap .5s cubic-bezier(.2,.9,.25,1)}
.pd-grid.swap2,.pd-car.swap2{animation:pdswap2 .5s cubic-bezier(.2,.9,.25,1)}
@keyframes pdswap{from{transform:translateY(12px)}to{transform:none}}
@keyframes pdswap2{from{transform:translateY(12px)}to{transform:none}}
.pd-guide{border:0;padding:4px 0;background:transparent;color:#E6D7B8;font:600 15px/1 'Barlow Condensed',sans-serif;letter-spacing:.03em;text-decoration:underline;text-underline-offset:4px;text-decoration-color:#E3A51C;cursor:pointer}
.pd-guide:hover{color:#E3A51C}
.pd-sizes{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;margin-top:12px}
.pd-sizes.err{animation:pdshake .32s}
.pd-sizes.err2{animation:pdshake2 .32s}
@keyframes pdshake{0%,100%{transform:translateX(0)}25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}
@keyframes pdshake2{0%,100%{transform:translateX(0)}25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}
.pd-size{position:relative;height:52px;border:1.5px solid rgba(230,215,184,.32);background-color:transparent;color:#E6D7B8;font:700 17px/1 'Barlow Condensed',sans-serif;letter-spacing:.04em;cursor:pointer;transition:background-color .15s,border-color .15s,color .15s,transform .15s}
.pd-size:not(:disabled):hover{border-color:#E6D7B8}
.pd-size.on{background-color:#E6D7B8;border-color:#E6D7B8;color:#0B0A09}
.pd-size:not(:disabled):active{transform:scale(.94)}
.pd-size:disabled{cursor:not-allowed;color:rgba(230,215,184,.3);border-color:rgba(230,215,184,.14);text-decoration:line-through;text-decoration-thickness:1.5px}
.pd-note{margin:10px 0 0;font-weight:600;font-size:15px;color:#8F8676}
.pd-err{margin:8px 0 0;min-height:18px;font-weight:700;font-size:15px;color:#E0392E}
.pd-buy{display:flex;gap:10px;margin-top:6px}
.pd-add{position:relative;flex:1;height:60px;display:inline-flex;align-items:center;justify-content:center;gap:10px;border:0;background-color:#E6D7B8;color:#0B0A09;font:800 19px/1 'Barlow Condensed',sans-serif;letter-spacing:.08em;text-transform:uppercase;cursor:pointer;transition:background-color .15s,transform .12s}
.pd-add:hover{background-color:#E3A51C}
.pd-add:active{transform:translate(2px,2px)}
.pd-add.busy{cursor:progress;background-color:#CFC3A8}
.pd-add.done{background-color:#E3A51C}
.pd-add svg{flex:none}
.pd-spin{width:14px;height:14px;border:2px solid rgba(11,10,9,.25);border-top-color:#0B0A09;border-radius:50%;animation:pdspin .7s linear infinite}
@keyframes pdspin{to{transform:rotate(360deg)}}
.pd-wish{flex:none;width:60px;height:60px;display:inline-flex;align-items:center;justify-content:center;padding:0;border:1.5px solid rgba(230,215,184,.32);background:transparent;color:#E6D7B8;cursor:pointer;transition:border-color .15s}
.pd-wish:hover{border-color:#E6D7B8}
.pd-wish .hf{fill:#C42A20;transform-box:fill-box;transform-origin:center;transform:scale(0);transition:transform .4s cubic-bezier(.3,1.6,.5,1)}
.pd-wish.on .hf{transform:scale(1)}
.pd-wish.on .ho{stroke:#C42A20}
.pd-wish.on svg{animation:pdpop .5s cubic-bezier(.3,1.6,.5,1)}
@keyframes pdpop{0%{transform:scale(.7)}55%{transform:scale(1.2)}100%{transform:scale(1)}}
.pd-add:focus-visible,.pd-wish:focus-visible,.pd-size:focus-visible,.pd-guide:focus-visible,.pd-acc button:focus-visible,.pd-dot:focus-visible,.pd-x:focus-visible{outline:2px solid #E3A51C;outline-offset:3px}
.pd-assure{display:flex;flex-direction:column;gap:10px;margin:22px 0 0;padding:0;list-style:none;font-weight:600;font-size:16px;color:#CFC3A8}
.pd-assure li{display:flex;align-items:center;gap:12px}
.pd-assure svg{flex:none;color:#E3A51C}
.pd-acc{border-top:1px solid rgba(230,215,184,.14)}
.pd-acc:last-child{border-bottom:1px solid rgba(230,215,184,.14)}
.pd-acc button{display:flex;align-items:center;justify-content:space-between;width:100%;height:58px;padding:0;border:0;background:transparent;color:#E6D7B8;font:700 17px/1 'Barlow Condensed',sans-serif;letter-spacing:.1em;text-transform:uppercase;cursor:pointer}
.pd-acc button svg{transition:transform .35s cubic-bezier(.2,.9,.3,1.2)}
.pd-acc.open button svg{transform:rotate(45deg)}
.pd-panelx{display:grid;grid-template-rows:0fr;transition:grid-template-rows .45s cubic-bezier(.2,.9,.25,1)}
.pd-acc.open .pd-panelx{grid-template-rows:1fr}
.pd-panelx>div{overflow:hidden}
.pd-panelx ul{margin:0;padding:0 0 18px 18px;font-weight:600;font-size:16px;line-height:1.55;color:#CFC3A8}
.pd-panelx li::marker{color:#E3A51C}
.pd-modal{position:absolute;inset:0;z-index:30;display:flex;align-items:flex-start;justify-content:center;padding-top:120px;visibility:hidden;pointer-events:none;transition:visibility 0s .4s}
.pd-modal.open{visibility:visible;pointer-events:auto;transition:visibility 0s}
.pd-scrim{position:absolute;inset:0;background-color:rgba(11,10,9,.7);opacity:0;transition:opacity .35s}
.pd-modal.open .pd-scrim{opacity:1}
.pd-dialog{position:relative;box-sizing:border-box;padding:28px;background-color:#E6D7B8;background-image:url(/_blob/efc3fc7402b92a4ff5ca1d65d00517f6);box-shadow:inset 0 0 80px rgba(96,62,22,.3),0 30px 60px rgba(0,0,0,.5);color:#0B0A09;transform:translateY(24px) scale(.98);opacity:0;transition:transform .45s cubic-bezier(.2,.9,.25,1),opacity .3s;outline:none}
.pd-modal.open .pd-dialog{transform:none;opacity:1}
.pd-dialog h2{margin:0;font-family:'Anton',sans-serif;font-weight:400;font-size:30px;line-height:1;text-transform:uppercase}
.pd-dialog p{margin:8px 0 0;font-weight:600;font-size:16px;color:#4E453B}
.pd-x{position:absolute;right:14px;top:14px;width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border:0;border-radius:50%;padding:0;background:transparent;color:#0B0A09;cursor:pointer;transition:transform .3s cubic-bezier(.3,1.6,.5,1),background-color .2s}
.pd-x:hover{transform:rotate(90deg);background-color:rgba(11,10,9,.08)}
.pd-table{width:100%;margin-top:18px;border-collapse:collapse;font-weight:700;font-size:17px}
.pd-table th{padding:10px 8px;text-align:left;font-size:13px;letter-spacing:.12em;text-transform:uppercase;border-bottom:2px solid #0B0A09}
.pd-table td{padding:11px 8px;border-bottom:1.5px dashed rgba(11,10,9,.25);font-variant-numeric:tabular-nums}
.pd-table tr.on td{background-color:rgba(227,165,28,.35)}
.pd-dialog .pd-flag{margin-top:16px;border-color:#C42E25;color:#C42E25}
@media (prefers-reduced-motion:reduce){.pd *{animation:none!important;transition:none!important}}'''

HEART = '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path class="hf" d="M12 20.4C6.6 16.5 2.8 13.1 2.8 8.8c0-2.8 2.1-4.9 4.7-4.9 1.8 0 3.4 1 4.5 2.6 1.1-1.6 2.7-2.6 4.5-2.6 2.6 0 4.7 2.1 4.7 4.9 0 4.3-3.8 7.7-9.2 11.6Z"></path><path class="ho" d="M12 20.4C6.6 16.5 2.8 13.1 2.8 8.8c0-2.8 2.1-4.9 4.7-4.9 1.8 0 3.4 1 4.5 2.6 1.1-1.6 2.7-2.6 4.5-2.6 2.6 0 4.7 2.1 4.7 4.9 0 4.3-3.8 7.7-9.2 11.6Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"></path></svg>'
PLUS = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"></path></svg>'
CHECK = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 12.5 9.5 17.5 19.5 6.5" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
X = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"></path></svg>'
TRUCK = '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M2.5 6.5h11v9h-11zM13.5 9.5h4l3 3.2v2.8h-7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"></path><circle cx="6.5" cy="17" r="1.8" fill="none" stroke="currentColor" stroke-width="1.8"></circle><circle cx="17" cy="17" r="1.8" fill="none" stroke="currentColor" stroke-width="1.8"></circle></svg>'
RET = '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 7 4.5 11.5 9 16M5 11.5h10a4.5 4.5 0 0 1 0 9h-3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
STARS = '<svg width="86" height="16" viewBox="0 0 86 16" aria-hidden="true">' + ''.join(f'<path transform="translate({i * 17.5} 0)" d="M8 1.2l2 4.3 4.7.5-3.5 3.2 1 4.6L8 11.5l-4.2 2.3 1-4.6L1.3 6l4.7-.5z" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"></path>' for i in range(5)) + '</svg>'

PANEL = '''<div class="pd-panel" style="left: {{panelX}}; top: {{panelY}}; width: {{panelW}}">
<div class="pd-tags"><span class="pd-tag">New in</span><span class="pd-tag ghost">Drop 01</span></div>
<h1 class="pd-title" style="font-size: {{titleSize}}">{{name}}</h1>
<p class="pd-meta">{{meta}}</p>
<div class="pd-rev">''' + STARS + '''<a href="#">Be the first to review</a></div>
<p class="pd-price">{{price}}</p>
<span class="pd-flag">&#9888; Placeholder — price, photos, colourways, size chart, shipping + returns</span>
<div class="pd-rule"></div>
<div class="pd-lab" id="{{colLabId}}">Colour<b>{{colourName}}</b></div>
<div class="pd-swatches" role="radiogroup" aria-labelledby="{{colLabId}}"><sc-for list="{{swatches}}" as="k" hint-placeholder-count="3"><button class="pd-swatch {{k.cls}}" type="button" role="radio" aria-checked="{{k.on}}" aria-label="{{k.label}}" style="background-color: {{k.hex}}" onClick="{{k.pick}}"></button></sc-for></div>
<div class="pd-row" style="margin-top: 24px"><span class="pd-lab" id="{{sizeLabId}}">Size<b>{{sizeShown}}</b></span><button class="pd-guide" type="button" ref="{{guideBtnRef}}" onClick="{{openGuide}}">Size guide</button></div>
<div class="pd-sizes {{sizesCls}}" role="radiogroup" aria-labelledby="{{sizeLabId}}">
<sc-for list="{{sizes}}" as="s" hint-placeholder-count="6"><button class="pd-size {{s.cls}}" type="button" role="radio" aria-checked="{{s.on}}" aria-label="{{s.label}}" disabled="{{s.out}}" onClick="{{s.pick}}">{{s.size}}</button></sc-for>
</div>
<p class="pd-note">{{fitNote}}</p>
<p class="pd-err" role="alert">{{errMsg}}</p>
<div class="pd-buy">
<button class="pd-add {{addCls}}" type="button" onClick="{{add}}" aria-live="polite"><sc-if value="{{busy}}" hint-placeholder-val="{{ false }}"><span class="pd-spin" aria-hidden="true"></span>Adding</sc-if><sc-if value="{{done}}" hint-placeholder-val="{{ false }}">''' + CHECK + '''Added to bag</sc-if><sc-if value="{{idle}}" hint-placeholder-val="{{ true }}">Add to bag — {{price}}</sc-if></button>
<button class="pd-wish {{wishCls}}" type="button" aria-pressed="{{wished}}" aria-label="{{wishLabel}}" onClick="{{toggleWish}}">''' + HEART + '''</button>
</div>
<ul class="pd-assure"><li>''' + TRUCK + '''Free shipping on orders over $100</li><li>''' + RET + '''Easy returns</li></ul>
<div style="margin-top: 26px">
<sc-for list="{{accs}}" as="a" hint-placeholder-count="4">
<div class="pd-acc {{a.cls}}"><button type="button" aria-expanded="{{a.open}}" aria-controls="{{a.pid}}" onClick="{{a.toggle}}">{{a.title}}''' + PLUS + '''</button>
<div id="{{a.pid}}" class="pd-panelx"><div><ul><sc-for list="{{a.lines}}" as="l" hint-placeholder-count="3"><li>{{l.t}}</li></sc-for></ul></div></div></div>
</sc-for>
</div>
</div>'''

TEMPLATE = '''<x-dc>
<helmet>
''' + FONTS + '''
<style>
body{margin:0;background:#0B0A09}
''' + CSS + '''
</style>
</helmet>
<section class="pd" aria-label="Product" style="width: {{w}}; height: {{h}}">
<ol class="pd-crumb" style="left: {{pad}}; top: {{crumbTop}}"><li><a href="{{homeHref}}">Home</a></li><li><a href="#">Signature</a></li><li aria-current="page">{{name}}</li></ol>
<sc-if value="{{desktop}}" hint-placeholder-val="{{ true }}">
<div class="pd-grid {{galCls}}" style="left: 48px; top: 56px; width: 792px">
<sc-for list="{{imgs}}" as="im" hint-placeholder-count="4"><sc-if value="{{im.has}}" hint-placeholder-val="{{ true }}"><figure class="pd-shot" style="height: 490px" onPointerMove="{{zoom}}" onPointerLeave="{{unzoom}}"><img src="{{im.src}}" alt="{{im.alt}}"><span class="pd-ph" aria-hidden="true">Photo placeholder</span></figure></sc-if><sc-if value="{{im.need}}" hint-placeholder-val="{{ false }}"><figure class="pd-need" style="height: 490px"><b>Real photo needed</b><span>{{im.needLab}}</span></figure></sc-if></sc-for>
</div>
</sc-if>
<sc-if value="{{mobile}}" hint-placeholder-val="{{ false }}">
<div class="pd-car {{galCls}}" ref="{{carRef}}" onScroll="{{onCar}}" role="region" aria-roledescription="carousel" aria-label="Product photos" tabIndex="0" style="left: 0; top: 44px; width: 390px; height: 488px">
<sc-for list="{{imgs}}" as="im" hint-placeholder-count="4"><sc-if value="{{im.has}}" hint-placeholder-val="{{ true }}"><figure class="pd-shot" style="width: 390px; height: 488px" aria-label="{{im.pos}}"><img src="{{im.src}}" alt="{{im.alt}}"><span class="pd-ph" aria-hidden="true">Photo placeholder</span></figure></sc-if><sc-if value="{{im.need}}" hint-placeholder-val="{{ false }}"><figure class="pd-need" style="flex: none; scroll-snap-align: start; width: 390px; height: 488px" aria-label="{{im.pos}}"><b>Real photo needed</b><span>{{im.needLab}}</span></figure></sc-if></sc-for>
</div>
<div class="pd-dots" style="left: 14px; right: 20px; top: 540px">
<sc-for list="{{imgs}}" as="im" hint-placeholder-count="4"><button class="pd-dot {{im.dotCls}}" type="button" aria-label="{{im.pos}}" aria-current="{{im.on}}" onClick="{{im.go}}"><span></span></button></sc-for>
<span class="pd-count" aria-hidden="true">{{imgPos}}</span>
</div>
</sc-if>
''' + PANEL + '''
<div class="pd-modal {{guideCls}}">
<div class="pd-scrim" aria-hidden="true" onClick="{{closeGuide}}"></div>
<div class="pd-dialog" role="dialog" aria-modal="true" aria-labelledby="pd-guide-h" aria-hidden="{{guideHidden}}" tabIndex="-1" ref="{{dialogRef}}" onKeyDown="{{guideKey}}" style="width: {{dialogW}}">
<button class="pd-x" type="button" aria-label="Close size guide" onClick="{{closeGuide}}">''' + X + '''</button>
<h2 id="pd-guide-h">Size guide</h2>
<p>{{name}}, measured flat in inches. {{guideNote}}</p>
<table class="pd-table"><thead><tr><th scope="col">Size</th><th scope="col">Chest width</th><th scope="col">Length</th></tr></thead>
<tbody><sc-for list="{{chart}}" as="r" hint-placeholder-count="6"><tr class="{{r.cls}}"><td>{{r.s}}</td><td>{{r.c}}"</td><td>{{r.l}}"</td></tr></sc-for></tbody></table>
<span class="pd-flag">&#9888; Placeholder — measure your real samples</span>
</div>
</div>
</section>
</x-dc>'''

JS = r'''class Component extends DCLogic {
  product() { const all = this._all || (this._all = __PRODUCTS__); return all[this.props.pid] || all['sig-tee']; }
  isMobile() { return (this.props.layout ?? 'desktop') === 'mobile'; }
  colour() { const p = this.product(), id = this.st('colour', 'black'); return p.colours.find((c) => c.id === id) || p.colours[0]; }
  st(k, d) { const s = this.state; return s && s[k] !== undefined ? s[k] : d; }
  componentDidMount() { this._alive = true; this._timers = new Set(); }
  componentWillUnmount() {
    this._alive = false; cancelAnimationFrame(this._raf);
    this._timers.forEach((t) => clearTimeout(t)); this._timers.clear();
  }
  componentDidUpdate(pp, ps) {
    const s = this.state || {}, p = ps || {};
    if (s.guide && !p.guide && this._dialog) this._dialog.focus();
    if (!s.guide && p.guide && this._guideBtn) this._guideBtn.focus();
  }
  later(fn, ms) { const id = setTimeout(() => { this._timers.delete(id); if (this._alive) fn(); }, ms); this._timers.add(id); return id; }
  add() {
    const p = this.product(), size = this.st('size', null), status = this.st('status', 'idle');
    if (status === 'busy') return;
    if (!size) { this.setState({ err: true, shake: this.st('shake', 0) + 1 }); return; }
    this.setState({ status: 'busy', err: false });
    // stand-in for the stock check / add-to-bag request
    this.later(() => {
      this.setState({ status: 'done' });
      if (typeof this.props.onAdd === 'function') {
        const c = this.colour(); const im = c.imgs.filter((x) => x.src).pop();
        this.props.onAdd({ id: p.id + '-' + c.id, name: p.name, meta: p.fit + ' · ' + c.label, size, img: im.src, price: p.priceNum });
      }
      this.later(() => this.setState({ status: 'idle' }), 1800);
    }, 650);
  }
  toggleWish() {
    const p = this.product();
    if (typeof this.props.onWish === 'function') { this.props.onWish(p.id, !(this.props.wished || {})[p.id]); return; }
    this.setState({ wish: !this.st('wish', false) });
  }
  handlers() {
    if (this._h) return this._h;
    this._h = {
      add: () => this.add(),
      toggleWish: () => this.toggleWish(),
      openGuide: () => this.setState({ guide: true }),
      closeGuide: () => this.setState({ guide: false }),
      guideKey: (e) => { if (e.key === 'Escape') { e.preventDefault(); this.setState({ guide: false }); } },
      dialogRef: (el) => { this._dialog = el; },
      guideBtnRef: (el) => { if (el) this._guideBtn = el; },
      carRef: (el) => { this._car = el; },
      onCar: () => {
        if (this._raf) return;
        this._raf = requestAnimationFrame(() => {
          this._raf = 0; const c = this._car; if (!c) return;
          const i = Math.round(c.scrollLeft / c.clientWidth);
          if (i !== this.st('img', 0)) this.setState({ img: i });
        });
      },
      // pointer-follow zoom, written straight to the element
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
    const m = this.isMobile(), h = this.handlers(), p = this.product();
    const size = this.st('size', null), status = this.st('status', 'idle'), err = this.st('err', false);
    const wished = typeof this.props.onWish === 'function' ? !!(this.props.wished || {})[p.id] : this.st('wish', false);
    const col = this.colour(), imgsC = col.imgs;
    const acc = this.st('acc', 'details'), img = Math.min(this.st('img', 0), imgsC.length - 1), n = imgsC.length, shake = this.st('shake', 0), sw = this.st('swap', 0);
    return Object.assign({}, h, {
      desktop: !m, mobile: m, fitNote: p.fitNote, guideNote: p.guideNote,
      w: m ? '390px' : '1440px', h: m ? '__MH__px' : '__H__px', pad: m ? '20px' : '48px', crumbTop: m ? '14px' : '24px',
      panelX: m ? '20px' : '888px', panelY: m ? '588px' : '56px', panelW: m ? '350px' : '504px', titleSize: m ? '40px' : '54px', dialogW: m ? '350px' : '520px',
      name: p.name, meta: p.fit + ' · ' + col.label, price: p.price, colourName: col.label, colLabId: m ? 'pd-col-lab-m' : 'pd-col-lab',
      galCls: sw ? (sw % 2 ? 'swap' : 'swap2') : '',
      swatches: p.colours.map((c) => ({ label: c.label, hex: c.hex, on: c.id === col.id, cls: c.id === col.id ? 'on' : '',
        pick: () => { if (c.id === col.id) return; this.setState({ colour: c.id, img: 0, swap: sw + 1 }); if (this._car) this._car.scrollTo({ left: 0 }); } })), homeHref: m ? 'HomeMobile.dc.html' : 'Home.dc.html',
      imgs: imgsC.map((im, i) => ({ src: im.src || '', alt: im.alt || '', has: !!im.src, need: !im.src, needLab: col.label + ' \u00b7 ' + (im.need || ''), pos: 'Photo ' + (i + 1) + ' of ' + n, on: i === img, dotCls: i === img ? 'on' : '',
        go: () => { const c = this._car; if (c) c.scrollTo({ left: i * c.clientWidth, behavior: 'smooth' }); } })),
      imgPos: (img + 1) + ' / ' + n,
      sizeLabId: m ? 'pd-size-lab-m' : 'pd-size-lab', sizeShown: size || '',
      sizes: p.sizes.map((s) => {
        const out = p.sold.indexOf(s) >= 0;
        return { size: s, out, on: size === s, cls: size === s ? 'on' : '', label: 'Size ' + s + (out ? ', sold out' : ''),
          pick: () => this.setState({ size: s, err: false }) };
      }),
      sizesCls: err ? (shake % 2 ? 'err' : 'err2') : '',
      errMsg: err ? 'Pick a size first.' : '',
      busy: status === 'busy', done: status === 'done', idle: status === 'idle',
      addCls: status === 'busy' ? 'busy' : status === 'done' ? 'done' : '',
      wished, wishCls: wished ? 'on' : '', wishLabel: (wished ? 'Remove ' : 'Save ') + p.name + (wished ? ' from wishlist' : ' to wishlist'),
      accs: p.acc.map((a) => ({ title: a.title, pid: 'pd-acc-' + a.id + (m ? '-m' : ''), open: acc === a.id, cls: acc === a.id ? 'open' : '',
        lines: a.lines.map((t) => ({ t })), toggle: () => this.setState({ acc: acc === a.id ? null : a.id }) })),
      guideCls: this.st('guide', false) ? 'open' : '', guideHidden: !this.st('guide', false),
      chart: p.chart.map((r) => ({ s: r[0], c: r[1], l: r[2], cls: r[0] === size ? 'on' : '' }))
    });
  }
}'''

def build():
    js = JS.replace('__PRODUCTS__', json.dumps(PRODUCTS, ensure_ascii=False)).replace('__MH__', str(PDP_MH)).replace('__H__', str(PDP_H))
    props = '{"layout":{"editor":"enum","options":["desktop","mobile"],"default":"desktop"},"pid":{"editor":"enum","options":["sig-tee","sig-cutoff"],"default":"sig-tee"},"onAdd":{"editor":null},"onWish":{"editor":null},"wished":{"editor":null},"$preview":{"width":1440,"height":' + str(PDP_H) + '}}'
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Product detail — Signature Tee</title>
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
    open(P + 'ProductDetail.dc.html', 'w').write(html)

def import_block(layout, store=False, pid=None):
    w, h = (1440, PDP_H) if layout == 'desktop' else (390, PDP_MH)
    hooks = ' on-add="{{storeAdd}}" on-wish="{{storeWish}}" wished="{{wishMap}}"' if store else ''
    p = f' pid="{pid}"' if pid else ''
    return f'<dc-import name="ProductDetail" layout="{layout}"{p}{hooks} hint-size="{w}px,{h}px"></dc-import>'

if __name__ == '__main__':
    build(); print('ok')
