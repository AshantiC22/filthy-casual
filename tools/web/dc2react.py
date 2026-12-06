"""dc2react — compile the design canvas (.dc.html) into React components.

Why: the canvas is the approved design, and its runtime is already React underneath
(templates become React elements; sc-for keys by index; sc-if is plain truthiness).
Compiling instead of hand-porting keeps the production site pixel-identical to what
the founder signed off, and keeps ONE source of truth: change a generator in
tools/canvas, rebuild the canvas, recompile the site.

Input : design/canvas/<Name>.dc.html   (template + <helmet> CSS + a DCLogic class)
Output: web/src/dc/<Name>.jsx           (React component; logic class kept verbatim)
        web/src/dc/<Name>.css           (CSS scoped under [data-dc="<Name>"])
        web/src/dc/manifest.json        (pages, sizes, fonts)

The parser is a small case-preserving tokenizer: the templates are machine-generated
(always double-quoted attributes, explicit closing tags), and preserving case matters
for SVG (viewBox, feTurbulence) and for React event names (onPointerMove).

Run: python3 tools/web/dc2react.py
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CANVAS = os.path.join(ROOT, "design", "canvas")
OUT = os.path.join(ROOT, "web", "src", "dc")
IMG_MAP = os.path.join(ROOT, "web", "public", "img", "index.json")

# Pages that ship (desktop, mobile) -> route. Everything they import is compiled too.
PAGES = {
    "/": ("Home", "HomeMobile"),
    "/shop": ("ShopPage", "ShopPageMobile"),
    "/products/signature-tee": ("ProductPage", "ProductPageMobile"),
    "/products/signature-cutoff": ("ProductPageCutoff", "ProductPageCutoffMobile"),
    "/checkout": ("Checkout", "CheckoutMobile"),
    "/order/confirmed": ("OrderConfirmed", "OrderConfirmedMobile"),
    "/about": ("AboutPage", "AboutPageMobile"),
    "/size-guide": ("SizeGuidePage", "SizeGuidePageMobile"),
    "/help": ("HelpPage", "HelpPageMobile"),
    "/contact": ("ContactPage", "ContactPageMobile"),
    "/track": ("TrackOrderPage", "TrackOrderPageMobile"),
    "*": ("NotFoundPage", "NotFoundPageMobile"),
}

VOID = {"img", "input", "br", "hr", "meta", "link", "source", "area", "col", "wbr", "embed", "param", "track"}
NO_TEXT = {"table", "thead", "tbody", "tfoot", "tr", "colgroup", "select"}  # React rejects whitespace text here
ATTR_NAMES = {"class": "className", "for": "htmlFor", "tabindex": "tabIndex", "readonly": "readOnly",
              "maxlength": "maxLength", "minlength": "minLength", "autocomplete": "autoComplete",
              "inputmode": "inputMode", "enterkeyhint": "enterKeyHint", "autofocus": "autoFocus",
              "colspan": "colSpan", "rowspan": "rowSpan", "crossorigin": "crossOrigin", "srcset": "srcSet",
              "novalidate": "noValidate", "spellcheck": "spellCheck", "autocapitalize": "autoCapitalize",
              "contenteditable": "contentEditable", "datetime": "dateTime", "playsinline": "playsInline",
              "xlink:href": "xlinkHref", "xml:space": "xmlSpace", "xmlns:xlink": "xmlnsXlink", "accept-charset": "acceptCharset",
              "http-equiv": "httpEquiv"}

TOKEN = re.compile(r'<!--.*?-->|<(/?)([A-Za-z][\w:.-]*)((?:\s+[^\s=>/"]+(?:\s*=\s*"[^"]*")?)*)\s*(/?)>', re.S)
ATTR = re.compile(r'([^\s=>/"]+)(\s*=\s*"([^"]*)")?')
HOLE = re.compile(r"\{\{\s*([^}]*?)\s*\}\}")


# ---------------------------------------------------------------- parsing
def parse(src):
    """Template text -> tree of dicts {tag, attrs, children} and str text nodes."""
    root = {"tag": "#root", "attrs": [], "children": []}
    stack = [root]
    pos = 0
    for m in TOKEN.finditer(src):
        if m.start() > pos:
            stack[-1]["children"].append(src[pos:m.start()])
        pos = m.end()
        if m.group(0).startswith("<!--"):
            continue
        closing, tag, attrs, selfclose = m.group(1), m.group(2), m.group(3), m.group(4)
        if closing:
            # pop to the matching tag (tolerates stray closers)
            for i in range(len(stack) - 1, 0, -1):
                if stack[i]["tag"] == tag:
                    del stack[i:]
                    break
            continue
        # a bare attribute (no '=') is a boolean: store None so it can't be confused with ""
        node = {"tag": tag, "attrs": [(a, v if eq else None) for a, eq, v in ATTR.findall(attrs)], "children": []}
        stack[-1]["children"].append(node)
        if not selfclose and tag.lower() not in VOID:
            stack.append(node)
    if pos < len(src):
        stack[-1]["children"].append(src[pos:])
    return root


# ---------------------------------------------------------------- expressions
class Scope:
    def __init__(self, loops=()):
        self.loops = tuple(loops)

    def expr(self, path):
        path = path.strip()
        if path in ("true", "false", "null"):
            return path
        head = path.split(".")[0]
        if head in self.loops or head == "$index":
            return "__i" if path == "$index" else path.replace(".", "?.")
        return "v." + path.replace(".", "?.") if "." in path else "v." + path


def js(s):
    return json.dumps(s, ensure_ascii=False)


def interp(value, scope, decode=True):
    """'pd-grid {{galCls}}' -> JS expression string. Single hole -> raw value."""
    parts = HOLE.split(value)
    if len(parts) == 3 and parts[0] == "" and parts[2] == "":
        return scope.expr(parts[1]), True
    out = []
    for i, p in enumerate(parts):
        if i % 2:
            out.append("${" + f"__s({scope.expr(p)})" + "}")
        elif p:
            t = html.unescape(p) if decode else p
            out.append(t.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${"))
    return "`" + "".join(out) + "`", False


# ---------------------------------------------------------------- attributes
def camel(name):
    if name.startswith("--"):
        return name
    if name.startswith("-ms-"):
        name = "ms-" + name[4:]
    elif name.startswith("-"):
        name = name[1:]
        return name.split("-")[0].capitalize() + "".join(w.capitalize() for w in name.split("-")[1:])
    w = name.split("-")
    return w[0] + "".join(x.capitalize() for x in w[1:])


def split_decls(css):
    out, depth, quote, cur = [], 0, None, ""
    for ch in css:
        if quote:
            cur += ch
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == ";" and depth == 0:
            out.append(cur)
            cur = ""
            continue
        cur += ch
    out.append(cur)
    return [d for d in (x.strip() for x in out) if d]


def style_obj(value, scope):
    if HOLE.fullmatch(value.strip()):
        return f"__style({scope.expr(HOLE.fullmatch(value.strip()).group(1))})"
    items = []
    for d in split_decls(value):
        if ":" not in d:
            continue
        k, v = d.split(":", 1)
        k, v = k.strip(), v.strip()
        expr, raw = interp(v, scope)
        if raw:
            expr = f"__s({expr})"
        items.append(f"{js(camel(k))}: {expr}")
    return "{" + ", ".join(items) + "}"


def attr_name(tag, name):
    if name in ATTR_NAMES:
        return ATTR_NAMES[name]
    if name.startswith(("aria-", "data-")) or name.startswith("on"):
        return name
    if "-" in name or ":" in name:
        return camel(name.replace(":", "-"))
    return name


def href_value(expr, raw):
    return f"__href({expr})"


def conv_attrs(node, scope):
    tag = node["tag"]
    names = {a for a, _ in node["attrs"]}
    out = []
    for name, value in node["attrs"]:
        if name.startswith("hint-") or name in ("data-dc-tpl",):
            continue
        if value is None:  # boolean attribute present
            out.append(f"{attr_name(tag, name)}={{true}}")
            continue
        if name == "style":
            out.append(f"style={{{style_obj(value, scope)}}}")
            continue
        expr, raw = interp(value, scope)
        rname = attr_name(tag, name)
        if name in ("href", "xlink:href") and tag != "link":
            expr = f"__href({expr})"
        if name == "ref":
            out.append(f"ref={{{expr}}}")
            continue
        if name in ("value", "checked") and raw:
            expr = f"__val({expr}, {js(name)})"
        if not HOLE.search(value) and name not in ("href", "xlink:href"):
            out.append(f"{rname}={{{js(html.unescape(value))}}}")
        else:
            out.append(f"{rname}={{{expr}}}")
    # controlled inputs with no change handler are read-only (React would warn)
    if tag in ("input", "textarea") and ("value" in names or "checked" in names) and not ({"onChange", "onInput"} & names):
        t = dict(node["attrs"]).get("type", "")
        if t not in ("hidden", "submit", "button", "reset"):
            out.append("readOnly={true}")
    return out


# ---------------------------------------------------------------- JSX emit
def emit(node, scope, imports, depth=0, parent=""):
    pad = "  " * depth
    if isinstance(node, str):
        if parent in NO_TEXT and not node.strip():
            return ""
        if not node.strip():
            # same rule as the canvas runtime: whitespace with no space character ("\n") is dropped,
            # whitespace containing a space is kept (the browser collapses it to one space)
            return f'{pad}{{" "}}\n' if " " in node else ""
        parts = HOLE.split(node)
        bits = []
        for i, p in enumerate(parts):
            if i % 2:
                bits.append("{" + scope.expr(p) + "}")
            elif p:
                bits.append("{" + js(re.sub(r"\s+", " ", html.unescape(p))) + "}")
        return pad + "".join(bits) + "\n"
    tag = node["tag"]
    if tag == "sc-for":
        a = dict(node["attrs"])
        lst = scope.expr(HOLE.fullmatch(a["list"].strip()).group(1))
        var = a.get("as", "item")
        inner = Scope(scope.loops + (var,))
        body = "".join(emit(c, inner, imports, depth + 2, parent) for c in node["children"])
        return (f"{pad}{{__list({lst}).map(({var}, __i) => (\n{pad}  <React.Fragment key={{__i}}>\n{body}"
                f"{pad}  </React.Fragment>\n{pad}))}}\n")
    if tag == "sc-if":
        a = dict(node["attrs"])
        cond = scope.expr(HOLE.fullmatch(a["value"].strip()).group(1))
        body = "".join(emit(c, scope, imports, depth + 2, parent) for c in node["children"])
        return f"{pad}{{{cond} ? (\n{pad}  <>\n{body}{pad}  </>\n{pad}) : null}}\n"
    if tag == "dc-import":
        a = [(k, v) for k, v in node["attrs"] if not k.startswith("hint-") and k not in ("name", "component", "style")]
        comp = dict(node["attrs"]).get("name") or dict(node["attrs"]).get("component")
        imports.add(comp)
        props = []
        for k, v in a:
            pk = camel(k)
            if v is None:
                props.append(f"{pk}={{true}}")
                continue
            expr, raw = interp(v, scope)
            props.append(f"{pk}={{{expr}}}" if HOLE.search(v) else f"{pk}={{{js(html.unescape(v))}}}")
        return f"{pad}<{comp} {' '.join(props)} />\n"
    attrs = conv_attrs(node, scope)
    open_ = f"<{tag}" + ("" if not attrs else " " + " ".join(attrs))
    if tag.lower() in VOID or not node["children"]:
        if tag in ("textarea",) or tag.lower() in VOID or tag in ("path", "circle", "rect", "line", "ellipse", "stop", "feTurbulence"):
            return f"{pad}{open_} />\n"
        return f"{pad}{open_}></{tag}>\n"
    if tag == "textarea":  # React: value prop, not children
        return f"{pad}{open_} />\n"
    body = "".join(emit(c, scope, imports, depth + 1, tag) for c in node["children"])
    return f"{pad}{open_}>\n{body}{pad}</{tag}>\n"


# ---------------------------------------------------------------- CSS scoping
def rules(css):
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


def split_selectors(sel):
    out, depth, cur = [], 0, ""
    for ch in sel:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
            continue
        cur += ch
    out.append(cur)
    return [s.strip() for s in out if s.strip()]


GLOBAL_SEL = re.compile(r"^(html|body|:root)\b")


def scope_css(css, name):
    pre = f'[data-dc="{name}"]'
    out = []
    for r in rules(css):
        head = r[:r.index("{")].strip()
        body = r[r.index("{") + 1:r.rindex("}")]
        if head.startswith(("@media", "@supports", "@container", "@layer")):
            out.append(f"{head}{{{scope_css(body, name)}}}")
        elif head.startswith("@"):
            out.append(r)
        else:
            sels = []
            for s in split_selectors(head):
                if GLOBAL_SEL.match(s):
                    sels.append(s)
                else:
                    sels.append(f"{pre} {s}")
            out.append(f"{','.join(sels)}{{{body}}}")
    return "\n".join(out)


# ---------------------------------------------------------------- assets + links
def load_images():
    try:
        return json.load(open(IMG_MAP))
    except FileNotFoundError:
        return {}


def fix_assets(text, images):
    return re.sub(r"/_blob/([0-9a-f]{32})", lambda m: images.get(m.group(1), "/img/missing.webp"), text)


# ---------------------------------------------------------------- compile one file
def compile_file(name, images, fonts):
    src = open(os.path.join(CANVAS, name + ".dc.html")).read()
    body = src[src.index("<x-dc>") + 6:src.index("</x-dc>")]
    helmet = re.search(r"<helmet>(.*?)</helmet>", body, re.S)
    template = body.replace(helmet.group(0), "") if helmet else body
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", helmet.group(1), re.S)) if helmet else ""
    for href in re.findall(r'<link[^>]*href="([^"]+)"', helmet.group(1) if helmet else ""):
        fonts.add(html.unescape(href))
    m = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', src, re.S)
    logic = m.group(1).strip() if m else "class Component extends DCLogic { renderVals() { return {}; } }"
    props_m = re.search(r"data-props='([^']*)'", src)
    props = json.loads(props_m.group(1)) if props_m else {}

    tree = parse(fix_assets(template, images).strip())
    imports = set()
    jsx = "".join(emit(c, Scope(), imports, 3) for c in tree["children"] if not (isinstance(c, str) and not c.strip()))
    logic = fix_assets(logic, images)
    defaults = {k: v["default"] for k, v in props.items() if isinstance(v, dict) and "default" in v and not k.startswith("$")}
    imp = "".join(f'import {c} from "./{c}.jsx";\n' for c in sorted(imports))
    out = f"""// GENERATED by tools/web/dc2react.py from design/canvas/{name}.dc.html — do not edit by hand.
