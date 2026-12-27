# what people have dropped: two receipts, two little advertisements. and wet feet on the floor, for the layer of shadows
import sys; sys.path.insert(0,'/home/claude/work/things'); from paint import *
MONO='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def lines(p,L,x0,x1,y,mm,step,col):
    im=Image.new('L',(p.W,p.H)); d=ImageDraw.Draw(im)
    for l in L:
        if l=='-': 
            for x in np.arange(x0,x1,1.6): d.line((x*p.k,y*p.k,(x+.9)*p.k,y*p.k),fill=200,width=max(1,int(.25*p.k)))
            y+=step*.7; continue
        a,b,s=(list(l)+[None,1.])[:3] if isinstance(l,tuple) and len(l)<3 else l; f=ImageFont.truetype(MONO if s<1.3 else F%'Black',int(mm*s*p.k*1.12),index=1); y+=step*(s-1)*.5
        if b is None: d.text(((x0+x1)/2*p.k,y*p.k),a,font=f,fill=255,anchor='mm')
        else: d.text((x0*p.k,y*p.k),a,font=f,fill=255,anchor='lm'); d.text((x1*p.k,y*p.k),b,font=f,fill=255,anchor='rm')
        y+=step*(1+(s-1)*.6)
    m=np.asarray(im,np.float32)/255; m*=np.clip((p.noise(14,4,.7)*.7+p.noise(1.2,2)*.3-.16)*4,0,1)*.92; p.c=p.c*(1-m[...,None])+np.asarray(col,np.float32)*m[...,None]; return y
def used(p,dirt=.5,fold=()):
    for a,b in fold: d=p.ln(*a,*b); p.z-=np.clip(1-d/1.2,0,1)*.6; p.c*=(1-.28*np.clip(1-d/1.0,0,1))[...,None]
    n=np.clip((p.noise(34,5)-.44)*1.9,0,1)[...,None]*dirt; p.c=p.c*(1-n)+np.array((.135,.115,.085),np.float32)*n; s=np.clip((p.noise(7,3)-.80)*6,0,1)[...,None]*dirt; p.c=p.c*(1-s)+np.array((.06,.052,.042),np.float32)*s
    # a shoe has been on it
    p.c*=(.90+.16*p.noise(40,3)[...,None]); return p
def shop():
    p=Panel(58,150,5,11); p.c[:]=(.64,.635,.60); y=lines(p,[('편의점 24',None,1.7),('영 수 증',None,1.15),'-',('생수 500ml','1,000',1.),('컵라면 큰컵','1,500',1.),('건전지 AA 2입','3,900',1.),('우비 투명','4,500',1.),('우비 투명','4,500',1.),'-',('합계','15,400',1.35),('현금','20,000',1.),('거스름돈','4,600',1.),'-',('23:47  계산대 1',None,.95),('교환·환불은 영수증 지참',None,.85)],5,53,10,3.1,7.4,(.10,.095,.13))
    for i in range(46):
        if (i*7+3*(i%5))%9<5: p.fill(p.rr(8+i*.92,136,.55,11,0),(.09,.085,.11))
    return used(p,.55,[((0,71),(58,74)),((0,110),(58,107))])
def park():
    p=Panel(58,150,5,12); p.c[:]=(.62,.60,.50); p.fill(p.rr(29,9,58,18,0),(.028,.075,.055)); p.text('주 차 권',29,9.4,8.4,(.66,.65,.60),'Black',chip=.12); y=lines(p,[('지하 주차장',None,1.2),'-',('층','지하 4층',1.05),('입차','23:52',1.5),('출차','--:--',1.5),('요금','------',1.05),'-',('분실하면 나갈 수 없습니다',None,.92),('나갈 때 넣어 주십시오',None,.92)],5,53,29,3.2,9.4,(.045,.043,.042)); lines(p,[('▲ 이쪽으로 넣으십시오',None,.9)],5,53,138,3.0,7,(.05,.048,.045)); return used(p,.6,[((0,60),(58,57))])
def ad1():
    p=Panel(90,52,4.6,13); p.c[:]=(.55,.36,.02); p.fill(p.rr(45,9,90,18,0),(.018,.018,.020)); p.text('24시 대리운전',45,9.2,9.4,(.62,.45,.03),'Black',chip=.10); p.text('1500-0000',45,29,12.6,(.33,.012,.010),'Black',chip=.12); p.text('집까지 안전하게 모십니다',45,44.5,5.2,(.02,.02,.02),'Bold',chip=.12); return used(p,.55,[((60,0),(66,52))])
