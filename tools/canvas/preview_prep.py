import shutil, os, glob, json, base64, sys, io
from PIL import Image
def small(path):   # preview only: keep inlined images light so files stay under the viewer's size limit
    im = Image.open(path).convert('RGB'); im.thumbnail((520, 520)); b = io.BytesIO(); im.save(b, 'WEBP', quality=72); return base64.b64encode(b.getvalue()).decode()
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'canvas')
L = sys.argv[1:] or ['Home.dc.html', 'HomeMobile.dc.html']
for R, launch in ((os.environ.get('FC_PREVIEW', '/opt/frame-emulator/run') + '/fcfull/project', L[0]), (os.environ.get('FC_PREVIEW', '/opt/frame-emulator/run') + '/fcfullm/project', L[1])):
    M = {os.path.splitext(os.path.basename(p))[0]: 'assets/' + os.path.basename(p) for p in glob.glob(R + '/assets/*.*')}
    FF = open(R + '/../ff.css').read() if os.path.exists(R + '/../ff.css') else None
    for f in glob.glob(SRC + '/*.dc.html'):
        s = open(f).read()
        for k, v in M.items(): s = s.replace('/_blob/' + k, v)
        key = {'ProductRail.dc.html': 'catalog() { return ', 'ProductDetail.dc.html': 'this._all || (this._all = ', 'ShopGrid.dc.html': 'data() { return ', 'Checkout.dc.html': 'sample() { return ', 'OrderConfirmed.dc.html': 'sample() { return ', 'TrackOrder.dc.html': 'sample() { return '}.get(os.path.basename(f))
        if key:
            i = s.index(key); j = s.index('; }', i); seg = s[i:j]
            for k, v in M.items():
                if v in seg: seg = seg.replace(v, 'data:image/webp;base64,' + small(R + '/' + v))
            s = s[:i] + seg + s[j:]
        if FF and '<style>' in s: s = s.replace('<style>', '<style>\n' + FF, 1)
        open(R + '/' + os.path.basename(f), 'w').write(s)
    c = json.load(open(SRC + '/canvas.json')); c['launch'] = {'view': 'focused', 'file': launch}; json.dump(c, open(R + '/canvas.json', 'w'))
print('prepped')
