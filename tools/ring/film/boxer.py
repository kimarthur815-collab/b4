# somebody with gloves on: the body, trunks that hang and swing as cloth does, gloves, boots. every point of every picture is worked out beforehand and played back
from sets import *
import ctypes as CT, struct as ST
CACHE='/home/claude/film/cache/'; os.makedirs(CACHE,exist_ok=True)
def play(o,P,name):
    """P: pictures x points x 3 in our space, one for every frame from 1 on"""
    P=bx(np.asarray(P)).astype('<f4'); f=CACHE+name+'.pc2'; open(f,'wb').write(b'POINTCACHE2\0'+ST.pack('<iiffi',1,P.shape[1],1.,1.,P.shape[0])+P.tobytes()); m=o.modifiers.new('play','MESH_CACHE'); m.cache_format='PC2'; m.filepath=f; m.frame_start=1; m.interpolation='NONE'; m.forward_axis='POS_Y'; m.up_axis='POS_Z'; m.play_mode='SCENE'; o.modifiers.move(len(o.modifiers)-1,0); return o
FIGHTER={'macrodetails/asian-male-young':1,'macrodetails/universal-male-young-maxmuscle-averageweight':1.,'torso/torso-vshape-incr':.35,'torso/torso-muscle-dorsi-incr':.7,'torso/torso-muscle-pectoral-incr':.4,'stomach/stomach-tone-incr':1.,'neck/neck-scale-horiz-incr':.25}
for q in 'lr': FIGHTER.update({f'armslegs/{q}-upperarm-muscle-incr':.5,f'armslegs/{q}-lowerarm-muscle-incr':.5,f'armslegs/{q}-upperleg-muscle-incr':.3,f'armslegs/{q}-lowerleg-muscle-incr':.4})
LIB=CT.CDLL('/home/claude/box/glove/glove.so'); PT=lambda a:a.ctypes.data_as(CT.c_void_p)
def glove_mesh(nu=112,fine=True):
    CUFF,IN,UP_,CY=-.092,.07,.72,.112; wy=lambda y:IN+(UP_-IN)*(y-CUFF)/(CY-CUFF); Vs=[];Fs=[];Ms=[];o=0
    for k,ws,n in((0,[0,.045,IN-2e-4,IN+2e-4]+[wy(y) for y in np.linspace(-.0905,.100,64)]+list(np.linspace(UP_,1,40)),nu),(1,list(np.linspace(0,.70,30))[:-1]+list(np.linspace(.70,1,16)),52)):
        w=np.array(ws,np.float32); N=(n+1)*len(w); P=np.zeros((N,3),np.float32); Q=np.zeros((N,3),np.float32); LIB.mesh(k,n,len(w)-1,PT(w),PT(P),PT(Q)); 
        for j in range(len(w)-1):
            for i in range(n): a=j*(n+1)+i; b=j*(n+1)+(i+1)%n if False else a+1; Fs.append((o+a,o+b,o+b+n+1,o+a+n+1)); y=P[a,1]; Ms.append(1 if k==0 and -.056<y<-.008 and np.hypot(P[a,0],P[a,2])>.02 and j>3 else 2 if k==0 and y<-.0835 else 0)
        Vs.append(P); o+=N
    return np.concatenate(Vs),Fs,np.array(Ms)
GV=None
def glove_at(V,side,wrist,y,z,s=1.):
    y=u(y); x=u(np.cross(y,z)); z=np.cross(x,y); return (V*[side,1,1])@np.stack([x,y,z])*s+wrist
