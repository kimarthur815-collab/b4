# the gambler's story: cover_.py picture:lamps …
from park import *; from folks import *; from long_ import cries,creeps,stick,walks
import guard_ as GU
def gambler(): return Man(1.70,ok({MALE:1,YM+'averagemuscle-maxweight':.45}),('outfit_male_casualsuit03','hair_short03','shoes_shoes02'))
GT={'outfit_male_casualsuit03':(.75,.62,.55),'shoes_shoes02':.3}
def cover_car(at,yaw,tint=(.42,.44,.47)):
    z=np.load(HERE+'cover.npz'); P=z['P']; V=np.c_[P[:,0],-P[:,2],P[:,1]]; no=np.c_[z['N'][:,0],-z['N'][:,2],z['N'][:,1]]; m=Mat('coverm',tint,.9,sheen=.2); m.times(m.ramp(m.noise(1.8,7,.62),.3,.75,.62,1.08)); m.bump(m.noise(320,2,.5),.10,.001); o=mesh('cover',V,z['I'],m,no=no); o.location=(*at,0) if len(at)==2 else at; o.rotation_euler=(0,0,yaw); return o
# ---------- where one can bet on everything
def bet(what):
    fresh(w,h,spp); stuff(); wd=mat('wood',(.20,.10,.045),.35,coat=.2); g=wd.noise(3.,6,.6,1.2,(1.2,14,14)); wd.times(wd.ramp(g,.25,.8,.55,1.5)); wl=mat('gw',(.20,.16,.12),.85); wl.times(wl.ramp(wl.noise(1.4,7,.62),.3,.75,.6,1.1)); br=mat('brass',(.75,.55,.25),.25,metal=1)
    box((-6,-3,-.1),(6,6,0),mat('fl2',(.10,.08,.07),.5)); box((-6,3.7,0),(6,3.9,3.4),wl); box((-6,-3,3.0),(6,4,3.1),wl); box((-2.6,2.7,0),(2.8,3.35,1.06),wd,.01); box((-2.7,2.6,1.06),(2.9,3.4,1.11),wd,.012)
    for k in range(15): rod((-1.35+k*.19,3.05,1.11),(-1.35+k*.19,3.05,2.35),.009,br) if not 5<=k<=8 else rod((-1.35+k*.19,3.05,1.42),(-1.35+k*.19,3.05,2.35),.009,br)
    rod((-1.40,3.05,2.36),(1.36,3.05,2.36),.016,br); rod((-.42,3.05,1.42),(.19,3.05,1.42),.013,br); [rod((a,3.05,1.11),(a,3.05,2.36),.016,br) for a in (-1.40,1.36)]; GU.fresh_poster((-2.05,3.69,1.95)); sg=box((-.65,3.66,2.56),(1.35,3.70,2.96),mat('sgb',(.08,.02,.02),.5)); words('권투 내기',.25,Mat('sgy','#ffd27a',.4).glow(2.6,'#ffb648'),(.35,3.655,2.76))
    lathe([(.02,0),(.03,-.02),(.20,-.14),(.195,-.145),(.02,-.03)],mat('shade',(.05,.14,.10),.35,coat=.4),40,(-.12,2.80,2.62)); b=ball((-.12,2.80,2.50),.04,Mat('blb','#fff0cc').glow(55,'#ffe2a8')); b.visible_shadow=False; lamp('POINT',(-.12,2.80,2.47),72,(1.,.76,.45),.05); lamp('AREA',(1.8,.2,2.6),7,(.95,.45,.30),to=(0,2.4,1.1),shape=(1.2,.6))
    # what lies there: money in bundles, a slip, a ring
    pb=[mat('mon0',(.30,.40,.28),.8),mat('mon1',(.45,.33,.22),.8)]; g_=np.random.default_rng(2)
    for i in range(5): x_=-.62+.10*(i%3)+.02*g_.normal(); y_=2.84+.05*(i//3); z_=1.112+.022*(i//3); box((-.075,-.035,0),(.075,.035,.020),pb[i%2],.002,rot=(0,0,g_.normal(0,.12)),at=(x_,y_,z_)); box((-.012,-.036,-.0005),(.012,.036,.0208),mat('band_',(.85,.80,.70),.8),0,rot=(0,0,0),at=(x_,y_,z_))
    pa=mat('slip',(.86,.82,.72),.8); sl=box((-.105,-.070,0),(.105,.070,.0012),pa,0,rot=(0,0,.10),at=(-.10,2.78,1.1112)); ik=mat('ink2',(.03,.03,.04),.7); r_=mat('red2',(.62,.05,.04),.7); T=[('신인왕전 결승',.026,.040,ik),('홍코너 승',.040,-.004,r_),('전 재산',.022,-.045,ik)]
    for t,s_,y_,m_ in T: o=words(t,s_,m_,(-.10-y_*.0998,2.78+y_*.995,1.1130),(0,0,.10),deep=.0002)
    gd=mat('gold',(1.0,.66,.20),.14,metal=1); bpy.ops.mesh.primitive_torus_add(major_radius=.0115,minor_radius=.0019,major_segments=48,minor_segments=16,location=(-.045,2.752,1.1135+.0),rotation=(0,0,0)); t_=bpy.context.object; t_.scale=(1,1,1.6); t_.data.shade_smooth(); t_.data.materials.append(gd.m)
    if what=='bet':
        m=gambler()
        def puts(m,R,h): feet(m,R,h,(.04,0,-.13),(-.04,0,.13)); bend(m,R,.20); m.turn(R,'Neck',about([0,0,1],-.16)); m.turn(R,'Head',about([0,0,1],-.22)); m.reach(R,h,'Right',(.50,1.16,.05),(.10,.95,.60)); m.reach(R,h,'Left',(.36,1.15,-.26),(-.05,.95,-.55)); return h
        stand(m,puts,(-.06,2.24),N,GT); mk=Man(1.72,ok({MALE:1,YM+'averagemuscle-maxweight':.5}),('outfit_male_elegantsuit01','hat_fedora01','shoes_shoes05'))
        def sits(m,R,h): bend(m,R,.10); m.turn(R,'Head',about([0,0,1],-.30)); m.reach(R,h,'Left',(.30,1.16,-.16),(0,.95,-.5)); m.reach(R,h,'Right',(.30,1.16,.18),(0,.95,.5)); return h
        stand(mk,sits,(.10,3.52),-N,{'outfit_male_elegantsuit01':.5},skip=()); eye((1.05,-.10,1.42),(-.10,3.0,1.60),40.)
    else: c=eye((.13,2.40,1.36),(-.085,2.785,1.112),27.); c.data.clip_start=.01; c.data.dof.use_dof=True; c.data.dof.focus_distance=.49; c.data.dof.aperture_fstop=4.
# ---------- the ones he owes something to go by; under the cover of a car there is a little light
def hunt(what):
    site_scene(False); cover_car((1.95,5.05),N-.10); a=ball((1.25,3.95,.10),.02,Mat('emb','#ff8a30').glow(8,'#ff7a20')); a.visible_camera=False; lamp('POINT',(1.62,4.1,.12),1.6,(1.,.50,.18),.04); lamp('AREA',(2.6,1.2,2.4),16,(.72,.90,1.),to=(1.9,4.6,.9),shape=(1.4,.4))
    for i,(x,y,yaw,tx,ty) in enumerate(((-2.2,8.2,math.radians(-55),-.2,3.2),(-.75,10.4,math.radians(-80),1.6,4.0))):
        m=Man(1.82-.06*i,ok({MALE:1,YM+'averagemuscle-maxweight':.35}),('outfit_male_elegantsuit01','hair_short04' if i else 'hat_fedora01','shoes_shoes05'))
        def goes(m,R,h,i=i): h=walks(m,R,h,.7*(1 if i else -1)); m.reach(R,h,'Right',(.36,h[1]+.26,.18),(-.2,h[1]+.1,.6)); fist(m,R,h,'Right'); return h
        stand(m,goes,(x,y),yaw,{'outfit_male_elegantsuit01':.4,'body':.7}); p=np.array(stand.hand('Right')); d=np.array([tx-p[0],ty-p[1],.25-p[2]]); d/=np.linalg.norm(d); q=p+d*.20; rod(p,q,.022,mat('phd',(.02,.02,.022),.35)); b=ball(q+d*.01,.022,Mat('bl','#fff6dc').glow(160,'#fff2cc'),(1,1,1),16); b.visible_diffuse=False; lamp('SPOT',q+d*.03,1500,(1.,.93,.78),.02,to=(tx,ty,.25),spot=math.radians(26),blend=.5); lamp('AREA',(x+.8,y+2.0,2.5),70,(.74,.93,1.),to=(x,y,1.1),shape=(1.6,.3)); lamp('AREA',(x-.9,y-1.8,2.4),16,(.80,.93,1.),to=(x,y,1.2),shape=(1.,.4))
# ---------- what he saw from under there
def hem(): # the edge of the cover he holds up a little, to look out. the radio shines on the inside of it
    n,k=220,26; X_=np.linspace(-1.15,1.15,n); z0=.408-.125*np.abs((X_+.04)/.66)**2.1+.0085*np.sin(X_*7.3+.6)+.005*np.sin(X_*17.+2.); V=[]
    for i in range(k):
        q=i/(k-1); V+=[(x,.80+.026*math.sin(x*9.+1.1+.8*q)*(1-.4*q)+.012*math.sin(x*23.-.7)*(1-q)-.10*q*q-(.008 if i==0 else 0),max(.0,z)+.48*q+(.004 if i==0 else 0)) for x,z in zip(X_,z0)]
    m=Mat('hemm',(.40,.42,.45),.9,sheen=.25); m.times(m.ramp(m.noise(2.6,7,.62),.3,.75,.55,1.1)); m.bump(m.noise(260,2,.5),.12,.001); mesh('hem',V,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(k-1) for j in range(n-1)],m)
    wire([(x,.80+.026*math.sin(x*9.+1.1)+.012*math.sin(x*23.-.7)-.004,max(.0,z)+.004) for x,z in zip(X_,z0)],.0042,m)
