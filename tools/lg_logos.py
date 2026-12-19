"""Logos for leagues inside a ladder step (Euroformula Open, Super Formula Lights) -> data/series_logos.json.
Originals from 찬우: data/logos_src/series/EFO.webp, SFL.webp, NXT.webp. Made for the dark game screen:
EFO keeps the EU flag + red EFO (white background removed, bottom text dropped),
SFL keeps the whole logo with the black 'SUPER FORMULA' turned white.
v2.0.2-d4 history-mode era logos (찬우, Wikipedia files): F1_O (1994~2017 F1 mark, 'Formula 1' text dropped), GP2_O·GP3_O ('SERIES' dropped),
FRECA_O (F.R. 2.0 Eurocup, 'EUROCUP' row dropped). Black ink -> white, colour kept, white -> clear."""
import json,base64,io,pathlib
from PIL import Image
R=pathlib.Path(__file__).resolve().parent.parent;SRC=R/'data/logos_src/series';OUT=R/'data/series_logos.json'
def png(im,h=64):
    im=im.crop(im.getbbox());w=round(im.width*h/im.height);im=im.resize((w,h),Image.LANCZOS)
    b=io.BytesIO();im.save(b,'PNG',optimize=True);return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
def efo():
    im=Image.open(SRC/'EFO.webp').convert('RGBA');W,H=im.size;im=im.crop((0,0,W,int(H*.66)));px=im.load()
    for y in range(im.height):
        for x in range(W):
            r,g,b,a=px[x,y];m=min(r,g,b)
            if m>200 and max(r,g,b)-m<30:px[x,y]=(r,g,b,0)   # white background
            elif m>150 and max(r,g,b)-m<40:px[x,y]=(r,g,b,int(255*(255-m)/105))  # soft edge
    return im
def sfl():
    im=Image.open(SRC/'SFL.webp').convert('RGBA');px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if a and max(r,g,b)<90 and max(r,g,b)-min(r,g,b)<30:px[x,y]=(245,245,245,a)  # black text -> white
    return im
def nxt():
    # Indy NXT: only the 'INDY NXT' word (Firestone shield and 'SERIES' dropped), black -> white, red kept, white -> clear
    im=Image.open(SRC/'NXT.webp').convert('RGBA');im=im.crop((20,630,1260,845));px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if not a:continue
            if r-g>60:px[x,y]=(226,39,38,round(a*min(1,(255-g)/216)))   # red (edges fade on white)
            else:v=(r+g+b)/3;px[x,y]=(245,245,245,round(a*(255-v)/255))  # black -> white, white -> clear
    return im
def era(f,box):
    im=Image.open(SRC/f).convert('RGBA').crop(box);px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if not a:continue
            if max(r,g,b)-min(r,g,b)>60:continue   # colour (red/cyan/yellow) stays
            v=(r+g+b)/3;px[x,y]=(245,245,245,round(a*(255-v)/255))  # black -> white, white -> clear
    return im
d=json.load(open(OUT));d['EFO']=png(efo());d['SFL']=png(sfl());d['NXT']=png(nxt())
d['F1_O']=png(era('F1_old.webp',(0,0,1920,715)));d['F2_O']=png(era('GP2.webp',(0,0,1920,1000)));d['F3_O']=png(era('GP3.webp',(0,0,1920,900)));d['FRECA_O']=png(era('FR20.webp',(0,0,500,112)))
json.dump(d,open(OUT,'w'));print('ok',{k:len(d[k])//1024 for k in ['EFO','SFL','NXT']})
