"""Build the FILTHY CASUAL Design System artifact from the same sources as the site.

The component previews are not redrawn by hand: they call the generators the canvas
uses (tools/canvas/gifting.py for the ransom tag and placeholder stamp, rail2.py for the
product card and chevrons, pdp.py for sizes/swatches/buttons, checkout.py for fields) and
copy the exact CSS rules out of them. Hex colours are then swapped for token variables,
so a token edit on the Design System page flows into every preview.

Run:  python3 design-system/build_ds.py   ->  design-system/artifact/project/...
"""
import json
import os
import re
import sys
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools", "canvas"))
import gifting  # noqa: E402
import rail2  # noqa: E402
import pdp  # noqa: E402
import checkout  # noqa: E402
import footer  # noqa: E402

OUT = os.path.join(HERE, "artifact", "project")
CANVAS = os.path.join(ROOT, "design", "canvas")

# Canvas asset id -> Design System asset id (copied with copy_asset; same bytes).
BLOBS = json.load(open(os.path.join(HERE, "assets.json")))
BLOB = {a["from"]: a["id"] for a in BLOBS["assets"]}
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Ultra'
         '&family=Barlow+Condensed:wght@600;700;800&family=Courier+Prime:wght@400;700&display=swap">')


# ---------- CSS extraction ----------
def rules(css):
    """Split a stylesheet into top-level rules, keeping nested blocks (@keyframes) whole. O(n)."""
    out, depth, start = [], 0, 0
    for j, ch in enumerate(css):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                out.append(css[start:j + 1].strip())
                start = j + 1
    return out


def pick(css, prefixes, keyframes=()):
    keep = []
    for r in rules(css):
        sel = r[:r.index("{")].strip()
        if sel.startswith("@keyframes"):
            if sel.split()[1] in keyframes:
                keep.append(r)
        elif sel.startswith("@"):
            continue
        elif any(s.strip().startswith(p) for s in sel.split(",") for p in prefixes):
            keep.append(r)
    return "\n".join(keep)


def alpha_mix(m):
    a = float(m.group(1))
    return f"color-mix(in srgb,var(--text) {a * 100:g}%,transparent)"


# On the ground (UI that follows the theme): parchment text on ink flips to ink text on parchment.
GROUND = [("outline:2px solid #E3A51C", "outline:2px solid var(--focus)"),
          ("background-color:#E3A51C;color:#0B0A09", "background-color:var(--mustard);color:var(--ink)"),
          ("background-color:#F2EBDD;color:#0B0A09", "background-color:var(--tape);color:var(--ink)"),
          ("#E6D7B8", "var(--text)"), ("#0B0A09", "var(--surface)"), ("#CFC3A8", "var(--text-2)"),
          ("#8F8676", "var(--text-3)"), ("#141210", "var(--surface-raised)"), ("#E3A51C", "var(--mustard)"),
          ("#B3241B", "var(--crimson)"), ("#9E1F19", "var(--crimson-deep)"), ("#E0392E", "var(--signal)"),
          ("#E0574D", "var(--error)"), ("#C42E25", "var(--error-line)"), ("#F2EBDD", "var(--tape)")]
# Signature craft (ransom tag, stamp, mouth): fixed brand colours, never flipped by theme.
CONST = [("#0B0A09", "var(--ink)"), ("#E6D7B8", "var(--parchment)"), ("#E3A51C", "var(--mustard)"),
         ("#B3241B", "var(--crimson)"), ("#9E1F19", "var(--crimson-deep)"), ("#E9DCBE", "var(--scrap-cream)"),
         ("#CFC5AE", "var(--scrap-stone)"), ("#15120F", "var(--scrap-black)"), ("#8E1C14", "var(--scrap-red)"),
         ("#EFE3C8", "var(--scrap-paper-text)"), ("#E2D3B1", "var(--tag-paper)"), ("#6B120B", "var(--blood)"),
         ("#7A1A0E", "var(--blood-wet)"), ("#E0392E", "var(--signal)")]


def tokenise(css, table):
    for a, b in table:
        css = css.replace(a, b).replace(a.lower(), b)
    if table is GROUND:
        css = re.sub(r"rgba\(230,215,184,([.\d]+)\)", alpha_mix, css)
    return css


def styles_only(html, table):
    """Swap colours inside style="" attributes only (SVG fill attributes cannot take var())."""
    return re.sub(r'style="([^"]*)"', lambda m: 'style="' + tokenise(m.group(1), table) + '"', html)


def blobs(s):
    return re.sub(r"/_blob/([0-9a-f]{32})", lambda m: "/_blob/" + BLOB.get(m.group(1), m.group(1)), s)


