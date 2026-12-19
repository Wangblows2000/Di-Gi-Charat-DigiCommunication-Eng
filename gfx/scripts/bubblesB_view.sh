cd /home/user/di-gi-charat-digicommunication-eng
python3 gfx/scripts/bubblesB_gen.py && python3 -W ignore tools/gfxtext.py gfx/specs/bubblesB.json --preview work/gfx/bubblesB.png >/dev/null
python3 -W ignore -c "
from PIL import Image
import json
ids=[d['name'] for d in json.load(open('gfx/specs/bubblesB.json'))]
W=Image.new('RGB',(192*8,192*4),(255,0,255))
for i,n in enumerate(ids):
    im=Image.open('new-data/MBM/%s.png'%n).convert('RGBA').resize((192,192),0)
    W.paste(im,((i%8)*192,(i//8)*192),im)
W.save('work/gfx/newB.png')
"
python3 -W ignore tools/gfxcheck.py $(python3 -c "import json;print(' '.join(d['name'] for d in json.load(open('gfx/specs/bubblesB.json'))))") | tail -3
