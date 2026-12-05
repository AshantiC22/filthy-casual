import os
import json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pages, footer
p = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'canvas'), 'canvas.json'); d = json.load(open(p))
if not any(x['id'] == 'pages' for x in d['pages']):
    d['pages'].append({'id': 'pages', 'name': 'Small pages — About, Size guide, Help, Contact, Track order, 404'})
names = ['TrackOrder', 'About', 'SizeGuide', 'Help', 'Contact', 'NotFound']
y = 0
for n in names:
    hd, hm = pages.H[n]
    td, tm = 140 + hd + footer.FOOT_H, 110 + hm + footer.FOOT_MH
    f = pages.PAGE_FILES[n]
    d['boards'][f + '.dc.html'] = {'x': 0, 'y': y, 'w': 1440, 'h': td, 'title': pages.PAGE_TITLES[n] + ' — desktop', 'page': 'pages', 'is_interactive': True}
    d['boards'][f + 'Mobile.dc.html'] = {'x': 1520, 'y': y, 'w': 390, 'h': tm, 'title': pages.PAGE_TITLES[n] + ' — mobile', 'page': 'pages', 'is_interactive': True}
    y += max(td, tm) + 200
yc = 1540
for n in names:
    hd = pages.H[n][0]
    d['boards'][n + '.dc.html'] = {'x': 0, 'y': yc, 'w': 1440, 'h': hd, 'title': 'Component — ' + pages.PAGE_TITLES[n], 'page': 'components', 'is_interactive': True}
    yc += hd + 120
for n in names:
    for f in (n + '.dc.html', pages.PAGE_FILES[n] + '.dc.html', pages.PAGE_FILES[n] + 'Mobile.dc.html'):
        if f not in d['order']: d['order'].append(f)
json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False)
print('boards', len(d['boards']))
