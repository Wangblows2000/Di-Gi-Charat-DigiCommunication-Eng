"""Find 16-byte-stride date layout templates (like 0E6984) by their code sequence."""
import sys
d = open(sys.argv[1], 'rb').read()
for seq in ([0x30, 0x27, 0x28, 0x30, 0x29], [0x30, 0x27, 0x28], [0x28, 0x30, 0x29]):
    for i in range(0, len(d) - 16 * len(seq), 4):
        if all(d[i + 16 * k] == c and d[i + 16 * k + 1:i + 16 * k + 4] == b'\0\0\0' for k, c in enumerate(seq)):
            print(seq, hex(i), d[i - 32:i + 16 * len(seq) + 16].hex(' ', 4))
