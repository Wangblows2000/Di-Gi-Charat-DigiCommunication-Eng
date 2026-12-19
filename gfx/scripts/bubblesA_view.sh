cd /home/user/di-gi-charat-digicommunication-eng
python3 gfx/scripts/bubblesA_gen.py && python3 -W ignore tools/gfxtext.py gfx/specs/bubblesA.json --preview work/gfx/bubblesA.png >/dev/null
python3 -W ignore - <<'E'
from PIL import Image
import json
ids=[d['name'] for d in json.load(open('gfx/specs/bubblesA.json'))]
W=Image.new('RGB',(192*6,192*4),(255,0,255))
for i,n in enumerate(ids):
    im=Image.open(f'new-data/MBM/{n}.png').convert('RGBA').resize((192,192),0)
    W.paste(im,((i%6)*192,(i//6)*192),im)
W.save('work/gfx/newA.png')
E
python3 -W ignore tools/gfxcheck.py $(python3 -c "import json;print(' '.join(d['name'] for d in json.load(open('gfx/specs/bubblesA.json'))))") | tail -5