def under(): # his radio beside him, very near
    hem(); lamp('AREA',(.22,.42,.16),.22,(1.,.60,.28),to=(-.02,.82,.47),shape=(.5,.04))
    x,y,z=.36,.62,.0; bd=mat('rad',(.16,.07,.035),.4,coat=.3); box((x-.115,y-.03,z),(x+.115,y+.03,z+.145),bd,.012); box((x-.10,y-.032,z+.018),(x+.015,y-.029,z+.128),mat('grl',(.05,.045,.04),.7)); [box((x-.096+k*.012,y-.034,z+.022),(x-.091+k*.012,y-.031,z+.124),mat('steel_')) for k in range(9)]; box((x+.028,y-.0325,z+.085),(x+.102,y-.029,z+.122),Mat('dialr','#ffb45a',.4).glow(2.2,'#ff9a3a')); [rod((x+a,y-.040,z+.045),(x+a,y-.028,z+.045),.014,mat('steel_')) for a in (.046,.086)]; rod((x+.09,y,z+.145),(x+.20,y+.02,z+.40),.0025,mat('steel_')); lamp('POINT',(x+.065,y-.075,z+.105),.16,(1.,.58,.22),.02)
def low2(what):
    low_scene(); 
    if what=='b0': under() # nobody yet: only the radio
    elif what[0]=='b': # two yellow boots go by
        under(); k=int(what[1]); x=(-.62,-.12,.40)[k-1]
        def goes(m,R,h): s_=1 if k%2 else -1; h=h+np.array([0,-.012,0]); feet(m,R,h,(.17*s_,.0 if s_>0 else .035,-.055,.04 if s_>0 else -.05),(-.16*s_,.035 if s_>0 else .0,.055,-.05 if s_>0 else .04)); m.reach(R,h,'Left',(-.12*s_,.42,-.20),(-.3,.6,-.4)); m.reach(R,h,'Right',(.14*s_,.44,.20),(-.3,.6,.4)); return h
        stand(Kid(),goes,(x,1.36),math.radians(4)); lamp('AREA',(x-.9,1.0,1.6),6.5,(.86,.96,1.),to=(x,1.36,.2),shape=(.8,.4))
    if what[0]=='r': # she hops from one foot to the other there, and has not seen it. in the last one she has turned round to the light
        k=int(what[1]); under(); 
        def plays(m,R,h):
            y=m.X0[AT['LeftArm']][1]
            if k==3: feet(m,R,h,(.02,0,-.065),(-.03,0,.065)); m.reach(R,h,'Left',(.05,y-.22,-.20),(-.2,y-.2,-.4)); m.reach(R,h,'Right',(.03,y-.23,.19),(-.2,y-.2,.4)); return h
            s_=-1 if k==1 else 1; up,down=(.13,.12,-.05*s_,-.02),(-.03,.012,.045*s_,-.03); h=h+np.array([.0,.0,0]); feet(m,R,h,*((up,down) if s_>0 else (down,up))); bend(m,R,.08); m.turn(R,'Head',about([0,0,1],-.12)); m.reach(R,h,'Left',(.06*s_,y-.10,-.30),(-.1,y-.16,-.4)); m.reach(R,h,'Right',(-.05*s_,y-.05,.31),(-.1,y-.14,.4)); return h
        x=(.86,.66,.44,-.20)[k]; stand(Kid(),plays,(x,4.3),math.radians((172,184,176,96)[k])); lamp('AREA',(x-.6,2.6,2.3),8,(.8,.95,1.),to=(x,4.3,.6),shape=(.8,.3))
        if k: y=(0,21.,12.5,7.6)[k]; e,L=car('kiri86',(-.35,y+2.19,0),-N,CAR,.28,.30); lamps_of(e,L,(-.35,y+2.19,0),-N,beam=(0,1500,1100,700)[k],group='head',haz='none'); [setattr(o,'hide_render',True) for o,_ in GROUP.pop('none',[])] # its amber ones are off
    if what=='after': # what he saw afterwards: a wheel, and an amber light that goes on and off
        under(); e,L=car('kiri86',(-.55,4.6,0),math.radians(-64),CAR,.28,.30); lamps_of(e,L,(-.55,4.6,0),math.radians(-64),beam=500,other='head2'); umbrella((1.15,3.3,0),(math.radians(150),math.radians(10),math.radians(60)),'#a89f8c'); shards(.25,2.25,50)
    if what=='feet': # somebody stands right before it
        under(); k=Kid()
        def still(m,R,h): feet(m,R,h,(.0,0,-.062),(.012,0,.062)); m.reach(R,h,'Left',(.02,.44,-.18),(-.3,.6,-.4)); m.reach(R,h,'Right',(.02,.44,.18),(-.3,.6,.4)); return h
        stand(k,still,(-.12,1.12),math.radians(-84),{'kid':(.72,.72,.66)}); lamp('AREA',(-.3,3.6,1.8),16,(.72,.92,1.),to=(-.1,1.2,.2),shape=(1.2,.3)); lamp('AREA',(.5,.92,1.3),1.0,(.8,.95,1.),to=(-.1,1.1,.2),shape=(.5,.3))
F_={'bet':bet,'slip':bet,'hunt':hunt}
if __name__=='__main__':
    for k in W_: n,g=(k.split(':')+['base'])[:2]; F_.get(n,low2)(n); [shot(f'{n}_{x}',[x]) for x in g.split(',')]
