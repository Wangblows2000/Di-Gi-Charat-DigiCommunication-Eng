"""Validate redrawn MBM PNGs in new-data/MBM against the originals and the importer's rules.
usage: gfxcheck.py [NAME...]   (default: every PNG in new-data/MBM). Exit 1 on any error.
Checks: indexed mode, same size, same palette RGB values (palettes are shared in VRAM), indices < original palette
size, 4bpp multi-palette images keep each 8x8 tile in one 16-colour bank (the importer takes the bank from the
tile's top-left pixel), tilemapped images don't need more unique tiles than the original header allows."""
import os, sys
from PIL import Image
sys.path.append(os.path.dirname(__file__))
from palinfo import header

ROOT = os.path.join(os.path.dirname(__file__), '..')
NEW = os.path.join(ROOT, 'new-data', 'MBM')
ORIG = os.path.join(ROOT, 'orig-data', 'MBM')


def tiles_needed(im, w, h):
    px = im.load()
    seen = set()
    for ty in range(h // 8):
        for tx in range(w // 8):
            t = tuple(tuple(px[tx * 8 + x, ty * 8 + y] % 16 if True else 0 for x in range(8)) for y in range(8))
            vs = [t, tuple(r[::-1] for r in t), t[::-1], tuple(r[::-1] for r in t[::-1])]
            if not any(v in seen for v in vs):
                seen.add(t)
    return len(seen)


def check(name):
    errs = []
    p = os.path.join(NEW, name + '.png')
    im = Image.open(p)
    o = Image.open(os.path.join(ORIG, name + '.png'))
    h = header(name)
    if im.mode != 'P':
        return [f'{name}: not indexed ({im.mode})']
    if im.size != o.size:
        errs.append(f'{name}: size {im.size} != {o.size}')
        return errs
    npal = h['pal']
    if im.getpalette()[:npal * 3] != o.getpalette()[:npal * 3]:
        errs.append(f'{name}: palette changed (palettes are shared; keep the original)')
    px = im.load()
    W, H = im.size
    mx = max(im.getdata())
    if mx >= max(npal, 1 << h['bpp']) and not (h['bpp'] == 8):
        errs.append(f'{name}: index {mx} >= palette size {npal}')
    if h['bpp'] == 4 and npal > 16:
        bad = 0
        for ty in range(H // 8):
            for tx in range(W // 8):
                bank = px[tx * 8, ty * 8] // 16
                for y in range(8):
                    for x in range(8):
                        v = px[tx * 8 + x, ty * 8 + y]
                        if v // 16 != bank:
                            bad += 1
        if bad:
            errs.append(f'{name}: {bad} pixels outside their tile\'s 16-colour bank (bank = top-left pixel // 16)')
    if h['tilemapped']:
        n = tiles_needed(im, W, H)
        if n > h['tiles']:
            errs.append(f'{name}: needs {n} unique tiles, original has {h["tiles"]} (simplify or reuse tiles)')
    return errs


def main():
    names = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(NEW) if f.endswith('.png'))
    errs = []
    for n in names:
        errs += check(n)
    for e in errs:
        print(e)
    print(f'{len(names)} checked, {len(errs)} errors')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
