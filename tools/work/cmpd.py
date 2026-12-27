# cmpd.py A B : pictures of the same names in two folders: how much they differ, and a sheet of those that differ most
import cv2,numpy as np,sys,os,glob
A,B=sys.argv[1:3]; R=[]
for f in sorted(glob.glob(B+'/*.png')):
    n=os.path.basename(f); a=cv2.imread(A+'/'+n); b=cv2.imread(f)
    if a is None: continue
    d=np.abs(a.astype(int)-b.astype(int)).max(2); g=cv2.GaussianBlur(np.abs(cv2.cvtColor(a,6).astype(np.float32)-cv2.cvtColor(b,6).astype(np.float32)),(0,0),4); R.append((float(g.max()),n,float(d.mean()),float((d>12).mean()*100),int(d.max())))
R.sort(reverse=True); [print('%s patch %.1f mean %.3f over12 %.2f%% most %d'%(n,g,m,o,x)) for g,n,m,o,x in R]
W=[]
for g,n,m,o,x in R[:int(sys.argv[3]) if len(sys.argv)>3 else 6]:
    a=cv2.imread(A+'/'+n); b=cv2.imread(B+'/'+n); d=np.clip(np.abs(a.astype(int)-b.astype(int))*5,0,255).astype(np.uint8); r=np.hstack([cv2.resize(q,(640,296),interpolation=cv2.INTER_AREA) for q in (a,b,d)]); cv2.putText(r,n,(8,22),0,.7,(80,255,80),2); W.append(r)
cv2.imwrite('/tmp/cmpd.jpg',np.vstack(W),[1,88])
