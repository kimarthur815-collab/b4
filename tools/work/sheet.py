import cv2,sys,numpy as np,json
names=sys.argv[3:]; c=int(sys.argv[2]); I=[]
for n in names:
    i=cv2.imread(f'shots/{sys.argv[1]}_{n}.jpg'); cv2.putText(i,n,(10,24),0,.7,(80,230,255),2,cv2.LINE_AA); I.append(i)
while len(I)%c: I.append(np.zeros_like(I[0]))
cv2.imwrite(f'shots/{sys.argv[1]}.jpg',np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,90])
