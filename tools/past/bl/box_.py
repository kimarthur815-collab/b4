# the boxer's story, and the builder's: what there is to see. box_.py picture:lamps …
from park import *; from folks import *; from long_ import cries,creeps,stick,walks
import guard_ as GU
RED,BLUE_=GU.RED,GU.BLUE_
def big(hair_=None): return fighter(1.90,hair_,{**FIGHT,YM+'maxmuscle-averageweight':.75,YM+'maxmuscle-maxweight':.25})
HIS=(.05,.06,.10,.6); DAD=(.60,.58,.54,.6)
# ---------- where he learnt it: one lamp, one bag
def gym(what):
    fresh(w,h,spp); stuff(); Y=6.4; pl=mat('plg',(.36,.33,.28),.85); pl.times(pl.ramp(pl.noise(1.3,7,.64),.3,.75,.55,1.08)); fl=mat('flg',(.22,.13,.07),.5); g=fl.noise(2.2,6,.6,1.,(.6,9,9)); fl.times(fl.ramp(g,.25,.8,.6,1.4)); fl.rough(fl.ramp(fl.noise(1.7,6,.6),.35,.7,.25,.65)); dk=mat('dkg',(.03,.03,.03),.6)
    box((-8,-3,-.1),(8,Y,0),fl); box((-8,Y,0),(8,Y+.2,1.35),pl); box((-8,Y,2.55),(8,Y+.2,3.6),pl); xs=(-8,-3.5,-1.9,-.9,.7,8); [box((xs[i],Y,1.35),(xs[i+1],Y+.2,2.55),pl) for i in (0,2,4)]; box((-8,-3,3.5),(8,Y,3.6),mat('ceil')); box((-8.1,-3,0),(-8,Y,3.6),pl); box((8,-3,0),(8.1,Y,3.6),pl)
    for a,b in ((-3.5,-1.9),(-.9,.7)): [box((a+(b-a)*k/3-.02,Y+.05,1.35),(a+(b-a)*k/3+.02,Y+.10,2.55),dk) for k in range(4)]; box((a,Y+.05,1.93),(b,Y+.10,1.97),dk); box((a-.05,Y-.03,1.28),(b+.05,Y+.2,1.35),mat('conc')); box((a,Y+.9,1.2),(b,Y+.95,2.7),Mat('eve','#ffb676',.6).glow(3.4,'#ff9a4c'))
    for a,b in ((-2.7,-1.6),(-.1,.55)): lamp('SPOT',(a-2.2,Y+4.6,5.2),5200,(1.,.66,.34),.12,to=(b+.6,3.6,.0),spot=math.radians(26),blend=.3)
    lamp('POINT',(1.7,4.6,2.75),60,(1.,.82,.56),.05); lathe([(.02,0),(.03,-.02),(.20,-.14),(.195,-.145),(.02,-.03)],mat('shade',(.05,.14,.10),.35,coat=.4),40,(1.7,4.6,2.95)); wire([(1.7,4.6,2.95),(1.7,4.6,3.5)],.006,dk); b=ball((1.7,4.6,2.81),.045,Mat('blb','#fff0cc').glow(50,'#ffe2a8')); b.visible_shadow=False
    lt=mat('bag',(.30,.055,.035),.42,coat=.25); lt.times(lt.ramp(lt.noise(6,6,.65),.3,.75,.55,1.15)); hit=what=='gy2'; a=math.radians(13 if hit else 2); P0=np.array([.55,4.55,3.45]); d=np.array([math.sin(a),0,-math.cos(a)]); top=P0+d*1.12; bot=P0+d*2.32; rod(tuple(top),tuple(bot),.185,lt,32); ball(tuple(bot),.185,lt,(1,1,.35)); ball(tuple(top),.185,lt,(1,1,.25)); [rod(tuple(top+d*q),tuple(top+d*(q+.05)),.189,dk,32) for q in (.12,.6,1.08)]; [wire([tuple(P0+d*.35),tuple(top+np.array([math.cos(t)*.15,math.sin(t)*.15,0]))],.007,mat('steel_')) for t in (.3,1.9,3.4,5.)]; wire([tuple(P0),tuple(P0+d*.36)],.010,mat('steel_'))
    GU.fresh_poster((3.0,Y-.01,1.95),.62,.88); [box((x_,Y-.02,z_),(x_+.42,Y-.005,z_+.58),mat('old%d'%i,c_,.8)) for i,(x_,z_,c_) in enumerate(((-5.0,1.6,(.35,.30,.22)),(-4.4,1.75,(.28,.12,.08)),(3.9,1.6,(.12,.16,.24))))]
    def jab(m,R,h): h=h+np.array([.05,-.05,0]); feet(m,R,h,(.32,0,-.14),(-.34,.02,.16,-.03)); bend(m,R,.16); [m.turn(R,b_,about([0,1,0],-.18)) for b_ in ('Spine1','Spine2')]; y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Right',(.76,y-.02,.00),(.2,y-.35,.6)); m.reach(R,h,'Left',(.28,y+.10,-.10),(.05,y-.45,-.45)); m.turn(R,'Head',about([0,1,0],.2)); return h
    def back(m,R,h): h=h+np.array([-.02,-.05,0]); feet(m,R,h,(.32,0,-.14),(-.34,.02,.16,-.03)); bend(m,R,.12); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(.40,y+.08,-.10),(.1,y-.42,-.45)); m.reach(R,h,'Right',(.26,y+.04,.13),(.0,y-.45,.45)); return h
    boxes(big(),jab if hit else back,(-.36 if hit else -.52,4.62),0.,RED,HIS); lamp('AREA',(-1.0,1.8,2.6),9,(.70,.80,1.),to=(-.3,4.6,1.),shape=(1.2,.6)); eye((-.1,-.10,1.0),(-.1,4.6,1.10),38.6)
