# the boxer's story, and the builder's: what there is to see. box_.py picture:lamps …
from park import *; from folks import *; from long_ import cries,creeps,stick,walks
import guard_ as GU
RED,BLUE_=GU.RED,GU.BLUE_
def big(hair_=None): return cropped(fighter(1.90,hair_,{**FIGHT,YM+'maxmuscle-averageweight':.75,YM+'maxmuscle-maxweight':.25}))
def cropped(m): # his hair, cut down to the skin: the scalp once more, a little further out, dark, and thinner towards the edge
    b=m.parts['body']; F,V=np.asarray(b['F']),np.asarray(b['V']); w_=m.W[:,AT['Head']]; hd=V[w_>.9]; hd=hd[hd[:,1]>m.X0[AT['Head']][1]]; lo,hi=hd.min(0),hd.max(0); top=hi[1]; c=np.array([(lo[0]+hi[0])/2-.004,top-.105,0.]); q=(V-c)/np.array([(hi[0]-lo[0])/2,.105,.078]); edge=np.interp(q[:,0],[-1,-.45,-.05,.30,.55,.80],[-1.05,-.95,-.40,-.12,.34,.46]); k=np.clip((q[:,1]-edge)/.22,-1,1.); k[(np.abs(V[:,2])>.0845)&(V[:,1]<top-.098)]=-1; k[w_<.6]=-1
    keep_=(k[F]>-.35).any(1); N_=np.zeros_like(V); T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]) if F.shape[1]==4 else F; n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); [np.add.at(N_,T[:,i],n) for i in range(3)]; N_/=np.maximum(np.linalg.norm(N_,axis=1,keepdims=True),1e-12); N_*=np.sign((N_*(V-c)).sum(1))[:,None] if (N_*(V-c)).sum()<0 else 1
    m.add('buzz',F[keep_],F[keep_],V+N_*.0022,m.W,np.c_[k*.5+.5,k*0]); g=Mat('buzz',(.016,.013,.012),.75,sheen=.1); sp=g.node('ShaderNodeSeparateXYZ'); g.L(g.coord('UV'),sp.inputs[0]); g.L(g.ramp(g.math('ADD',sp.outputs[0],g.math('MULTIPLY',g.noise(700,2,.6),.34)),.60,.98,0,.93),g.p.inputs['Alpha']); g.bump(g.noise(900,2,.6),.3,.001); M['buzzNone(1.0, 1.0, 1.0)']=g; return m
