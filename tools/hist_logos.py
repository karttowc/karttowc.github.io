"""History-mode old team logos (v2.0.0-d11): marks only, 128px transparent, into the skin's reb_logos (history.json names[...][6] picks them).
Originals: data/logos_src/hist/*.png (찬우 got them from the Wikipedia file pages), data/logos_src/force_india.png, sauber.png.
Dark marks (AlphaTauri navy, RB grey, Virgin black) go white like the 2026 RB/Mercedes marks; their white cut-outs go clear.
Not made (word marks only or too small): caterham, racing_point, lotus_f1.
Usage: python3 tools/hist_logos.py [--preview out.png]"""
import json,base64,io,pathlib,sys
from PIL import Image
R=pathlib.Path(__file__).resolve().parent.parent;SRC=R/'data/logos_src'
def fit(im,pad=0):
    im=im.crop(im.split()[3].getbbox());w,h=im.size;s=(128-2*pad)/max(w,h);im=im.resize((max(1,round(w*s)),max(1,round(h*s))),Image.LANCZOS)
    c=Image.new('RGBA',(128,128),(0,0,0,0));c.paste(im,((128-im.size[0])//2,(128-im.size[1])//2),im);return c
def b64(im):
    b=io.BytesIO();im.save(b,'PNG',optimize=True);return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
def load(f,box=None):
    im=Image.open(SRC/f).convert('RGBA');return im.crop(box) if box else im
def whiten(im,keep_red=False):
    """dark/grey ink -> white, light ink (white cut-outs) -> clear; red stays red when keep_red"""
    o=Image.new('RGBA',im.size);p=im.load();q=o.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r,g,b,a=p[x,y]
            if not a:continue
            if keep_red and r>150 and g<110 and b<110:q[x,y]=(r,g,b,a);continue
            lum=(r*3+g*6+b)/10
            q[x,y]=(255,255,255,round(a*max(0,min(1,(235-lum)/80))))
    return o
def lighten(im,k=.45):
    """push a dark ink toward white so it reads on the dark tile"""
    p=im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r,g,b,a=p[x,y]
            if a:p[x,y]=(round(r+(255-r)*k),round(g+(255-g)*k),round(b+(255-b)*k),a)
    return im
L={}
L['alphatauri']=fit(whiten(load('hist/alphatauri.png',(0,140,960,700))))
L['rb']=fit(whiten(load('hist/rb.png',(400,0,850,380))))
L['toro_rosso']=fit(load('hist/toro_rosso.png',(340,0,660,112)))
L['virgin']=fit(whiten(load('hist/virgin.png',(0,0,286,122)),keep_red=True))
L['marussia']=fit(load('hist/marussia.png',(160,58,262,168)))
L['manor']=fit(load('hist/manor.png',(200,0,420,80)))
L['team_lotus']=fit(load('hist/team_lotus.png'))
L['hrt']=fit(lighten(load('hist/hrt.png',(0,150,1920,900))))
L['force_india']=fit(load('force_india.png',(0,0,560,546)))
L['sauber']=fit(load('sauber.png',(43,63,455,474)),pad=8)
if '--preview' in sys.argv:
    W=Image.new('RGBA',(140*len(L),140),(43,46,54,255))
    for i,im in enumerate(L.values()):W.alpha_composite(im,(i*140+6,6))
    W.save(sys.argv[sys.argv.index('--preview')+1]);print(list(L))
else:
    p=R/'data/skin_f1_2026.json';d=json.loads(p.read_text(encoding='utf-8'));d['reb_logos'].update({k:b64(v) for k,v in L.items()})
    p.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8');print('ok',list(L))
