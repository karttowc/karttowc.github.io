"""Home-screen app icons from the title logo (v1.10.10-d6): '카트부터 / 월챔까지' pixel text on navy with a gold glow.
Usage: python3 tools/app_icon.py   (writes apple-touch-icon.png 180, icon-192.png, icon-512.png, icon-maskable-512.png)
The title logo is TITLE_IMG in src/template.html. Maskable: Android crops to a circle (safe zone = 80% circle), so the text is smaller.
Tab icons (favicon*) and og.png stay on tools/brand.py.
"""
import base64,io,pathlib,re
from PIL import Image,ImageDraw,ImageFilter
R=pathlib.Path(__file__).resolve().parent.parent
m=re.search(r"const TITLE_IMG='data:image/png;base64,([^']+)'",(R/'src/template.html').read_text())
T=Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert('RGBA');T=T.crop(T.getbbox())
N=1024
def icon(sc):
    im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im)
    for y in range(N):
        t=y/(N-1);d.line([(0,y),(N,y)],fill=(int(30-22*t),int(28-19*t),int(66-46*t),255))
    g=Image.new('RGBA',(N,N),(0,0,0,0));r=380;ImageDraw.Draw(g).ellipse([N//2-r,N//2-r,N//2+r,N//2+r],fill=(242,193,78,150))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(r*0.45)))
    t=T.resize((T.width*sc,T.height*sc),Image.NEAREST);x=(N-t.width)//2;y=(N-t.height)//2
    sh=Image.new('RGBA',t.size,(0,0,0,255));sh.putalpha(t.getchannel('A').point(lambda v:160 if v else 0))
    s=Image.new('RGBA',(N,N),(0,0,0,0));s.alpha_composite(sh,(x,y+24));im.alpha_composite(s.filter(ImageFilter.GaussianBlur(18)))
    im.alpha_composite(t,(x,y));return im.convert('RGB')
big=icon(11);mask=icon(9)
big.resize((180,180),Image.LANCZOS).save(R/'apple-touch-icon.png',optimize=True)  # iOS rounds corners itself: full-bleed
big.resize((192,192),Image.LANCZOS).save(R/'icon-192.png',optimize=True)
big.resize((512,512),Image.LANCZOS).save(R/'icon-512.png',optimize=True)
mask.resize((512,512),Image.LANCZOS).save(R/'icon-maskable-512.png',optimize=True)
print('ok')