HIS=(.05,.06,.10,.6); DAD=(.60,.58,.54,.6)
# ---------- where he learnt it: one lamp, one bag
def gym(what):
    fresh(w,h,spp); stuff(); Y=6.4; pl=mat('plg',(.36,.33,.28),.85); pl.times(pl.ramp(pl.noise(1.3,7,.64),.3,.75,.55,1.08)); fl=mat('flg',(.22,.13,.07),.5); g=fl.noise(2.2,6,.6,1.,(.6,9,9)); fl.times(fl.ramp(g,.25,.8,.6,1.4)); fl.rough(fl.ramp(fl.noise(1.7,6,.6),.35,.7,.25,.65)); dk=mat('dkg',(.03,.03,.03),.6)
    box((-8,-3,-.1),(8,Y,0),fl); box((-8,Y,0),(8,Y+.2,1.35),pl); box((-8,Y,2.55),(8,Y+.2,3.6),pl); xs=(-8,-3.5,-1.9,-.9,.7,8); [box((xs[i],Y,1.35),(xs[i+1],Y+.2,2.55),pl) for i in (0,2,4)]; box((-8,-3,3.5),(8,Y,3.6),mat('ceil')); box((-8.1,-3,0),(-8,Y,3.6),pl); box((8,-3,0),(8.1,Y,3.6),pl)
    for a,b in ((-3.5,-1.9),(-.9,.7)): [box((a+(b-a)*k/3-.02,Y+.05,1.35),(a+(b-a)*k/3+.02,Y+.10,2.55),dk) for k in range(4)]; box((a,Y+.05,1.93),(b,Y+.10,1.97),dk); box((a-.05,Y-.03,1.28),(b+.05,Y+.2,1.35),mat('conc')); box((a,Y+.9,1.2),(b,Y+.95,2.7),Mat('eve','#ffb676',.6).glow(3.4,'#ff9a4c'))
    for a,b in ((-2.7,-1.6),(-.1,.55)): lamp('SPOT',(a-2.2,Y+4.6,5.2),5200,(1.,.66,.34),.12,to=(b+.6,3.6,.0),spot=math.radians(26),blend=.3)
    lamp('POINT',(1.7,4.6,2.75),60,(1.,.82,.56),.05); lathe([(.02,0),(.03,-.02),(.20,-.14),(.195,-.145),(.02,-.03)],mat('shade',(.05,.14,.10),.35,coat=.4),40,(1.7,4.6,2.95)); wire([(1.7,4.6,2.95),(1.7,4.6,3.5)],.006,dk); b=ball((1.7,4.6,2.81),.045,Mat('blb','#fff0cc').glow(50,'#ffe2a8')); b.visible_shadow=False
    lt=mat('bag',(.30,.055,.035),.42,coat=.25); lt.times(lt.ramp(lt.noise(6,6,.65),.3,.75,.55,1.15)); hit=what=='gy2'; a=math.radians(8 if hit else 2); P0=np.array([.55,4.55,3.45]); d=np.array([math.sin(a),0,-math.cos(a)]); top=P0+d*1.12; bot=P0+d*2.32; rod(tuple(top),tuple(bot),.185,lt,32); ball(tuple(bot),.185,lt,(1,1,.35)); ball(tuple(top),.185,lt,(1,1,.25)); [rod(tuple(top+d*q),tuple(top+d*(q+.05)),.189,dk,32) for q in (.12,.6,1.08)]; [wire([tuple(P0+d*.35),tuple(top+np.array([math.cos(t)*.15,math.sin(t)*.15,0]))],.007,mat('steel_')) for t in (.3,1.9,3.4,5.)]; wire([tuple(P0),tuple(P0+d*.36)],.010,mat('steel_'))
    GU.fresh_poster((3.0,Y-.01,1.95),.62,.88); [box((x_,Y-.02,z_),(x_+.42,Y-.005,z_+.58),mat('old%d'%i,c_,.8)) for i,(x_,z_,c_) in enumerate(((-5.0,1.6,(.35,.30,.22)),(-4.4,1.75,(.28,.12,.08)),(3.9,1.6,(.12,.16,.24))))]
    def jab(m,R,h): h=h+np.array([.05,-.05,0]); feet(m,R,h,(.32,0,-.14),(-.34,.02,.16,-.03)); bend(m,R,.16); [m.turn(R,b_,about([0,1,0],-.18)) for b_ in ('Spine1','Spine2')]; y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Right',(.76,y-.02,.00),(.2,y-.35,.6)); m.reach(R,h,'Left',(.28,y+.10,-.10),(.05,y-.45,-.45)); m.turn(R,'Head',about([0,1,0],.2)); return h
    def back(m,R,h): h=h+np.array([-.02,-.05,0]); feet(m,R,h,(.32,0,-.14),(-.34,.02,.16,-.03)); bend(m,R,.12); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(.40,y+.08,-.10),(.1,y-.42,-.45)); m.reach(R,h,'Right',(.26,y+.04,.13),(.0,y-.45,.45)); return h
    boxes(big(),jab if hit else back,(-.29 if hit else -.52,4.62),0.,RED,HIS); lamp('AREA',(-1.0,1.8,2.6),9,(.70,.80,1.),to=(-.3,4.6,1.),shape=(1.2,.6)); eye((-.1,-.10,1.0),(-.1,4.6,1.10),38.6)
