"""Title logo 6734BC (256x256): "Di Gi Charat" small line over big bubbly "DigiCommunication", rebuilt in the
original's layer style. Big word: white letters, each with its own 2-px coloured rim (red, yellow, lavender,
pink, blue, green ...), letters overlapping like a bouncy stack, one thick white band around the whole word,
a light->dark blue ring, a dark rim (pink-red below, grey-blue above) and a soft pink drop glow underneath.
Small line: pale-yellow letters with coloured rims and a pink drop shadow, like デ・ジ・キャラット.
The orange bell of the original is kept at the top-right. Letter shapes: Inter Black, condensed and rounded
at 8x resolution, then snapped to pixels.  Run from repo root: python3 -W ignore gfx/scripts/title_logo.py"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
NAME = '6734BC'
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
S = 8          # supersampling for the letter shapes
W = H = 256

# palette indices of the original logo
WHITE, SHADE = 63, 50                       # letter/band white, letter inner shade (#d6d6e7)
RING = [47, 29, 12]                         # inner -> outer blue ring (#8ce7ff #5ac6ff #2994f7)
EDGE_BELOW, EDGE_ABOVE, EDGE_SIDE = 1, 13, 3  # #a54a6b / #7b8ca5 / #636ba5
GLOW = [11, 42, 46]                         # #d65a7b, #ffa5bd, #f7bdbd (pink drop glow)
RIMS = [  # (outer, inner) per-letter coloured rim, cycled like the original kana
    (34, 15),   # red      #ff214a / #ff5a52
    (36, 52),   # yellow   #ffad4a / #ffe74a
    (19, 28),   # lavender #8c84d6 / #ad9cd6
    (17, 31),   # pink     #e7638c / #f784ad
    (12, 38),   # blue     #2994f7 / #6bd6ff
    (14, 33),   # green    #00d66b / #29ff94
]
SMALL_FILL = 60                             # pale yellow (#fff7ad) like デ・ジ・キャラット
SMALL_RIMS = [(34, 15), (12, 38), (17, 31), (49, 54), (18, 43), (36, 30), (14, 33)]


def dil(m, r=1, cross=False):
    out = m.copy()
    for i in range(r):
        a = out.copy()
        a[1:, :] |= out[:-1, :]; a[:-1, :] |= out[1:, :]
        a[:, 1:] |= out[:, :-1]; a[:, :-1] |= out[:, 1:]
        if not (cross or (cross is None and i % 2)):
            a[1:, 1:] |= out[:-1, :-1]; a[:-1, :-1] |= out[1:, 1:]
            a[1:, :-1] |= out[:-1, 1:]; a[:-1, 1:] |= out[1:, :-1]
        out = a
    return out


def shift(m, dx, dy):
    o = np.zeros_like(m)
    ys, xs = np.nonzero(m)
    ys, xs = ys + dy, xs + dx
    ok = (ys >= 0) & (ys < m.shape[0]) & (xs >= 0) & (xs < m.shape[1])
    o[ys[ok], xs[ok]] = True
    return o


def glyph(ch, xh, cx, fat, thr=118):
    """1x bool mask of a condensed + rounded Inter Black glyph, and its baseline row.
    i/j get a round dot set clearly apart from the stem (the font's dot merges at this size)."""
    if ch in 'ij':
        m, b = glyph('ı' if ch == 'i' else 'ȷ', xh, cx, fat, thr)
        top = np.nonzero(m.any(axis=1))[0][0]
        d = max(3, m.shape[1] - (1 if m.shape[1] > 4 else 0))   # dot diameter
        gap = 2
        rows = d + gap
        if top >= rows:
            out = m.copy()
        else:
            out = np.vstack([np.zeros((rows - top, m.shape[1]), bool), m]); b += rows - top
            top = rows
        yy, xx = np.mgrid[0:d, 0:d]
        c = (d - 1) / 2.0
        dot = (xx - c) ** 2 + (yy - c) ** 2 <= (c + 0.45) ** 2
        x0 = (m.shape[1] - d) // 2 + (1 if ch == 'j' else 0)
        out[top - rows:top - gap, max(0, x0):max(0, x0) + d] |= dot[:, :out.shape[1] - max(0, x0)]
        return out, b
    em = xh / 0.546
    f = ImageFont.truetype(FONT, int(round(em * S)))
    ch_h = int(em * S * 1.6)
    base = int(em * S * 1.15)
    im = Image.new('L', (int(em * S * 1.8) + 8 * S, ch_h), 0)
    ImageDraw.Draw(im).text((4 * S, base), ch, font=f, fill=255, anchor='ls')
    bb = im.getbbox()
    im = im.crop((bb[0] - 2 * S, 0, bb[2] + 2 * S, ch_h))
    im = im.resize((max(1, int(im.width * cx)), im.height), Image.LANCZOS)
    if fat:
        im = im.filter(ImageFilter.GaussianBlur(fat * S)).point(lambda v: 255 if v > 60 else 0)
    w1, h1 = -(-im.width // S), -(-im.height // S)
    big = Image.new('L', (w1 * S, h1 * S), 0); big.paste(im, (0, 0))
    a = np.asarray(big, dtype=np.float32).reshape(h1, S, w1, S).mean(axis=(1, 3))
    m = a >= thr
    cols = np.nonzero(m.any(axis=0))[0]
    return m[:, cols[0]:cols[-1] + 1], base // S


def layout(word, xh, cx, fat, x0, baseline, overlap, bounce=None, space=0.5):
    out, x = [], x0
    for i, ch in enumerate(word):
        if ch == ' ':
            x += int(round(xh * space))
            continue
        m, b = glyph(ch, xh, cx, fat)
        c = np.zeros((H, W), bool)
        y0 = baseline - b + (bounce[i] if bounce else 0)
        h, w = m.shape
        c[y0:y0 + h, x:x + w] = m
        out.append(c)
        x += w - overlap
    return out, x + overlap


def outside_of(m):
    """pixels of ~m connected to the image border (i.e. not inside a counter)."""
    free = ~m
    out = np.zeros_like(m)
    out[0, :] = free[0, :]; out[-1, :] = free[-1, :]; out[:, 0] = free[:, 0]; out[:, -1] = free[:, -1]
    while True:
        n = dil(out, 1, cross=True) & free
        if (n == out).all():
            return out
        out = n


def paint_letters(px, letters, rims, fill, shade, hole_fill=WHITE, rim_w=2):
    """each letter in order (later ones overlap earlier): outer rim, inner rim, body.
    Counters (holes) get only a 1-px rim so they stay open."""
    for i, m in enumerate(letters):
        o, inn = rims[i % len(rims)]
        outs = outside_of(m)
        holes = ~m & ~outs
        if rim_w == 2:
            px[dil(m, 2, cross=None) & outs] = o
            px[dil(m, 1) & outs & ~m] = inn
        else:
            px[dil(m, 1) & outs] = o
        px[holes] = hole_fill
        px[dil(m, 1) & holes] = o
        px[m] = fill
        if shade:  # soft inner shade along the lower-right edge
            px[m & ~shift(m, -1, -1)] = SHADE


def surround(px, shape, band, ring, glow, edge_above):
    """band + ring + edge + glow around `shape`, painted only where px is still empty (0)."""
    layers = []
    cur = shape
    for _ in range(band):
        cur = dil(cur, 1, cross=len(layers) % 2 == 1)
        layers.append((cur, WHITE))
    for col in ring:
        cur = dil(cur, 1, cross=len(layers) % 2 == 1)
        layers.append((cur, col))
    full = cur
    edge = dil(full, 1, cross=True) & ~full
    below = shift(full, 0, 1) & edge
    above = shift(full, 0, -1) & edge
    paint = np.zeros_like(px)
    prev = full | edge
    for g, col in enumerate(glow):
        gm = shift(dil(full, g + 1, cross=g % 2 == 1), 1, 2) & ~prev
        paint[gm] = col
        prev |= gm
    paint[edge] = EDGE_SIDE
    paint[above] = edge_above
    paint[below] = EDGE_BELOW
    for m, col in reversed(layers):
        paint[m] = col
    sel = (px == 0) & (paint > 0)
    px[sel] = paint[sel]


def main():
    src = Image.open(os.path.join(ROOT, 'orig-data', 'MBM', NAME + '.png'))
    sp = np.asarray(src)
    px = np.zeros((H, W), np.uint8)

    # ---- big word
    word = 'DigiCommunication'
    xh, cx, fat, ov = 16, 0.555, 0.2, -2
    bounce = [0, 1, -1, 1, 0, -1, 1, -1, 0, 1, -1, 0, 1, -1, 0, 1, -1]
    _, wdt = layout(word, xh, cx, fat, 0, 60, ov, bounce)
    X0, BASE = (W - wdt) // 2 - 5, 144   # a little left of centre: the bell sticks out on the right
    letters, x1 = layout(word, xh, cx, fat, X0, BASE, ov, bounce)
    paint_letters(px, letters, RIMS, WHITE, True)
    shape = px > 0
    # bell (from the original) on the top-right of the word
    yy, xx = np.mgrid[0:H, 0:W]
    bell = ((xx - 188) ** 2 + (yy - 121.5) ** 2 <= 10.4 ** 2) & np.isin(
        sp, [52, 48, 36, 30, 25, 44, 15, 7, 1, 2, 9, 50, 11, 4, 56, 60, 57, 53, 40, 22, 31, 24, 37, 46, 42, 17])
    comp = np.zeros_like(bell)
    comp[121, 188] = True
    while True:  # keep only the bell itself (the connected blob around its centre)
        n = dil(comp, 1) & bell
        if (n == comp).all():
            break
        comp = n
    bell = comp & ((xx - 188) ** 2 + (yy - 121.5) ** 2 <= 10.0 ** 2)
    by, bx = np.nonzero(bell)
    tx, ty = x1 - 16, BASE - 34
    bmask = np.zeros((H, W), bool)
    bmask[by - by.min() + ty, bx - bx.min() + tx] = True
    px[bmask] = sp[by, bx]
    surround(px, shape | dil(bmask, 1), 3, RING, GLOW, EDGE_ABOVE)

    # ---- small line, drawn over the big word's top band
    sxh, scx, sgap = 9, 0.8, -2
    _, sw = layout('Di Gi Charat', sxh, scx, 0.2, 0, 60, sgap, space=0.9)
    SX0 = X0 + 14
    sl, _ = layout('Di Gi Charat', sxh, scx, 0.2, SX0, BASE - 27, sgap, space=0.9)
    sub = np.zeros((H, W), np.uint8)
    paint_letters(sub, sl, SMALL_RIMS, SMALL_FILL, False, rim_w=1)
    surround(sub, sub > 0, 0, [], [42, 46], 20)
    px[sub > 0] = sub[sub > 0]

    out = Image.fromarray(px, 'P')
    out.putpalette(src.getpalette())
    out.save(os.path.join(ROOT, 'new-data', 'MBM', NAME + '.png'), transparency=0)
    ys, xs = np.nonzero(px)
    print('wrote', NAME, 'bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'small', SX0, SX0 + sw)


if __name__ == '__main__':
    main()
