from face import *
HA=dict(base='#24222e',dark='#13121a',mid='#34333f',light='#4b4b60',shine='#8f97ba',line='#0e0d13',warm='#ffc58d')
CO=dict(base='#b8a48b',sh='#8d7a6c',deep='#66564f',line='#3b2d2b',light='#d6c5ab')
BL=dict(base='#f2ede6',sh='#cdc6d2',deep='#a79db3',line='#6a5c6e',light='#ffffff')
R=random.Random(11)
_even={}
def even(A,n=14):
    k=np.asarray(A,float).tobytes(); 
    if k not in _even: _even[k]=along(cr(A,20),n)
    return _even[k]
def blend(A,B,u): return even(A)*(1-u)+even(B)*u
def strands(p,A,B,n,seed=1,lo=0.0,hi=1.0,cols=None,wide=(2.0,6.0),a=(.25,.8),wob=5,tail=.82):
    """hair between two lines that both start where the hair grows"""
    r=random.Random(seed); A=np.asarray(A,float); B=np.asarray(B,float); cols=cols or [HA['dark'],HA['dark'],HA['mid'],HA['light']]
    for i in range(n):
        u=lo+(hi-lo)*((i+r.random())/n); C=blend(A,B,u); C=C+np.array([[r.uniform(-wob,wob)*(k/len(C)),r.uniform(-wob,wob)*.4*(k/len(C))] for k in range(len(C))]); c=cr(C,14); s0=r.uniform(0,.22); s1=r.uniform(tail,1.0); w=r.uniform(*wide)
        p.ink(part(c,s0,s1,60),[0,w*.8,w,w*.7,0],r.choice(cols),r.uniform(*a))
def shine(p,A,B,n,at,long,seed=2,col=None,wide=(3,7),a=(.35,.75),lo=0.03,hi=.97):
    """the ring of light on the hair: many short strokes that begin and end unevenly"""
    r=random.Random(seed); A=np.asarray(A,float); B=np.asarray(B,float)
    for i in range(n):
        u=lo+(hi-lo)*((i+r.random())/n); c=cr(blend(A,B,u),14); m=at+.018*math.sin(u*9+seed)+r.uniform(-.012,.012); l=long*r.uniform(.35,1.1)*(1-abs(u-.5)*.7); w=r.uniform(*wide); p.ink(part(c,max(0,m-l*.45),min(1,m+l*.55),30),[0,w,w*.9,0],col or HA['shine'],r.uniform(*a))
def lock(p,A,B,seed=1,n=16,edge=3.0,base=None,shade=True):
    """one lock: two edges that meet in a point"""
    a=cr(A,20); b=cr(B,20); P=join(a,b[::-1]); p.fill(P,base or HA['base'])
    def f():
        if shade: p.ink(b,[10,16,14,6],HA['dark'],.55,6)
        strands(p,A,B,n,seed)
    p.inside(P,f); p.ink(a,[edge*.4,edge,edge*.8,.6],HA['line'],.9); p.ink(b,[edge*.4,edge,edge*.8,.6],HA['line'],.9); return P
# ---------- behind everything: the long hair on her back
def back_hair(p):
    L=[(724,142),(580,150),(476,250),(430,400),(418,560),(402,720),(372,880),(352,1040),(350,1190),(366,1330)]; Rr=[(724,142),(860,150),(942,250),(972,400),(985,560),(1002,720),(1030,880),(1046,1040),(1044,1180),(1022,1310)]
    tip=[(1022,1310),(1006,1262),(980,1352),(950,1284),(905,1370),(860,1290),(800,1360),(740,1290),(690,1370),(620,1296),(560,1372),(505,1290),(455,1376),(420,1290),(384,1362),(366,1330)]
    P=join(cr(L,20),np.array(tip[::-1],float)[1:-1],cr(Rr,20)[::-1]); p.fill(P,HA['dark'])
    mid=[(700,150),(700,260),(700,400),(700,560),(700,720),(700,880),(700,1040),(700,1190),(700,1330)]; mid=mid[:1]+mid[1:]+[(700,1350)]
    def f():
        strands(p,L,mid,70,5,cols=[HA['line'],HA['base'],HA['mid']],wide=(3,9),a=(.3,.8),wob=10); strands(p,Rr,mid,70,6,cols=[HA['line'],HA['base'],HA['mid']],wide=(3,9),a=(.3,.8),wob=10); p.fill(cr([(560,640),(840,640),(900,900),(500,900)],10,True),HA['line'],.75,40)
        strands(p,Rr,mid,14,7,0,.16,cols=[HA['light'],'#6b6274'],wide=(2,4),a=(.4,.8)); strands(p,L,mid,12,8,0,.14,cols=[HA['light']],wide=(2,4),a=(.3,.6))
    p.inside(P,f)
