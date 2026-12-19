"""Labeled contact sheets of MBM PNGs. usage: mbmsheet.py OUTDIR PNG... [--cols N] [--scale S]"""
import sys, os
from PIL import Image, ImageDraw

args = sys.argv[1:]
cols, scale, maxw = 4, 1, 1000
if '--cols' in args:
    i = args.index('--cols'); cols = int(args[i + 1]); del args[i:i + 2]
if '--scale' in args:
    i = args.index('--scale'); scale = int(args[i + 1]); del args[i:i + 2]
out, files = args[0], args[1:]
os.makedirs(out, exist_ok=True)
ims = []
for f in files:
    im = Image.open(f).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 0, 255, 255))
    bg.alpha_composite(im)
    ims.append((os.path.basename(f)[:-4], bg.convert('RGB').resize((im.width * scale, im.height * scale), Image.NEAREST)))
# pack rows of `cols`
sheet_no = 0
for start in range(0, len(ims), cols * 4):
    chunk = ims[start:start + cols * 4]
    rows = [chunk[i:i + cols] for i in range(0, len(chunk), cols)]
    W = max(sum(im.width + 4 for _, im in r) for r in rows)
    H = sum(max(im.height for _, im in r) + 12 for r in rows)
    sh = Image.new('RGB', (W, H), (40, 40, 40))
    d = ImageDraw.Draw(sh)
    y = 0
    for r in rows:
        x = 0
        for name, im in r:
            d.text((x + 1, y), name, fill=(255, 255, 0))
            sh.paste(im, (x, y + 11))
            x += im.width + 4
        y += max(im.height for _, im in r) + 12
    sh.save(os.path.join(out, f'sheet{sheet_no:02d}.png'))
    sheet_no += 1
print(sheet_no, 'sheets')
