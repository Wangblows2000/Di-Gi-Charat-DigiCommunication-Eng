"""Generate English replacements for raw (uncompressed, not MBM) Japanese graphics.
usage: python3 gfx/scripts/raw_gen.py [--preview DIR]
Writes gfx/raw/<OFF>.png (+ .map / .hex) and gfx/raw/raw.tsv, consumed by tools/rawinject.py after the build.
Sources are read from the ORIGINAL rom (rom/*.gba); everything is edited in place at the same offset and size."""
import os, sys, struct, math
sys.path.insert(0, os.path.dirname(__file__))
import raw_lib as L
from PIL import Image

PREV = None
if '--preview' in sys.argv:
    PREV = sys.argv[sys.argv.index('--preview') + 1]
    os.makedirs(PREV, exist_ok=True)
os.makedirs(L.RAW, exist_ok=True)
TSV = []  # (offset, ntiles|kind, cols|shape, note)


def emit_brcs(hdr, im, pal, note):
    b = L.Brcs(hdr)
    tiles, mp, nfree = b.retile(im)
    L.tiles_png(tiles, 16, pal, os.path.join(L.RAW, '%06X.png' % b.tileoff))
    L.save_map(mp, b.w, os.path.join(L.RAW, '%06X.map' % b.mapoff))
    TSV.append(('%06X' % b.tileoff, str(b.ntiles), '16', note + ' (tiles)'))
    TSV.append(('%06X' % b.mapoff, 'map', '%dx%d' % (b.w, b.h), note + ' (BrcS map)'))
    chk = b.render(tiles, mp)
    chk.putpalette(pal)
    assert list(chk.getdata()) == list(im.getdata()), 'retile mismatch %06X' % hdr
    print('BrcS %06X: %d tiles, %d spare' % (hdr, b.ntiles, nfree))
    if PREV:
        o = b.render(); o.putpalette(pal)
        L.side(o, chk, 2).save(os.path.join(PREV, 'brcs_%06X.png' % hdr))


def brcs(hdr, pal=None):
    b = L.Brcs(hdr)
    pal = pal or L.rom_pal(b.paloff)
    im = b.render()
    im.putpalette(pal)
    return b, im, pal


# ---------------------------------------------------------------- Make Change: right-hand panel
def mc_panel(im, F, bg, fg, tl, br):
    for r in [(173, 10, 229, 35), (173, 42, 229, 67), (173, 74, 229, 99), (177, 105, 224, 117)]:
        L.fill(im, r, bg)
    kw = dict(fg=fg, tl=tl, br=br)
    L.draw(im, 'Target', 'k12', 11, cx=199, **kw)
    # units: right of the OBJ digits (which end at x=212), on their baseline (rows 24..33 / 56.. / 88..)
    L.draw(im, 'yen', 'h5x10', 25, x=214, **kw)
    L.draw(im, 'Current', 'k12', 43, cx=199, **kw)
    L.draw(im, 'yen', 'h5x10', 57, x=214, **kw)
    L.draw(im, 'Time', 'k12', 75, cx=199, **kw)
    L.draw(im, 'sec', 'h5x10', 89, x=214, **kw)
    L.draw(im, 'Chances', 'k12', 106, cx=199, **kw)


b, im, pal = brcs(0x1D3E14)
mc_panel(im, 'k12', 1, 9, 5, 3)
emit_brcs(0x1D3E14, im, pal, 'Make Change HUD panel: Target/Current/Time/Chances, yen, sec')

# Make Change result screen (評価): same panel + evaluation box (not reachable by the QA routes: check offline)
b, im, pal = brcs(0x1D9114)
mc_panel(im, 'k12', 7, 10, 5, 3)
kw = dict(fg=10, tl=5, br=3)
for r in [(71, 26, 97, 38), (17, 49, 69, 61), (18, 65, 65, 77), (17, 80, 68, 92), (16, 96, 55, 108), (17, 121, 43, 133)]:
    L.fill(im, r, 1)
L.draw(im, 'Rating', 'k12', 27, cx=84, **kw)
for y, t in [(50, 'Time'), (66, 'Chances'), (81, 'Coins'), (97, 'Optimal'), (122, 'Total')]:
    L.draw(im, t, 'k12', y, x=18, **kw)
emit_brcs(0x1D9114, im, pal, 'Make Change result: Rating/Time/Chances/Coins/Optimal/Total + panel')

