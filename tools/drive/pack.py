# the pictures of cab.py, small enough to be sent: pack.py from to width. every light on its own, as roots (the third for what has one colour, the second for the dials): dark places need the steps more. to/cab/*.webp, and to/cab.json: how bright 1 is in each of them, and where the piece with the dials lies
import sys,os,json,numpy as np,cv2; sys.path.insert(0,'/opt/bpy/site-packages')
import bpy
SRC,OUT,W=sys.argv[1],sys.argv[2],int(sys.argv[3]); os.makedirs(OUT+'/cab',exist_ok=True); one={}; sz=0
def exr(p): i=bpy.data.images.load(p); i.colorspace_settings.name='Non-Color'; w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); return a.reshape(h,w,4)[::-1]
def save(n,a,q):
    p=f'{OUT}/cab/{n}.webp'; cv2.imwrite(p,(np.clip(a,0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q]); return os.path.getsize(p)
for n in('front','red','left','right','phone','dials'):
    a=exr(f'{SRC}/{n}.exr'); H=round(W*90/140); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA if a.shape[1]>W else cv2.INTER_CUBIC); al=np.clip(a[...,3],0,1); c=np.maximum(a[...,:3],0) # what the light puts there, already times how much of it covers
    if n=='front': b=save('cover',al,92); sz+=b; print('cover',b,W,H)
    if n=='dials':
        m=float(np.percentile(c.max(2)[al>.5],99.985)); s=np.sqrt(np.clip(c/m,0,1)); on=s.max(2)>.030; ys,xs=np.where(on); x0,x1,y0,y1=[int(v) for v in(max(0,xs.min()-4),min(W,xs.max()+5),max(0,ys.min()-4),min(H,ys.max()+5))]; b=save(n,s[y0:y1,x0:x1,::-1],86); cut=[x0/W,y0/H,x1/W,y1/H]; print('dials at',x0,y0,x1,y1)
    else: g=c@np.array([.30,.59,.11],np.float32); g=g/(1+g/.9) if n=='front' else g; m=float(np.percentile(g[al>.5],99.9)); b=save(n,np.cbrt(np.clip(g/m,0,1)),82)
    one[n]=round(m,5); sz+=b; print(n,round(m,4),b)
json.dump({'one':[one[k] for k in('front','red','left','right','phone','dials')]+[0,0],'cut':[round(v,6) for v in cut]},open(OUT+'/cab.json','w')); print('all',sz)