# ---------- the evening of the match
def people(n,x0,x1,y0,y1,z,seed=1,to=(0,8)): # who came to see it, in the dark: shoulders, a head, hair. they look at the ring
    g=np.random.default_rng(seed); a=np.arange(14)/14*2*np.pi; b=np.linspace(0,np.pi,9); U=np.array([(math.sin(q)*math.cos(p),math.sin(q)*math.sin(p),math.cos(q)) for q in b for p in a]); T=[(i*14+j,(i+1)*14+j,(i+1)*14+(j+1)%14,i*14+(j+1)%14) for i in range(8) for j in range(14)]; P={k:([],[]) for k in ('c0','c1','c2','skin','hair')}
    for i in range(n):
        x,y=g.uniform(x0,x1),g.uniform(y0,y1); q=z+.05*g.normal()+.16*(y-y0)/max(.1,y1-y0)*3; t=math.atan2(to[1]-y,to[0]-x)+.25*g.normal(); f=np.array([math.cos(t),math.sin(t),0]); r=np.array([-f[1],f[0],0]); l=.04*g.normal()
        for k,c,e in ((f'c{g.integers(3)}',(0,0,-.40),(.135,.225,.20)),(None,(0,0,-.62),(.15,.205,.30)),('skin',(.0,l*.5,-.17),(.052,.052,.09)),('skin',(.02,l,0),(.092,.076,.118)),('hair',(-.012,l,.028),(.100,.084,.108))): k=k or last; last=k; V,F=P[k]; m0=len(V); V+=[tuple(np.array([x,y,q])+f*(c[0]+v[0]*e[0])+r*(c[1]+v[1]*e[1])+np.array([0,0,c[2]+v[2]*e[2]])) for v in U]; F+=[tuple(m0+j for j in t_) for t_ in T]
    for k,c in (('c0',(.018,.020,.028)),('c1',(.040,.036,.032)),('c2',(.030,.012,.012)),('skin',(.16,.090,.062)),('hair',(.007,.006,.006))): mesh('p_'+k,*P[k],mat('p_'+k,c,.8))