class Boxer:
    def __init__(s,man,rate=48,skinm=None,trunk=.62,dye=.07,hair='hair_short04',sweat=.5,gs=1.,long_=.60,boot=.13):
        global GV
        s.m=man; s.rate=rate; s.F=[]; s.gs=gs; s.long=long_; s.name='b%d'%id(s); 
        if GV is None: GV=glove_mesh()
        s.mats={'body':skinm or skin(sweat=sweat)}; s.hairs=[n for n in man.parts if n.startswith('hair')]
        for n in man.parts:
            if n=='body': continue
            k=Mat(n,.05,.5); t=man.parts[n]['tex']; im=k.image(TX+t)
            if n.startswith('hair'): k.L(im.outputs['Alpha'],k.p.inputs['Alpha']); g=k.node('ShaderNodeRGBToBW'); k.L(im.outputs[0],g.inputs[0]); k.grey(k.math('MULTIPLY',g.outputs[0],k.ramp(k.noise(260,3,.6,0,(1,1,.10)),.35,.70,.02,.17))); k.p.inputs['Specular IOR Level'].default_value=.12; k.rough(k.ramp(k.noise(240,3,.6,0,(1,1,.12)),.3,.7,.42,.85)); k.bump(k.noise(230,4,.65,0,(1,1,.10)),.9,.006)
            else: g=k.node('ShaderNodeRGBToBW'); k.L(im.outputs[0],g.inputs[0]); k.grey(k.math('MULTIPLY',g.outputs[0],boot))
            s.mats[n]=k
        s.trunk=trunk; s.dye=dye; b=np.unique(G0['body'][0]); 
        # no hands inside the gloves
        hand=man.W[:,[AT[q+f] for q in('Left','Right') for f in('Hand','F1','F2','F3','T1','T2','T3')]].sum(1)>.45; hid=np.zeros(len(man.V),bool); hid[hand]=True
        for n in man.parts:
            h=man.parts[n].get('hide')
            if h is not None and not n.startswith('hair'): hid[h if h.dtype!=np.uint8 else np.nonzero(h[:len(hid)])[0]]=True
        s.hid=hid; s.gz={}
        for q in('Left','Right'):
            k=q[0]; X=man.X0; J=lambda n:np.mean(man.V[SK['joints'][n]],0); y=u(J('finger3-1.%s____head'%k)-X[AT[q+'Hand']]); t=u(J('finger2-1.%s____head'%k)-J('finger5-1.%s____head'%k)); x=-t if q=='Right' else t; s.gz[q]=u(np.cross(x,y))
    def add(s,R,h,move=None,fist=None):
        s.F.append((R.copy(),np.array(h,float),move,fist or {}))
    def stage(s,tag,cloth=True,quality=6,show_from=1):
        """puts him on the stage and lets the cloth fall. pictures: the ones added so far"""
        m=s.m; n=len(s.F); s.o={}; P={k:np.zeros((n,len(m.parts[k]['V']),3),np.float32) for k in m.parts}; T=m.V; G={q:np.zeros((n,len(GV[0]),3),np.float32) for q in('Left','Right')}
        X0=m.X0; size=m.V[:,1].max()/1.73; TV,TF,TW,top,hem=trunks(m,s.long); yy=TV[:,1]
        q=dict(V=TV,W=TW); m.parts['trunks']=q; P['trunks']=np.zeros((n,len(TV),3),np.float32)
        for i,(R,h,mv,fist) in enumerate(s.F):
            X=m.fk(R,h); M=lambda A:A if mv is None else A@mv[0].T+mv[1]
            for k_ in P: P[k_][i]=M(m.skin_(R,X,k_))
            for q_ in G:
                w=X[AT[q_+'Hand']]; ar=u(w-X[AT[q_+'ForeArm']]); f=fist.get(q_); y_=u(ar*(1-f[1])+u(f[0])*f[1]) if f else ar; z_=R[AT[q_+'Hand']]@s.gz[q_]; A=glove_at(GV[0],1 if q_=='Right' else -1,w,y_,z_,s.gs); G[q_][i]=M(A)
        del m.parts['trunks']; s.P=P
        for k_ in P:
            if k_=='trunks': continue
            q=m.parts[k_]; F_=q['F']; FT_=q['FT']
            if k_=='body': kp=~s.hid[F_].any(1); F_=F_[kp]; FT_=FT_[kp]
            o=mesh(tag+k_,P[k_][0],F_,s.mats[k_],uv=(q['T'],FT_,F_)); play(o,P[k_],tag+k_); s.o[k_]=o
            if k_=='body': d=o.modifiers.new('s','SUBSURF'); d.levels=0; d.render_levels=1
        lea=[leather(s.dye),Mat('strap',.62,.6),Mat('hem',.02,.5)]
        for q_ in G:
            o=mesh(tag+q_,G[q_][0],GV[1] if q_=='Right' else [f[::-1] for f in GV[1]],None); 
            for l in lea: o.data.materials.append(l.m)
            o.data.polygons.foreach_set('material_index',GV[2].astype(np.int32)); play(o,G[q_],tag+q_); s.o[q_]=o
        if not cloth: return s
        t=mesh(tag+'trunks',P['trunks'][0],TF,satin(s.trunk)); t.data.materials.append(satin(.04).m); band=yy[TF].mean(1)>top-.040*size; t.data.polygons.foreach_set('material_index',band.astype(np.int32)); play(t,P['trunks'],tag+'trunks'); s.o['trunks']=t
        if cloth:
            g=t.vertex_groups.new(name='pin'); w=np.clip(1-(top-yy-.040*size)/.012,0,1); 
            for v in range(len(yy)):
                if w[v]>0: g.add([v],float(w[v]),'REPLACE')
            b=s.o['body']; co=b.modifiers.new('hit','COLLISION'); b.collision.thickness_outer=.004; b.collision.cloth_friction=6; b.modifiers.move(b.modifiers.find('hit'),1); cl=t.modifiers.new('cloth','CLOTH'); S=cl.settings; S.quality=quality; S.mass=.16; S.air_damping=1.2; S.tension_stiffness=22; S.compression_stiffness=12; S.shear_stiffness=6; S.bending_stiffness=.35; S.tension_damping=4; S.compression_damping=4; S.shear_damping=3; S.vertex_group_mass='pin'; S.pin_stiffness=1; S.time_scale=24./s.rate; cl.collision_settings.distance_min=.004; cl.collision_settings.collision_quality=3; cl.collision_settings.use_self_collision=False; cl.point_cache.frame_start=1; cl.point_cache.frame_end=n
        so=t.modifiers.new('th','SOLIDIFY'); so.thickness=.0012; sm=t.modifiers.new('sm','SUBSURF'); sm.levels=0; sm.render_levels=1; return s
