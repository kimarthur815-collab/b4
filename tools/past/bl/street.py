# the street before the arena in the rain (tools/novel/set.py), seen from where the two of them stood. all the shops are open, or all of them have closed
import sys,os,time,math; A=dict(a.split('=') for a in sys.argv[1:] if '=' in a); W_=[a for a in sys.argv[1:] if '=' not in a]; PW,PH,PS=int(A.get('w',1408)),int(A.get('h',640)),int(A.get('spp',48)); PO=os.environ.get('PAST_OUT','/home/claude/cut/bl/out/')
src=open('/home/claude/b4/tools/novel/set.py').read(); i=src.index("c=bpy.data.cameras.new('c')"); sys.argv=['set.py',str(PW),str(PH),str(PS),'/tmp/x']; exec(src[:i])
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit='VERTICAL'; c.angle=math.radians(38.6); co.location=(1.3,-1.6,.88); co.rotation_euler=(math.pi/2,0,math.radians(9.5)); c.clip_end=300
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=PS; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.04; cy.use_denoising=True; cy.max_bounces=5; cy.sample_clamp_indirect=4; sc.render.resolution_x=PW; sc.render.resolution_y=PH; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.render.threads_mode='FIXED'; sc.render.threads=2; bg.inputs['Strength'].default_value=.55
def go(n): sc.render.filepath=PO+n+'.exr'; t=time.time(); bpy.ops.render.render(write_still=True); print(n,round(time.time()-t,1),'s',flush=True)
import folks as Q; from long_ import tall,TINT,walks; import lib as Lb
# ---------- the two of them. she has white on, he the jacket; the umbrella is held more over her than over him
YAW=math.radians(99.5); AX=(-math.sin(math.radians(9.5)),math.cos(math.radians(9.5))); at=lambda d,s:(1.3+AX[0]*d+AX[1]*s,-1.6+AX[1]*d-AX[0]*s) # so far away, so far to the right
WHITE={'outfit_female_elegantsuit01':(.70,.69,.66,.8),'shoes_shoes03':(.05,.05,.05,.5),'hair_long01':.55}
def her(pose,d,s,yaw): m=Q.Man(1.65,Q.ok({Q.FEM:1,Q.YF+'averagemuscle-minweight':.6}),('outfit_female_elegantsuit01','hair_long01','shoes_shoes03')); return Q.stand(m,pose,at(d,s),yaw,WHITE)
def rests(m,R,h,look=0.,low=.06): Q.feet(m,R,h,(.0,0,-.075),(.02,0,.075)); m.turn(R,'Neck',Q.about([0,1,0],look*.4)); m.turn(R,'Head',Q.about([0,1,0],look*.6)); m.turn(R,'Head',Q.about([0,0,1],-low)); y=h[1]; m.reach(R,h,'Left',(.10,y-.06,-.13),(-.35,y+.15,-.50)); m.reach(R,h,'Right',(.12,y-.08,.10),(-.35,y+.15,.50)); return h
def holds(m,R,h): # the umbrella in the hand on her side
    Q.feet(m,R,h,(.0,0,-.10),(.03,0,.10)); Q.bend(m,R,.03); m.turn(R,'Neck',Q.about([0,1,0],.18)); m.turn(R,'Head',Q.about([0,1,0],.30)); m.turn(R,'Head',Q.about([0,0,1],-.16)); y=h[1]; m.reach(R,h,'Left',(.24,y+.36,-.22),(-.1,y+.05,-.55)); Q.fist(m,R,h,'Left'); m.reach(R,h,'Right',(-.02,y-.08,.27),(-.7,y+.2,.45)); return h
def key(d,s,warm=1.,cold=1.): # what falls on them from the shops, and from the lamp behind us
    x,y=at(d,s); a=at(d-2.6,s+2.4); Lb.lamp('AREA',(*a,2.7),70*warm,(1.,.76,.50),to=(x,y,1.0),shape=(1.6,1.0)); b=at(d-2.2,s-2.2); Lb.lamp('AREA',(*b,2.9),34*cold,(.62,.78,1.),to=(x,y,1.0),shape=(1.4,1.0)); c_=at(d+2.2,s+.8); Lb.lamp('AREA',(*c_,3.2),60*warm,(1.,.74,.46),to=(x,y,1.3),shape=(1.2,.6))
