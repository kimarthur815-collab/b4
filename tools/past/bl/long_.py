# the tall man's story: he, she and the little one, in the places of park.py and street.py. long_.py picture… [w= h= spp=]
from park import *; from folks import *
def tall(**k): return Man(1.94,ok({MALE:1,YM+'averagemuscle-minweight':.8}),('outfit_male_casualsuit05','hair_short02','shoes_shoes05'),**k)
TINT={'outfit_male_casualsuit05':(1.25,1.25,1.25),'shoes_shoes05':.5}
# ---------- postures
def at_wall(m,R,h): # his face on his arms, his arms on the wall
    h=h+np.array([-.02,-.01,0]); bend(m,R,.16); feet(m,R,h,(-.16,0,-.13),(-.05,0,.14)); m.turn(R,'Neck',about([0,0,1],-.30)); m.turn(R,'Head',about([0,0,1],-.28)); t=m.X0[AT['Head']][1]
    m.reach(R,h,'Left',(.315,t+.05,.10),(.22,t-.45,-.75)); m.reach(R,h,'Right',(.345,t+.08,-.09),(.22,t-.42,.78)); [m.turn(R,S+'Hand',arc(R[AT[S+'Hand']]@(m.X0[AT[S+'F1']]-m.X0[AT[S+'Hand']]),(.0,.05,-q))) for S,q in (('Left',-1),('Right',1))]; return h
def crouch(m,R,h): # down on his heels, one hand towards her
    H=m.X0[0][1]; h=np.array([-.06,H*.47,0]); feet(m,R,h,(.10,.03,-.15,-.03),(.30,0,.15)); bend(m,R,.62); m.turn(R,'Neck',about([0,0,1],.18)); m.turn(R,'Head',about([0,0,1],.12)); m.reach(R,h,'Right',(.72,H*.74,.06),(.2,.45,.6)); m.reach(R,h,'Left',(.40,H*.60,-.20),(.0,.7,-.7)); return h
def walks(m,R,h,k=1.): # a long step; the umbrella hangs from his right hand
    h=h+np.array([0,-.035,0]); feet(m,R,h,(.40*k,.02,-.08,.05),(-.36*k,.07,.08,-.06)); bend(m,R,.08); m.reach(R,h,'Left',(-.22,h[1]-.06,-.27),(-.7,1.2,-.4)); m.reach(R,h,'Right',(.18,h[1]-.02,.27),(-.6,1.2,.5)); fist(m,R,h,'Right'); return h
def cries(m,R,h): # both hands before her eyes
    bend(m,R,.14); m.turn(R,'Neck',about([0,0,1],-.22)); m.turn(R,'Head',about([0,0,1],-.30)); y=m.X0[AT['Head']][1]; m.reach(R,h,'Left',(.150,y+.035,-.035),(.12,y-.32,-.30)); m.reach(R,h,'Right',(.150,y+.030,.035),(.12,y-.32,.30)); feet(m,R,h,(.01,0,-.055),(.0,0,.055)); return h
def creeps(m,R,h,k=1): # on tiptoe, both hands up, as one steals up to somebody
    s=1 if k>0 else -1; h=h+np.array([.02,-.018,0]); feet(m,R,h,(.12*s if s>0 else -.12,.045 if s>0 else .0,-.05,.05),(-.12*s if s>0 else .12,.0 if s>0 else .045,.05,.05)); bend(m,R,.20); m.turn(R,'Head',about([0,0,1],.12)); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(.20,y+.05,-.15),(-.05,y-.10,-.40)); m.reach(R,h,'Right',(.22,y+.02,.13),(-.05,y-.10,.40)); return h
def stick(a,b,col='#1b1c20'): # an umbrella, shut
    a,b=np.array(a,float),np.array(b,float); m=mat('shut'+col,col,.6); d=(b-a); L=np.linalg.norm(d); d/=L; o=[rod(a,b,.007,mat('steel','#9a9a9a',.25,metal=1))]; p=a+d*L*.22; q=b-d*.05; V=[];n=14
    for i,(t,r) in enumerate(((0,.016),(.10,.030),(.55,.036),(.92,.020),(1.,.010))): c=p+(q-p)*t; e1=u(np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0])); e2=np.cross(d,e1); V+=[c+r*(1+.25*math.sin(j*3.1))*(math.cos(j/n*6.283)*e1+math.sin(j/n*6.283)*e2) for j in range(n)]
    mesh('shut',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(4) for j in range(n)],m); e=u(np.cross(d,[0,1,0])); wire([a,a-d*.05,a-d*.085+e*.02,a-d*.09+e*.05,a-d*.06+e*.075,a-d*.03+e*.078],.011,mat('grip','#2b1a12',.4))
Y=5.75
def wall_(what):
    wall_scene(); GROUP.setdefault('base',[]); 
    if what in ('w1','w2'): stand(Kid(),cries,(-1.92,Y-.62),math.radians(-62))
    if what=='w2': m=tall(); stand(m,walks,(1.05,Y-.95),math.radians(178),TINT); p=stand.hand('Right'); stick((p[0],p[1],p[2]+.03),(p[0]+.24,p[1]-.03,.05))
    if what=='w3': stand(Kid(),cries,(-1.92,Y-.62),math.radians(-20)); m=tall(); stand(m,crouch,(-1.02,Y-.72),math.radians(178),TINT); stick((-.45,Y-.08,.92),(-.38,Y-.24,.0))
    if what[0]=='p':
        k=int(what[1]); stand(tall(),at_wall,(1.02,Y-.42),N,TINT); stick((1.62,Y-.06,.92),(1.68,Y-.22,.0)); x,y=((-1.75,Y-.80),(-.95,Y-.92),(-.12,Y-.92))[k-1]; stand(Kid(),lambda m,R,h:creeps(m,R,h,1 if k%2 else -1),(x,y),math.radians(12)) 
    if what[0]=='q': # long after: he has grown, and she has only one boot left
        k=int(what[1]); stand(tall(),at_wall,(1.02,Y-.42),N,{'outfit_male_casualsuit05':(.45,.47,.5),'shoes_shoes05':.3,'body':(.62,.66,.66)},scale=(.95,.92,1.27)); x,y=((-1.75,Y-.80),(-.95,Y-.92),(-.12,Y-.92))[k-1]; stand(Kid(),lambda m,R,h:creeps(m,R,h,1 if k%2 else -1),(x,y),math.radians(12),{'kid':(.52,.54,.50)})
def lane_(what): # he is in a hurry: through the car park, the umbrella in his hand
    site_scene(False); d,s,yaw,k={'l1':(7.4,-1.35,math.radians(-28),1.),'l2':(6.3,.25,math.radians(-28),-1.)}[what]; lamp('AREA',(s+1.6,d-2.8,2.4),34,(.86,.97,1.),to=(s,d,1.0),shape=(1.4,.5)); lamp('AREA',(s-1.2,d+2.4,2.5),46,(.80,.96,1.),to=(s,d,1.2),shape=(1.6,.3)); m=tall(); stand(m,lambda m,R,h:walks(m,R,h,k),(s,d),yaw,TINT); p=stand.hand('Right'); stick((p[0],p[1],p[2]+.05),(p[0]-.30,p[1]+.16,.10))
if __name__=='__main__':
    for k in W_:
        n,g=(k.split(':')+['base'])[:2]
        if n[0]=='l': lane_(n); [shot(f'{n}_{x}',[x]) for x in g.split(',')]
        if n[0] in 'wpq': wall_(n); [shot(f'{n}_{x}',[x]) for x in g.split(',')]
