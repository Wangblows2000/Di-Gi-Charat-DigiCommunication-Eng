"""Decode the game's MFM fonts. As a module: load(addr) -> (w, h, {code: [[pix]]}).
CLI: mfmfont.py ROM OUTDIR  -> one sheet PNG per font for viewing."""
import struct, sys, os

ROM = os.path.join(os.path.dirname(__file__), '..', 'rom', 'DiGi Charat - DigiCommunication (J) [!].gba')
FONTS = {  # name: rom offset of MFM header
    'k12': 0xEC32C, 'h6x12': 0x11AC48, 'k8': 0x11D57C, 'h4x8': 0x12F3F8,
    'k10': 0x13116C, 'h5x10': 0x158798,
    'g48': 0x15AAEC, 'g8x10': 0x160548, 'g13x12': 0x1607A8, 'g8x8': 0x1617D0,
    'g10': 0x161BBC, 'g12x16': 0x161FC8, 'g14x22': 0x29D214, 'g64': 0x29D93C,
}
_rom = None


def load(off, rom=None):
    global _rom
    d = rom or _rom or open(ROM, 'rb').read()
    _rom = d
    w, h, flag = d[off + 5], d[off + 6], d[off + 7]
    n, size = struct.unpack('<HH', d[off + 8:off + 12])
    data = struct.unpack('<I', d[off + 16:off + 20])[0] - 0x8000000
    glyphs = {}
    for i in range(n):
        p = data + i * size
        code = struct.unpack('<H', d[p:p + 2])[0]
        raw = d[p + 2:p + size]
        rows = []
        if flag & 0x10:  # 4bpp, row-major, low nibble first
            bpr = (w + 1) // 2
            for y in range(h):
                r = []
                for x in range(w):
                    b = raw[y * bpr + x // 2] if y * bpr + x // 2 < len(raw) else 0
                    r.append((b >> 4) if x & 1 else (b & 15))
                rows.append(r)
        else:  # 1bpp, MSB first
            bpr = (w + 7) // 8
            for y in range(h):
                r = []
                for x in range(w):
                    b = raw[y * bpr + x // 8]
                    r.append(1 if b & (0x80 >> (x % 8)) else 0)
                rows.append(r)
        glyphs[code] = rows
    return w, h, glyphs


if __name__ == '__main__':
    from PIL import Image
    rom = open(sys.argv[1], 'rb').read()
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for name, off in FONTS.items():
        w, h, g = load(off, rom)
        codes = sorted(g)
        cols = 32
        im = Image.new('L', (cols * (w + 1), ((len(codes) + cols - 1) // cols) * (h + 1)), 40)
        for i, c in enumerate(codes):
            for y, r in enumerate(g[c]):
                for x, v in enumerate(r):
                    if v:
                        im.putpixel(((i % cols) * (w + 1) + x, (i // cols) * (h + 1) + y), 255 if v == 1 else 60 + v * 12)
        im.save(os.path.join(out, f'{name}.png'))
        print(name, w, h, len(codes), ' '.join(hex(c) for c in codes[:8]))