TAN={'body':(.80,.77,.75)}
def arena(what):
    fresh(w,h,spp); stuff(); GU.hall2(); X,Y=0,8.0; lit=what[:5]!='alone'; GU.ring_(X,Y,1.0); people(190,-10,10,12.4,18.5,1.42); people(46,-8.4,-4.4,4.8,11.6,1.10,5,(0,8)); people(46,4.4,8.4,4.8,11.6,1.10,6,(0,8))
    if lit:
        GU.truss(X,Y,5.0,520); lamp('SPOT',(-1.6,-1.5,6.4),2300,(1.,.95,.88),.5,to=(0,7.6,1.7),spot=math.radians(31),blend=.8); lamp('AREA',(0,18,5),40,(.35,.45,1.),to=(0,14,1),shape=(10,1)); [ball((x_,19.8,3.4+.35*(i%3)),.05,Mat('fl%d'%i,'#ffffff').glow(16,('#ffd9a0','#cfe0ff')[i%2]),(1,1,1),10) for i,x_ in enumerate(np.linspace(-11,11,17))]
    def guard__(m,R,h): h=h+np.array([0,-.05,0]); feet(m,R,h,(.26,0,-.12),(-.24,0,.14)); bend(m,R,.16); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(.40,y+.08,-.12),(.1,y-.4,-.45)); m.reach(R,h,'Right',(.27,y+.05,.12),(.05,y-.4,.45)); return h
    def jabs(m,R,h): h=h+np.array([.06,-.07,0]); feet(m,R,h,(.36,0,-.13),(-.32,.02,.15,-.03)); bend(m,R,.20); [m.turn(R,b_,about([0,1,0],-.16)) for b_ in ('Spine1','Spine2')]; y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(.66,y+.03,-.10),(.2,y-.35,-.6)); m.reach(R,h,'Right',(.27,y+.06,.13),(.05,y-.4,.45)); return h
    def ducks(m,R,h): h=h+np.array([-.05,-.16,0]); feet(m,R,h,(.24,0,-.16),(-.30,0,.18)); bend(m,R,.42); y=m.X0[AT['LeftArm']][1]-.16; m.reach(R,h,'Left',(.34,y+.10,-.12),(.1,y-.4,-.45)); m.reach(R,h,'Right',(.30,y+.08,.12),(.05,y-.4,.45)); return h
    def slack(look=0.,low=.30,step=0.):
        def f(m,R,h): feet(m,R,h,(step,0,-.14),(.03-step,0,.14)); bend(m,R,.10); m.turn(R,'Neck',about([0,1,0],look*.4)); m.turn(R,'Head',about([0,1,0],look*.6)); m.turn(R,'Head',about([0,0,1],-low)); m.reach(R,h,'Left',(.06,h[1]-.10,-.33),(-.6,1.2,-.6)); m.reach(R,h,'Right',(.06,h[1]-.10,.33),(-.6,1.2,.6)); return h
        return f
    him=lambda pose,at,yaw: boxes(big(),pose,(*at,1.0),math.radians(yaw),RED,HIS,tint=dict(TAN)); other=lambda pose,at,yaw: boxes(GU.dad(),pose,at,math.radians(yaw),RED,DAD,tint=dict(TAN))
    if what=='fight': him(guard__,(-.85,7.7),10); other(guard__,(.55,7.95,1.0),190)
    if what=='fight2': him(jabs,(-.62,7.72),8); other(ducks,(.46,7.9,1.0),188)
    if what in ('gone','gone2','gone3'): # the other one is over the ropes, and runs
        him(slack(-.5,.05) if what=='gone' else slack(-.7,.02,.16),(-.95,7.7) if what=='gone' else (.35,7.0),-8 if what=='gone' else -40)
        def r(k):
            def f(m,R,h):
                h=h+np.array([.02,-.02,0]); S=('Left','Right') if k else ('Right','Left'); q=-1 if k else 1; A_,B_=(.46,.16,-.09,.02),(-.52,.34,.09,-.12); feet(m,R,h,A_ if k else (B_[0],B_[1],-.09,B_[3]),B_ if k else (A_[0],A_[1],.09,A_[3])); bend(m,R,.26); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,S[0],(-.24,y-.34,.30*q),(-.75,y-.22,.55*q)); m.reach(R,h,S[1],(.40,y-.02,-.20*q),(.05,y-.55,-.50*q)); return h
            return f
        if what!='gone3': x_,y_=(1.0,4.15) if what=='gone' else (2.35,3.35); other(r(what=='gone'),(x_,y_),-32)
        lamp('SPOT',(-.6,1.0,4.9),560,(1.,.95,.86),.08,to=(1.6,3.8,1.),spot=math.radians(44),blend=.8); lamp('AREA',(3.0,2.2,2.8),20,(1.,.95,.88),to=(1.6,3.8,1.3),shape=(1.,.4)); eye((.15,-.6,1.9),(.15,8,1.42),36.); return
    ref=lambda: Man(1.74,ok({MALE:1,YM+'averagemuscle-averageweight':1.}),('outfit_male_elegantsuit01','hair_short01','shoes_shoes05')); suit={'outfit_male_elegantsuit01':(.62,.62,.61,.8),'shoes_shoes05':.3,**TAN}
    if what in ('ten1','ten2'): # he is counted out, and is not there
        him(slack(.35,.42),(-1.75,8.6),-30)
        def counts(m,R,h): H=m.X0[0][1]; h=np.array([-.05,H*.56,0]); feet(m,R,h,(.22,.0,-.16),(-.30,.03,.16,-.10)); bend(m,R,.62); m.turn(R,'Neck',about([0,0,1],.05)); up=what=='ten1'; m.reach(R,h,'Left',(.46,H*.40,-.14),(.1,.6,-.5)); m.reach(R,h,'Right',(.52,H*.95+.42,.24) if up else (.66,.10,.12),(.0,.95,.6)); return h
        stand(ref(),counts,(.35,7.6,1.0),math.radians(14),suit)
    if what=='won': # his arm is held up. he does not look
        def held(m,R,h): feet(m,R,h,(0,0,-.13),(.03,0,.15)); bend(m,R,.06); m.turn(R,'Neck',about([0,0,1],-.22)); m.turn(R,'Head',about([0,0,1],-.40)); m.turn(R,'Head',about([0,1,0],-.35)); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(.06,y+.50,-.40),(-.1,y+.2,-1.)); m.reach(R,h,'Right',(.05,h[1]-.10,.33),(-.6,1.2,.6)); return h
        def holds(m,R,h): feet(m,R,h,(.02,0,-.12),(.0,0,.13)); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Right',(.12,y+.47,.33),(-.1,y,1.)); m.reach(R,h,'Left',(.05,h[1]-.10,-.28),(-.6,1.,-.5)); m.turn(R,'Neck',about([0,1,0],-.45)); m.turn(R,'Head',about([0,1,0],-.60)); m.turn(R,'Head',about([0,0,1],.12)); return h
        him(held,(-.42,7.4),-90); stand(ref(),holds,(.42,7.45,1.0),math.radians(-92),suit); lamp('AREA',(-2.4,2.2,3.4),26,(1.,.94,.86),to=(0,7.4,2.1),shape=(1.,1.)); eye((.35,1.2,1.75),(.05,7.6,2.10),22.); return
    if not lit: # nobody is left. one lamp over the ring. alone2: it is out, and he has turned round
        lathe([(.02,0),(.05,-.03),(.34,-.24),(.33,-.25),(.05,-.05)],mat('shade2',(.05,.05,.055),.4),40,(0,8.0,4.3)); b=ball((0,8.0,4.08),.07,Mat('blb','#fff4e0').glow(70,'#fff0d6')); b.visible_shadow=False; GROUP.setdefault('bulb',[]).append((b,0)); lamp('SPOT',(0,8.0,4.05),1900,(1.,.93,.80),.06,to=(0,8.0,1.),spot=math.radians(74),blend=.55,group='bulb'); him(slack(0,.55),(-.15,8.0),82) if what=='alone' else him(slack(0,.12),(-.15,7.9),-88); lamp('AREA',(0,1.5,3.2),9,(.50,.66,1.),to=(0,8,1.6),shape=(3,1))
    eye((0,-.2,1.72),(0,8,1.86),36.)
