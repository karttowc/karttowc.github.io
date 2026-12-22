"""Logos for leagues inside a ladder step (Euroformula Open, Super Formula Lights) -> data/series_logos.json.
Originals from 찬우: data/logos_src/series/EFO.webp, SFL.webp, NXT.webp. Made for the dark game screen:
EFO keeps the EU flag + red EFO (white background removed, bottom text dropped),
SFL keeps the whole logo with the black 'SUPER FORMULA' turned white.
v2.0.2-d4 history-mode era logos (찬우, Wikipedia files): F1_O (1994~2017 F1 mark, 'Formula 1' text dropped), GP2_O·GP3_O ('SERIES' dropped),
FRECA_O (F.R. 2.0 Eurocup, 'EUROCUP' row dropped). Black ink -> white, colour kept, white -> clear."""
import json,base64,io,pathlib
from PIL import Image,ImageDraw,ImageFilter,ImageChops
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
# v2.0.7-d3 junior era logos (찬우's 8 originals)
def navy_white(im):
    """grey/dark/navy ink -> white, white -> clear, bright colour kept with its edge faded on white"""
    px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y];m=min(r,g,b);c=max(r,g,b)-m
            if c<=40 or (b>=max(r,g) and g<150 and m<110 and b<190):
                v=(r+g+b)/3;px[x,y]=(245,245,245,round(a*min(1,(255-v)/170)))
            else:
                k=max(1-m/255,.01);px[x,y]=tuple(round(max(0,min(255,(q-255*(1-k))/k))) for q in (r,g,b))+(round(a*k),)
    return im
def ld(f,box=None):
    im=Image.open(SRC/f).convert('RGBA');return im.crop(box) if box else im
def azzurra():
    im=ld('F4_azzurra.webp');W,H=im.size;Y=106   # below Y the outlined AZZURRA keeps its white filling
    src=im.copy();o=navy_white(im)
    word=flood(src.crop((0,95,W,H)),40);w=word.load();q=o.load()
    for y in range(Y,H):
        for x in range(W):q[x,y]=w[x,y-95]
    return o
def abarth():
    im=ld('F4_abarth.webp',(0,20,396,152));W,H=im.size;p=im.load()
    band=im.crop((0,97,W,H));o=navy_white(im.copy());b=band.load();q=o.load()
    for y in range(band.height):           # red band: only its own red, ABARTH stays white
        for x in range(W):
            r,g,bl,a=b[x,y];inside=136<x<258 and 5<y<27
            if inside:q[x,y+97]=(r,g,bl,255)
            elif x<11:q[x,y+97]=(0,0,0,0)
            else:q[x,y+97]=(176,8,34,max(0,min(255,round((245-g)*1.15))))
    return o
def ford():
    im=ld('F4UK_ford.webp',(0,0,285,219));p=im.load()   # square with the car, white inside the square stays
    side=flood(im.crop((0,0,70,219)));im.paste(side,(0,0));return im
def jf3():
    im=ld('SFL_jf3.webp',(18,22,322,178));p=im.load();src=im.copy();f=flood(src).load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=p[x,y];X,Y=x+18,y+22
            if X>201 and 68<Y<86:p[x,y]=(0,0,0,0);continue      # tiny JAPANESE FORMULA 3 row dropped
            if 70<=X<=(193 if 83<Y<89 or Y>95 else 199) and 70<=Y<=126:continue   # the white F on the red sun stays
            if X>199 and b>r+20:p[x,y]=(74,122,214,round(255*min(1,(255-r)/200)));continue   # blue a bit lighter for the dark screen
            p[x,y]=f[x,y] if X<=199 else (0,0,0,0)
    return im
def flood(im,t=60):
    """clear only the white joined to the edge, white inside the mark stays"""
    k=(255,0,255);f=im.convert('RGB')
    for x in range(0,im.width,6):
        for y in (0,im.height-1):
            if min(f.getpixel((x,y)))>225:ImageDraw.floodfill(f,(x,y),k,thresh=t)
    for y in range(0,im.height,6):
        for x in (0,im.width-1):
            if min(f.getpixel((x,y)))>225:ImageDraw.floodfill(f,(x,y),k,thresh=t)
    p=im.load();q=f.load()
    for y in range(im.height):
        for x in range(im.width):
            if q[x,y]==k:p[x,y]=(255,255,255,0)
    return im
def msa():
    """photo of a banner: letters are darker than the cloth -> white letters"""
    im=ld('F4UK_msa.webp',(25,88,815,362)).convert('L');bg=im.filter(ImageFilter.MaxFilter(3)).resize((79,27)).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(4)).resize(im.size,Image.BICUBIC)
    a=ImageChops.subtract(bg,im).point(lambda v:max(0,min(255,round((v-17)*22))));o=Image.new('RGBA',im.size,(245,245,245,0));o.putalpha(a);return o
def era_logos():
    return {'F4_O':azzurra(),'F4_O2':abarth(),'F4UK_O':ford(),'F4UK_O2':msa(),
      'F4DE_O':era('F4DE_masters.webp',(0,0,498,333)),'EFO_O':ld('EFO_f3open.webp',(0,0,768,172)),'SFL_O':jf3(),'NXT_O':era('NXT_lights.webp',(340,80,1060,428))}
d=json.load(open(OUT));d.update({k:png(v) for k,v in era_logos().items()});d['EFO']=png(efo());d['SFL']=png(sfl());d['NXT']=png(nxt())
d['F1_O']=png(era('F1_old.webp',(0,0,1920,715)));d['F2_O']=png(era('GP2.webp',(0,0,1920,1000)));d['F3_O']=png(era('GP3.webp',(0,0,1920,900)));d['FRECA_O']=png(era('FR20.webp',(0,0,500,112)))
json.dump(d,open(OUT,'w'));print('ok',{k:len(d[k])//1024 for k in ['EFO','SFL','NXT']})
