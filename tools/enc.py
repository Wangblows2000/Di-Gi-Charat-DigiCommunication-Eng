"""Convert UTF-8 source text (new-data/DSC/*.txt, new-data/text.txt) to the Shift-JIS (cp932) files the build tool reads.
usage: enc.py SRC_DSC_DIR SRC_TEXT OUT_DSC_DIR OUT_TEXT
Fails (exit 1) on any character cp932 can't encode, naming file and line."""
import os, sys


def conv(src, dst):
    t = open(src, encoding='utf-8').read()
    try:
        b = t.encode('cp932')
    except UnicodeEncodeError as e:
        line = t[:e.start].count('\n') + 1
        print(f'{src}:{line}: cannot encode {t[e.start:e.end]!r}')
        return False
    if os.path.exists(dst) and open(dst, 'rb').read() == b:
        return True
    open(dst, 'wb').write(b)
    return True


def main():
    sd, st, od, ot = sys.argv[1:5]
    os.makedirs(od, exist_ok=True)
    ok = True
    names = set()
    for f in sorted(os.listdir(sd)):
        if f.endswith('.txt'):
            names.add(f)
            ok &= conv(os.path.join(sd, f), os.path.join(od, f))
    for f in os.listdir(od):
        if f not in names:
            os.remove(os.path.join(od, f))
    ok &= conv(st, ot)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
