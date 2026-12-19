"""Generate gfx/specs/cards.json for the minigame instruction cards."""
import json, os, sys
from PIL import Image
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gfont

FONT = 'h6x12'

CARDS = {
 '642778': dict(title='Sevens',
   ctl=['+Control Pad: Choose card', 'A Button: Confirm'],
   pink=['Play same-suit cards out from the 7s, gema!'],
   body=['Build each suit outward from the 7. First to play all their cards wins, gema!',
         'No move? You may pass up to 3 times, gema.',
         'Run out of passes and you lose, gema...']),
 '6459A8': dict(title='Daifugo',
   ctl=['+Control Pad: Choose card', 'A Button: Confirm'],
   pink=['Play cards stronger than the last, gema!'],
   body=['First to play all their cards wins, and the last one holding cards loses, gema...',
         'Strength order: 2→K→Q→J→10→9→...→3, gema.',
         'No stronger card? You pass, gema.']),
 '648AAC': dict(title='Save Gema, Nyo!',
   ctl=['+Control Pad: ←→ Move', 'A Button: Jump'],
   pink=["Catch the monkey before time's up, gema!"],
   body=['Hold ↑ for 2 seconds to dash, gema',
         'Time your dash and catch the monkey, gema!',
         'If you hit a rock or tree the monkey will escape, so dodge them well, gema']),
 '64B798': dict(title='Cherry Blossom Catch, Nyu',
   ctl=['+Control Pad: ←→ Move', 'A Button: Jump'],
   pink=["Catch the falling petals before time's up, gema!"],
   body=["If you touch a caterpillar or such, it's a miss, so dodge them well, gema"]),
 '64DA68': dict(title='Bean Throw, Pyo!',
   ctl=['+Control Pad: ←→ Move', 'A Button: Throw bean'],
   pink=['Pelt the oncoming Gang grunts with beans, gema!'],
   body=["If a Black Gema Gema Gang grunt reaches you, it's game over, gema",
         'Hit them with beans and drive them back, gema!']),
 '6503A4': dict(title='Poker',
   ctl=['+Control Pad: Choose card', 'A Button: Confirm'],
   pink=['Make a hand from your 5 cards, gema!'],
   body=['Swap out unwanted cards for new ones to build a hand. The strongest hand wins, gema!',
         'Make pairs or runs, gema!',
         'Ask mom or dad about the hands, gema~♪']),
 '653734': dict(title='Make Change, Nyo!',
   ctl=['+Control Pad: ←→ Move', 'B Button: Speed up!'],
   pink=["Hit customers with stars to collect money before time's up, gema!"],
   body=['Collect exactly the target amount, gema!',
         "Miss a star and it's a miss, gema",
         'Too much money is no good either, gema...!']),
 '6567A0': dict(title='Welcome, Nyo!',
   ctl=['+Control Pad: Move 8-way', 'B Button: Speed up!'],
   pink=['Lead customers to Gamers in time, gema!'],
   body=["Touch a customer and they'll follow you. Lead them to the glowing spot, gema",
         'Lead lots at once for a high score, gema!',
         'But if another customer touches the line, it breaks, gema']),
 '659FA0': dict(title='Shiritori',
   ctl=['+Control Pad: Choose word', 'A Button: Confirm word'],
   pink=["Let's all play shiritori, gema!"],
   body=['Pick a word starting with the last syllable of the previous word, gema!',
         'E.g. if the last word was "Dejiko", pick a word starting with "ko", gema',
         '3 mistakes allowed, gema!']),
 '65CD64': dict(title='Speed',
   ctl=['+Control Pad: Choose card', 'A Button: Confirm'],
   pink=['Two players play a card at the same time, then quickly play cards that follow it, gema!'],
   body=['Be faster than your opponent. First to play all their cards wins, gema',
         'Order: ...2→3→4... or ...2←3←4..., gema']),
 '65F888': dict(title='Tidy Up, Nyo!',
   ctl=['+Control Pad: Move 4-way', 'B Button: Speed up!'],
   pink=["Move the boxes in order in time, gema!"],
   body=['Numbers appear on the boxes at first, so push them to the goal in order, gema',
         'Boxes can only be pushed, so be careful, gema!']),
 '662354': dict(title='Squeaky Clean, Nyo!',
   ctl=['+Control Pad: Move 4-way', 'A Button: Scrub floor'],
   pink=["Clean the shop's dirty spots before time's up, gema!"],
   body=['Line the mop up with a dirty spot and mash the A Button to clean it, gema',
         'Dodge the customers while you clean, gema!']),
 '664E40': dict(title='Candy Collector',
   ctl=['+Control Pad: ←→ Move', 'A Button: Hold to rise'],
   pink=["Collect candy before time's up, gema!"],
   body=["Hit a B.G.G. grunt and it's a miss, gema",
         'Dodge and collect the target amount of candy, gema!']),
}


