"""Generate gfx/specs/stamps.json (coins + fair banners). Big stamps/chain counters: stamps_draw.py.
Run from repo root: python3 gfx/scripts/stamps_gen.py"""
import json
spec = []

# rock-paper-scissors coins: erase hiragana (dark blue 9 + light glow 12/13/14/15), write English over the hand
for i, t, font in [("63AC48", "Scissors", "k8"), ("63AFF4", "Rock", "k10"), ("63B308", "Paper", "k10")]:
    spec.append({"name": i, "ops": [
        {"op": "inpaint", "rect": [4, 18, 59, 46], "keep": [0, 1, 2, 3, 4, 5, 6]},
        {"op": "text", "text": t, "font": font, "cx": 32, "y": 29 if font == "k8" else 28,
         "fg": 9, "outline": 15, "outline8": True, "spacing": 0},
    ]})

# fair banners: id -> (line 1, pill fill idx, pill shade idx)
BAN = {
    "67F800": ("Bargain", 6, 7), "67FAE8": ("Fair", 6, 7), "67FDA8": ("Dejiko Fair", 8, 3),
    "6800CC": ("Ky Fair", 14, 13), "6803D4": ("Coo Fair", 14, 13), "6806D8": ("Puchiko Fair", 2, 1),
    "6809FC": ("Piyoko Fair", 14, 13), "680D18": ("Rik Fair", 14, 13), "681014": ("Usada Fair", 5, 4),
}
for i, (t, a, b) in BAN.items():
    spec.append({"name": i, "ops": [
        {"op": "fill", "rect": [0, 0, 79, 12], "index": 0},
        {"op": "inpaint", "rect": [17, 14, 63, 27], "keep": [0, a, b]},
        {"op": "text", "text": t, "font": "k8" if i in ("6806D8",) else "k10", "cx": 40,
         "y": 5 if i in ("6806D8",) else 3, "fg": 10, "outline": 9, "outline8": True, "spacing": 0},
        {"op": "text", "text": "On Now!", "font": "k10", "cx": 40, "y": 16, "fg": 10, "outline": 9, "outline8": True, "spacing": 0},
    ]})
json.dump(spec, open('gfx/specs/stamps.json', 'w'), indent=1)
