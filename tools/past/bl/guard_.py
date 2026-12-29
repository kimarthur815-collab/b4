# the watchman's story, and the gambler's: what else there is to see. guard_.py picture:lamps …
from park import *; from folks import *; from long_ import cries,creeps,stick,walks,tall
import long_ as LG
RED='#a3161a'; BLUE_='#1d3a86'
def dad(): return fighter(1.79,'hair_short01')
# ---------- the hospital: he comes running down the corridor in what he had on
def ward(what):
    fresh(w,h,spp); stuff(); W=1.45; H=2.7; L=15.; wl=mat('mint',(.50,.58,.53),.55); wl.times(wl.ramp(wl.noise(2.,6,.6),.3,.75,.86,1.04)); up=mat('lime',(.74,.74,.70),.75); up.times(up.ramp(up.noise(1.6,6,.6),.3,.75,.9,1.03)); fl=mat('lino',(.34,.36,.33),.16); fl.times(fl.ramp(fl.noise(1.3,6,.6),.3,.75,.80,1.05)); fl.rough(fl.ramp(fl.noise(2.6,6,.65),.35,.72,.10,.30)); dr=mat('door',(.55,.60,.56),.4); wd=mat('rail',(.22,.13,.07),.4); wh=mat('white')
    box((-W,-3,-.1),(W,L,0),fl); box((-W-.1,-3,H),(W+.1,L,H+.1),up)
    for s in (-1,1):
        box((s*W if s>0 else -W-.1,-3,0),(W+.1 if s>0 else -W,L,1.15),wl); box((s*W if s>0 else -W-.1,-3,1.15),(W+.1 if s>0 else -W,L,H),up); box((s*W-.035,-3,.90),(s*W+.035,L,1.0),wd,.01)
        for y in (3.4,7.2,11.0):
            y+=.9*(s>0); box((s*W-.03,y-.52,0),(s*W+.03,y+.52,2.12),dr,.01); box((s*W-.045,y-.60,0),(s*W+.045,y-.52,2.2),wh); box((s*W-.045,y+.52,0),(s*W+.045,y+.60,2.2),wh); box((s*W-.045,y-.6,2.12),(s*W+.045,y+.6,2.2),wh); box((s*W-.036,y-.22,1.25),(s*W+.036,y+.22,1.85),Mat('pane',(.8,.85,.8),.3).glow(.5,(1.,.92,.75)))
    box((-W,L-.1,0),(W,L,H),up)
    for s in (-1,1): box((min(0,s*1.0),L-.16,0),(max(0,s*1.0),L-.10,2.15),dr,.01); lathe([(0,0),(.19,0),(.19,.02)],Mat('eye_','#fff2d8',.4).glow(9,'#ffe6bc'),32,(s*.48,L-.19,1.52),(N,0,0))
    box((-.62,L-.22,2.27),(.62,L-.12,2.60),Mat('sg','#0f6b46',.4).glow(.55,'#0f8b5a')); words('분만실',.235,Mat('sgt','#ffffff',.4).glow(3.2,'#ffffff'),(0,L-.225,2.43))
    for y in (1.2,5.0,8.8,12.6): box((-.62,y-.10,H-.05),(.62,y+.10,H-.005),Mat('tb','#ffffff',.4).glow(4.5,(1.,.97,.88))); lamp('AREA',(0,y,H-.08),32,(1.,.96,.86),to=(0,y,0),shape=(1.2,.2))
    for x,y0 in ((-W+.24,5.3),): [box((x-.20,y0+k*.02,.42),(x+.20,y0+1.7,.46),wd,.01) for k in (0,)]; [box((x-.18,y0+q,0),(x+.18,y0+q+.05,.42),mat('steel_')) for q in (.1,1.55)]
    if what=='run': # both feet off the ground nearly, the gloves going
        def r(m,R,h): h=h+np.array([.02,-.02,0]); feet(m,R,h,(.46,.16,-.09,.02),(-.52,.34,.09,-.12)); bend(m,R,.24); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(-.24,y-.34,-.30),(-.75,y-.22,-.55)); m.reach(R,h,'Right',(.40,y-.02,.20),(.05,y-.55,.50)); return h
        boxes(dad(),r,(.50,4.5),N+.04,RED,(.60,.58,.54,.6)); lamp('AREA',(1.0,1.0,2.4),16,(1.,.95,.85),to=(.4,4.4,1.),shape=(.8,.4)); eye((0,-.2,1.05),(0,6,1.02),38.6)
    if what=='hold': # it lies along his arm, its head in the crook of the elbow and turned to him: a small cap and a blanket is all there is of it
        def r(m,R,h): bend(m,R,.10); m.turn(R,'Neck',about([0,0,1],-.30)); m.turn(R,'Head',about([0,0,1],-.40)); m.turn(R,'Head',about([0,1,0],.30)); m.reach(R,h,'Left',(.300,1.130,-.030),(-.10,.95,-.90)); m.reach(R,h,'Right',(.335,1.085,.200),(-.10,.85,.90)); return h
        newborn(boxes(dad(),r,(.0,2.05),-N,RED,(.60,.58,.54,.6))); lamp('AREA',(1.25,.75,1.95),15,(1.,.90,.74),to=(0,1.8,1.25),shape=(.9,1.1)); lamp('AREA',(-1.2,2.8,2.1),16,(.80,.92,1.),to=(0,2,1.3),shape=(.5,1.)); c=eye((-.12,.36,1.42),(.0,2.0,1.235),24.5); c.data.dof.use_dof=True; c.data.dof.focus_distance=1.42; c.data.dof.aperture_fstop=3.2
