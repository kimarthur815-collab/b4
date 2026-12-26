# a piece of his sheet, thread by thread, as one sees it from inside: warp and weft over and under each other, folds, and two holes cut into it with a knife.
# where they are cut the threads stand out singly, the way cloth frays. weave.py eyes|plain out.exr-prefix width samples
import bpy,sys,math,numpy as np
kind,out,WID,SPP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); rng=np.random.default_rng(5 if kind=='eyes' else 9)
S=.046                                  # cm from one thread to the next
X,Y=(19.4,11.4) if kind=='eyes' else (19.4,16.0)   # how large the piece is, cm
VIEW=(18.0,18.0*9/16) if kind=='eyes' else (18.0,14.4)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------- noise
G=rng.random((256,256))
def noise(x,y):
    i=np.floor(x).astype(int); j=np.floor(y).astype(int); u=x-i; v=y-j; u=u*u*(3-2*u); v=v*v*(3-2*v); g=lambda a,b:G[a&255,b&255]
    return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
def fbm(x,y,o=4): return sum(noise(x*2**k+k*17.3,y*2**k-k*9.1)*.5**k for k in range(o))/sum(.5**k for k in range(o))
# ---------- the folds: soft ridges, each with a beginning and an end. above the eyes they come down from the crown, between them the cloth is pinched over the nose, below they run outwards
F=[]
def ridge(x0,y0,x1,y1,w,h,bend=0): F.append((x0,y0,x1,y1,w,h,bend))
if kind=='eyes':
    ridge(.35,-6.5,-.12,3.2,1.0,.85,.25); ridge(.25,2.6,1.5,6.5,.8,.40,.3); ridge(-.5,2.5,-1.2,6.5,.7,.36,-.3)
    for k in range(7): a=-7.6+k*2.45+rng.uniform(-.5,.5); ridge(a*.86,2.9+rng.uniform(-.3,.6),a*1.12,7,rng.uniform(.45,.8),rng.uniform(.22,.46),rng.uniform(-.4,.4))
    ridge(-.8,-1.5,-3.0,-5.8,.55,.36,-.7); ridge(-2.2,-2.7,-8.4,-4.6,.70,.40,-.6); ridge(-6.4,-.9,-9.8,-1.9,.8,.36,.4); ridge(-6.0,1.5,-9.8,3.5,.8,.30,-.4); ridge(-4.4,-3.0,-4.9,-6.4,.55,.24,-.2)
    ridge(1.1,-2.1,5.4,-5.6,.62,.40,.8); ridge(3.6,-2.6,9.2,-3.6,.60,.30,.5); ridge(6.3,.2,9.9,-.7,.75,.36,-.5); ridge(5.9,2.0,8.6,5.6,.7,.34,.4); ridge(1.6,-3.4,2.1,-6.4,.6,.26,.2)
    for k in range(16): a=rng.uniform(0,6.283); x=rng.uniform(-8.5,8.5); y=rng.uniform(-5,5); l=rng.uniform(.8,2.6); ridge(x,y,x+l*math.cos(a),y+l*math.sin(a),rng.uniform(.16,.34),rng.uniform(.03,.09),rng.uniform(-.6,.6))
else:
    for k in range(9): a=-8.6+k*2.15+rng.uniform(-.6,.6); ridge(a+rng.uniform(-.8,.8),-9,a,9,rng.uniform(.5,1.1),rng.uniform(.35,.85),rng.uniform(-.7,.7))
    for k in range(7): a=rng.uniform(-8,8); b=rng.uniform(-6,6); ridge(a,b,a+rng.uniform(-3,3),b+rng.uniform(2,5),rng.uniform(.4,.7),rng.uniform(.15,.35),rng.uniform(-.5,.5))
def depth(x,y):   # towards who is inside
    z=np.zeros_like(x)
    for x0,y0,x1,y1,w,h,b in F:
        dx,dy=x1-x0,y1-y0; L=dx*dx+dy*dy; t=np.clip(((x-x0)*dx+(y-y0)*dy)/L,-.15,1.15); px=x0+dx*t-dy*b*.12*4*t*(1-t); py=y0+dy*t+dx*b*.12*4*t*(1-t); d=np.hypot(x-px,y-py)/w; z+=h*np.exp(-d*d*1.4)*ss(-.12,.22,t)*(1-ss(.78,1.12,t))
    z+=.55*(fbm(x*.23+3,y*.17+1,3)-.5)+.13*(fbm(x*.9+7,y*.6+2,3)-.5)-.0035*x*x
    return z
