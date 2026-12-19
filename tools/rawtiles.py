"""Render raw 4bpp GBA tiles from a ROM range as a PNG.
usage: rawtiles.py ROM start end out.png [cols=16] [pal.bin bank]"""
import sys
from PIL import Image
rom = open(sys.argv[1], 'rb').read()
a, b = int(sys.argv[2], 16), int(sys.argv[3], 16)
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 16
n = (b - a) // 32
rows = (n + cols - 1) // cols
im = Image.new('P', (cols * 8, rows * 8))
if len(sys.argv) > 7:
    p = open(sys.argv[6], 'rb').read()
    bank = int(sys.argv[7])
    pal = []
    for i in range(16):
        c = p[2 * (bank * 16 + i)] | p[2 * (bank * 16 + i) + 1] << 8
        pal += [(c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8]
else:
    pal = []
    for i in range(16):
        pal += [i * 17] * 3
    pal[0:3] = [255, 0, 255]
im.putpalette(pal + [0] * (768 - len(pal)))
px = im.load()
for t in range(n):
    d = rom[a + 32 * t: a + 32 * t + 32]
    ox, oy = (t % cols) * 8, (t // cols) * 8
    for i, c in enumerate(d):
        y, x = divmod(i * 2, 8)
        px[ox + x, oy + y] = c & 15
        px[ox + x + 1, oy + y] = c >> 4
im.save(sys.argv[4])