def newborn(O): # the blanket falls over it by itself (cloth), and over the arms that hold it
    L_=lambda x,y,z: np.array([-z,2.05-x,y]); nk,ft=L_(.225,1.272,-.095),L_(.262,1.200,.240); d=u(nk-ft); up=np.array([0,0,1.]); side=u(np.cross(d,up)); up=np.cross(side,d); ln=np.linalg.norm(nk-ft)
    c=mat('linen',(.80,.76,.69),.95,sheen=.35); wv=c.noise(260,3,.6); c.bump(wv,.16,.0012); n,k=64,60; V=[]
    for i in range(k):
        v=i/(k-1); g=(max(0,1-abs(2*v-1)**3.4))**.45; r=(.046+.036*math.sin(math.pi*min(1,.18+v*.72)))*g
        for q in range(n): a=q/n*2*math.pi; V.append(ft+d*(v*ln)+side*(r*1.05*math.cos(a))+up*(r*.92*math.sin(a)))
    body=mesh('wrap',V,[(i*n+q,(i+1)*n+q,(i+1)*n+(q+1)%n,i*n+(q+1)%n) for i in range(k-1) for q in range(n)],c); H=nk+d*.050+up*.004; hd=ball(H,.0585,mat('babe',(.66,.36,.27),.5),(1,1,1),32)
    ball(H+side*.057+up*.004-u(d+up*.18-side*.12)*.034,.0135,mat('babe',(.66,.36,.27),.5),(.62,.5,1.1),16); kn=mat('knit',(.84,.66,.30),.95,sheen=.4); tc=kn.coord('Object'); 
    for ax,sc in (('X',150),('Z',118)): w_=kn.node('ShaderNodeTexWave'); w_.inputs['Scale'].default_value=sc/6.283; w_.bands_direction=ax; kn.L(tc,w_.inputs['Vector']); w2=w_ if ax=='X' else w2; w1=w_
    kn.bump(kn.math('ADD',w2.outputs[1],w1.outputs[1]),.30,.0014); cr=u(d+up*.18-side*.12); ro=Vector(cr).to_track_quat('Z','Y').to_euler()
    P=[(r*1.12,z*1.12) for r,z in ((.0005,.0590),(.020,.0572),(.038,.0500),(.0500,.0370),(.0572,.018),(.0590,-.004),(.0628,-.006),(.0648,-.015),(.0630,-.026),(.0560,-.029))]; cap=lathe(P,kn,64,tuple(H),tuple(ro)); ball(H+cr*.074,.0145,kn,(1,1,1),20)
    # the blanket: laid over it, a little longer on our side
    nx,ny=84,84; x0,x1,S=-.052,ln+.050,.325; V=[]; U_=[]; R_=lambda a:max(.030,(.046+.036*math.sin(math.pi*min(1,max(0,.18+(1-a/ln)*.72))))*max(0,1-abs(2*min(1,max(0,a/ln))-1)**3.4)**.45,.060*math.exp(-(max(0,a)/.06)**2))+.009
    for j in range(ny+1):
        for i in range(nx+1): a,t=x0+(x1-x0)*i/nx,S*j/ny; r=R_(a); f=min(t/r,1.75); l=max(0,t-r*1.75); V.append(nk-d*a+side*(-math.cos(f)*r*1.05+l*math.sin(f))+up*(math.sin(f)*r*.95+l*math.cos(f)+.004*math.sin(a*41+t*13)*min(1,l*30))); U_.append((i/nx,j/ny))
    F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; bl=mat('blank',(.82,.79,.72),.95,sheen=.35); bl.bump(bl.noise(230,3,.6),.18,.0014); sp=bl.node('ShaderNodeSeparateXYZ'); bl.L(bl.coord('UV'),sp.inputs[0]); ln_=lambda a,b_: bl.math('MULTIPLY',bl.ramp(sp.outputs[1],a-.004,a+.004),bl.ramp(sp.outputs[1],b_-.004,b_+.004,1,0)); bl.color(bl.mix(bl.math('ADD',ln_(.885,.915),ln_(.935,.946)),(.82,.79,.72),(.36,.52,.62))); o=mesh('blank',V,F,bl,uv=U_); sc=bpy.context.scene
    g_=o.vertex_groups.new(name='tuck'); g_.add([i for i in range(nx-9)],1.,'REPLACE'); g_.add([nx+1+i for i in range(nx-9)],.6,'REPLACE')
    for q in [body,hd,cap,*O]: q.modifiers.new('hit','COLLISION'); q.collision.thickness_outer=.004; q.collision.use_culling=False; q.collision.cloth_friction=18
    m=o.modifiers.new('cloth','CLOTH'); st=m.settings; st.quality=5; st.mass=.16; st.air_damping=2.; st.tension_stiffness=12; st.compression_stiffness=12; st.shear_stiffness=4; st.bending_stiffness=.12; st.vertex_group_mass='tuck'; st.pin_stiffness=2.; m.collision_settings.distance_min=.004; m.collision_settings.collision_quality=2; sc.frame_start=1; sc.frame_end=60; m.point_cache.frame_start=1; m.point_cache.frame_end=60
    for f in range(1,46): sc.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=[tuple(v.co) for v in e.data.vertices]; o.modifiers.clear(); [o.data.vertices[i].__setattr__('co',v) for i,v in enumerate(q)]; o.data.update(); t=o.modifiers.new('thick','SOLIDIFY'); t.thickness=.0035; sb=o.modifiers.new('sub','SUBSURF'); sb.levels=sb.render_levels=2
    for q in [body,hd,cap,*O]: q.modifiers.clear()
