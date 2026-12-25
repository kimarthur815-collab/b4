# cuts her into what the scene shows: four bodies (upright, leaning, the same without a light in the street, and from behind), and over them the faces, the lids and the lips
import pickle,json,os,sys,glob,numpy as np
from PIL import Image
from her import finish,cold
OUT='/home/claude/vn/out/her'; os.makedirs(OUT,exist_ok=True); [os.remove(f) for f in glob.glob(OUT+'/*')]
(A,al,pm,mm,lm,lw,u,ua,P,N)=pickle.load(open('all.pkl','rb')); from her import level; mix=lambda a,b,m:a*(1-m)+level(b,a,m)*m
J=dict(t=dict(w=1086,h=1448),d=dict(w=1086,h=1448),f=dict(w=1024,h=1230),b=dict(w=1024,h=1230),p={}); size=0
def save(n,o,a,q,box=None):
    """n: its name. where nothing changes a piece has the colours of what lies below it, so nobody sees where it ends"""
    global size
    ys,xs=np.nonzero(a>.004); x0,x1,y0,y1=max(0,xs.min()-1),xs.max()+2,max(0,ys.min()-1),ys.max()+2; im=np.dstack([o,a])[y0:y1,x0:x1]; Image.fromarray((np.clip(im,0,1)*255+.5).astype(np.uint8),'RGBA').save(f'{OUT}/{n}.webp',quality=q,alpha_quality=95,method=6); J['p'][n]=[int(x0),int(y0),im.shape[1],im.shape[0]]; size+=os.path.getsize(f'{OUT}/{n}.webp')
part=lambda m:np.clip(m[...,0]*14,0,1)
L=lambda o:finish(o,al)
save('t',L(A['shy']),al,88); full=part(pm)*np.clip(al*4,0,1)
for n in('shy','smile','happy','wide','hurt','shut'): save('t_'+n,L(A[n]),full,90)
# the lips when she speaks: c closed, h a little, o open. the ones she has anyway are not needed twice
from her import poly,WIDER,lum; wd=poly((1448,1086),WIDER,4)[...,None]; kind=('odd','shy','happy'); sad=('shut','hurt','wide')
for n,own in(('smile','c'),('shy','h'),('happy','o'),('shut','c'),('hurt','h'),('wide','o')):
    for k,s in zip('cho',kind if n in('smile','shy','happy') else sad):
        q=wd if n=='happy' else mm # nothing of her laugh may stay at the corners
        if k!=own: save(f't_{n}_{k}',L(mix(A[n],A[s],q)),part(q),90)
for n in('smile','shy','hurt','wide'): m=lw if n=='wide' else lm; save(f't_{n}_z',L(mix(A[n],A['shut'],m)),part(m),88)
# eyes torn open close by way of narrow ones
save('t_wide_y',L(mix(A['wide'],A['shy'],lw)),part(lw),88)
H=1230; F=lambda o:finish(o,ua)[:H]; save('f',F(u),ua[:H],88)
for k,n in(('half_lid','y'),('lid','z'),('half','h'),('open','o')): save('f_'+n,F(P[k][0]),np.clip(P[k][1][:H,:,0]*(14 if k in('half','open') else 1),0,1),90)
# from behind
from back import back; o,a=back(u,ua); save('b',finish(o,a,1.0,.0)[:H],a[:H],86)
save('d',cold(N['odd'],al),al,86); [save('d_'+n,cold(N[n],al),full,88) for n in('hurt','wide')]
json.dump(J,open(OUT+'/her.json','w'),separators=(',',':')); print(len(J['p']),'pieces',size//1024,'KB'); print({k:v for k,v in J['p'].items()})