/* eslint-disable */
import React from "react";
import {{ DCLogic, dcComponent, __s, __style, __href, __val, __list }} from "./runtime.jsx";
{imp}import "./{name}.css";

{logic}

const defaults = {json.dumps(defaults)};

function render(v) {{
  return (
    <>
{jsx}    </>
  );
}}

export default dcComponent(Component, render, {js(name)}, defaults);
"""
    with open(os.path.join(OUT, name + ".jsx"), "w") as f:
        f.write(out)
    with open(os.path.join(OUT, name + ".css"), "w") as f:
        f.write(f"/* GENERATED from design/canvas/{name}.dc.html, scoped to [data-dc=\"{name}\"] */\n" + scope_css(fix_assets(css, images), name) + "\n")
    return imports


def main():
    os.makedirs(OUT, exist_ok=True)
    images = load_images()
    canvas = json.load(open(os.path.join(CANVAS, "canvas.json")))
    fonts, done, queue = set(), set(), [n for pair in PAGES.values() for n in pair]
    while queue:
        n = queue.pop()
        if n in done:
            continue
        done.add(n)
        queue.extend(compile_file(n, images, fonts))
    pages = []
    for route, (d, mo) in PAGES.items():
        bd, bm = canvas["boards"].get(d + ".dc.html", {}), canvas["boards"].get(mo + ".dc.html", {})
        pages.append({"route": route, "desktop": d, "mobile": mo,
                      "desktopSize": [bd.get("w", 1440), bd.get("h", 900)], "mobileSize": [bm.get("w", 390), bm.get("h", 844)]})
    manifest = {"pages": pages, "fonts": sorted(fonts), "components": sorted(done)}
    with open(os.path.join(OUT, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"compiled {len(done)} components for {len(pages)} routes -> web/src/dc/")


if __name__ == "__main__":
    sys.exit(main())
