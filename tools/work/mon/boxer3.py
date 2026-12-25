# bones, light shapes and movements of the hooded boxer -> m/d/boxer.json
import sys,json,base64,numpy as np; sys.path.insert(0,'/home/claude/work/mon'); import boxer1; from packmon import *; import packmon
REPO='/home/claude/b4-no-exit/m/'; packmon.CLIPS['boxer']={}; EYE_['boxer']={}
B=bytearray(); F=figure('boxer',B); F['eye']=[.055,.035,0]; F['id']=5.5
# his hands are closed: the fingers are bent at rest already, so every movement has them that way
from scipy.spatial.transform import Rotation as Ro
def fists_():
    n=F['bones']; at={b:i for i,b in enumerate(n)}; par=F['par']; q=np.array(F['rest']).reshape(-1,4); off=np.array(F['off']).reshape(-1,3); W=[None]*len(n); X=np.zeros((len(n),3))
    for i in range(len(n)): L=Ro.from_quat(q[i]); p=par[i]; W[i]=L if p<0 else W[p]*L; X[i]=off[i] if p<0 else X[p]+W[p].apply(off[i])
    N=list(W)
    for s in('Left','Right'):
        h=X[at[s+'Hand']]; fw=nz(X[at[s+'HandMiddle1']]-h); sd=nz(X[at[s+'HandIndex1']]-X[at[s+'HandPinky1']]); pn=nz(np.cross(fw,sd)); c=np.mean([X[at[s+'Hand'+k+'3']]-X[at[s+'Hand'+k+'1']] for k in('Index','Middle','Ring','Pinky')],0); pn=pn if c@pn>0 else -pn; print(s,'palm',pn.round(2),'curl',round(float(c@pn),4))
        for k,g in dict(Index=(66,84,52),Middle=(70,86,54),Ring=(74,86,54),Pinky=(78,84,50),Thumb=(18,34,38)).items():
            ax=nz(np.cross(fw,pn)) if k!='Thumb' else nz(np.cross(nz(X[at[s+'HandThumb3']]-X[at[s+'HandThumb1']]),nz(pn*.8-sd*.9))); t=0
            for j in(1,2,3): t+=g[j-1]; i=at[f'{s}Hand{k}{j}']; N[i]=Ro.from_rotvec(ax*np.radians(t))*W[i]
    for i in range(len(n)):
        p=par[i]; q[i]=(N[i] if p<0 else N[p].inv()*N[i]).as_quat()
    F['rest']=q.round(6).ravel().tolist()
fists_()
def save(): json.dump(dict(figs=dict(boxer=F),data=base64.b64encode(bytes(B)).decode(),tex=dict(a='x/m4.json',p='x/tm4.json')),open(REPO+'d/boxer.json','w'),separators=(',',':'))
save(); sys.path.insert(0,'/home/claude/box/move'); import os; os.chdir('/home/claude/box/move'); import retarget as rt; from strip import get
G=rt.rig('boxer.json','boxer'); G['nb']=len(G['B'])
def loop_(n,a,b,lo,hi,still=0):
    A,R,X=get(n)[:3]; h=X[:,A['Hips']]*[1,0,1]; Y=X-h[:,None]; K=[A[k] for k in('LeftFoot','RightFoot','LeftLeg','RightLeg','LeftHand','RightHand','Head','LeftForeArm','RightForeArm')]; v=np.gradient(Y,axis=0); best=(9e9,)
    for i in range(a,min(b,len(X))-lo,2):
        for j in range(i+lo,min(i+hi,b,len(X)-1),1 if not still else 3):
            d=np.linalg.norm(Y[i,K]-Y[j,K],axis=1).mean()+3*np.linalg.norm(v[i,K]-v[j,K],axis=1).mean()+still*np.linalg.norm(h[i]-h[j])-(.0004*(j-i) if still else 0)
            if d<best[0]: best=(d,i,j)
    d,i,j=best; sp=np.linalg.norm(h[j]-h[i])/((j-i)/60); w=h[j]-h[i]; print(n,'len',len(X),'loop',i,j,'fit',round(d,3),'speed',round(sp,2)); return i,j,sp,np.arctan2(w[0],w[2])
def add(k,r,sp=0,hit=None):
    while len(B)%4: B.append(0)
    o=len(B); B.extend(np.round(r['Q']*32767).astype('<i2').tobytes())
    while len(B)%4: B.append(0)
    p=len(B); P_=r['P'].astype('<f4'); B.extend(P_.tobytes()); F['clips'][k]=dict(o=o,p=p,f=int(r['f']),d=round(r['d'],4),s=round(float(sp),4),loop=bool(r['loop']),**({'hit':round(r['hit'],3)} if r['hit'] else {})); print(k,F['clips'][k],'hips',r['P'].min(0).round(3),r['P'].max(0).round(3))
for c,(n,a,b,o) in rt.CL.items(): add('b-'+c,rt.clip(G,n,a,b,**o))
leg=lambda X_,a_:np.linalg.norm(X_[a_('LeftUpLeg')]-X_[a_('LeftLeg')])+np.linalg.norm(X_[a_('LeftLeg')]-X_[a_('LeftFoot')])
for k,n,a,b,lo,hi,st in(('patrol','07_01',20,400,55,90,0),('run','09_01',10,200,34,56,0),('look','40_10',60,1400,150,330,3)):
    i,j,sp,hd=loop_(n,a,b,lo,hi,st); r=rt.clip(G,n,i,j,head=hd if not st else None,loop=True); A,R,X=get(n)[:3]; kk=leg(G['X'],lambda s:G['at'][s])/leg(X[i],lambda s:A[s]); add(k,r,sp*kk)
save(); print('KB',len(B)//1024,os.path.getsize(REPO+'d/boxer.json')//1024)