def trunks(m,long_=.60):
    """cut out of the tights that lie over the body, with a straight band and a straight hem, wide below"""
    from scipy.spatial import cKDTree
    size=m.V[:,1].max()/1.73; X0=m.X0; hip=X0[AT['LeftUpLeg']][1]; knee=X0[AT['LeftLeg']][1]; top=hip+.120*size; hem=mix_(hip,knee,long_); F=G0['helper-tights'][0]; c=m.V[F].mean(1); F=F[(c[:,1]<top+.12*size)&(c[:,1]>hem-.12*size)&(np.abs(c[:,2])<.30*size)]; idx=np.unique(F); ma=-np.ones(len(m.V),int); ma[idx]=np.arange(len(idx)); F=ma[F]; P=m.V[idx]; W=m.W[idx]
    b=bmesh.new(); vs=[b.verts.new(p) for p in P]; 
    for f in F:
        q=list(dict.fromkeys(f)); 
        if len(q)>2:
            try: b.faces.new([vs[i] for i in q])
            except ValueError: pass
    for y,out,inn in((top,True,False),(top-.040*size,False,False),(hem,False,True)): bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],dist=1e-5,plane_co=(0,y,0),plane_no=(0,1,0),clear_outer=out,clear_inner=inn)
    b.verts.ensure_lookup_table(); b.verts.index_update(); V=np.array([v.co[:] for v in b.verts]); F=[[v.index for v in f.verts] for f in b.faces]; b.free(); d,i=cKDTree(P).query(V,k=3); w=1/np.maximum(d,1e-5); w/=w.sum(1,keepdims=True); W=np.einsum('nk,nkb->nb',w,W[i]); F4=[]
    V,F,W=finer(V,F,W); V,F,W=finer(V,F,W); N=normals(V,F); band=top-.040*size; k=np.clip((band-V[:,1])/(band-hem),0,1); side=np.sign(V[:,2]); a0=X0[AT['LeftUpLeg']]; cz=side*abs(a0[2]); mid=np.exp(-(V[:,2]/(.045*size))**2); d=np.c_[V[:,0]-a0[0],np.zeros(len(V)),V[:,2]-cz]; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); a=np.arctan2(d[:,2],d[:,0]); out=(.005+.038*k**.75)*size*(1+.32*np.sin(a*6+side*1.3)*k)*(1-.45*mid*k**.5); kk=np.clip(k*1.8,0,1)[:,None]; V=V+(N*(1-kk)+d*kk)*out[:,None]
    # cloth goes straight over what is hollow: smoothed behind and in front, where the legs have not begun yet
    crotch=X0[AT['LeftUpLeg']][1]-.085*size; w=(sst_(crotch-.03*size,crotch+.03*size,V[:,1])*(1-sst_(band-.02*size,band,V[:,1])))[:,None]; nb=[set() for _ in range(len(V))]
    for f in F:
        for i in range(4): nb[f[i]].add(f[i-1]); nb[f[i-1]].add(f[i])
    L=np.array([list(x)+[i]*(6-len(x)) if len(x)<=6 else list(x)[:6] for i,x in enumerate(nb)]); V0_=V.copy()
    for _ in range(60): V=V*(1-w*.6)+V[L].mean(1)*w*.6
    out2=np.c_[V[:,0]-a0[0],np.zeros(len(V)),V[:,2]*.3]; out2/=np.maximum(np.linalg.norm(out2,axis=1,keepdims=True),1e-6); V+=out2*w*.016*size
    return V,F,W,top,hem
def sst_(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix_(a,b,t): return a+(b-a)*t
def normals(V,F): n=np.zeros_like(V); f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); [np.add.at(n,F[:,i],f) for i in range(F.shape[1])]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def finer(V,F,W):
    """every four-cornered piece becomes four"""
    E={}; V=list(V); W=list(W); out=[]
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in E: E[k]=len(V); V.append((V[a]+V[b])/2); W.append((W[a]+W[b])/2)
        return E[k]
    for f in F:
        f=[int(i) for i in f]; f=list(dict.fromkeys(f)); c=len(V); V.append(np.mean([V[i] for i in f],0)); W.append(np.mean([W[i] for i in f],0)); m=[mid(f[i],f[(i+1)%len(f)]) for i in range(len(f))]
        for i in range(len(f)): out.append((f[i],m[i],c,m[i-1]))
    return np.array(V),np.array(out),np.array(W)
def step_to(f):
    s=bpy.context.scene; 
    for i in range(s.frame_current if s.frame_current<=f else 1,f+1): s.frame_set(i)
