"""Mode-select backgrounds (v2.0.0-d14): data/mode_src/normal.webp, history.webp (찬우 made them with an image AI) -> skin mode_bg {n, h}.
History is mirrored (찬우: the car faces the other way so the two squares look at each other). 480px JPEG.
Usage: python3 tools/mode_bg.py"""
import json,base64,io,pathlib
from PIL import Image,ImageOps
R=pathlib.Path(__file__).resolve().parent.parent
def enc(f,flip=False):
    im=Image.open(R/'data/mode_src'/f).convert('RGB');im=ImageOps.fit(im,(480,480),Image.LANCZOS)
    if flip:im=ImageOps.mirror(im)
    b=io.BytesIO();im.save(b,'JPEG',quality=80,optimize=True,progressive=True);return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
p=R/'data/skin_f1_2026.json';d=json.loads(p.read_text(encoding='utf-8'));d['mode_bg']={'n':enc('normal.webp'),'h':enc('history.webp',True)}
p.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8');print('ok',{k:len(v)//1024 for k,v in d['mode_bg'].items()},'KB')