# ---------- neck, blouse, coat
def body(p):
    p.fill([(600,1500),(800,1500),(800,1760),(600,1760)],'#2c3036')
    neck=join(cr([(636,640),(640,720),(636,780),(620,870)],14),cr([(784,870),(766,780),(762,720),(766,640)],14)); p.fill(neck,SK['base'])
    def n():
        p.fill(join(cr([(600,640),(622,700),(660,744),(706,770),(748,752),(780,700),(800,640)],14),[(800,600),(600,600)]),SK['deep'],.62,1.2); p.fill(cr([(620,700),(660,760),(668,830),(600,830)],10,True),SK['sh'],.8,4); p.ink(cr([(676,776),(686,800),(690,826)]),[0,2.4,0],SK['deep'],.7); p.ink(cr([(742,770),(730,800),(724,826)]),[0,2.0,0],SK['deep'],.5)
    p.inside(neck,n); p.ink(cr([(636,690),(640,740),(634,784),(612,818)]),[0,3,2.6,0],SK['line'],.9); p.ink(cr([(764,690),(762,740),(768,784),(788,818)]),[0,2.8,2.4,0],SK['line'],.9)
    p.fill([(610,850),(790,850),(900,1100),(900,1540),(500,1540),(500,1100)],'#463a37')
    # the blouse between the lapels
    V=join(cr([(612,852),(560,910),(556,1040),(590,1240),(640,1500)],12),cr([(764,1500),(812,1240),(846,1040),(842,910),(790,852)],12)); p.fill(V,BL['base'])
    def v():
        p.fill(V,None,1,0,None,across((556,0),(846,0),[(0,BL['sh'],.9),(.30,BL['sh'],.25),(.55,BL['base'],0),(1,'#ffffff',.25)]))
        for a,w,al in ((([(700,905),(660,960),(630,1050),(622,1180)]),[0,16,22,0],.75),(([(706,905),(742,980),(770,1080),(776,1200)]),[0,12,17,0],.6),(([(700,960),(690,1080),(676,1220),(668,1400)]),[0,10,16,8],.6),(([(716,1000),(724,1140),(728,1300)]),[0,8,12,4],.5),(([(600,900),(588,1000),(600,1120)]),[0,20,0],.7),(([(806,900),(822,1010),(806,1130)]),[0,12,0],.45)): p.ink(cr(a),w,BL['sh'],al,1.6)
        for a in ([(694,912),(652,970),(622,1060)],[(710,912),(750,990),(778,1090)],[(698,980),(686,1100),(674,1240)],[(716,1010),(726,1150),(730,1290)],[(640,920),(622,980),(616,1050)],[(768,925),(790,990),(798,1060)]): p.ink(cr(a),[0,2.6,2.0,0],BL['line'],.75)
        # the placket and its buttons
        p.ink(cr([(702,980),(700,1200),(700,1500)]),[2.2,2.2,2.2],BL['line'],.6); 
        for y in(1085,1190,1295): p.oval(712,y,6.4,6.4,'#fdfaf6'); p.oval(713,y+1.4,6.4,6.4,BL['deep'],.35,1.2); p.oval(712,y,6.4,6.4,'#fbf7f2'); p.oval(710.4,y-1.2,1.1,1.1,BL['line']); p.oval(713.8,y+1.4,1.1,1.1,BL['line'])
    p.inside(V,v)
    # a high collar
    C=join(cr([(612,792),(640,822),(700,838),(762,822),(790,792)],14),cr([(806,842),(766,882),(700,898),(634,882),(594,842)],14)); p.fill(C,BL['base']); p.inside(C,lambda:(p.fill(C,None,1,0,None,across((594,0),(806,0),[(0,BL['sh'],.95),(.34,BL['sh'],.2),(1,'#ffffff',.2)])),p.ink(cr([(612,792),(640,822),(700,838),(762,822),(790,792)]),[7,9,8,8,6],BL['deep'],.55,3),[p.ink([(x,836-abs(x-700)*.12),(x-(700-x)*.06,884-abs(x-700)*.16)],[0,2.0,0],BL['line'],.35) for x in range(628,780,17)]))
    p.ink(cr([(612,792),(640,822),(700,838),(762,822),(790,792)]),[1.4,2.6,2.8,2.6,1.4],BL['line']); p.ink(cr([(806,842),(766,882),(700,898),(634,882),(594,842)]),[1.6,3,3.2,3,1.6],BL['line'])
    # a thin silver chain, and on it a drop of dark glass
    for sgn in(-1,1):
        q=cr([(700+sgn*70,872),(700+sgn*52,893),(700+sgn*24,914),(700+sgn*3,924)]); p.ink(q+[1.5,4],[2,3.4,3.4,2],BL['deep'],.45,2); p.ink(q,[2.6,2.6,2.6,2.6],'#6d7382'); c=along(q,40); [p.ink(c[k:k+2],[1.5,1.5],'#f4f8ff') for k in range(1,39,2)]
    D=cr([(700,922),(704,933),(711,947),(712,958),(706,967),(700,969),(694,967),(688,958),(689,947),(696,933)],12,True); p.fill(D+[3,6],BL['deep'],.55,3); p.fill(D,None,1,0,None,down(924,969,[(0,'#1d3f4e',1),(.45,'#2f6f80',1),(1,'#a5e0dd',1)])); p.ink(np.vstack([D,D[:1]]),[2.4]*3,'#4f5563'); p.ink(cr([(696,938),(692,949),(693,958)]),[0,3.2,0],'#ffffff',.9); p.oval(704,961,3.2,2.2,'#e9fffb',.8,.8); p.oval(700,923,3.6,3.6,'#c9d0dc'); p.oval(700,923,1.6,1.6,'#4f5563')
    coat(p); wet(p)