# ---------- a day with sun: she has her raincoat on all the same
def yard(what):
    fresh(w,h,spp); stuff(); s=bpy.context.scene; n=s.world.node_tree; L=n.links.new; bg=n.nodes['Background']; tc=n.nodes.new('ShaderNodeTexCoord'); sp=n.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); r=n.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.80,.86,.92,1); e[1].position=.55; e[1].color=(.10,.30,.72,1); q=n.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=2.2; q.inputs['Detail'].default_value=8; mp=n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.); L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],q.inputs['Vector']); rr=n.nodes.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position=.50; rr.color_ramp.elements[1].position=.68; L(q.outputs[0],rr.inputs[0]); mx=n.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; L(rr.outputs[0],mx.inputs[0]); L(r.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(1.05,1.05,1.05,1); L(sp.outputs[2],r.inputs[0]); L(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.9
    l=bpy.data.lights.new('sun','SUN'); l.energy=4.2; l.color=(1.,.90,.72); l.angle=.01; o=link(bpy.data.objects.new('sun',l)); o.rotation_euler=(math.radians(52),math.radians(-8),math.radians(-52)); GROUP.setdefault('base',[]).append((o,0))
    g=mat('ground',(.30,.29,.27),.8); g.color(g.mix(1.,(.62,.60,.56),g.picture(TEX+'col_6.webp',2.2),'MULTIPLY')); d=g.math('ADD',g.noise(.9,3,.5),0.); wet=g.ramp(g.noise(.62,3,.45),.50,.545); g.rough(g.ramp(wet,0,1,.85,.02)); k=g.ramp(wet,0,.6,1,.0); g.bump(g.math('MULTIPLY',g.noise(30,8,.7),k),.4,.012); box((-14,-4,-.1),(14,16,0),g); pool=Mat('pool',(.030,.045,.050),.015,spec=.8); V=[(.95*math.cos(a)*(1+.12*math.sin(3*a+1)+.06*math.sin(5*a)),.52*math.sin(a)*(1+.10*math.sin(2*a)),0) for a in np.linspace(0,6.283,60,endpoint=False)]; p_=mesh('pool',V+[(0,0,0)],[(i,(i+1)%60,60) for i in range(60)],pool,smooth=False); p_.location=(.12,4.45,.004)
    wl=mat('brick',(.42,.20,.13),.85); br=wl.node('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=3.2; br.inputs['Color1'].default_value=(.42,.17,.10,1); br.inputs['Color2'].default_value=(.32,.13,.08,1); br.inputs['Mortar'].default_value=(.42,.40,.37,1); br.inputs['Mortar Size'].default_value=.016; x=wl.node('ShaderNodeSeparateXYZ'); wl.L(wl.world(),x.inputs[0]); c=wl.node('ShaderNodeCombineXYZ'); wl.L(x.outputs[0],c.inputs[0]); wl.L(x.outputs[2],c.inputs[1]); wl.L(c.outputs[0],br.inputs['Vector']); wl.color(wl.mix(wl.ramp(wl.noise(2.,6,.6),.35,.75,0,.5),br.outputs[0],(.20,.12,.09))); box((-14,7.4,0),(2.6,7.6,1.55),wl); box((-14,7.32,1.55),(2.6,7.68,1.64),mat('conc')); box((4.2,7.4,0),(14,7.6,1.55),wl); box((4.2,7.32,1.55),(14,7.68,1.64),mat('conc'))
    ga=mat('gate',(.05,.20,.24),.45); [box((x_,7.42,.05),(x_+.76,7.52,1.75),ga,.01) for x_ in (2.64,3.42)]; [box((x_+.07,7.40,z0),(x_+.69,7.43,z1),mat('gate2',(.04,.16,.19),.45),.008) for x_ in (2.64,3.42) for z0,z1 in ((.15,.75),(.85,1.6))]
    hs=mat('plast',(.72,.66,.54),.85); hs.times(hs.ramp(hs.noise(1.5,6,.6),.3,.75,.8,1.02)); rf=mat('roof',(.16,.22,.30),.6); [box((a,10,0),(b,14,t),hs) for a,b,t in ((-12.,-6.5,3.3),(-4.8,1.4,2.9),(3.8,11.,3.6))]; [mesh('roof',[(a-.4,9.6,t),(b+.4,9.6,t),(b+.4,14.4,t),(a-.4,14.4,t),(a-.1,12,t+1.1),(b+.1,12,t+1.1)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],rf,smooth=False) for a,b,t in ((-12.,-6.5,3.3),(-4.8,1.4,2.9),(3.8,11.,3.6))]
    [box((x_,9.95,1.7),(x_+.9,10.02,2.5),mat('glas',(.05,.08,.10),.05)) for x_ in (-3.6,-1.2,5.2,7.6)]; tr=mat('bark',(.10,.07,.05),.9); rod((-5.6,8.6,0),(-5.5,8.6,3.0),.13,tr); lf=mat('leaf',(.10,.22,.04),.6); lf.times(lf.ramp(lf.noise(5.,4,.6),.3,.75,.55,1.35)); g_=np.random.default_rng(3); VL=[]
    for i in range(5200): u_=g_.integers(14); a=g_.normal(0,1,3); a=a/np.linalg.norm(a)*g_.uniform(.2,1.)**.45; K_=np.array([math.sin(u_*2.4)*1.15,math.cos(u_*1.7)*.7,math.sin(u_*3.9+1)*.75]); c_=np.array([-5.5,8.7,3.9])+K_+a*.72; q_=g_.normal(0,1,3); q_/=np.linalg.norm(q_); b_=np.cross(q_,[.3,.5,.8]); b_/=np.linalg.norm(b_); r_=g_.uniform(.045,.085); VL+=[c_+q_*r_,c_+b_*r_*.55,c_-q_*r_,c_-b_*r_*.55]
    mesh('lf',VL,[(i*4,i*4+1,i*4+2,i*4+3) for i in range(5200)],lf,smooth=False)
    rod((-1.9,8.3,0),(-1.9,8.3,2.3),.03,mat('steel_')); rod((2.2,8.3,0),(2.2,8.3,2.3),.03,mat('steel_')); wire(sag((-1.9,8.3,2.25),(2.2,8.3,2.25),.06),.006,mat('white')); [mesh('sheet',[(a,8.3+.03*math.sin(i*1.3+a),2.2-.95*j/8) if False else (a+b*i/10,8.3+.05*math.sin(i*1.1+a*3)*j/8,2.20-t*j/8) for j in range(9) for i in range(11)],[(j*11+i,j*11+i+1,(j+1)*11+i+1,(j+1)*11+i) for j in range(8) for i in range(10)],Mat('sheet',c_,.9)) for a,b,t,c_ in ((-1.6,1.25,.95,(.86,.86,.84)),(-.2,.55,.6,(.62,.20,.16)),(.55,1.3,.9,(.72,.80,.88)))]
    def jump(m,R,h): bend(m,R,-.02); y=m.X0[AT['LeftArm']][1]; feet(m,R,h,(.07,.05,-.075,-.02),(-.10,.12,.075,-.10)); m.reach(R,h,'Left',(.06,y+.05,-.36),(-.05,y-.06,-.40)); m.reach(R,h,'Right',(.04,y+.10,.36),(-.05,y-.04,.40)); return h
    def land(m,R,h): h=h+np.array([0,-.075,0]); feet(m,R,h,(.02,0,-.09),(.06,0,.09)); bend(m,R,.30); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(-.02,y-.04,-.34),(-.1,y-.15,-.4)); m.reach(R,h,'Right',(.02,y-.02,.34),(-.1,y-.15,.4)); return h
    up=what=='jump'; stand(Kid(),jump if up else land,(.18,4.45,.30 if up else 0),math.radians(196 if up else 170));
    if not up: # the water goes up all round
        wt=mat('drop',(.80,.86,.90),.05,spec=.8); g2=np.random.default_rng(5)
        for i in range(230): a=g2.uniform(0,6.283); t=g2.uniform(.1,1.); r=.16+.62*t*g2.uniform(.6,1.15); z=1.15*t*(1-t)*4*.25*g2.uniform(.4,1.3)+.01; ball((.18+r*math.cos(a),4.45+r*.8*math.sin(a),z),g2.uniform(.004,.015),wt,(1,1,g2.uniform(1,1.9)),8)
    m=Man(1.80,ok({MALE:1,YM+'averagemuscle-averageweight':1.}),('outfit_male_casualsuit06','hair_short01','shoes_shoes05'))
    def watch(m,R,h): feet(m,R,h,(0,0,-.13),(.04,0,.14)); bend(m,R,.12); m.turn(R,'Head',about([0,0,1],-.30)); y=h[1]; m.reach(R,h,'Left',(-.02,y+.08,-.20),(-.42,y+.22,-.55)); m.reach(R,h,'Right',(-.02,y+.08,.20),(-.42,y+.22,.55)); return h
    stand(m,watch,(-1.55,5.2),math.radians(-24)); eye((0,-.35,.86),fov=38.6)
# ---------- before the match: a room with lockers, and a promise
def room(what):
    fresh(w,h,spp); stuff(); Y=6.0; pl=mat('plr',(.44,.46,.42),.8); pl.times(pl.ramp(pl.noise(1.5,7,.62),.3,.75,.72,1.04)); lo=mat('lor',(.16,.27,.25),.5); lo.times(lo.ramp(lo.noise(2.5,7,.65),.3,.75,.7,1.05)); fl=mat('flr',(.26,.24,.21),.45); fl.times(fl.ramp(fl.noise(1.7,7,.62),.3,.75,.7,1.05)); fl.rough(fl.ramp(fl.noise(1.9,6,.6),.35,.7,.22,.6))
    box((-7,-3,-.1),(7,Y,0),fl); box((-7,Y,0),(7,Y+.1,1.2),lo); box((-7,Y,1.2),(7,Y+.1,3.2),pl); box((-7,-3,3.0),(7,Y,3.1),pl); st=mat('lock',(.30,.36,.38),.4); st.times(st.ramp(st.noise(3,7,.65),.3,.7,.65,1.08)); dk=mat('slot',(.03,.03,.03),.7)
    for i in range(8):
        a=-5.4+i*.46; box((a+.01,Y-.50,.10),(a+.45,Y-.02,1.95),st,.006); [box((a+.12,Y-.506,1.62+k*.05),(a+.34,Y-.498,1.635+k*.05),dk) for k in range(4)]; box((a+.36,Y-.525,1.0),(a+.39,Y-.50,1.10),mat('steel_'))
    fresh_poster(( .62,Y-.004,1.88)); be=mat('bench',(.30,.18,.09),.45); [box((-1.9,4.30+k*.13,.43),(2.2,4.41+k*.13,.47),be,.008) for k in range(3)]; [box((a,4.32,0),(a+.05,4.66,.43),mat('steel_')) for a in (-1.6,1.85)]
    tw=mat('towel',(.80,.78,.72),.95); box((1.25,4.30,.47),(1.62,4.62,.53),tw,.02); lathe([(0,0),(.13,0),(.155,.27),(.145,.27),(.12,.02),(0,.02)],mat('bucket',(.10,.22,.40),.4),32,(1.95,3.95,0)); lathe([(.02,0),(.03,-.02),(.21,-.15),(.205,-.155),(.02,-.03)],mat('shade',(.05,.14,.10),.35,coat=.4),40,(-.05,4.4,2.62)); wire([(-.05,4.4,2.62),(-.05,4.4,3.0)],.006,dk); b=ball((-.05,4.4,2.50),.045,Mat('blb','#fff0cc').glow(60,'#ffe2a8')); b.visible_shadow=False; lamp('POINT',(-.05,4.4,2.46),165,(1.,.80,.52),.05); lamp('AREA',(3.5,.5,2.6),12,(.7,.85,1.),to=(0,4.5,.8),shape=(2,1))
    m=dad(); S=.47 # he sits, bent down to her
    def sits(m,R,h): h=np.array([-.02,S+.115,0]); feet(m,R,h,(.42,0,-.17),(.36,0,.17),3.); bend(m,R,.50); m.turn(R,'Neck',about([0,0,1],-.02)); m.turn(R,'Head',about([0,0,1],-.12)); m.reach(R,h,'Right',(.56,.86,.02),(.1,.72,.55)); m.reach(R,h,'Left',(.30,.62,-.20),(-.1,.8,-.6)); return h
    boxes(m,sits,(-.62,4.45),0.,RED,(.60,.58,.54,.6)); k=Kid()
    def gives(m,R,h): feet(m,R,h,(0,0,-.055),(.02,0,.055)); m.turn(R,'Head',about([0,0,1],.16)); m.reach(R,h,'Left',(.30,.80,-.01),(.0,.62,-.35)); m.reach(R,h,'Right',(.03,.42,.16),(-.3,.6,.35)); return h
    stand(k,gives,(.36,4.42),math.pi); eye((-.12,.55,.95),(-.12,4.5,.95),34.)
def fresh_poster(p,W=.72,H=1.02): # for the match of that evening
    x,y,z=p; box((x-W/2,y-.004,z-H/2),(x+W/2,y,z+H/2),mat('pap',(.74,.68,.55),.8)); rd=mat('prr',(.55,.05,.04),.7); bk=mat('prk',(.03,.03,.035),.7); words('신인왕전',.135,bk,(x,y-.006,z+H*.38)); words('결승',.33,rd,(x,y-.006,z+H*.15)); box((x-W*.40,y-.0055,z-.025),(x+W*.40,y-.004,z-.012),bk); words('오늘 밤 7시',.090,bk,(x,y-.006,z-.115))
    for s in (-1,1): ball((x+s*.12,y+.002,z-.30),.075,rd if s<0 else mat('prb',(.05,.12,.40),.7),(1.15,.10,1.),24); box((x+s*.12-.05,y-.007,z-.415),(x+s*.12+.05,y-.004,z-.365),mat('pap2',(.9,.88,.8),.8))
# ---------- the ring: from the passage where the telephone is
def ring_(x,y,z=1.0,HW=2.9,lit=1.,crowd=True,floor_=(.44,.50,.56)):
    cn=mat('canvas',floor_,.85); cn.times(cn.ramp(cn.noise(1.2,7,.62),.3,.75,.78,1.04)); box((x-HW-.4,y-HW-.4,z-.06),(x+HW+.4,y+HW+.4,z),cn,.02); sk=mat('skirt',(.06,.10,.24),.9); box((x-HW-.36,y-HW-.36,0),(x+HW+.36,y+HW+.36,z-.06),sk); rp=[mat('rp0',(.70,.08,.07),.5),mat('rp1',(.80,.78,.74),.5),mat('rp2',(.08,.16,.55),.5)]
    for sx in (-1,1):
        for sy in (-1,1): rod((x+sx*(HW+.12),y+sy*(HW+.12),z-.05),(x+sx*(HW+.12),y+sy*(HW+.12),z+1.42),.045,mat('steel_')); box((x+sx*HW-.09,y+sy*HW-.09,z+.22),(x+sx*HW+.09,y+sy*HW+.09,z+1.34),rp[0] if sx*sy>0 else rp[2],.04)
    for i,q in enumerate((.42,.72,1.02,1.30)):
        for a,b in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))): wire(sag((x+a[0]*HW,y+a[1]*HW,z+q),(x+b[0]*HW,y+b[1]*HW,z+q),.035),.018,rp[(i+1)%3 if i<3 else 0])
