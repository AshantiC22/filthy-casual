"""Write api/shop/fixtures/catalog.json from the product data the canvas uses (tools/canvas/pdp.py),
so the site, the canvas and the database describe the same products. Prices, colours, sizes and
sold-out sizes come from pdp.PRODUCTS; starting stock is a placeholder the founder sets in the admin.
Run: python3 tools/web/export_catalog.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools", "canvas"))
import pdp  # noqa: E402

IMAGES = json.load(open(os.path.join(ROOT, "web", "public", "img", "index.json")))
COLLECTION = {"sig-tee": "street", "sig-cutoff": "gym"}  # same as the shop grid (tools/canvas/shop.py)
NEW = {"sig-cutoff"}
START_STOCK = 20

def img(src):
    m = re.search(r"/_blob/([0-9a-f]{32})", src or "")
    return IMAGES.get(m.group(1), "") if m else ""

products = []
for pos, (slug, p) in enumerate(pdp.PRODUCTS.items()):
    products.append({
        "slug": slug, "name": p["name"], "collection": COLLECTION[slug], "signature": True, "fit": p["fit"],
        "description": p["fitNote"], "price_cents": int(round(p["priceNum"] * 100)), "is_new": slug in NEW, "position": pos,
        "colours": [{"id": c["id"], "label": c["label"], "image": img(next((i.get("src") for i in c["imgs"] if i.get("src")), ""))} for c in p["colours"]],
        "sizes": p["sizes"], "sold_out": p["sold"], "start_stock": START_STOCK,
    })
out = os.path.join(ROOT, "api", "shop", "fixtures", "catalog.json")
json.dump({"products": products}, open(out, "w"), indent=2)
print(f"wrote {len(products)} products, {sum(len(p['colours']) * len(p['sizes']) for p in products)} variants -> {os.path.relpath(out, ROOT)}")
