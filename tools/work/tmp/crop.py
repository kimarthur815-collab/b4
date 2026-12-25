import cv2,sys,numpy as np
a=cv2.imread(sys.argv[1]); C,W=int(sys.argv[3]),int(sys.argv[4]); x0,x1,y0,y1=[float(v) for v in sys.argv[5].split(',')]; H=a.shape[0]; w=a.shape[1]//C; h=round(w*9/16); V=[]
for r in range(H//h):
    for c in range(C): t=a[r*h:(r+1)*h,c*w:(c+1)*w]; V.append(cv2.resize(t[int(y0*h):int(y1*h),int(x0*w):int(x1*w)],None,fx=W/((x1-x0)*w),fy=W/((x1-x0)*w),interpolation=cv2.INTER_AREA))
V=[v for v in V if v.max()>8]; k=int(sys.argv[6]) if len(sys.argv)>6 else C
while len(V)%k: V.append(np.zeros_like(V[0]))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(V[i:i+k]) for i in range(0,len(V),k)]),[1,88])