BASE = """body{margin:0;background-color:var(--surface);color:var(--text);font-family:var(--font-ui)}
.stage{display:flex;flex-wrap:wrap;align-items:flex-start;gap:24px;padding:24px;box-sizing:border-box;background-color:var(--surface);color:var(--text);min-height:100vh}
a{color:inherit;text-decoration:none}
.cap{margin:10px 0 0;font:600 15px/1.2 var(--font-ui);letter-spacing:.02em;color:var(--text-3)}
.cap b{font-weight:700;color:var(--text-2)}"""


def card(group, height, subtitle, css, body, script="", width=None):
    w = f" width={width}" if width else ""
    doc = (f'<!-- @dsCard group="{group}" height={height}{w} subtitle="{subtitle}" -->\n{FONTS}\n'
           f"<style>\n{BASE}\n{css}\n</style>\n{body}\n")
    if script:
        doc += f"<script>\n{script}\n</script>\n"
    return blobs(doc)


# ---------- components ----------
def ransom_tag():
    css = pick(gifting.GIFT_CSS, [".gtile", ".sr", ".rn", ".rl", ".rj", ".rb-", ".worn"],
               ["rnjit", "rnblink", "rnwander", "rnbulb", "rndrip"])
    css = tokenise(css, CONST) + "\n.gtile{position:relative!important;flex:none}\n.gtile img{filter:none}"
    wall = gifting.WALL_T
    tiles = []
    for label, seed, z, iris, w, h in (("Shop all", 21, .8, "ir-c", 330, 230), ("Men’s Wear", 23, .74, "ir-m", 330, 230)):
        tiles.append(f'<div><a class="gtile" href="#" style="width: {w}px; height: {h}px"><img src="{wall}" alt="">'
                     f'<div class="ggrime" aria-hidden="true"></div>{gifting.tag(label, seed, z, iris)}</a></div>')
    body = (gifting.DEFS + '<div class="stage">' + "".join(tiles) +
            '<p class="cap" style="flex-basis:100%"><b>Hover or focus</b> a tag: it lifts, the letters jitter, the eye opens and bleeds.</p></div>')
    return card("Signature", 330, "Cut-out letters, tape, an eye that opens and bleeds", css, styles_only(body, CONST), width=760)


def placeholder_stamp():
    css = pick(gifting.GIFT_CSS, [".ph-stamp"]) + "\n" + pick(rail2.CSS, [".pr-flag"])
    css += "\n" + re.search(r"\.worn\{[^}]*\}", open(os.path.join(CANVAS, "Gifting.dc.html")).read()).group(0)
    css = tokenise(css, CONST)
    css += "\n.well{position:relative;width:300px;height:190px;background-color:var(--surface-raised);outline:1px solid color-mix(in srgb,var(--text) 16%,transparent)}"
    body = (f'<div class="stage"><div class="well">{gifting.stamp(1)}</div>'
            f'<div class="well">{gifting.stamp(1, "Coming soon", "Women’s drop in the works")}</div>'
            '<div style="flex-basis:100%"><span class="pr-flag">&#9888; Placeholder — swap photos + prices</span></div></div>')
    return card("Signature", 300, "Marks every spot still waiting for a real photo", css, styles_only(body, CONST), width=700)


def mouth_cart():
    src = open(os.path.join(CANVAS, "Watchers.dc.html")).read()
    a = src.index('<a class="ic mouth"')
    b = src.index("</a>", a) + 4
    mouth = src[a:b].replace('href="#"', 'href="#" style="width: 64px"', 0)
    style = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", src, re.S))
    css = pick(style, [".mouth", ".ic"], ["mchat", "mspark", "mdrop", "mlick", "mswing"])
    css = tokenise(css, CONST)
    css += ("\n.strip{display:flex;align-items:center;gap:28px;padding:22px 28px;background:var(--parchment) url(/_blob/efc3fc7402b92a4ff5ca1d65d00517f6);"
            "box-shadow:var(--shadow-paper)}\n.strip .ic{display:inline-flex;align-items:center;justify-content:center}\n"
            ".strip .cap{margin:0;color:#3A322A}")
    body = (f'<div class="stage"><div class="strip">{mouth}<p class="cap"><b style="color:var(--ink)">Bag count</b> hangs on the lip ring. '
            'Hover: the jaw drops and the ring swings. Add to bag: it chomps.</p></div></div>')
    return card("Signature", 140, "The bag button in the navbar", css, body)


