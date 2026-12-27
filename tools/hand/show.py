import sys,json,pickle,subprocess
from fp import *
J_=json.load(open(sys.argv[1]+'.json')); P={k:tuple(v) for k,v in J_['P'].items()}; P0=np.array(J_['P0']); A=np.array(J_['A'])
a,b,u,fu,*_=build_hand(P); vt,ft,nt=place_torch(P0,A)
sv,sf,*_=sleeve()
meshes=[('hand',a,b,(.62,.40,.30),.5),('torch',vt,ft,(.02,.02,.022),.35),('sleeve',sv,sf,(.03,.032,.036),.9)]
V={}
for n,(cam,up) in {'palm':((0,.09,.42),(0,1,0)),'thumb':((-.38,.10,.14),(0,1,0)),'back':((.05,.10,-.42),(0,1,0)),'tips':((.02,-.12,.38),(0,1,0))}.items(): V[n]=dict(cam=cam,look=(0,.075,.03),up=up,out=f'/tmp/hand_{n}.png',fov=40,size=(460,460),lights=[((-.3,.4,.5),9,.3),((.4,.1,-.5),6,.3)])
pickle.dump({'meshes':meshes,'views':V},open('/tmp/look.pkl','wb')); subprocess.run(['/home/claude/bl/venv/bin/python','look.py','/tmp/look.pkl'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
# the way it looks in the game
pos=(.19,-.205,-.42); lean=float(sys.argv[2]) if len(sys.argv)>2 else 20; M=[]
for n,v,f,c,r in meshes: M.append((n,to_eye(v,A,P0,pos,(0,0,-6.5),lean)[0],f,c,r))
pickle.dump({'meshes':M,'views':{'fp':dict(cam=(0,0,0),look=(0,0,-1),up=(0,1,0),out='/tmp/hand_fp.png',fov=2*np.degrees(np.arctan(np.tan(np.radians(31))*844/390)),size=(844,390),lights=[((-.5,1.2,.3),14,.5)])}},open('/tmp/look.pkl','wb')); subprocess.run(['/home/claude/bl/venv/bin/python','look.py','/tmp/look.pkl'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
import cv2; L=[cv2.imread(f'/tmp/hand_{n}.png') for n in ('palm','thumb','back','tips')]; fp=cv2.imread('/tmp/hand_fp.png'); top=np.hstack(L); fp=cv2.resize(fp,(top.shape[1],int(390*top.shape[1]/844))); cv2.imwrite('/tmp/hand_all.jpg',np.vstack([top,fp]),[1,90])
