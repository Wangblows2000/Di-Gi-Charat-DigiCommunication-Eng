"""Generate gfx/specs/buttons.json (run from repo root)."""
import json, sys
sys.path.insert(0, 'tools')
import gfont

# narrow button frame (first set)
CLEAN_A = [
    {"op": "fill", "rect": [2, 2, 28, 2], "index": 4},
    {"op": "pixels", "index": 5, "points": [[29, 2]]},
    {"op": "fill", "rect": [2, 3, 29, 12], "index": 4},
    {"op": "fill", "rect": [3, 13, 29, 13], "index": 4},
    {"op": "fill", "rect": [3, 14, 28, 14], "index": 5},
    {"op": "fill", "rect": [3, 14, 5, 14], "index": 4},
]
# taller frame (Register..Cleaning)
CLEAN_B = [
    {"op": "fill", "rect": [2, 1, 29, 1], "index": 15},
    {"op": "fill", "rect": [2, 2, 29, 13], "index": 4},
    {"op": "fill", "rect": [2, 14, 29, 14], "index": 5},
]


def width(t, font, sp=1):
    return sum(gfont.glyph(font, c)[1] for c in t) + sp * (len(t) - 1)


def run(pieces, font, y, fg=7, gap=0):
    """pieces joined with `gap` px between them (instead of normal 1px spacing), centred on x=16."""
    ws = [width(p, font) for p in pieces]
    tot = sum(ws) + gap * (len(pieces) - 1)
    x = 16 - tot // 2
    ops = []
    for p, w in zip(pieces, ws):
        ops.append({"op": "text", "text": p, "font": font, "x": x, "y": y, "fg": fg})
        x += w + gap
    return ops


def btn(n, t, font="h5x10", y=3, clean=CLEAN_A, pieces=None, **kw):
    if pieces:
        txt = run(pieces, font, y, **kw)
    else:
        txt = [{"op": "text", "text": t, "font": font, "cx": 16, "y": y, "fg": 7}]
    return {"name": n, "ops": clean + txt}


spec = [
    btn("6A6A64", "Quit"), btn("6A6B70", "Select", "h4x8", 4), btn("6A6C74", "Back"),
    btn("6A6D70", "End"), btn("6A6E74", "abc"), btn("6A6F70", "Info"),
    btn("6A7060", "ABC"), btn("6A714C", "No"), btn("6A734C", "Sort"),
    btn("6A7458", "Yes"), btn("6A76D8", "Work"), btn("6A77D8", "Party"),
    btn("6A78CC", "Trap"),
    btn("6A93F8", None, "h4x8", 4, CLEAN_B, pieces=["Regis", "ter"]),
    btn("6A94E8", None, "h4x8", 4, CLEAN_B, pieces=["Scou", "ting"]),
    btn("6A95CC", "Service", "h4x8", 4, CLEAN_B),
    btn("6A96B8", "Goods", "h5x10", 3, CLEAN_B),
    btn("6A97B4", None, "h4x8", 4, CLEAN_B, pieces=["Clea", "ning"]),
]

# selected-state button (black frame): keep row 2/13 col 2 highlight
spec.append({"name": "6A7254", "ops": [
    {"op": "fill", "rect": [3, 2, 28, 2], "index": 4},
    {"op": "pixels", "index": 5, "points": [[29, 2]]},
    {"op": "fill", "rect": [2, 3, 29, 12], "index": 4},
    {"op": "fill", "rect": [3, 13, 29, 13], "index": 4},
    {"op": "fill", "rect": [3, 14, 28, 14], "index": 5},
    {"op": "fill", "rect": [3, 14, 5, 14], "index": 4},
    {"op": "text", "text": "Select", "font": "h4x8", "cx": 16, "y": 4, "fg": 10, "outline": 15, "outline8": True},
]})

# blue buttons
for n, t in (("63B8E0", "Back"), ("63B9EC", "OK")):
    spec.append({"name": n, "ops": [
        {"op": "fill", "rect": [2, 2, 29, 13], "index": 2},
        {"op": "text", "text": t, "font": "h5x10", "cx": 16, "y": 3, "fg": 4, "outline": 5, "outline8": True}]})

# sort labels (64x32, white plate)
def sortlabel(n, t, x0, x1, bottom_right, font="h5x10", y=10):
    cx = (x0 + x1) // 2
    return {"name": n, "ops": [
        {"op": "fill", "rect": [x0, 10, x1, 20], "index": 15},
        {"op": "fill", "rect": [x0 + 1, 9, x1, 9], "index": 15},
        {"op": "fill", "rect": [x0, 21, x1 - 2, 21], "index": 15},
        {"op": "text", "text": t, "font": font, "cx": cx, "y": y, "fg": 10}]}


spec.append(sortlabel("6A65BC", "Char.", 17, 45, 0))
spec.append(sortlabel("6A66DC", "Price", 17, 45, 0))
spec.append(sortlabel("6A6808", "Profit", 14, 48, 0))
spec.append(sortlabel("6A6938", "Count", 17, 45, 0))

# tiny Master tab
spec.append({"name": "6A937C", "ops": [
    {"op": "fill", "rect": [0, 0, 15, 7], "index": 15},
    {"op": "text", "text": "Mstr", "font": "h4x8", "cx": 8, "y": 0, "fg": 10}]})

# big banners: erase Japanese, rebuild plate top, add English
OUTL = [(15, 22, 40, None), (16, 14, 21, 41), (17, 11, 13, 49), (18, 8, 10, 52)]
INTR = [(16, 22, 40), (17, 14, 48), (18, 11, 51)]


def banner(n, t, plate, font="k12", y=3, outline=9, extra=None, **kw):
    ops = [{"op": "fill", "rect": [0, 0, 63, 18], "index": 0}]
    for r, a, b in INTR:
        ops.append({"op": "fill", "rect": [a, r, b, r], "index": plate})
    ops.append({"op": "fill", "rect": [22, 15, 40, 15], "index": 15})
    for r, a, b, c in OUTL[1:]:
        ops.append({"op": "fill", "rect": [a, r, b, r], "index": 15})
        ops.append({"op": "fill", "rect": [62 - b, r, 62 - a, r], "index": 15})
    ops.append({"op": "replace", "rect": [0, 15, 63, 31], "from": [9, 12, 13], "index": plate})
    if extra:
        ops = extra + ops
    ops.append(dict({"op": "text", "text": t, "font": font, "cx": 31, "y": y, "fg": 15, "outline": outline,
                     "outline8": True, "bold": 0}, **kw))
    return {"name": n, "ops": ops}


spec.append(banner("6AB928", "Quit?", 2))
spec.append(banner("6ABB48", "Finish!", 2))
spec.append(banner("6ABF90", "Start!", 6))
spec.append(banner("63EA0C", "Saving", 5))
spec.append(banner("6ABD5C", "Link", 5, extra=[
    {"op": "copy", "from": "63EA0C", "rect": [0, 19, 63, 31], "to": [0, 19]},
    {"op": "fill", "rect": [14, 19, 49, 27], "index": 5},
    {"op": "text", "text": "ERROR", "font": "k8", "cx": 31, "y": 19, "fg": 4, "spacing": 3},
]))
json.dump(spec, open('gfx/specs/buttons.json', 'w'), indent=1)
