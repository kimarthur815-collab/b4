import sys; sys.path.insert(0,'/home/claude/work/things'); from paint import *
RED=(.400,.026,.017); WHITE=(.70,.67,.60)
def sticker(p,x,y,w,h,rot=0):
    pass
def front(k=2.6):
    p=Panel(560,1420,k,7); p.c[:]=RED
    n=p.noise(260,3); p.z+=(n-.5)*3.2 # the sheet is not quite flat
    d=p.rr(280,710,556,1416,7); p.up(d,2.0,3)
    # the upper plate with the lamp, the horn and the button
    d=p.rr(280,166,486,270,6); p.cut(d,3.4,3.0); p.up(d,1.2,1.4)
    for x in (55,505):
        for y in (49,283): p.dome(p.ci(x,y,6.2),2.6,6.2); p.cut(p.ln(x-3.6,y-1.8,x+3.6,y+1.8),1.3,1.6,.5); p.fill(p.ci(x,y,6.0),(.34,.33,.30),.5)
    # horn: a ring and a round field of holes
    cx,cy=136,176; r=p.ci(cx,cy,72); p.up(p.ci(cx,cy,76),3.2,2.2); p.up(p.ci(cx,cy,64),-1.6,2); p.fill(p.ci(cx,cy,75),(.055,.054,.052),.7); hole=np.full_like(p.X,9.)
    for a in range(-6,7):
        for b in range(-6,7):
            x=cx+(a+(b&1)*.5)*10.4; y=cy+b*9.0
            if np.hypot(x-cx,y-cy)<57: hole=np.minimum(hole,p.ci(x,y,2.9))
    p.up(hole,-3.0,.8); p.fill(hole,(.004,.004,.004),0)
    # the button: a ring, a cup, and small writing around it
    cx,cy=424,180; p.up(p.ci(cx,cy,64),4.2,2.4); p.up(p.ci(cx,cy,47),-5.0,3); p.fill(p.ci(cx,cy,63),(.33,.020,.014),.8); p.fill(p.ci(cx,cy,46),(.030,.028,.026),.4)
    p.text('발 신 기',424,96,17,WHITE,'Bold',chip=.3); p.text('화재 시 세게 누르시오',424,262,10.5,WHITE,'Bold',chip=.25); p.text('경 종',136,262,10.5,WHITE,'Bold',chip=.3)
    # where the lamp sits
    p.up(p.ci(280,130,47),2.4,2); p.fill(p.ci(280,130,46),(.20,.195,.185),.8)
    # the door: a gap around it, a fold along its rim, a sunk grip
    d=p.rr(280,868,486,1040,7); p.cut(d,5.0,6.5,1.0); p.up(d,2.2,2.2); q=p.rr(280,868,424,978,10); p.up(q,-1.5,4.5)
    for y in (470,868,1266): p.dome(np.maximum(p.rr(31,y,13,84,2),-6.4),5.2,6.4); [p.cut(np.maximum(np.abs(p.Y-(y+v)),np.abs(p.X-31)-7)+.0,1.6,1.6,.6) for v in (-14,14)]
    p.up(p.rr(470,900,44,128,9),-6.0,2.6); p.fill(p.rr(470,900,43,127,9),(.075,.006,.005),.4)
    p.text('소화전',280,566,118,WHITE,'Black',chip=.42,spacing=16); p.text('FIRE HYDRANT',280,664,31,WHITE,'Bold',chip=.42,spacing=4)
    s=p.age(wear=.86,rust=.85,dirt=.70,drip=[(280,186,60,120,.55),(136,254,46,170,.5),(505,296,10,190,.8),(470,966,40,210,.55),(55,296,9,120,.7),(31,516,12,150,.8),(31,912,12,190,.8)],scratch=120)
    # paper: how it is used. it was stuck on later and has come loose at one corner
    pw,ph,px,py=176,236,196,900; g=Panel(pw,ph,k,3); g.c[:]=(.62,.60,.52); g.fill(g.rr(pw/2,15,pw,30,0),(.36,.022,.016)); g.text('소화전 사용방법',pw/2,15,14,(.66,.64,.57),'Bold',chip=0); INK=(.030,.030,.032)
    for i,t in enumerate(('문을 연다','호스를 빼고 노즐을 잡는다','밸브를 왼쪽으로 돌린다')):
        y=40+i*62; g.fill(np.abs(g.rr(pw/2,y+25,pw-18,54,3))-.5,(.10,.10,.10)); g.fill(g.ci(22,y+12,7.5),(.36,.022,.016)); g.text(str(i+1),22,y+12,9.5,(.66,.64,.57),'Bold',chip=0); g.text(t,pw/2+10,y+12,8.6,INK,'Bold',chip=0)
        if i==0: g.fill(np.abs(g.rr(74,y+36,20,24,1))-.8,INK); g.fill(g.ln(84,y+24,100,y+30)-.8,INK); g.fill(g.ln(84,y+48,100,y+42)-.8,INK); g.fill(g.ln(100,y+30,100,y+42)-.8,INK)
        if i==1: 
            for r in (5,8.5,12): g.fill(np.abs(g.ci(70,y+36,r))-.9,INK)
            g.fill(g.ln(70,y+48,112,y+48)-1.1,INK); g.fill(g.ln(112,y+48,124,y+44)-2.0,INK)
        if i==2: g.fill(np.abs(g.ci(88,y+36,11))-1.2,INK); [g.fill(g.ln(88,y+36,88+11*np.cos(a),y+36+11*np.sin(a))-.8,INK) for a in (.5,2.6,4.7)]; g.fill(np.abs(g.ci(88,y+36,17))+np.where((g.X>84)&(g.Y<y+36),99,0)-.8,INK)
    g.text('평소에 물건을 앞에 쌓아 두지 마십시오',pw/2,ph-8,6.6,INK,'Bold',chip=0)
    old=g.noise(60,4)[...,None]; stain=np.clip((g.noise(38,4)-.60)*5,0,1)[...,None]; gc=g.c*(.80+.25*old); gc=gc*(1-stain*.40)+gc*np.array([.62,.46,.27])*stain*.40; tear=np.clip((np.clip(g.noise(26,3)-.62,0,1)*34-(np.minimum(np.minimum(g.X,pw-g.X),np.minimum(g.Y,ph-g.Y))))*.9,0,1); peel=np.clip((34-np.hypot(pw-g.X,g.Y-4))+(g.noise(9,3)-.5)*20,0,1); m=(1-np.clip(tear+peel,0,1))
    M=cv2.getRotationMatrix2D((g.W/2,g.H/2),1.6,1); M[0,2]+=px*k-g.W/2; M[1,2]+=py*k-g.H/2; gw=cv2.warpAffine(gc.astype(np.float32),M,(s.W,s.H),flags=cv2.INTER_AREA); mw=cv2.warpAffine(m.astype(np.float32),M,(s.W,s.H),flags=cv2.INTER_AREA); sh=np.clip(s.blur(mw,2.2)*.55,0,1)*(1-mw); s.c*=(1-sh*.45)[...,None]; dirt=np.clip(s.noise(40,4)*1.3-.5,0,1)*.35; s.c=s.c*(1-mw[...,None])+gw*(1-dirt[...,None]*.6)*mw[...,None]; s.z+=mw*.35
    # a card on a string: who has looked at it and when. nobody for years
    cw,ch,x,y=64,92,470,1010; q=Panel(cw,ch,k,9); q.c[:]=(.60,.57,.46); q.text('소방시설\n점검표',cw/2,14,7.6,INK,'Bold',chip=0)
    for i in range(7): q.fill(np.abs(q.Y-(30+i*8.6))-.25+np.where((q.X<5)|(q.X>cw-5),9,0),INK)
    for u in (24,44): q.fill(np.abs(q.X-u)-.25+np.where((q.Y<30)|(q.Y>30+6*8.6),9,0),INK)
    for i,t in enumerate(('3/2','6/7','9/1')): q.text(t,14,34.6+i*8.6,5.2,(.05,.06,.16),'Regular',chip=0); q.text('✓' if False else 'o',34,34.4+i*8.6,5.2,(.05,.06,.16),'Regular',chip=0)
    q.fill(q.ci(cw/2,5,2.0),(.02,.02,.02)); qc=q.c*(.78+.3*q.noise(20,4)[...,None]); M=cv2.getRotationMatrix2D((q.W/2,4*k),-3.5,1); M[0,2]+=x*k-q.W/2; M[1,2]+=y*k-4*k; qw=cv2.warpAffine(qc.astype(np.float32),M,(s.W,s.H),flags=cv2.INTER_AREA); mw=cv2.warpAffine(np.ones((q.H,q.W),np.float32),M,(s.W,s.H),flags=cv2.INTER_AREA); sh=cv2.warpAffine(s.blur(mw,2.6),np.float32([[1,0,2.2*k],[0,1,3*k]]),(s.W,s.H))*(1-mw); s.c*=(1-sh*.6)[...,None]; s.c=s.c*(1-mw[...,None])+qw*mw[...,None]; st=s.mask(s.ln(470,958,470,1006)-.6)[...,None]; s.c=s.c*(1-st)+np.array([.32,.30,.26])*st; s.z+=mw*.6
    return s
