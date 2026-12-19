"""Title-screen bouncing press-start letters (9 sprites, 32x32, スタートを / おすにょ) -> PRESS / START.
In game the sprites sit 5 on row 1 and 4 on row 2 (pitch ~13 px, heavily overlapping), so row 1 holds
P R E S S (one letter each) and row 2 spreads S T A R T over its 4 sprites: slightly narrower letters,
shifted inside their sprites, with R+T sharing the last sprite.
Style: purple body (each sprite keeps its own purples, light at top), 2-px light rim lit from the
top-left (white) with a grey drop edge at the bottom-right.
Run from repo root: python3 -W ignore gfx/scripts/title_press.py"""
import os
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
CAP = 17  # cap height in px
# sprite id -> letters as (char, x offset of the letter centre from the sprite centre, horizontal scale)
ROW2 = 0.78
SPRITES = [
    ('63F888', [('P', 0, 1.0)]), ('63F9B8', [('R', 0, 1.0)]), ('63FAE4', [('E', 0, 1.0)]),
    ('63FBBC', [('S', 0, 1.0)]), ('63FCCC', [('S', 0, 1.0)]),
    # row 2: letter pitch 11 px over sprites 13 px apart -> centres at 0, -2, -4, (-6, +5)
    ('63FE00', [('S', 0, ROW2)]), ('63FF44', [('T', -2, ROW2)]), ('640060', [('A', -4, ROW2)]),
    ('640194', [('R', -6, ROW2), ('T', 5, ROW2)]),
]


def glyph(ch, sx):
    for size in range(18, 34):
        f = ImageFont.truetype(FONT, size)
        m = Image.new('L', (48, 40), 0)
        ImageDraw.Draw(m).text((6, 34), ch, font=f, fill=255, anchor='ls')
        bb = m.point(lambda v: 255 if v >= 110 else 0).getbbox()
        if bb[3] - bb[1] >= CAP:
            break
    m = m.crop((bb[0] - 2, bb[1], bb[2] + 2, bb[3]))
    m = m.resize((max(1, round(m.width * sx)), m.height), Image.LANCZOS).point(lambda v: 255 if v >= 110 else 0)
    b2 = m.getbbox()
    m = m.crop(b2)
    return {(x, y) for y in range(m.height) for x in range(m.width) if m.getpixel((x, y))}, m.width, m.height


def main():
    for n, letters in SPRITES:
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
        im = Image.new('P', (32, 32), 0)
        im.putpalette(pal)
        px = im.load()
        for ch, dx, sx in letters:  # later letters overlap earlier ones
            ink, w, h = glyph(ch, sx)
            ox = 16 + dx - w // 2
            oy = 6 + (19 - h) // 2
            ink = {(x + ox, y + oy) for x, y in ink}
            ring1 = {(x + i, y + j) for x, y in ink for i in (-1, 0, 1) for j in (-1, 0, 1)} - ink
            ring2 = {(x + i, y + j) for x, y in ink | ring1 for i in (-1, 0, 1) for j in (-1, 0, 1)
                     if abs(i) + abs(j) < 2} - ink - ring1

            def lit(p, dist):  # >0: rim on the lit (top-left) side, <0: shadow (bottom-right) side
                s = 0
                for d in range(1, dist + 1):
                    s += ((p[0] + d, p[1] + d) in ink) - ((p[0] - d, p[1] - d) in ink)
                return s
            for p in ring2:
                if 0 <= p[0] < 32 and 0 <= p[1] < 32:
                    px[p] = W13 if lit(p, 3) > 0 else G9 if lit(p, 3) < 0 else G11
            for p in ring1:
                if 0 <= p[0] < 32 and 0 <= p[1] < 32:
                    px[p] = W14 if lit(p, 2) >= 0 else G10
            top, bot = oy, oy + h - 1
            for (x, y) in ink:
                t = (y - top) / max(1, bot - top)          # 0 at top .. 1 at bottom
                px[x, y] = purples[::-1][min(len(purples) - 1, int(t * len(purples)))]  # light at top
        im.save(os.path.join(ROOT, 'new-data', 'MBM', n + '.png'), transparency=0)
    print('wrote', ' '.join(n for n, _ in SPRITES))


if __name__ == '__main__':
    main()