def hall2(dark=1.): box((-16,-6,-.1),(16,26,0),mat('hf',(.05,.05,.055),.5)); box((-16,20,0),(16,20.2,9),mat('hw',(.05,.05,.06),.9)); [box((s*13-.1,-6,0),(s*13+.1,20,9),mat('hw')) for s in (-1,1)]
def truss(x,y,z,power,group='base',HW=2.6): # the lamps over the ring
    st=mat('truss',(.10,.10,.11),.5,metal=.5)
    for s in (-1,1): rod((x-HW,y+s*HW*.6,z+.25),(x+HW,y+s*HW*.6,z+.25),.035,st)
    for s in (-1,1):
        for k in range(4): q=x-HW*.75+k*HW*.5; lathe([(.05,.20),(.14,.02),(.15,0),(.13,.01),(.04,.17)],st,24,(q,y+s*HW*.6,z)); b=ball((q,y+s*HW*.6,z+.03),.085,Mat('hl','#fffaf0').glow(85,'#fff2dc'),(1,1,.5),20); b.visible_shadow=False; b.visible_diffuse=False; GROUP.setdefault(group,[]).append((b,0)); lamp('SPOT',(q,y+s*HW*.6,z),power,(1.,.95,.86),.08,to=(x+(q-x)*.5,y-s*.3,1.),spot=math.radians(66),blend=.7,group=group)
