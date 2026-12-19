"""Redraw text in an indexed MBM PNG from a JSON spec.

usage: gfxtext.py SPEC.json [--preview OUT.png]
Spec (JSON, one object or a list of objects):
{
  "name": "6A79C4",                 # MBM id; source orig-data/MBM/<name>.png, output new-data/MBM/<name>.png
  "base": "6AF4F0",                 # optional: start from another original image (same size) instead
  "ops": [                          # applied in order
    {"op": "copy", "from": "6AF4F0", "rect": [x0,y0,x1,y1], "to": [x,y]},   # copy pixels from another orig image (to defaults to rect origin)
    {"op": "fill", "rect": [x0,y0,x1,y1], "index": 5},                     # solid fill (rect inclusive)
    {"op": "rowfill", "rect": [...]},     # each row: fill with colour of pixel just left of the rect (or right if left is outside)
    {"op": "colfill", "rect": [...]},     # each column: fill with colour of pixel just above the rect (or below)
    {"op": "inpaint", "rect": [...], "keep": [idx,...]},  # replace pixels in rect whose index is NOT in keep... by nearest-neighbour of kept pixels
    {"op": "replace", "rect": [...], "from": [i,...], "index": j},          # recolour indices
    {"op": "pixels", "index": i, "points": [[x,y],...]},                    # hand-placed pixels
    {"op": "text", "text": "Album", "font": "k10", "x": 10, "y": 20,       # x,y = top-left of ink box
       "cx": 32,                       # or centre x (overrides x); "right": x for right-aligned
       "fg": 1, "outline": 2, "outline8": true, "shadow": 3, "shadowdx": 1, "shadowdy": 1,
       "bold": 1, "spacing": 1, "lines": ["two","lines"], "lineh": 12, "scalex": 1, "scaley": 1,
       "gradient": [[row_offset, index], ...]}   # fg index per ink row (row_offset from top of glyph)
  ]
}
Fonts: game fonts from tools/mfmfont.py FONTS (k12 k10 k8 h6x12 h5x10 h4x8). Text is proportional (side bearings trimmed).
"""
import json, os, sys
from PIL import Image

sys.path.append(os.path.dirname(__file__))
import gfont

ROOT = os.path.join(os.path.dirname(__file__), '..')
ORIG = os.path.join(ROOT, 'orig-data', 'MBM')
NEW = os.path.join(ROOT, 'new-data', 'MBM')


def load(name):
    return Image.open(os.path.join(ORIG, name + '.png'))


def rect(r, im):
    x0, y0, x1, y1 = r
    return max(0, x0), max(0, y0), min(im.width - 1, x1), min(im.height - 1, y1)


def render_line(text, font, bold, spacing, scalex, scaley):
    cols = []  # list of glyph matrices
    x = 0
    pix = set()
    h = 0
    for ch in text:
        rows, adv = gfont.glyph(font, ch)
        h = len(rows)
        for yy, r in enumerate(rows):
            for xx, v in enumerate(r):
                if v:
                    for b in range(bold + 1):
                        for sx in range(scalex):
                            for sy in range(scaley):
                                pix.add(((x + xx) * scalex + sx + b, yy * scaley + sy))
        x += adv + spacing
    width = (x - spacing) * scalex + bold if text else 0
    return pix, width, h * scaley


def draw_text(im, op):
    font = op.get('font', 'k10')
    bold = op.get('bold', 0)
    spacing = op.get('spacing', 1)
    sx, sy = op.get('scalex', 1), op.get('scaley', 1)
    lines = op.get('lines') or [op['text']]
    lineh = op.get('lineh')
    px = im.load()
    y = op.get('y', 0)
    fg = op['fg']
    outline = op.get('outline')
    shadow = op.get('shadow')
    grad = op.get('gradient')
    for li, line in enumerate(lines):
        pix, w, h = render_line(line, font, bold, spacing, sx, sy)
        # trim top/bottom empty rows so y is top of ink? keep glyph box for consistent baselines
        if 'cx' in op:
            x0 = op['cx'] - w // 2
        elif 'right' in op:
            x0 = op['right'] - w + 1
        else:
            x0 = op.get('x', 0)
        ly = y + li * (lineh or (h + 1))
        pts = {(x0 + a, ly + b) for a, b in pix}
        if shadow is not None:
            dx, dy = op.get('shadowdx', 1), op.get('shadowdy', 1)
            sh = {(a + dx, b + dy) for a, b in pts}
            if outline is not None:
                sh |= {(a + ox + dx, b + oy + dy) for a, b in pts for ox, oy in nb(op)}
            for p in sh:
                put(px, im, p, shadow)
        if outline is not None:
            ol = {(a + ox, b + oy) for a, b in pts for ox, oy in nb(op)} - pts
            for p in ol:
                put(px, im, p, outline)
        for (a, b) in pts:
            c = fg
            if grad:
                off = b - ly
                for ro, idx in grad:
                    if off >= ro:
                        c = idx
            put(px, im, (a, b), c)


