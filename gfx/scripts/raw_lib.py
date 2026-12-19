"""Helpers for raw (uncompressed) ROM graphics: BrcS screens (raw 4bpp tiles + raw u16 map), SPX sprite frames.
Used by gfx/scripts/raw_gen.py. Reads the ORIGINAL rom; writes gfx/raw/*.png / *.map / *.hex consumed by tools/rawinject.py."""
import os, sys, struct, glob
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
ROM = open(glob.glob(os.path.join(ROOT, 'rom', '*.gba'))[0], 'rb').read()
RAW = os.path.join(ROOT, 'gfx', 'raw')
PALDIR = os.path.join(RAW, 'pal')


def pal16(name):
    """16-colour bank saved from an in-game palette dump: gfx/raw/pal/<name>.bin (32 bytes BGR555)."""
    p = open(os.path.join(PALDIR, name + '.bin'), 'rb').read()
    out = []
    for i in range(16):
        c = p[2 * i] | p[2 * i + 1] << 8
        out += [(c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8]
    return out + [0] * (768 - len(out))


def rom_pal(off):
    out = []
    for i in range(16):
        c = ROM[off + 2 * i] | ROM[off + 2 * i + 1] << 8
        out += [(c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8]
    return out + [0] * (768 - len(out))


def tile_px(data):
    """32 bytes 4bpp -> 8x8 list of rows"""
    rows = []
    for y in range(8):
        r = []
        for x in range(8):
            b = data[y * 4 + x // 2]
            r.append((b >> 4) if x & 1 else b & 15)
        rows.append(r)
    return rows


def px_tile(rows):
    out = bytearray(32)
    for y in range(8):
        for x in range(8):
            out[y * 4 + x // 2] |= (rows[y][x] & 15) << (4 * (x & 1))
    return bytes(out)


def flip(rows, h, v):
    r = [list(reversed(x)) if h else list(x) for x in rows]
    return list(reversed(r)) if v else r


class Brcs:
    """BrcS screen: header 'BrcS' w h ... at hdr, map at hdr+20; tiles block at a 0x100-aligned+0x14 offset."""

    def __init__(self, hdr):
        assert ROM[hdr:hdr + 4] == b'BrcS'
        self.hdr = hdr
        self.w, self.h = struct.unpack_from('<II', ROM, hdr + 4)
        self.mapoff = hdr + 20
        self.map = list(struct.unpack_from('<%dH' % (self.w * self.h), ROM, self.mapoff))
        self.ntiles = max(e & 0x3ff for e in self.map) + 1
        prow = hdr - 0x100
        while not any(ROM[prow:prow + 32]):
            prow -= 0x100
        self.paloff = prow
        self.tileoff = (prow - 32 * self.ntiles - 0x14) // 0x100 * 0x100 + 0x14
        self.tiles = [tile_px(ROM[self.tileoff + 32 * i:self.tileoff + 32 * i + 32]) for i in range(self.ntiles)]

    def render(self, tiles=None, mp=None):
        tiles = tiles or self.tiles
        mp = mp or self.map
        im = Image.new('P', (self.w * 8, self.h * 8))
        px = im.load()
        for ty in range(self.h):
            for tx in range(self.w):
                e = mp[ty * self.w + tx]
                t = flip(tiles[e & 0x3ff], e & 0x400, e & 0x800)
                for y in range(8):
                    for x in range(8):
                        px[tx * 8 + x, ty * 8 + y] = t[y][x]
        return im

    def retile(self, im):
        """Re-cut an edited screen image into tiles + map. Cells that did not change keep their entry;
        changed cells get a matching tile (any flip) or a tile id freed by the edit. Returns (tiles, map)."""
        px = im.load()
        orig = self.render().load()
        W = self.w
        cell = lambda p, tx, ty: [[p[tx * 8 + x, ty * 8 + y] for x in range(8)] for y in range(8)]
        changed = set()
        for ty in range(self.h):
            for tx in range(W):
                if cell(px, tx, ty) != cell(orig, tx, ty):
                    changed.add((tx, ty))
        keep = {self.map[ty * W + tx] & 0x3ff for ty in range(self.h) for tx in range(W) if (tx, ty) not in changed}
        free = [i for i in range(self.ntiles) if i not in keep]
        tiles = [list(map(list, t)) for t in self.tiles]
        mp = list(self.map)
        index = {}  # canonical tile bytes -> (id, hflip, vflip)
        for i in keep:
            for h in (0, 1):
                for v in (0, 1):
                    index.setdefault(px_tile(flip(tiles[i], h, v)), (i, h, v))
        for (tx, ty) in sorted(changed, key=lambda c: (c[1], c[0])):
            blk = cell(px, tx, ty)
            key = px_tile(blk)
            if key not in index:
                if not free:
                    raise SystemExit('BrcS %06X: out of tiles (needs more than %d)' % (self.hdr, self.ntiles))
                i = free.pop(0)
                tiles[i] = blk
                index[key] = (i, 0, 0)
            i, h, v = index[key]
            e = self.map[ty * W + tx]
            mp[ty * W + tx] = (e & 0xF000) | i | (0x400 if h else 0) | (0x800 if v else 0)
        # blank out tiles no longer referenced (keeps the block tidy)
        used = {e & 0x3ff for e in mp}
        for i in range(self.ntiles):
            if i not in used:
                tiles[i] = [[0] * 8 for _ in range(8)]
        return tiles, mp, len(free)


def text_pts(text, font, bold=0, spacing=1, boldy=0, scaley=1):
    """ink pixel set (cell coords, row 0 = cap top) and width"""
    import gfont
    pts = set()
    x = 0
    for ch in text:
        rows, adv = gfont.glyph(font, ch, space=3)
        for yy, r in enumerate(rows):
            for xx, v in enumerate(r):
                if v:
                    for b in range(bold + 1):
                        for by in range(boldy + scaley):
                            pts.add((x + xx + b, yy * scaley + by))
        x += adv + bold + spacing
    return pts, x - spacing


def text_width(text, font, bold=0, spacing=1):
    return text_pts(text, font, bold, spacing)[1]


def draw(im, text, font, y, fg, x=None, cx=None, right=None, tl=None, br=None, bold=0, spacing=1, ol8=True,
         shadow=None, clip=None, boldy=0, scaley=1):
    """Draw text with the game's font. y = cap top. tl/br: outline colour for pixels up-left / down-right of
    the ink (same index for a plain outline). shadow: 1-px drop shadow (down-right) index, no outline.
    clip: (x0,y0,x1,y1) inclusive; pixels outside are not drawn. Returns (x0, x1) of the ink."""
    pts, w = text_pts(text, font, bold, spacing, boldy, scaley)
    if cx is not None:
        x = cx - w // 2
    elif right is not None:
        x = right - w + 1
    pts = {(x + a, y + b) for a, b in pts}
    px = im.load()

    def put(p, c):
        if clip and not (clip[0] <= p[0] <= clip[2] and clip[1] <= p[1] <= clip[3]):
            return
        if 0 <= p[0] < im.width and 0 <= p[1] < im.height:
            px[p] = c
    if shadow is not None:
        for (a, b) in pts:
            if (a + 1, b + 1) not in pts:
                put((a + 1, b + 1), shadow)
    if tl is not None:
        nb = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j] if ol8 else [(-1, 0), (1, 0), (0, -1), (0, 1)]
        ring = {(a + i, b + j) for a, b in pts for i, j in nb} - pts
        for (a, b) in ring:
            below_right = any(q in pts for q in ((a - 1, b), (a, b - 1), (a - 1, b - 1)))
            put((a, b), br if (below_right and br is not None) else tl)
    for p in pts:
        put(p, fg)
    return x, x + w - 1


def fill(im, rect, c):
    px = im.load()
    x0, y0, x1, y1 = rect
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = c


def zoom(im, s=3):
    return im.convert('RGB').resize((im.width * s, im.height * s), Image.NEAREST)


def side(a, b, s=3):
    a, b = zoom(a, s), zoom(b, s)
    out = Image.new('RGB', (a.width + b.width + 6, max(a.height, b.height)), (255, 0, 255))
    out.paste(a, (0, 0))
    out.paste(b, (a.width + 6, 0))
    return out


def tiles_png(tiles, cols, pal, path):
    rows = (len(tiles) + cols - 1) // cols
    im = Image.new('P', (cols * 8, rows * 8))
    im.putpalette(pal)
    px = im.load()
    for i, t in enumerate(tiles):
        for y in range(8):
            for x in range(8):
                px[i % cols * 8 + x, i // cols * 8 + y] = t[y][x]
    im.save(path)


def save_map(mp, w, path):
    with open(path, 'w') as f:
        for y in range(len(mp) // w):
            f.write(' '.join('%04x' % e for e in mp[y * w:(y + 1) * w]) + '\n')


def spx_frames(spx):
    """list of (w, h, romoffset) for SPX sprite file frames (section 2)"""
    secs = {}
    for k in range(8):
        o, s, i, _ = struct.unpack_from('>4I', ROM, spx + 16 + 16 * k)
        if not o:
            break
        secs[i] = spx + o
    s2 = secs[2]
    cnt = struct.unpack_from('>H', ROM, s2)[0]
    base = s2 + 0x10 + 16 * cnt
    out = []
    for i in range(cnt):
        w, h, _, _, off, size = struct.unpack_from('>4H2I', ROM, s2 + 0x10 + 16 * i)
        out.append((w, h, base + off))
    return out


def obj_image(off, w, h, pal):
    """OBJ 1D-mapped 4bpp sprite at rom offset -> indexed image (tile order == image order with cols=w/8)."""
    im = Image.new('P', (w, h))
    im.putpalette(pal)
    px = im.load()
    tw = w // 8
    for t in range(w * h // 64):
        rows = tile_px(ROM[off + 32 * t:off + 32 * t + 32])
        for y in range(8):
            for x in range(8):
                px[t % tw * 8 + x, t // tw * 8 + y] = rows[y][x]
    return im
