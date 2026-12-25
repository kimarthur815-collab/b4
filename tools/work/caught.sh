# caught.sh name JSON : photographs and one sheet
cd /home/claude/work; echo "window.__P=$2; null" > /tmp/P.js; python3 run.py js /tmp/P.js; rm -f shots/$1_*.jpg; python3 run.py js caught.js && python3 pics.py $1 >/dev/null; python3 - "$1" "$2" <<'P'
import cv2,sys,json,re,numpy as np,glob,ast
n=sys.argv[1]; F=sorted(glob.glob(f'/home/claude/work/shots/{n}_*_*.jpg'),key=lambda f:[int(x) if x.isdigit() else x for x in re.split(r'(\d+)',f)]); G={}
for f in F:
    k=re.match(rf'.*/{n}_(.*)_(\d+)\.jpg',f); G.setdefault(k[1],[]).append(f)
R=[]
for k,L in G.items():
    I=[cv2.resize(cv2.imread(f),(480,222),interpolation=cv2.INTER_AREA) for f in L]; cv2.putText(I[0],k,(8,20),0,.6,(80,230,255),2,cv2.LINE_AA); R.append(np.hstack(I))
w=max(r.shape[1] for r in R); R=[np.pad(r,((0,0),(0,w-r.shape[1]),(0,0))) for r in R]; cv2.imwrite(f'/home/claude/work/shots/{n}.jpg',np.vstack(R),[1,85]); print(len(R),'rows')
P
