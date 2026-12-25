# her hair, twice: thin bangs and long straight hair (a), a parting on one side and long waves (b)
# every piece is a lock: a line down its middle and how wide it is along it. big ones first, thin ones last
from woman import *
HC=dict(base='#2a2838',dark='#181622',deep='#0f0e17',mid='#3b3a50',light='#565876',ring='#9fabdc',core='#eef2ff',line='#0c0b13')
def bez(*P,n=64):
    t=np.linspace(0,1,n)[:,None]; P=[np.asarray(q,float) for q in P]
    while len(P)>1: P=[a*(1-t)+b*t for a,b in zip(P[:-1],P[1:])]
    return P[0]
def sides(c,W):
    c=np.asarray(c,float); w=width(W,len(c))/2; T=np.gradient(c,axis=0); L=np.linalg.norm(T,axis=1,keepdims=True); L[L==0]=1; T/=L; N=np.c_[-T[:,1],T[:,0]]; return c+N*w[:,None],c-N*w[:,None],N,w
def tuft(p,line,W,seed=1,edge=2.6,tone=0.0,fine=4,glow=None,lit=1,fade=None,air=0):
    """line: points down the middle. W: how wide. tone: darker or lighter than the rest. glow: (where along it, how long, how bright)"""
    r=random.Random(seed); c=along(cr(line,20),96); A,B,N,w=sides(c,W); P=join(A,B[::-1])
    if air: p.c.saveLayer(None,None)
    b=mix(HC['base'],HC['dark'] if tone<0 else HC['light'],abs(tone)); y0,y1=c[:,1].min(),c[:,1].max()
    p.fill(P,None,1,0,None,down(y0,y1,[(0,mix(b,HC['mid'],.35),1),(.30,b,1),(.70,mix(b,HC['dark'],.45),1),(1,mix(b,HC['mid'],.30) if not fade else fade,1)]))
    def f():
        m=max(w)*2
        p.ink(c-N*(w*.62)[:,None],w*.95,HC['dark'],.62,m*.07+1)          # the side away from the lamp
        p.ink(c+N*(w*.42)[:,None],w*.55,HC['light'],.42*lit,m*.05+1)       # the side towards it
        for i in range(fine):
            u=r.uniform(-.8,.8); q=c+N*(w*u)[:,None]; a,e=r.uniform(.05,.35),r.uniform(.62,1); p.ink(part(q,a,e,40),[0,r.uniform(1.2,2.4),0],HC['deep'] if r.random()<.62 else HC['light'],r.uniform(.35,.8))
        if glow:
            at,l,v=glow; n=max(3,int(m/9))
            for i in range(n):  # side by side, so that they are one band with teeth
                u=(i+.5)/n*2-1; q=c+N*(w*u*.93)[:,None]; k=l*(1-.55*abs(u))*r.uniform(.65,1.25); s=at+r.uniform(-.012,.012); ww=m/n*1.35
                p.ink(part(q,max(0,s-k*.45),min(1,s+k*.55),26),[0,ww,ww*.9,0],HC['ring'],.62*v); 
                if abs(u)<.75: p.ink(part(q,max(0,s-k*.18),min(1,s+k*.24),20),[0,ww*.62,ww*.5,0],HC['core'],.80*v)
    p.inside(P,f); e=[edge*.35,edge,edge*.85,edge*.6,edge*.35]; p.ink(A,e,HC['line'],.95); p.ink(B,e,HC['line'],.95)
    if air: Y=c[-1][1]; p.c.drawRect(skia.Rect.MakeLTRB(300,0,1100,Y+20),p.paint('#ffffff',1,0,'DstIn',down(Y-150,Y,[(0,'#ffffff',1),(1,'#ffffff',1-air)]))); p.c.restore()
    return P
def thin(p,L,seed=3):
    for q,w in L: c=cr(q,20); p.ink(c,[w*.5,w,w*.8,0],HC['line'],.95); p.ink(part(c,.15,.7)+[.7,0],[0,w*.34,0],HC['ring'],.55)
def shade(p,L,dx=5,dy=15,a=.46):
    """what the bangs throw on her forehead"""
    p.inside(FACE,lambda:[p.fill(join(*[s if i==0 else s[::-1] for i,s in enumerate(sides(along(cr(q,20),60)+[dx,dy],[v*1.12 for v in w])[:2])]),SK['deep'],a,4) for q,w in L])
