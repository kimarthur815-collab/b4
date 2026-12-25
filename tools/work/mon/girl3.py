# bones, light shapes and movements of the small one -> m/d/girl.json
import sys,json,base64,numpy as np; sys.path.insert(0,'/home/claude/work/mon'); import boxer1; from packmon import *; import packmon
REPO='/home/claude/b4-no-exit/m/'; packmon.CLIPS['girl']={}; EYE_['girl']={}
B=bytearray(); F=figure('girl',B); F['eye']=[.098,.052,0]; F['id']=6.5
def save(): json.dump(dict(figs=dict(girl=F),data=base64.b64encode(bytes(B)).decode(),tex=dict(a='x/m5.json',p='x/tm5.json')),open(REPO+'d/girl.json','w'),separators=(',',':'))
save(); sys.path.insert(0,'/home/claude/box/move'); import os; os.chdir('/home/claude/box/move'); import retarget as rt; from strip import get
src=open('/home/claude/work/mon/boxer3.py').read(); a=src.index('def loop_'); b=src.index('for c,(n,a,b,o)'); exec(src[a:b]); G=rt.rig('girl.json','girl'); G['nb']=len(G['B'])
leg=lambda X_,a_:np.linalg.norm(X_[a_('LeftUpLeg')]-X_[a_('LeftLeg')])+np.linalg.norm(X_[a_('LeftLeg')]-X_[a_('LeftFoot')])
for k,n,a,b,lo,hi,st in(('walk','07_01',20,400,55,90,0),('run','09_01',10,200,34,56,0),('look','40_10',60,1400,150,330,3)):
    i,j,sp,hd=loop_(n,a,b,lo,hi,st); A,R,X=get(n)[:3]; q=X[i:j,A['RightArm']].mean(0)-X[i:j,A['LeftArm']].mean(0); f_=np.cross([0,1.,0],q); r=rt.clip(G,n,i,j,head=hd if not st else np.arctan2(f_[0],f_[2]),loop=True); kk=leg(G['X'],lambda s:G['at'][s])/leg(X[i],lambda s:A[s]); add(k,r,sp*kk)
save(); print('KB',len(B)//1024,os.path.getsize(REPO+'d/girl.json')//1024)
