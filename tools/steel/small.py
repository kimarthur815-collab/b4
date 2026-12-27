import sys; sys.path.insert(0,'/home/claude/work/things'); from paint import *
INK=(.020,.020,.022)
def bell(k=4.2):
    # an emergency call box: yellow lid, black band, a big red button, a speaker behind little holes
    p=Panel(200,340,k,21); Y=(.500,.330,.022); p.c[:]=Y; p.z+=(p.noise(90,3)-.5)*1.2; p.up(p.rr(100,170,197,337,13),2.0,4); d=p.rr(100,170,176,316,8); p.cut(d,1.8,1.8,.6)
    p.fill(p.rr(100,48,164,56,4),INK,.8); T=(.560,.400,.060); p.text('비상벨',100,46,38,T,'Black',chip=.30,spacing=5)
    cx,cy=100,140; p.up(p.ci(cx,cy,47),4.0,2.6); p.fill(p.ci(cx,cy,46),(.042,.041,.040),.9); p.up(p.ci(cx,cy,36),-3,2); p.fill(p.ci(cx,cy,36),(.012,.012,.012),.2)
    p.text('위급할 때 누르세요',100,203,13.5,INK,'Black',chip=.22); hole=np.full_like(p.X,9.)
    for a in range(-6,5):
        for b in range(5):
            hole=np.minimum(hole,p.ci(96+a*9.4,226+b*9.4,2.3))
    p.up(hole,-2.4,.7); p.fill(hole,(.006,.006,.006),0)
    p.fill(p.rr(100,292,150,26,2),(.58,.56,.50),.4); p.text('관리사무소로 연결됩니다',100,291.5,10.2,INK,'Bold',chip=.12); p.fill(p.ci(164,236,4.6),(.030,.006,.004),0); p.up(p.ci(164,236,4.6),1.2,1.4); p.text('통화중',164,250,6.6,INK,'Bold',chip=.1)
    for x in (18,182):
        for y in (18,322): p.dome(p.ci(x,y,4.6),1.8,4.6); p.fill(p.ci(x,y,4.4),(.32,.31,.28),.4); p.cut(p.ln(x-2.4,y+1.4,x+2.4,y-1.4),1.0,1.2,.4)
    s=p.age(wear=.70,rust=.70,dirt=.80,drip=[(100,188,70,60,.35),(18,322,8,60,.8),(182,322,8,60,.8),(100,262,90,60,.35)],scratch=60); 
    # many fingers have been on it
    g=np.clip(1-np.hypot((s.X-100)/62,(s.Y-146)/66),0,1)*np.clip(s.noise(16,4)*1.5-.35,0,1)*.55; s.c=s.c*(1-g[...,None])+np.array([.050,.042,.032])*g[...,None]; return s
def gear(k=3.6):
    # the box one turns the shutter with: thick paint over cast iron, a round flange, a plate that says how
    p=Panel(260,360,k,33); C=(.120,.165,.150); p.c[:]=C; p.z+=(p.noise(70,4)-.5)*1.6+(p.noise(2.2,2)-.5)*.35; p.up(p.rr(130,180,257,357,16),4,7)
    d=p.rr(130,180,222,322,10); p.cut(d,2.4,2.0,.8)
    cx,cy=130,138; p.up(p.ci(cx,cy,84),6,3.5); p.up(p.ci(cx,cy,38),5,3); p.cut(p.ci(cx,cy,60),2.0,1.4,.6)
    for i in range(6): a=i/6*2*np.pi+.52; x,y=cx+np.cos(a)*71,cy+np.sin(a)*71; hexd=np.max([np.cos(t)*(p.X-x)+np.sin(t)*(p.Y-y) for t in np.arange(6)/6*2*np.pi+a],axis=0)-6.4; p.up(p.ci(x,y,10),.8,.8); p.up(hexd,4.2,1.0); p.fill(p.ci(x,y,9),(.21,.20,.185),.8)
    p.fill(p.ci(cx,cy,37),(.20,.19,.175),.9)
    # yellow ring with an arrow: which way round it goes up
    r=np.abs(p.ci(cx,cy,49.5))-7.5; p.fill(r,(.470,.300,.020),1); an=np.arctan2(p.Y-cy,p.X-cx); m=(np.abs(np.hypot(p.X-cx,p.Y-cy)-49.5)-2.0); arc=np.where((an>-2.6)&(an<-.55),m,9); p.fill(arc,INK); hx,hy=cx+np.cos(-2.64)*49.5,cy+np.sin(-2.64)*49.5; ta=-2.64-np.pi/2; u=(p.X-hx)*np.cos(ta)+(p.Y-hy)*np.sin(ta); v=-(p.X-hx)*np.sin(ta)+(p.Y-hy)*np.cos(ta); p.fill(np.maximum(np.abs(v)-(9-u)*.62,-u),INK)
    p.up(p.rr(130,291,204,92,4),1.6,1.2); p.fill(p.rr(130,291,203,91,4),(.470,.300,.020),.8); p.fill(np.abs(p.rr(130,291,194,82,3))-.7,INK); p.text('셔터 수동 조작',130,268,21,INK,'Black',chip=.24); p.text('손잡이를 끝까지 돌리면 열립니다',130,294,10.6,INK,'Bold',chip=.18); p.text('한쪽으로만 돌리십시오',130,314,12.6,(.36,.020,.014),'Black',chip=.18)
    for x in (34,226):
        for y in (252,330): p.dome(p.ci(x,y,3.6),1.6,3.6); p.fill(p.ci(x,y,3.4),(.30,.29,.26),.4)
    return p.age(wear=.95,rust=.90,dirt=.95,drip=[(130,222,90,80,.5),(40,336,20,40,.8),(220,336,20,40,.8)],scratch=90)