def width(text, font, spacing=1, bold=0):
    w = 0
    for ch in text:
        w += gfont.glyph(font, ch)[1] + spacing
    return w - spacing + bold


def wrap(text, font, maxw):
    words = text.split(' ')
    lines, cur = [], ''
    for wd in words:
        t = (cur + ' ' + wd) if cur else wd
        if width(t, font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    lines.append(cur)
    return lines


def idx(im, hexes):
    pal = im.getpalette()
    cnt = {}
    for v in im.get_flattened_data() if hasattr(im, 'get_flattened_data') else im.getdata():
        cnt[v] = cnt.get(v, 0) + 1
    t = [int(hexes[0][k:k + 2], 16) for k in (0, 2, 4)]
    best = None
    bd = None
    for i in range(len(pal) // 3):
        if cnt.get(i, 0) < 8:
            continue
        d = sum(abs(pal[3 * i + k] - t[k]) for k in range(3))
        if bd is None or d < bd or (d == bd and cnt[i] > cnt[best]):
            best, bd = i, d
    return best


specs = []
report = []
for cid, c in CARDS.items():
    im = Image.open(os.path.join(ROOT, 'orig-data', 'MBM', cid + '.png'))
    cyan = idx(im, ['73fff7'])
    cream = idx(im, ['ffefad'])
    peach = idx(im, ['ffd6b5'])
    pink = idx(im, ['f7949c'])
    white = idx(im, ['ffffde'])
    outl = idx(im, ['525252'])
    ops = [
        {"op": "fill", "rect": [6, 2, 233, 30], "index": 0},
        {"op": "fill", "rect": [7, 35, 144, 61], "index": 0},
        {"op": "fill", "rect": [7, 64, 233, 153], "index": 0},
    ]
    tf = 'k12'
    tw = width(c['title'], tf, 1, 1)
    ops.append({"op": "text", "text": c['title'], "font": tf, "x": 10, "y": 10, "bold": 1,
                "fg": cream, "outline": outl, "outline8": True,
                "gradient": [[0, cream], [6, peach]]})
    for n, l in enumerate(c['ctl']):
        report.append((cid, 'ctl', width(l, FONT)))
        ops.append({"op": "text", "text": l, "font": FONT, "x": 10, "y": 38 + 12 * n,
                    "fg": cyan, "outline": outl, "outline8": True})
    y = 67
    pl = []
    for p in c['pink']:
        pl += wrap(p, FONT, 218)
    for l in pl:
        ops.append({"op": "text", "text": l, "font": FONT, "x": 11, "y": y,
                    "fg": pink, "outline": outl, "outline8": True})
        y += 13
    y += 4
    bl = []
    for p in c['body']:
        bl += wrap(p, FONT, 220)
    # the on-screen End button sits bottom-right: keep low lines clear of it
    if y + 13 * (len(bl) - 1) >= 112:
        bl, yy = [], y
        for p in c['body']:
            words, cur = p.split(' '), ''
            for wd in words:
                t = (cur + ' ' + wd) if cur else wd
                lim = 176 if yy >= 112 else 220
                if width(t, FONT) <= lim:
                    cur = t
                else:
                    bl.append(cur); yy += 13; cur = wd
            bl.append(cur); yy += 13
    report.append((cid, 'lines', len(pl), len(bl), tw))
    for l in bl:
        ops.append({"op": "text", "text": l, "font": FONT, "x": 10, "y": y,
                    "fg": white, "outline": outl, "outline8": True})
        y += 13
    specs.append({"name": cid, "ops": ops})
json.dump(specs, open(os.path.join(ROOT, 'gfx', 'specs', 'cards.json'), 'w'), indent=1)
for r in report:
    flag = ''
    if r[1] == 'ctl' and r[2] > 138:
        flag = ' TOO WIDE'
    if r[1] == 'lines' and r[2] + r[3] > 6 - (r[2] - 1) * 0 and (r[2] == 1 and r[3] > 5 or r[2] == 2 and r[3] > 4):
        flag = ' TOO MANY'
    print(r, flag)
