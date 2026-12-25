import sys,glob
from comp import *
D=49.2; F=lambda t:int(round(t*30))
L=lambda a:len(glob.glob(f'/tmp/f_{a}/*.jpg'))
secs=[dict(src=a,f0=F(b),len=L(a),off=o,dots=a[0] in 'LM') for a,b,o in (('LA',0,0),('LB',4.4,0),('LC',7.65,0),('LD',14.0,0),('LE',28.6,0),('s1',34.2,738),('k3',36.5,0))]
cfg=dict(size=(1080,1920),game=(144,322,792,1592),crop=112,round=34,rext=120,logo_w=300,logo_xy=(390,44),px=47,tw=1000,align='center',tx=40,ty=192,dur=D,audio='lockr_mix.wav',secs=secs,text=[(-1,4.2,[('No ads. Only blocks. Free.',0)]),(14.6,24.9,[('Background, board, clear effect, blocks',0)]),(34.3,38.9,[('Rank skins are free. You earn them.',0)]),(44.5,D+1,[('playdailyblocks.com',0),('Add me: CLGLJF',1)])])
if __name__=='__main__':
    print([(s['src'],s['len'],s['f0']) for s in secs])
    if len(sys.argv)>1: run(cfg,'sp',only=[int(float(x)*30) for x in sys.argv[1:]])
    else:
        mix('lockr.wav','lockr_mix.wav',D,[('bach_goldberg_aria.ogg',0,60)],-13); run(cfg,'lockr.mp4')
