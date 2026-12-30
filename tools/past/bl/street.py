# the street before the arena in the rain (tools/novel/set.py), seen from where the two of them stood. all the shops are open, or all of them have closed
import sys,os,time,math; A=dict(a.split('=') for a in sys.argv[1:] if '=' in a); W_=[a for a in sys.argv[1:] if '=' not in a]; PW,PH,PS=int(A.get('w',1408)),int(A.get('h',640)),int(A.get('spp',48)); PO=os.environ.get('PAST_OUT','/home/claude/cut/bl/out/')
src=open('/home/claude/b4/tools/novel/set.py').read(); i=src.index("c=bpy.data.cameras.new('c')"); sys.argv=['set.py',str(PW),str(PH),str(PS),'/tmp/x']; exec(src[:i])
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit='VERTICAL'; c.angle=math.radians(38.6); co.location=(1.3,-1.6,.88); co.rotation_euler=(math.pi/2,0,math.radians(9.5)); c.clip_end=300
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=PS; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.04; cy.use_denoising=True; cy.max_bounces=5; cy.sample_clamp_indirect=4; sc.render.resolution_x=PW; sc.render.resolution_y=PH; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.render.threads_mode='FIXED'; sc.render.threads=2; bg.inputs['Strength'].default_value=.55
def go(n): sc.render.filepath=PO+n+'.exr'; t=time.time(); bpy.ops.render.render(write_still=True); print(n,round(time.time()-t,1),'s',flush=True)
import folks as Q; from long_ import tall,TINT,walks; import lib as Lb
# ---------- the two of them. she has white on, he the jacket; the umbrella is held more over her than over him
YAW=math.radians(99.5); AX=(-math.sin(math.radians(9.5)),math.cos(math.radians(9.5))); at=lambda d,s:(1.3+AX[0]*d+AX[1]*s,-1.6+AX[1]*d-AX[0]*s) # so far away, so far to the right
WHITE={'outfit_female_elegantsuit01':(.70,.69,.66,.8),'shoes_shoes03':(.05,.05,.05,.5),'hair_long01':.55}
def her(pose,d,s,yaw): m=Q.Man(1.65,Q.ok({Q.FEM:1,Q.YF+'averagemuscle-minweight':.6}),('outfit_female_elegantsuit01','hair_long01','shoes_shoes03')); return Q.stand(m,pose,at(d,s),yaw,WHITE)
def rests(m,R,h,look=0.,low=.06): Q.feet(m,R,h,(.0,0,-.075),(.02,0,.075)); m.turn(R,'Neck',Q.about([0,1,0],look*.4)); m.turn(R,'Head',Q.about([0,1,0],look*.6)); m.turn(R,'Head',Q.about([0,0,1],-low)); y=h[1]; m.reach(R,h,'Left',(.10,y-.06,-.13),(-.35,y+.15,-.50)); m.reach(R,h,'Right',(.12,y-.08,.10),(-.35,y+.15,.50)); return h
def holds(m,R,h): # the umbrella in the hand on her side
    Q.feet(m,R,h,(.0,0,-.10),(.03,0,.10)); Q.bend(m,R,.03); m.turn(R,'Neck',Q.about([0,1,0],.18)); m.turn(R,'Head',Q.about([0,1,0],.30)); m.turn(R,'Head',Q.about([0,0,1],-.16)); y=h[1]; m.reach(R,h,'Left',(.24,y+.36,-.22),(-.1,y+.05,-.55)); Q.fist(m,R,h,'Left'); m.reach(R,h,'Right',(-.02,y-.08,.27),(-.7,y+.2,.45)); return h
def key(d,s,warm=1.,cold=1.): # what falls on them from the shops, and from the lamp behind us
    x,y=at(d,s); a=at(d-2.6,s+2.4); Lb.lamp('AREA',(*a,2.7),70*warm,(1.,.76,.50),to=(x,y,1.0),shape=(1.6,1.0)); b=at(d-2.2,s-2.2); Lb.lamp('AREA',(*b,2.9),34*cold,(.62,.78,1.),to=(x,y,1.0),shape=(1.4,1.0)); c_=at(d+2.2,s+.8); Lb.lamp('AREA',(*c_,3.2),60*warm,(1.,.74,.46),to=(x,y,1.3),shape=(1.2,.6))