def chevron():
    css = tokenise(pick(rail2.CSS, [".pr-arr", ".pr-count"]), GROUND)
    body = (f'<div class="stage" style="align-items:center;gap:6px">'
            f'<span class="pr-count" aria-hidden="true"><b>1</b> / 3</span>'
            f'<button class="pr-arr pv" type="button" aria-label="Previous products" disabled>{rail2.CHEV_L}</button>'
            f'<button class="pr-arr nx" type="button" aria-label="Next products">{rail2.CHEV_R}</button>'
            '<p class="cap" style="flex-basis:100%">Disabled at the start of the rail. <b>Hover</b>: the ring fills and the chevron nudges.</p></div>')
    return card("Actions", 150, "Rail arrows: simple chevrons in a thin ring", css, body)


def buttons():
    pd_css = pick(pdp.CSS, [".pd-add", ".pd-spin", ".pd-buy"], ["pdspin"])
    co_css = pick(checkout.CO_CSS, [".cx-pay", ".cx-spin"], ["cxspin"])
    ft_css = pick(footer.CSS, [".ft-btn"])
    link = pick(gifting.GIFT_CSS, [".gall"])
    css = tokenise(pd_css + "\n" + co_css + "\n" + link, GROUND) + "\n" + tokenise(ft_css, CONST)
    css += ("\n.pd-add:hover,.pd-add.done,.cx-pay:hover,.cx-pay.done{color:var(--ink)}"   # label stays ink on the mustard fill in both themes
            "\n.col{display:flex;flex-direction:column;gap:14px;width:420px}\n.row{display:flex;gap:10px}"
            "\n.paper{display:flex;align-items:center;gap:12px;padding:16px;background:var(--parchment) url(/_blob/efc3fc7402b92a4ff5ca1d65d00517f6)}")
    check = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 12.5 9.5 17.5 19.5 6.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
    body = ('<div class="stage"><div class="col">'
            '<div class="row"><button class="pd-add" type="button">Add to bag — $26</button></div>'
            f'<div class="row"><button class="pd-add done" type="button">{check}Added</button><button class="pd-add busy" type="button" aria-label="Adding"><span class="pd-spin"></span></button></div>'
            '<button class="cx-pay" type="button">Pay $60.13</button>'
            '</div><div class="col" style="width:300px">'
            '<div><a class="gall" href="#">View all</a></div>'
            '<div class="paper"><button class="ft-btn" type="button">Join</button><span class="cap" style="margin:0;color:#3A322A">The ink button lives on paper.</span></div>'
            '<p class="cap">Name the thing: <b>Shop Drop 01</b>, <b>See the back print</b>. Never "Explore the collection".</p>'
            '</div></div>')
    return card("Actions", 330, "Square, uppercase, mustard on hover; the label names the action", css, body, width=800)


def tags():
    css = pick(pdp.CSS, [".pd-tag", ".pd-tags"]) + "\n" + pick(rail2.CSS, [".pc2-badge"])
    css = tokenise(css, GROUND) + "\n.pc2-badge{position:static!important}"
    body = ('<div class="stage" style="align-items:center">'
            '<span class="pd-tag">New in</span><span class="pd-tag ghost">Oversized fit</span>'
            '<span class="pc2-badge tape">Drop 01</span><span class="pc2-badge mustard">New in</span><span class="pc2-badge sale">Sale</span>'
            '<p class="cap" style="flex-basis:100%">Courier appears only here and on placeholder stamps. Keep tags to one or two words.</p></div>')
    return card("Labels", 140, "Courier tags and photo badges", css, body)


def product_card():
    css = pick(rail2.CSS, [".pc2", ".pr "], ["hpop", "hburst"])
    css = tokenise(css, GROUND) + "\n.pc2{opacity:1!important;transform:none!important}\n.pc2-img:hover img{transform:scale(1.04)}"
    cards = []
    for name, meta, price, img, badge in (("Signature Tee", "Oversized fit · 4 colours", "$26.00", "/_blob/00b2d5ed9d3dc69e78a87fd5b6e5eb9b", ("tape", "Drop 01")),
                                          ("Signature Cutoff", "Regular fit · 5 colours", "$24.00", "/_blob/0f8b7155f405c3e6dbbb0e21839d2f01", ("mustard", "New in"))):
        cards.append(f'''<article class="pc2" style="width: 300px">
<div class="pc2-img" style="height: 375px"><img src="{img}" alt="{name}, flat lay" draggable="false"><a class="pc2-link" href="#" aria-label="{name}"></a>
<span class="pc2-badge {badge[0]}">{badge[1]}</span>
<button class="pc2-wish" type="button" aria-pressed="false" aria-label="Save {name}">{rail2.HEART}</button></div>
<div class="pc2-info"><a class="pc2-name" href="#" style="font-size: 18px">{name}</a><p class="pc2-meta">{meta}</p><p class="pc2-price" style="font-size: 19px"><span>{price}</span></p></div>
</article>''')
    body = '<div class="stage">' + "".join(cards) + '</div>'
    script = "FilthyCasual.toggle(document.querySelectorAll('.pc2-wish'));"
    return card("Commerce", 560, "Clean product photo, badge, wishlist heart, name, meta, price", css, body, script, width=700)


