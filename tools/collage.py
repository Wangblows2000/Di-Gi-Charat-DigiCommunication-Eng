"""Clean showcase collage: 4x5 grid of 2x nearest-neighbour shots, header, captions.
usage: collage.py OUT.png"""
import sys
from PIL import Image, ImageDraw, ImageFont
N = 'qa/showcase/native/'
SHOTS = [
    ('01_title_screen', 'Title screen'),
    ('02_main_menu', 'Main menu'),
    ('03_new_game_profile', 'New game profile'),
    ('04_name_entry', 'Name entry'),
    ('05_usada_party_song', 'Usada'),
    ('06_dejiko_jealous', 'Dejiko'),
    ('07_costume_choice_menu', 'Choice menu'),
    ('08_volleyball_joke', 'Story dialogue'),
    ('10_rik_lady_pyocola', 'Rik'),
    ('11_piyoko', 'Piyoko'),
    ('12_shop_menu', 'Shop'),
    ('13_equipment_shop', 'Equipment shop'),
    ('14_work_assignments', 'Work assignments'),
    ('15_weekly_results', 'Weekly results'),
    ('17_puchiko_stocking_master', 'Puchiko'),
    ('18_day_change_card', 'Day-change card'),
    ('19_minigame_select', 'Minigame select'),
    ('20_rules_card', 'Rules card'),
    ('21_make_change_hud', 'Make Change, Nyo!'),
    ('22_tidy_up_hud', 'Tidy Up'),
]
Z, COLS, GAP, PAD, CAP = 2, 4, 20, 40, 30
W, H = 240 * Z, 160 * Z
F = '/usr/share/fonts/opentype/inter/'
title_f = ImageFont.truetype(F + 'Inter-Bold.otf', 40)
sub_f = ImageFont.truetype(F + 'Inter-Regular.otf', 20)
cap_f = ImageFont.truetype(F + 'Inter-Medium.otf', 17)
rows = (len(SHOTS) + COLS - 1) // COLS
HEAD = 120
cw = PAD * 2 + COLS * W + (COLS - 1) * GAP
ch = HEAD + PAD + rows * (H + CAP) + (rows - 1) * GAP + PAD - 10
bg, fg, dim = (246, 244, 240), (34, 34, 38), (110, 110, 118)
im = Image.new('RGB', (cw, ch), bg)
d = ImageDraw.Draw(im)
d.text((PAD, 34), 'Di Gi Charat: DigiCommunication', font=title_f, fill=fg)
d.text((PAD, 84), 'English translation  \u00b7  Game Boy Advance  \u00b7  unedited mGBA screenshots, 2x nearest-neighbour', font=sub_f, fill=dim)
for k, (fn, cap) in enumerate(SHOTS):
    x = PAD + (k % COLS) * (W + GAP)
    y = HEAD + PAD + (k // COLS) * (H + CAP + GAP)
    shot = Image.open(N + fn + '.png').convert('RGB').resize((W, H), Image.NEAREST)
    d.rectangle((x - 1, y - 1, x + W, y + H), outline=(200, 198, 192))
    im.paste(shot, (x, y))
    d.text((x, y + H + 7), cap, font=cap_f, fill=fg)
im.save(sys.argv[1], optimize=True)
print(im.size)
