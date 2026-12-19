"""One-off: insert the missing space after a closing quote ("Checkout"is -> "Checkout" is)."""
import glob, re
pat = re.compile(r'(\\"[A-Z][A-Za-z ]*[a-z])\\"([a-z])')
for f in sorted(glob.glob('new-data/DSC/*.txt')):
    b = open(f, 'rb').read().decode('utf-8')
    n = pat.sub(lambda m: m.group(1) + r'\" ' + m.group(2), b)
    if n != b:
        open(f, 'wb').write(n.encode('utf-8'))
        print('fixed', f)
