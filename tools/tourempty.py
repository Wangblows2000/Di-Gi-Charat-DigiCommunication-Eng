"""List tour dirs whose shots never leave the black debug screen (script did not run)."""
import glob, os
from PIL import Image
for d in sorted(glob.glob('work/qa/tour/*/')):
    shots = sorted(glob.glob(d + 's*.png'))
    live = 0
    for s in shots:
        im = Image.open(s).convert('L').resize((30, 20))
        if sum(1 for v in im.getdata() if v > 40) > 60:
            live += 1
    print(os.path.basename(d.rstrip('/')), len(shots), live)