def cloth(p,P,folds=(),dark=(),light=(),edge=3.4,grad=None,c=CO):
    p.fill(P,c['base'])
    def f():
        if grad is not None: p.fill(P,None,1,0,None,grad)
        for a,w,al,b in dark: p.ink(cr(a),w,c['sh'],al,b)
        for a,w,al,b in light: p.ink(cr(a),w,c['light'],al,b)
        for a,w in folds: p.ink(cr(a),w,c['line'],.72)
    p.inside(P,f); p.ink(np.vstack([P,P[:1]]),[edge]*4,c['line'])
def coat(p):
    # the back of the collar, behind the neck
    for sd in(-1,1):
        m=(lambda P:np.asarray(P,float)) if sd>0 else flip; d=8 if sd>0 else 0; M=lambda P:[tuple(q) for q in m([(x,y+d) for x,y in P])]; dk=.95 if sd<0 else .55
        # sleeve and shoulder
        SL=join(cr(M([(800,800),(880,826),(968,850),(1030,892),(1062,970),(1076,1110),(1088,1290),(1098,1480),(1108,1720)]),14),cr(M([(930,1720),(930,1560),(938,1400),(934,1260),(920,1150),(900,1060)]),14))
        cloth(p,SL,folds=[(M([(918,1140),(960,1170),(1006,1180)]),[3,3,0]),(M([(934,1260),(980,1290),(1030,1284)]),[3,2.6,0]),(M([(1072,1210),(1030,1236),(992,1236)]),[3,2.4,0]),(M([(936,1400),(976,1440),(1020,1446)]),[2.6,2.4,0]),(M([(1090,1380),(1050,1420),(1010,1430)]),[2.6,2.2,0]),(M([(1012,900),(1040,966),(1046,1046)]),[0,2.4,0])],
              dark=[(M([(905,1080),(935,1240),(944,1420),(936,1720)]),[60,84,80,70],.9*dk+.05,3),(M([(925,1150),(970,1186),(1020,1190)]),[14,24,0],.85,1),(M([(940,1270),(985,1304),(1040,1296)]),[14,24,0],.85,1),(M([(940,1410),(980,1456),(1040,1462)]),[14,22,0],.85,1),(M([(1080,1220),(1036,1250),(996,1250)]),[10,14,0],.6,1)],
              light=[(M([(866,826),(966,856),(1030,908),(1056,1000)]),[0,14,16,0],.55 if sd>0 else .22,4),(M([(1060,1100),(1076,1280),(1090,1460)]),[0,12,0],.5 if sd>0 else .12,4)],
              grad=across(tuple(M([(900,0)])[0]),tuple(M([(1100,0)])[0]),[(0,CO['sh'],.75 if sd<0 else .5),(.55,CO['base'],0),(1,CO['light'],.4 if sd>0 else 0)]))
        # the strap on the shoulder, with its button
        ST=cr(M([(840,812),(916,832),(994,866),(1008,886),(990,900),(908,866),(832,842)]),10,True); cloth(p,ST,dark=[(M([(834,840),(912,866),(992,898)]),[8,12,8],.8,1)],edge=2.8); bx,by=M([(962,868)])[0]; p.oval(bx,by,8,7.4,CO['deep']); p.oval(bx-1,by-1.2,6,5.4,mix(CO['deep'],'#ffffff',.18)); p.oval(bx-1.6,by-2.2,2,1.4,'#ffffff',.5)
        # the front
        FR=join(cr(M([(800,806),(838,900),(852,1010),(838,1160),(806,1330),(776,1480),(768,1720)]),14),cr(M([(972,1720),(950,1580),(930,1440),(930,1300),(922,1160),(900,1040),(880,930),(868,850)]),14))
        cloth(p,FR,folds=[(M([(912,1090),(880,1150),(866,1230)]),[3,2.6,0]),(M([(922,1180),(896,1260),(872,1340)]),[2.8,2.6,0]),(M([(800,1430),(836,1380),(880,1350)]),[0,2.6,0]),(M([(812,1448),(860,1412),(912,1400)]),[0,2.6,0])],
              dark=[(M([(900,1040),(922,1160),(930,1300),(934,1440)]),[24,44,40,40],.85,2.5),(M([(910,1100),(882,1160),(868,1250)]),[10,20,0],.8,1),(M([(806,1440),(850,1396),(900,1372)]),[0,20,16],.8,1),(M([(806,1000),(830,1120),(800,1320)]),[30,40,20],.55 if sd>0 else .8,9)],
              light=[(M([(856,900),(880,1040),(886,1160)]),[0,16,0],.5 if sd>0 else .18,5)],grad=across(tuple(M([(770,0)])[0]),tuple(M([(930,0)])[0]),[(0,CO['sh'],.55),(.5,CO['base'],0),(1,CO['sh'],.25)]))
        # two rows of buttons: one of each is seen
        for y in(1236,1348): bx,by=M([(872-(y-1236)*.10,y)])[0]; p.oval(bx+1.5,by+3,13,13,CO['deep'],.55,2.5); p.oval(bx,by,12.5,12.5,'#4a3a35'); p.oval(bx,by,9.4,9.4,'#6a554b'); p.oval(bx-3,by-4,4.4,2.8,'#d8c3ab',.55,1); [p.oval(bx+i*2.6,by+j*2.6,1.2,1.2,'#251a18') for i in(-1,1) for j in(-1,1)]
        # lapel, then the collar over it
        LP=cr(M([(792,962),(858,936),(930,958),(938,980),(902,1050),(852,1180),(796,1330),(772,1400),(764,1330),(778,1180),(790,1060)]),12,True)
        cloth(p,LP,folds=[(M([(800,985),(806,1100),(790,1250),(774,1370)]),[0,2.2,2.2,0])],dark=[(M([(790,980),(800,1100),(782,1260),(768,1390)]),[40,46,30,10],.75 if sd<0 else .5,7)],light=[(M([(926,972),(890,1056),(842,1180),(794,1310)]),[0,9,9,0],.7 if sd>0 else .3,2.5)])
        CL=cr(M([(770,788),(800,776),(842,806),(884,858),(912,910),(906,936),(860,944),(812,972),(790,990),(782,930),(774,860)]),12,True)
        p.inside(LP,lambda:p.ink(cr(M([(912,922),(862,958),(812,986),(786,1004)])),[16,20,18,14],CO['deep'],.55,4))
        cloth(p,CL,folds=[(M([(790,800),(812,868),(808,960)]),[0,2.2,0])],dark=[(M([(774,800),(796,880),(792,980)]),[34,40,30],.7 if sd<0 else .42,7),(M([(800,978),(860,950),(906,938)]),[10,8,6],.6,1)],light=[(M([(812,786),(860,832),(900,902)]),[0,9,0],.75 if sd>0 else .3,2.5)])
        p.ink(cr(M([(806,790),(850,834),(892,902)])),[0,1.6,1.6,0],CO['line'],.35)
        for line in(M([(920,986),(886,1050),(838,1172),(788,1300)]),M([(800,960),(856,934),(898,926)])):
            c=along(cr(line),64); [p.ink(c[k:k+2],[1.5,1.5],CO['deep'],.55) for k in range(1,62,2)]
    # the belt, pulled tight
    p.c.save(); p.c.restore()
    B=join(cr([(468,1470),(580,1492),(700,1500),(820,1492),(936,1474)],14),cr([(940,1536),(820,1556),(700,1564),(580,1556),(464,1534)],14)); cloth(p,B,dark=[([(464,1530),(700,1560),(940,1532)],[14,18,14],.85,4)],light=[([(500,1484),(700,1508),(900,1488)],[0,6,0],.5,2)],edge=3.6)