def size_picker():
    css = pick(pdp.CSS, [".pd-sizes", ".pd-size", ".pd-lab", ".pd-note", ".pd-err", ".pd-row", ".pd-guide"], ["pdshake", "pdshake2"])
    css = tokenise(css, GROUND) + "\n.wrap{width:420px}"
    sizes = ["S", "M", "L", "XL", "XXL", "3XL"]
    btns = "".join(f'<button class="pd-size{" on" if s == "L" else ""}" type="button" aria-pressed="{"true" if s == "L" else "false"}"'
                   f'{" disabled" if s == "3XL" else ""} aria-label="Size {s}{", sold out" if s == "3XL" else ""}">{s}</button>' for s in sizes)
    body = (f'<div class="stage"><div class="wrap"><span class="pd-lab">Size <b>L</b></span><div class="pd-sizes" role="group" aria-label="Size">{btns}</div>'
            '<p class="pd-note">Oversized, boxy fit. Runs a little small, so between sizes, go up one.</p></div></div>')
    script = ("var lab=document.querySelector('.pd-lab b');"
              "FilthyCasual.select(document.querySelector('.pd-sizes'), '.pd-size', 'aria-pressed', function(b){lab.textContent=b.textContent;});")
    return card("Commerce", 190, "Selected, available and sold-out sizes", css, body, script)


def swatches():
    css = tokenise(pick(pdp.CSS, [".pd-swatches", ".pd-swatch", ".pd-lab"]), GROUND)
    css = "body{--pd-spring:cubic-bezier(.3,1.5,.5,1)}\n" + css
    cols = pdp.PRODUCT["colours"]
    btns = "".join(f'<button class="pd-swatch{" on" if i == 0 else ""}" type="button" role="radio" aria-checked="{"true" if i == 0 else "false"}" '
                   f'aria-label="{c["label"]}" data-label="{c["label"]}" style="background-color: {c["hex"]}"></button>' for i, c in enumerate(cols))
    body = (f'<div class="stage"><div><span class="pd-lab">Colour <b>{cols[0]["label"]}</b></span>'
            f'<div class="pd-swatches" role="radiogroup" aria-label="Colour">{btns}</div>'
            '<p class="cap">Swatch fills are the garment’s own colour, not tokens. Signature Tee shown.</p></div></div>')
    script = ("var lab=document.querySelector('.pd-lab b');"
              "FilthyCasual.select(document.querySelector('.pd-swatches'), '.pd-swatch', 'aria-checked', function(b){lab.textContent=b.dataset.label;});")
    return card("Commerce", 150, "Colour picker: square swatches, ringed when chosen", css, body, script)


def text_field():
    css = tokenise(pick(checkout.CO_CSS, [".cx-f", ".cx-l", ".cx-in", ".cx-note", ".cx-row"]), GROUND)
    css += "\n.wrap{display:grid;grid-template-columns:1fr 1fr;gap:20px;width:640px}"
    body = ('<div class="stage"><div class="wrap">'
            '<div class="cx-f"><label class="cx-l" for="e1">Email</label><input id="e1" class="cx-in" type="email" placeholder="you@email.com" autocomplete="email">'
            '<p class="cx-note">We send the receipt here.</p></div>'
            '<div class="cx-f bad"><label class="cx-l" for="e2">ZIP code <em id="e2m">Check the ZIP</em></label>'
            '<input id="e2" class="cx-in" value="7870" inputmode="numeric" aria-invalid="true" aria-describedby="e2m"></div>'
            '</div></div>')
    return card("Forms", 160, "Label above, raised field, mustard focus, error on the label line", css, body, width=720)


