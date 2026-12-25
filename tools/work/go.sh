# go.sh prefix  (reads V.json)
echo "window.__V=$(cat V.json); null" > V.js; python3 run.py js V.js; python3 run.py js view.js && rm -f shots/$1_*.jpg; python3 pics.py $1 >/dev/null; python3 - "$1" <<'P'
import cv2,glob,sys,numpy as np,json
V=json.load(open('V.json')); I=[]
for n,_ in V:
    i=cv2.imread(f'shots/{sys.argv[1]}_{n}.jpg'); cv2.putText(i,n,(10,24),0,.7,(80,230,255),2,cv2.LINE_AA); I.append(i)
c=2; 
if len(I)%c: I.append(np.zeros_like(I[0]))
cv2.imwrite(f'shots/{sys.argv[1]}.jpg',np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,88])
P