def pair():
    key(4.8,0)
    her(lambda m,R,h:rests(m,R,h,-.42,.02),4.75,-.30,YAW); m=tall(); Q.stand(m,holds,at(4.8,.25),YAW+math.radians(3),TINT); p=Q.stand.hand('Left'); Lb.umbrella((p[0],p[1],p[2]),(math.radians(-7),math.radians(-15),0),'#cfc6b2',R=.60,held=True)
def alone(d=5.2,s=-.10,yaw=None): her(lambda m,R,h:rests(m,R,h,.25,.16),d,s,yaw if yaw is not None else YAW+math.radians(38))
PEOPLE=[('outfit_male_elegantsuit01','hair_short04','shoes_shoes05',0),('outfit_male_casualsuit03','hair_short03','shoes_shoes02',0),('outfit_female_elegantsuit01','hair_bob01','shoes_shoes03',1)]
def passer(i,d,s,yaw,k=1.):
    o,hh,sh,f=PEOPLE[i%3]; m=Q.Man(1.62 if f else 1.74,Q.ok({Q.FEM if f else Q.MALE:1}),(o,hh,sh))
    def go_(m,R,h): h=walks(m,R,h,k*(.8 if f else .95)); m.reach(R,h,'Right',(.25,h[1]+.26,.16),(-.2,h[1]-.05,.6)); Q.fist(m,R,h,'Right'); m.turn(R,'Head',Q.about([0,0,1],-.14)); return h
    Q.stand(m,go_,at(d,s),yaw,{o:.35 if not f else (.10,.11,.15,.8),sh:.4,hh:.5}); p=Q.stand.hand('Right'); Lb.umbrella(p,(0,math.radians(10),yaw),('#15171c','#1c2430','#241c20')[i%3],R=.56,held=True)
