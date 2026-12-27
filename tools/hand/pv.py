# pv.py out.jpg pose.json ... : each pose from four sides
import sys,json,pickle,subprocess,cv2
from fp import *
rows=[]
for k,fn in enumerate(sys.argv[2:]):
    J_=json.load(open(fn)); P={k:tuple(v) for k,v in J_['P'].items()}; a,b,u,fu,*_=build_hand(P); sv,sf,*_=sleeve(); M=[('hand',a,b,(.62,.40,.30),.5),('sleeve',sv,sf,(.03,.032,.036),.9)]
    if 'A' in J_: 
        P0=np.array(J_['P0'])/1000; A=np.array(J_['A']); r=J_['r']/1000; x=norm(np.cross(A,[0,0,1.])); y=np.cross(A,x); t=np.linspace(0,2*np.pi,17); ring=np.stack([np.cos(t),np.sin(t)],1)*r; V=np.vstack([P0+A*s+ring[:,:1]*x+ring[:,1:]*y for s in (-.07,.07)]); F=[(i,i+1,17+i+1,17+i) for i in range(16)]; M.append(('bar',V,F,(.25,.12,.05),.5))
    if 'n' in J_:
        o,n,d=[np.array(J_[q]) for q in ('o','n','d')]; o=o/1000; e=np.cross(n,d); V=np.array([o+d*s+e*t for s,t in ((-.012,-.06),(-.012,.09),(.15,.09),(.15,-.06))]); M.append(('paper',V,[(0,1,2,3)],(.8,.78,.7),.8))
    V={}
    for n,(cam,up) in {'palm':((0,.09,.42),(0,1,0)),'thumb':((-.40,.10,.12),(0,1,0)),'back':((.05,.10,-.42),(0,1,0)),'tips':((-.10,.42,.22),(0,0,1))}.items(): V[n]=dict(cam=cam,look=(0,.075,.03),up=up,out=f'/tmp/pv_{n}.png',fov=36,size=(420,420),spp=10,lights=[((-.3,.4,.5),9,.3),((.4,.1,-.5),6,.3)])
    pickle.dump({'meshes':M,'views':V},open('/tmp/look.pkl','wb')); subprocess.run(['/home/claude/bl/venv/bin/python','look.py','/tmp/look.pkl'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); L=[cv2.imread(f'/tmp/pv_{n}.png') for n in V]; r=np.hstack(L); cv2.putText(r,fn,(8,20),0,.55,(0,0,255),1,cv2.LINE_AA); rows.append(r)
cv2.imwrite(sys.argv[1],np.vstack(rows),[1,88])
