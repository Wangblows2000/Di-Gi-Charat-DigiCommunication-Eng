"""Line-length report for script strings. usage: linelen.py [--over N] FILES...
Counts display chars per line (control codes \\xNN removed, $N counted as 8). Prints histogram, or lines over N."""
import re, sys
from collections import Counter

args = sys.argv[1:]
over = None
if '--over' in args:
    i = args.index('--over'); over = int(args[i + 1]); del args[i:i + 2]
hist = Counter()
for fp in args:
    for ln, line in enumerate(open(fp, encoding='utf-8'), 1):
        s = line.strip()
        if s.startswith('#'):
            continue
        m = re.match(r'(\w+)\s.*?"((?:\\.|[^"\\])*)"', s)
        if not m:
            continue
        cmd, body = m.group(1), m.group(2)
        body = re.sub(r'\\x[0-9a-fA-F]{2}', '', body).replace('\\"', '"').replace('\\\\', '\\')
        body = re.sub(r'\$\d', 'XXXXXXXX', body)
        for part in body.split('\\n'):
            n = len(part)
            hist[(cmd, n)] += 1
            manual = '\\n' in m.group(2) or cmd != 'ShowTextBox'
            if over is not None and n > over and manual:
                print(f'{fp}:{ln}: [{n}] {part}')
if over is None:
    for cmd in sorted({c for c, _ in hist}):
        print(cmd, sorted((n, c) for (cc, n), c in hist.items() if cc == cmd)[-12:])
