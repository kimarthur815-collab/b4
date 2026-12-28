import sys,re,numpy as np,soundfile as sf,scipy.signal as S; sys.path.insert(0,'/home/claude/tts/st'); import hear as H; from pick import trim
for n in sys.argv[1:]:
    x,r=sf.read(f'say/{n}.wav',dtype='f4'); x,_=trim(x if x.ndim==1 else x.mean(1),r); o=[]
    for up,dn in ((1,1),(24,25),(25,24),(12,13),(13,12)): o.append(H.hear(np.concatenate([np.zeros(4000,'f4'),S.resample_poly(x,up,dn).astype('f4')*1.6,np.zeros(6000,'f4')]),r))
    print(n,round(len(x)/r,2),' | '.join(o))