def at(x,y):
    z=depth(x,y); e=.05; zx=(depth(x+e,y)-depth(x-e,y))/(2*e); zy=(depth(x,y+e)-depth(x,y-e))/(2*e); n=np.stack([-zx,-zy,np.ones_like(zx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return np.stack([x,y,z],-1),n
# ---------- the two holes. negative inside
def hole(x,y):
    if kind!='eyes': return np.full_like(x,9.)
    R=9.
    r=np.full_like(x,R)
    for cx,cy,a,b,rot,sd in((-3.28,.16,2.62,2.20,.10,3.),(3.34,.24,2.55,2.24,-.07,11.)):
        u=(x-cx)*math.cos(rot)+(y-cy)*math.sin(rot); v=-(x-cx)*math.sin(rot)+(y-cy)*math.cos(rot); th=np.arctan2(v/b,u/a); w=.050*np.sin(2*th+sd)+.034*np.sin(3*th+sd*2.1)+.020*np.sin(5*th+sd*.7)+.012*np.sin(9*th+sd*1.9); q=(np.abs(u/a)**2.25+np.abs(v/b)**2.25)**(1/2.25); r=np.minimum(r,(q-1-w)*min(a,b))
    return r
# ---------- threads
P=[]; Rr=[]; N_=[]
def add(p,r):
    if len(p)<2: return
    P.append(p.astype(np.float32)); Rr.append(r.astype(np.float32)); N_.append(len(p))
def thread(k,along,n,half,L):
    # along 0: runs up and down (warp), 1: from side to side (weft)
    c=(k-(n-1)/2)*S; t=np.arange(-L/2,L/2,S/2.0); j=.16*S*(noise(t*1.7+k*3.1,np.full_like(t,k*.37))-.5)*2; x,y=(np.full_like(t,c)+j,t) if along==0 else (t,np.full_like(t,c)+j)
    phase=np.pi*(t/S-(0 if along==0 else .5)*0)+np.pi*k; wave=np.sin(phase+np.pi/2)*(1 if along==0 else -1); rad=S*.455*(.90+.24*(noise(t*.9+k*1.3,np.full_like(t,k*.71+5))-.35)+(.42 if rng.random()<.03 else 0)*np.exp(-((t-rng.uniform(-L/2,L/2))/.5)**2))
    h=hole(x,y); keep=h>(.02*rng.standard_normal()); base,nor=at(x,y); pos=base+nor*(wave*S*.36)[:,None]
    i=0; m=len(t)
    while i<m:
        if not keep[i]: i+=1; continue
        a=i
        while i<m and keep[i]: i+=1
        b=i; p=pos[a:b]; r=rad[a:b]
        if b-a<3: continue
        for end in(0,1):                       # an end that has been cut: it stands out a little, untwists, bends
            if (a>0 if end==0 else b<m):
                free=min(rng.exponential(.010+.034*float(ss(.35,.8,noise(np.array([ (p[0] if end==0 else p[-1])[0]*.9+3.]),np.array([(p[0] if end==0 else p[-1])[1]*.9+7.]))[0])))+.008,.15); q=max(2,int(free/(S/2))); e=p[0] if end==0 else p[-1]; g=e-(p[3] if end==0 and len(p)>3 else p[-4] if len(p)>3 else p[0]); g=g/ (np.linalg.norm(g)+1e-9); s=np.linspace(0,1,q+1)[1:,None]; cu=np.array([rng.normal(0,.35),rng.normal(-.22,.3),rng.normal(.1,.4)])*free; w=e+g*free*s*(1-.18*s)+cu*s**2; rr=np.linspace(r[0 if end==0 else -1],S*.16,q)
                if end==0: p=np.vstack([w[::-1],p]); r=np.concatenate([rr[::-1],r])
                else: p=np.vstack([p,w]); r=np.concatenate([r,rr])
        add(p,r)
nx=int(X/S); ny=int(Y/S)
for k in range(nx): thread(k,0,nx,X/2,Y)
for k in range(ny): thread(k,1,ny,Y/2,X)
# ---------- fluff: single fibres, most of them where it is cut
def fluff(n,near):
    m=0
    while m<n:
        x=rng.uniform(-X/2,X/2,4000); y=rng.uniform(-Y/2,Y/2,4000); h=hole(x,y); ok=(h>-.02)&(h<.10) if near else (h>.02); x,y=x[ok],y[ok]; b,no=at(x,y)
        for i in range(len(x)):
            if m>=n: break
            l=rng.uniform(.04,.17) if near else rng.uniform(.05,.20); d=rng.normal(0,1,3); d/=np.linalg.norm(d); d[2]=abs(d[2])*.6 if not near else d[2]*.5; c=rng.normal(0,1,3)*.7; s=np.linspace(0,1,7)[:,None]; add(b[i]+no[i]*S*.4+(d*s+c*s*s*.6)*l,np.linspace(.0021,.0011,7)); m+=1
if kind=='eyes': fluff(5200,True)
fluff(5200 if kind=='eyes' else 3000,False)
if kind=='plain':     # the hem at its lower end: turned over and sewn
    pass
print('threads',len(P),'points',sum(N_),flush=True)
# ---------- the scene
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
C=bpy.data.hair_curves.new('c'); C.add_curves(N_); V=np.concatenate(P); C.attributes['position'].data.foreach_set('vector',V.ravel()); at_r=C.attributes.get('radius') or C.attributes.new('radius','FLOAT','POINT'); at_r.data.foreach_set('value',np.concatenate(Rr))
dirt=ss(.42,.78,fbm(V[:,0]*.33+4,V[:,1]*.33+8,4)*.7+fbm(V[:,0]*1.6,V[:,1]*1.6+3,3)*.3); q=C.attributes.new('dirt','FLOAT','POINT'); q.data.foreach_set('value',dirt.astype(np.float32)); tone=np.repeat(rng.uniform(.86,1.08,len(P)),N_).astype(np.float32); q=C.attributes.new('tone','FLOAT','POINT'); q.data.foreach_set('value',tone)
ob=bpy.data.objects.new('cloth',C); sc.collection.objects.link(ob)
M=bpy.data.materials.new('m'); M.use_nodes=True; T=M.node_tree; T.nodes.clear(); N=T.nodes.new; o=N('ShaderNodeOutputMaterial'); mix=N('ShaderNodeMixShader'); mix.inputs[0].default_value=.40; D=N('ShaderNodeBsdfDiffuse'); Tr=N('ShaderNodeBsdfTranslucent')
aD=N('ShaderNodeAttribute'); aD.attribute_name='dirt'; aT=N('ShaderNodeAttribute'); aT.attribute_name='tone'; ma=N('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=-.42; ma.inputs[2].default_value=1.; mb=N('ShaderNodeMath'); mb.operation='MULTIPLY'; mc=N('ShaderNodeMath'); mc.operation='MULTIPLY'; mc.inputs[1].default_value=.66
L=T.links.new; L(aD.outputs['Fac'],ma.inputs[0]); L(ma.outputs[0],mb.inputs[0]); L(aT.outputs['Fac'],mb.inputs[1]); L(mb.outputs[0],mc.inputs[0]); L(mc.outputs[0],D.inputs['Color']); L(mc.outputs[0],Tr.inputs['Color']); L(D.outputs[0],mix.inputs[1]); L(Tr.outputs[0],mix.inputs[2]); L(mix.outputs[0],o.inputs['Surface']); C.materials.append(M)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co; dist=15.; co.location=(0,0,dist); cam.sensor_width=36; cam.lens=36*dist/VIEW[0]; cam.clip_end=200; cam.dof.use_dof=True; cam.dof.focus_distance=dist-.05; cam.dof.aperture_fstop=36*dist/VIEW[0]/10./.34*1.0  # blur of a few points where the cloth comes near
cam.dof.aperture_fstop=1.0; cam.lens=cam.lens
W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[1].default_value=0
def area(name,loc,target,size,power,size2=None):
    import mathutils
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.shape='RECTANGLE'; l.size=size; l.size_y=size2 or size; a=bpy.data.objects.new(name,l); a.location=loc; a.rotation_euler=(mathutils.Vector(target)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(a); a.visible_camera=False; return a
Ls={'a':[area('front',(3,-9,-26),(0,0,0),12,5200)],'b':[area('top',(-2,24,-9),(0,1,0),26,7600,7)],'c':[area('in',(1.5,-2.5,17),(0,0,0),14,1500),area('in2',(-9,7,9),(0,0,0),8,520)]}
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=4; sc.cycles_curves.shape='THICK'; sc.cycles_curves.subdivisions=1; sc.render.film_transparent=True; sc.render.resolution_x=WID; sc.render.resolution_y=round(WID*VIEW[1]/VIEW[0]); sc.render.resolution_percentage=100; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='16'
import time
for n in (sys.argv[5] if len(sys.argv)>5 else 'abc'):
    for k,v in Ls.items():
        for a in v: a.hide_render=k!=n
    t=time.time(); sc.render.filepath=f'{out}_{n}.png'; bpy.ops.render.render(write_still=True); print(n,round(time.time()-t,1),'s',flush=True)