def heads(n,x0,x1,y0,y1,z=1.2,seed=1): # the people, only their outlines
    g=np.random.default_rng(seed); m=mat('crowd',(.10,.09,.085),.9)
    for i in range(n): x=g.uniform(x0,x1); y=g.uniform(y0,y1); q=z+.10*g.normal()+.16*(y-y0)/max(.1,y1-y0)*3; ball((x,y,q),.105,m,(1,1,1.2),12); ball((x,y+.02,q-.36),.21,m,(1.05,.75,1.15),12)
def call(what): # the bell has rung, and out here the telephone rings
    fresh(w,h,spp); stuff(); hall2(); ring_(-.9,12.2,1.0); truss(-.9,12.2,5.2,1100); heads(130,-8,8,15.8,19,1.5); heads(26,-7,7,7.9,8.6,1.05,2); fz=mat('pas',(.26,.27,.26),.75); fz.times(fz.ramp(fz.noise(1.6,7,.62),.3,.75,.7,1.05)); box((1.02,-3,0),(1.2,5.2,3.),fz); box((1.02,4.9,0),(9,5.2,3.6),fz); box((-9,4.9,0),(-2.3,5.2,3.6),fz); box((-2.3,4.9,2.55),(1.02,5.2,3.6),fz); box((-6,-3,2.75),(1.2,5.0,2.9),fz)
    ph=mat('phone',(.50,.035,.028),.22,coat=.6); dk=mat('phd',(.02,.02,.022),.35); x,y,z=.98,2.05,1.36 # on the wall at our right, a red one
    box((x-.10,y-.16,z-.26),(x+.02,y+.16,z+.20),ph,.02); lathe([(0,.0),(.082,.0),(.086,.012),(.030,.016),(0,.016)],mat('dial',(.78,.77,.72),.35),36,(x-.105,y,z-.06),(0,-N,0)); [ball((x-.118,y+.055*math.cos(a),z-.06+.055*math.sin(a)),.011,dk,(.4,1,1),12) for a in np.linspace(.6,6.0,10)]
    def receiver(c_,al,to): # al: from the one end to the other, to: where one speaks into it
        c_,al,to=np.array(c_,float),u(np.array(al,float)),u(np.array(to,float)); wire([c_+al*q-to*(.030-.9*q*q) for q in np.linspace(-.115,.115,13)],.0185,dk)
        for s in (-1,1): q=c_+al*s*.112; rod(q-to*.018,q+to*.022,.032,dk,24); ball(q-to*.014,.032,dk,(1,1,1),20)
    def cord(a,b,k): # coiled
        P=np.array(sag(a,b,k,150)); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; e=np.cross(t,[1.,.2,0]); e/=np.linalg.norm(e,axis=1)[:,None]; f=np.cross(t,e); a_=np.arange(150)*1.15; wire(P+.0105*(np.cos(a_)[:,None]*e+np.sin(a_)[:,None]*f),.0032,dk)
    if what=='call': receiver((x-.135,y,z+.165),(0,1,0),(0,0,-1)); cord((x-.13,y-.13,z+.13),(x-.05,y+.02,z-.25),.16)
    if what=='call2': receiver((x-.15,y-.10,z-.47),(.05,.20,1),(-1,0,0)); cord((x-.05,y+.02,z-.25),(x-.145,y-.075,z-.355),.05) # let go of
    lamp('SPOT',(-.35,.75,2.55),62,(1.,.86,.66),.05,to=(x-.05,y,z-.05),spot=math.radians(44),blend=.6); lamp('AREA',(-1.2,-.5,2.4),5,(.7,.85,1.),to=(.6,2.5,1.2),shape=(1.5,.4)); d_=dad()
    def slack(m,R,h): feet(m,R,h,(0,0,-.14),(.03,0,.14)); bend(m,R,.10); m.turn(R,'Neck',about([0,1,0],.4)); m.turn(R,'Head',about([0,1,0],.5)); m.reach(R,h,'Left',(.24,1.12,-.20),(-.3,1.1,-.6)); m.reach(R,h,'Right',(.06,h[1]-.06,.31),(-.6,1.2,.6)); return h
    if what=='call': boxes(d_,slack,(-1.9,11.4,1.0),math.radians(-58),RED,(.60,.58,.54,.6))
    if what=='call1': # he has come out to it as he was
        ax,ay=.46,2.16
        def hears(m,R,h): feet(m,R,h,(-.04,0,-.13),(.05,0,.13)); bend(m,R,.16); m.turn(R,'Neck',about([0,0,1],-.16)); m.turn(R,'Head',about([0,0,1],-.20)); m.reach(R,h,'Right',(.165,1.405,.215),(.10,.92,.62)); m.reach(R,h,'Left',(.10,.98,-.27),(-.3,1.0,-.6)); return h
        boxes(d_,hears,(ax,ay),0.,RED,(.60,.58,.54,.6)); receiver((ax+.135,ay-.115,1.545),(.42,0,-1),(-.3,1,0)); cord((x-.05,y+.02,z-.25),(ax+.185,ay-.115,1.43),.20)
        lamp('AREA',(-.5,3.6,2.4),16,(.75,.88,1.),to=(ax,ay,1.4),shape=(.5,.8))
    boxes(fighter(1.86,None),lambda m,R,h:slack(m,R,h),(.7,13.2,1.0),math.radians(200),BLUE_,(.05,.06,.10,.6))
    rod((-.62,5.6,0),(-.62,5.6,.74),.03,mat('steel_')); c=eye((-.42,.10,1.30),(.30,4.2,1.33),38.6); c.data.dof.use_dof=True; c.data.dof.focus_distance=2.35; c.data.dof.aperture_fstop=2.8
