"""Copy every image the shipping pages use into web/public/img/<asset-id>.<ext>
and write web/public/img/index.json (asset id -> public URL) for dc2react.

Source: a folder of canvas assets named <asset-id>.<ext> (FC_ASSETS; by default the
local preview copy). Images used only by old concept boards are skipped.
Run: python3 tools/web/export_images.py
"""
import glob
import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.environ.get("FC_ASSETS", "/opt/frame-emulator/run/fcfull/project/assets")
CANVAS = os.path.join(ROOT, "design", "canvas")
DST = os.path.join(ROOT, "web", "public", "img")
CONCEPT = {"Main", "Mobile", "MobileMenu", "Scrolled", "GymLookbook", "GymTech"}

used = set()
for f in glob.glob(os.path.join(CANVAS, "*.dc.html")):
    if os.path.basename(f)[:-8] in CONCEPT:
        continue
    used |= set(re.findall(r"/_blob/([0-9a-f]{32})", open(f).read()))

os.makedirs(DST, exist_ok=True)
index, missing = {}, []
for aid in sorted(used):
    hits = glob.glob(os.path.join(SRC, aid + ".*"))
    if not hits:
        missing.append(aid)
        continue
    ext = os.path.splitext(hits[0])[1]
    shutil.copyfile(hits[0], os.path.join(DST, aid + ext))
    index[aid] = f"/img/{aid}{ext}"
json.dump(index, open(os.path.join(DST, "index.json"), "w"), indent=1)
print(f"copied {len(index)} images; missing {len(missing)}: {missing}")
