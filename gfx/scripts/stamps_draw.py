"""Big outlined stamp lettering + chain counters (smooth heavy sans like the original heavy gothic,
thresholded to hard pixels). Run from repo root: python3 -W ignore gfx/scripts/stamps_draw.py"""
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
# id: (text, max_w, max_h, outline_px, role override (fg, outline, shade) or None)
BIG = {
    "63C02C": "FAI", "63C3C0": "LED", "63C718": "LO", "63CA8C": "SE", "63CDEC": "OUT", "63D09C": "!!",
    "63D440": "GRE", "63D80C": "AT!", "63DB70": "HIGH", "63DF20": "SCORE", "63E2E8": "WI", "63E6C8": "N!",
}
CHAIN = {"63EC0C": "Chain", "63EEBC": "2 Chain", "63F1E0": "3 Chain", "63F4FC": "4 Chain"}
ROLE = {'63EC0C': (6, 5, 10), '63EEBC': (2, 1, 5), '63F1E0': (2, 1, 5), '63F4FC': (2, 1, 5)}


def lum(p, k):
    r, g, b = p[k * 3:k * 3 + 3]
    return 0.3 * r + 0.59 * g + 0.11 * b


def roles(im):
    p = im.getpalette()
    c = Counter(im.getdata())
    cand = sorted(((v, k) for k, v in c.items() if k != 0), reverse=True)
    fg = [k for v, k in cand if lum(p, k) > 90][0]
    ol = [k for v, k in cand if lum(p, k) <= 90 and k != fg][0]
    mid = [k for v, k in cand if k not in (fg, ol) and 40 < lum(p, k) < lum(p, fg) * 0.9]
    return fg, ol, (mid[0] if mid else fg)


def ink(text, maxw, maxh, weight, stretch=1.0):
    S = 8
    f = ImageFont.truetype(FONT, 100 * S // 4)
    im = Image.new('L', (len(text) * 120 * S // 4 + 100, 200 * S // 4), 0)
    ImageDraw.Draw(im).text((20, 20), text, font=f, fill=255, stroke_width=weight * S // 4, stroke_fill=255)
    im = im.crop(im.getbbox())
    w, h = im.size
    # fill the box: width-limited words get stretched taller (condensed heavy look), up to `stretch`
    sw = min(maxw / w, maxh / h)
    nw = max(1, round(w * sw))
    nh = max(1, round(min(maxh, h * sw * stretch)))
    im = im.resize((nw, nh), Image.LANCZOS).point(lambda v: 255 if v >= 128 else 0)
    return {(x, y) for y in range(nh) for x in range(nw) if im.getpixel((x, y))}, nw, nh


def dil(pix, r):
    out = set()
    for (x, y) in pix:
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r + 1:
                    out.add((x + dx, y + dy))
    return out


def draw(i, text, maxw, maxh, o, weight, stretch=1.0, shade_rows=1, dy=0):
    im = Image.open(f'orig-data/MBM/{i}.png')
    fg, ol, shade = ROLE.get(i) or roles(im)
    body, w, h = ink(text, maxw, maxh, weight, stretch)
    outl = dil(body, o)
    W, H = im.size
    ox, oy = (W - w) // 2, (H - h) // 2 + dy
    px = im.load()
    for y in range(H):
        for x in range(W):
            px[x, y] = 0

    def put(pts, v):
        for x, y in pts:
            X, Y = x + ox, y + oy
            if 0 <= X < W and 0 <= Y < H:
                px[X, Y] = v
    put(outl, ol)
    put(body, fg)
    if shade != fg:
        put([(x, y) for x, y in body if all((x, y + k) not in body for k in range(1, shade_rows + 1))], shade)
    im.save(f'new-data/MBM/{i}.png')
    return w, h


if __name__ == '__main__':
    for i, t in BIG.items():
        if len(t) <= 2:
            r = draw(i, t, 50, 52, 2, 2, stretch=1.6)
        elif t in ("HIGH", "SCORE"):
            r = draw(i, t, 56, 50, 2, 2, stretch=2.2)
        else:
            r = draw(i, t, 54, 52, 2, 2, stretch=2.2)
        print(i, t, r)
    for i, t in CHAIN.items():
        r = draw(i, t, 56, 24, 1, 1, stretch=1.7)
        print(i, t, r)