def ad2():
    p=Panel(90,52,4.6,14); p.c[:]=(.60,.59,.56); p.fill(p.rr(14,26,28,52,0),(.020,.055,.26)); p.up(p.ci(14,20,7),0,1); p.fill(p.ci(14,20,6.4),(.62,.61,.58)); p.fill(p.ci(14,20,2.8),(.020,.055,.26)); p.fill(p.rr(14,33,4.6,18,1),(.62,.61,.58)); p.fill(p.rr(17.6,39,4,2.4,0),(.62,.61,.58)); p.fill(p.rr(17.6,34.5,4,2.4,0),(.62,.61,.58)); p.text('열쇠 · 도어락',58,12,8.4,(.020,.055,.26),'Black',chip=.12); p.text('1500-0000',58,28,9.2,(.32,.014,.012),'Black',chip=.12); p.text('잠긴 문 24시간 출장',58,42.5,5.0,(.03,.03,.03),'Bold',chip=.12); return used(p,.6,[((0,30),(90,24))])
# bare feet, wet: how much of the light of the floor is left. 1.0 x 1.4 m, they walk towards the top
def feet():
    W,H=512,512; X,Y=np.meshgrid((np.arange(W)+.5)/W*1.0-.5,(np.arange(H)+.5)/H*1.4-.7); r=np.random.default_rng(5); out=np.zeros((H,W),np.float32)
    def noise(cells,s): q=np.random.default_rng(s).random((cells,cells)).astype(np.float32); return cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC)
    def foot(cx,cy,side,a,s=1.):
        c,q=np.cos(a),np.sin(a); u=((X-cx)*c+(Y-cy)*q)/s*side; v=(-(X-cx)*q+(Y-cy)*c)/s # u: outwards, v: backwards
        cap=lambda x0,y0,x1,y1,r0,r1: (lambda t: np.hypot(u-x0-(x1-x0)*t,v-y0-(y1-y0)*t)-(r0+(r1-r0)*t))(np.clip(((u-x0)*(x1-x0)+(v-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2),0,1))
        d=cap(.000,.088,.004,.080,.026,.026); d=np.minimum(d,cap(.012,.070,.024,-.020,.012,.020)); d=np.minimum(d,cap(-.018,-.052,.026,-.040,.028,.024))
        for x,y,rr in ((-.030,-.104,.0135),(-.006,-.112,.0095),(.012,-.106,.0088),(.028,-.096,.0082),(.041,-.082,.0076)): d=np.minimum(d,np.hypot(u-x,(v-y)*.85)-rr)
        n=noise(90,int(abs(cx)*1000)+3)*.55+noise(28,int(abs(cy)*1000)+9)*.45; return np.clip(.5-(d+(.52-n)*.010)/.0045,0,1)*(.62+.38*np.clip(noise(40,17)*1.4,0,1))
    out=np.maximum(foot(-.105,-.36,-1,-.10),foot(.105,.34,1,.12)) ; 
    for _ in range(46): # drops beside them
        x,y,q=r.normal(0,.16),r.random()*1.4-.7,r.gamma(2,.0022); out=np.maximum(out,np.clip(1.4-np.hypot(X-x,Y-y)/q,0,1)*.8)
    e=np.minimum(np.minimum(X+.5,.5-X),np.minimum(Y+.7,.7-Y)); out*=np.clip(e/.02,0,1); g=180-out*88; return np.clip(cv2.GaussianBlur(g.astype(np.float32),(0,0),.7),0,255).astype(np.uint8)
SZ={'shop':(150,388),'park':(150,388),'ad1':(300,173),'ad2':(300,173)}
if __name__=='__main__':
    V=[]
    for n,(W,H) in SZ.items(): q=globals()[n](); c=(cv2.resize(np.sqrt(np.clip(q.c,0,1)),(W,H),interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8); m=cv2.resize(q.normal(1.),(W,H),interpolation=cv2.INTER_AREA); m/=np.linalg.norm(m,axis=2,keepdims=True); np.savez_compressed(f'/home/claude/work/things/out/cab_{n}.npz',c=c,n=m.astype(np.float16)); V.append(cv2.copyMakeBorder(cv2.cvtColor(c,cv2.COLOR_RGB2BGR),0,400-H,0,10,cv2.BORDER_CONSTANT))
    f=feet(); cv2.imwrite('/home/claude/work/things/out/feet.png',f); V.append(cv2.cvtColor(cv2.resize(f,(400,400)),cv2.COLOR_GRAY2BGR)); cv2.imwrite('/tmp/litter.png',np.hstack(V))
