import sys,subprocess,numpy as np,cv2,os
from PIL import Image,ImageDraw,ImageFont
V,R='src/video1-league-meme-v4.mp4','src/video1-league-meme-real.mp4'
W,H,F,GW=1080,1350,30,810
T_ME,T_OUT,T_BLK,T_TXT,T_LOGO,END=5.0,7.5,9.62,10.28,13.91,19.85
def rd(f,a,b):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f"trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24",'-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,1920,W,3)
def join(top,ya,bot,yb,bl):
    o=np.zeros((ya+1920-yb,W,3),np.float32); o[:ya]=top[:ya]; w=np.linspace(0,1,bl)[:,None,None]
    o[ya-bl:ya]=top[ya-bl:ya]*(1-w)+bot[yb-bl:yb].astype(np.float32)*w; o[ya:]=bot[yb:]; return o
def plates(name,ta,tb,ba,bb,ya,yb,bl):
    p=f'f/{name}_full.raw'
    if not os.path.exists(p):
        top=rd(V,ta,tb)[:,:460].copy(); n=bb-ba
        with open(p+'.t','wb') as o:
            for a0 in range(ba,bb,20):
                for q,x in enumerate(rd(R,a0,min(a0+20,bb))):
                    i=a0-ba+q; tf=np.zeros((1920,W,3),np.uint8); tf[:460]=top[min(i,len(top)-1) if name=='her' else int(i*(len(top)-1)/(n-1))]
                    o.write(cv2.resize(join(tf,ya,x,yb,bl)[:1800],(GW,H),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8).tobytes())
        os.rename(p+'.t',p)
    return np.memmap(p,np.uint8,'r').reshape(-1,H,GW,3)
her=plates('her',90,204,84,204,338,458,42); my=plates('my',231,331,216,262,440,505,24); print(her.shape,my.shape)
ss=lambda x:(lambda u:u*u*(3-2*u))(min(1,max(0,x)))
def txt(lines,size,x,y,lead=1.0,shadow=True):
    f=ImageFont.truetype('f/g600i.ttf',size); L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
    for k,s in enumerate(lines): d.text((x,y+k*size*lead),s,font=f,fill=255,anchor='mm')
    a=np.asarray(L).astype(np.float32)/255; s=np.zeros_like(a)
    if shadow: s=np.clip(cv2.GaussianBlur(a,(0,0),3)*1.3+cv2.GaussianBlur(a,(0,0),16)*1.1,0,.85); s=np.roll(s,3,0)
    return a[...,None],s[...,None]
def put(f,t,k):
    return f if k<=0 else (f*(1-t[1]*k))*(1-t[0]*k)+np.float32([250,247,238])*t[0]*k
def rec(label):
    f=ImageFont.truetype('f/vt.ttf',244); y=92; out=[]
    for what in ('dot','text'):
        L=Image.new('L',(W*2,400),0); d=ImageDraw.Draw(L)
        if what=='dot': d.ellipse([40,2*y-50,140,2*y+50],fill=255)
        else: d.text((166,2*y-6),label,font=f,fill=255,anchor='lm',stroke_width=4)
        a=np.zeros((H,W),np.float32); a[:200]=np.asarray(L.resize((W,200),Image.LANCZOS)).astype(np.float32)/255
        sh=np.clip(cv2.GaussianBlur(a,(0,0),4)*1.5+cv2.GaussianBlur(a,(0,0),16)*1.2,0,.9); out.append((a[...,None],sh[...,None]))
    return out
def putrec(f,r,t):
    on=(t%1.0)<.62; f=f.copy()
    for (a,sh),k in ((r[0],1. if on else 0.),(r[1],1. if on else .35)):
        if k: f=(f*(1-sh*k))*(1-a*k)+np.float32([255,38,38])*a*k
    return f
herT,myT=rec('HER RUN'),rec('MY RUN')
tag=txt(['no ads. only blocks.','free.'],130,W/2,1118,.95); s1=txt(['how I knew she was','out of my league'],130,W/2,1118,.95)
s2=txt(['same puzzle.'],168,W/2,1185); wip=txt(["I'm a work","in progress"],206,W/2,570,.98,False)
rng=np.random.default_rng(1); grain=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.9)[...,None] for _ in range(8)]
card=np.asarray(Image.open('card.png').convert('RGB')).astype(np.float32)
gr=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; B,TOP=.85,58; grad=1-.72*np.clip((gr-.765)/.06,0,1)
m=np.zeros((H,GW),np.float32); m[8:H-8,8:GW-8]=1; m=cv2.GaussianBlur(m,(0,0),3); m*=np.clip(np.arange(H)/34,0,1)[:,None]; MASK=m.astype(np.float32)
def stage(g,z,amb):
    b=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(54,68),interpolation=cv2.INTER_AREA),(0,0),5),(W,H),interpolation=cv2.INTER_CUBIC)*amb
    k=B*z; M=np.float32([[k,0,W/2-k*GW/2],[0,k,TOP+(B-k)*H*.42]])
    g=cv2.GaussianBlur(g,(0,0),.45); f=cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine(MASK,M,(W,H))[...,None]
    return f*m+b*(1-m)
def frame(i):
    t=i/F
    if t<T_ME:
        f=stage(np.array(her[min(int(i*.8+1e-6),len(her)-1)]).astype(np.float32),1+.02*t/T_ME,.16)*grad
        f=put(f,tag,1 if t<1.5 else 0); f=put(f,s1,ss((t-1.55)/.15)); return putrec(f,herT,t)+grain[i//2%8]*3
    if t<T_BLK:
        j=max(0,i-round(T_OUT*F)+len(my)); f=np.array(my[min(j,len(my)-1)]).astype(np.float32)
        g=(f@np.float32([.3,.5,.2]))[...,None]; g=(np.clip((g/255)**1.08*235,0,255)*np.float32([1.0,.995,.97])).astype(np.float32)
        f=stage(g,1+.04*ss((t-T_ME)/(T_BLK-T_ME+1)),.12)*grad
        f=putrec(f,myT,t-T_ME); return put(f,s2,ss((t-T_ME-.5)/.2))+grain[i//2%8]*8
    if t<T_LOGO+.7:
        f=put(np.zeros((H,W,3),np.float32)+7+grain[i//2%8]*3,wip,ss((t-T_TXT)/.12)*(1-ss((t-T_LOGO+.35)/.35)))
        k=ss((t-T_LOGO)/.7); return f*(1-k)+card*k
    return card
O='DB_A01v11_league-meme_4x5.mp4'; S='/home/claude/daily-blocks/assets/audio/classical/satie_gymnopedie_1.ogg'
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-ss','3.145','-t',str(END),'-i',S,'-filter_complex','[1:a]aresample=48000,volume=1.85,afade=t=in:d=0.04,afade=t=out:st=16.95:d=2.9:curve=qsin[a];[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]','-map','[v]','-map','[a]','-c:v','libx264','-preset','fast','-crf','18','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',O],stdin=subprocess.PIPE)
for i in range(int(END*F)): p.stdin.write(np.clip(frame(i)+.5,0,255).astype(np.uint8).tobytes())
p.stdin.close(); print('ffmpeg',p.wait())
