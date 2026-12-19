"""One-off: selection-menu items over 16 chars wrap onto a second row and break the cursor."""
import glob
REPL = [
    ('"Actually, keep it\\nDelete it!!!"', '"Keep it after all\\nDelete it!!!"'),
    ('"Right! Let\'s do it!\\nWhat\'s that, again?"', '"Of course, OK!\\nWhat was that?"'),
    ('"Don\'t delete anything\\nDelete them!\\n"', '"Don\'t delete\\nDelete them!\\n"'),
    ('"That\'s fine!\\nI\'ll protect this store!"', '"That\'s fine!\\nLet\'s save it!"'),
]
for f in sorted(glob.glob('new-data/DSC/*.txt')):
    b = open(f, 'rb').read().decode('utf-8')
    n = b
    for a, c in REPL:
        n = n.replace(a, c)
    if n != b:
        open(f, 'wb').write(n.encode('utf-8'))
        print('fixed', f)
