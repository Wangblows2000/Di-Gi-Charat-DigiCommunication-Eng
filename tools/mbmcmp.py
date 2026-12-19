"""Compare two dirs of extracted MBM PNGs by rendered RGBA pixels. usage: mbmcmp.py DIR_A DIR_B [names...]"""
import sys, os
from PIL import Image

a, b = sys.argv[1], sys.argv[2]
names = sys.argv[3:] or sorted(os.listdir(a))
bad = 0
for n in names:
    if not n.endswith('.png'):
        n += '.png'
    pa, pb = os.path.join(a, n), os.path.join(b, n)
    if not os.path.exists(pb):
        print('missing', n); bad += 1; continue
    ia, ib = Image.open(pa).convert('RGBA'), Image.open(pb).convert('RGBA')
    if ia.size != ib.size or ia.tobytes() != ib.tobytes():
        print('diff', n); bad += 1
print(f'{len(names)} compared, {bad} differ')
sys.exit(1 if bad else 0)
