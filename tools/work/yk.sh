cd /home/claude/work; echo "window.__P=$2; null" > /tmp/P.js; python3 run.py js /tmp/P.js; rm -f shots/$1_*.jpg; python3 run.py js yell2.js && python3 pics.py $1 >/dev/null; python3 - $1 ${3:-2} <<'P'
import cv2,sys,glob,re,numpy as np
F=sorted(glob.glob(f'/home/claude/work/shots/{sys.argv[1]}_k*_0.jpg'),key=lambda f:int(re.findall(r'k(\d+)_0',f)[0])); c=int(sys.argv[2]); I=[]
for k,f in enumerate(F):
    i=cv2.imread(f); h,w=i.shape[:2]; i=i[int(h*.42):,int(w*.2):int(w*.8)]; cv2.putText(i,str(k+1),(8,24),0,.8,(80,230,255),2,cv2.LINE_AA); I.append(i)
while len(I)%c: I.append(np.zeros_like(I[0]))
cv2.imwrite(f'/home/claude/work/shots/{sys.argv[1]}.jpg',np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,90])
P
