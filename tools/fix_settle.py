"""One-off: clean spreadsheet artifacts (_x000D_) and typos in the weekly settlement scripts."""
import glob
REPL = [
    (r'\x04$0\x1a\nyen._x000D_ This\nweek, proceeds\nwere \x04$1\x1a yen,\nnyu.',
     r'\x04$0\x1a yen.\nThis week,\nproceeds were\n\x04$1\x1a yen, nyu.'),
    ('_x000D_', ''),
    ("Last weeks'", "Last week's"),
    (r'item this was\n', r'item this week\nwas '),
]
for f in sorted(glob.glob('new-data/DSC/*.txt')):
    b = open(f, 'rb').read().decode('utf-8')
    o = b
    for a, c in REPL:
        b = b.replace(a, c)
    if b != o:
        open(f, 'wb').write(b.encode('utf-8'))
        print('fixed', f)
