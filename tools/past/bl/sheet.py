# sheet.py out.jpg cols exposure name[+name]… : trial pictures side by side
import sys; sys.path.insert(0,'/home/claude/cut/bl'); import grade as G; from grade import *; from finish import src
V=[]
for a in sys.argv[4:]:
    x=0
    for n in a.split('+'):
        n,*k=n.split('*'); G.O=src(n); x=x+G.load(n)*(float(k[0]) if k else 1)
    V.append((curve(bloom(x,.10),float(sys.argv[3]))*255).astype(np.uint8))
h=min(v.shape[0] for v in V); V=[cv2.resize(v,(int(v.shape[1]*h/v.shape[0]),h),interpolation=cv2.INTER_AREA) for v in V]; c=int(sys.argv[2])
while len(V)%c: V.append(V[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[i:i+c]) for i in range(0,len(V),c)]),[1,92])
