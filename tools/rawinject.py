"""Inject edited raw (uncompressed) graphics into a built ROM, in place.
usage: python3 tools/rawinject.py ROM
Reads gfx/raw/raw.tsv (made by gfx/scripts/raw_gen.py). Rows: offset<TAB>ntiles<TAB>cols<TAB>note
  ntiles = number  -> gfx/raw/OFF.png, indexed, cols*8 wide, tiles in ROM order; writes ntiles*32 bytes of 4bpp
  ntiles = map     -> gfx/raw/OFF.map, hex u16 entries, cols = WxH; writes W*H*2 bytes
  ntiles = hex     -> gfx/raw/OFF.hex, hex bytes (cols = byte count); writes them
Every target range must still hold the ORIGINAL rom bytes (or already the new ones): the build must not have moved
or rewritten it. Sizes must match exactly; nothing is relocated."""
import sys, os, glob
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
RAW = os.path.join(ROOT, 'gfx', 'raw')
ORIG = open(glob.glob(os.path.join(ROOT, 'rom', '*.gba'))[0], 'rb').read()


def png_tiles(path, ntiles, cols):
    im = Image.open(path)
    assert im.mode == 'P', '%s: not indexed' % path
    rows = (ntiles + cols - 1) // cols
    assert im.size == (cols * 8, rows * 8), '%s: size %s, want %s' % (path, im.size, (cols * 8, rows * 8))
    px = im.load()
    out = bytearray()
    for t in range(rows * cols):
        tb = bytearray(32)
        for y in range(8):
            for x in range(8):
                c = px[t % cols * 8 + x, t // cols * 8 + y]
                assert c < 16, '%s: index %d > 15 in tile %d' % (path, c, t)
                tb[y * 4 + x // 2] |= c << (4 * (x & 1))
        if t < ntiles:
            out += tb
        else:
            assert not any(tb), '%s: pixels in padding tile %d' % (path, t)
    return bytes(out)


def main():
    rompath = sys.argv[1]
    rom = bytearray(open(rompath, 'rb').read())
    n = 0
    for line in open(os.path.join(RAW, 'raw.tsv')):
        if not line.strip() or line.startswith('#'):
            continue
        off_s, kind, cols, note = line.rstrip('\n').split('\t')[:4]
        off = int(off_s, 16)
        if kind == 'map':
            w, h = map(int, cols.split('x'))
            ents = [int(t, 16) for t in open(os.path.join(RAW, off_s + '.map')).read().split()]
            assert len(ents) == w * h, '%s.map: %d entries, want %d' % (off_s, len(ents), w * h)
            data = b''.join(e.to_bytes(2, 'little') for e in ents)
        elif kind == 'hex':
            data = bytes.fromhex(''.join(open(os.path.join(RAW, off_s + '.hex')).read().split()))
            assert len(data) == int(cols), '%s.hex: %d bytes, want %s' % (off_s, len(data), cols)
        else:
            data = png_tiles(os.path.join(RAW, off_s + '.png'), int(kind), int(cols))
        cur = bytes(rom[off:off + len(data)])
        if cur != ORIG[off:off + len(data)] and cur != data:
            sys.exit('rawinject: %s (%s): ROM bytes differ from the original rom; the build moved/changed them'
                     % (off_s, note))
        rom[off:off + len(data)] = data
        n += 1
    open(rompath, 'wb').write(rom)
    print('rawinject: %d blocks written to %s' % (n, rompath))


if __name__ == '__main__':
    main()
