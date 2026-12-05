"""Design tokens -> code.

tokens.json is the single source of truth. This script turns it into:
  dist/tokens.css           CSS custom properties, one block per theme ([data-theme="parchment"])
  dist/tailwind.preset.cjs  a Tailwind preset so the React build uses the same names
and checks every text/background pair the usage notes promise against WCAG 2 contrast.

Run:  python3 design-system/build_tokens.py          (exit code 1 if a required pair fails)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "tokens.json")
DIST = os.path.join(HERE, "dist")


# ---------- colour maths (WCAG 2.x) ----------
def parse_colour(v):
    """'#rrggbb' or 'rgba(r,g,b,a)' -> (r, g, b, a) with r,g,b in 0..255."""
    v = v.strip().lower()
    if v.startswith("#"):
        h = v[1:]
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 1.0
    m = re.match(r"rgba?\(([^)]*)\)", v)
    parts = [float(p) for p in m.group(1).split(",")]
    return parts[0], parts[1], parts[2], (parts[3] if len(parts) > 3 else 1.0)


def over(fg, bg):
    """Alpha-composite fg on an opaque bg (source-over)."""
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


def luminance(c):
    def ch(x):
        x /= 255
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in c[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    """Contrast ratio of fg drawn on bg. O(1)."""
    bg = parse_colour(bg)
    fg = over(parse_colour(fg), bg)
    l1, l2 = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


# ---------- token lookup ----------
def load():
    with open(SRC) as f:
        return json.load(f)


def colour_table(t):
    """{theme: {name: value}} with missing theme values inherited from the first theme."""
    themes = [th["id"] for th in t["color"]["themes"]]
    first = themes[0]
    out = {th: {} for th in themes}
    for tok in t["color"]["tokens"]:
        v = tok["value"]
        for th in themes:
            out[th][tok["name"]] = v if isinstance(v, str) else v.get(th, v.get(first))
    return themes, out


# Pairs the usage notes promise. (fg, bg, minimum ratio, why)
PAIRS = [
    ("text", "surface", 4.5, "body text"),
    ("text", "surface-raised", 4.5, "text in fields and wells"),
    ("text-2", "surface", 4.5, "labels"),
    ("text-2", "surface-raised", 4.5, "labels on wells"),
    ("text-3", "surface", 4.5, "notes and meta, 15px+"),
    ("focus", "surface", 3.0, "focus ring"),
    ("surface", "text", 4.5, "primary button label on its fill"),
]
FIXED = [  # brand pairs that do not change with the theme
    ("ink", "mustard", 4.5, "ink on mustard tag / hover"),
    ("ink", "tape", 4.5, "ink on tape badge"),
    ("scrap-paper-text", "crimson", 4.5, "letters on crimson scraps"),
    ("scrap-red", "scrap-stone", 4.5, "letters on stone scraps"),
    ("parchment", "scrap-black", 4.5, "letters on black scraps"),
    ("signal", "ink", 3.0, "placeholder stamp (19px bold)"),
    ("error", "ink", 4.5, "form errors"),
    ("error", "surface-raised@ink", 4.5, "form errors on fields"),
]


def check(t):
    themes, table = colour_table(t)
    rows, failed = [], 0
    for th in themes:
        for fg, bg, need, why in PAIRS:
            r = contrast(table[th][fg], table[th][bg])
            ok = r >= need
            failed += not ok
            rows.append((th, fg, bg, r, need, ok, why))
    for fg, bg, need, why in FIXED:
        bgname, _, th = bg.partition("@")
        th = th or themes[0]
        r = contrast(table[th][fg], table[th][bgname])
        ok = r >= need
        failed += not ok
        rows.append(("brand", fg, bg, r, need, ok, why))
    return rows, failed


# ---------- emitters ----------
def css_value_name(name):
    return "--" + name


def emit_css(t):
    themes, table = colour_table(t)
    first = themes[0]
    lines = ["/* FILTHY CASUAL — generated from tokens.json by build_tokens.py. Do not edit by hand. */"]
    lines.append(f':root, [data-theme="{first}"] {{')
    lines += [f"  {css_value_name(n)}: {v};" for n, v in table[first].items()]
    for tok in t.get("shadow", {}).get("tokens", []):
        lines.append(f"  --{tok['name']}: {tok['value']};")
    lines.append("}")
    for th in themes[1:]:
        diff = {n: v for n, v in table[th].items() if v != table[first][n]}
        lines.append(f'[data-theme="{th}"] {{')
        lines += [f"  {css_value_name(n)}: {v};" for n, v in diff.items()]
        lines.append("}")
    lines.append(":root {")
    for fam in ("spacing", "radius", "easing"):
        for tok in t.get(fam, {}).get("tokens", []):
            lines.append(f"  --{tok['name']}: {tok['value']};")
    for key, stack in t["type"]["families"].items():
        lines.append(f"  --font-{key}: {stack};")
    lines.append("}")
    for g in t["type"]["groups"]:
        for s in g["styles"]:
            fam = s.get("family", g["family"])
            decl = [f"font-family: var(--font-{fam})", f"font-size: {s['fontSize']}",
                    f"line-height: {s['lineHeight']}", f"font-weight: {s['fontWeight']}"]
            if "letterSpacing" in s:
                decl.append(f"letter-spacing: {s['letterSpacing']}")
            lines.append(f".{s['name']} {{ {'; '.join(decl)}; }}")
    return "\n".join(lines) + "\n"


def emit_tailwind(t):
    themes, table = colour_table(t)
    colors = {n: f"var(--{n})" for n in table[themes[0]]}
    spacing = {tok["name"].replace("space-", ""): f"var(--{tok['name']})" for tok in t["spacing"]["tokens"]}
    radius = {"none": "0", "round": "50%"}
    fonts = {k: [f"var(--font-{k})"] for k in t["type"]["families"]}
    easing = {tok["name"].replace("ease-", "fc-"): tok["value"] for tok in t["easing"]["tokens"]}
    preset = {
        "theme": {
            "colors": colors,
            "spacing": spacing,
            "borderRadius": radius,
            "fontFamily": fonts,
            "extend": {"transitionTimingFunction": easing,
                        "boxShadow": {tok["name"].replace("shadow-", ""): f"var(--{tok['name']})" for tok in t["shadow"]["tokens"]}},
        }
    }
    return ("// FILTHY CASUAL — generated from tokens.json by build_tokens.py. Do not edit by hand.\n"
            "// Use: presets: [require('./design-system/dist/tailwind.preset.cjs')] and load dist/tokens.css once.\n"
            "module.exports = " + json.dumps(preset, indent=2) + ";\n")


def main():
    t = load()
    os.makedirs(DIST, exist_ok=True)
    with open(os.path.join(DIST, "tokens.css"), "w") as f:
        f.write(emit_css(t))
    with open(os.path.join(DIST, "tailwind.preset.cjs"), "w") as f:
        f.write(emit_tailwind(t))
    rows, failed = check(t)
    print(f"{'theme':10} {'fg':18} {'bg':22} ratio  need  result")
    for th, fg, bg, r, need, ok, why in rows:
        print(f"{th:10} {fg:18} {bg:22} {r:5.2f} {need:4.1f}  {'ok' if ok else 'FAIL'}  ({why})")
    print(f"\nwrote dist/tokens.css, dist/tailwind.preset.cjs — {len(rows) - failed}/{len(rows)} contrast pairs pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
