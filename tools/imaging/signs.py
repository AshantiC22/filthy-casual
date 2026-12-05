import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import wood2
wood2.rng = np.random.default_rng(404)
OUT = sys.argv[1]
s1 = wood2.board(300, 62, 12, base=(170, 150, 112), broken=(False, True), nails=True, knots=1, paint=(214, 158, 36), paint_thr=-1.1, rot=.3)
s1.save(f'{OUT}/sign-shop.webp', 'WEBP', quality=88, method=6)
s2 = wood2.board(280, 52, 10, base=(120, 100, 74), broken=(True, False), nails=True, knots=1, rot=1.2)
s2.save(f'{OUT}/sign-meet.webp', 'WEBP', quality=88, method=6)
print(s1.size, s2.size)
