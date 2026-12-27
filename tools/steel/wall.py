# the inside of the elevator below the ceiling: brushed steel on the walls, the plate with the buttons, two papers behind glass, the rubber on the floor. millimetres; every wall as one sees it who stands before it, down is the floor.
# what is drawn here is dirt, dents and scratches. the fine lines of the brush are far too fine for a picture: the chip draws them (shaders.js)
import sys; sys.path.insert(0,'/home/claude/work/things'); from cabin import *
# a line of words: where its middle is, how high, what it is printed with, how much of it is worn away
tx=lambda p,t,x,y,mm,col,weight='Bold',chip=.35,spacing=0: p.text(t,x,y,mm,col,weight,'mm',chip,spacing)
STEEL=np.array((.545,.538,.518),np.float32)
def sheet(w,h,k,seed,joints=(),y0=0):
    p=Panel(w,h,k,seed); p.c[:]=STEEL; p.z+=(p.noise(420,2)-.5)*3.4+(p.noise(150,2)-.5)*.9; p.c*=(.965+.07*p.noise(14,3,.6,(1,40))[...,None])*(.95+.10*p.noise(320,3)[...,None])
    t=[1+.05*(p.r.random()-.5) for _ in range(len(joints)+1)]; e=[0,*joints,w]
    for i in range(len(t)): m=((p.X>=e[i])&(p.X<e[i+1])); p.c[m]*=t[i]; p.z[m]+=((p.X[m]-(e[i]+e[i+1])/2)/(e[i+1]-e[i])*2)**2*-1.1*(1 if i%2 else -.6) # every sheet has a belly of its own
    return p
# somebody was here with a barrow: a long shallow dent, bright lines in it
def bump(p,x,y,a,l,w,d):
    ca,sa=np.cos(a),np.sin(a); u=(p.X-x)*ca+(p.Y-y)*sa; v=-(p.X-x)*sa+(p.Y-y)*ca; q=np.clip(1-(np.maximum(np.abs(u)-l/2,0)/w)**2-(v/w)**2,0,1); p.z-=d*q**1.5
def ding(p,x,y,r,d): q=np.hypot(p.X-x,p.Y-y)/r; p.z-=d*np.exp(-q*q*2); p.z+=d*.22*np.exp(-((q-1.25)/.35)**2)
def score(p,x,y,a,l,w=.6,k=.7,light=True,bend=0.):
    t=np.linspace(0,1,16); X=x+np.cos(a)*l*(t-.5)+np.sin(a)*bend*np.sin(t*3.14); Y=y+np.sin(a)*l*(t-.5)-np.cos(a)*bend*np.sin(t*3.14); im=np.zeros((p.H,p.W),np.uint8); cv2.polylines(im,[np.stack([X*p.k,Y*p.k],1).astype(np.int32)],False,255,max(1,int(round(w*p.k))),cv2.LINE_AA); m=im.astype(np.float32)/255*np.clip(p.noise(30,3)*1.7-.25,0,1); p.z-=m*.35; put(p,m,(.80,.79,.77) if light else (.10,.095,.09),k)
# black rubber from a shoe or a wheel
def scuff(p,x,y,a,l,w,k):
    ca,sa=np.cos(a),np.sin(a); u=(p.X-x)*ca+(p.Y-y)*sa; v=-(p.X-x)*sa+(p.Y-y)*ca+u*u/l*.18; m=np.clip(1-(np.abs(v)/w)**2,0,1)*np.clip(1-(np.abs(u)/(l/2))**4,0,1)*np.clip(p.noise(5,3,.6,(1,1))*1.9-.55,0,1); put(p,m,(.035,.033,.031),k)
