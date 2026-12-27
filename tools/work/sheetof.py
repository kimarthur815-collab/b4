# sheetof.py out.jpg cols w h dir name name ... : pictures side by side
import sys,cv2,numpy as np
o,c,w,h,d=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; L=[]
for n in sys.argv[6:]:
    m=cv2.imread(f'{d}/{n}.png'); m=np.zeros((h,w,3),np.uint8) if m is None else cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(m,n,(6,h-8),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,220,255),1,cv2.LINE_AA); L.append(m)
while len(L)%c: L.append(np.zeros((h,w,3),np.uint8))
cv2.imwrite(o,np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)]),[1,88])
