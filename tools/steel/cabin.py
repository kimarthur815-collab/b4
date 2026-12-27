# what is over one's head in the elevator: the sheet metal of the ceiling, the lid of the hatch, the milky glass with the tubes behind it, the wall of the shaft. millimetres; to the right is +x, down is towards the back of the cabin
import sys; sys.path.insert(0,'/home/claude/work/things'); from paint import *
def put(s,m,col,k=1.): m=np.clip(m*k,0,1)[...,None]; s.c=s.c*(1-m)+np.asarray(col,np.float32)*m
# a head of a screw with a cross in it, a little rust around it
def screw(p,x,y,r=5.2,rust=.5):
    a=p.r.random()*3.14; put(p,np.clip(1-(np.hypot(p.X-x,p.Y-y)-r)/9,0,1)*(np.hypot(p.X-x,p.Y-y)>r)*p.noise(5,3),(.15,.075,.032),rust); p.cut(p.ci(x,y,r+.7),1.0,.9,.5); p.dome(p.ci(x,y,r),1.7,r); p.fill(p.ci(x,y,r),(.24,.235,.215),0)
    for t in (a,a+1.5708): d=p.ln(x-np.cos(t)*r*.55,y-np.sin(t)*r*.55,x+np.cos(t)*r*.55,y+np.sin(t)*r*.55); p.cut(d,1.3,1.3,.5); put(p,np.clip(1.2-d,0,1),(.03,.028,.024),.8)
# four or five fingers that have been drawn along: dark grease
def drag(p,x,y,a,l,k,n=4,gap=23,wide=11):
    ca,sa=np.cos(a),np.sin(a); u=(p.X-x)*ca+(p.Y-y)*sa; v=-(p.X-x)*sa+(p.Y-y)*ca; o=np.zeros_like(p.X); fib=p.noise(3.2,3,.6,(1,1)); 
    for i in range(n):
        c=(i-(n-1)/2)*gap+4*np.sin(u/60+i); L=l*(.72+.28*np.sin(i*1.9+1)); d=np.abs(v-c)-wide/2*(1-.35*np.clip(u/L,0,1)); m=np.clip(.5-d/3.0,0,1)*np.clip((u+6)/8,0,1)*np.clip(1-u/L,0,1)**.7; o=np.maximum(o,m)
    st=p.noise(2.4,2); o=o*np.clip(fib*1.5-.12,0,1)*(.7+.5*st); put(p,o,(.045,.036,.027),k)