def cover():
    return '''<!-- @dsCard height=300 -->
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Barlow+Condensed:wght@600&display=swap">
<style>
body{margin:0;background-color:var(--surface)}
.cv{position:relative;width:960px;height:300px;overflow:hidden;background-color:var(--surface)}
.cv svg{position:absolute;left:0;top:0}
.ink{fill:var(--ink)}.paper{fill:var(--parchment)}.mustard{fill:var(--mustard)}.crimson{fill:var(--crimson)}.bone{fill:var(--bone)}
.tag{fill:var(--tag-paper)}.scrap{fill:var(--scrap-black)}
.name{position:absolute;left:40px;bottom:58px;margin:0;max-width:440px;font:400 84px/.92 var(--font-display);letter-spacing:.01em;text-transform:uppercase;color:var(--text)}
.tl{position:absolute;left:40px;bottom:30px;margin:0;max-width:440px;font:600 14px/1.2 var(--font-ui);letter-spacing:.02em;color:var(--text-3)}
</style>
<div class="cv">
<svg width="960" height="300" viewBox="0 0 960 300" aria-hidden="true">
<!-- blocks: parchment 300x300 slab (radius-none), mustard 180x120, crimson 120x180, bone 60x60; ink ground shows between.
     arrangement: one tall paper slab bleeding off the top and right, satellites stacked off-grid like taped scraps.
     pattern: ransom scraps (the brand cuts letters from mixed paper), six square scraps rotated a few degrees, sized from space-30/space-40/space-60.
     steps: space-12 gaps, space-30/40/60 scrap sides, radius-none on every block. -->
<rect class="paper" x="660" y="-20" width="320" height="340"></rect>
<rect class="mustard" x="540" y="40" width="180" height="120" transform="rotate(-3 630 100)"></rect>
<rect class="crimson" x="500" y="150" width="120" height="180" transform="rotate(2 560 240)"></rect>
<rect class="bone" x="612" y="196" width="60" height="60" transform="rotate(-6 642 226)"></rect>
<rect class="scrap" x="700" y="40" width="60" height="60" transform="rotate(5 730 70)"></rect>
<rect class="tag" x="780" y="120" width="40" height="40" transform="rotate(-7 800 140)"></rect>
<rect class="crimson" x="840" y="60" width="30" height="30" transform="rotate(9 855 75)"></rect>
<rect class="mustard" x="720" y="190" width="40" height="40" transform="rotate(-4 740 210)"></rect>
<rect class="scrap" x="850" y="200" width="60" height="60" transform="rotate(3 880 230)"></rect>
<rect class="ink" x="790" y="230" width="30" height="30" transform="rotate(-8 805 245)"></rect>
</svg>
<p class="name">Filthy Casual</p>
<p class="tl">Gym to street. Square, loud once, quiet everywhere else.</p>
</div>
'''


# ---------- the bundle: small shared behaviours the previews (and later React) use ----------
BUNDLE = r"""/* @ds-bundle: {"format":4,"namespace":"FilthyCasual","components":[]} */
/* FILTHY CASUAL — shared UI behaviours. Plain DOM, no dependencies. */
window.FilthyCasual = (function () {
  /** Single choice in a group (sizes, swatches). Disabled items are skipped.
   *  One listener on the container (event delegation): O(1) listeners, O(k) to clear k siblings on a pick. */
  function select(container, itemSel, ariaAttr, onSelect) {
    if (!container) return function () {};
    function onClick(e) {
      var b = e.target.closest(itemSel);
      if (!b || b.disabled || !container.contains(b)) return;
      container.querySelectorAll(itemSel).forEach(function (x) { x.classList.remove('on'); x.setAttribute(ariaAttr, 'false'); });
      b.classList.add('on'); b.setAttribute(ariaAttr, 'true');
      if (onSelect) onSelect(b);
    }
    container.addEventListener('click', onClick);
    return function cleanup() { container.removeEventListener('click', onClick); };
  }
  /** On/off buttons (wishlist heart). */
  function toggle(buttons) {
    var off = [];
    Array.prototype.forEach.call(buttons, function (b) {
      function onClick() { var on = b.classList.toggle('on'); b.setAttribute('aria-pressed', on ? 'true' : 'false'); }
      b.addEventListener('click', onClick);
      off.push(function () { b.removeEventListener('click', onClick); });
    });
    return function cleanup() { off.forEach(function (f) { f(); }); };
  }
  return { select: select, toggle: toggle };
})();
"""


