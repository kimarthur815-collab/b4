import cv2,numpy as np,glob,sys
V=[]
for k in sys.argv[2:]:
    if k.startswith('@'): a=cv2.imread(f'/home/claude/film/out/card_{k[1:]}.png',-1)
    else: k,q=(k.split(':')+['.5'])[:2]; L=sorted(glob.glob(f'/home/claude/film/out/{k}/*.png')); a=cv2.imread(L[int((len(L)-1)*float(q))],-1)
    V.append(cv2.resize((a/256).astype(np.uint8),(480,360),interpolation=cv2.INTER_AREA))
while len(V)%4: V.append(np.zeros_like(V[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+4]) for i in range(0,len(V),4)]),[1,88])
