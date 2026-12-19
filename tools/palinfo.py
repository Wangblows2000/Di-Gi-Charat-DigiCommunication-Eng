"""Inspect an indexed MBM PNG: header, palette (index: rgb, use count), and an optional zoomed grid crop.
usage: palinfo.py NAME [--zoom OUT.png [--rect x0 y0 x1 y1] [--scale N]] [--new]
--new reads new-data/MBM instead of orig-data/MBM. The zoomed grid draws each pixel with its index number."""
import os, sys, struct
from collections import Counter
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), '..')
ROM = os.path.join(ROOT, 'rom', 'DiGi Charat - DigiCommunication (J) [!].gba')


def header(name):
    d = open(ROM, 'rb').read()
    o = int(name, 16)
    flags, bpp = d[o + 4], d[o + 5]
    w, h, pal, mp, tiles = struct.unpack('<HHHHH', d[o + 6:o + 16])
    return dict(flags=flags, bpp=bpp, w=w, h=h, pal=pal, mapentries=mp, tiles=tiles, tilemapped=bool(flags & 4))


def main():
    a = sys.argv[1:]
    name = a[0]
    d = 'new-data' if '--new' in a else 'orig-data'
    im = Image.open(os.path.join(ROOT, d, 'MBM', name + '.png'))
    h = header(name)
    print(h)
    pal = im.getpalette()
    cnt = Counter(im.getdata())
    for i in sorted(cnt):
        print(f'{i:3d}: #{pal[i*3]:02x}{pal[i*3+1]:02x}{pal[i*3+2]:02x}  x{cnt[i]}')
    if '--zoom' in a:
        out = a[a.index('--zoom') + 1]
        x0, y0, x1, y1 = 0, 0, im.width - 1, im.height - 1
        if '--rect' in a:
            i = a.index('--rect'); x0, y0, x1, y1 = map(int, a[i + 1:i + 5])
        s = int(a[a.index('--scale') + 1]) if '--scale' in a else 16
        rgb = im.convert('RGB')
        z = Image.new('RGB', ((x1 - x0 + 1) * s, (y1 - y0 + 1) * s))
        dr = ImageDraw.Draw(z)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                c = rgb.getpixel((x, y))
                idx = im.getpixel((x, y))
                if idx % 16 == 0 and (h['bpp'] == 4 or idx == 0):
                    c = (255, 0, 255)
                X, Y = (x - x0) * s, (y - y0) * s
                dr.rectangle([X, Y, X + s - 1, Y + s - 1], fill=c)
                if s >= 14:
                    lum = sum(c) / 3
                    dr.text((X + 1, Y + 2), str(idx), fill=(0, 0, 0) if lum > 128 else (255, 255, 255))
            if (y + 1) % 8 == 0:
                dr.line([0, (y - y0 + 1) * s - 1, z.width, (y - y0 + 1) * s - 1], fill=(0, 255, 255))
        for x in range(x0, x1 + 1):
            if (x + 1) % 8 == 0:
                dr.line([(x - x0 + 1) * s - 1, 0, (x - x0 + 1) * s - 1, z.height], fill=(0, 255, 255))
        z.save(out)
        print('zoom ->', out)


if __name__ == '__main__':
    main()