def fall(p,O,I,ks,seed,edge=2.8,glow=None,wave=None):
    """what falls down beside her face, between an outer and an inner line. ks: (where between them, how much of the room it takes, how far down it reaches, tone)"""
    O=along(cr(O,20),120); I=along(cr(I,20),120)
    for i,(u,k,l,tone) in enumerate(ks):
        c=O*(1-u)+I*u; room=np.linalg.norm(O-I,axis=1); n=int(120*l); c=c[:n]; w=room[:n]*k; t=np.linspace(0,1,n); w=w*np.clip((1-t)/.30,0,1)**.75*np.clip(t/.05,.15,1); w=np.maximum(w,.4); r=random.Random(seed+i); c=c+np.c_[np.sin(t*5+r.uniform(0,6))*5*t,np.zeros(n)]
        if wave: a,f,ph=wave; c=c+np.c_[np.sin(t*f*math.tau+ph+i*.55)*a*np.clip((t-.22)/.3,0,1),np.zeros(n)]; w=w*(1+.16*np.sin(t*f*math.tau*1.0+ph+i*.55+1.4)*np.clip((t-.25)/.3,0,1))
        idx=np.linspace(0,n-1,16).astype(int); tuft(p,c[idx],w[idx],seed+i*7,edge,tone,fine=6,glow=glow and ((glow[0]+r.uniform(-.045,.045))/l,glow[1]/l*r.uniform(.7,1.2),glow[2]*r.uniform(.5,1)),lit=1.0 if O[60][0]>700 else .7)
def dome(p,P,seed,crown,ring,n=46):
    """the top of her head: smooth, everything runs out from one point, and the light lies on it like a ring"""
    r=random.Random(seed); cx,cy=crown; p.c.saveLayer(None,None); p.fill(P,HC['base'])
    def f():
        p.fill(P,None,1,0,None,down(130,470,[(0,HC['mid'],.9),(.18,HC['mid'],.55),(.45,HC['base'],0),(1,HC['dark'],.75)]))
        L=[]
        for i in range(n):
            u=(i+r.random())/n*2-1; ex=700+u*262; ey=560-150*(1-u*u)**.5*0; L.append((u,bez((cx,cy),(cx+(ex-cx)*.60,cy-6+abs(u)*8),(ex+(8 if u>0 else -8)*abs(u),300),(ex,ey))))
        for u,c in L:
            a=r.uniform(0,.12); e=r.uniform(.6,1); p.ink(part(c,a,e,50),[0,r.uniform(1.5,5),r.uniform(1,4),0],r.choice((HC['dark'],HC['dark'],HC['mid'],HC['mid'],HC['light'])),r.uniform(.22,.55))
        for u,c in L:       # the ring
            m=ring[0]+ring[1]*u*u+r.uniform(-.008,.008); k=ring[2]*(1-.45*abs(u))*r.uniform(.55,1.25); ww=17*(1-.35*abs(u)); v=(1-.35*abs(u))
            p.ink(part(c,m-k*.45,m+k*.55,30),[0,ww,ww*.9,0],HC['ring'],.60*v); p.ink(part(c,m-k*.16,m+k*.22,22),[0,ww*.55,ww*.45,0],HC['core'],.78*v)
    p.inside(P,f); p.c.drawRect(skia.Rect.MakeLTRB(380,100,1020,620),p.paint('#ffffff',1,0,'DstIn',down(100,620,[(0,'#ffffff',1),(.34,'#ffffff',1),(.545,'#ffffff',0),(1,'#ffffff',0)]))); p.c.restore()
