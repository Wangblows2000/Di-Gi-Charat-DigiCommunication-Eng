"""Which orig-data/MBM images supply the tiles in a VRAM dump.
usage: vrammatch.py vram.bin [mbmdir]   (4bpp tiles; 8bpp images matched on low nibble too)"""
import sys, os, glob
from PIL import Image

def tiles_png(p):
    im = Image.open(p)
    if im.mode != 'P':
        return []
    w, h = im.size
    px = im.load()
    out = []
    for ty in range(0, h - 7, 8):
        for tx in range(0, w - 7, 8):
            t = tuple(px[tx + x, ty + y] & 15 for y in range(8) for x in range(8))
            out.append(t)
    return out

def flips(t):
    rows = [t[i * 8:(i + 1) * 8] for i in range(8)]
    yield t
    yield tuple(v for r in rows for v in r[::-1])
    yield tuple(v for r in rows[::-1] for v in r)
    yield tuple(v for r in rows[::-1] for v in r[::-1])

def main():
    vram = open(sys.argv[1], 'rb').read()
    d = sys.argv[2] if len(sys.argv) > 2 else 'orig-data/MBM'
    idx = {}
    for p in sorted(glob.glob(os.path.join(d, '*.png'))):
        n = os.path.basename(p)[:-4]
        for t in tiles_png(p):
            if len(set(t)) < 3:
                continue
            for f in flips(t):
                idx.setdefault(f, set()).add(n)
    hits = {}
    for i in range(len(vram) // 32):
        b = vram[i * 32:(i + 1) * 32]
        t = tuple(v for c in b for v in (c & 15, c >> 4))
        if len(set(t)) < 3:
            continue
        for n in idx.get(t, ()):
            hits.setdefault(n, []).append(i)
    for n, l in sorted(hits.items(), key=lambda x: -len(x[1])):
        print(n, len(l), 'tiles', hex(l[0] * 32), '-', hex(l[-1] * 32))

main()
