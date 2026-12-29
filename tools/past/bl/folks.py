# the people in the stories, dressed and put into a posture. their own space: x ahead, y up, z to the right, feet at 0
from lib import *
_s=open('/home/claude/film/man.py').read().replace("import bvh as BV","BV=None"); exec(_s)
TX='/home/claude/cut/bl/tx/'
YM='macrodetails/universal-male-young-'; MALE='macrodetails/asian-male-young'; FEM='macrodetails/asian-female-young'; YF='macrodetails/universal-female-young-'
ok=lambda d:{k:v for k,v in d.items() if os.path.exists(TG+k.replace('/','_')+'.pack')}
class Kid: # the little one of the game, on the same strings as the others
    def __init__(s,tall=1.06):
        import base64
        J=json.load(open('/home/claude/b4/m/d/girl.json')); B=base64.b64decode(J['data']); f=J['figs']['girl']; n=f['n']; v=np.frombuffer(B,np.uint8,n*24,f['v']).reshape(n,24); P=v[:,0:6].copy().view(np.uint16).reshape(n,3)/65535.*np.array(f['sp'])+np.array(f['lo']); s.K=tall/P[:,1].max(); s.V=P*s.K; s.names=f['bones']; ib=np.array(f['ibm']).reshape(-1,3,4); s.X1=np.array([-m[:,:3].T@m[:,3] for m in ib])*s.K
        uv=v[:,8:12].copy().view(np.uint16)/65535.; lay=v[:,6:8].copy().view(np.uint16)[:,0]>0; o,c=f['l'][0]; I=np.frombuffer(B,np.uint16,c,o).reshape(-1,3).astype(int); W1=np.zeros((n,len(s.names)),np.float32); [np.add.at(W1,(np.arange(n),v[:,16+q]),v[:,20+q]/255.) for q in range(4)]
        s.X0=np.zeros((len(BONES),3)); s.W=np.zeros((n,len(BONES)),np.float32); par=f['par']
        for i,b in enumerate(BONES):
            k=b.replace('ForeArm2','ForeArm'); 
            if k in s.names: s.X0[i]=s.X1[s.names.index(k)]
            else: s.X0[i]=s.X0[PAR[i]]
        for i,b in enumerate(s.names):
            q=b; j=i
            while q not in AT: j=par[j]; q=s.names[j]
            s.W[:,AT[q]]+=W1[:,i]
        s.W/=np.maximum(s.W.sum(1,keepdims=True),1e-9); s.parts={'kid':dict(F=I,V=s.V,W=s.W,T=uv,lay=lay)}
    fk=Man.fk; skin_=Man.skin_; rest=Man.rest; reach=Man.reach; turn=Man.turn
KIDS={}
def bare(tex,shirt=None,name='plain06.jpg'): # the shirt without what is printed on it. shirt: its colour
    import cv2,shutil; a=cv2.imread(TX+tex).astype(np.float32); k=a.shape[0]/600; [a.__setitem__((slice(int(y0*k),int(y1*k)),slice(int(x0*k),int(x1*k))),a[int(20*k),int(560*k)]) for x0,y0,x1,y1 in ((116,66,178,102),(264,70,376,124),(438,90,452,108))]
    if shirt: a[:int(256*k)]*=np.array(shirt[::-1],np.float32)
    cv2.imwrite(TX+name,a.clip(0,255).astype(np.uint8),[1,95]); shutil.copy(TX+tex.replace('.jpg','_normal.jpg'),TX+name.replace('.jpg','_normal.jpg')); return name
def cloth(n,tex,tint=(1,1,1),rough=.85):
    if tex=='outfit_male_casualsuit06.jpg': tex=bare(tex)
    m=Mat(n,(.5,.5,.5),rough,sheen=.15); m.color(m.mix(1.,m.picture(TX+tex),tint,'MULTIPLY')); nm=TX+tex.rsplit('.',1)[0]+'_normal.jpg'
    if os.path.exists(nm): q=m.node('ShaderNodeNormalMap'); q.inputs[0].default_value=1.; m.L(m.picture(nm,raw=True),q.inputs[1]); m.L(q.outputs[0],m.p.inputs['Normal'])
    return m
def hair(n,tex,tint=(.35,.30,.28)):
    m=Mat(n,(.03,.025,.022),.5); im=m.node('ShaderNodeTexImage'); im.image=bpy.data.images.load(TX+tex,check_existing=True); m.L(m.coord('UV'),im.inputs[0]); m.L(im.outputs['Alpha'],m.p.inputs['Alpha']); m.L(m.mix(1.,im.outputs[0],tint,'MULTIPLY'),m.p.inputs['Base Color']); return m
def facets(q): # corners of triangles: places and pictures
    F=np.asarray(q['F']); T=np.asarray(q.get('FT',q['F']))
    if F.shape[1]==4: F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); T=np.concatenate([T[:,[0,1,2]],T[:,[0,2,3]]])
    k=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); return F[k],T[k]
