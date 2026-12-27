# the face of every figure, straight from the front, as the mesh was built: where are the eyes? writes a picture, and says which place in the mesh every pixel is
import json,base64,io,sys,numpy as np,cv2; from PIL import Image
R='/home/claude/b4/m/'; b=lambda s:base64.b64decode(s); T={}
for f in ('tm','tm2','tm3','tm4','tm5'):
    J=json.load(open(R+f'x/{f}.json')); T.update({k:v for k,v in J.items() if k.startswith('mon/')})
def pic(l): return np.asarray(Image.open(io.BytesIO(b(T[f'mon/{l}']))).convert('RGB'))
IDS={'long':0,'crawler':1,'guard':2,'woman':3}
def figs():
    for f in ('mon.json','boxer.json'):
        J=json.load(open(R+'d/'+f)); D=b(J['data']) if isinstance(J['data'],str) else None
        for n,m in J['figs'].items(): yield n,m,D
def load(m,D):
    v=np.frombuffer(D,np.uint8,m['n']*24,m['v']).reshape(-1,24); p=v[:,:8].copy().view('<u2').astype('f8')/65535; uv=v[:,8:12].copy().view('<u2').astype('f8')/65535; j=v[:,16:20]; w=v[:,20:24]/255.; lo,sp=np.array(m['lo'][:3]),np.array(m['sp'][:3]); o,c=m['l'][0]; I=np.frombuffer(D,'<u2',c,o).reshape(-1,3); return p[:,:3]*sp+lo,np.rint(p[:,3]*sp[2]*0+p[:,3]).astype(int),uv,j,w,I
def face(n,m,D,size=1.0,W=900):
    P,s,uv,j,w,I=load(m,D); h=m['bones'].index('Head'); hw=(w*(j==h)).sum(1); sel=hw>.5; H=P[sel]; c=np.array([H[:,0].max(),np.median(H[:,1]),np.median(H[:,2])]); lo=H.min(0); hi=H.max(0); ext=max(hi[1]-lo[1],hi[2]-lo[2])*1.1*size; cy=(lo[1]+hi[1])/2; cz=(lo[2]+hi[2])/2
    X=(-(P[:,2]-cz)/ext+.5)*W if True else 0; Y=(.5-(P[:,1]-cy)/ext)*W; Z=P[:,0]; zb=np.full((W,W),-1e9); uvm=np.zeros((W,W,2)); lay=np.zeros((W,W),int); tri=I[sel[I].any(1)]
    for t in tri:
        x,y,z=X[t],Y[t],Z[t]; d=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(d)<1e-9: continue
        x0,x1,y0,y1=int(max(0,np.floor(x.min()))),int(min(W-1,np.ceil(x.max()))),int(max(0,np.floor(y.min()))),int(min(W-1,np.ceil(y.max())))
        if x1<x0 or y1<y0: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); a=((x[1]-gx)*(y[2]-gy)-(x[2]-gx)*(y[1]-gy))/d; e=((x[2]-gx)*(y[0]-gy)-(x[0]-gx)*(y[2]-gy))/d; g=1-a-e; q=(a>=-1e-6)&(e>=-1e-6)&(g>=-1e-6); zz=a*z[0]+e*z[1]+g*z[2]; q&=zz>zb[y0:y1+1,x0:x1+1]; zb[y0:y1+1,x0:x1+1][q]=zz[q]; uvm[y0:y1+1,x0:x1+1][q]=(a[...,None]*uv[t[0]]+e[...,None]*uv[t[1]]+g[...,None]*uv[t[2]])[q]; lay[y0:y1+1,x0:x1+1][q]=s[t[0]]
    im=np.zeros((W,W,3),np.uint8); i=m.get('id',IDS.get(n)); 
    for l in (0,1):
        try: t=pic(int(i*2)+l)
        except KeyError: continue
        q=(lay==l)&(zb>-1e8); u=np.clip((uvm[q][:,0]*t.shape[1]).astype(int),0,t.shape[1]-1); v=np.clip((uvm[q][:,1]*t.shape[0]).astype(int),0,t.shape[0]-1); im[q]=t[v,u]
    return im,zb,(cy,cz,ext,W)
if __name__=='__main__':
    for n,m,D in figs():
        im,zb,g=face(n,m,D); np.savez_compressed(f'/tmp/eyes/{n}.npz',zb=zb,g=np.array(g)); k=im.shape[0]
        for i in range(0,k,100): cv2.line(im,(i,0),(i,8),(255,255,0),1); cv2.line(im,(0,i),(8,i),(255,255,0),1)
        cv2.imwrite(f'/tmp/eyes/{n}.png',im[...,::-1]); print(n,[round(float(v),3) for v in g],flush=True)