# ---------- guidelines ----------
COMP_README = {
    "RansomTag": """# RansomTag
The signature button: a label cut from mixed paper, taped on, with an eye that opens and bleeds on hover. Use it only on category tiles and the end card of a product rail.

**Consumer provides:** the label (one to three short words, e.g. "Shop all", "Men’s Wear"), the link, a seed (a whole number that fixes the letter layout so it never reshuffles between renders), a scale `z` (0.8 desktop, 0.6 mobile) and the iris (`ir-c` crimson or `ir-m` mustard). It sits inside a `.gtile` link, which carries hover and focus.

- Do generate it with `tag(label, seed, z, iris)` in `tools/canvas/gifting.py`. Never type the letters by hand.
- Do keep one ransom tag per tile, and only a few per page. It is one of the four loud moments.
- Don't use it for form actions (Pay, Add to bag). Those use Button.
- Don't recolour the scraps. They come from `scrap-*`, `crimson` and `mustard`.
- Motion: lift on `ease-spring`; the eye and blood use transform and opacity only. Reduced motion turns it off.""",
    "PlaceholderStamp": """# PlaceholderStamp
A red rubber-stamp mark on every image spot still waiting for a real photo of a real person. It comes off when the photo lands.

**Consumer provides:** the line ("Placeholder", or "Coming soon" for an unreleased collection) and a sub-line ("Real photo needed"). It positions itself in the top-left of its well.

- Do stamp any people photo that is a stand-in. The founder's rule is real photos only.
- Do use the dashed flag (`pr-flag`) for whole-section notes, like "Placeholder — swap photos + prices".
- Don't ship to production with a stamp visible. The launch checklist is: no `signal` red left on the site.
- Uses `signal` and Courier. Courier lives only here and in Tag.""",
    "MouthCart": """# MouthCart
The bag button in the Watchers navbar: a mouth with a gold grill, and the item count on a tag hanging from the lip ring.

**Consumer provides:** the bag count (from the store) and the link to the bag drawer. It always sits on the parchment navbar strip, in both themes.

- Do update the count tag and set `aria-label` to "Cart, N items".
- Do trigger the chomp (`.chA`/`.chB` classes in `tools/canvas/store.py`) when an item is added.
- Don't place it anywhere but the navbar. Mobile uses the same mouth at a smaller size.
- Focus ring is `crimson-deep` because it sits on paper.""",
    "ChevronButton": """# ChevronButton
Previous and next arrows for product rails: a plain chevron inside a thin round ring that fills on hover.

**Consumer provides:** direction (`pv` or `nx`), the `aria-label` ("Previous products"), `aria-controls` pointing at the rail, and `disabled` at either end.

- Do pair it with the "1 / 3" count to its left.
- Don't box it. The founder rejected boxed arrow buttons.
- The ring is the only circle in the UI besides eyes and the heart button (`radius-round`).""",
    "Button": """# Button
Square, uppercase Barlow Condensed 800 buttons that turn mustard on hover and press 2px down-right.

**Consumer provides:** a label that names the action ("Add to bag — $26", "Pay $60.13", "Join"), the state (`busy` shows the spinner, `done` shows a check), and `type="button"`.

- Primary (`pd-add`): `text` fill, `surface` label, mustard hover. On Parchment this becomes the ink button.
- Large (`cx-pay`): checkout only, 68px tall.
- Ink on paper (`ft-btn`): the footer signup, always ink on parchment.
- Text link (`gall`): beside section titles, 2px mustard underline.
- Don't use pill shapes, gradients, or white "generic" buttons. Don't write "Explore" or "Discover".""",
    "Tag": """# Tag
Short Courier labels: product tags on the product page, and badges on product photos.

**Consumer provides:** one or two words and the kind (`pd-tag` mustard or `ghost`; badge `tape`, `mustard` or `sale`).

- Do keep them uppercase Courier 700 at 10.5px.
- Don't use Courier anywhere else except PlaceholderStamp.
- Text on mustard and tape is always `ink`.""",
    "ProductCard": """# ProductCard
The product tile used in rails and the shop grid: a clean product photo, a badge, a wishlist heart, then name, meta and price.

**Consumer provides:** product name, meta ("Regular fit · 5 colours"), price, image URL and alt text, an optional badge, the link, and the wish state. Card width is 330px on desktop and 250px on mobile; image height 412px and 312px.

- Do keep the photo clean: no texture or grime on the garment. The filth lives in the frame.
- Do show quick add (size buttons) on hover on desktop, and with the + button on mobile (`tools/canvas/rail2.py`).
- Don't add ratings until there are real reviews. The rating only shows when the data has one.""",
    "SizePicker": """# SizePicker
A six-column grid of square size buttons with selected, available and sold-out states.

**Consumer provides:** the size list, which sizes are sold out, the selected size, and a fit note for this product.

- Sold out sizes stay visible, struck through and disabled, so shoppers see the full run.
- If someone presses Add to bag with no size, the grid shakes (`pdshake`) and the error shows in `signal`.
- Write the fit note from the real blank: "Runs a little small, so between sizes, go up one" (tee), "true to size" (cutoff).""",
    "ColourSwatch": """# ColourSwatch
Square colour swatches in a radiogroup, with a double ring on the chosen one. The chosen colour's name sits next to the label.

**Consumer provides:** each colour's label and hex (from the garment, not from tokens) and the selected id. Changing colour swaps the gallery.

- Do use real garment colours: Black, Grey, Coffee, Apricot for the tee; Black, Washed Black, Grey, Coffee, Blue for the cutoff.
- Don't round them. Square like everything else.""",
    "TextField": """# TextField
A label above a raised field. The field gets a mustard border and ring on focus, and an error-red border with the message on the label line when it fails.

**Consumer provides:** label text, input type and `autocomplete`, an optional hint (note) and an error message.

- Do put the error on the label line, right-aligned, and link it with `aria-describedby`; set `aria-invalid`.
- Do validate on blur and on submit, never while typing the first time.
- The placeholder colour is a hint only and does not meet 4.5:1; never put needed information in a placeholder.
- On Parchment (footer signup), use the 2px `line-strong` border and the `shadow-hard` focus.""",
}