# Make Change: "あと ____ 円" -> "Need ____ yen"
b, im, pal = brcs(0x1D2514)
L.fill(im, (47, 104, 70, 116), 0)
L.fill(im, (113, 104, 124, 116), 0)
kw = dict(fg=4, tl=2, br=1)
# only 13 tiles in this block: text must stay inside 3 + 2 tile columns (outline included)
L.draw(im, 'Need', 'h5x10', 106, x=50, **kw)
L.draw(im, 'yen', 'h5x10', 106, x=113, **kw)
emit_brcs(0x1D2514, im, pal, 'Make Change: Need ... yen')

# ---------------------------------------------------------------- small minigame HUDs (bold white, 2-tone outline)
def hud(hdr, erase, texts, note, fg=4, tl=2, br=1):
    b, im, pal = brcs(hdr)
    for r in erase:
        L.fill(im, r, 0)
    for t in texts:
        t = dict(t)
        L.draw(im, t.pop('text'), t.pop('font', 'k12'), t.pop('y'), fg=fg, tl=tl, br=br, bold=t.pop('bold', 1), **t)
    emit_brcs(hdr, im, pal, note)


hud(0x1FF614, [(25, 6, 101, 20), (156, 5, 195, 20)],
    [dict(text='Time Left', y=8, x=26), dict(text='Dirt', y=8, x=158)],
    'Squeaky Clean HUD: Time Left / Dirt')
hud(0x209314, [(20, 137, 98, 151), (149, 139, 187, 152)],
    [dict(text='Time Left', y=139, x=22), dict(text='Left', y=140, x=151)],
    'Tidy Up HUD: Time Left / Left')
hud(0x1FB514, [(5, 4, 83, 18), (116, 126, 178, 153)],
    [dict(text='Time Left', y=6, x=7), dict(text='Goal', y=128, x=118), dict(text='Score', y=141, x=118)],
    'Welcome HUD: Time Left / Goal / Score')
hud(0x1F1E14, [(5, 4, 43, 17), (180, 142, 219, 156)],
    [dict(text='Score', y=6, x=7), dict(text='Time', y=144, right=214)],
    'Bean Throw HUD: Score / Time')
hud(0x1DE414, [(4, 3, 53, 17), (180, 142, 219, 156)],
    [dict(text='Chances', y=5, x=6), dict(text='Time', y=144, right=214)],
    'Save Gema HUD: Chances / Time', fg=6, tl=4, br=1)


# ---------------------------------------------------------------- SPX banner sprites (64x32 OBJ, one colour index)
def spx_pal(spx):
    return L.rom_pal(spx + 0x110)