def stand(m,pose,at,yaw,tint={},parent=None,scale=(1,1,1),skip=(),dark=1.,keep=None):
    """pose(m,R,h) turns the bones of him and gives back where the hips are. at: x, y, height of the ground. yaw: which way he looks, 0 is to the right, a quarter is away from us"""
    R,h=m.rest(); h=h+np.array([0,-.012,0]); q=pose(m,R,h); h=h if q is None else q; X=m.fk(R,h); c,s_=math.cos(yaw),math.sin(yaw); O=[]; lowest=min(m.skin_(R,X,k)[np.unique(q['F'])][:,1].min() for k,q in m.parts.items() if not k.startswith('hair') and not (k=='body' and any(n.startswith('shoes') for n in m.parts))); at=(*at,0) if len(at)==2 else at; hid=np.zeros(len(m.V),bool)
    for n,q in m.parts.items():
        d=q.get('hide')
        if d is not None and not n.startswith('hair'): hid[d if d.dtype!=np.uint8 else np.nonzero(d[:len(hid)])[0]]=True
    if any(n.startswith('shoes') for n in m.parts): hid|=m.W[:,[AT[a+b] for a in ('Left','Right') for b in ('Foot','ToeBase')]].sum(1)>.6
    for n,q in m.parts.items():
        if n in skip: continue
        P=m.skin_(R,X,n); P=P-np.array([0,lowest,0]); P=P*np.array([scale[0],scale[2],scale[1]]); V=np.c_[P[:,0]*c+P[:,2]*s_+at[0],P[:,0]*s_-P[:,2]*c+at[1],P[:,1]+at[2]]; F,T=facets(q)
        if n=='body': k=~hid[F].any(1); F,T=F[k],T[k]
        if keep is not None and n=='kid': k=keep(m,F); F,T=F[k],T[k]
        jobs=[(F,T,None)] if n!='kid' else [(F[q['lay'][F[:,0]]==l],T[q['lay'][F[:,0]]==l],l) for l in (False,True)]
        for F_,T_,l in jobs:
            if not len(F_): continue
            u,inv=np.unique(F_,return_inverse=True); me=bpy.data.meshes.new(n); me.from_pydata(V[u].tolist(),[],inv.reshape(-1,3).tolist()); L=me.uv_layers.new(name='UVMap'); t=np.asarray(q['T'])[T_]; t=np.c_[t.reshape(-1,2)[:,0],(1-t.reshape(-1,2)[:,1]) if n=='kid' else t.reshape(-1,2)[:,1]]; L.data.foreach_set('uv',t.astype(np.float32).ravel()); me.update(); me.shade_smooth(); o=link(bpy.data.objects.new(n,me)); O.append(o); k=tint.get(n,tint.get('*',(1,1,1))); k=(k,)*3 if np.isscalar(k) else k; k=tuple(v*dark for v in k) if len(k)==3 else k
            key=f'{n}{l}{k}'
            if key not in M:
                if len(k)==4: g=Mat(key,k[:3],k[3],sheen=.2); g.times(g.ramp(g.noise(9,5,.6),.3,.75,.78,1.05)); g.bump(g.noise(420,2,.5),.10,.001); M[key]=g # one plain colour, and how rough it is
                elif n=='kid': g=Mat(key,(.5,.5,.5),.38,coat=.25); g.color(g.mix(1.,g.picture(TEX+('girl_mon_14.webp' if l else 'girl_mon_13.webp')),tuple(v*1.9 for v in k),'MULTIPLY')); M[key]=g
                elif n=='body': g=Mat(key,(.5,.5,.5),.5); g.color(g.mix(1.,g.picture(TX+'skin_young_asian_male_bare.jpg'),tuple(v*.8 for v in k),'MULTIPLY')); M[key]=g
                elif n.startswith('hair') and 'hat' not in n: M[key]=hair(key,q['tex'],tuple(.32*v for v in k))
                elif q.get('tex'): M[key]=cloth(key,q['tex'],k,.45 if n.startswith('shoes') else .85)
                else: M[key]=Mat(key,tuple(.05*v for v in k),.5)
            me.materials.append(M[key].m)

    stand.hand=lambda S,b='Hand':(lambda p:(p[0]*c+p[2]*s_+at[0],p[0]*s_-p[2]*c+at[1],p[1]-lowest+at[2]))(X[AT[S+b]]); return O
def bend(m,R,a,bones=('Spine','Spine1','Spine2')): [m.turn(R,b,about([0,0,1],-a/len(bones))) for b in bones] # forward
def feet(m,R,h,l,r,pole=2.): # where the two feet are: ahead, height, to the side
    y=m.X0[AT['LeftFoot']][1]
    for S,q,t in (('Left',-1,l),('Right',1,r)): m.reach(R,h,S,(t[0],y+t[1],t[2]),(pole,h[1]*.55,t[2]*1.3),leg=True); m.turn(R,S+'Foot',arc(R[AT[S+'Foot']]@(m.X0[AT[S+'ToeBase']]-m.X0[AT[S+'Foot']]),(.14,-.06+(t[3] if len(t)>3 else 0),q*.02)))
