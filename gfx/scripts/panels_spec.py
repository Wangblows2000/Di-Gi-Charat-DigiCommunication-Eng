"""Build gfx/specs/panels.json (status/info panels, rank strips, multiplayer bars).
usage: python3 gfx/scripts/panels_spec.py   (then render with tools/gfxtext.py)"""
import json, os

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
SH = {"fg": 1, "shadow": 8, "shadowdx": -1, "shadowdy": -1}   # dark ink, white highlight up-left


def jobs():  # 677344 worker job panel
    ops = []
    for y in (34, 59, 84, 109):
        ops.append({"op": "fill", "rect": [323, y, 367, y + 11], "index": 6})
    ops.append({"op": "fill", "rect": [300, 134, 345, 145], "index": 6})
    for y, t in ((35, "Register"), (60, "Service"), (85, "Stocking"), (110, "Cleaning")):
        ops.append({"op": "text", "text": t, "font": "h6x12", "x": 324, "y": y, **SH})
    ops.append({"op": "text", "text": "Skill", "font": "h6x12", "x": 302, "y": 135, **SH})
    return {"name": "677344", "ops": ops}


def store(name, title):  # 67CBC8 / 67E1B8 store stats
    ops = [{"op": "fill", "rect": [246, 29, 380, 42], "index": 5},
           {"op": "text", "text": title, "font": "k12", "x": 250, "y": 30, **SH}]
    rows = [(44, 6, "Reputation"), (60, 7, "Cleanliness"), (76, 6, "Customers"),
            (92, 7, "Sales"), (108, 6, "Money"), (124, 7, "Shop Points")]
    for y, bg, lab in rows:
        ops.append({"op": "fill", "rect": [244, y, 308, y + 13], "index": bg})
        ops.append({"op": "text", "text": lab, "font": "h6x12", "x": 248, "y": y + 2, **SH})
    # unit glyphs: drop 人, 円 -> small "yen"
    ops += [{"op": "fill", "rect": [331, 77, 342, 88], "index": 6},
            {"op": "fill", "rect": [379, 77, 390, 88], "index": 6}]
    for y, bg in ((93, 7), (109, 6)):
        for x in (373, 457):
            ops.append({"op": "fill", "rect": [x, y, x + 11, y + 11], "index": bg})
            ops.append({"op": "text", "text": "yen", "font": "h4x8", "x": x + 1, "y": y + 4, **SH})
    return {"name": name, "ops": ops}


def thick(t, **kw):
    """Text with a 2-px outline: four shifted outline passes, then the real text with a 1-px outline."""
    out = []
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        o = dict(kw, op="text", text=t, fg=kw['outline'], y=kw['y'] + dy)
        if 'cx' in kw:
            o['cx'] = kw['cx'] + dx
        else:
            o['x'] = kw['x'] + dx
        o.pop('gradient', None)
        out.append(o)
    out.append(dict(kw, op="text", text=t))
    return out


def settlement():  # 6674EC 決算 title + お店ポイント label
    disc = [14, 18, 19, 22, 23, 26, 30, 33, 35, 41] + list(range(53, 62))
    ops = [{"op": "inpaint", "rect": [249, 26, 305, 65], "keep": disc}]
    st = {"font": "k12", "bold": 1, "fg": 62, "outline": 5, "outline8": True,
          "gradient": [[0, 62], [7, 45]]}
    ops += thick("Final", cx=278, y=29, **st)
    ops += thick("Report", cx=278, y=46, **st)
    label = [1, 2, 3, 4, 6, 8, 9, 11, 13, 15, 16, 20, 24, 32, 62]
    ops.append({"op": "inpaint", "rect": [348, 105, 416, 119], "keep": [i for i in range(64) if i not in label]})
    ops.append({"op": "text", "text": "Shop Points", "font": "h6x12", "bold": 1, "x": 352, "y": 107,
                "fg": 62, "outline": 2})
    return {"name": "6674EC", "ops": ops}


def main():
    specs = [settlement(), jobs(),store("67CBC8", "Gamers"), store("67E1B8", "Black Gamers")]
    out = os.path.join(ROOT, 'gfx', 'specs', 'panels.json')
    with open(out, 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(s, ensure_ascii=False) for s in specs) + '\n]\n')
    print('wrote', out)


if __name__ == '__main__':
    main()
