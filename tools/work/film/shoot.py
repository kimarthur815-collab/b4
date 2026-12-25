# takes a shot: the empty place once and well, then for every picture only the part where somebody moves
from boxer import *
import cv2
FPS=16; RATE=48; EV=RATE//FPS
def seen(objs,margin=(.05,.05,.05,.12)):
    """the part of the picture that these things fill: x0,x1,y0,y1 from 0 to 1, y upwards"""
    from bpy_extras.object_utils import world_to_camera_view as wv; from mathutils import Vector
    s=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); X=[];Y=[]
    c=s.camera; cw=np.array(c.matrix_world.inverted()); a=s.render.resolution_x/s.render.resolution_y; k=c.data.lens/c.data.sensor_width*2; 
    for o in objs:
        e=o.evaluated_get(dg); me=e.data if o.type=='MESH' else None
        if me is None: P=np.array([list(e.matrix_world@Vector(b)) for b in o.bound_box])
        else: P=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)@np.array(e.matrix_world)[:3,:3].T+np.array(e.matrix_world)[:3,3]
        q=P@cw[:3,:3].T+cw[:3,3]; z=-q[:,2]; ok=z>.05; 
        if not ok.any(): continue
        q=q[ok]; z=z[ok]; x=.5+.5*k*q[:,0]/z; y=.5+.5*k*a*q[:,1]/z; X+=[x.min(),x.max()]; Y+=[y.min(),y.max()]
    if not X: return None
    l,r,b,t=margin; x0,x1,y0,y1=max(0,min(X)-l),min(1,max(X)+r),max(0,min(Y)-t),min(1,max(Y)+b); return (x0,x1,y0,y1) if x1-x0>.01 and y1-y0>.01 else None
def picture(path,spp=10,part=None,plate=None,feather=14):
    s=bpy.context.scene; s.cycles.samples=spp; W,H=s.render.resolution_x,s.render.resolution_y; tmp='/tmp/film_%d.png'%os.getpid()
    if part is None: s.render.use_border=False; t=shot(tmp); im=cv2.imread(tmp,-1); cv2.imwrite(path,im); return im,t
    x0,x1,y0,y1=part; s.render.use_border=True; s.render.use_crop_to_border=False; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=x0,x1,y0,y1; t=shot(tmp); im=cv2.imread(tmp,-1); im=im if im.ndim==2 else im[...,0]
    M=np.zeros((H,W),np.float32); a,b,c,d=round(x0*W),round(x1*W),round((1-y1)*H),round((1-y0)*H); f=feather; M[c+(f if c>0 else 0):d-(f if d<H else 0),a+(f if a>0 else 0):b-(f if b<W else 0)]=1; M=cv2.GaussianBlur(M,(0,0),f/2.6); K=np.zeros_like(M); K[c+1:d-1,a+1:b-1]=1; M*=K; out=(im*M+plate*(1-M)).astype(np.uint16); cv2.imwrite(path,out); return out,t
def take_shot(name,n,movers,before=0,spp=10,full=lambda i:False,each=None,plate_spp=56,margin=(.05,.05,.05,.12),pics=None,clean=None):
    """n pictures. before: pictures of preparation. movers: what moves"""
    s=bpy.context.scene; d='/home/claude/film/out/'+name+'/'; os.makedirs(d,exist_ok=True); plate=None; t0=time.time(); s.frame_set(1)
    todo=range(n) if pics is None else pics; [os.remove(d+f) for f in os.listdir(d)]
    if not all(full(i) for i in todo):
        step_to(1+before)
        for o in movers: o.hide_render=True
        if clean: clean()
        plate,_=picture(d+'plate.png',plate_spp); 
        for o in movers: o.hide_render=False
        print(name,'plate',round(time.time()-t0),flush=True)
    for i in todo:
        f=1+before+i*EV; step_to(f); 
        if each: each(i)
        p=None if full(i) else seen(movers,margin); 
        if p is None and not full(i): cv2.imwrite(d+'%03d.png'%i,plate); continue
        _,t=picture(d+'%03d.png'%i,spp,p,plate); 
        if i%8==0: print(name,i,round(t,1),'part',None if p is None else [round(v,2) for v in p],'all',round(time.time()-t0),flush=True)
    print(name,'done',round(time.time()-t0),flush=True)
class Loop:
    """a movement that goes round: from sample a, L samples long"""
    def __init__(s,mv,a,L): s.mv=mv; s.a=a*mv.dt; s.T=L*mv.dt; s.d=mv.h[a+L]-mv.h[a]; s.d[1]=0; s.o=mv.h[a].copy(); s.o[1]=0
    def at(s,t):
        c=math.floor(t/s.T); x=t-c*s.T; R,h=s.mv.at(s.a+x); w=min(.12,s.a); k=(x-(s.T-w))/w
        if k>0: k=k*k*(3-2*k); R2,h2=s.mv.at(s.a+x-s.T); R=blend(R,R2,k); h=h*(1-k)+(h2+s.d)*k
        return R,h-s.o+s.d*c
def blend(A,B,k): Q=A*(1-k)+B*k; U,_,V=np.linalg.svd(Q); return U@V
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def settle(b,m,R,h,move=None,fist=None,n=40):
    """from standing with the arms out into the first pose, so that the cloth can follow"""
    R0,h0=m.rest()
    for i in range(n): k=sst(0,n*.75,i); b.add(blend(R0,R,k),h0*(1-k)+np.asarray(h)*k,move,fist)
def sheet(name,C=6,W=320,step=4):
    import glob; L=sorted(f for f in glob.glob('/home/claude/film/out/'+name+'/[0-9]*.png'))[::step]; V=[(cv2.imread(f,-1)/256).astype(np.uint8) for f in L]; V=[cv2.resize(v if v.ndim==2 else v[...,0],(W,W*3//4),interpolation=cv2.INTER_AREA) for v in V]
    while len(V)%C: V.append(np.zeros_like(V[0]))
    cv2.imwrite('/home/claude/film/sheet.jpg',np.vstack([np.hstack(V[i:i+C]) for i in range(0,len(V),C)]),[1,90])
