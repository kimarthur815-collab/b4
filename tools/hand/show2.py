# show2.py pose lean,lean,… [x y z] : the hand as seen in the game, leaning in different ways
import sys,json,pickle,subprocess,cv2
from fp import *
J_=json.load(open(sys.argv[1]+'.json')); P={k:tuple(v) for k,v in J_['P'].items()}; P0=np.array(J_['P0']); A=np.array(J_['A']); pos=tuple(float(v) for v in sys.argv[3:6]) if len(sys.argv)>5 else (.17,-.20,-.42)
a,b,u,fu,*_=build_hand(P); vt,ft,nt=place_torch(P0,A,shift=14.); sv,sf,*_=sleeve(); L=[]
for k,lean in enumerate(sys.argv[2].split(',')):
    M=[(n,to_eye(v,A,P0,pos,(0,0,-6.5),float(lean))[0],f,c,r) for n,v,f,c,r in [('hand',a,b,(.62,.40,.30),.5),('torch',vt,ft,(.02,.02,.022),.35),('sleeve',sv,sf,(.03,.032,.036),.9)]]
    pickle.dump({'meshes':M,'views':{'fp':dict(cam=(0,0,0),look=(0,0,-1),up=(0,1,0),out=f'/tmp/fp_{k}.png',fov=2*np.degrees(np.arctan(np.tan(np.radians(31))*844/390)),size=(844,390),lights=[((-.5,1.2,.3),14,.5)])}},open('/tmp/look.pkl','wb')); subprocess.run(['/home/claude/bl/venv/bin/python','look.py','/tmp/look.pkl'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); q=cv2.imread(f'/tmp/fp_{k}.png')[120:390,330:800]; cv2.putText(q,'lean '+lean,(6,20),0,.6,(0,0,0),1,cv2.LINE_AA); L.append(cv2.resize(q,(940,540)))
while len(L)%2: L.append(np.zeros_like(L[0]))
cv2.imwrite('/tmp/hand_fp.jpg',np.vstack([np.hstack(L[i:i+2]) for i in range(0,len(L),2)]),[1,90])
