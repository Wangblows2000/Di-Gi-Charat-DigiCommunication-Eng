"""List the 4bpp tiles a text-mode BG uses inside a screen rect, from a VRAM dump.
usage: bgtiles.py vram.bin charbase mapbase x0 y0 x1 y1 [out.bin]
Writes the raw 32-byte tiles (in map order, unique) to out.bin for vramfind/vrammatch."""
import sys, struct
v = open(sys.argv[1], 'rb').read()
cb, mb = int(sys.argv[2], 0), int(sys.argv[3], 0)
x0, y0, x1, y1 = (int(a) for a in sys.argv[4:8])
seen, out = set(), b''
for ty in range(y0 // 8, (y1 + 7) // 8):
    row = []
    for tx in range(x0 // 8, (x1 + 7) // 8):
        e = struct.unpack_from('<H', v, mb + 2 * (ty * 32 + tx))[0]
        t = e & 0x3ff
        row.append('%03x' % t)
        if t not in seen:
            seen.add(t)
            out += v[cb + 32 * t: cb + 32 * t + 32]
    print(' '.join(row))
if len(sys.argv) > 8:
    open(sys.argv[8], 'wb').write(out)