def life(p,n=1.,wet=1.):
    r=p.r; w,h=p.w,p.h; f=np.clip((p.Y-(h-420))/420,0,1)
    for _ in range(int(9*n)): bump(p,r.random()*w,h-120-r.gamma(2,130),r.normal(0,.12),60+r.gamma(2,60),12+r.random()*26,.7+r.random()*1.8)
    for _ in range(int(16*n)): ding(p,r.random()*w,h-r.random()*1500,4+r.random()*11,.4+r.random()*.9)
    for _ in range(int(26*n)): score(p,r.random()*w,h-60-r.gamma(2,220),r.normal(0,.10),80+r.gamma(2,110),.5+r.random()*.5,.30+.4*r.random(),r.random()<.75)
    for _ in range(int(40*n)): score(p,r.random()*w,r.random()*h,r.normal(1.57,.5) if r.random()<.6 else r.random()*3.14,20+r.gamma(2,30),.45,.20+.35*r.random(),r.random()<.7,r.normal(0,4))
    for _ in range(int(15*n)): scuff(p,r.random()*w,h-30-r.gamma(2,55),r.normal(0,.35),50+r.gamma(2,40),3+r.random()*8,.35+.45*r.random())
    # hands: grease, at the height where hands are
    g=np.exp(-((p.Y-(h-1080))/330)**2); put(p,np.clip((p.noise(120,4)*.6+p.noise(26,3)*.4-.50)*2.4,0,1)*g,(.30,.285,.255),.42)
    for _ in range(int(5*n)): palm(p,80+r.random()*(w-160),h-760-r.random()*640,-1.57+r.normal(0,.6),.10+.16*r.random(),.95)
    for _ in range(int(4*n)): drag(p,60+r.random()*(w-200),h-650-r.random()*650,r.normal(0,.9),70+r.random()*150,.14+.18*r.random())
    # what has run down: from the ceiling, and from the rag of whoever cleans here
    st=np.clip((p.noise(9,4,.6,(1,55))-.60)*3.2,0,1)*np.clip((p.noise(260,2)-.35)*2,0,1)*np.clip(1.15-p.Y/h,0,1); put(p,st,(.36,.33,.275),.55*wet)
    lime=np.clip((p.noise(6,3,.6,(1,30))-.66)*4,0,1)*np.clip(p.noise(200,2)*2-.9,0,1); put(p,lime,(.70,.69,.66),.30)
    # low down: a grey veil from the mop, higher in the corners of every sheet; a line where the water stood; a little rust, only at the very edge
    e=np.zeros_like(p.X); [e.__iadd__(np.exp(-np.abs(p.X-q)/45)) for q in (0,w,*[j for j in JOINTS if j<w])]; v=np.clip(f**2.1*(.30+.65*p.noise(130,3))+f**1.2*e*.30*p.noise(40,3)+np.exp(-((p.Y-(h-46-9*p.noise(90,2)))/7)**2)*.30,0,.9); put(p,p.blur(v,3),(.135,.118,.092),.80); put(p,np.clip(f**1.5*np.clip((p.noise(7,4,.6,(1,5))-.52)*1.8,0,1),0,1),(.10,.088,.070),.45)
    s=np.clip((p.noise(4,4)*.45+p.noise(60,3)*.55-.74+.24*np.clip((p.Y-(h-34))/34,0,1))*6,0,1)*np.clip((p.Y-(h-70))/50,0,1); put(p,p.blur(s,2.5),(.27,.17,.095),.55); put(p,s,(.155,.075,.036),.75)
# a sheet of paper hung here for years: the steel under it is brighter, dirt has gathered round its edge, and the tape is still there
def glue(p,x,y,w,h,k=.8):
    d=p.rr(x,y,w,h,1); m=p.mask(d,2); p.c*=(1+.07*k*m)[...,None]; put(p,np.exp(-(np.maximum(d,0)/5)**1.2)*(d>-.5)*np.clip(p.noise(20,3)*1.4-.2,0,1),(.20,.175,.135),.45*k)
    for i,(sx,sy) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):
        if p.r.random()<.2: continue
        a=sx*sy*.75+p.r.normal(0,.15); cx,cy=x+sx*(w/2-5),y+sy*(h/2-5); u=(p.X-cx)*np.cos(a)+(p.Y-cy)*np.sin(a); v=-(p.X-cx)*np.sin(a)+(p.Y-cy)*np.cos(a); l=20+p.r.random()*14; q=np.clip(.5-(np.maximum(np.abs(u)-l-4*p.noise(9,2),np.abs(v)-9)),0,1); put(p,q,(.50,.43,.27),.60*k); put(p,q*np.clip((p.noise(8,3)-.45)*3,0,1),(.24,.20,.13),.6*k); p.z+=q*.10
def finish(p,shade=.55):
    a=p.ao(); put(p,np.clip((1-a)*1.5,0,.75),(.07,.062,.050),.55); p.c=np.clip(p.c*(1-shade*.6+shade*.6*a[...,None]),0,1); return p