def fist(m,R,h,S,k=.9):
    if S+'F1' not in AT or isinstance(m,Kid): return
    q=-1 if S=='Left' else 1; X=m.fk(R,h); y=u(X[AT[S+'F1']]-X[AT[S+'Hand']]); t=u(X[AT[S+'T1']]-X[AT[S+'F1']]); t=u(t-y*(t@y)); [m.turn(R,S+b,about(t,q*v*k)) for b,v in (('F1',.9),('F2',1.3),('F3',.9))]
# ---------- somebody who boxes: trunks out of the old films, gloves of three balls and a cuff
def _old():
    import types; g=types.ModuleType('man'); g.__dict__.update({k:v for k,v in globals().items() if not k.startswith('__')}); sys.modules['man']=g; sys.path.insert(0,'/home/claude/film'); s=open('/home/claude/film/boxer.py').read().replace("LIB=CT.CDLL('/home/claude/box/glove/glove.so')","LIB=None"); d={}; exec(compile(s,'boxer','exec'),d); return d
_B={}
FIGHT={MALE:1,YM+'maxmuscle-averageweight':1.,'torso/torso-vshape-incr':.35,'torso/torso-muscle-dorsi-incr':.6,'torso/torso-muscle-pectoral-incr':.4,'neck/neck-scale-horiz-incr':.25}
for _q in 'lr': FIGHT.update({f'armslegs/{_q}-upperarm-muscle-incr':.5,f'armslegs/{_q}-lowerarm-muscle-incr':.5,f'armslegs/{_q}-upperleg-muscle-incr':.3})
def fighter(tall=1.78,hair_='hair_short04',shape=None):
    if not _B: _B.update(_old())
    m=Man(tall,ok(shape or FIGHT),(hair_,'shoes_shoes06') if hair_ else ('shoes_shoes06',)); r=_B['trunks'](m,.55); V,F,W=r[0],r[1],r[2]; F=np.array([list(f)+[f[-1]]*(4-len(f)) for f in F]) if any(len(f)!=4 for f in F) else np.array(F); m.add('trunks',F,F,V,W,np.zeros((len(V),2))); return m
def glove(p,dirn,up_,side,col): # p: the wrist, dirn: where the knuckles are, up_: the back of the hand
    m=mat('glove'+col,col,.40,coat=.22); m.times(m.ramp(m.noise(16,6,.62),.3,.75,.66,1.08)); m.rough(m.ramp(m.noise(22,6,.6),.3,.7,.30,.58)); m.bump(m.math('ADD',m.noise(38,7,.72),m.math('MULTIPLY',m.noise(320,3,.6),.25)),.55,.0045); w=mat('cuff','#e8e2d4',.7); w.times(w.ramp(w.noise(30,5,.6),.3,.75,.80,1.03)); w.bump(w.noise(60,5,.7),.3,.002); d=Vector(u(dirn)); a=Vector(u(up_)); s=d.cross(a).normalized(); a=s.cross(d).normalized(); M3=Matrix((s,d,a)).transposed(); O=[]
    for c,r,q in (((0,.105,0),.080,(1.,1.12,.92)),((0,.050,-.012),.062,(1.,1.1,.9)),((-.062*side,.075,-.028),.034,(.9,1.7,.95))): o=ball((0,0,0),r,m,(1,1,1),28); o.scale=q; o.rotation_euler=M3.to_euler(); o.location=Vector(p)+M3@Vector(c); O.append(o)
    O.append(rod(Vector(p)-d*.065,Vector(p)+d*.030,.052,w)); return O
def boxes(m,pose,at,yaw,col='#a3161a',trunk=(.62,.60,.56,.6),shoes=.35,**k): # like stand(), with gloves on
    hand=m.W[:,[AT[a+b] for a in ('Left','Right') for b in ('Hand','F1','F2','F3','T1','T2','T3')]].sum(1)>.45; b=m.parts['body']; keep_=b['F']; b['F']=keep_[~hand[keep_].any(1)]; ft=b['FT']; b['FT']=ft[~hand[keep_].any(1)]; O=stand(m,pose,at,yaw,{'trunks':trunk,'shoes_shoes06':shoes,**k.pop('tint',{})},**k); b['F'],b['FT']=keep_,ft
    for S,q in (('Left',-1),('Right',1)): w,e=np.array(stand.hand(S)),np.array(stand.hand(S,'ForeArm')); d=u(w-e); O+=glove(w-d*.01,d,(0,0,1) if abs(d[2])<.8 else (math.cos(yaw)*-1,math.sin(yaw)*-1,.2),-q,col)
    return O