README = """FILTHY CASUAL is a gym-to-street clothing brand. The site is dark, square and quiet, with four loud moments: the Watchers navbar, the ransom-note tags, the mouth cart and the Drop 01 hero. Build on these rules; never rebuild a look-alike of a component that already exists.

## Content fundamentals
- **"Filthy" appears once per page**, in the hero: *Too filthy to be ordinary.* Everything else is plain words.
- **Calls to action name the thing.** Write "Shop Drop 01", "See the back print", "Shop all gym", "Add to bag — $26". Never "Explore the collection" or "Discover more".
- **Voice:** short, direct, a little dry. Second person ("your order"), no exclamation marks, no emoji, no puns stacked on puns.
- **Case:** headlines, buttons, labels and tags are uppercase. Body copy and notes are sentence case.
- **Claims:** only what is true of the real blank. "100% cotton", "Runs a little small"; no GSM numbers until measured.
- **Don't copy other brands' concepts or copy** (no "Gifts for him", no student discount banner). Structure comes from FILTHY CASUAL's own meaning: gym to street, the collections, limited drops.

## Visual foundations
- **Colour:** the page is `surface` (ink). Text is `text`, labels `text-2`, notes `text-3`. `mustard` is the only accent (hover fills, the focus ring, link underlines, the 'New in' tag). `crimson` is for sale and the ransom letters. `signal` is reserved for PLACEHOLDER marks and the size error. No purple, no gradient washes, no glass.
- **Themes:** Ink is the default. Use Parchment for the navbar strip, the footer and paper panels; the same components flip (the primary button becomes ink on paper; the focus ring becomes `crimson-deep`).
- **Type:** Anton for uppercase headlines (`display-xl` to `display-s`, `hero`). Barlow Condensed 600–800 for everything a shopper reads or presses (`button`, `price`, `name`, `label`, `body`). Courier Prime only in `tag` and `stamp`. Ultra only inside ransom letters.
- **Spacing:** desktop layouts are 1440 wide with `space-120` side padding; mobile is 390 wide with `space-20`. `space-8` is the default gap.
- **Shape:** square corners everywhere (`radius-none`). `radius-round` only for true circles: eyes, the chevron ring, the heart button. Ink outlines and torn edges (clip-path polygons) instead of shadows.
- **Shadows:** no soft drop shadows on UI. `shadow-paper` burns the edge of paper panels, `shadow-tag` is inside the ransom tag, `shadow-hard` is the footer field's focus.
- **Imagery:** real photos of real people only. Product photos stay clean so the garment is the star; texture (paper, grime, mold) lives in the frame. Any stand-in carries a PlaceholderStamp.
- **Motion:** `ease-out` for entrances, drawers and rail glides; `ease-spring` for hover pops. Animate transform and opacity only. Scroll reveals use CSS scroll-driven animation inside `@supports`; everything respects `prefers-reduced-motion`.
- **States:** hover turns fills mustard with ink text; press moves 2px down-right; disabled drops to 30% and strikes through sizes; focus is a solid 2px `focus` ring at 3px offset on every interactive element.

## Iconography
- Inline SVG, drawn in `currentColor`, 2px strokes with round caps and joins, on a 24px grid: the chevrons, heart, check, plus and close.
- No icon font and no emoji. The ⚠ glyph appears only inside placeholder flags.
- Illustration is hand-built SVG (eyes, blood, the mouth) and belongs to the signature components only.

## Never
Running announcement stripes; illustrated or poster versions of people; cartoon monster hands; a wobbling logo; plain white buttons; boxed arrows; pill buttons; rounded SaaS cards; Inter; typewriter font everywhere.
"""

