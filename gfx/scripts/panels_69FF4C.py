"""69FF4C manager-rank ladder (10 coloured strips, 神様店長 .. ビンボー神店長) -> English rank names from text.txt.
Each strip keeps its own fill colours / dark outline / soft outer glow, sampled from the original lettering.
Run from repo root: python3 -W ignore gfx/scripts/panels_69FF4C.py"""
import os, sys
from collections import Counter
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gfxtext  # noqa: E402

NAME = '69FF4C'
# original lettering boxes (x0, y0, x1, y1) and the English lines for each strip
STRIPS = [
    ((17, 9, 73, 23), ['Godlike Manager']),
    ((18, 32, 73, 46), ['Genius Manager']),
    ((6, 58, 86, 70), ['Amazing Manager']),
    ((13, 81, 77, 94), ['Great Manager']),
    ((32, 106, 59, 119), ['Manager']),
    ((7, 130, 84, 143), ['OK Manager']),
    ((18, 154, 72, 167), ['Bad Manager']),
    ((5, 178, 85, 191), ['Really Bad Manager']),
    ((5, 202, 87, 214), ['Really, Really', 'Bad Manager']),
    ((6, 225, 89, 239), ['Apocalyptically', 'Bad Manager']),
]
FONT, BOLD, LINEH = 'h5x10', 0, 10
OUTLINE = 2  # #211831


# per strip (fill top, fill bottom, outer glow), picked from the original lettering's colours
STYLES = [(58, 47, 16), (61, 49, 21), (63, 49, 39), (63, 49, 33), (63, 49, 33),
          (63, 49, 33), (63, 49, 44), (56, 45, 30), (40, 35, 25), (20, 18, 14)]


def nb8(pts):
    return {(x + i, y + j) for x, y in pts for i in (-1, 0, 1) for j in (-1, 0, 1)}


def main():
    src = Image.open(os.path.join(gfxtext.ORIG, NAME + '.png'))
    im = src.copy()
    sp, px = src.load(), im.load()
    W, H = im.size
    styles = STYLES
    # erase all lettering: every row inside the lettering bands repeats its clean 4-px left margin
    for (x0, y0, x1, y1), _ in STRIPS:
        for y in range(y0 - 3, y1 + 4):
            for x in range(4, W - 4):
                px[x, y] = sp[x % 4, y]
    for k, ((x0, y0, x1, y1), lines) in enumerate(STRIPS):
        top, bot, glow = styles[k]
        cy = (y0 + y1) / 2.0
        n = len(lines)
        ytop = round(cy - (9 + (n - 1) * LINEH) / 2.0)
        ink = set()
        for i, t in enumerate(lines):
            pix, w, h = gfxtext.render_line(t, FONT, BOLD, 1, 1, 1)
            ox = (W - w) // 2
            ink |= {(ox + a, ytop + i * LINEH + b) for a, b in pix}
        ol = nb8(ink) - ink
        gl = nb8(ink | ol) - ink - ol
        for p in gl:
            if 0 <= p[0] < W and 0 <= p[1] < H:
                px[p] = glow
        for p in ol:
            px[p] = OUTLINE
        for (x, y) in ink:
            row = (y - ytop) % LINEH
            px[x, y] = top if row < 5 else bot
    im.save(os.path.join(gfxtext.NEW, NAME + '.png'))
    print('wrote', NAME, styles)


if __name__ == '__main__':
    main()
