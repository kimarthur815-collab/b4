import sys; sys.path.insert(0,'/home/claude/art')
from look import *; from dev import *
SC={'long':(840,640,218,.02,1.36,0,8),'cover':(840,640,268,-.22,.88,0,10),'crawler':(840,640,246,.14,.86,0,12),'guard':(840,640,262,.02,.93,0,8),'woman':(840,640,276,.04,.86,0,9),'boxer':(840,640,262,.0,.98,0,9)}
if __name__=='__main__':
    I=[]; q=.6
    for n in (sys.argv[1:] or SC):
        try: B=render(n,*SC[n],q=q)
        except Exception as e: print(n,e); continue
        m=np.floor(B[...,0]); fr=B[...,0]-m; hit=B[...,3]>0; g=(.16+.84*B[...,5])*(.3+.7*B[...,4])*np.where((m>=10)&(m!=12),.95,np.where(m==12,.12,.42))*hit*(1-.8*fr); i=(np.clip(g,0,1)*255).astype(np.uint8); cv2.putText(i,n,(8,20),0,.5,255,1,cv2.LINE_AA); I.append(i)
    while len(I)%3: I.append(np.zeros_like(I[0]))
    cv2.imwrite('/tmp/all.png',np.vstack([np.hstack(I[k:k+3]) for k in range(0,len(I),3)]))
