"""One-off: the 2-line stock info bar cut off "$1/$2 of\nthese left" after line 2."""
import glob
for f in sorted(glob.glob('new-data/DSC/*.txt')):
    b = open(f, 'rb').read().decode('utf-8')
    n = b.replace(r'$1/$2 of\nthese left', r'$1/$2 left')
    if n != b:
        open(f, 'wb').write(n.encode('utf-8'))
        print('fixed', f)