if 'open' in W_: go('street_open')
def shut():
    for n in ('warmg','coolg','warm2','vlit','sg#c8362b','sg#2c6cc4','sg#1f9a62','sg#b33a86','sg#c98a24','sg#d0452c','red','po0','po1','po2','po3','po_'):
        m=M.get(n)
        if not m: continue
        p=[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; e=p.inputs['Emission Strength']; [m.node_tree.links.remove(k) for k in list(e.links)]; e.default_value=0. if n!='warm2' else .12
    m=mat('paper'); p=[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; p.inputs['Emission Strength'].default_value=.10; bg.inputs['Strength'].default_value=.30
    for o in sc.objects:
        if o.type=='LIGHT': o.data.energy*=.55

if 'open' in W_: go('street_open')
if 'pair' in W_: pair(); go('street_pair')
if 'wait' in W_: key(5.2,-.1); alone(); go('street_wait')
if 'shut' in W_: shut(); go('street_shut')
if 'late' in W_: shut(); key(5.2,-.1,.06,.9); alone(); go('street_late')
PASS={1:((0,4.3,-1.35,0,1.),(2,6.4,1.5,180,1.)),2:((1,4.1,1.25,180,-1.),(0,6.6,-1.9,0,-1.)),3:((0,3.7,.10,0,1.),(1,6.9,.95,180,1.))}
for _k in PASS: # they go by, past her and in front of her. n: the same, and nobody there
    for _n in ('','n'):
        if f'past{_k}{_n}' in W_: shut(); key(5.2,-.1,.06,.8); None if _n else alone(); [passer(i,d,s,math.radians(9.5+t),k) for i,d,s,t,k in PASS[_k]]; go(f'street_past{_k}{_n}')
if 'far' in W_: # he, a long way off, under the last lamp
    shut(); key(15.5,1.0,.5,1.2); m=tall(); Q.stand(m,lambda m,R,h:holds(m,R,h),at(15.5,1.0),YAW+math.pi,{'outfit_male_casualsuit05':.35,'shoes_shoes05':.3,'body':.35}); p=Q.stand.hand('Left'); Lb.umbrella(p,(math.radians(6),math.radians(8),0),'#cfc6b2',R=.60,held=True); go('street_far')
# ---------- the shops close one after the other, the far ones first. k: how many times it has clicked
SHOP=[(43,7),(36,6),(29.6,6),(23.6,5.4),(17.8,5.6),(12,5.4)]
def closing(k):
    dead={}
    for o in list(sc.objects):
        if o.type not in ('MESH','FONT') or not o.data.materials or not o.data.materials[0]: continue
        m=o.data.materials[0]; y=o.location.y
        if o.location.x>9 and (m.name in ('warmg','coolg','paper') or m.name.startswith('sg#')) and any(abs(y-a)<b/2 for a,b in SHOP[:{1:2,2:3,3:4}[k]]):
            if m.name not in dead: d=dead[m.name]=m.copy(); q=[n for n in d.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Emission Strength']; [d.node_tree.links.remove(l) for l in list(q.links)]; q.default_value=.1 if m.name=='paper' else 0.
            o.data.materials[0]=dead[m.name]
    [q for q in M['warm2'].node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0].inputs['Emission Strength'].default_value=(4.2,2.6,1.1,.45)[k]; bg.inputs['Strength'].default_value=.55-.07*k
    for o in sc.objects:
        if o.type=='LIGHT': o.data.energy*=1-.12*k
# ---------- water that hangs on things: many small drops in one mesh
def beads(P,N_,r,name='drops'):
    import numpy as np; n,m_=6,4; V=[];F=[]; g=np.random.default_rng(5)
    for p,q,k in zip(P,N_,r):
        q=Q.u(np.array(q,float)); a=Q.u(np.cross(q,[.3,.5,.8])); b=np.cross(q,a); i0=len(V); V.append(np.array(p)+q*k*.75)
        for j in range(1,m_+1):
            t=j/m_*math.pi/2; V+=[np.array(p)+q*k*.75*math.cos(t)+(a*math.cos(f)+b*math.sin(f))*k*math.sin(t) for f in np.arange(n)/n*2*math.pi]
        F+=[(i0,i0+1+f,i0+1+(f+1)%n) for f in range(n)]+[(i0+1+j*n+f,i0+1+(j+1)*n+f,i0+1+(j+1)*n+(f+1)%n) for j in range(m_-1) for f in range(n)]+[(i0+1+j*n+f,i0+1+(j+1)*n+(f+1)%n,i0+1+j*n+(f+1)%n) for j in range(m_-1) for f in range(n)]
    w=Lb.mat('water',(.9,.95,1.),.02,spec=.8); w.p.inputs['Transmission Weight'].default_value=1.; w.p.inputs['IOR'].default_value=1.33; return Lb.mesh(name,V,F,w)
def sleeves(): # so near, one sees how the cloth lies
    for k,m in Q.M.items():
        if k.startswith('outfit_female_elegantsuit01'): m.bump(m.noise(17,2,.5,.6,(1.,1.,.55)),.75,.014); m.bump(m.noise(55,3,.55),.35,.004)
def soak(): # his other shoulder, from behind
    import numpy as np; pair(); c_=np.array(Q.stand.hand('Right','Arm')); r=np.array([AX[1],-AX[0],0.]); g=np.random.default_rng(3)
    for k,m in Q.M.items():
        if not k.startswith('outfit_male_casualsuit05'): continue
        d=m.node('ShaderNodeVectorMath',operation='DOT_PRODUCT'); m.L(m.world(),d.inputs[0]); d.inputs[1].default_value=(*(r+np.array([0,0,.22])),); wet=m.ramp(m.math('ADD',d.outputs['Value'],m.math('MULTIPLY',m.noise(9,5,.6),.16)),*(float(c_@(r+np.array([0,0,.22])))+v for v in (-.085,-.03)))
        old=m.p.inputs['Base Color'].links[0].from_socket; m.color(m.mix(wet,old,m.mix(1.,old,(.30,.31,.34),'MULTIPLY'))); m.rough(m.math('SUBTRACT',.85,m.math('MULTIPLY',wet,.55)))
    P=[];N_=[]
    for o in sc.objects:
        if o.name.startswith('outfit_male_casualsuit05'):
            for v in o.data.vertices:
                p=np.array(v.co); l=(p-c_)@r
                if l>-.07 and p[2]>1.05 and v.normal.z>-.3: P.append(p); N_.append(np.array(v.normal))
    i=g.choice(len(P),min(len(P),420),replace=False); q=lambda n_:Q.u(np.cross(n_,g.normal(0,1,3)))*g.uniform(0,.012); beads([P[j]+q(N_[j]) for j in i],[N_[j] for j in i],g.uniform(.0012,.0040,len(i)))
    w=Q.M['water']
    for j in range(46): a=c_+r*g.uniform(-.30,.40)+np.array([*g.uniform(-.35,.35,2),g.uniform(-.10,.62)]); l=g.uniform(.012,.05); Lb.rod(a,a+np.array([.002,0,l]),.0011,w,6)
    x,y=at(3.42,.86); t=at(4.8,.36); co.location=(x,y,1.70); Lb.aim(co,(*t,1.60)); c.angle=math.radians(27); c.clip_start=.02; c.dof.use_dof=True; c.dof.focus_distance=1.36; c.dof.aperture_fstop=2.8; b=at(3.6,2.2); Lb.lamp('AREA',(*b,2.6),26,(1.,.74,.46),to=tuple(c_),shape=(.8,.8))
# ---------- the telephone before the arena. everything about it: to the right, away from us, up
def booth(what):
    import numpy as np; B=np.array([-1.95,7.0,0]); e=bpy.data.objects.new('booth',None); sc.collection.objects.link(e); th=math.radians(24); e.location=B; e.rotation_euler=(0,0,th); fw,rt=np.array([-math.sin(th),math.cos(th),0]),np.array([math.cos(th),math.sin(th),0]); W=lambda x,y,z:B+rt*x+fw*y+np.array([0,0,z]); O=[]
    al=Lb.mat('alu','#8b9499',.34,metal=.85); gl=Lb.mat('pane',(.9,.95,1.),.02); t=gl.node('ShaderNodeBsdfTransparent'); f=gl.node('ShaderNodeLayerWeight'); f.inputs[0].default_value=.25; x=gl.node('ShaderNodeMixShader'); gl.L(gl.math('ADD',gl.math('MULTIPLY',f.outputs[1],.35),.03),x.inputs[0]); gl.L(t.outputs[0],x.inputs[1]); gl.L(gl.p.outputs[0],x.inputs[2]); gl.L(x.outputs[0],gl.t.nodes['Material Output'].inputs['Surface']); gl.p.inputs['Metallic'].default_value=1.
    h=.46
    for a in (-1,1):
        for b in (-1,1): O.append(Lb.box((a*h-.024,b*h-.024,0),(a*h+.024,b*h+.024,2.12),al))
        O+=[Lb.box((a*h-.012,-h,z),(a*h+.012,h,z+.05),al) for z in (.10,1.02,2.02)]+[Lb.box((a*h-.004,-h,.15),(a*h+.004,h,2.02),gl)]
    O+=[Lb.box((-h,h-.012,z),(h,h+.012,z+.05),al) for z in (.10,1.02,2.02)]+[Lb.box((-h,h-.004,.15),(h,h+.004,2.02),gl),Lb.box((-h-.05,-h-.05,2.10),(h+.05,h+.05,2.16),al),Lb.box((-h,-h,0),(h,h,.035),Lb.mat('plate','#3b4044',.5,metal=.5))]
    O.append(Lb.box((-h-.05,-h-.05,2.16),(h+.05,h+.05,2.40),Lb.mat('fascia','#efe6cf',.5).glow(.95,'#ffe9c0'),.012)); O.append(Lb.box((-h-.07,-h-.07,2.40),(h+.07,h+.07,2.45),al)); ink_=Lb.mat('blue','#123a78',.5)
    for r_,pos in ((0,(0,-h-.056,2.275)),(math.pi/2,(h+.056,0,2.275))): k=text('공중전화',pos,.19,mat('tk','#143d80',.5),(math.pi/2,0,r_),.002); O.append(k)
    # what hangs in it: a grey one for cards, the receiver at its right
    g_=Lb.mat('tel','#6f7d86',.38,coat=.3); g_.times(g_.ramp(g_.noise(30,5,.6),.3,.75,.86,1.04)); dk=Lb.mat('teld','#14171a',.32); px,py,pz=-.02,h-.03,1.18
    O+=[Lb.box((px-.20,py-.15,pz),(px+.20,py,pz+.46),g_,.014),Lb.box((-h,py-.30,pz-.12),(h,py,pz-.09),al),Lb.box((px-.17,py-.156,pz+.32),(px+.02,py-.146,pz+.385),Lb.mat('lcd','#10160f',.15).glow(.10,'#8fae6a')),Lb.box((px-.17,py-.158,pz+.045),(px+.02,py-.148,pz+.075),dk)]
    O+=[Lb.box((px-.160+.053*i,py-.162,pz+.115+.042*j),(px-.122+.053*i,py-.146,pz+.145+.042*j),Lb.mat('keys','#7f8584',.45),.003) for i in range(3) for j in range(4)]+[text('*0#789456123'[i+3*j],(px-.141+.053*i,py-.1625,pz+.130+.042*j),.022,mat('tk','#143d80',.5),(math.pi/2,0,0),.0006) for i in range(3) for j in range(4)]
    O+=[Lb.box((px+.075,py-.185,pz+q),(px+.165,py-.148,pz+q+.045),dk,.006) for q in (.035,.365)]
    for o in O: o.parent=e
    def receiver(c_,al_,to):
        c_,al_,to=W(*c_),Q.u(rt*al_[0]+fw*al_[1]+np.array([0,0,al_[2]])),Q.u(rt*to[0]+fw*to[1]+np.array([0,0,to[2]])); Lb.wire([c_+al_*q-to*(.030-.9*q*q) for q in np.linspace(-.115,.115,13)],.0185,dk)
        for a in (-1,1): q=c_+al_*a*.112; Lb.rod(q-to*.018,q+to*.022,.032,dk,24); Lb.ball(q-to*.014,.032,dk,(1,1,1),20)
    def cord(a,b,k):
        P=np.array(Lb.sag(W(*a),W(*b),k,170)); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; q=np.cross(t,[1.,.2,0]); q/=np.linalg.norm(q,axis=1)[:,None]; f=np.cross(t,q); a_=np.arange(170)*1.15; Lb.wire(P+.0095*(np.cos(a_)[:,None]*q+np.sin(a_)[:,None]*f),.0028,Lb.mat('cord','#8d979c',.45,metal=.6))
    Lb.lamp('AREA',tuple(W(0,-.02,2.07)),19,(.86,.95,1.),to=tuple(W(0,0,0)),shape=(.55,.55)); O.append(Lb.box((-.25,-.25,2.085),(.25,.25,2.098),Lb.mat('tubes','#ffffff',.5).glow(9,'#e4f2ff'))); O[-1].parent=e
    m=Q.Man(1.65,Q.ok({Q.FEM:1,Q.YF+'averagemuscle-minweight':.6}),('outfit_female_elegantsuit01','hair_long01','shoes_shoes03')); yaw=math.radians(90)+th
    if what=='tel1': # she listens, and leans her head to it
        def pose(m,R,h_): Q.feet(m,R,h_,(-.03,0,-.07),(.07,0,.085)); m.turn(R,'Neck',Q.about([1,0,0],.13)); m.turn(R,'Head',Q.about([1,0,0],.17)); m.turn(R,'Head',Q.about([0,1,0],-.30)); m.reach(R,h_,'Right',(.085,1.415,.165),(.16,.95,.50)); Q.fist(m,R,h_,'Right',.7); m.reach(R,h_,'Left',(.30,1.22,-.02),(.0,.95,-.45)); return h_
        Q.stand(m,pose,tuple(W(-.02,-.10,.035)),yaw,WHITE); p=np.array(Q.stand.hand('Right'))-B; a=(float(p@rt),float(p@fw),float(p[2])); receiver((a[0]-.028,a[1]+.02,a[2]+.045),(.10,.34,-1),(-1,-.1,0)); cord((px+.12,py-.10,pz+.02),(a[0]-.02,a[1]+.05,a[2]-.075),.16)
        co.location=(.55,3.15,1.30); Lb.aim(co,(-1.18,7.4,1.78)); key(6.2,-2.6,.35,.5)
    else: # and hangs up. her hand stays on it a little longer
        def pose(m,R,h_): Q.feet(m,R,h_,(-.03,0,-.07),(.07,0,.085)); m.turn(R,'Head',Q.about([0,1,0],-.3)); m.reach(R,h_,'Right',(.335,1.372,.135),(-.02,1.02,.50)); Q.fist(m,R,h_,'Right',.8); return h_
        Q.stand(m,pose,tuple(W(-.02,-.20,.035)),yaw,WHITE); sleeves(); receiver((px+.12,py-.20,pz+.222),(0,0,1),(0,1,0)); cord((px+.17,py-.10,pz+.02),(px+.12,py-.20,pz+.09),.12)
        g=np.random.default_rng(8); n=620; P=[W(g.uniform(-h,h),h+.006,g.uniform(.9,2.0)) for _ in range(n)]+[W(h+.006,g.uniform(-h,h),g.uniform(.9,2.)) for _ in range(n)]; beads(P,[fw]*n+[rt]*n,g.uniform(.0014,.0052,2*n))
        co.location=tuple(W(-.30,-.03,1.47)); Lb.aim(co,tuple(W(.185,.24,1.382))); c.angle=math.radians(33); c.clip_start=.02; c.dof.use_dof=True; c.dof.focus_distance=.56; c.dof.aperture_fstop=3.2
# ---------- her letter, the one of the game (m/d/letter.webp), held in both hands. k: how far the ink has run
def note(k):
    import cv2,numpy as np; from PIL import Image
    a=np.asarray(Image.open('/home/claude/b4/m/d/letter.webp').convert('RGBA')).astype(np.float32)/255; a=a[:,:a.shape[1]//2]; a=cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC).clip(0,1); g=k/2; ink=a[...,1]*(1-g)**1.3+a[...,2]*1.9*g**.7; pa=a[...,:1]**2*np.array([.80,.765,.665],np.float32); i_=(ink*1.08).clip(0,1)[...,None]*.94; q=pa*(1-i_)+np.array([.028,.036,.105],np.float32)*(.5+.5*a[...,:1])*i_; q=np.where(q<.0031308,q*12.92,1.055*np.maximum(q,1e-6)**(1/2.4)-.055); f=f'/tmp/note{k}_{os.getpid()}.png'; Image.fromarray((q.clip(0,1)*255).astype(np.uint8)).save(f)
    m=Q.Man(1.65,Q.ok({Q.FEM:1,Q.YF+'averagemuscle-minweight':.6}),('outfit_female_elegantsuit01','hair_long01','shoes_shoes03')); yaw=YAW; c_,s_=math.cos(yaw),math.sin(yaw); o_=np.array([*at(5.2,-.1),0]); W=lambda x,y,z:o_+np.array([x*c_+z*s_,x*s_-z*c_,y])
    tw,cl=-.5,.5
    def pose(m,R,h):
        Q.feet(m,R,h,(.0,0,-.075),(.02,0,.075)); Q.bend(m,R,.06)
        for S,q in (('Left',-1),('Right',1)): m.reach(R,h,S,(.452,1.226,q*.146),(.12,.96,q*.48)); X=m.fk(R,h); d_=Q.u(X[Q.AT[S+'Hand']]-X[Q.AT[S+'ForeArm']]); m.turn(R,S+'Hand',Q.about(d_,q*tw)); Q.fist(m,R,h,S,cl)
        return h
    Q.stand(m,pose,at(5.2,-.1),yaw,{**WHITE,'body':(.92,.99,1.14)},skip=('hair_long01',)); sleeves(); [b.p.inputs['Roughness'].__setattr__('default_value',.24) for n_,b in Q.M.items() if n_.startswith('body')]
    E=np.array([.205,1.50,0]); C=np.array([.545,1.315,0]); n_=Q.u(E-C); up=Q.u(np.array([.9,.62,0])-n_*(np.array([.9,.62,0])@n_)); nu,nv=24,30; V=[];U_=[]
    for j in range(nv):
        for i in range(nu): u_,v_=i/(nu-1),j/(nv-1); x,y=(u_-.5)*.150,(v_-.5)*.206; z=-.010*(2*u_-1)**2+.0035*math.sin(u_*7+v_*4)+.003*math.sin(v_*9+u_*3)-.016*max(0,v_-.6)**2*6; V.append(W(*(C+up*y+n_*z+np.array([0,0,x])))); U_.append((u_,v_))
    P=Lb.Mat('note',(.8,.8,.8),.46); t=P.picture(f); P.color(t); th=P.node('ShaderNodeBsdfTranslucent'); P.L(t,th.inputs[0]); x=P.node('ShaderNodeMixShader'); x.inputs[0].default_value=.28; P.L(P.p.outputs[0],x.inputs[1]); P.L(th.outputs[0],x.inputs[2]); P.L(x.outputs[0],P.t.nodes['Material Output'].inputs['Surface']); Lb.mesh('note',V,[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)],P,uv=U_)
    Lb.lamp('AREA',tuple(W(-.4,2.3,-1.1)),34,(.70,.84,1.),to=tuple(W(*C)),shape=(.7,.5)); Lb.lamp('AREA',tuple(W(1.3,1.9,1.2)),6,(1.,.80,.58),to=tuple(W(*C)),shape=(.6,.4))
    co.location=tuple(W(*E)); Lb.aim(co,tuple(W(*(C+up*.004)))); c.angle=math.radians(35); c.clip_start=.02; c.dof.use_dof=True; c.dof.focus_distance=float(np.linalg.norm(E-C)); c.dof.aperture_fstop=6.3
if 'soak' in W_: soak(); go('street_soak')
for _k in range(3):
    if f'let{_k}' in W_: shut(); note(_k); go(f'street_let{_k}')
for _k in ('tel1','tel2'):
    if _k in W_: booth(_k); go('street_'+_k)
for _k in (1,2,3):
    if f's{_k}' in W_: closing(_k); key(5.2,-.1,1-.27*_k,1-.03*_k); alone(); go(f'street_s{_k}')
