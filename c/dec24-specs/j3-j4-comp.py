import cv2,numpy as np,json,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
FD='/home/claude/daily-blocks/assets/fonts/'; MUS='/home/claude/daily-blocks/assets/audio/classical/'
def font(px,w=800):
    f=ImageFont.truetype(FD+'Nunito-Variable.ttf',px); f.set_variation_by_axes([w]); return f
def text(lines,px,W,align='left',sub=None):
    f=font(px);f2=font(int(px*.66),600); im=Image.new('RGBA',(W,800),(0,0,0,0));d=ImageDraw.Draw(im);y=10
    for l,small in lines:
        ff=f2 if small else f; w=d.textlength(l,font=ff); assert w<=W-16,(l,w,W)
        x=8 if align=='left' else (W-w)/2
        sh=Image.new('RGBA',im.size,(0,0,0,0))
        ImageDraw.Draw(sh).text((x,y+2),l,font=ff,fill=(0,0,0,150)); im=Image.alpha_composite(im,sh); d=ImageDraw.Draw(im)
        d.text((x,y),l,font=ff,fill=(255,255,255,255 if not small else 225)); y+=int(ff.size*1.28)
    return np.array(im.crop((0,0,W,y+12)))
def over(dst,rgba,x,y,a=1.0):
    h,w=rgba.shape[:2]; al=(rgba[:,:,3:4].astype(np.float32)/255*a); r=dst[y:y+h,x:x+w]
    r[:]=(r*(1-al)+rgba[:,:,2::-1]*al+.5).astype(np.uint8)
def fade(t,a,b,f=.35): return max(0,min(1,(t-a)/f,(b-t)/f))
def run(cfg,out,only=None):
    W,H=cfg['size']; gx,gy,gw,gh=cfg['game']; crop=cfg.get('crop',0) # units cut from top
    logo=Image.open('logo.png'); lw=cfg['logo_w']; logo=np.array(logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS))
    T=[(a,b,text(l,cfg['px'],cfg['tw'],cfg['align'])) for a,b,l in cfg['text']]
    secs=cfg['secs']; evs={}
    for s in secs:
        p=f"ev_{s['src']}.json"; evs[s['src']]=[e for e in json.load(open(p))['ev'] if e[0]=='tap'] if os.path.exists(p) and s.get('dots') else []
    N=int(round(cfg['dur']*30)); 
    mask=None
    if cfg.get('round'):
        m=Image.new('L',(gw*2,gh*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,gw*2-1,gh*2-1+cfg.get('rext',0)),cfg['round']*2,fill=255); mask=np.array(m.resize((gw,gh),Image.LANCZOS)).astype(np.float32)[:,:,None]/255
    def frame(s,n):
        k=min(s.get('off',0)+max(0,n-s['f0']),s['len']-1)
        im=cv2.imread(f"/tmp/f_{s['src']}/{k:05d}.jpg"); u=im.shape[1]/720
        for _,f,x,y in evs[s['src']]:
            d=k-f
            if -7<=d<12:
                a=(d+7)/7 if d<0 else 1-d/12; ov=im.copy(); r=int((30 if d<0 else 30+d*2.2)*u); c=(int(x*u),int(y*u))
                cv2.circle(ov,c,r,(255,255,255),-1,cv2.LINE_AA); cv2.addWeighted(ov,.38*a,im,1-.38*a,0,im); cv2.circle(im,c,r,(255,255,255),max(1,int(2*u)),cv2.LINE_AA) if d>=0 else None
        return im[int(crop*u):]
    def paint(im):
        s=cv2.resize(im,(W//8,H//8),interpolation=cv2.INTER_AREA) if W<H else cv2.resize(im[im.shape[0]//4:im.shape[0]*5//8],(W//8,H//8),interpolation=cv2.INTER_AREA)
        s=cv2.GaussianBlur(s,(0,0),14); bg=cv2.resize(s,(W,H),interpolation=cv2.INTER_CUBIC); bg=cv2.convertScaleAbs(bg,alpha=.42)
        g=cv2.resize(im,(gw,gh),interpolation=cv2.INTER_AREA if gw<im.shape[1] else cv2.INTER_CUBIC)
        if mask is not None:
            r=bg[gy:gy+gh,gx:gx+gw]; r[:]=(r*(1-mask)+g*mask+.5).astype(np.uint8)
        else: bg[gy:gy+gh,gx:gx+gw]=g
        return bg
    ff=None
    if only is None:
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',cfg['audio'],'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(cfg['dur']),out],stdin=subprocess.PIPE)
    for n in (range(N) if only is None else only):
        i=max(j for j,s in enumerate(secs) if s['f0']<=n); s=secs[i]; f=paint(frame(s,n))
        if i and n-s['f0']<5: # short dissolve
            p=secs[i-1]; f=cv2.addWeighted(f,(n-s['f0']+1)/6,paint(frame(p,n)),1-(n-s['f0']+1)/6,0)
        t=n/30; over(f,logo,*cfg['logo_xy'])
        for a,b,im in T:
            al=fade(t,a,b)
            if al>0: over(f,im,cfg['tx'],cfg['ty'] if W<H else cfg['ty']-im.shape[0]//2,al)
        end=cfg['dur']-t
        if end<.5: f=cv2.convertScaleAbs(f,alpha=max(0,end/.5))
        if ff: ff.stdin.write(f.tobytes())
        else: cv2.imwrite(f"{out}_{n:05d}.png",f)
    if ff: ff.stdin.close(); ff.wait()
def mix(voice,out,dur,music,vol):
    ins=''.join(f' -ss {ss} -t {tt} -i {MUS}{m}' for m,ss,tt in music)
    if len(music)>1: fc=f'[1:a]aresample=48000,loudnorm=I=-20:LRA=6[a];[2:a]aresample=48000,loudnorm=I=-20:LRA=6[b];[a][b]acrossfade=d=4[m]'
    else: fc='[1:a]aresample=48000,loudnorm=I=-20:LRA=6[m]'
    fc+=f';[0:a]aresample=48000,apad,asplit[v][k];[m]aresample=48000,volume={vol}dB,afade=t=in:d=1.2,afade=t=out:st={dur-2.5}:d=2.5[mm];[mm][k]sidechaincompress=threshold=0.05:ratio=2.5:attack=80:release=700[d];[v][d]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84,aformat=channel_layouts=stereo[o]'
    subprocess.run(f'ffmpeg -v error -y -i {voice}{ins} -filter_complex "{fc}" -map "[o]" -t {dur} -ar 48000 {out}',shell=True,check=True)