def duct(k=.9,w=1350,h=400):
    # one length of air duct: zinc with its flowers, folds that cross so that it does not drum, a seam with screws, tape where it leaked
    p=Panel(w,h,k,45); fl=np.zeros((p.H,p.W),np.float32); n=900; P=np.column_stack([p.r.random(n)*w,p.r.random(n)*h]); G=p.r.random(n); X,Y=p.X[::1,::1],p.Y[::1,::1]
    best=np.full(p.X.shape,1e9,np.float32)
    for (x,y),g in zip(P,G):
        x0,x1,y0,y1=[int(max(0,v)) for v in ((x-90)*k,(x+90)*k,(y-90)*k,(y+90)*k)]; q=(X[y0:y1,x0:x1]-x)**2+(Y[y0:y1,x0:x1]-y)**2; b=best[y0:y1,x0:x1]; m=q<b; b[m]=q[m]; fl[y0:y1,x0:x1][m]=g
    v=.205+.085*(fl-.5)+.03*(p.noise(300,3)-.5); p.c[:]=v[...,None]*np.array([.97,1.0,1.02]); a=p.X/w; b=p.Y/h; X1=np.abs(b-a); X2=np.abs(b-(1-a)); p.z+=np.minimum(a,1-a)*np.minimum(b,1-b)*4*16+0; p.z+=(p.noise(160,3)-.5)*4
    for x in (0,w): p.up(np.abs(p.X-x)-26,9,2.5); p.cut(np.abs(p.X-x)-27,2,2,1)
    for x in (13,w-13):
        for y in range(28,h,86): p.dome(p.ci(x,y,7),4,7); p.fill(p.ci(x,y,7),(.16,.155,.15),.6)
    t=np.clip(1-np.abs(p.X-w*.62)/36,0,1)>0; tape=p.rr(w*.62,h/2,74,h+20,0); p.up(tape,.8,1); p.fill(tape,(.30,.30,.295),0); p.z+=np.where(tape<0,(p.noise(9,3)-.5)*1.4,0)
    s=p.age(wear=.42,rust=.95,dirt=.85,drip=[(20,0,60,260,.65),(w-20,0,60,220,.6),(w*.3,0,120,160,.35),(w*.62,0,90,200,.35)],scratch=30,steel=(.17,.165,.16)); return s
def chips(k=4.0,w=60,h=560):
    # what has come off a door frame where trolleys and shoulders strike it: only the bare places count, the rest is not there
    p=Panel(w,h,k,61); p.c[:]=.5; low=np.clip((p.Y-h*.62)/(h*.38),0,1); n=p.noise(30,6,.66); f=p.noise(6,4,.6); e=np.clip(1-p.X/13,0,1)**.7; hit=np.exp(-((p.Y-150)/60)**2)*.75
    c=np.clip((e*(.55+low*.5+hit)+(n-.62)*2.0+low*.36+(f-.5)*.45-.50)*7,0,1)*np.clip((w-3-p.X)/8,0,1)*np.clip(p.Y/16,0,1); core=np.clip((p.blur(c,.45)-.38)*2.4,0,1); m=p.noise(3,3)[...,None]; ru=(np.array([.165,.062,.022])*(1-m)+np.array([.065,.028,.014])*m)*(.75+.5*p.noise(1.2,2)[...,None]); rk=np.clip((p.noise(16,4)-.40+low*.5)*2.4,0,1)[...,None]; under=np.array([.21,.20,.185])*(1-rk)+ru*rk; col=np.array([.27,.26,.24])*(1-core[...,None])+under*core[...,None]; p.c=col.astype(np.float32); return p,c
if __name__=='__main__':
    import time; t=time.time(); O={}
    for n,f,sc in (('bell',bell,.80),('gear',gear,.75),('duct',duct,.375)): s=f(); c,nn=s.out(sc,1.0 if n!='duct' else .8); O[n+'_c']=c; O[n+'_n']=nn.astype(np.float16); b,_=s.out(min(s.k,2.4) if n!='duct' else .9); cv2.imwrite(f'/tmp/lay/{n}_big.jpg',b[...,::-1],[1,92]); print(n,c.shape,round(time.time()-t,1))
    s,a=chips(); W,H=60,560; c=cv2.resize(np.sqrt(s.c),(W,H),interpolation=cv2.INTER_AREA); al=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); O['chips_c']=(c*255).astype(np.uint8); O['chips_a']=(al*255).astype(np.uint8); g=np.array([.30,.33,.32]); cv2.imwrite('/tmp/lay/chips_big.png',(np.sqrt(cv2.resize(s.c*a[...,None]+np.array([.06,.075,.072])*(1-a[...,None]),(180,1680)))*255).astype(np.uint8)[...,::-1]); np.savez_compressed('/home/claude/work/things/out/small.npz',**O)
