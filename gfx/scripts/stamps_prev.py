"""Build work/gfx/stamps.png: orig (top) vs new (bottom) for all stamps ids."""
import sys
from PIL import Image
ids = sys.argv[1:]
ims = [(Image.open(f'orig-data/MBM/{i}.png').convert('RGBA'), Image.open(f'new-data/MBM/{i}.png').convert('RGBA')) for i in ids]
W = 1000; x = y = 0; rh = 0; pos = []
for a, b in ims:
    w = a.width * 2 + 4
    if x + w > W: x = 0; y += rh + 4; rh = 0
    pos.append((x, y)); x += w; rh = max(rh, a.height * 4 + 4)
c = Image.new('RGBA', (W, y + rh), (90, 160, 90, 255))
for (a, b), (x, y) in zip(ims, pos):
    c.alpha_composite(a.resize((a.width * 2, a.height * 2), 0), (x, y))
    c.alpha_composite(b.resize((b.width * 2, b.height * 2), 0), (x, y + a.height * 2 + 2))
c.save('work/gfx/stamps.png')