def emit_obj(off, im, note, pal):
    w, h = im.size
    im.putpalette(pal)
    im.save(os.path.join(L.RAW, '%06X.png' % off))
    TSV.append(('%06X' % off, str(w * h // 64), str(w // 8), note))


def banner(spx, words, note):
    pal = spx_pal(spx)
    frames = L.spx_frames(spx)
    assert len(frames) == len(words), (hex(spx), len(frames))
    prev = []
    for (w, h, off), word in zip(frames, words):
        o = L.obj_image(off, w, h, pal)
        cols = {c for c in o.getdata() if c}
        assert len(cols) == 1, (hex(off), cols)
        c = cols.pop()
        im = Image.new('P', (w, h))
        # chunky 2x2-stroke lettering like the original: 8px font, doubled rows, emboldened columns (14 px tall)
        for font in ('k8', 'h4x8'):
            pts, tw = L.text_pts(word, font, 1, 1, 0, 2)
            if tw <= w - 2:
                break
        L.draw(im, word, font, 9, c, cx=w // 2, bold=1, scaley=2)
        emit_obj(off, im, '%s: %s' % (note, word), pal)
        prev.append((o, im))
    if PREV:
        sh = Image.new('RGB', (2 * 64 * 3 + 6, len(prev) * 33 * 3), (255, 0, 255))
        for i, (o, n) in enumerate(prev):
            o.putpalette(pal); n.putpalette(pal)
            sh.paste(L.zoom(o), (0, i * 99)); sh.paste(L.zoom(n), (64 * 3 + 6, i * 99))
        sh.save(os.path.join(PREV, 'spx_%06X.png' % spx))


banner(0x1D4314, ['Start!', 'Miss!', 'Too Much!', 'Time Up!', 'Success!', 'Failed...'], 'Make Change banner')
# the other minigames' banner sprites (始め!/成功!/失敗…); which game uses which file was not confirmed in-game
for spx in (0x1DE914, 0x1F2314, 0x1FC614, 0x205114):
    banner(spx, ['Start!', 'Success!', 'Failed...'], 'minigame banner SPX %06X' % spx)

# ---------------------------------------------------------------- Work screen R panel: character tabs (SPX 275614)
def tabs():
    spx = 0x275614
    pal = L.pal16('worktabs')  # in-game OBJ palette 0 on the Work screen
    names = ['Dejiko', 'Usada', 'Puchiko', 'Piyoko', 'Rik', 'Ky', 'Coo']
    prev = []
    for i, (w, h, off) in enumerate(L.spx_frames(spx)[:14]):
        o = L.obj_image(off, w, h, pal)
        im = o.copy()
        px = im.load()
        bg = px[1, 1]
        inner = max(x for x in range(w) if px[x, 1] != 0) - 1  # last interior column
        fg = 15 if bg != 12 else 13
        L.fill(im, (1, 1, inner, 12), bg)
        word = names[i // 2]
        for font, top in (('h5x10', 2), ('h4x8', 3)):
            pts, tw = L.text_pts(word, font)
            if tw + 1 <= inner:
                break
        x0 = 1 + (inner - tw) // 2
        pts = {(x0 + a, top + b) for a, b in pts}
        for (a, b) in pts:  # drop shadow below and below-right, like the original lettering
            for q in ((a, b + 1), (a + 1, b + 1)):
                if q not in pts and q[0] <= inner:
                    px[q] = 11
        for p in pts:
            px[p] = fg
        emit_obj(off, im, 'Work screen tab: ' + word + (' (active)' if i & 1 else ''), pal)
        prev.append((o, im))
    if PREV:
        sh = Image.new('RGB', (2 * 32 * 4 + 6, len(prev) * 17 * 4), (255, 0, 255))
        for i, (o, n) in enumerate(prev):
            sh.paste(L.zoom(o, 4), (0, i * 68)); sh.paste(L.zoom(n, 4), (32 * 4 + 6, i * 68))
        sh.save(os.path.join(PREV, 'tabs.png'))


tabs()


# ---------------------------------------------------------------- shop HUD date "3月17日(月)" -> "3/17(Mo)", 円 -> ¥
# Date font = MFM at 1607A8: 42 glyphs x 98 bytes (u16 code, 16x12 4bpp row-major, 8 bytes/row), codes:
# 20 space, 21-27 月火水木金土日 (weekdays, 月/日 also used as month/day suffix), 28 ( 29 ), 30+n = number n (1..31).
# Code 30 ("0") is never drawn, so it becomes "/". Drawn by fn 0806377C from a 7-entry template at 0E6984
# (16 bytes each: string[12], x u32); entries 0/2/5 get month/day/weekday codes at run time.
DATEFONT = 0x1607BC
OUT, FILL = 10, 15


def glyph_bytes(fill_rows, w=16, h=12, ox=0, oy=0):
    """fill pixel art (list of strings, '#' = fill) -> 4bpp row-major bytes with a 4-neighbour outline"""
    ink = {(x + ox, y + oy) for y, r in enumerate(fill_rows) for x, c in enumerate(r) if c == '#'}
    ring = {(x + dx, y + dy) for x, y in ink for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - ink
    px = [[0] * w for _ in range(h)]
    for x, y in ring:
        assert 0 <= x < w and 0 <= y < h, 'outline off glyph'
        px[y][x] = OUT
    for x, y in ink:
        px[y][x] = FILL
    out = bytearray()
    for r in px:
        for x in range(0, w, 2):
            out.append(r[x] | r[x + 1] << 4)
    return bytes(out), px


CAP = {
    'M': ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'],
    'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
    'W': ['#...#', '#...#', '#...#', '#.#.#', '#.#.#', '##.##', '#...#'],
    'F': ['####', '#...', '#...', '###.', '#...', '#...', '#...'],
    'S': ['.###', '#...', '#...', '.##.', '...#', '...#', '###.'],
}
LOW = {  # rows 2..6 of the 7-row cap box ('h' has an ascender)
    'o': ['.##.', '#..#', '#..#', '#..#', '.##.'],
    'u': ['#..#', '#..#', '#..#', '#..#', '.###'],
    'e': ['.##.', '#..#', '####', '#...', '.###'],
    'r': ['#.##', '##..', '#...', '#...', '#...'],
    'a': ['.##.', '...#', '.###', '#..#', '.###'],
    'h': ['#...', '#...', '###.', '#..#', '#..#', '#..#', '#..#'],
}


def two_letters(s):
    rows = [''] * 7
    for k, ch in enumerate(s):
        g = CAP.get(ch) or LOW[ch]
        g = [''] * (7 - len(g)) + g
        wdt = max(len(r) for r in g)
        for y in range(7):
            rows[y] += ('.' if k else '') + g[y].ljust(wdt, '.')
    return rows


def datefont():
    hexrows = []
    sheet = []
    for i, wd in enumerate(['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su']):  # codes 21..27 = 月火水木金土日
        data, px = glyph_bytes(two_letters(wd), ox=1, oy=3)
        hexrows.append((DATEFONT + (1 + i) * 98 + 2, data, 'weekday %s (code %02X)' % (wd, 0x21 + i)))
        sheet.append(px)
    slash = ['....##', '....##', '...##.', '...##.', '..##..', '..##..', '.##...', '.##...', '##....']
    data, px = glyph_bytes(slash, ox=1, oy=1)
    hexrows.append((DATEFONT + 10 * 98 + 2, data, '"/" (code 30, was unused "0")'))
    sheet.append(px)
    for off, data, note in hexrows:
        open(os.path.join(L.RAW, '%06X.hex' % off), 'w').write(data.hex() + '\n')
        assert len(data) == 96
        TSV.append(('%06X' % off, 'hex', '96', 'shop HUD date font: ' + note))
    # template: (code, x) per entry; entry 3 (was 日) repeats "(" so nothing extra is drawn
    tpl = [(0x30, 0), (0x30, 11), (0x30, 18), (0x28, 32), (0x28, 32), (0x30, 35), (0x29, 47)]
    t = bytearray(0x80)
    for k, (c, x) in enumerate(tpl):
        t[16 * k] = c
        t[16 * k + 12:16 * k + 16] = x.to_bytes(4, 'little')
    orig = L.ROM[0xE6984:0xE6984 + 0x80]
    assert orig[0] == 0x30 and orig[16] == 0x21 and orig[48] == 0x27
    open(os.path.join(L.RAW, '0E6984.hex'), 'w').write(bytes(t).hex() + '\n')
    TSV.append(('0E6984', 'hex', '128', 'shop HUD date layout template: month / day (weekday)'))
    # g8x10 HUD digit font (MFM 160548): glyph "$" = 円 after money -> yen sign
    yen = ['.#....#.', '..#..#..', '.######.', '...##...', '.######.', '...##...']
    data, ypx = glyph_bytes(yen, w=8, h=10, oy=3)
    assert L.ROM[0x160586:0x160588] == b'\x00\x24'
    open(os.path.join(L.RAW, '160588.hex'), 'w').write(data.hex() + '\n')
    TSV.append(('160588', 'hex', '40', 'HUD money font (g8x10) glyph 円 -> yen sign'))
    if PREV:
        cols = {0: (60, 60, 160), OUT: (40, 40, 40), FILL: (255, 255, 255)}
        im = Image.new('RGB', ((len(sheet) + 1) * 17, 13), (255, 0, 255))
        for k, px in enumerate(sheet + [ypx]):
            for y, r in enumerate(px):
                for x, c in enumerate(r):
                    im.putpixel((k * 17 + x, y), cols[c])
        im.resize((im.width * 4, im.height * 4), Image.NEAREST).save(os.path.join(PREV, 'datefont.png'))


datefont()


# ---------------------------------------------------------------- day-change title card "3月17日(月)" -> "3/17(Mo)"
# Big anti-aliased font g48 = MFM 15AAEC: 20 glyphs x 1154 bytes (u16 code + 48x48 4bpp row-major, 24 bytes/row).
# Codes: 20 space, 21-27 月火水木金土日, 28 ( 29 ), 30-39 digits. Index 14 = white fill, 1..13 = edge ramp
# (dark outline fading out), 0 = transparent. Card is drawn by sprintf(fmt at 0E6768, month, day, 0x21+weekday):
# "%d月%d日(%c)". New fmt "%d\x20%d(%c)" with glyph 20 (space, otherwise unused here) redrawn as "/".
G48 = 0x15AB20
CT, CB, XT = 7, 40, 19.5  # cap top, baseline, x-height top (skeleton coordinates)
G48_LET = {  # (width, [polylines]) skeleton strokes; x relative to the letter's left edge
    'M': (15, [[(0, CB), (0, CT), (7.5, 28), (15, CT), (15, CB)]]),
    'T': (15, [[(0, CT), (15, CT)], [(7.5, CT), (7.5, CB)]]),
    'W': (16, [[(0, CT), (3.5, CB), (8, 18), (12.5, CB), (16, CT)]]),
    'F': (12, [[(0, CB), (0, CT), (12, CT)], [(0, 23), (10, 23)]]),
    'S': (13, [[(13, 10.5), (10, CT), (4, CT), (0, 10.5), (0, 17.5), (3.5, 21.5), (9.5, 24.5), (13, 28.5),
                (13, 36.5), (9.5, CB), (3.5, CB), (0, 36.5)]]),
    'o': (12, [[(6 + 6 * math.cos(a / 16 * math.pi), 29.75 + 10.25 * math.sin(a / 16 * math.pi)) for a in range(33)]]),
    'u': (12, [[(0, XT), (0, 35.5), (3, CB), (8.5, CB), (12, 36)], [(12, XT), (12, CB)]]),
    'e': (12, [[(0.5, 29), (12, 29), (12, 24.5), (9, XT), (3, XT), (0, 24.5), (0, 35.5), (3, CB), (9, CB), (12, 37)]]),
    'h': (12, [[(0, CT), (0, CB)], [(0, 24.5), (4, XT), (9, XT), (12, 23.5), (12, CB)]]),
    'r': (10, [[(0, XT), (0, CB)], [(0, 26), (4, 20.5), (10, XT)]]),
    'a': (12, [[(1, 21.5), (4, XT), (9, XT), (12, 23), (12, CB)], [(12, 29), (4, 29), (0, 32.5), (0, 37), (3, CB),
                                                                   (9, CB), (12, 36.5)]]),
}


def g48_glyph(strokes, r=2.7):
    def segd(px, py, a, b):
        (x1, y1), (x2, y2) = a, b
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy
        t = 0 if L2 == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L2))
        return math.hypot(px - x1 - t * dx, py - y1 - t * dy)
    segs = [(p[i], p[i + 1]) for p in strokes for i in range(len(p) - 1)]
    px = [[0] * 48 for _ in range(48)]
    for y in range(48):
        for x in range(48):
            dd = min(segd(x + .5, y + .5, a, b) for a, b in segs) - r
            if dd <= 0:
                px[y][x] = 14
            elif dd <= 2.5:
                px[y][x] = max(1, min(13, round(1 + 5 * dd)))
    out = bytearray()
    for row in px:
        for x in range(0, 48, 2):
            out.append(row[x] | row[x + 1] << 4)
    return bytes(out), px


def g48_card():
    sheet = []
    jobs = [(0, '/', [[(12, 43), (36, 4)]])]
    for i, wd in enumerate(['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su']):
        (w1, s1), (w2, s2) = G48_LET[wd[0]], G48_LET[wd[1]]
        x0 = (48 - (w1 + 9 + w2)) / 2
        st = [[(x0 + x, y) for x, y in p] for p in s1] + [[(x0 + w1 + 9 + x, y) for x, y in p] for p in s2]
        jobs.append((1 + i, wd, st))
    for i, name, st in jobs:
        data, px = g48_glyph(st)
        off = G48 + i * 1154 + 2
        assert L.ROM[off - 1] == 0x20 + i
        open(os.path.join(L.RAW, '%06X.hex' % off), 'w').write(data.hex() + '\n')
        TSV.append(('%06X' % off, 'hex', '1152', 'day-change card font g48: %s (code %02X)' % (name, 0x20 + i)))
        sheet.append(px)
    fmt = L.ROM[0xE6768:0xE6774]
    assert fmt == b'%d!%d\'(%c)\x00\x00', fmt
    new = b'%d %d(%c)'.ljust(12, b'\x00')
    open(os.path.join(L.RAW, '0E6768.hex'), 'w').write(new.hex() + '\n')
    TSV.append(('0E6768', 'hex', '12', 'day-change card format "%d/%d(%c)" (0x20 = "/" glyph)'))
    if PREV:
        im = Image.new('RGB', (len(sheet) * 50, 48), (0, 160, 160))
        for k, px in enumerate(sheet):
            for y in range(48):
                for x in range(48):
                    c = px[y][x]
                    if c:
                        v = 255 if c == 14 else max(0, 40 + (c - 7) * 25) if c > 7 else max(0, 160 - c * 22)
                        im.putpixel((k * 50 + x, y), (v, v, v))
        im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(os.path.join(PREV, 'g48.png'))


g48_card()


# Multi Chat skip button (x4) = MBM 6A7254 (its MCM 6A726C): handled by the MBM pipeline, not here.

with open(os.path.join(L.RAW, 'raw.tsv'), 'w') as f:
    f.write('# offset\tntiles\tcols\tnote   (ntiles=map: cols=WxH, file OFF.map; ntiles=hex: file OFF.hex, cols=bytes)\n')
    for row in TSV:
        f.write('\t'.join(row) + '\n')
print('wrote', len(TSV), 'rows')