# ---------- everybody wants his picture, and nobody an answer. fl: the flash of a camera
def press(what):
    fresh(w,h,spp); stuff(); wl=mat('wallp',(.30,.30,.29),.8); wl.times(wl.ramp(wl.noise(1.4,7,.64),.3,.75,.55,1.08)); wl.bump(wl.noise(40,6,.7),.25,.004); box((-6,2.05,-.1),(6,2.3,4),wl); box((-6,-3,-.1),(6,2.05,0),mat('hf',(.05,.05,.055),.5)); m=cropped(Man(1.90,ok({**FIGHT}),('outfit_male_casualsuit06','shoes_shoes05')))
    def shields(m,R,h): bend(m,R,.20); [m.turn(R,b_,about([0,1,0],.10)) for b_ in ('Spine1','Spine2')]; m.turn(R,'Neck',about([0,0,1],-.20)); m.turn(R,'Head',about([0,0,1],-.35)); y=m.X0[AT['LeftArm']][1]; feet(m,R,h,(.24,0,-.12),(-.22,0,.12)); m.reach(R,h,'Left',(.30,y+.21,.10),(.55,y-.25,-.60)); m.reach(R,h,'Right',(.10,h[1]-.02,.32),(-.5,1.1,.6)); return h
    stand(m,shields,(.18,1.15),math.radians(222),{'outfit_male_casualsuit06':(.30,.31,.34),'shoes_shoes05':.4,**TAN}); lamp('AREA',(-2.6,-.4,2.9),14,(.52,.66,1.),to=(.2,1.2,1.4),shape=(.8,.8)); lamp('AREA',(3.0,.6,2.6),5,(1.,.72,.44),to=(.3,1.2,1.5),shape=(.5,.8)); lamp('POINT',(-.42,-1.25,1.52),130,(.95,.97,1.),.03,group='fl'); eye((-.10,-1.6,1.55),(.0,1.2,1.52),30.)