# ---------- in front: what falls to both sides of the face, and the thin strands over the forehead
PART=(724,136)
LI=[PART,(719,184),(706,232),(650,316),(584,402),(534,492),(512,600),(520,730),(534,870),(528,1010),(500,1130),(462,1262)]; LO=[PART,(676,128),(590,146),(506,216),(462,330),(442,470),(436,640),(416,830),(400,1000),(414,1140),(462,1262)]
RI=[PART,(726,184),(736,230),(796,316),(856,404),(891,496),(902,606),(894,730),(880,870),(886,1000),(914,1100),(956,1206)]; RO=[PART,(772,128),(852,144),(928,214),(962,330),(972,470),(980,640),(1000,830),(1012,980),(996,1100),(956,1206)]
def crown(p):
    """where the hair is parted: a thin line of skin, and dark on both sides of it"""
    c=cr([(724,142),(722.5,184),(721,226)],14); p.ink(c,[0,2.4,4,6],'#d8b4af',.95); p.ink(c+[2.2,0],[0,1.0,1.6,2.2],'#a37f80',.6)
def ends(p,A,B,seed,n=7,far=34):
    """a lock never ends in one point: thin wet strands leave it before that"""
    r=random.Random(seed); A=np.asarray(A,float); B=np.asarray(B,float)
    for i in range(n):
        u=r.uniform(.04,.96); c=part(cr(blend(A,B,u),16),r.uniform(.60,.80),1,30); c=c+np.c_[np.linspace(0,1,30)**2*r.uniform(-far,far)*1.2,np.linspace(0,1,30)**2*r.uniform(-60,far)]; w=r.uniform(3,8); p.ink(c,[w*.8,w,w*.8,w*.4,0],HA['line'],.95); p.ink(c,[w*.4,w*.55,w*.4,0,0],r.choice((HA['base'],HA['mid'])),.9)
