"""69A5F4 scrolling red banner (1152x32): the message repeats with a 912-px period and the last 240 px repeat
the first 240 so the scroll wraps seamlessly. English set in a heavy sans, anti-aliased with the palette's
red->black ramp (1 = #ff0000 background ... 15 = black). Run from repo root."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
NAME = '69A5F4'
PERIOD = 912
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
SIZE = 25
SENTS = ['Players are entering.', 'When everyone has joined, press START.']
BASE = 23  # baseline row (original kana sit on rows ~5..25)


def render(text, font):
    w = int(font.getlength(text)) + 4
    m = Image.new('L', (w, 32), 0)
    ImageDraw.Draw(m).text((1, BASE), text, font=font, fill=255, anchor='ls')
    return m


def main():
    src = Image.open(os.path.join(ROOT, 'orig-data', 'MBM', NAME + '.png'))
    font = ImageFont.truetype(FONT, SIZE)
    masks = [render(s, font) for s in SENTS]
    widths = [int(font.getlength(s)) for s in SENTS]
    spare = PERIOD - sum(widths)
    assert spare > 40, spare
    gap = spare // 2
    strip = Image.new('L', (PERIOD, 32), 0)
    x = gap // 2
    for m, w in zip(masks, widths):
        strip.paste(m, (x - 1, 0))
        x += w + gap
    im = Image.new('P', src.size, 1)
    im.putpalette(src.getpalette())
    px, sp = im.load(), strip.load()
    for X in range(im.width):
        for y in range(32):
            v = sp[X % PERIOD, y]
            # coverage -> ramp index 1 (red) .. 15 (black); snap the ends for crisp edges
            k = 1 if v < 40 else 15 if v > 200 else 1 + round((v - 40) / 160 * 14)
            px[X, y] = k
    im.save(os.path.join(ROOT, 'new-data', 'MBM', NAME + '.png'), transparency=0)
    print('wrote', NAME, 'widths', widths, 'gap', gap)


if __name__ == '__main__':
    main()
