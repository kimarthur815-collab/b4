# lv.sh NAME views [params]: along the way of the lamps
cd /home/claude/work; echo "window.__V=$2; window.__P=${3:-{\}}; null" > V.js; python3 run.py js V.js >/dev/null; python3 run.py js lv.js; rm -f shots/$1_*; python3 pics.py $1 >/dev/null; python3 - "$1" <<'P'
import cv2,glob,sys,numpy as np
F=sorted(glob.glob(f'shots/{sys.argv[1]}_*.jpg'),key=lambda f:__import__('os').path.getmtime(f)); I=[cv2.imread(f) for f in F]; c=2
if len(I)%c: I.append(np.zeros_like(I[0]))
cv2.imwrite(f'out/{sys.argv[1]}.jpg',np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,90])
P