def side(k=2.6):
    p=Panel(140,1420,k,11); p.c[:]=RED; p.z+=(p.noise(120,3)-.5)*2; p.up(p.rr(70,710,138,1416,4),1.5,2.5); p.cut(p.X-18,2.2,1.4); p.up(p.ci(80,1330,15),-2,2); p.fill(p.ci(80,1330,13),(.01,.01,.01),0); return p.age(wear=.84,rust=.85,dirt=.75,drip=[(80,20,90,300,.35)],scratch=46)
if __name__=='__main__':
    import time; t=time.time(); f=front(); print('front',round(time.time()-t,1)); a=side(); c,n=f.out(.704); cs,ns=a.out(.704); print(c.shape,cs.shape)
    cv2.imwrite('/home/claude/work/things/out/hyd_c.png',c[...,::-1]); cv2.imwrite('/home/claude/work/things/out/hyd_s.png',cs[...,::-1]); np.savez_compressed('/home/claude/work/things/out/hyd.npz',c=c,n=n.astype(np.float16),cs=cs,ns=ns.astype(np.float16))
    b,_=f.out(1.4); cv2.imwrite('/tmp/lay/hyd_big.jpg',b[...,::-1]); v=((n*.5+.5)*255).astype(np.uint8); cv2.imwrite('/tmp/lay/hyd_n.png',v[...,::-1])