def pair():
    key(4.8,0)
    her(lambda m,R,h:rests(m,R,h,-.42,.02),4.75,-.30,YAW); m=tall(); Q.stand(m,holds,at(4.8,.25),YAW+math.radians(3),TINT); p=Q.stand.hand('Left'); Lb.umbrella((p[0],p[1],p[2]),(math.radians(-7),math.radians(-15),0),'#cfc6b2',R=.60,held=True)
def alone(d=5.2,s=-.10,yaw=None): her(lambda m,R,h:rests(m,R,h,.25,.16),d,s,yaw if yaw is not None else YAW+math.radians(38))
PEOPLE=[('outfit_male_elegantsuit01','hair_short04','shoes_shoes05',0),('outfit_male_casualsuit03','hair_short03','shoes_shoes02',0),('outfit_female_elegantsuit01','hair_bob01','shoes_shoes03',1)]
def passer(i,d,s,yaw,k=1.):
    o,hh,sh,f=PEOPLE[i%3]; m=Q.Man(1.62 if f else 1.74,Q.ok({Q.FEM if f else Q.MALE:1}),(o,hh,sh))
    def go_(m,R,h): h=walks(m,R,h,k*(.8 if f else .95)); m.reach(R,h,'Right',(.25,h[1]+.26,.16),(-.2,h[1]-.05,.6)); Q.fist(m,R,h,'Right'); m.turn(R,'Head',Q.about([0,0,1],-.14)); return h
    Q.stand(m,go_,at(d,s),yaw,{o:.35 if not f else (.10,.11,.15,.8),sh:.4,hh:.5}); p=Q.stand.hand('Right'); Lb.umbrella(p,(0,math.radians(10),yaw),('#15171c','#1c2430','#241c20')[i%3],R=.56,held=True)
if 'open' in W_: go('street_open')
def shut():
    for n in ('warmg','coolg','warm2','vlit','sg#c8362b','sg#2c6cc4','sg#1f9a62','sg#b33a86','sg#c98a24','sg#d0452c','red','po0','po1','po2','po3','po_'):
        m=M.get(n)
        if not m: continue
        p=[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; e=p.inputs['Emission Strength']; [m.node_tree.links.remove(k) for k in list(e.links)]; e.default_value=0. if n!='warm2' else .12
    m=mat('paper'); p=[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; p.inputs['Emission Strength'].default_value=.10; bg.inputs['Strength'].default_value=.30
    for o in sc.objects:
        if o.type=='LIGHT': o.data.energy*=.55

if 'open' in W_: go('street_open')
if 'pair' in W_: pair(); go('street_pair')
if 'wait' in W_: key(5.2,-.1); alone(); go('street_wait')
if 'shut' in W_: shut(); go('street_shut')
if 'late' in W_: shut(); key(5.2,-.1,.06,.9); alone(); go('street_late')
if 'past1' in W_: shut(); key(5.2,-.1,.06,.8); alone(); passer(0,4.3,-1.35,YAW-N if False else math.radians(9.5)); passer(2,6.4,1.5,math.radians(9.5+180)); go('street_past1')
if 'past2' in W_: shut(); key(5.2,-.1,.06,.8); alone(); passer(1,4.1,1.25,math.radians(9.5+180),-1.); passer(0,6.6,-1.9,math.radians(9.5),-1.); go('street_past2')
if 'far' in W_: # he, a long way off, under the last lamp
    shut(); key(15.5,1.0,.5,1.2); m=tall(); Q.stand(m,lambda m,R,h:holds(m,R,h),at(15.5,1.0),YAW+math.pi,{'outfit_male_casualsuit05':.35,'shoes_shoes05':.3,'body':.35}); p=Q.stand.hand('Left'); Lb.umbrella(p,(math.radians(6),math.radians(8),0),'#cfc6b2',R=.60,held=True); go('street_far')