def front_hair(p):
    # behind the big ones: thinner locks that have come loose
    lock(p,[(452,560),(414,760),(388,940),(384,1100),(404,1300)],[(500,560),(470,760),(456,940),(444,1100),(404,1300)],22,16); lock(p,[(506,560),(516,760),(540,930),(556,1080),(530,1236)],[(506,560),(552,760),(584,930),(592,1080),(530,1236)],25,12)
    ends(p,[(506,560),(516,760),(540,930),(556,1080),(530,1236)],[(506,560),(552,760),(584,930),(592,1080),(530,1236)],90,4,22); ends(p,[(896,560),(858,770),(840,930),(846,1050),(876,1166)],[(896,560),(892,770),(886,930),(886,1050),(876,1166)],91,4,22)
    lock(p,[(950,560),(990,760),(1020,920),(1034,1060),(1026,1236)],[(980,560),(1040,760),(1074,920),(1078,1060),(1026,1236)],24,16); lock(p,[(896,560),(858,770),(840,930),(846,1050),(876,1166)],[(896,560),(892,770),(886,930),(886,1050),(876,1166)],23,10)
    for I,O,sd in((LI,LO,-1),(RI,RO,1)):
        a=cr(I,18); b=cr(O,18); P=join(a,b[::-1]); p.fill(P,HA['base'])
        def f():
            p.fill(P,None,1,0,None,down(130,1260,[(0,HA['mid'],.95),(.12,HA['mid'],.5),(.26,HA['base'],0),(.62,HA['dark'],.5),(1,HA['dark'],.7)]))
            strands(p,I,O,74,31+sd,wide=(2.5,8),wob=9); p.ink(a,[6,24,30,26,18,14,8,4],HA['dark'],.6,8)
            shine(p,I,O,60,.168,.088,41+sd); shine(p,I,O,30,.196,.034,47+sd,'#c9d0ea',(1.6,3.2),(.5,.95),.12,.86); shine(p,I,O,22,.36,.05,53+sd,'#5f6280',(2,4),(.3,.6)); shine(p,I,O,16,.62,.09,57+sd,'#575a74',(2,4),(.25,.55))
            strands(p,I,O,20,61+sd,0,1,[HA['line']],(1.6,3),(.5,.95),5)
            # the big one falls apart into three towards its end
            for u in(.30,.62): p.ink(part(cr(blend(I,O,u),16),.50,1),[0,3,5,6,3],HA['line'],.95)
        p.inside(P,f); p.ink(a,[1.8,4,4.2,3.4,3,2.6,2],HA['line'],.95); p.ink(b,[1.5,3.4,3.6,3.2,3,2.6,2],HA['line'],.95)
        ends(p,I,O,80+sd)
    crown(p)
    # thin strands over the forehead: all of them come out of the parting
    for A,B,s in(([(712,218),(686,282),(662,352),(640,420),(622,478)],[(722,222),(708,290),(694,364),(662,432),(622,478)],71),([(722,216),(736,276),(756,346),(772,418),(770,486)],[(716,222),(746,288),(780,356),(790,424),(770,486)],72),([(710,214),(668,272),(618,344),(578,412),(548,452)],[(714,226),(684,290),(644,364),(600,424),(548,452)],73),([(734,216),(782,272),(822,336),(850,400),(866,448)],[(726,226),(764,290),(806,356),(842,414),(866,448)],74)):
        lock(p,A,B,s,8,2.4,shade=False); p.inside(join(cr(A,20),cr(B,20)[::-1]),lambda:shine(p,A,B,7,.40,.13,s,wide=(2,4)))
    for q,w in(([(718,222),(706,292),(690,358),(662,420)],2.4),([(712,220),(650,306),(596,396),(560,476),(552,544)],2.8),([(730,220),(796,300),(846,382),(874,470)],2.6),([(712,222),(676,310),(652,392),(606,458)],1.9)): p.ink(cr(q),[1,w,w*.8,w*.5,0],HA['line'],.95); p.ink(part(cr(q),.25,.6)+[1,0],[0,1.1,0],HA['shine'],.7)