JOINTS=(488.3,976.7); W,H=1465,2165
def left(k=1.):
    p=sheet(W,H,k,201,JOINTS); life(p,1.0); glue(p,300,1010,210,297,.75); glue(p,1190,760,90,55,.8)
    # four nails, and again. from the inside, beside the door
    for x,y,a in ((120,1290,1.70),(205,1345,1.62)):
        for i in range(4): score(p,x+i*17+p.r.normal(0,1.5),y+i*5,a+p.r.normal(0,.03),150+p.r.random()*70,1.0,.85,True,p.r.normal(0,5))
    return finish(p)
def right(k=1.):
    p=sheet(W,H,k,202,JOINTS); life(p,1.15); glue(p,700,900,148,210,.75)
    # two stickers: somebody is watching, and no smoking
    x,y=250,330; p.up(p.rr(x,y,150,100,5),.3,.8); p.fill(p.rr(x,y,150,100,5),(.62,.44,.035)); p.fill(p.rr(x,y+29,150,42,3),(.018,.018,.018)); tx(p,'CCTV',x,y-20,34,(.018,.018,.018),'Black',.35); tx(p,'녹화 중',x,y+29,22,(.66,.50,.06),'Bold',.35,3)
    c=np.clip(((p.X-x)+(p.Y-y)-(75+50-22)+14*(p.noise(16,3)-.5))/2,0,1)*p.mask(p.rr(x,y,152,102,5)); put(p,c,(.42,.40,.35)); put(p,p.mask(p.rr(x,y,150,100,5))*np.clip((p.noise(40,5)-.45)*1.8,0,1),(.20,.17,.12),.45)
    x,y=1090,790; p.up(p.ci(x,y,58),.3,.8); p.fill(p.ci(x,y,58),(.70,.69,.66)); d=p.rr(x-4,y,62,12,1); p.fill(d,(.03,.03,.03)); p.fill(p.rr(x+34,y,14,12,1),(.42,.16,.03)); p.fill(np.abs(p.ci(x,y,47))-6,(.48,.022,.018)); p.fill(p.ln(x-31,y-31,x+31,y+31)-5.2,(.48,.022,.018)); put(p,p.mask(p.ci(x,y,58))*np.clip((p.noise(34,5)-.42)*1.9,0,1),(.24,.20,.14),.5)
    return finish(p)
def back(k=1.):
    p=sheet(1560,890,k,203,(520,1040)); life(p,1.2); return finish(p)
def side(seed,k=1.):
    p=sheet(330,H,k,seed); life(p,.45); return finish(p)
def skirt(k=1.):
    p=sheet(1560,130,k,210); r=p.r
    for _ in range(34): scuff(p,r.random()*1560,20+r.random()*100,r.normal(0,.4),40+r.gamma(2,34),3+r.random()*7,.35+.5*r.random())
    for _ in range(40): score(p,r.random()*1560,r.random()*130,r.normal(0,.2),30+r.gamma(2,50),.7,.35+.4*r.random(),r.random()<.7)
    for _ in range(14): ding(p,r.random()*1560,20+r.random()*90,6+r.random()*12,.8+r.random()*1.4)
    f=np.clip((p.Y-40)/90,0,1); put(p,np.clip(f*(.35+.9*p.noise(50,4))+np.clip((p.noise(120,3)-.55)*1.5,0,1),0,.9),(.095,.082,.064),.75); e=np.clip((p.noise(5,4)*.5+p.noise(40,3)*.5-.70+.28*np.clip((p.Y-104)/26,0,1))*6,0,1); put(p,e,(.14,.066,.032),.75); return finish(p,.7)
