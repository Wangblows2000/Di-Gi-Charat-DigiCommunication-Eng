"""6674EC settlement screen: 決算 (with furigana) -> "Final / Report" on the blue disc, お店ポイント -> "Shop Points".
The disc behind the kanji is rebuilt by sampling clean disc pixels at the same radius (keeps rim + shading),
then text is drawn with tools/gfxtext ops. Run from repo root: python3 -W ignore gfx/scripts/panels_6674EC.py"""
import math, os, sys
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gfxtext  # noqa: E402

NAME = '6674EC'
CX, CY, R = 276.5, 48.5, 25.0
PAPER = set(range(51, 62))
LABEL = {1, 2, 3, 4, 6, 8, 9, 11, 13, 15, 16, 20, 24, 32, 62}


def thick(t, **kw):
    """2-px outline: four shifted outline-colour passes, then the text with its 1-px outline."""
    out = []
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        o = dict(kw, op='text', text=t, fg=kw['outline'], y=kw['y'] + dy, cx=kw['cx'] + dx)
        o.pop('gradient', None)
        out.append(o)
    out.append(dict(kw, op='text', text=t))
    return out


def rebuild_disc(im):
    px = im.load()
    W, H = im.size
    # pixels to rebuild: whole disc band covered by furigana + kanji, plus kanji spill outside the rim
    mask = set()
    for y in range(26, 64):
        for x in range(249, 306):
            r = math.hypot(x - CX, y - CY)
            if r <= R or px[x, y] not in PAPER:
                mask.add((x, y))
    clean = []
    for y in range(22, 76):
        if 66 <= y <= 69:  # "statement of accounts" micro-text crosses the disc here
            continue
        for x in range(248, 307):
            r = math.hypot(x - CX, y - CY)
            if r <= R + 0.5 and (x, y) not in mask and px[x, y] not in PAPER:
                clean.append((r, math.atan2(y - CY, x - CX), px[x, y]))
    src = im.copy().load()
    for (x, y) in sorted(mask):
        r = math.hypot(x - CX, y - CY)
        if r > R:  # outside the disc: paper texture from further down the same column
            for dy in (44, 52, 60, 36):
                if y + dy < H and src[x, y + dy] in PAPER:
                    px[x, y] = src[x, y + dy]
                    break
            continue
        if r <= R - 4:  # interior: horizontal streak texture from the clean band under the kanji
            yy = 63 + (y % 3)
            span = [xx for xx in range(249, 306) if math.hypot(xx - CX, yy - CY) <= R - 4]
            sx = span[(x - span[0] + (y * 13) % len(span)) % len(span)]  # per-row shift keeps streaks horizontal
            px[x, y] = src[sx, yy]
            continue
        want = math.atan2(-(y - CY), x - CX)  # vertical mirror angle (bottom half is mostly clean)
        best = min(clean, key=lambda c: (abs(c[0] - r) > 0.5, abs(c[0] - r) // 0.5,
                                         abs(math.remainder(c[1] - want, 2 * math.pi))))
        px[x, y] = best[2]


def main():
    im = Image.open(os.path.join(gfxtext.ORIG, NAME + '.png')).copy()
    rebuild_disc(im)
    ops = []
    st = {'font': 'k12', 'bold': 1, 'spacing': 2, 'fg': 62, 'outline': 5, 'gradient': [[0, 62], [7, 45]]}
    ops += thick('Final', cx=277, y=30, **st)
    ops += thick('Report', cx=277, y=46, **st)
    ops.append({'op': 'copy', 'from': NAME, 'rect': [349, 90, 417, 103], 'to': [349, 105]})  # clean streaks above
    ops.append({'op': 'inpaint', 'rect': [347, 119, 417, 119],'keep': [i for i in range(64) if i not in LABEL]})
    ops.append({'op': 'text', 'text': 'Shop Points', 'font': 'h6x12', 'bold': 1, 'spacing': 2, 'x': 351, 'y': 107,
                'fg': 62, 'outline': 2})
    gfxtext.load = lambda n, _im=im: _im if n == NAME else Image.open(os.path.join(gfxtext.ORIG, n + '.png'))
    out = gfxtext.apply({'name': NAME, 'ops': ops})
    out.save(os.path.join(gfxtext.NEW, NAME + '.png'))
    print('wrote', NAME)


if __name__ == '__main__':
    main()
