import sys,glob
from comp import *
D=42.2; F=lambda t:int(round(t*30))
L=lambda a:len(glob.glob(f'/tmp/f_{a}/*.jpg'))
secs=[dict(src=a,f0=F(b),len=L(a),off=o,dots=a[0] in 'LM') for a,b,o in (('s0',0,90),('s1',22.0,225),('MP',27.3,0),('s1',34.1,676))]
cfg=dict(size=(1080,1920),game=(144,322,792,1592),crop=112,round=34,rext=120,logo_w=300,logo_xy=(390,44),px=47,tw=1000,align='center',tx=40,ty=192,dur=D,audio='money2_mix.wav',secs=secs,text=[(-1,4.6,[('No ads. Only blocks. Free.',0)]),(17.4,27.1,[('$0.99 a month: unlimited tries + Endless',0)]),(29.7,34.1,[('Skin packs $1.99, single items $0.99',0)]),(36.6,39.45,[('So far, almost nobody has.',0)]),(39.5,D+1,[('playdailyblocks.com',0),('Add me: CLGLJF',1)])])
if __name__=='__main__':
    print([(s['src'],s['len'],s['f0']) for s in secs])
    if len(sys.argv)>1: run(cfg,'sp',only=[int(float(x)*30) for x in sys.argv[1:]])
    else:
        mix('money.wav','money2_mix.wav',D,[('bach_goldberg_variation_13.ogg',0,60)],-13); run(cfg,'money2.mp4')
