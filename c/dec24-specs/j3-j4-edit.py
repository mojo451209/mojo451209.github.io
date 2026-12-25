import numpy as np,soundfile as sf,json,subprocess
SRC='/mnt/user-data/uploads/7d1d44f7-Recording_6.m4a'
subprocess.run(f"ffmpeg -v error -y -i {SRC} -af 'highpass=f=75,afftdn=nr=14:nf=-62:tn=1,volume=24dB' -ar 48000 -ac 1 v48.wav",shell=True,check=True)
a,sr=sf.read('v48.wav',dtype='float32'); W=json.load(open('words.json'))
hop=240
env=np.array([np.sqrt((a[i:i+hop*4]**2).mean()) for i in range(0,len(a)-hop*4,hop)]); db=20*np.log10(env+1e-7)
noise=np.percentile(db,8); print('noise',noise,'speech p80',np.percentile(db,80)); TH=-37
def quiet(t0,t1): # quietest instant in range
    i,j=int(t0*sr/hop),max(int(t1*sr/hop),int(t0*sr/hop)+1); return (i+int(np.convolve(env,np.ones(5)/5,'same')[i:j].argmin()))*hop/sr
def segs(keep,cuts,gap=0.34):
    out=[]
    for s,e in keep:
        pts=[(s,e)]
        for c0,c1 in cuts:
            n=[]
            for x,y in pts:
                if c1<=x or c0>=y: n.append((x,y)); continue
                p=quiet(max(x,c0-.09),c0+.05); q=quiet(c1-.09,min(y,c1+.05))
                if p>x+.05:n.append((x,p))
                if q<y-.05:n.append((q,y))
            pts=n
        out+=pts
    # silence compress
    fin=[]
    for x,y in out:
        i=int(x*sr/hop);j=int(y*sr/hop); loud=db[i:j]>TH
        k=0;cur=x
        while k<len(loud):
            if not loud[k]:
                m=k
                while m<len(loud) and not loud[m]: m+=1
                d=(m-k)*hop/sr
                if d>gap+.08:
                    a0=x+k*hop/sr; b0=x+m*hop/sr
                    if k==0: cur=max(x,b0-.10)
                    elif m>=len(loud): y=a0+gap*.6
                    else: fin.append((cur,a0+gap*.55)); cur=b0-gap*.45
                k=m
            else:k+=1
        if y-cur>.05: fin.append((cur,y))
    return fin
def render(sg,name):
    f=int(.008*sr);buf=[];mp=[];t=0
    for x,y in sg:
        s=a[int(x*sr):int(y*sr)].copy(); n=min(f,len(s)//2)
        s[:n]*=np.linspace(0,1,n);s[-n:]*=np.linspace(1,0,n)
        buf.append(s);mp.append((x,y,t));t+=len(s)/sr
    sf.write(name+'_raw.wav',np.concatenate(buf),sr); json.dump(mp,open(name+'_map.json','w'))
    subprocess.run(f"ffmpeg -v error -y -i {name}_raw.wav -af 'equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=160:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=7' -ar 48000 {name}.wav",shell=True,check=True)
    print(name,round(t,2),len(sg)); return t
CUTS=[(154.30,155.02),(56.90,57.36),(69.92,71.58),(112.14,112.44),(118.86,119.01),(124.44,124.77),(125.34,125.57),(127.50,127.65),(128.78,129.24),(132.54,133.32),(134.86,135.80),(179.44,179.67),(181.28,181.67),(189.84,190.23),(274.46,277.5),(297.64,299.38),(334.56,334.86),(338.24,338.86),(340.00,340.23),(342.32,342.94),(344.48,344.78),(350.24,352.94),(354.32,354.55),(360.64,360.87),(363.54,363.85),(442.40,443.20),(462.58,463.21),(481.46,482.50)]
if __name__=='__main__':
    L=segs([(1.0,366.75),(421.6,489.3)],CUTS); render(L,'long')
    S=segs([(47.6,51.0),(102.6,110.35),(141.30,143.95),(150.0,157.4),(159.0,171.75),(172.85,175.6),(204.1,215.45),(217.95,221.6),(421.6,429.0)],CUTS,gap=.24); render(S,'short')
