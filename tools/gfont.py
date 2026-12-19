"""Glyph access for graphics redraws: game MFM fonts (ASCII mapped to SJIS fullwidth codes) and custom PNG fonts.
glyph(font, ch) -> list of rows (0/1), advance width."""
import os, sys
sys.path.append(os.path.dirname(__file__))
import mfmfont

_cache = {}

# glyphs replaced for legibility: the game's h5x10 'm' is 4px and reads as 'n'
PATCH = {
    ('h5x10', 'm'): ['.....', '.....', '####.', '#.#.#', '#.#.#', '#.#.#', '#.#.#', '#.#.#', '#.#.#', '.....'],
}


def _sjis_code(ch):
    if ch == ' ':
        return 0x4081
    b = ch.encode('cp932') if ord(ch) > 0x7f else chr(ord(ch) + 0xFEE0).encode('cp932') if 0x21 <= ord(ch) <= 0x7e else ch.encode('cp932')
    if ch == "'":
        b = '’'.encode('cp932')
    if ch == '"':
        b = '”'.encode('cp932')
    if ch == '-':
        b = '－'.encode('cp932')
    return b[0] | (b[1] << 8)


def font(name):
    if name not in _cache:
        if name in mfmfont.FONTS:
            _cache[name] = mfmfont.load(mfmfont.FONTS[name])
        else:
            raise KeyError(name)
    return _cache[name]


def trim(rows):
    """columns used -> (first, last) or None"""
    cols = [x for x in range(len(rows[0])) if any(r[x] for r in rows)]
    return (cols[0], cols[-1]) if cols else None


def glyph(fname, ch, prop=True, space=None):
    """Returns (rows cropped horizontally, advance). prop=True trims side bearings (variable width)."""
    w, h, g = font(fname)
    if (fname, ch) in PATCH:
        p = [[1 if c == '#' else 0 for c in r] for r in PATCH[(fname, ch)]]
        return p, len(p[0])
    code = _sjis_code(ch)
    rows = g.get(code)
    if rows is None:
        raise KeyError(f'{fname}: no glyph for {ch!r} ({code:04x})')
    if not prop:
        return rows, w
    t = trim(rows)
    if t is None:
        sp = space if space is not None else max(2, w // 3)
        return [[0] * sp for _ in rows], sp
    a, b = t
    return [r[a:b + 1] for r in rows], b - a + 1