# a whole hand: palm, fingers
def palm(p,x,y,a,k,s=1.):
    ca,sa=np.cos(a),np.sin(a); u=((p.X-x)*ca+(p.Y-y)*sa)/s; v=(-(p.X-x)*sa+(p.Y-y)*ca)/s; cap=lambda x0,y0,x1,y1,r: np.hypot(u-x0-(x1-x0)*(t:=np.clip(((u-x0)*(x1-x0)+(v-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2),0,1)),v-y0-(y1-y0)*t)-r
    d=np.minimum(cap(-22,-20,16,-24,19),cap(-24,18,14,20,18)); d=np.minimum(d,cap(-10,-4,12,0,14)-0)
    for x0,y0,x1,y1,r in ((42,-31,86,-41,8.5),(48,-11,102,-13,9),(46,10,97,15,8.8),(38,29,78,41,7.6),(-14,-44,30,-72,9.5)): d=np.minimum(d,cap(x0,y0,x1,y1,r))
    m=np.clip(.5-d/3.5,0,1)*np.clip(p.noise(7,4,.7)*1.7-.35,0,1)*np.clip(1.15-p.blur(np.clip(-d/12,0,1),2)*.35,0,1); put(p,m,(.052,.040,.030),k)
def ceil(k=1.5):
    p=Panel(1560,1465,k,71); W0=np.array((.485,.472,.425),np.float32); p.c[:]=W0; p.z+=(p.noise(260,3)-.5)*2.2+(p.noise(1.6,1)-.5)*.10
    # the sheets do not all have the same white
    X1,X2,Y1=400,1160,662; tone={(0,0):1.0,(1,0):.98,(2,0):1.03,(0,1):.95,(1,1):1.0,(2,1):.985}
    for (i,j),t in tone.items():
        x0,x1=((0,X1),(X1,X2),(X2,1560))[i]; y0,y1=((0,Y1),(Y1,1465))[j]; m=((p.X>=x0)&(p.X<x1)&(p.Y>=y0)&(p.Y<y1))[...,None]; p.c=np.where(m,p.c*np.array((t,t*(1-.015*(i==0)),t*(1-.03*(j==1))),np.float32),p.c); p.up(p.rr((x0+x1)/2,(y0+y1)/2,x1-x0-3.2,y1-y0-3.2,2.5),2.2,2.6)
    for x in (X1,X2): put(p,np.clip(1.6-np.abs(p.X-x),0,1),(.02,.02,.018))
    put(p,np.clip(1.6-np.abs(p.Y-Y1),0,1),(.02,.02,.018))
    # yellow from smoke and heat, most of it round the lamp and at the walls
    lx,ly=np.maximum(np.abs(p.X-780)-580,0),np.maximum(np.abs(p.Y-355)-270,0); dl=np.hypot(lx,ly); wall=np.minimum(np.minimum(p.X,1560-p.X),np.minimum(p.Y,1465-p.Y)); y_=np.clip(np.exp(-dl/75)*.55+np.exp(-wall/60)*.45+(p.noise(240,4)-.45)*.5,0,1); put(p,y_,(.36,.300,.185),.42)
    # water has come through twice: a pale middle, a brown edge
    for cx,cy,r,q in ((150,1330,210,.95),(1395,560,120,.55),(520,40,90,.5)):
        n=p.noise(120,4,.6); d=np.hypot((p.X-cx)*1.0,(p.Y-cy)*1.12)-r*(.62+.75*n); ring=np.exp(-(d/5.5)**2)+.55*np.exp(-((d+26)/8)**2)+.35*np.exp(-((d+60)/14)**2); put(p,ring*p.noise(26,3)**.4,(.155,.092,.040),.80*q); put(p,np.clip(-d/60,0,1)*p.noise(40,4),(.27,.205,.110),.50*q); 
        rs=np.clip((p.noise(5,3)*.55+p.noise(34,3)*.45-.66)*6,0,1)*(d<-10); put(p,p.blur(rs,1.6),(.19,.105,.050),.55*q); put(p,rs,(.115,.050,.020),.75*q)
    # the paint has come up in blisters there
    bl=np.clip(p.noise(11,3)-.60,0,1)*np.clip(1-np.hypot(p.X-150,p.Y-1330)/230,0,1)*9; p.z+=bl*1.6; put(p,np.clip(bl*2-1.0,0,1),(.17,.085,.040),.8)
    # the fan has drawn dust through its slots for years: dark tails around the opening
    gx,gy=220,1045; qx,qy=np.abs(p.X-gx)-150,np.abs(p.Y-gy)-120; dg=np.hypot(np.maximum(qx,0),np.maximum(qy,0)); an=np.arctan2(p.Y-gy,p.X-gx); st=np.zeros_like(p.X)
    for f,a in ((23,1.0),(47,.7),(91,.5)): r=p.r.random(f+1); r[-1]=r[0]; t=(an+np.pi)/(2*np.pi)*f; i=np.clip(t.astype(int),0,f-1); u=t-i; u=u*u*(3-2*u); st+=a*(r[i]*(1-u)+r[i+1]*u)
    st/=2.2; dust=np.exp(-dg/(16+62*st))*(.35+.75*st)*(dg>0); put(p,dust*(.8+.4*p.noise(3,2)),(.050,.046,.040),.88)
    # a speaker behind little holes, a frosted lamp for when the current fails
    sx,sy=1350,872; p.up(p.ci(sx,sy,70),2.6,2.2); p.fill(p.ci(sx,sy,69),(.40,.39,.355)); p.cut(p.ci(sx,sy,70.5),1.6,1.4,.6); H=np.full_like(p.X,99.)
    for a in range(-5,6):
        for b in range(-5,6):
            hx,hy=sx+a*10.6+(b%2)*5.3,sy+b*9.2
            if np.hypot(hx-sx,hy-sy)<53: H=np.minimum(H,p.ci(hx,hy,2.9))
    p.up(H,-3.2,.8); p.fill(H,(.006,.006,.006)); 
    ex,ey=1350,1102; p.up(p.rr(ex,ey,196,96,8),3.2,2.6); p.fill(p.rr(ex,ey,195,95,8),(.36,.355,.33)); p.up(p.rr(ex,ey,168,68,5),4.0,7); p.fill(p.rr(ex,ey,168,68,5),(.42,.40,.32)); g=((p.X*.5)%5<2.5).astype(np.float32)*p.mask(p.rr(ex,ey,166,66,4)); p.z+=g*.35; put(p,p.mask(p.rr(ex,ey,166,66,4))*np.clip(np.abs(p.X-ex)/90,0,1)**2,(.16,.13,.08),.6); p.text('비상조명등',ex,ey+66,15,(.05,.048,.045),'Bold',chip=.25)
    # screws
    for x in (26,X1-26,X1+26,X2-26,X2+26,1534):
        for y in (26,Y1-26,Y1+26,1439):
            if 180<x<1380 and 60<y<645: continue
            if 395<x<1165 and 690<y<1410: continue
            screw(p,x,y,rust=.35+.5*p.r.random())
    for x in (55,385): 
        for y in (1045,): screw(p,x,y,rust=.7)
    # dirt in the gaps, grey hands of those who have changed the tubes
    a=p.ao(); d=np.clip((1-a)*1.7+(p.noise(90,4)-.60)*.8+(p.noise(8,3)-.72)*.4,0,.8); put(p,d,(.090,.078,.060),.62)
    fr=np.maximum(np.abs(p.X-780)-340,np.abs(p.Y-1045)-320); put(p,np.exp(-np.maximum(fr,0)/26)*(fr>0)*np.clip(p.noise(30,4)*1.6-.3,0,1),(.060,.050,.038),.72)
    # somebody has held on there from above, more than once
    drag(p,1150,960,.10,250,.80); drag(p,432,1190,3.02,170,.62); drag(p,700,1398,1.75,60,.55); palm(p,1215,1262,.42,.70); palm(p,372,846,3.6,.45,.95)
    p.c*=(.90+.20*p.noise(150,3)[...,None])*(.965+.07*p.noise(1.4,2)[...,None]); p.c=np.clip(p.c*(.42+.58*a[...,None]),0,1); return p
def lid(k=1.5):
    p=Panel(730,690,k,72); p.c[:]=(.455,.440,.390); p.z+=(p.noise(200,3)-.5)*3.0+(p.noise(1.6,1)-.5)*.1; cx,cy=365,345
    # pressed into it: a border, a cross so that it does not drum
    p.up(p.rr(cx,cy,612,572,16),-2.6,7); p.up(p.rr(cx,cy,560,520,14),2.6,7)
    for a,b in (((95,85),(635,605)),((635,85),(95,605))): d=p.ln(a[0],a[1],b[0],b[1])-9; p.up(d,2.2,7)
    y_=np.clip((p.noise(180,4)-.35)*1.1,0,1); put(p,y_,(.33,.275,.170),.45)
    # it has been pried open: the paint is gone along the edge
    s=p.noise(8,4); e=np.maximum(np.abs(p.X-cx)-306,np.abs(p.Y-cy)-286); ew=np.clip((e+30)/50,0,1)**1.5; s=p.noise(4.5,4,.7)*.42+p.noise(52,4)*.58; ch=np.clip((ew*.40+s-.90)*8,0,1); put(p,p.blur(ch,2.2),(.21,.120,.060),.7); rm=p.noise(9,4)[...,None]; rc=np.array((.135,.064,.028),np.float32)*rm+np.array((.050,.026,.015),np.float32)*(1-rm); rq=np.clip(ch*1.3-.25,0,1)[...,None]*.92; p.c=p.c*(1-rq)+rc*rq; put(p,np.clip((ch-.65)*4,0,1)*p.noise(3,2),(.22,.21,.19),.7)
    # nails, from this side
    r=p.r
    for x,y,a,n,l in ((210,560,-1.75,4,150),(520,520,-1.35,4,120),(470,150,-1.9,3,90),(160,240,-1.4,3,80)):
        for i in range(n):
            t=np.linspace(0,1,14); X=x+(i-(n-1)/2)*15*np.cos(a+1.57)+np.cos(a)*l*t+6*np.sin(t*5+i); Y=y+(i-(n-1)/2)*15*np.sin(a+1.57)+np.sin(a)*l*t+4*np.sin(t*7+i*2); d=np.full_like(p.X,99.)
            for j in range(13): d=np.minimum(d,p.ln(X[j],Y[j],X[j+1],Y[j+1]))
            m=np.clip(1.25-d,0,1)*np.clip(p.noise(12,3)*1.8-.3,0,1); p.z-=m*.8; put(p,m,(.17,.12,.085),.9)
    # the label
    lx,ly=cx,cy-20; w,h=300,164; p.up(p.rr(lx,ly,w,h,4),.8,1); Y=(.560,.375,.030); p.fill(p.rr(lx,ly,w,h,4),Y); p.fill(np.abs(p.rr(lx,ly,w-12,h-12,3))-1.7,(.018,.017,.016)); p.text('비상구출구',lx,ly-30,45,(.018,.017,.016),'Black',chip=.18,spacing=2); p.text('RESCUE HATCH',lx,ly+11,15,(.018,.017,.016),'Bold',chip=.15,spacing=2); p.fill(p.rr(lx,ly+48,w-24,38,2),(.330,.016,.012)); p.text('운행 중 절대 열지 마시오',lx,ly+47.5,19.5,(.56,.54,.49),'Black',chip=.16)
    # one corner of the label has come off, dirt over all of it
    c=np.clip(((p.X-lx)-(p.Y-ly)-(w/2+h/2-46)+20*(p.noise(20,3)-.5))/2,0,1)*p.mask(p.rr(lx,ly,w+2,h+2,4)); put(p,c,(.40,.385,.335)); put(p,p.mask(p.rr(lx,ly,w,h,4))*np.clip((p.noise(60,5)-.42)*1.6,0,1),(.17,.12,.06),.45)
    palm(p,560,430,-1.9,.75); palm(p,255,505,-1.2,.55,.95); drag(p,330,628,-1.5,110,.6)
    for x in (24,365,706):
        for y in (24,666): screw(p,x,y,rust=.9)
    a=p.ao(); d=np.clip((1-a)*1.6+(p.noise(70,4)-.58)*.9,0,.8); put(p,d,(.085,.072,.054),.6); p.c*=(.88+.24*p.noise(120,3)[...,None]); p.c=np.clip(p.c*(.40+.60*a[...,None]),0,1); return p
def glass(k=1.5):
    # how much light comes through it at every place, 0..1
    p=Panel(1080,460,k,73); o=np.full_like(p.X,.105); 
    for i,(y,q,t0,t1) in enumerate(((100,.92,45,1035),(230,1.0,45,1035),(360,.44,45,1035))):
        e=np.clip((p.X-t0)/60,0,1)*np.clip((t1-p.X)/60,0,1); e=e*e*(3-2*e); 
        if i==2: e=e*(.55+.45*np.clip((p.X-t0)/420,0,1)) # the third is nearly used up, black at one end
        d=(p.Y-y); o+=q*e*(.62*np.exp(-(d/27)**2)+.36*np.exp(-(d/64)**2))
    c=np.dstack([o*1.0,o*.985,o*.90]); old=np.clip((p.noise(200,4)-.4)*1.4,0,1); edge=np.minimum(np.minimum(p.X,1080-p.X),np.minimum(p.Y,460-p.Y)); old=np.clip(old*.5+np.exp(-edge/30)*.8,0,1)[...,None]; c=c*(1-old*np.array((.10,.22,.52),np.float32))
    # dust on it from above, thick in the corners; what has flown to the light and stayed there
    n=np.clip((p.noise(3.4,4,.75)*.6+p.noise(60,3)*.4-.50)*2.2,0,1)*np.clip(.22+1.1*np.exp(-edge/42),0,1); c*=(1-.62*n)[...,None]; r=p.r; bug=np.zeros_like(p.X)
    for _ in range(95):
        if r.random()<.72: x=r.random()*1040+20; y=460-abs(r.normal(0,26))-7 if r.random()<.6 else abs(r.normal(0,20))+7
        else: x,y=r.random()*1040+20,r.random()*420+20
        a=r.random()*3.14; L=r.choice([2.2,3,4.2,6.5],p=[.45,.3,.18,.07]); u=(p.X-x)*np.cos(a)+(p.Y-y)*np.sin(a); v=-(p.X-x)*np.sin(a)+(p.Y-y)*np.cos(a); d=np.hypot(u/L,v/(L*.42)); bug=np.maximum(bug,np.clip((1.12-d)*2.2,0,1))
        for w in (-1,1): d=np.hypot((u+L*.2)/(L*.85),(v-w*L*.55)/(L*.30)); bug=np.maximum(bug,np.clip((1.05-d)*2,0,1)*.42) # wings
    c*=(1-.90*p.blur(bug,.5))[...,None]; crack=p.ln(812,0,905,176)+3*np.sin(p.Y/21); c*=(1-.35*np.clip(1.3-crack,0,1)*(p.Y<180))[...,None]; p.c=np.clip(c,0,1); p.z[:]=0; return p
def shaft(k=.45):
    p=Panel(2000,3450,k,74); p.c[:]=(.205,.198,.180); p.z+=(p.noise(400,4)-.5)*14+(p.noise(20,4)-.5)*3; n=p.noise(500,5,.6); p.c*=(.62+.76*n)[...,None]; 
    # the boards it was cast between, and the holes of the ties
    for x in (0,600,1200,1800): p.cut(np.abs(p.X-x),7,5,4); put(p,np.clip(1-np.abs(p.X-x)/7,0,1),(.07,.066,.058),.5)
    for y in (60,1260,2460): p.cut(np.abs(p.Y-y),9,7,4); put(p,np.clip(1-np.abs(p.Y-y)/9,0,1),(.06,.056,.050),.6)
    for x in (300,900,1500): 
        for y in (360,960,1560,2160,2760,3240): p.up(p.ci(x,y,17),-14,6); p.fill(p.ci(x,y,15),(.05,.046,.040))
    # where one casting ends and the next begins: gravel, white salt, water that has run down
    g=np.clip(1-np.abs(p.Y-60-40*(p.noise(300,3)-.5))/110,0,1)*np.clip((p.noise(26,4)-.45)*3,0,1); p.z-=g*8; put(p,g,(.085,.078,.066),.7); run=np.clip((p.noise(60,5,.6,(1,16))-.55)*2.6,0,1)*np.exp(-p.Y/1500); put(p,run,(.045,.040,.033),.75); salt=np.clip((p.noise(70,5,.6,(1,8))-.72)*4,0,1)*np.exp(-np.abs(p.Y-300)/500); put(p,salt,(.36,.35,.32),.5); ru=np.clip((p.noise(40,4,.6,(1,22))-.74)*5,0,1)*np.clip(1-np.abs(p.X-1000)/900,0,1); put(p,ru,(.13,.060,.026),.55)
    a=p.ao(); p.c=np.clip(p.c*(.5+.5*a[...,None])*(.9+.2*p.noise(6,2)[...,None]),0,1); return p
SIZE={'ceil':(1170,1099),'lid':(548,518),'glass':(810,345),'shaft':(450,776)}
if __name__=='__main__':
    out={}
    for n in (sys.argv[1:] or list(SIZE)):
        q=globals()[n](); W,H=SIZE[n]; c=cv2.resize(np.sqrt(np.clip(q.c,0,1)),(W,H),interpolation=cv2.INTER_AREA); m=cv2.resize(q.normal(1.),(W,H),interpolation=cv2.INTER_AREA); m/=np.linalg.norm(m,axis=2,keepdims=True); c=(c*255+.5).astype(np.uint8); np.savez_compressed(f'/home/claude/work/things/out/cab_{n}.npz',c=c,n=m.astype(np.float16)); cv2.imwrite(f'/tmp/cab_{n}.png',cv2.cvtColor(c,cv2.COLOR_RGB2BGR)); print(n,c.shape,c.mean((0,1)).round(1),flush=True)