def top(p,L,R,w=3.4): p.ink(cr(L,20),[w*.8,w,w,w*.8],HC['line'],.95); p.ink(cr(R,20),[w*.8,w,w,w*.8],HC['line'],.95)
# ---------- a: thin bangs, long and straight
A_O=[(704,131),(630,136),(556,166),(500,226),(466,312),(450,410),(444,520),(440,640),(430,770),(416,900),(404,1030),(402,1150),(424,1290)]; A_I=[(704,150),(660,176),(606,232),(560,310),(532,400),(526,500),(532,590),(546,680),(556,770),(562,870),(562,970),(550,1080),(424,1290)]
A_O2=[(704,131),(778,136),(850,166),(906,226),(940,312),(956,410),(963,520),(968,640),(980,770),(996,900),(1008,1030),(1012,1150),(990,1300)]; A_I2=[(704,150),(748,176),(800,232),(846,310),(872,400),(878,500),(872,590),(860,680),(852,770),(846,870),(848,970),(864,1080),(990,1300)]
def bangs():
    r=random.Random(21); L=[]
    for W,A,B in (([6,40,50,36,20,0],[(688,150),(620,214),(566,316),(536,430),(526,530),(531,622)],[(718,150),(786,214),(838,316),(866,430),(877,534),(872,604)]),
                  ([6,36,46,27,13,0],[(692,152),(640,222),(592,322),(566,420),(557,484),(563,532)],[(714,152),(768,222),(814,322),(842,420),(853,492),(847,556)]),
                  ([6,34,42,22,10,0],[(694,152),(656,230),(620,328),(599,406),(592,456),(599,508)],[(712,152),(752,230),(790,328),(812,408),(821,448),(816,484)]),
                  ([6,32,38,19,9,0],[(696,152),(672,236),(648,332),(633,402),(628,440),(634,470)],[(710,152),(736,236),(764,332),(780,404),(788,450),(782,494)]),
                  ([6,32,36,18,8,0],[(698,152),(688,238),(676,334),(666,398),(661,436),(668,478)],[(708,152),(720,238),(734,334),(745,398),(750,428),(745,456)]),
                  ([6,30,33,15,7,0],[(703,152),(705,240),(706,330),(701,392),(700,424),(706,455)],None)):
        for q in(A,B):
            if q: L.append(([(x+r.uniform(-5,5)*(k>2),y+r.uniform(-9,9)*(k>3)) for k,(x,y) in enumerate(q)],W))
    return L
BANGS=bangs()
def whisps(n,seed,x0,x1,y0,y1,root):
    """single hairs between the bangs"""
    r=random.Random(seed); L=[]
    for i in range(n):
        x=x0+(x1-x0)*(i+r.random())/n; y=r.uniform(y0,y1); L.append(([root,(root[0]+(x-root[0])*.62,250),(x+(x-root[0])*.02,352),(x+r.uniform(-5,5),(352+y)/2),(x+r.uniform(-9,9),y)],r.uniform(1.0,1.9)))
    return L
def back_a(p):
    L=[(704,140),(560,160),(476,250),(444,400),(434,560),(424,720),(404,880),(388,1040),(384,1190),(396,1350)]; Rr=[(704,140),(850,160),(934,250),(966,400),(976,560),(988,720),(1010,880),(1026,1040),(1028,1190),(1014,1340)]
    tip=[(1014,1340),(996,1270),(968,1372),(936,1290),(890,1384),(846,1300),(790,1376),(730,1300),(676,1384),(610,1300),(556,1386),(500,1296),(460,1380),(424,1290),(396,1350)]
    P=join(cr(L,20),np.array(tip[::-1],float)[1:-1],cr(Rr,20)[::-1]); p.fill(P,HC['dark'])
    def f():
        p.fill(P,None,1,0,None,down(500,1380,[(0,HC['deep'],.95),(.35,HC['dark'],.6),(1,HC['base'],.7)])); r=random.Random(5)
        for i in range(90): u=(i+r.random())/90; c=blend(L,Rr,u)+[0,0]; p.ink(part(cr(c,14),r.uniform(.15,.4),r.uniform(.8,1),50),[0,r.uniform(2,7),r.uniform(2,5),0],r.choice((HC['deep'],HC['base'],HC['mid'])),r.uniform(.25,.7))
        p.fill(cr([(560,640),(840,640),(910,920),(490,920)],10,True),HC['deep'],.8,40)
    p.inside(P,f); p.ink(cr(L,20),[2,3.4,3.4,2],HC['line'],.9); p.ink(cr(Rr,20),[2,3.4,3.4,2],HC['line'],.9)
