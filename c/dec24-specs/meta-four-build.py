import cv2,numpy as np,subprocess,sys
from concurrent.futures import ProcessPoolExecutor
cap=cv2.imread('cap_he.png',-1); wm=cv2.imread('wordmark.png',-1)
ys,xs=np.where(wm[...,3]>8); wm=wm[ys.min():ys.max()+1,xs.min():xs.max()+1]
def over(dst,src,x,y):
    h,w=src.shape[:2]; a=src[...,3:].astype(np.uint16); r=dst[y:y+h,x:x+w]
    r[:]=((src[...,:3].astype(np.uint16)*a+r.astype(np.uint16)*(255-a)+127)//255).astype(np.uint8)
def rs(i,w,h): return cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA)
JOBS=[('video1-league-meme-v4.mp4','DB_A01bv1_league-meme-he',375,395,1710,'he',True),
('DB_A11v7_hype-friend_9x16.mp4','DB_A11v8_hype-friend',470,481,1750,None,True),
('a18b-legendary-setup-tiktok-v1-9x16.mp4','DB_A18bv2_legendary-setup',242,253,1750,None,True),
('DB_A21v4_rage-bait_9x16.mp4','DB_A21v4_rage-bait',628,639,1850,None,False)]
def comp(f,W,H,rows,logo):
    b=cv2.resize(f,(W//20,H//20),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(b,(0,0),3)
    c=cv2.convertScaleAbs(cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC),alpha=.42)
    if H==1920:
        lw,top=470,250; g=rs(f,int(1080*(H-top)/1920)//2*2,H-top)
    else:
        lw,top=(390,188) if logo else (0,0); src=f[:rows]; g=rs(src,int(1080*(H-top)/rows)//2*2,H-top)
    x=(W-g.shape[1])//2; c[top:top+g.shape[0],x:x+g.shape[1]]=g
    if logo:
        l=rs(wm,lw,int(wm.shape[0]*lw/wm.shape[1])); over(c,l,(W-lw)//2,max(8,(top-l.shape[0])//2))
    return c
def run(j):
    src,name,f0,f1,rows,capt,logo,H=j
    W=1080; vc=cv2.VideoCapture(src); fr=[]
    n=0
    tag='9x16' if H==1920 else '4x5'
    out=f'out/{name}_{tag}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',out],stdin=subprocess.PIPE)
    tot=int(vc.get(7)); vc.set(1,tot-1); ok,last=vc.read()
    if not ok: vc.set(1,tot-3); ok,last=vc.read()
    vc.release(); vc=cv2.VideoCapture(src); hold=None
    full=lambda f: f if H==1920 else f[345:345+1350]
    while True:
        ok,f=vc.read()
        if not ok: break
        if capt and 72<=n<=216: over(f,cap,0,0)
        if n<f0: o=comp(f,W,H,rows,logo); hold=o
        elif n<f1: a=(n-f0+1)/(f1-f0+1); o=cv2.addWeighted(full(last),a,hold,1-a,0)
        else: o=full(f)
        p.stdin.write(np.ascontiguousarray(o).tobytes()); n+=1
    p.stdin.close(); p.wait(); return out,n
if __name__=='__main__':
    js=[(*j,h) for j in JOBS for h in (1920,1350) if not(h==1920 and not j[6])]
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(run,js): print(r,flush=True)
