"""List ShowSelMenu items longer than N chars (default 16), with file:line."""
import glob, re, sys
N = int(sys.argv[1]) if len(sys.argv) > 1 else 16
for f in sorted(glob.glob('new-data/DSC/*.txt')):
    for ln, line in enumerate(open(f, encoding='utf-8'), 1):
        if 'ShowSelMenu' not in line:
            continue
        m = re.search(r'"(.*)"', line)
        if not m:
            continue
        for item in m.group(1).split('\\n'):
            if len(item) > N:
                print('%s:%d %d %s' % (f, ln, len(item), item))