def nb(op):
    if op.get('outline8', True):
        return [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
    return [(-1, 0), (1, 0), (0, -1), (0, 1)]


def put(px, im, p, c):
    if 0 <= p[0] < im.width and 0 <= p[1] < im.height:
        px[p] = c


def apply(spec):
    name = spec['name']
    im = load(spec.get('base', name)).copy()
    ref = load(name)
    if spec.get('base'):
        im.putpalette(ref.getpalette())
    px = im.load()
    for op in spec.get('ops', []):
        k = op['op']
        if k == 'copy':
            src = load(op['from'])
            x0, y0, x1, y1 = op['rect']
            tx, ty = op.get('to', [x0, y0])
            sp = src.load()
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    put(px, im, (tx + x - x0, ty + y - y0), sp[x, y])
        elif k == 'fill':
            x0, y0, x1, y1 = rect(op['rect'], im)
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    px[x, y] = op['index']
        elif k == 'rowfill':
            x0, y0, x1, y1 = rect(op['rect'], im)
            for y in range(y0, y1 + 1):
                c = px[x0 - 1, y] if x0 > 0 else px[x1 + 1, y]
                for x in range(x0, x1 + 1):
                    px[x, y] = c
        elif k == 'colfill':
            x0, y0, x1, y1 = rect(op['rect'], im)
            for x in range(x0, x1 + 1):
                c = px[x, y0 - 1] if y0 > 0 else px[x, y1 + 1]
                for y in range(y0, y1 + 1):
                    px[x, y] = c
        elif k == 'inpaint':
            x0, y0, x1, y1 = rect(op['rect'], im)
            keep = set(op['keep'])
            todo = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if px[x, y] not in keep]
            todo_s = set(todo)
            while todo:
                nxt = []
                done = {}
                for (x, y) in todo:
                    cs = [px[x + dx, y + dy] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                          if 0 <= x + dx < im.width and 0 <= y + dy < im.height and (x + dx, y + dy) not in todo_s]
                    if cs:
                        done[(x, y)] = max(set(cs), key=cs.count)
                    else:
                        nxt.append((x, y))
                if not done:
                    break
                for p, c in done.items():
                    px[p] = c
                todo_s -= set(done)
                todo = nxt
        elif k == 'replace':
            x0, y0, x1, y1 = rect(op['rect'], im)
            fr = set(op['from'])
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if px[x, y] in fr:
                        px[x, y] = op['index']
        elif k == 'pixels':
            for p in op['points']:
                put(px, im, tuple(p), op['index'])
        elif k == 'text':
            draw_text(im, op)
        else:
            raise ValueError(k)
    return im


def main():
    args = sys.argv[1:]
    prev = None
    if '--preview' in args:
        i = args.index('--preview'); prev = args[i + 1]; del args[i:i + 2]
    specs = json.load(open(args[0], encoding='utf-8'))
    if isinstance(specs, dict):
        specs = [specs]
    os.makedirs(NEW, exist_ok=True)
    outs = []
    for s in specs:
        im = apply(s)
        im.save(os.path.join(NEW, s['name'] + '.png'), transparency=0) if False else im.save(os.path.join(NEW, s['name'] + '.png'))
        outs.append((s['name'], im))
        print('wrote', s['name'])
    if prev:
        # side by side orig | new at 3x, transparent index 0 shown magenta
        rows = []
        for n, im in outs:
            o = load(n)
            a, b = show(o), show(im)
            row = Image.new('RGB', (a.width * 2 + 6, a.height), (40, 40, 40))
            row.paste(a, (0, 0)); row.paste(b, (a.width + 6, 0))
            rows.append(row)
        W = max(r.width for r in rows); H = sum(r.height + 4 for r in rows)
        sh = Image.new('RGB', (W, H), (40, 40, 40))
        y = 0
        for r in rows:
            sh.paste(r, (0, y)); y += r.height + 4
        z = 3 if W < 500 else 2 if W < 800 else 1
        sh.resize((sh.width * z, sh.height * z), Image.NEAREST).save(prev)


def show(im):
    pal = im.getpalette()
    rgb = im.convert('RGB')
    px, rp = im.load(), rgb.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y] == 0:
                rp[x, y] = (255, 0, 255)
    return rgb


if __name__ == '__main__':
    main()