KEYS=[(('12','13'),('10','11'),('8','9'),('6','7'),('4','5'),('2','3'),('B1','1'),('B3','B2'),(None,'B4'))][0]
def keys(k=2.6):
    # 232 x 695. the window sits 74 from the top, the first row of buttons 170, then every 42.5
    p=sheet(232,695,k,204); r=p.r; p.up(p.rr(116,347,226,689,5),1.2,2.2); cx=116
    for _ in range(26): score(p,r.random()*232,r.random()*695,r.random()*3.14,14+r.gamma(2,16),.35,.25+.35*r.random(),r.random()<.7)
    p.up(p.rr(cx,75,186,97,3),-1.6,1.4); p.fill(p.rr(cx,75,182,93,2),(.008,.008,.009)); tx(p,'정원 15명   적재하중 1000 kg',cx,140,7.6,(.07,.07,.068),'Medium',.5)
    dirt=np.zeros_like(p.X)
    for i,row in enumerate(KEYS):
        for j,t in enumerate(row):
            x,y=cx+(-46 if j==0 else 46),170+42.5*i; p.cut(p.ci(x,y,17.4),1.4,1.4,.6)
            if t is None: continue
            p.fill(p.ci(x,y,13.2),(.62,.61,.57)); worn=.75 if t in('B4','1','B1') else .3; tx(p,t,x,y+.4,12.5 if len(t)<2 else 10.6,(.025,.025,.027),'Bold',worn); put(p,p.mask(p.ci(x,y,13.2))*np.clip((p.noise(14,4)-.40)*1.6,0,1),(.22,.19,.14),.55); dirt=np.maximum(dirt,np.exp(-np.maximum(p.ci(x,y,17),0)/5.)*(.35+.5*worn))
    for t,x,c in (('열림',54,(.018,.115,.050)),('닫힘',116,(.095,.097,.10)),('비상',178,(.30,.020,.014))):
        d=p.rr(x,568,46,25,3); p.cut(d,1.4,1.4,.6); p.fill(d+1.2,c); tx(p,t,x,568.4,10.5,(.72,.71,.67),'Bold',.35); dirt=np.maximum(dirt,np.exp(-np.maximum(d,0)/5.)*.6)
    for a in range(-7,8):
        for b in range(-2,3): d=p.ci(cx+a*7.2+(b%2)*3.6,628+b*6.4,1.7); p.up(d,-1.6,.6); p.fill(d,(.006,.006,.006))
    tx(p,'비상시 누르고 말씀하십시오',cx,599,7.4,(.07,.07,.068),'Medium',.5); put(p,np.clip(dirt*(p.noise(9,3)*1.5-.2),0,1),(.10,.085,.062),.75); put(p,np.clip((p.noise(50,4)-.52)*1.8,0,1),(.17,.15,.115),.55)
    for x in (12,220):
        for y in (12,683): screw(p,x,y,3.6,.35)
    return finish(p,.7)
# paper behind glass
def paper(w,h,k,seed,c=(.66,.645,.59)): p=Panel(w,h,k,seed); p.c[:]=np.array(c,np.float32); return p
def old(p,k=1.):
    e=np.minimum(np.minimum(p.X,p.w-p.X),np.minimum(p.Y,p.h-p.Y)); put(p,np.clip(np.exp(-e/16)*(.4+.9*p.noise(30,4)),0,1),(.30,.22,.115),.75*k); n=np.clip((p.noise(48,5,.6)-.50)*2.4,0,1); put(p,n,(.23,.175,.10),.62*k); m=np.clip((p.noise(5,4)*.45+p.noise(36,3)*.55-.63)*7,0,1); put(p,m,(.045,.045,.030),.75*k); p.c*=(.92+.16*p.noise(80,3)[...,None]); return p
def rule(k=2.4):
    p=paper(320,224,k,205); G=(.018,.075,.046); I=(.026,.026,.028); p.fill(p.rr(160,21,320,42),G); tx(p,'승강기 이용 안내',160,21,21,(.70,.69,.64),'Bold',.25,1.5); tx(p,'지하 5층은 운행하지 않습니다.',160,80,17.5,I,'Bold',.25); tx(p,'지하 5층 버튼에 불이 들어와도',160,120,14.2,I,'Medium',.25); tx(p,'내리지 마십시오.',160,144,14.2,I,'Medium',.25); tx(p,'관리사무소',160,193,13.2,I,'Bold',.25); return old(p,.62)
