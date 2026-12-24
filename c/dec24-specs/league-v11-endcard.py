import random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
W,H=1080,1350
ref=np.array(Image.open('ref.png').convert('RGB')).astype(float)
col=np.median(ref[:,list(range(10,60))+list(range(1020,1070))],axis=1)
ys=np.linspace(0,1,len(col)); p=[np.polyfit(ys,col[:,c],6) for c in range(3)]
g=np.stack([np.polyval(q,np.linspace(0,1,H)) for q in p],1)
rng=np.random.default_rng(4)
bg=np.clip(np.repeat(g[:,None,:],W,1)+rng.uniform(-.6,.6,(H,W,1)),0,255).round().astype('uint8')
im=Image.fromarray(bg).convert('RGBA'); d=ImageDraw.Draw(im,'RGBA'); random.seed(9)
for _ in range(70):
    x,y=random.uniform(0,W),random.uniform(0,H*.62); r=random.uniform(.7,1.8); d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255,random.randint(90,210)))
s=370; ic=Image.open('icon_1024.png').convert('RGB').resize((s,s),Image.LANCZOS)
m=Image.new('L',(s*4,s*4),0); ImageDraw.Draw(m).rounded_rectangle([0,0,s*4-1,s*4-1],radius=int(s*4*.225),fill=255); m=m.resize((s,s),Image.LANCZOS)
x,y=(W-s)//2,170
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.paste((0,0,10,150),(x,y+14),m); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22))); im.paste(ic,(x,y),m)
w=Image.open('wordmark.png').convert('RGBA'); w=w.crop(w.getbbox()); tw=720; w=w.resize((tw,round(w.height*tw/w.width)),Image.LANCZOS)
im.alpha_composite(w,((W-tw)//2,600)); b=600+w.height
D='/usr/share/fonts/opentype/inter'
def t(s,y,sz,wt,c):
    ImageDraw.Draw(im).text((W/2,y),s,font=ImageFont.truetype(f'{D}/Inter-Bold.otf' if wt==700 else f'{D}/Inter-SemiBold.otf',sz),fill=c,anchor='mm')
t('No ads. Only blocks.',b+95,58,700,(255,255,255)); t('Free on iPhone + Web',b+180,44,600,(200,190,245))
im.convert('RGB').save('card.png')
