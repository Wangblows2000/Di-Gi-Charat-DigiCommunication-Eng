"""Find 32-bit GBA ROM pointers (aligned) whose target falls in [lo,hi).
usage: ptrscan.py ROM lo hi"""
import sys, struct
d = open(sys.argv[1], 'rb').read()
lo, hi = int(sys.argv[2], 16) + 0x08000000, int(sys.argv[3], 16) + 0x08000000
for i in range(0, len(d) - 3, 4):
    v = struct.unpack_from('<I', d, i)[0]
    if lo <= v < hi:
        print('%06X -> %06X' % (i, v - 0x08000000))