# ---------- since then: every night
def round_(what):
    site_scene(False); m=Man(1.79,ok({MALE:1,YM+'averagemuscle-averageweight':1.}),('outfit_male_elegantsuit01','hair_short01','shoes_shoes05')); d,s,k={'g1':(5.2,-1.05,1.),'g2':(6.6,-.55,-1.),'g3':(9.6,-1.9,-1.),'g4':(9.6,-1.9,-1.)}[what]
    def goes(m,R,h): h=walks(m,R,h,.62*k); bend(m,R,.06); m.reach(R,h,'Right',(.34,h[1]+.20,.22),(-.25,h[1]+.10,.6)); fist(m,R,h,'Right'); return h
    stand(m,goes,(s,d),N-.12,{'outfit_male_elegantsuit01':(.30,.42,.62),'shoes_shoes05':.3}); p=np.array(stand.hand('Right')); X,Y_,Z_=p; cap=mat('cap',(.02,.035,.07),.6); H=np.array(stand.hand('Left','F1')) if False else None; bpy.context.view_layer.update()
    hd=[o for o in bpy.data.objects if o.name.startswith('hair')][-1]; V=np.array([(o_.co)[:] for o_ in hd.data.vertices]); c0=V.mean(0); top=V[:,2].max(); lathe([(0,.075),(.085,.070),(.125,.030),(.118,.0),(.108,-.035),(.104,-.04)],cap,32,(c0[0],c0[1],top-.045)); rod((X-.01,Y_+.02,Z_+.01),(X+.02,Y_+.24,Z_+.005),.022,mat('phd',(.02,.02,.022),.35)); b=ball((X+.021,Y_+.245,Z_+.005),.020,Mat('bl','#fff6dc').glow(120,'#fff2cc'),(1,.3,1),16); b.visible_diffuse=False
    lamp('SPOT',(X+.025,Y_+.27,Z_+.005),5200,(1.,.92,.74),.02,to=(X+(2.6 if k>0 else -1.2),Y_+6.,.45),spot=math.radians(34),blend=.45); lamp('AREA',(s+1.4,d-2.6,2.3),14 if what=='g2' else 24,(.72,.90,1.),to=(s,d,1.1),shape=(1.4,.4)); lamp('AREA',(s-.9,d+1.9,2.45),0 if what=='g2' else 48,(.74,.92,1.),to=(s,d,1.3),shape=(1.4,.3))
    if what=='g3': # the one he looks for
        def peeps(m,R,h): feet(m,R,h,(0,0,-.055),(.02,0,.055)); bend(m,R,.10); m.turn(R,'Spine',about([1,0,0],.16)); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(.12,y-.02,-.16),(0,y-.2,-.4)); m.reach(R,h,'Right',(.10,y-.10,.16),(0,y-.2,.4)); return h
        stand(Kid(),peeps,(3.90,9.86),math.radians(196)); lamp('AREA',(2.6,8.3,1.9),9,(.86,.95,1.),to=(3.9,9.8,.7),shape=(.5,.5))
F_={'run':ward,'hold':ward,'jump':yard,'land':yard,'room':room,'call':call,'call1':call,'call2':call,'g1':round_,'g2':round_,'g3':round_,'g4':round_}
if __name__=='__main__':
    for k in W_: n,g=(k.split(':')+['base'])[:2]; F_[n](n); [shot(f'{n}_{x}',[x]) for x in g.split(',')]