# ---------- the next morning
def news(what):
    import cv2
    fresh(w,h,spp); stuff(); t=mat('desk',(.10,.10,.105),.35); t.rough(t.ramp(t.noise(3.2,5,.6),.42,.58,.05,.55)); t.bump(t.noise(60,8,.7),.25,.004); box((-3,-3,-.05),(3,3,0),t); im=paper(); cv2.imwrite(TEX+'news.png',im); g=np.random.default_rng(4); W_n,H_n=.56,.40; NX,NY=60,44; V=[];U_=[]
    for j in range(NY+1):
        for i in range(NX+1): a,b=i/NX,j/NY; z=.0035+.010*max(0,math.sin(a*5.1+b*2.2))**2+.006*max(0,math.sin(b*7.3-a*3.1+1))**2+.030*max(0,a-.86)**1.3*6*(b>.5)*(b-.5)+.004*math.exp(-((a-.5)/.012)**2); V.append(((a-.5)*W_n,(b-.5)*H_n,z)); U_.append((a,b))
    F=[(j*(NX+1)+i,j*(NX+1)+i+1,(j+1)*(NX+1)+i+1,(j+1)*(NX+1)+i) for j in range(NY) for i in range(NX)]; m=Mat('news',(.8,.8,.8),.7); pc=m.picture(TEX+'news.png'); wt=m.ramp(m.noise(7,5,.6,.4),.50,.60); m.color(m.mix(wt,pc,m.mix(1.,pc,(.56,.55,.52),'MULTIPLY'))); m.rough(m.ramp(wt,0,1,.75,.22)); o=mesh('news',V,F,m,uv=U_); o.rotation_euler=(0,0,math.radians(-7))
    dr=mat('dropn',(.75,.80,.82),.03,spec=.8)
    for i in range(170): x_,y_=g.uniform(-.55,.55),g.uniform(-.35,.45); r_=g.uniform(.0012,.0042); ball((x_,y_,.012 if abs(x_)<.27 and abs(y_)<.19 else .0015),r_,dr,(1,1,.55),10)
    lamp('AREA',(-.75,.55,.75),6.5,(.72,.84,1.),to=(0,0,0),shape=(.5,.35)); lamp('AREA',(.9,-.2,.55),1.6,(1.,.74,.48),to=(0,0,0),shape=(.3,.3)); c=eye((.02,-.46,.50),(.0,.015,.0),34.); c.data.clip_start=.01; c.data.dof.use_dof=True; c.data.dof.focus_distance=.68; c.data.dof.aperture_fstop=5.6
