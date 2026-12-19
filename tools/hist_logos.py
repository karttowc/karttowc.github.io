"""History-mode old team logos (v2.0.0-d11): marks only, 128px transparent, into the skin's reb_logos (history.json names[...][6] picks them).
Originals: data/logos_src/hist/*.png (찬우 got them from the Wikipedia file pages), data/logos_src/force_india.png, sauber.png.
Dark marks (AlphaTauri navy, RB grey, Virgin black) go white like the 2026 RB/Mercedes marks; their white cut-outs go clear.
d12 (찬우's second batch): lotus badge (Lotus Renault GP·Lotus, has a faint cleanpng watermark), Racing Point roundel, Alfa Romeo badge, Kick Sauber, Caterham square tile (word mark on the flag, kept whole), bigger Team Lotus badge, bigger Virgin VR (360px).
Not used: hist/racing_point.png (BWT sponsor mark), lotus_f1.png (190px), caterham.png (word mark only).
Usage: python3 tools/hist_logos.py [--preview out.png]"""
import json,base64,io,pathlib,sys
from PIL import Image,ImageDraw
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
def disc(im):
    """round badge on a baked checkerboard page: keep only the disc (bbox of the non-grey pixels)"""
    p=im.load();W,H=im.size
    pts=[(x,y) for y in range(0,H,2) for x in range(0,W,2) if (lambda c:not(min(c[:3])>185 and max(c[:3])-min(c[:3])<18))(p[x,y])]
    x0=min(a for a,b in pts);x1=max(a for a,b in pts);y0=min(b for a,b in pts);y1=max(b for a,b in pts)
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).ellipse((x0,y0,x1,y1),fill=255);im.putalpha(m);return im
def rounded(im,r=18):
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,im.size[0]-1,im.size[1]-1),r,fill=255);im.putalpha(m);return im
L={}
def add(k,f):
    """skip a logo whose original isn't in this checkout (*.png originals are gitignored); the skin keeps the old one"""
    try:L[k]=f()
    except FileNotFoundError:print('skip',k)
add('alphatauri',lambda:fit(whiten(load('hist/alphatauri.png',(0,140,960,700)))))
add('rb',lambda:fit(whiten(load('hist/rb.png',(400,0,850,380)))))
add('toro_rosso',lambda:fit(load('hist/toro_rosso.png',(340,0,660,112))))
def _virgin():
    v=load('hist/virgin.png');ImageDraw.Draw(v).rectangle((0,296,188,322),fill=(0,0,0,0))# drop the 'VIRGIN RACING' words under the V
    return fit(whiten(v,keep_red=True))
add('virgin',_virgin)
add('marussia',lambda:fit(load('hist/marussia.png',(160,58,262,168))))
add('manor',lambda:fit(load('hist/manor.png',(200,0,420,80))))
add('team_lotus',lambda:fit(load('hist/team_lotus.png')))
add('hrt',lambda:fit(lighten(load('hist/hrt.png',(0,150,1920,900)))))
add('force_india',lambda:fit(load('force_india.png',(0,0,560,546))))
add('lotus',lambda:fit(disc(load('hist/lotus_badge.png'))))
add('racing_point',lambda:fit(load('hist/racing_point_roundel.png')))
add('alfa_romeo',lambda:fit(load('hist/alfa_romeo.png')))
add('kick_sauber',lambda:fit(load('hist/kick_sauber.png')))
add('caterham',lambda:fit(rounded(load('hist/caterham_sq.png').resize((128,128),Image.LANCZOS))))
# v2.0.2-d4 (찬우): McLaren word mark (before the 2021 papaya speedmark), Williams chevron W (2014~2025), WILLIAMS word mark (stand-in for 2007~2013)
add('mclaren_old',lambda:fit(whiten(load('hist/mclaren_word.webp'))))
add('williams_w',lambda:fit(load('hist/williams_w.webp')))
add('williams_old',lambda:fit(whiten(load('hist/williams_word.jpg').convert('RGBA')),pad=4))
add('sauber',lambda:fit(load('sauber.png',(43,63,455,474)),pad=8))
if '--preview' in sys.argv:
    W=Image.new('RGBA',(140*len(L),140),(43,46,54,255))
    for i,im in enumerate(L.values()):W.alpha_composite(im,(i*140+6,6))
    W.save(sys.argv[sys.argv.index('--preview')+1]);print(list(L))
else:
    p=R/'data/skin_f1_2026.json';d=json.loads(p.read_text(encoding='utf-8'));d['reb_logos'].update({k:b64(v) for k,v in L.items()})
    p.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8');print('ok',list(L))
