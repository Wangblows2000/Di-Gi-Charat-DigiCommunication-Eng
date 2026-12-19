"""Generate gfx/specs/bubblesB.json (erase by D4-symmetry of the round bubble, then lettering)."""
import json, os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import gfxtext
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')

# (id, lines, keep indices (bg+rim), dark rows y0,y1)
M = [('6ADFD4', ['Sevens'], [6, 7], 25, 38), ('6AE2D4', ['Daifugo'], [1, 2], 28, 38),
     ('6AE5B0', ['Save', 'Gema!'], [3, 8], 17, 44), ('6AE908', ['Tidy', 'Up!'], [1, 2], 20, 40),
     ('6AEC18', ['Cherry', 'Catch'], [1, 2], 20, 42), ('6AEF3C', ['Bean', 'Throw'], [13, 14], 20, 44),
     ('6AF254', ['Poker'], [3, 8], 24, 38), ('6AF724', ['Make', 'Change'], [3, 8], 18, 42),
     ('6AFA70', ['Welcome!'], [6, 7], 21, 42), ('6AFDB8', ['Shiritori'], [6, 7], 25, 40),
     ('6B0090', ['Speed'], [4, 5], 24, 39), ('6B0334', ['Squeaky', 'Clean!'], [4, 5], 21, 42),
     ('6B0698', ['Candy', 'Catch'], [4, 5], 19, 44), ('6B09A8', ['Play', 'Together'], [4, 5], 18, 44),
     ('6B0D30', ['Dejiko'], [3, 8], 26, 38), ('6B0FBC', ['Ky'], [13, 14], 22, 39),
     ('6B1210', ['Coo'], [13, 14], 23, 40), ('6B1474', ['Puchiko'], [1, 2], 24, 38),
     ('6B1728', ['Piyoko'], [13, 14], 24, 37), ('6B19BC', ['Rik'], [13, 14], 22, 39),
     ('6B1C00', ['Usada'], [4, 5], 23, 37)]
S = [('6A9CB0', ['Flyers'], [3, 8], 15, 46), ('6A9FAC', ['Bargain'], [1, 2], 24, 40),
     ('6AA27C', ['Add', 'Slots'], [4, 5], 16, 48), ('6AA604', ['Fair'], [12, 13], 18, 47),
     ('6AA8BC', ['Special'], [1, 2], 26, 36), ('6AAB90', ['Items'], [6, 7], 26, 40),
     ('6AAE7C', ['Open', 'Shop'], [3, 8], 20, 43), ('6AB118', ['Slots'], [1, 2], 25, 38),
     ('6AB398', ['Stock'], [4, 5], 25, 39), ('6AB63C', ['Work'], [6, 7], 21, 38)]

C = 61  # bubble spans 6..55 on both axes -> mirror sum 61
TF = [lambda x, y: (y, x), lambda x, y: (C - y, x), lambda x, y: (y, C - x), lambda x, y: (C - y, C - x),
      lambda x, y: (C - x, y), lambda x, y: (x, C - y), lambda x, y: (C - x, C - y)]


def erase_ops(n, keep, ry0, ry1):
    a = np.array(Image.open(os.path.join(ROOT, 'orig-data', 'MBM', n + '.png')))
    ok = set([0] + keep)
    cnt = {k: int((a == k).sum()) for k in keep}
    bg = max(cnt, key=cnt.get)
    pts = {}
    for y in range(ry0, ry1 + 1):
        for x in range(64):
            ring = (x - 30.5) ** 2 + (y - 30.5) ** 2 > 23 ** 2
            if int(a[y, x]) in ok and not ring:
                continue
            v = int(a[y, x]) if int(a[y, x]) in ok else bg
            for f in TF:
                sx, sy = f(x, y)
                if 0 <= sx < 64 and 0 <= sy <= 13 and int(a[sy, sx]) in ok:
                    v = int(a[sy, sx])
                    break
            if int(a[y, x]) not in ok and v == bg and (x - 30.5) ** 2 + (y - 30.5) ** 2 > 25.5 ** 2:
                v = 0
            pts.setdefault(v, []).append([x, y])
    return [{'op': 'pixels', 'index': v, 'points': p} for v, p in pts.items()]


OV = json.load(open(os.path.join(HERE, 'bubblesB_ov.json')))
out = []
for shop, L in ((0, M), (1, S)):
    for n, lines, keep, y0, y1 in L:
        o = OV.get(n, {})
        gray = 14 in keep or 13 in keep
        ry0 = y0 - 2 if y0 > 18 else y0 - 1
        ops = erase_ops(n, keep, ry0, min(52, y1 + 3))
        font = o.get('font', 'k10')
        lh = o.get('lineh', 11)
        nl = len(lines)
        if 'spacing' not in o and 'font' not in o:
            for fnt, sp, lim in (('k10', 1, 43), ('k10', 0, 43), ('k8', 1, 43)):
                if max(gfxtext.render_line(l, fnt, o.get('bold', 0), sp, 1, 1)[1] for l in lines) <= lim:
                    o = dict(o, font=fnt, spacing=sp)
                    break
            else:
                o = dict(o, font='k8', spacing=0)
            font = o['font']
            lh = 11 if font == 'k10' else 10
        cy = (y0 + y1) / 2.0
        h = 9 if font == 'k12' else 8
        top = int(round(cy - (h + (nl - 1) * lh) / 2.0)) + o.get('dy', 0)
        t = {"op": "text", "font": font, "cx": 31 + o.get('dx', 0), "y": top, "bold": o.get('bold', 0),
             "spacing": o.get('spacing', 1), "fg": 9, "outline": 10 if shop else 15,
             "shadow": o.get('shadow', 12 if gray else 14)}
        if nl > 1:
            t["lines"] = lines
            t["text"] = " ".join(lines)
            t["lineh"] = lh
        else:
            t["text"] = lines[0]
        ops.append(t)
        out.append({"name": n, "ops": ops})
json.dump(out, open(os.path.join(HERE, '..', 'specs', 'bubblesB.json'), 'w'), indent=1)