def proof(k=2.4):
    # every elevator in the country carries one of these. this one ran out a long time ago
    p=paper(148,210,k,206,(.68,.67,.61)); G=(.022,.110,.075); I=(.028,.028,.030); p.fill(np.abs(p.rr(74,105,138,200,2))-1.1,G); p.fill(np.abs(p.rr(74,105,132,194,1))-.35,G); tx(p,'승강기 검사 합격증명서',74,29,10.6,G,'Black',.2); p.fill(p.rr(74,40,112,.6),G)
    for i,(a,b) in enumerate((('승강기 번호','0417-302'),('용      도','승객용'),('정원 / 하중','15명 / 1000 kg'),('운 행 층','B4 ~ 13'),('검 사 일','1997. 11. 18.'))): y=54+i*14.6; tx(p,a,36,y,6.3,I,'Medium',.2); tx(p,b,96,y,6.6,I,'Bold',.2); p.fill(p.rr(74,y+7.2,118,.35),(.30,.36,.31))
    p.fill(p.rr(74,143,120,25,1.5),(.42,.50,.42)); tx(p,'검사 유효기간',74,136.5,6.0,I,'Medium',.2); tx(p,'1998. 11. 17. 까지',74,147.5,9.2,(.30,.018,.015),'Black',.2); tx(p,'위 승강기는 검사에 합격하였음을 증명함',74,166,5.2,I,'Medium',.2); tx(p,'승강기 검사소',66,186,8.2,I,'Bold',.2)
    d=p.rr(116,186,17,17,1.5); s=p.mask(np.abs(d)-.9); q=p.noise(4,3); put(p,s*np.clip(q*2-.3,0,1),(.42,.03,.02),.85)
    for i in range(3): put(p,p.mask(p.rr(116,180.5+i*5.5,11,1.3))*np.clip(q*2-.4,0,1),(.42,.03,.02),.8); put(p,p.mask(p.rr(111+i*5,186,1.2,12))*np.clip(q*2-.4,0,1),(.42,.03,.02),.8)
    return old(p,.85)
