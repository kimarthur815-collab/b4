# guard, third picture: he runs down the corridor with his gloves on, and through the doors at its end
from shoot import *
n=47; mode=sys.argv[1] if len(sys.argv)>1 else 'all'; fresh(640,480,10); L=9.4; corridor(L); s=bpy.context.scene; m=Man(1.73,FIGHTER,('hair_short04','shoes_shoes05')); lp=Loop(Move(m,'09_03'),15,91); b=Boxer(m,RATE)
X0=.55; go=lambda t:(np.eye(3),np.array([X0,0,-.18+.10*sst(0,2,t)])); 
R,h=lp.at(0); settle(b,m,R,h,go(0)); PRE=len(b.F)
for i in range(n*EV): t=i/RATE; R,h=lp.at(t*1.06); b.add(R,h,go(t))
b.stage('g3'); s.frame_end=len(b.F)
# behind the doors it is white
box('room',(L+2.2,-.1,-2.5),(L+2.3,3.2,2.5),Mat('white',.95,.6).glow(7,light=True)); box('roomf',(L+.1,-.1,-2.5),(L+2.3,0,2.5),terrazzo(.6)); box('roomc',(L+.1,3.05,-2.5),(L+2.3,3.1,2.5),Mat('w2',.9,.7)); box('rw',(L+.1,0,-2.5),(L+2.3,3.1,-2.4),Mat('w3',.9,.7)); box('rw',(L+.1,0,2.4),(L+2.3,3.1,2.5),Mat('w3',.9,.7))
reach_=(L-.55-X0)/(3.35*1.06); print('at the doors after',round(reach_,2),'s')
def doors(i):
    k=sst(reach_-.02,reach_+.34,i/FPS)
    for o,q in SW: o.rotation_euler=(0,0,q*k*1.45)
eye((-.95,1.18,.52),(8,1.02,-.06),27)
pics=None if mode=='all' else [int(v) for v in mode.split(',')]
take_shot('g3',n,list(b.o.values()),PRE,each=doors,full=lambda i:i/FPS>reach_-.08,pics=pics)
sheet('g3',step=1 if pics else 4)
