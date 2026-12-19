"""Generate gfx/specs/bubblesA.json (run from repo root)."""
import json
from PIL import Image

G = {"6A79C4": "Album", "6A7C48": "Card", "6A7E84": "Card|Trade", "6A811C": "View|Cards", "6A839C": "Continue",
     "6A8640": "Extras", "6A88A0": "Minigames", "6A8B08": "Manager|Ranking", "6A8DAC": "Sound"}
C = {"6AC368": "Album", "6AC644": "New|Game", "6AC990": "Card", "6ACC28": "Card|Trade", "6ACF5C": "View|Cards",
     "6AD260": "Continue", "6AD574": "Debug", "6AD76C": "Extras", "6ADA34": "High|Scores", "6ADD0C": "Minigames",
     "6B1ED8": "Manager|Ranking", "6B2204": "Rules", "6B2450": "Play", "6B2768": "Sound", "6B2A10": "Multi|Chat"}
BG = {"6AC368": (8, 3), "6AC644": (6, 7), "6AC990": (8, 3), "6ACC28": (2, 1), "6ACF5C": (5, 4), "6AD260": (2, 1),
      "6AD574": (8, 3), "6AD76C": (5, 4), "6ADA34": (8, 3), "6ADD0C": (6, 7), "6B1ED8": (6, 7), "6B2204": (2, 1),
      "6B2450": (6, 7), "6B2768": (2, 1), "6B2A10": (5, 4)}
LONG = ("Minigames", "Continue", "Manager")  # tighter spacing so they fit in 64 px

# clean ring template from 6AD574 (Debug): text pixels replaced by same-column neighbours
T = Image.open("orig-data/MBM/6AD574.png")
tp = T.load()
SK = {0, 3, 8}
DOT = [[x, y] for y in range(0, 20) for x in range(64) if tp[x, y] == 15]


def clean(x, y):
    v = tp[x, y]
    if v in SK:
        return v
    for d in range(1, 12):
        for yy in (y - d, y + d):
            if 0 <= yy < 64 and tp[x, yy] in SK:
                return tp[x, yy]
    return 8


def ring_points(bg, rim, lo=18, hi=50, full=False):
    m = {8: bg, 3: rim, 0: 0}
    pts = {}
    for y in range(lo, hi + 1):
        for x in range(64):
            if full or x <= 16 or x >= 47 or y >= 46:
                pts.setdefault(m[clean(x, y)], []).append([x, y])
    return [{"op": "pixels", "index": i, "points": p} for i, p in pts.items()]


def txt(label, style):
    d = {"op": "text", "font": "h6x12" if label.startswith(LONG) else "k12", "bold": 1, "spacing": 1, "cx": 32}
    d.update(style)
    if "|" in label:
        d["lines"] = label.split("|")
        d["lineh"] = 12 if label.startswith("Manager") else 14
        d["y"] = 18
    else:
        d["text"] = label
        d["y"] = 26
    return d


out = []
for n, l in G.items():
    if n == "6A8DAC":
        ops = [{"op": "inpaint", "rect": [0, 22, 63, 44], "keep": [0, 13, 14]}, txt(l, {"fg": 11, "y": 27, "cx": 31})]
    else:
        lo = 10 if l.startswith("Manager") else 18
        ops = ring_points(14, 13, lo, 50, True) + [txt(l, {"fg": 13, "outline": 15})]
    out.append({"name": n, "ops": ops})
for n, l in C.items():
    bg, rim = BG[n]
    lo = 10 if l.startswith("Manager") else 18
    ops = [{"op": "inpaint", "rect": [0, lo, 63, 50], "keep": [0, bg, rim]}] + ring_points(bg, rim, lo) + \
          ([{"op": "pixels", "index": 15, "points": DOT}] if lo < 18 else []) + \
          [txt(l, {"fg": 9, "outline": 15, "shadow": 14})]
    out.append({"name": n, "ops": ops})
json.dump(out, open("gfx/specs/bubblesA.json", "w"))