def floor(k=1.6):
    # studs like coins, 32.5 from one to the next, twelve of them each way; it goes on without a seam
    n=12; g=390; p=Panel(g,g,k,207); fx,fy=np.abs((p.X/32.5)%1-.5)*32.5,np.abs((p.Y/32.5)%1-.5)*32.5; d=np.hypot(fx,fy)-12.2; wrap=lambda s,o=3: (lambda a: a)(sum(np.roll(np.roll(p.noise(s,o),i*p.H//2,0),j*p.W//2,1) for i in(0,1) for j in(0,1))/4)
    p.up(d,1.5,2.0); b=np.array((.060,.058,.055),np.float32); p.c[:]=b; top=np.clip(-d/3,0,1); w1,w2,w3=wrap(60),wrap(9),wrap(3,2); put(p,top*np.clip(.35+w1*.5+(w2-.5)*.7,0,1),(.125,.118,.106),.8); low=(d>0)*np.clip(1-d/9,0,1); put(p,np.clip(low*.55+(d>0)*(.25+w2*.6),0,1),(.105,.092,.072),.75)
    # grit that no broom gets out
    gr=np.clip((w3-.60)*7,0,1)*(d>-1); put(p,gr,(.24,.21,.165),.55); p.z+=gr*.25; return p
# one leaf of a fire door. only what has happened to the paint: the paint itself has another colour on every door. the hinges are on the left
def door(k=1.):
    p=Panel(1000,2040,k,211); r=p.r; p.c[:]=.80; p.z+=(p.noise(300,3)-.5)*2.6+(p.noise(2.2,2)-.5)*.16; w,h=1000,2040; e=np.minimum(np.minimum(p.X,w-p.X),np.minimum(p.Y,h-p.Y))
    for _ in range(9): bump(p,r.random()*w,h-140-r.gamma(2,150),r.normal(0,.14),50+r.gamma(2,60),14+r.random()*24,1.0+r.random()*2.2)
    for _ in range(26): ding(p,r.random()*w,h-r.random()*1600,4+r.random()*11,.5+r.random()*1.2)
    p.c*=(.90+.20*p.noise(260,4)[...,None])*(.97+.06*p.noise(12,3,.6,(1,30))[...,None])
    # hands: a dark halo round the handle and along the edge one pulls at
    d=np.hypot((p.X-915)/120,(p.Y-1040)/230); put(p,np.clip(np.exp(-d*d)*(.35+.9*p.noise(40,4)),0,.85),(.20,.175,.140),.80); put(p,np.clip(np.exp(-(1000-p.X)/38)*np.exp(-((p.Y-960)/420)**2)*(.3+p.noise(30,3)),0,.8),(.20,.175,.14),.65)
    for x,y,a,q in ((800,900,-1.4,.30),(700,1180,-1.8,.22),(420,980,-1.2,.20)): palm(p,x,y,a,q)
    drag(p,560,1260,.5,190,.30); drag(p,760,760,2.6,150,.24)
    # keys that missed the lock, trolleys, shoes
    for _ in range(46): a=r.random()*6.28; q=18+r.gamma(2,16); score(p,925+np.cos(a)*q,1130+np.sin(a)*q*1.1,r.normal(1.2,.7),10+r.gamma(2,9),.5,.5,False)
    for _ in range(38): score(p,r.random()*w,h-60-r.gamma(2,260),r.normal(0,.16),70+r.gamma(2,100),.5+r.random()*.7,.35+.45*r.random(),r.random()<.55)
    for _ in range(26): score(p,r.random()*w,r.random()*h,r.random()*3.14,20+r.gamma(2,34),.5,.25+.35*r.random(),r.random()<.55,r.normal(0,5))
    for _ in range(30): scuff(p,r.random()*w,h-250-r.gamma(2,46)+r.normal(0,40),r.normal(0,.4),50+r.gamma(2,44),3+r.random()*9,.4+.45*r.random())
    # water, dirt, and where the paint has come off: first along the edges, most of all below
    st=np.clip((p.noise(8,4,.6,(1,50))-.58)*3,0,1)*np.clip(p.noise(220,2)*2-.7,0,1); put(p,st,(.27,.24,.19),.50); f=np.clip((p.Y-(h-560))/560,0,1); put(p,np.clip(f**1.7*(.35+.8*p.noise(110,4)),0,.85),(.19,.165,.125),.72)
    n=p.noise(5,4)*.45+p.noise(38,4)*.55; ch=np.clip((n+.40*np.exp(-e/9)+.22*np.exp(-(1000-p.X)/14)+.16*np.clip((p.Y-(h-90))/90,0,1)-.93)*9,0,1); put(p,p.blur(ch,2.6),(.30,.19,.11),.55); p.z-=ch*.35; rs=np.clip(p.noise(9,4)*1.6-.45,0,1)[...,None]; m=ch[...,None]; p.c=p.c*(1-m)+(np.array((.20,.185,.165),np.float32)*(1-rs)+np.array((.115,.050,.022),np.float32)*rs)*m
    run=np.zeros_like(p.X); acc=np.zeros(p.W,np.float32); keep=np.exp(-1/(46*p.k)); src=ch*rs[...,0]
    for y in range(p.H): acc=np.maximum(acc*keep,src[y]); run[y]=acc
    put(p,p.blur(run,.8)*np.clip(p.noise(6,3,.6,(1,30))*1.6-.3,0,1),(.24,.135,.070),.45); return finish(p,.8)
def shut_(k=2.4):
    p=paper(300,90,k,212,(.60,.055,.030)); C=(.74,.73,.69); p.fill(np.abs(p.rr(150,45,288,78,4))-.9,C); tx(p,'방화문',62,45,30,C,'Black',.30); p.fill(p.rr(116,45,1.4,56),C); tx(p,'이 문은 항상',207,31,17,C,'Bold',.30); tx(p,'닫아 두십시오',207,58,17,C,'Bold',.30); old(p,.55); q=np.clip(((p.X-150)+(p.Y-45)*1.2-(150+45-34)+16*(p.noise(18,3)-.5))/2,0,1); put(p,q,(.40,.385,.345)); return p
JOB={'door':(door,(600,1224)),'shut':(shut_,(360,108)),'L':(left,(806,1191)),'R':(right,(806,1191)),'K':(back,(780,445)),'sl':(lambda:side(208),(181,1191)),'sr':(lambda:side(209),(181,1191)),'keys':(keys,(394,1181)),'skirt':(skirt,(780,65)),'rule':(rule,(400,280)),'proof':(proof,(163,231)),'tile':(floor,(340,340))}
if __name__=='__main__':
    import time
    for n in (sys.argv[1:] or JOB):
        t=time.time(); f,(w,h)=JOB[n]; p=f(); c=cv2.resize(np.sqrt(np.clip(p.c,0,1)),(w,h),interpolation=cv2.INTER_AREA); q=p.normal(1.); q=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA); q/=np.linalg.norm(q,axis=2,keepdims=True); np.savez_compressed(f'/home/claude/work/things/out/cab_{n}.npz',c=(c*255+.5).astype(np.uint8),n=q.astype(np.float16)); cv2.imwrite(f'/tmp/w_{n}.png',cv2.cvtColor((c*255).astype(np.uint8),cv2.COLOR_RGB2BGR)); cv2.imwrite(f'/tmp/wn_{n}.png',cv2.cvtColor(((q*.5+.5)*255).astype(np.uint8),cv2.COLOR_RGB2BGR)); print(n,round(time.time()-t,1))
