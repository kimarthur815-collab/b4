# the outline of the glove as a small drawing: mitt, thumb, band, hem, with a gap between them
import ctypes as C,numpy as np,cv2
src=open('glove.c').read()+'''
void ids(int W_,int H_,float*cam,unsigned char*out){ V e=v(cam[0],cam[1],cam[2]),at=v(cam[3],cam[4],cam[5]),f=unit(sub(at,e)),r=unit(cross(f,v(0,1,0))),u=cross(r,f); float z=cam[6];
 #pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<H_;j++) for(int i=0;i<W_;i++){ float x=(i+.5f-W_*.5f)/H_*z,y=(H_*.5f-j-.5f)/H_*z; V d=f,o=add(e,add(mul(r,x),mul(u,y))); float t=0; int hit=0; for(int s=0;s<200;s++){ float q=fminf(part(add(o,mul(d,t)),0,-1),part(add(o,mul(d,t)),1,-1)); if(q<.0002f){hit=1;break;} t+=q*.75f; if(t>2) break; } if(!hit){out[j*W_+i]=0;continue;} V p=add(o,mul(d,t)); if(part(p,1,-1)<part(p,0,-1)) out[j*W_+i]=2; else out[j*W_+i]=p.y>-.004f?1:p.y>-.058f?3:4; } }
'''
open('/tmp/icon.c','w').write(src); import subprocess; subprocess.run('gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC /tmp/icon.c -o /tmp/icon.so -lm',shell=True,check=True); lib=C.CDLL('/tmp/icon.so'); f=lambda a:a.ctypes.data_as(C.c_void_p)
n=640; m=np.zeros((n,n),np.uint8); lib.ids(n,n,f(np.array([-.60,.10,.34, 0,.045,0, .33],np.float32)),f(m)); m=cv2.medianBlur(m,9)
def path(M,k):
    c,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(c,key=cv2.contourArea)[:,0].astype(np.float32); L=len(c); g=cv2.getGaussianKernel(31,6)[:,0]; s=np.stack([np.convolve(np.r_[c[-15:,a],c[:,a],c[:15,a]],g,'valid') for a in (0,1)],1); q=cv2.approxPolyDP(s.astype(np.float32).reshape(-1,1,2),1.1,True)[:,0]; q=q/n*24; mid=(q+np.roll(q,-1,0))/2; o=f'M{mid[-1][0]:.2f} {mid[-1][1]:.2f}'; 
    for a,b in zip(q,mid): o+=f'Q{a[0]:.2f} {a[1]:.2f} {b[0]:.2f} {b[1]:.2f}'
    return o+'z',len(q)
out=[]; full=(m>0).astype(np.uint8)
for i in (1,2,3,4):
    a=(m==i).astype(np.uint8); others=((m>0)&(m!=i)).astype(np.uint8); gap=cv2.dilate(others,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17) if i!=2 else (3,3))); a=a&(1-gap) if i!=2 else a; a=cv2.morphologyEx(a,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); 
    if a.sum()<200: continue
    p,k=path(a,i); out.append(p); print(i,k,len(p))
d=''.join(out); svg=f'<svg width="38" height="38" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="{d}"/></svg>'; open('icon.svg','w').write(svg); print(len(svg)); open('icon.html','w').write('<body style="background:#222;color:#ece9df;margin:20px">'+svg.replace('38','200')+svg+svg.replace('width="38"','width="38" style="transform:scaleX(-1)"')+'</body>')
