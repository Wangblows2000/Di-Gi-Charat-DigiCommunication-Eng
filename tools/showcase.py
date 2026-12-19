"""Assemble qa/showcase: native shots, 4x nearest-neighbour copies, captioned contact sheet.
usage: showcase.py OUTDIR name=src.png ..."""
import os, sys
from PIL import Image, ImageDraw
out = sys.argv[1]
items = [a.split('=', 1) for a in sys.argv[2:]]
for sub in ('native', 'x4'):
    os.makedirs(os.path.join(out, sub), exist_ok=True)
ims = []
for i, (name, src) in enumerate(items, 1):
    im = Image.open(src).convert('RGB')
    assert im.size == (240, 160), src
    fn = f'{i:02d}_{name}.png'
    im.save(os.path.join(out, 'native', fn))
    im.resize((960, 640), Image.NEAREST).save(os.path.join(out, 'x4', fn))
    ims.append((fn[:-4], im))
cols, z, cap = 5, 2, 14
W, H = 240 * z, 160 * z + cap
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (W + 6) + 6, rows * (H + 6) + 6), (24, 24, 28))
d = ImageDraw.Draw(sheet)
for k, (n, im) in enumerate(ims):
    x, y = 6 + (k % cols) * (W + 6), 6 + (k // cols) * (H + 6)
    sheet.paste(im.resize((240 * z, 160 * z), Image.NEAREST), (x, y))
    d.text((x + 2, y + 160 * z + 1), n, fill=(230, 230, 230))
sheet.save(os.path.join(out, 'contact_sheet.png'))
print(len(ims), 'shots')