def loose(p):
    """wet strands that cling, and a few that fly"""
    for q,w in(([(512,470),(536,560),(560,630),(566,700),(556,756)],4.0),([(520,540),(548,612),(552,680)],2.6),([(892,480),(872,570),(850,640),(846,710)],3.6),([(622,150),(560,158),(500,196),(452,262)],2.4),([(800,142),(872,160),(930,210),(966,280)],2.4),([(438,520),(420,600),(416,690),(396,780)],2.4),([(980,560),(998,650),(1004,740),(1026,830)],2.6),([(700,150),(690,128),(662,112)],2.0),([(740,150),(764,126),(800,118)],2.0),([(560,700),(590,780),(596,860),(584,930)],3.0),([(846,700),(826,780),(828,860)],2.8)): p.ink(cr(q),[0,w,w*.8,0],HA['line'],.95); p.ink(part(cr(q),.3,.7)+[.8,0],[0,1.0,0],HA['shine'],.55)
def face_shadow(p):
    """what the hair throws on her face"""
    def f():
        for I,s in((LI,1),(RI,-1)): p.ink(cr(I)+[s*13,14],[18,30,34,34,30],SK['deep'],.50,3.5)
        p.fill(cr([(640,200),(676,300),(660,400),(690,452),(716,420),(722,470),(742,420),(768,440),(760,330),(790,240)],10,True)+[4,10],SK['deep'],.30,5)
    p.inside(FACE,f)
