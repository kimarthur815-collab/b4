# carlod.py out.jpg d force… : the four cars at one distance, each with these steps of roughness, cut out and enlarged
import subprocess,sys,json,cv2,numpy as np
out,d=sys.argv[1],float(sys.argv[2]); F=[int(f) for f in sys.argv[3:]]; A=[]; K=__import__('os').environ.get('K','kiri10,kiri86,milano,shvan').split(','); N=__import__('os').environ.get('N','1'); DIR=__import__('os').environ.get('DIR','/tmp/cl')
for k in K:
    for f in F: A.append(f'{k}_{f}:'+json.dumps(dict(want='any',k=k,n=int(N) if k!='kiri86' else 3,lv=0,d=d,a=.75,up=1.6,force=f,torch=1,look=[0,.6,0])))
r=subprocess.run(['python3','pic.py',DIR,'live/car.js',*A],capture_output=True,text=True,cwd='/home/claude/work'); print(r.stdout.count('sees", 1'),r.stderr[-300:])
W=[]
for k in K:
    row=[]
    for f in F:
        a=cv2.imread(f'{DIR}/{k}_{f}.png'); H,Wd=a.shape[:2]; px=5.2/d*H/1.063; w=int(px*1.0); h=int(px*.46); cx,cy=Wd//2,int(H*.5); c=a[max(0,cy-h//2):cy+h//2,max(0,cx-w//2):cx+w//2]; c=cv2.convertScaleAbs(c,alpha=2.2,beta=6); row.append(cv2.resize(c,(620,285),interpolation=cv2.INTER_CUBIC))
    W.append(np.hstack(row))
cv2.imwrite(out,np.vstack(W),[1,92])
