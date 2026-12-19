"""Build gfx/specs/panels.json (status/info panels, rank strips, multiplayer bars).
usage: python3 gfx/scripts/panels_spec.py   (then render with tools/gfxtext.py)
6674EC and the title-screen images are done by gfx/scripts/panels_6674EC.py / title_*.py instead."""
import json, os

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
SH = {"fg": 1, "shadow": 8, "shadowdx": -1, "shadowdy": -1}   # dark ink, white highlight up-left


def jobs():  # 677344 worker job panel (names as in text.txt job list)
    ops = []
    for y in (34, 59, 84, 109):
        ops.append({"op": "fill", "rect": [323, y, 367, y + 11], "index": 6})
    ops.append({"op": "fill", "rect": [300, 134, 345, 145], "index": 6})
    # h5x10 so each label fits in 5 tile columns (h6x12 needed more unique tiles than the original)
    for y, t in ((36, "Register"), (61, "Service"), (86, "Stocking"), (111, "Cleaning")):
        ops.append({"op": "text", "text": t, "font": "h5x10", "x": 324, "y": y, **SH})
    ops.append({"op": "text", "text": "Skill", "font": "h5x10", "x": 302, "y": 136, **SH})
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


def patch(name, r, dx, dy=0):
    """Erase rect r by copying the clean paper texture found (dx, dy) away in the same original."""
    x0, y0, x1, y1 = r
    return {"op": "copy", "from": name, "rect": [x0 + dx, y0 + dy, x1 + dx, y1 + dy], "to": [x0, y0]}


def card_big():  # 681864 profile card (values are drawn in the blank line under each label)
    n = "681864"
    ops = [patch(n, [366, 8, 391, 21], 64),
           patch(n, [366, 35, 401, 45], 0, -14), patch(n, [366, 46, 401, 48], 0, -24),
           patch(n, [434, 40, 445, 50], -24), patch(n, [461, 40, 471, 50], -16),
           patch(n, [367, 54, 403, 67], 40), patch(n, [366, 73, 424, 84], 0, 12),
           patch(n, [366, 100, 415, 111], 0, 12), patch(n, [367, 127, 434, 139], 0, -16)]
    big = {"font": "h6x12", "spacing": 1, "fg": 14, "outline": 2, "shadow": 1}
    small = {"font": "h5x10", "spacing": 1, "fg": 14, "outline": 2, "shadow": 1}
    ops += [{"op": "text", "text": "Name", "x": 369, "y": 10, **big},
            {"op": "text", "text": "Birthday", "x": 369, "y": 37, **big},
            {"op": "text", "text": "/", "font": "h6x12", "x": 438, "y": 40, "fg": 15, "shadow": 2},
            {"op": "text", "text": "Blood Type", "x": 369, "y": 56, **big},
            {"op": "text", "text": "Favorite Food", "x": 369, "y": 75, **small},
            {"op": "text", "text": "Favorite Animal", "x": 369, "y": 102, **small},
            {"op": "text", "text": "Person I Respect", "x": 369, "y": 129, **small}]
    return {"name": n, "ops": ops}


def card_small():  # 684BAC profile card, values drawn to the right of each label
    n = "684BAC"
    ops = [patch(n, [272, 7, 301, 21], 96),
           patch(n, [271, 23, 321, 37], 104), patch(n, [322, 23, 373, 37], 96),
           patch(n, [271, 39, 318, 53], 104),
           patch(n, [407, 60, 418, 74], -64), patch(n, [448, 60, 459, 74], -64),
           patch(n, [278, 60, 312, 73], 72), patch(n, [277, 79, 312, 92], 72),
           patch(n, [269, 99, 326, 110], 72), patch(n, [274, 118, 322, 129], 72),
           patch(n, [267, 138, 333, 149], 72)]
    big = {"font": "h6x12", "spacing": 1, "fg": 7, "outline": 5}
    small = {"font": "h5x10", "spacing": 1, "fg": 7, "outline": 5}
    ops += [{"op": "text", "text": "Name", "x": 274, "y": 9, **big},
            {"op": "text", "text": "Best Shop Points", "x": 273, "y": 25, **big},
            {"op": "text", "text": "Title", "x": 273, "y": 41, **big},
            {"op": "text", "text": "Birthday", "x": 270, "y": 62, **big},
            {"op": "text", "text": "/", "x": 411, "y": 62, **big},
            {"op": "text", "text": "Blood Type", "x": 270, "y": 81, **big},
            {"op": "text", "text": "Favorite Food", "x": 269, "y": 100, **small},
            {"op": "text", "text": "Favorite Animal", "x": 269, "y": 119, **small},
            {"op": "text", "text": "Person I Respect", "x": 268, "y": 139, **small}]
    return {"name": n, "ops": ops}


def mp_bar():  # 676314 multiplayer lobby glyph strip: いるよ -> Ready, START押して始め！ -> Press START!
    n = "676314"
    # Built from the sheet's own 12-px letter cells (PLAYER at 648.., START at 888..); D is assembled from P.
    cell = {"P": 648, "L": 660, "A": 672, "Y": 684, "E": 696, "R": 708, "S": 888, "T": 900}

    def put(ch, x):
        if ch == "D":
            o = [{"op": "copy", "from": n, "rect": [648, 0, 659, 5], "to": [x, 0]}]
            o += [{"op": "copy", "from": n, "rect": [648, 6, 659, 6], "to": [x, y]} for y in range(6, 17)]
            o += [{"op": "copy", "from": n, "rect": [648, sy, 659, sy], "to": [x, dy]}
                  for sy, dy in ((5, 17), (4, 18), (3, 19), (2, 20))]
            return o
        return [{"op": "copy", "from": n, "rect": [cell[ch], 0, cell[ch] + 11, 23], "to": [x, 0]}]

    def word(w, x):
        o = []
        for ch in w:
            if ch != " ":
                o += put(ch, x)
            x += 12 if ch != " " else 8
        return o, x

    ops = [{"op": "fill", "rect": [816, 0, 1079, 23], "index": 2}]
    o, _ = word("READY", 822)                  # いるよ cell 816..887
    ops += o
    o, x = word("PRESS START", 888)            # START押して始め！ 888..1079
    ops += o
    ops.append({"op": "copy", "from": n, "rect": [1070, 0, 1077, 23], "to": [x, 0]})  # original "!"
    return {"name": n, "ops": ops}


def specs():
    return [jobs(), store("67CBC8", "Gamers"), store("67E1B8", "Black Gamers"), card_big(), card_small(),
            mp_bar()]


def main():
    out = os.path.join(ROOT, 'gfx', 'specs', 'panels.json')
    with open(out, 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(s, ensure_ascii=False) for s in specs()) + '\n]\n')
    print('wrote', out)


if __name__ == '__main__':
    main()