def outline(p):
    h=int(len(R_FACE)*.62); p.ink(R_FACE[:h],[3.0,2.8,2.6,2.2,0],SK['line']); p.ink(flip(R_FACE)[:h],[3.0,3.4,3.0,2.4,0],SK['line'])
import cv2
def rim(a,dx=7,dy=5,col=(255,197,141),k=.95,soft=1.2,keep=None):
    """a: rgba picture, not premultiplied. warm light from behind on every edge that faces right and up"""
    A=a[:,:,3].astype(np.float32)/255; h,w=A.shape; f=w/1400; M=np.float32([[1,0,-dx*f],[0,1,dy*f]]); B=cv2.warpAffine(A,M,(w,h)); E=np.clip(A-B,0,1); M2=np.float32([[1,0,-dx*3.2*f],[0,1,dy*2.6*f]]); G=np.clip(A-cv2.GaussianBlur(cv2.warpAffine(A,M2,(w,h)),(0,0),9*f),0,1)*.32
    E=cv2.GaussianBlur(E,(0,0),soft*f)*A; n=cv2.resize(np.random.default_rng(4).random((h//24+2,w//40+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); E=np.clip(E*(.62+.55*n),0,1)*k+G*A
    if keep is not None: E*=keep
    c=a[:,:,:3].astype(np.float32); c=255-(255-c)*(1-E[:,:,None]*np.array(col,np.float32)/255); out=a.copy(); out[:,:,:3]=np.clip(c,0,255); return out
def head(p,f):
    """her head leans a little to one side"""
    p.c.save(); p.c.rotate(-4.2,704,770); p.c.translate(4,2); f(); p.c.restore()
def torso(p,f): p.c.save(); p.c.translate(700,812); p.c.scale(1.17,1.15); p.c.rotate(1.3); p.c.translate(-700,-812); f(); p.c.restore()
def wet(p):
    for sd in(-1,1):
        m=(lambda P:np.asarray(P,float)) if sd>0 else flip; r=random.Random(5+sd)
        for q,w,a in(([(800,806),(880,838),(968,868),(1036,920)],[10,46,60,30],.42),([(1010,890),(1050,960),(1066,1080),(1070,1180)],[30,44,30,0],.34),([(880,950),(930,1000),(950,1100)],[0,40,0],.22)): p.ink(cr(m(q)),w,'#5b4a45',a*.8,8,'SrcATop')
        for _ in range(9): x=r.uniform(960,1070); y=r.uniform(900,1040); l=r.uniform(40,150); p.ink(cr(m([(x,y),(x+r.uniform(-4,8),y+l*.5),(x+r.uniform(-2,14),y+l)])),[0,r.uniform(3,7),r.uniform(3,6),0],'#5b4a45',.20,1.6,'SrcATop')
        for _ in range(70):
            x=r.uniform(806,1074); y=r.uniform(828,1260); lo=822+max(0,(x-880))*.30
            if y<lo+8 or x>1052+(y-1000)*.05: continue
            z=r.choice((1.5,1.9,2.2,2.6,3.2)); X_,Y_=m([(x,y)])[0]; p.oval(X_+.4,Y_+z*.5,z,z*1.15,'#4d3f3b',.42); p.oval(X_,Y_,z*.72,z*.8,'#d9cab4',.55); p.oval(X_-z*.2,Y_-z*.3,z*.3,z*.36,'#ffffff',.95)
def tears(p):
    """drops on her face and in her hair: rain, one would think"""
    for x,y,z in((566,540,3.0),(834,604,2.6),(806,690,2.2),(640,300,2.4),(604,650,2.2)): p.oval(x+.5,y+z*.7,z,z*1.25,SK['deep'],.45,.6); p.oval(x,y,z*.8,z*1.05,'#fff7f2',.65); p.oval(x-z*.2,y-z*.4,z*.32,z*.4,'#ffffff',1)
    for a,b,c in((LI,LO,7),(RI,RO,8)):
        r=random.Random(c)
        for _ in range(26): q=part(cr(blend(np.asarray(a),np.asarray(b),r.uniform(.1,.95)),14),0,1,100)[r.randrange(24,97)]; z=r.choice((1.4,1.8,2.2)); p.oval(q[0],q[1],z*.8,z*1.1,'#aeb8da',.55); p.oval(q[0]-z*.2,q[1]-z*.35,z*.35,z*.42,'#ffffff',.95)
EYES=dict(open=dict(e=.86),half=dict(e=.42),shut=dict(e=0),wide=dict(e=1.0,wide=.75),wideh=dict(e=.5,wide=.4),soft=dict(e=.74,s=.7),softh=dict(e=.38,s=.7),happy=dict(e=0,s=1),away=dict(e=.70,look=(-9,5)),awayh=dict(e=.36,look=(-9,5)))
BROWS=dict(calm=(0,1.0),up=(9,.7),sad=(3,1.9))
MOUTHS=('shut','smile','sad','a','o','e')
def under(p,c=None):
    head(p,lambda:back_hair(p)); torso(p,lambda:body(p)); head(p,lambda:(skin(p),face_shadow(p),outline(p),nose(p)))
def over(p): head(p,lambda:(front_hair(p),loose(p),tears(p)))
def big(p,sd,f,kx=1.13,ky=1.17):
    x=700+sd*102; p.c.save(); p.c.translate(x,489); p.c.scale(kx,ky); p.c.translate(-x,-489); f(); p.c.restore()
def eyes(p,k): head(p,lambda:[big(p,sd,lambda:eye(p,sd,**EYES[k])) for sd in(-1,1)])
def brows(p,k): head(p,lambda:[brow(p,sd,*BROWS[k]) for sd in(-1,1)])
def lips(p,k): head(p,lambda:mouth(p,k))
def blush(p): head(p,lambda:p.inside(FACE,lambda:[(p.oval(X+s*116,562,62,28,'#f0777c',.34,14),p.oval(X+s*118,560,34,13,'#ef6a72',.20,8)) for s in(-1,1)]+[p.oval(701,584,34,10,'#ef7a7c',.16,9)]))
