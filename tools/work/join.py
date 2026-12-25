import cv2,numpy as np,sys
n=int(sys.argv[2]); V=[cv2.imread(f'/home/claude/work/out/{a}.png') for a in sys.argv[3:]]; w=int(sys.argv[1]); V=[cv2.resize(v,(w,int(v.shape[0]*w/v.shape[1])),interpolation=cv2.INTER_AREA) for v in V]; 
while len(V)%n: V.append(np.zeros_like(V[0]))
cv2.imwrite('/home/claude/work/out/bs.jpg',np.vstack([np.hstack(V[i:i+n]) for i in range(0,len(V),n)]),[1,86])