ASSET_GROUPS = {
    "Logo": ("m", ["779f18fb7fa68f8cac575eb21e5b6f13"], "# Logo\nThe torn-paper FILTHY CASUAL logo, taped onto the navbar and footer. Use the file as is. It never moves on hover, and is never redrawn or recoloured.\n"),
    "Textures": ("s", ["efc3fc7402b92a4ff5ca1d65d00517f6", "6814b11300f1c491beda6b9c5fb7cf1b", "9870706837a97aa218bac3c6917546ad",
                       "a05433edacfde1c339fdb07b39dc679c", "7e97e77ddad74a4be3618df3bd626b5c", "3fe6172dbff58c26381f5945b9c512c1",
                       "b6aa63a9f9692ffe0f8484174ed1c1dd"],
                 "# Textures\nThe frame's filth. Paper (parchment panels, tape, ransom letters), torn edge (navbar and footer edges, repeat-x at 640x18), grime (screen-blended over photos at 14%), worn (a mask that wears stamps and titles), moldy wall (category tiles), eye ring and eye veins (the ransom eye). Never put texture on a product photo.\n"),
    "Product": ("l", ["00b2d5ed9d3dc69e78a87fd5b6e5eb9b", "0f8b7155f405c3e6dbbb0e21839d2f01"],
                "# Product\nFlat-lay renders of the Signature Tee (black, back print) and Signature Cutoff (black), made by `tools/imaging/flatlay.py`. Product photos stay clean.\n"),
}
NAMES = {"779f18fb7fa68f8cac575eb21e5b6f13": "logo.webp", "efc3fc7402b92a4ff5ca1d65d00517f6": "paper.jpg",
         "6814b11300f1c491beda6b9c5fb7cf1b": "torn-edge.png", "9870706837a97aa218bac3c6917546ad": "grime.png",
         "a05433edacfde1c339fdb07b39dc679c": "worn-mask.png", "7e97e77ddad74a4be3618df3bd626b5c": "moldy-wall.webp",
         "3fe6172dbff58c26381f5945b9c512c1": "eye-ring.png", "b6aa63a9f9692ffe0f8484174ed1c1dd": "eye-veins.png",
         "00b2d5ed9d3dc69e78a87fd5b6e5eb9b": "signature-tee-black-back.webp", "0f8b7155f405c3e6dbbb0e21839d2f01": "signature-cutoff-black-front.webp"}


CREATED_AT = "2026-12-05T14:17:26Z"   # the marker from the first save; kept on every rebuild


def index(now, note="Previews: shared behaviours bundle, ground fills the card, cards lay out side by side."):
    info = {a["from"]: a for a in BLOBS["assets"]}
    groups = {}
    for g, (tile, ids, _) in ASSET_GROUPS.items():
        files = {}
        for i in ids:
            a = info[i]
            files[NAMES[i]] = {"name": NAMES[i], "blob": a["id"], "size": a["size"], "type": a["type"]}
        groups[g] = {"name": g, "tile": tile, "order": [NAMES[i] for i in ids], "files": files}
    return {"v": 3, "layout": "files", "createdOnFiles": {"v": 1, "at": CREATED_AT}, "title": "FILTHY CASUAL", "namespace": "FilthyCasual",
            "libraries": [], "sections": {}, "groups": list(ASSET_GROUPS), "assetGroups": groups, "blobs": {},
            "docs": {"readme": "project/README.md", "sections": []},
            "lastChange": {"by": "Ashanti", "at": now, "via": "Claude (chat)", "note": note}}


def main():
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    comps = {"RansomTag": ransom_tag, "PlaceholderStamp": placeholder_stamp, "MouthCart": mouth_cart, "ChevronButton": chevron,
             "Button": buttons, "Tag": tags, "ProductCard": product_card, "SizePicker": size_picker, "ColourSwatch": swatches,
             "TextField": text_field}
    files = {"tokens.json": open(os.path.join(HERE, "tokens.json")).read(), "README.md": README}
    for name, fn in comps.items():
        files[f"components/{name}/preview.html"] = fn()
        files[f"components/{name}/README.md"] = COMP_README[name] + "\n"
    files["components/Cover/preview.html"] = cover()
    files["components/bundle.js"] = BUNDLE
    for g, (_, _, readme) in ASSET_GROUPS.items():
        files[f"assets/{g}/README.md"] = readme
    files["design-system.json"] = json.dumps(index(now), indent=2) + "\n"
    for p, text in files.items():
        full = os.path.join(OUT, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)
    sizes = {p: len(t.encode()) for p, t in files.items() if p.endswith("preview.html")}
    print(json.dumps(sizes, indent=1))
    assert all(s < 256 * 1024 for s in sizes.values()), "a preview is over the 256 KB cap"
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()