# ---------- the evening of the match
def arena(what):
    fresh(w,h,spp); stuff(); GU.hall2(); X,Y=0,8.0; lit=what!='alone'; GU.ring_(X,Y,1.0); GU.heads(150,-10,10,12.6,18.5,1.5); GU.heads(60,-8,-4.2,4.5,11.5,1.1,5); GU.heads(60,4.2,8,4.5,11.5,1.1,6)
    if lit:
        GU.truss(X,Y,5.0,1500); lamp('AREA',(0,18,5),40,(.35,.45,1.),to=(0,14,1),shape=(10,1)); [ball((x_,19.8,3.4+.35*(i%3)),.05,Mat('fl%d'%i,'#ffffff').glow(16,('#ffd9a0','#cfe0ff')[i%2]),(1,1,1),10) for i,x_ in enumerate(np.linspace(-11,11,17))]
    def guard__(m,R,h): h=h+np.array([0,-.05,0]); feet(m,R,h,(.26,0,-.12),(-.24,0,.14)); bend(m,R,.16); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(.40,y+.08,-.12),(.1,y-.4,-.45)); m.reach(R,h,'Right',(.27,y+.05,.12),(.05,y-.4,.45)); return h
    def slack(look=0.,low=.30):
        def f(m,R,h): feet(m,R,h,(0,0,-.14),(.03,0,.14)); bend(m,R,.10); m.turn(R,'Neck',about([0,1,0],look*.4)); m.turn(R,'Head',about([0,1,0],look*.6)); m.turn(R,'Head',about([0,0,1],-low)); m.reach(R,h,'Left',(.06,h[1]-.10,-.33),(-.6,1.2,-.6)); m.reach(R,h,'Right',(.06,h[1]-.10,.33),(-.6,1.2,.6)); return h
        return f
    if what=='fight': boxes(big(),guard__,(-.85,7.7,1.0),math.radians(10),RED,HIS); boxes(GU.dad(),guard__,(.55,7.95,1.0),math.radians(190),'#e9e6de' if False else RED,DAD)
    if what=='gone': # the other one is over the ropes, and runs
        boxes(big(),slack(-.5,.05),(-.95,7.7,1.0),math.radians(-8),RED,HIS)
        def r(m,R,h): h=h+np.array([.02,-.02,0]); feet(m,R,h,(.46,.16,-.09,.02),(-.52,.34,.09,-.12)); bend(m,R,.26); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(-.24,y-.34,-.30),(-.75,y-.22,-.55)); m.reach(R,h,'Right',(.40,y-.02,.20),(.05,y-.55,.50)); return h
        boxes(GU.dad(),r,(1.05,3.7),math.radians(-38),RED,DAD); lamp('SPOT',(-.6,1.6,4.6),620,(1.,.95,.86),.08,to=(1.05,3.7,1.2),spot=math.radians(38),blend=.7); lamp('AREA',(2.6,4.6,2.8),30,(1.,.95,.88),to=(1.05,3.7,1.3),shape=(1.,.4))
    if what in ('ten1','ten2'): # he is counted out, and is not there
        boxes(big(),slack(.35,.42),(-1.75,8.6,1.0),math.radians(-30),RED,HIS); m=Man(1.72,ok({MALE:1,YM+'averagemuscle-averageweight':1.}),('outfit_male_elegantsuit01','hair_short01','shoes_shoes05'))
        def counts(m,R,h): H=m.X0[0][1]; h=np.array([-.05,H*.56,0]); feet(m,R,h,(.22,.0,-.16),(-.30,.03,.16,-.10)); bend(m,R,.62); m.turn(R,'Neck',about([0,0,1],.05)); up=what=='ten1'; m.reach(R,h,'Left',(.46,H*.40,-.14),(.1,.6,-.5)); m.reach(R,h,'Right',(.52,H*.95+.42,.24) if up else (.66,.10,.12),(.0,.95,.6)); return h
        stand(m,counts,(.35,7.6,1.0),math.radians(14),{'outfit_male_elegantsuit01':(.86,.86,.84,.8),'shoes_shoes05':.3})
    if what=='alone': # nobody is left. one lamp over the ring
        lathe([(.02,0),(.05,-.03),(.34,-.24),(.33,-.25),(.05,-.05)],mat('shade2',(.05,.05,.055),.4),40,(0,8.0,4.3)); b=ball((0,8.0,4.08),.07,Mat('blb','#fff4e0').glow(70,'#fff0d6')); b.visible_shadow=False; lamp('SPOT',(0,8.0,4.05),2100,(1.,.93,.80),.06,to=(0,8.0,1.),spot=math.radians(74),blend=.55); boxes(big(),slack(0,.55),(-.15,8.0,1.0),math.radians(82),RED,HIS); lamp('AREA',(0,1.5,3.2),6,(.55,.70,1.),to=(0,8,1.6),shape=(3,1))
    eye((0,-.2,1.72),(0,8,1.86),36.)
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
def paper(): # the front page: what they wrote about him
    from PIL import Image,ImageDraw,ImageFont
    import cv2
    W_n,H_n=1960,1400; im=Image.new('L',(W_n,H_n),222); d=ImageDraw.Draw(im); B=lambda s:ImageFont.truetype(SANS.replace('Bold','Black') if os.path.exists(SANS.replace('Bold','Black')) else SANS,s); S_='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'; S=lambda s:ImageFont.truetype(S_ if os.path.exists(S_) else SANS,s); g=np.random.default_rng(7)
    d.text((70,46),'새벽신문',font=S(86),fill=18); d.text((1890,84),'1면',font=S(40),fill=40,anchor='ra'); d.line((60,168,1900,168),fill=20,width=6); d.line((60,180,1900,180),fill=20,width=2); d.text((980,300),'돈으로 산 승리',font=B(214),fill=10,anchor='mm'); d.text((980,452),'신인왕, 상대 선수에 뒷돈 준 정황',font=S(66),fill=26,anchor='mm'); d.line((60,520,1900,520),fill=60,width=2)
    x0,y0,x1,y1=60,560,1010,1230; d.rectangle((x0,y0,x1,y1),fill=52); [d.line((x0,y0+k,x1,y0+k+26),fill=150,width=9) for k in (250,350,450)]
    def man(cx,cy,s,f,arm): d.ellipse((cx-34*s,cy-250*s,cx+34*s,cy-168*s),fill=f); d.polygon([(cx-92*s,cy-150*s),(cx+92*s,cy-150*s),(cx+62*s,cy+60*s),(cx-62*s,cy+60*s)],fill=f); d.rectangle((cx-66*s,cy+50*s,cx+66*s,cy+170*s),fill=f-60); d.line((cx+84*s*arm,cy-130*s,cx+130*s*arm,cy-300*s),fill=f,width=int(40*s)); d.ellipse((cx+130*s*arm-40*s,cy-372*s,cx+130*s*arm+40*s,cy-288*s),fill=f-40); d.line((cx-84*s*arm,cy-130*s,cx-104*s*arm,cy+40*s),fill=f,width=int(38*s))
    man(470,1010,1.15,186,1); man(760,1040,1.0,120,-1); a=np.asarray(im).astype(np.float32); q=a[y0:y1,x0:x1]; q=cv2.GaussianBlur(q,(0,0),9)+g.normal(0,9,q.shape); yy,xx=np.mgrid[0:q.shape[0],0:q.shape[1]]; sc=(np.sin(xx*.9+yy*.9)+np.sin(xx*.9-yy*.9))*26; a[y0:y1,x0:x1]=np.where(q+sc>112,208,34); im=Image.fromarray(a.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im); d.text((x0,y1+14),'▲ 어젯밤 결승. 상대가 링을 떠난 뒤 손을 든 신인왕',font=S(30),fill=50)
    for c in range(3): # lines nobody can read
        X=1050+c*288; y=560
        while y<1330:
            n=250 if g.random()>.14 else int(g.uniform(60,200)); x=X
            while x<X+n: k=int(g.uniform(10,30)); d.rectangle((x,y,min(x+k,X+n),y+13),fill=int(g.uniform(70,120))); x+=k+8
            y+=26
    a=cv2.GaussianBlur(np.asarray(im).astype(np.float32),(0,0),1.); a+=g.normal(0,3,a.shape)+cv2.resize(g.normal(0,9,(40,56)).astype(np.float32),(W_n,H_n),interpolation=cv2.INTER_CUBIC); return np.dstack([a*.86,a*.95,a]).clip(0,255).astype(np.uint8)
