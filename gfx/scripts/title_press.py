"""Title-screen bouncing press-start letters (9 sprites, 32x32, スタートをおすにょ) -> P U S H S T A R T.
One chunky letter per sprite in the original style: purple body (each sprite keeps its own purples, light at top),
2-px light rim lit from the top-left (white) with a grey drop edge at the bottom-right.
Run from repo root: python3 -W ignore gfx/scripts/title_press.py"""
import os
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
IDS = ['63F888', '63F9B8', '63FAE4', '63FBBC', '63FCCC', '63FE00', '63FF44', '640060', '640194']
TEXT = 'PUSHSTART'
SHIFT = [-2, -2, -2, -2, 2, 2, 2, 2, 2]  # a little air between PUSH and START
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
CAP = 17  # cap height in px


def glyph(ch):
    for size in range(18, 34):
        f = ImageFont.truetype(FONT, size)
        m = Image.new('L', (40, 40), 0)
        ImageDraw.Draw(m).text((4, 34), ch, font=f, fill=255, anchor='ls')
        bb = m.point(lambda v: 255 if v >= 110 else 0).getbbox()
        if bb[3] - bb[1] >= CAP:
            m = m.point(lambda v: 255 if v >= 110 else 0)
            return {(x - bb[0], y - bb[1]) for y in range(bb[1], bb[3]) for x in range(bb[0], bb[2])
                    if m.getpixel((x, y))}, bb[2] - bb[0], bb[3] - bb[1]


def main():
    for k, (n, ch) in enumerate(zip(IDS, TEXT)):
        src = Image.open(os.path.join(ROOT, 'orig-data', 'MBM', n + '.png'))
        pal = src.getpalette()
        rgb = {i: tuple(pal[i * 3:i * 3 + 3]) for i in range(1, 16)}

        def find(hexs):  # palette index of a colour (palettes differ slightly between the sprites)
            c = tuple(int(hexs[i:i + 2], 16) for i in (0, 2, 4))
            return min(rgb, key=lambda i: sum((a - b) ** 2 for a, b in zip(rgb[i], c)))
        W14, W13, G11, G10, G9 = (find(h) for h in ('ffffff', 'f7f7f7', 'dedede', 'd6d6de', 'cecece'))
        purple = {i for i, (r, g, b) in rgb.items() if b - r > 30}
        cnt = Counter(v for v in src.getdata() if v in purple)
        # body purples of this sprite, ordered dark -> light by luminance
        purples = sorted((i for i, c in cnt.items() if c >= 8), key=lambda i: sum(rgb[i])) or sorted(cnt)
        ink, w, h = glyph(ch)
        ox = (32 - w) // 2 + SHIFT[k]
        oy = 6 + (19 - h) // 2
        ink = {(x + ox, y + oy) for x, y in ink}
        ring1 = {(x + i, y + j) for x, y in ink for i in (-1, 0, 1) for j in (-1, 0, 1)} - ink
        ring2 = {(x + i, y + j) for x, y in ink | ring1 for i in (-1, 0, 1) for j in (-1, 0, 1)
                 if abs(i) + abs(j) < 2} - ink - ring1
        im = Image.new('P', (32, 32), 0)
        im.putpalette(src.getpalette())
        px = im.load()

        def lit(p, dist):  # >0: rim on the lit (top-left) side, <0: shadow (bottom-right) side
            s = 0
            for d in range(1, dist + 1):
                s += ((p[0] + d, p[1] + d) in ink) - ((p[0] - d, p[1] - d) in ink)
            return s
        for p in ring2:
            px[p] = W13 if lit(p, 3) > 0 else G9 if lit(p, 3) < 0 else G11
        for p in ring1:
            px[p] = W14 if lit(p, 2) >= 0 else G10
        top, bot = oy, oy + h - 1
        for (x, y) in ink:
            t = (y - top) / max(1, bot - top)          # 0 at top .. 1 at bottom
            idx = purples[::-1][min(len(purples) - 1, int(t * len(purples)))]  # light at top
            px[x, y] = idx
        im.save(os.path.join(ROOT, 'new-data', 'MBM', n + '.png'), transparency=0)
    print('wrote', ' '.join(IDS))


if __name__ == '__main__':
    main()