def night(W_n,H_n): # the picture of him from that evening (won), in grey
    import cv2,grade as G
    from finish import src
    G.O=src('won_base'); y=G.curve(G.load('won_base'),1.5); y=y.mean(2); h_,w_n=y.shape; k=int(h_*W_n/H_n); c=int(w_n*.485); y=y[:,c-k//2:c-k//2+k]; y=cv2.resize(y,(W_n,H_n),interpolation=cv2.INTER_AREA); return (y**.8)*235
def paper(): # the front page: what they wrote about him
    from PIL import Image,ImageDraw,ImageFont
    import cv2
    W_n,H_n=1960,1400; im=Image.new('L',(W_n,H_n),222); d=ImageDraw.Draw(im); B=lambda s:ImageFont.truetype(SANS.replace('Bold','Black') if os.path.exists(SANS.replace('Bold','Black')) else SANS,s); S_='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'; S=lambda s:ImageFont.truetype(S_ if os.path.exists(S_) else SANS,s); g=np.random.default_rng(7)
    d.text((70,46),'새벽신문',font=S(86),fill=18); d.text((1890,84),'1면',font=S(40),fill=40,anchor='ra'); d.line((60,168,1900,168),fill=20,width=6); d.line((60,180,1900,180),fill=20,width=2); d.text((980,300),'돈으로 산 승리',font=B(214),fill=10,anchor='mm'); d.text((980,452),'신인왕, 상대 선수에 뒷돈 준 정황',font=S(66),fill=26,anchor='mm'); d.line((60,520,1900,520),fill=60,width=2)
    x0,y0,x1,y1=60,560,1010,1230; a=np.asarray(im).astype(np.float32); q=night(x1-x0,y1-y0); yy,xx=np.mgrid[0:q.shape[0],0:q.shape[1]]; sc=(np.sin(xx*.9+yy*.9)+np.sin(xx*.9-yy*.9))*26; a[y0:y1,x0:x1]=np.where(q+sc>112,208,34); im=Image.fromarray(a.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im); d.text((x0,y1+14),'▲ 어젯밤 결승. 상대가 링을 떠난 뒤 손을 든 신인왕',font=S(30),fill=50)
    for c in range(3): # lines nobody can read
        X=1050+c*288; y=560
        while y<1330:
            n=250 if g.random()>.14 else int(g.uniform(60,200)); x=X
            while x<X+n: k=int(g.uniform(10,30)); d.rectangle((x,y,min(x+k,X+n),y+13),fill=int(g.uniform(70,120))); x+=k+8
            y+=26
    a=cv2.GaussianBlur(np.asarray(im).astype(np.float32),(0,0),1.); a+=g.normal(0,3,a.shape)+cv2.resize(g.normal(0,9,(40,56)).astype(np.float32),(W_n,H_n),interpolation=cv2.INTER_CUBIC); return np.dstack([a*.86,a*.95,a]).clip(0,255).astype(np.uint8)
# ---------- nobody comes any more
def lone(what): # he sits there, and has hung them on a nail
    fresh(w,h,spp); stuff(); Y=5.6; pl=mat('plg',(.36,.33,.28),.85); pl.times(pl.ramp(pl.noise(1.3,7,.64),.3,.75,.55,1.08)); fl=mat('flg',(.22,.13,.07),.5); g=fl.noise(2.2,6,.6,1.,(.6,9,9)); fl.times(fl.ramp(g,.25,.8,.6,1.4)); dk=mat('dkg',(.03,.03,.03),.6); box((-8,-3,-.1),(8,Y,0),fl); box((-8,Y,0),(8,Y+.2,3.6),pl); box((-8,-3,3.5),(8,Y,3.6),mat('ceil'))
    box((-.62,Y-.02,1.35),(-.02,Y-.004,2.15),mat('pap',(.74,.68,.55),.8)); words('신인왕',.17,mat('prk',(.03,.03,.035),.7),(-.32,Y-.024,1.98)); words('은퇴' if False else '취소',.20,mat('prr',(.55,.05,.04),.7),(-.32,Y-.026,1.62),(N,math.radians(14),0)); x,z=1.05,1.92; rod((x,Y-.06,z),(x,Y,z+.005),.006,mat('steel_')); wire([(x,Y-.05,z),(x-.05,Y-.05,z-.16),(x-.075,Y-.07,z-.30)],.004,mat('white')); wire([(x,Y-.05,z),(x+.045,Y-.05,z-.13),(x+.07,Y-.07,z-.24)],.004,mat('white')); glove((x-.075,Y-.11,z-.33),(0,0,-1),(0,-1,0),1,RED); glove((x+.08,Y-.12,z-.27),(0,0,-1),(0,-1,0),-1,RED)
    be=mat('bench',(.30,.18,.09),.45); [box((-2.4,4.55+k*.13,.43),(.7,4.66+k*.13,.47),be,.008) for k in range(3)]; [box((a,4.57,0),(a+.05,4.9,.43),mat('steel_')) for a in (-2.1,.4)]; m=cropped(Man(1.90,ok({**FIGHT}),('outfit_male_casualsuit06','shoes_shoes05')))
    def sits(m,R,h): h=np.array([-.02,.585,0]); feet(m,R,h,(.46,0,-.20),(.42,0,.20),3.); bend(m,R,.62); m.turn(R,'Neck',about([0,0,1],-.20)); m.turn(R,'Head',about([0,0,1],-.34)); m.reach(R,h,'Left',(.50,.62,-.03),(.1,.62,-.6)); m.reach(R,h,'Right',(.50,.60,.04),(.1,.62,.6)); return h
    stand(m,sits,(-1.05,4.78),math.radians(-62),{'outfit_male_casualsuit06':(.55,.56,.60),'shoes_shoes05':.4}); b=ball((.35,4.3,2.62),.045,Mat('blb','#fff0cc').glow(50,'#ffe2a8')); b.visible_shadow=False; GROUP.setdefault('bulb',[]).append((b,0)); lamp('POINT',(.35,4.3,2.58),130,(1.,.80,.52),.05,group='bulb'); lathe([(.02,0),(.03,-.02),(.20,-.14),(.195,-.145),(.02,-.03)],mat('shade',(.05,.14,.10),.35,coat=.4),40,(.35,4.3,2.76)); lamp('AREA',(-4.5,3.0,2.8),42,(.42,.58,1.),to=(-.5,4.9,.6),shape=(.8,1.6)); eye((-.15,-.15,1.0),(-.15,4.6,1.15),36.)
F_={'gy1':gym,'gy2':gym,**{k:arena for k in ('fight','fight2','gone','gone2','gone3','ten1','ten2','won','alone','alone2')},'press':press,'news':news,'lone':lone}
if __name__=='__main__':
    for k in W_: n,g=(k.split(':')+['base'])[:2]; F_[n](n); [shot(f'{n}_{x}',[x]) for x in g.split(',')]