# ---------- nobody comes any more
def shut_(what):
    gym('gy1'); 
def lone(what): # he sits there, and has hung them on a nail
    fresh(w,h,spp); stuff(); Y=5.6; pl=mat('plg',(.36,.33,.28),.85); pl.times(pl.ramp(pl.noise(1.3,7,.64),.3,.75,.55,1.08)); fl=mat('flg',(.22,.13,.07),.5); g=fl.noise(2.2,6,.6,1.,(.6,9,9)); fl.times(fl.ramp(g,.25,.8,.6,1.4)); dk=mat('dkg',(.03,.03,.03),.6); box((-8,-3,-.1),(8,Y,0),fl); box((-8,Y,0),(8,Y+.2,3.6),pl); box((-8,-3,3.5),(8,Y,3.6),mat('ceil'))
    box((-.62,Y-.02,1.35),(-.02,Y-.004,2.15),mat('pap',(.74,.68,.55),.8)); words('신인왕',.17,mat('prk',(.03,.03,.035),.7),(-.32,Y-.024,1.98)); words('은퇴' if False else '취소',.20,mat('prr',(.55,.05,.04),.7),(-.32,Y-.026,1.62),(N,math.radians(14),0)); x,z=1.05,1.92; rod((x,Y-.06,z),(x,Y,z+.005),.006,mat('steel_')); wire([(x,Y-.05,z),(x-.05,Y-.05,z-.16),(x-.075,Y-.07,z-.30)],.004,mat('white')); wire([(x,Y-.05,z),(x+.045,Y-.05,z-.13),(x+.07,Y-.07,z-.24)],.004,mat('white')); glove((x-.075,Y-.11,z-.33),(0,0,-1),(0,-1,0),1,RED); glove((x+.08,Y-.12,z-.27),(0,0,-1),(0,-1,0),-1,RED)
    be=mat('bench',(.30,.18,.09),.45); [box((-2.4,4.55+k*.13,.43),(.7,4.66+k*.13,.47),be,.008) for k in range(3)]; [box((a,4.57,0),(a+.05,4.9,.43),mat('steel_')) for a in (-2.1,.4)]; m=Man(1.90,ok({**FIGHT}),('outfit_male_casualsuit06','shoes_shoes05'))
    def sits(m,R,h): h=np.array([-.02,.585,0]); feet(m,R,h,(.46,0,-.20),(.42,0,.20),3.); bend(m,R,.62); m.turn(R,'Neck',about([0,0,1],-.20)); m.turn(R,'Head',about([0,0,1],-.34)); m.reach(R,h,'Left',(.50,.62,-.03),(.1,.62,-.6)); m.reach(R,h,'Right',(.50,.60,.04),(.1,.62,.6)); return h
    stand(m,sits,(-1.05,4.78),math.radians(-62),{'outfit_male_casualsuit06':(.55,.56,.60),'shoes_shoes05':.4}); b=ball((.35,4.3,2.62),.045,Mat('blb','#fff0cc').glow(50,'#ffe2a8')); b.visible_shadow=False; GROUP.setdefault('bulb',[]).append((b,0)); lamp('POINT',(.35,4.3,2.58),130,(1.,.80,.52),.05,group='bulb'); lathe([(.02,0),(.03,-.02),(.20,-.14),(.195,-.145),(.02,-.03)],mat('shade',(.05,.14,.10),.35,coat=.4),40,(.35,4.3,2.76)); lamp('AREA',(-4.5,3.0,2.8),42,(.42,.58,1.),to=(-.5,4.9,.6),shape=(.8,1.6)); eye((-.15,-.15,1.0),(-.15,4.6,1.15),36.)
F_={'gy1':gym,'gy2':gym,'fight':arena,'gone':arena,'ten1':arena,'ten2':arena,'alone':arena,'news':news,'lone':lone}
if __name__=='__main__':
    for k in W_: n,g=(k.split(':')+['base'])[:2]; F_[n](n); [shot(f'{n}_{x}',[x]) for x in g.split(',')]