def front_a(p):
    for O,I,s in((A_O,A_I,1),(A_O2,A_I2,2)): fall(p,O,I,[(.10,.42,1.0,-.15),(.80,.46,.90,-.30),(.34,.44,.97,.0),(.60,.46,.93,.06),(.92,.24,.80,.10),(.02,.20,.86,.05)],s*100,glow=(.60,.05,.42))
    P=join(cr([(704,131),(630,136),(556,166),(500,226),(466,312),(454,392)],20),cr([(454,392),(520,372),(572,340),(640,344),(704,338),(768,344),(836,340),(888,372),(952,392)],20),cr([(952,392),(940,312),(906,226),(850,166),(778,136),(704,131)],20)); dome(p,P,8,(704,150),(.40,.10,.17))
    top(p,[(704,131),(630,136),(556,166),(500,226),(466,312),(454,392)],[(704,131),(778,136),(850,166),(906,226),(940,312),(952,392)])
    for i,(q,w) in enumerate(BANGS): tuft(p,q,w,300+i,1.9,.02 if i%4<2 else -.05,fine=3,glow=(.35+.010*(i//2),.13,.85),fade='#565068',air=.38)
    thin(p,whisps(20,4,556,850,430,506,(704,166))); thin(p,[([(690,168),(590,290),(536,430),(512,560),(516,640)],2.0),([(716,168),(816,290),(870,430),(894,560),(888,650)],2.0)])
def fly_a(p): thin(p,[([(640,140),(590,140),(520,180),(474,250)],1.8),([(770,140),(830,144),(896,192),(934,268)],1.8),([(450,520),(428,640),(420,760),(398,860)],2.0),([(960,520),(984,640),(990,760),(1016,870)],2.0),([(540,640),(566,720),(572,800),(560,880)],2.2),([(866,640),(840,730),(836,820),(850,900)],2.2)])
# ---------- b: parted on one side, long waves
B_O=[(772,146),(690,130),(600,142),(520,190),(470,276),(446,390),(436,520),(420,650),(410,790),(390,920),(392,1050),(380,1170),(420,1300)]; B_I=[(772,160),(716,190),(640,256),(576,350),(536,450),(522,550),(530,640),(552,740),(566,850),(560,960),(566,1060),(552,1160),(430,1300)]
B_O2=[(772,146),(826,140),(892,176),(938,246),(962,340),(972,450),(980,570),(990,690),(1000,810),(1018,930),(1016,1060),(1030,1180),(994,1310)]; B_I2=[(772,160),(806,196),(846,262),(874,346),(888,440),(886,540),(872,630),(850,730),(838,840),(846,950),(838,1050),(852,1160),(984,1310)]
SWEEP=[ # to the left, one over the other; then to the right
 ([(774,152),(700,160),(608,214),(544,310),(512,420),(502,520),(512,612),(500,690)],[8,60,84,74,56,38,20,0]),
 ([(774,156),(712,182),(636,248),(574,344),(538,446),(524,540),(530,612)],[8,54,74,62,44,24,0]),
 ([(774,160),(726,206),(664,280),(608,368),(572,450),(552,520),(546,570)],[8,46,60,48,32,16,0]),
 ([(774,164),(742,226),(694,304),(642,382),(602,440),(574,484)],[8,36,46,34,18,0]),
 ([(774,152),(834,162),(894,224),(928,316),(940,420),(938,520),(946,610)],[8,50,66,56,40,22,0]),
 ([(774,158),(820,196),(866,270),(892,360),(900,450),(894,536),(900,600)],[8,40,50,40,28,14,0]),
 ([(776,164),(806,222),(844,292),(870,360),(884,424)],[8,26,30,18,0])]
def back_b(p):
    r=random.Random(9); P=join(cr([(704,150),(560,166),(478,260),(444,420),(424,600),(392,760),(400,920),(364,1080),(392,1220),(372,1340)],20),cr([(372,1340),(440,1400),(520,1350),(620,1400),(710,1350),(800,1400),(900,1352),(980,1400),(1040,1340)],12),cr([(1040,1340),(1020,1210),(1048,1070),(1012,920),(1020,760),(986,600),(968,420),(932,260),(850,166),(704,150)],20)); p.fill(P,HC['dark'])
    def f():
        p.fill(P,None,1,0,None,down(500,1380,[(0,HC['deep'],.95),(.35,HC['dark'],.6),(1,HC['base'],.8)]))
        for i in range(70):
            u=(i+r.random())/70; x=390+u*630; ph=r.uniform(-.5,.5)+u*2; c=[(700+(x-700)*k,200+j*95+0) for j,k in enumerate(np.linspace(.35,1.06,13))]; c=np.array(c,float); c[:,0]+=np.sin(np.arange(13)*.85+ph)*22*np.clip((np.arange(13)-3)/4,0,1); p.ink(part(cr(c,14),r.uniform(.2,.45),r.uniform(.8,1),60),[0,r.uniform(3,9),r.uniform(3,6),0],r.choice((HC['deep'],HC['base'],HC['mid'])),r.uniform(.25,.7))
        p.fill(cr([(560,640),(840,640),(910,920),(490,920)],10,True),HC['deep'],.8,40)
    p.inside(P,f); p.ink(np.vstack([P,P[:1]]),[3.2]*4,HC['line'],.9)
def part_b(p): p.fill(cr([(773,150),(784,196),(812,262),(790,330),(716,330),(738,262),(764,200)],14,True),None,1,0,None,down(150,330,[(0,'#e6c6bf',1),(.42,'#ecd2cb',1),(.62,'#efd8d0',.8),(1,'#f1dcd3',0)])); p.ink(cr([(773,152),(762,206),(734,270)]),[2,8,16],SK['deep'],.45,4); p.ink(cr([(774,152),(786,204),(812,268)]),[2,7,14],SK['deep'],.40,4)
def front_b(p):
    for O,I,s,ph in((B_O,B_I,1,.4),(B_O2,B_I2,2,2.6)): fall(p,O,I,[(.10,.44,1.0,-.12),(.86,.40,.86,-.32),(.36,.46,.98,.0),(.62,.46,.94,.07),(.94,.24,.78,.10),(.03,.24,.88,.06)],s*100+40,glow=(.60,.06,.5),wave=(20,2.3,ph))
    P=join(cr([(772,146),(690,130),(600,142),(520,190),(470,276),(450,372)],20),cr([(450,372),(520,380),(590,330),(690,250),(774,164)],20),cr([(774,164),(820,230),(880,340),(958,372)],20),cr([(958,372),(938,246),(892,176),(826,140),(772,146)],20)); dome(p,P,18,(772,152),(.30,.10,.16)); top(p,[(772,146),(690,130),(600,142),(520,190),(470,276),(450,372)],[(772,146),(826,140),(892,176),(938,246),(958,372)])
    for i,(q,w) in enumerate(SWEEP): tuft(p,q,w,500+i,2.3,(.0,.04,-.03,.05,.0,.05,.0)[i],fine=6,glow=(.34 if i<4 else .36,.11,.9),fade='#45425a')
    thin(p,[([(774,166),(748,250),(706,330),(662,392),(640,430)],1.7),([(774,160),(690,220),(600,330),(548,470),(534,580),(546,650)],2.2),([(776,166),(824,260),(858,340),(872,410)],1.6),([(774,154),(650,190),(556,300),(500,450),(488,600)],2.0)])
def fly_b(p): thin(p,[([(690,138),(610,140),(530,186),(478,262)],1.8),([(830,146),(888,176),(936,240),(966,330)],1.8),([(436,600),(404,720),(418,840),(384,960)],2.0),([(980,600),(1010,720),(996,850),(1034,960)],2.0),([(540,650),(570,740),(562,830),(580,920)],2.2),([(872,640),(840,740),(850,830),(832,920)],2.2)])
def beads(p,L,seed,n=26):
    """rain in her hair and on her face"""
    r=random.Random(seed)
    for O,I in L:
        for _ in range(n): q=part(cr(blend(np.asarray(O),np.asarray(I),r.uniform(.06,.94)),14),0,1,100)[r.randrange(22,94)]; z=r.choice((1.4,1.8,2.2,2.6)); p.oval(q[0],q[1]+z*.4,z*.9,z*1.2,HC['deep'],.6); p.oval(q[0],q[1],z*.8,z*1.1,'#aeb8da',.6); p.oval(q[0]-z*.2,q[1]-z*.35,z*.38,z*.45,'#ffffff',.95)
    for x,y,z in((566,560,3.0),(838,610,2.6),(806,676,2.2),(604,642,2.2)): p.oval(x+.5,y+z*.7,z,z*1.25,SK['deep'],.45,.6); p.oval(x,y,z*.8,z*1.05,'#fff7f2',.65); p.oval(x-z*.2,y-z*.4,z*.32,z*.4,'#ffffff',1)
WEDGE=cr([(773,150),(784,196),(812,262),(800,330),(700,330),(738,262),(764,200)],14,True)
def face_(p,st): skin(p); part_b(p) if st=='b' else None; shade(p,STYLE[st][3]); outline(p); nose(p)
STYLE=dict(a=(back_a,front_a,lambda p:(fly_a(p),beads(p,((A_O,A_I),(A_O2,A_I2)),7)),BANGS),b=(back_b,front_b,lambda p:(fly_b(p),beads(p,((B_O,B_I),(B_O2,B_I2)),8)),SWEEP))
