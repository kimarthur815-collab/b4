# the builder's story: the site at dusk, the cellar, the hole, and the house when it was done. crawl_.py picture:lamps …
from park import *; from folks import *; from long_ import walks
OLD=(.46,.44,.42); WORK={'outfit_male_worksuit01':(.95,.95,.98),'shoes_shoes02':.5}
def him(): return Man(1.71,ok({MALE:1,YM+'averagemuscle-averageweight':1.}),('outfit_male_worksuit01','hair_short03','shoes_shoes02'))
CHILD='macrodetails/asian-male-child'
def son(tall=1.08):
    q='child-averagemuscle-averageweight'; m=Man(tall,ok({CHILD:1,'macrodetails/universal-male-'+q:1,'macrodetails/height/male-'+q+'-minheight':1.}),('outfit_male_casualsuit06','hair_short02','shoes_shoes06')); y0=m.X0[AT['Neck']][1]+.012; c=np.array([m.X0[AT['Head']][0],y0,0]) # a small one has a large head on narrow shoulders
    def small(P): t=np.clip((P[:,1]-y0)/.035,0,1)[:,None]; w_=.86+.14*np.clip((P[:,1]-y0)/.03+.5,0,1); P=P*np.c_[P[:,0]*0+1,P[:,0]*0+1,w_]; return P*(1-t)+(c+(P-c)*1.24)*t
    seen={}; [q_.__setitem__('V',seen.setdefault(id(q_['V']),small(np.asarray(q_['V'],float)))) for q_ in m.parts.values()]; m.X0=small(np.asarray(m.X0,float)); m.V=seen.get(id(m.V),m.V) if False else m.parts['body']['V']; m.parts['outfit_male_casualsuit06']['tex']=bare('outfit_male_casualsuit06.jpg',(.95,.30,.22),'son06.jpg'); return m
def helm(yaw,tip=0.,col='#e9b11c',up_=.112,fw=.018): # on the head of whoever was put there last
    p=np.array(stand.hand('','Head')); m=mat('helm'+col,col,.32,coat=.4); m.times(m.ramp(m.noise(30,5,.6),.3,.7,.72,1.05)); P=[(.150,0),(.146,.006),(.137,.010),(.134,.045),(.120,.085),(.085,.118),(.040,.131),(.0,.133)]; o=lathe(P,m,40); o.scale=(1.13,.98,1.); e=link(bpy.data.objects.new('helm',None)); o.parent=e
    k=box((-.128,-.016,.0),(.128,.016,.012),m,.004); k.location=(0,0,.128); k.parent=e; b=mesh('peak',[(.10,-.10,.004),(.10,.10,.004),(.205,.055,-.012),(.215,0,-.014),(.205,-.055,-.012)],[(0,4,3,2,1)],m,smooth=False); b.modifiers.new('s','SOLIDIFY').thickness=.006; b.parent=e
    e.rotation_euler=(0,tip,yaw); e.location=(p[0]+math.cos(yaw)*fw,p[1]+math.sin(yaw)*fw,p[2]+up_); return e
def dusk(lo=(.95,.42,.14),mid=(.42,.22,.22),hi=(.045,.07,.16),k=1.,cloud=.6):
    n=bpy.context.scene.world.node_tree; L=n.links.new; bg=n.nodes['Background']; tc=n.nodes.new('ShaderNodeTexCoord'); sp=n.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); r=n.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.0; e[0].color=(*lo,1); e[1].position=.62; e[1].color=(*hi,1); q=e.new(.20); q.color=(*mid,1)
    z=n.nodes.new('ShaderNodeMath'); z.operation='ADD'; ns=n.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=2.6; ns.inputs['Detail'].default_value=8; ns.inputs['Roughness'].default_value=.58; mp=n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,5.); L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],ns.inputs['Vector']); mu=n.nodes.new('ShaderNodeMapRange'); L(ns.outputs[0],mu.inputs[0]); [setattr(mu.inputs[i+1],'default_value',v) for i,v in enumerate((.3,.7,-.13*cloud,.13*cloud))]
    L(sp.outputs[2],z.inputs[0]); L(mu.outputs[0],z.inputs[1]); L(z.outputs[0],r.inputs[0]); L(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=k
def mud():
    g=mat('mud',(.115,.085,.060),.9); g.times(g.ramp(g.noise(1.1,7,.62),.3,.75,.55,1.35)); wet=g.ramp(g.noise(.42,4,.5,.4),.52,.575); g.rough(g.ramp(wet,0,1,.9,.03)); g.bump(g.math('MULTIPLY',g.noise(5.5,9,.68),g.ramp(wet,0,.7,1,.0)),.8,.09); return g
def frame(X0,X1,Y0,Y1,floors=6,H=3.3,nx=6,ny=3,top=True,rods_=True):
    c=mat('raw',(.36,.35,.33),.85); c.times(c.ramp(c.noise(.8,7,.65),.3,.75,.62,1.08)); st=mat('steel_'); s=mat('scaf',(.32,.20,.08),.55)
    for f in range(floors+1):
        z=f*H; box((X0-.6,Y0-.6,z-.24),(X1+.6,Y1+.6,z),c)
        if f==floors: break
        for i in range(nx): 
            for j in range(ny): x=X0+(X1-X0)*i/(nx-1); y=Y0+(Y1-Y0)*j/(ny-1); box((x-.27,y-.27,z),(x+.27,y+.27,z+H-.24),c)
    if top: # it goes on above: the irons stand out of it
        z=floors*H
        for i in range(nx):
            x=X0+(X1-X0)*i/(nx-1)
            for a in (-.2,0,.2): rod((x+a,Y0,z),(x+a*1.15,Y0,z+1.15+.15*math.sin(i*2+a*9)),.022,mat('rust',(.16,.07,.035),.8),6)
    if rods_: # what they climb on, before it
        for x in np.arange(X0-.4,X0+(X1-X0)*.62,2.1): rod((x,Y0-1.5,0),(x,Y0-1.5,floors*H+.9),.035,s,6)
        for z in np.arange(1.9,floors*H+.8,1.9): rod((X0-.5,Y0-1.5,z),(X0+(X1-X0)*.62,Y0-1.5,z),.03,s,6); box((X0-.4,Y0-1.7,z-.90),(X0+(X1-X0)*.6,Y0-.9,z-.86),mat('plank',(.24,.16,.08),.8))
        for i,x in enumerate(np.arange(X0-.4,X0+(X1-X0)*.5,2.1*2)): rod((x,Y0-1.5,.2+i*1.9),(x+4.2,Y0-1.5,4.0+i*1.9),.026,s,6)
        n=Mat('net',(.05,.20,.13),.9); n.p.inputs['Alpha'].default_value=.72; box((X0-.5,Y0-1.56,6.2),(X0+(X1-X0)*.34,Y0-1.54,floors*H+.6),n)
def crane(x,y,h_=34,a=math.radians(150)):
    m=mat('crane',(.30,.18,.03),.6); q=.55
    for sx,sy in ((-q,-q),(q,-q),(q,q),(-q,q)): rod((x+sx,y+sy,0),(x+sx,y+sy,h_),.055,m,6)
    for k in range(int(h_/1.6)): z=k*1.6; s=1 if k%2 else -1; rod((x-q*s,y-q,z),(x+q*s,y-q,z+1.6),.035,m,6); rod((x+q,y-q*s,z),(x+q,y+q*s,z+1.6),.035,m,6)
    d=np.array([math.cos(a),math.sin(a),0]); o=np.array([x,y,h_]); 
    for off,z in ((-.5,0),(.5,0),(0,1.2)): e=np.array([-d[1],d[0],0])*off; rod(tuple(o+e+[0,0,z]-d*8),tuple(o+e+[0,0,z*(1 if z else 1)]+d*30),.055,m,6)
    for k in range(-5,20): p=o+d*k*1.5; rod(tuple(p+[0,0,1.2]),tuple(p+d*.75+np.array([-d[1],d[0],0])*.5),.03,m,6); rod(tuple(p+[0,0,1.2]),tuple(p-d*.75+np.array([-d[1],d[0],0])*.5),.03,m,6)
    rod(tuple(o+[0,0,1.2]),tuple(o+[0,0,5.5]),.10,m,6); wire([tuple(o+[0,0,5.5]),tuple(o+d*20+[0,0,1.2])],.03,m); wire([tuple(o+[0,0,5.5]),tuple(o-d*8+[0,0,1.2])],.03,m); box(tuple(o-d*8-[.9,.9,2.0]),tuple(o-d*8+[.9,.9,.2]),mat('raw')); wire([tuple(o+d*17),tuple(o+d*17-[0,0,11.])],.02,m); ball(tuple(o+[0,0,5.7]),.22,Mat('red_','#ff3018').glow(40,'#ff3018'))
def fence(y,x0,x1,gap=None):
    a=mat('sheet_',(.42,.45,.46),.45,.3); a.times(a.ramp(a.noise(1.8,6,.65),.3,.75,.6,1.05)); b=mat('sheetb',(.05,.13,.26),.45); 
    for x in np.arange(x0,x1,.5):
        if gap and gap[0]<x<gap[1]: continue
        box((x,y-.02+.02*(int(x*2)%2),0),(x+.49,y+.02+.02*(int(x*2)%2),2.35),b if int(math.floor(x*2))%8 in (0,1) else a)
def site(what):
    fresh(w,h,spp); stuff(); dusk(k=.9); box((-60,-6,-.3),(60,90,0),mud()); sun=bpy.data.lights.new('sun','SUN'); sun.energy=2.2; sun.color=(1.,.52,.24); sun.angle=.02; o=link(bpy.data.objects.new('sun',sun)); o.rotation_euler=(math.radians(80),0,math.radians(62)); GROUP.setdefault('base',[]).append((o,0))
    frame(-11,8,24,33); crane(15,38); fence(17.5,-40,40,(1.2,5.4)); rk=mat('raw')
    for f,x,p in ((0,-3,240),(1,4.4,200),(2,-7,200),(3,.6,220),(5,5.0,240)): lamp('POINT',(x,27,f*3.3+2.7),p*2.2,(1.,.72,.36),.12); b=ball((x,26.2,f*3.3+2.75),.10,Mat('wl','#ffd9a0').glow(90,'#ffc878'),(1,1,1),12); b.visible_diffuse=False
    for i,(x,y) in enumerate(((-5.6,11.5),(-5.0,11.5),(-5.3,11.5),(6.6,12.5))): box((x-.25,y-.8,.02+.0*i),(x+.25,y+.8,.30+.10*i),mat('sack%d'%i,((.42,.40,.36),(.38,.36,.33),(.45,.42,.38),(.30,.18,.08))[i],.9),.06)
    [rod((5.0+.09*i,9.5,.05+.07*(i%3)),(5.6+.09*i,15.5,.05+.07*(i%3)),.03,mat('rust',(.16,.07,.035),.8),6) for i in range(9)]
    if what=='c1': # he looks up at it
        m=him()
        def p(m,R,h): feet(m,R,h,(-.02,0,-.13),(.04,0,.13)); m.turn(R,'Neck',about([0,0,1],.16)); m.turn(R,'Head',about([0,0,1],.22)); y=h[1]; m.reach(R,h,'Left',(.02,y-.06,-.27),(-.6,1.2,-.5)); m.reach(R,h,'Right',(-.05,y+.07,.22),(-.5,1.15,.7)); return h
        stand(m,p,(-1.35,3.3),N-.14,WORK); helm(N-.14,-.32); q=stand.hand('Left'); box((q[0]-.02,q[1]-.10,q[2]-.24),(q[0]+.07,q[1]+.10,q[2]-.12),mat('tin',(.62,.50,.20),.3,metal=.8),.02); lamp('AREA',(3.4,1.2,2.6),30,(1.,.60,.32),to=(-1.35,3.3,1.2),shape=(1.2,1.2)); eye((0,-.6,1.42),(-.1,20,5.6),40.)
    if what=='c3': # hand in hand
        m=him(); a=N-.03
        def p(m,R,h): feet(m,R,h,(-.03,0,-.12),(.05,0,.13)); m.turn(R,'Neck',about([0,0,1],.10)); m.turn(R,'Head',about([0,0,1],.16)); y=h[1]; m.reach(R,h,'Right',(.05,y-.045,.34),(-.4,1.2,.6)); m.reach(R,h,'Left',(-.02,y-.06,-.26),(-.6,1.2,-.5)); return h
        stand(m,p,(-.42,3.5),a,WORK); helm(a,-.24); q=stand.hand('Right'); k=son()
        def s_(m,R,h): feet(m,R,h,(-.02,0,-.075),(.03,0,.08)); m.turn(R,'Neck',about([0,0,1],.14)); m.turn(R,'Head',about([0,0,1],.24)); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(.07,y+.0,-.235),(-.2,y-.28,-.35)); m.reach(R,h,'Right',(.32,y+.23,.10),(.1,y-.05,.34)); return h
        stand(k,s_,(q[0]+.215,3.47),a+.05,{'shoes_shoes06':.6,'hair_short02':(1.8,1.6,1.5)}); lamp('AREA',(3.0,.9,2.4),26,(1.,.60,.32),to=(0,3.5,.9),shape=(1.2,1.2)); eye((.0,-.05,1.02),(0,20,4.3),38.6)
def crayon(path): # what he has in the lid of his lunch box: his child drew it
    import cv2; g=np.random.default_rng(3); H_,W__=900,1240; a=np.full((H_,W__,3),(214,226,232),np.float32); tooth=cv2.GaussianBlur(g.normal(0,1,(H_,W__)).astype(np.float32),(0,0),1.1); tooth/=tooth.std()
    def line(P,c,w_=15,n=2):
        for _ in range(n):
            m=np.zeros((H_,W__),np.uint8); Q=np.array(P,float)+g.normal(0,3.2,(len(P),2)); cv2.polylines(m,[np.int32(Q*8)],False,255,int(w_*g.uniform(.8,1.15)),cv2.LINE_AA,3); k=(cv2.GaussianBlur(m,(0,0),1.6)/255.)*np.clip(.62+.42*tooth,0,1); a[:]=a*(1-k[...,None]*.88)+np.array(c[::-1],np.float32)*k[...,None]*.88
    def arc_(cx,cy,rx,ry,t0=0,t1=6.4,n=40): return [(cx+rx*math.cos(t),cy+ry*math.sin(t)) for t in np.linspace(t0,t1,n)]
    def fill(x0,y0,x1,y1,c,w_=17,st=15):
        P=[]; y=y0; k=0
        while y<y1: P+=[(x0,y),(x1,y+st*.6)][::1 if k%2==0 else -1]; y+=st; k+=1
        line(P,c,w_,1)
    G,R_,B_,Y_,K,S_=(70,150,60),(214,60,46),(48,92,190),(240,180,30),(50,46,52),(236,170,130)
    [line([(40+i*30,820+8*math.sin(i)),(52+i*30,790)],G,13,1) for i in range(39)]; line([(30,835),(1210,828)],G,18)
    fill(880,250,1130,800,(150,150,156)); line([(880,810),(880,240),(1132,240),(1132,810)],K,14); [[line([(912+c*74,290+r*110),(960+c*74,290+r*110),(960+c*74,345+r*110),(912+c*74,345+r*110),(912+c*74,290+r*110)],Y_,14,2) for c in range(3)] for r in range(4)]
    line(arc_(150,130,64,64),R_,17); [line([(150+84*math.cos(t),130+84*math.sin(t)),(150+122*math.cos(t),130+122*math.sin(t))],R_,14,1) for t in np.arange(0,6.2,.62)]
    line(arc_(420,330,92,98),K,13); fill(338,205,506,262,Y_,19,13); line([(312,268),(530,264)],Y_,24,2); line(arc_(388,322,8,10),K,14); line(arc_(452,322,8,10),K,14); line(arc_(420,352,46,36,.25,2.9,16),R_,15); fill(352,445,490,640,B_); line([(350,440),(492,440),(498,650),(346,650),(350,440)],B_,14); line([(384,655),(378,800)],B_,30,2); line([(460,655),(466,800)],B_,30,2); line([(350,470),(268,590)],B_,24,2); line([(492,470),(590,600)],B_,24,2)
    line(arc_(676,520,64,66),K,13); line(arc_(676,480,60,34,3.2,6.2,18),K,22,3); line(arc_(654,514,6,8),K,13); line(arc_(700,514,6,8),K,13); line(arc_(677,534,30,24,.25,2.9,14),R_,13); fill(634,598,718,700,R_,16,13); line([(655,705),(652,800)],K,20,2); line([(700,705),(704,800)],K,20,2); line([(634,618),(594,606)],R_,18,2); line([(718,616),(778,560)],R_,18,2)
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('L',(W__,H_),0); d=ImageDraw.Draw(im); f=[ImageFont.truetype(HAN,z) for z in (182,170,190,176,186)]; [d.text((236+i*138+(44 if i>1 else 0),14+y),t,font=f[i],fill=255,stroke_width=6,stroke_fill=255) for i,(t,y) in enumerate(zip('아빠최고!',(10,-4,8,0,6)))]; m=cv2.warpAffine(np.asarray(im),cv2.getRotationMatrix2D((560,110),2.5,1),(W__,H_)); m=cv2.erode(m,np.ones((3,3),np.uint8)); k=(cv2.GaussianBlur(m,(0,0),1.3)/255.)*np.clip(.66+.42*tooth,0,1); a[:]=a*(1-k[...,None]*.9)+np.array((190,92,48),np.float32)*k[...,None]*.9
    a+=tooth[...,None]*2.2; cv2.imwrite(path,a.clip(0,255).astype(np.uint8))
def lunch(what):
    fresh(w,h,spp); stuff(); crayon(TEX+'draw.png'); wd=mat('plk',(.30,.20,.12),.75); gr=wd.noise(4,8,.65,.8,(9,.7,9)); wd.times(wd.ramp(gr,.25,.8,.45,1.35)); wd.bump(gr,.35,.004); [box((-1.2,-.62+i*.21,-.04),(1.4,-.415+i*.21,0),wd,.004) for i in range(8)]
    tin=mat('tin',(.66,.53,.22),.28,metal=.9); tin.rough(tin.ramp(tin.noise(14,6,.6),.3,.75,.18,.45)); W_l,D_=.150,.110; e=link(bpy.data.objects.new('lid',None)); parts=[box((-W_l,-D_,0),(W_l,D_,.004),tin)]+[box(a,b,tin,.002) for a,b in (((-W_l,-D_,0),(W_l,-D_+.004,.018)),((-W_l,D_-.004,0),(W_l,D_,.018)),((-W_l,-D_,0),(-W_l+.004,D_,.018)),((W_l-.004,-D_,0),(W_l,D_,.018)))]
    P=Mat('draw',(.8,.8,.8),.8); P.color(P.picture(TEX+'draw.png')); V=[((a-.5)*.272,(b-.5)*.197,.006+.004*max(0,math.sin(a*4+b*3))+.010*max(0,b-.8)*5*(a-.5)**2*4) for b in np.linspace(0,1,16) for a in np.linspace(0,1,22)]; U_=[(a,b) for b in np.linspace(0,1,16) for a in np.linspace(0,1,22)]; parts.append(mesh('draw',V,[(j*22+i,j*22+i+1,(j+1)*22+i+1,(j+1)*22+i) for j in range(15) for i in range(21)],P,uv=U_))
    for o in parts: o.parent=e
    e.rotation_euler=(0,0,math.radians(5)); e.location=(-.035,.015,.0); b=[box((-.150,-.110,0),(.150,.110,.006),tin)]+[box(a,b_,tin,.003) for a,b_ in (((-.150,-.110,0),(.150,-.105,.055)),((-.150,.105,0),(.150,.110,.055)),((-.150,-.11,0),(-.145,.11,.055)),((.145,-.11,0),(.150,.11,.055)))]; e2=link(bpy.data.objects.new('bx',None)); [setattr(o,'parent',e2) for o in b]; e2.location=(.335,.055,0); e2.rotation_euler=(0,0,math.radians(-9)); rc=mat('rice',(.80,.78,.72),.7); rc.bump(rc.noise(160,3,.6),.9,.006); o=box((-.143,-.103,.004),(.143,.103,.040),rc,.012); o.parent=e2; o=ball((0,0,.040),.020,mat('plum',(.32,.03,.03),.25),(1,1,.7)); o.parent=e2
    hd=mat('haft',(.36,.22,.10),.6); hs=mat('hmh',(.16,.16,.17),.35,metal=.9); rod((-.43,-.20,.02),(-.24,.13,.022),.013,hd); q=u(np.array([.33,-.19,0])); c=np.array([-.235,.14,.026]); rod(tuple(c-q*.05),tuple(c+q*.045),.019,hs); rod(tuple(c-q*.05),tuple(c-q*.092),.010,hs)
    lamp('SPOT',(1.7,.9,.62),60,(1.,.62,.30),.03,to=(0,0,0),spot=math.radians(42),blend=.5); lamp('AREA',(-.8,.7,1.1),4.2,(.55,.66,1.),to=(0,0,0),shape=(.8,.5)); lamp('AREA',(.2,-.6,.8),1.1,(1.,.8,.6),to=(0,0,0),shape=(.5,.3)); cc=eye((-.01,-.40,.40),(.02,.005,.0),30.); cc.data.clip_start=.01; cc.data.dof.use_dof=True; cc.data.dof.focus_distance=.56; cc.data.dof.aperture_fstop=7.
def cellar(what): # d1: the lamp hangs still. d2: it does not
    fresh(w,h,spp); stuff(); c=mat('raw',(.36,.35,.33),.85); c.times(c.ramp(c.noise(.8,7,.65),.3,.75,.62,1.08)); g=mat('flr',(.17,.155,.14),.8); g.times(g.ramp(g.noise(1.2,7,.62),.3,.75,.6,1.3)); g.bump(g.noise(9,8,.7),.5,.03); box((-9,-3,-.1),(9,14,0),g); box((-9,-3,2.9),(9,14,3.1),mat('ceil')); box((-9,13.8,0),(9,14,3),c); [box((x,-3,0),(x+.1,14,3),c) for x in (-9.05,8.95)]
    [box((-9,y-.2,2.5),(9,y+.2,2.9),c,.01) for y in (3.1,8.2,13.)]; [box((x-.3,y-.3,0),(x+.3,y+.3,2.9),c,.012) for x in (-4.2,4.2) for y in (3.1,8.2)]; br=what!='d1'; pr=mat('prop',(.34,.07,.03),.6); G=np.random.default_rng(5)
    for x in np.arange(-6.6,7,1.65): 
        for y in (5.6,10.6): lean=(G.normal(0,.16),G.normal(0,.12)) if br else (0,0); rod((x,y,0),(x+lean[0]*2.4,y+lean[1]*2.4,2.5 if br else 2.82),.032,pr,10); rod((x,y,0),(x+lean[0]*1.2,y+lean[1]*1.2,1.35),.044,pr,10)
        [box((x-.05,5.45,2.80),(x+.05,10.8,2.9),mat('plank',(.24,.16,.08),.8))]
    a=math.radians(24 if br else 0); P0=np.array([.75,5.0,2.9]); q=P0+np.array([math.sin(a)*.72,0,-math.cos(a)*.72]); wire([tuple(P0),tuple(q)],.007,mat('dkc',(.02,.02,.02),.5)); d_=u(q-P0); rod(tuple(q-d_*.05),tuple(q+d_*.02),.022,mat('dkc',(.02,.02,.02),.5)); b=ball(tuple(q+d_*.065),.042,Mat('blb','#fff0cc').glow(60,'#ffe2a8')); b.visible_shadow=False; GROUP.setdefault('bulb',[]).append((b,0)); lamp('POINT',tuple(q+d_*.065),190 if not br else 150,(1.,.78,.48),.045,group='bulb')
    m=him()
    if not br:
        def p(m,R,h): feet(m,R,h,(.16,0,-.14),(-.14,0,.15)); bend(m,R,.12); m.turn(R,'Neck',about([0,0,1],.05)); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(.42,y-.12,-.10),(.1,y-.4,-.45)); m.reach(R,h,'Right',(.22,y+.16,.27),(-.15,y-.12,.55)); fist(m,R,h,'Right'); fist(m,R,h,'Left'); return h
        stand(m,p,(-.55,5.35),math.radians(12),WORK); helm(math.radians(12),.05); r=np.array(stand.hand('Right')); rod(tuple(r+[-.02,0,-.06]),tuple(r+[-.10,.02,.25]),.012,mat('haft',(.36,.22,.10),.6)); rod(tuple(r+[-.16,.02,.25]),tuple(r+[-.02,.02,.26]),.019,mat('hmh',(.16,.16,.17),.35,metal=.9))
    else: # it comes down on him
        def p(m,R,h): H=m.X0[0][1]; h=np.array([-.05,H*.62,0]); feet(m,R,h,(.28,.0,-.17),(-.26,.03,.18,-.05)); bend(m,R,.50); m.turn(R,'Neck',about([0,0,1],-.2)); m.turn(R,'Head',about([0,0,1],-.25)); m.reach(R,h,'Left',(.46,H*1.36,-.09),(.62,H*.9,-.55)); m.reach(R,h,'Right',(.34,H*1.42,.13),(.45,H*.95,.62)); return h
        stand(m,p,(-.75,5.3),math.radians(8),WORK); helm(math.radians(8),.42,fw=.03)
        for i in range(150): # pieces of the ceiling, in the air and on the ground
            x,y=G.normal(.9,2.0),G.uniform(3.4,8.); z=G.uniform(0,2.8)**1.0 if i>60 else 0; r_=(G.uniform(.03,.13) if z else G.uniform(.05,.22))*(1.5 if i%17==0 else 1)
            if abs(x+.75)<.5 and abs(y-5.3)<.6 and z<1.7: continue
            V=G.normal(0,1,(8,3)); V=np.array([[sx,sy,sz] for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)])*r_*G.uniform(.35,1.,(8,3))*(1,1,.7); o=mesh('pc',V+[x,y,z+(r_*.3 if not z else 0)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],c,smooth=False)
        o=box((-1.6,-.9,-.13),(1.6,.9,.13),c); o.location=(2.3,7.2,1.25); o.rotation_euler=(math.radians(18),math.radians(42),.2); [rod((1.3+.2*k,6.6+.2*k,2.0-.1*k),(.9+.25*k,6.4+.2*k,2.9),.012,mat('rust',(.16,.07,.035),.8),6) for k in range(5)]
    v=Mat('air',(.5,.5,.5)); n=v.t; n.nodes.remove(v.p); s=n.nodes.new('ShaderNodeVolumePrincipled'); s.inputs['Color'].default_value=(.78,.70,.60,1); s.inputs['Density'].default_value=.0; ns=v.noise(.75,5,.6,.6); dens=v.ramp(ns,.38,.72,.02 if br else .012,.42 if br else .03); v.L(dens,s.inputs['Density']); v.L(s.outputs[0],n.nodes['Material Output'].inputs['Volume']); a_=box((-6,1.2,.0),(6,12,2.89),v); bpy.context.scene.cycles.volume_step_rate=3.; bpy.context.scene.cycles.volume_bounces=0
    lamp('AREA',(-5.,1.,2.2),12 if br else 26,(.45,.58,.9),to=(0,6,1.),shape=(1.,1.4)); eye((0,-.1,1.30),(.05,6,1.34),38.6)
# ---------- the hole. a pipe that goes up to where the others are, a hammer, and one crack with light in it. ray: what falls through it
def lump(G,c,at,r_,flat=.7): V=np.array([[sx,sy,sz] for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)])*r_*G.uniform(.45,1.,(8,3))*(1,1,flat); a=G.uniform(0,6.28); R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); return mesh('pc',V@R.T+np.array(at),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],c,smooth=False)
def raw_(): c=mat('raw',(.36,.35,.33),.85); c.times(c.ramp(c.noise(.8,7,.65),.3,.75,.62,1.08)); c.bump(c.noise(14,8,.7),.35,.02); return c
def slab(c,at,size,rot): o=box(tuple(-np.array(size)/2),tuple(np.array(size)/2),c,.012); o.location=at; o.rotation_euler=[math.radians(a) for a in rot]; return o
def air(lo,hi,a,b,step=3.): # dust, so that light can be seen on its way
    v=Mat('air',(.5,.5,.5)); n=v.t; n.nodes.remove(v.p); s=n.nodes.new('ShaderNodeVolumePrincipled'); s.inputs['Color'].default_value=(.80,.76,.70,1); v.L(v.ramp(v.noise(1.6,5,.6,.7),.34,.72,a,b),s.inputs['Density']); v.L(s.outputs[0],n.nodes['Material Output'].inputs['Volume']); box(lo,hi,v); bpy.context.scene.cycles.volume_step_rate=step; bpy.context.scene.cycles.volume_bounces=0
def hole(what): # h1: he lifts it. h2: it hits. h3: he cannot any more
    fresh(w,h,spp); stuff(); c=raw_(); G=np.random.default_rng(11); rs=mat('rust',(.16,.07,.035),.8); box((-5,-3,-.1),(5,6,0),mat('flr',(.10,.09,.08),.9)); box((-5,4.4,-.1),(5,4.6,4),c)
    slab(c,(-.75,2.7,1.70),(3.6,2.6,.24),(5,-5,3)); slab(c,(2.15,2.7,.95),(2.6,2.4,.22),(4,-58,6)); slab(c,(-2.25,2.9,.75),(2.4,2.2,.22),(-6,52,-4)); slab(c,(-.2,4.0,.7),(3.4,.24,1.9),(-16,4,2)); slab(c,(1.55,2.9,1.62),(1.9,1.5,.2),(6,16,10)); [lump(G,c,(1.12+x_,2.06+y_,1.36+z_),r_) for x_,z_,y_,r_ in ((-.30,.10,.06,.13),(.36,.02,.04,.15),(.02,.17,.08,.16),(.10,-.17,.10,.13),(-.17,-.13,.12,.09),(.30,-.20,.06,.11),(-.12,.20,.02,.10))]
    for i in range(130): x,y=G.uniform(-2.2,2.4),G.uniform(1.3,4.1); r_=G.uniform(.03,.10)*(2.2 if i%9==0 else 1); (abs(x+.2)<.62 and 1.5<y<2.5) or lump(G,c,(x,y,r_*.35+.25*max(0,abs(x)-1.1)*G.uniform(0,1)),r_)
    for k in range(9): x=-1.9+.42*k; wire([(x,2.0+.1*math.sin(k*2),1.78-.10*x*.3),(x+.05,1.92,1.45-.05*(k%3)),(x+.16*math.sin(k*3),1.80,1.22-.10*(k%2))],.007,rs)
    X,Y_=.50,1.98; pm=mat('pipe',(.20,.075,.045),.55,metal=.35); pm.times(pm.ramp(pm.noise(9,7,.68),.3,.75,.45,1.35)); pm.rough(pm.ramp(pm.noise(12,6,.6),.35,.7,.35,.8)); pm.bump(pm.noise(60,6,.7),.35,.003); rod((X,Y_,-.02),(X+.02,Y_,1.9),.046,pm,28); [rod((X,Y_,z),(X,Y_,z+.035),.082,pm,28) for z in (.36,.40)]; [ball((X+.066*math.cos(a),Y_+.066*math.sin(a),.445),.011,pm,(1,1,.8),10) for a in np.arange(0,6.2,1.05)]; rod((X,Y_,.205),(X+1.2,Y_+.5,.24),.036,pm,20)
    m=him(); T3=what=='h3'; dirty={'outfit_male_worksuit01':(.62,.60,.58),'shoes_shoes02':.4,'body':(.80,.76,.72)}
    def p(m,R,h):
        h=np.array([-.10,.40,0]); m.reach(R,h,'Left',(.27,m.X0[AT['LeftFoot']][1],-.15),(2.,.6,-.2),leg=True); m.reach(R,h,'Right',(-.40,m.X0[AT['RightFoot']][1]+.03,.14),(1.5,-.4,.2),leg=True); m.turn(R,'RightFoot',about([0,0,1],-1.1)); bend(m,R,.62 if T3 else .30); m.turn(R,'Neck',about([0,0,1],-.25 if T3 else .06)); m.turn(R,'Head',about([0,0,1],-.40 if T3 else .10)); m.turn(R,'Head',about([0,1,0],.0 if T3 else -.18))
        m.reach(R,h,'Left',(.82,.66 if T3 else .74,-.02),(.3,.35,-.5)); m.reach(R,h,'Right',(.30,.20,.24) if T3 else (.40,.90,.20) if what=='h1' else (.62,.70,.13),(.0,.5,.7)); fist(m,R,h,'Right'); fist(m,R,h,'Left',.7); return h
    stand(m,p,(-.28,2.05),0.,dirty); helm(0.,.30 if T3 else -.05); r=np.array(stand.hand('Right')); f=np.array(stand.hand('Right','ForeArm')); r=r+u(r-f)*.075
    a,b=(np.array([-.62,-.05,.78]),np.array([.78,0,.62])) if what=='h1' else (np.array([.10,-.02,.99]),np.array([.99,0,-.10])) if what=='h2' else (np.array([.93,-.25,-.12]),np.array([.10,.30,-.95])); hd=mat('haft',(.36,.22,.10),.6); hs=mat('hmh',(.16,.16,.17),.35,metal=.9); a,b=u(a),u(b); e=r+a*.225; rod(tuple(r-a*.075),tuple(e),.0135,hd); rod(tuple(e-b*.055),tuple(e+b*.060),.021,hs); rod(tuple(e+b*.052),tuple(e+b*.066),.024,hs)
    q=np.array([1.12,2.04,1.36]); V=[q+np.array(v) for v in ((-.20,0,.02),(-.05,.0,-.035),(.12,0,-.01),(.24,0,.05),(.10,0,.055),(-.06,0,.03))]; g=mesh('crack',V,[(0,1,2,3,4,5)],Mat('sky_','#ffffff').glow(16,'#fff0da'),smooth=False); g.visible_shadow=False; GROUP.setdefault('ray',[]).append((g,0)); lamp('SPOT',tuple(q-[.03,.02,.06]),620,(1.,.90,.74),.012,to=(.28,1.90,.62),spot=math.radians(30),blend=.35,group='ray'); lamp('AREA',(-1.6,.1,1.5),3.4,(.42,.55,1.),to=(0,2,.7),shape=(.8,.8)); air((-3,1.0,.01),(3,4.3,2.2),.05,.22,2.); eye((.20,-.12,.80),(.16,2,.80),31.)
# ---------- what he sees from down there: the ones with the lamps, and that they go. u1: they stand and listen. u2, u3, u4: fewer. u5: nobody
def above(what):
    fresh(w,h,spp); stuff(); sky((.012,.020,.045),1.); c=raw_(); G=np.random.default_rng(7); g=mud(); box((-30,1.72,.0),(30,60,.60),g); k=int(what[1])
    slab(c,(-.1,1.75,1.62),(4.2,1.3,.26),(9,-3,2)); slab(c,(2.05,1.7,.85),(1.6,1.0,.24),(2,-66,4)); slab(c,(-2.05,1.7,.8),(1.7,1.0,.24),(3,60,-4)); box((-4,1.55,-2),(4,1.72,.58),c); box((-4,-3,-2.1),(4,1.6,-1.4),c); [slab(c,(s*2.6,.6,.2),(.3,3.,4.),(0,s*7,0)) for s in (-1,1)]
    for i in range(70): x=G.uniform(-1.9,1.9); r_=G.uniform(.03,.09)*(1.7 if abs(x)>1.05 else 1); lump(G,c,(x,G.uniform(1.62,1.95),.60+r_*.35+.35*max(0,abs(x)-1.0)),r_)
    for q in range(7): x=-1.5+.5*q; wire([(x,1.55,1.52),(x+.04,1.45,1.34-.05*(q%3)),(x+.12*math.sin(q*3),1.42,1.16-.08*(q%2))],.006,mat('rust',(.16,.07,.035),.8))
    # the site at night: what is left of the house, and two big lamps
    [box((x-.3,y-.3,0),(x+.3,y+.3,z),c) for x,y,z in ((-7,19,7.),(-3.6,20,4.2),(1.5,21,6.),(5.8,19,3.4),(9.,21,7.5))]; o=slab(c,(-3.,20.,5.2),(9.,4.,.3),(6,14,3)); o=slab(c,(5.5,21.,4.4),(8.,4.,.3),(-4,-19,-3)); [lump(G,c,(G.uniform(-9,11),G.uniform(15,21),.6+G.uniform(0,.8)),G.uniform(.3,1.1)) for i in range(60)]
    for x,y in ((-3.3,13.5),(4.6,15.)):
        rod((x,y,.6),(x,y,4.9),.05,mat('steel_')); [rod((x,y,1.6),(x+.8*math.cos(a),y+.8*math.sin(a),.6),.025,mat('steel_'),8) for a in (.4,2.5,4.6)]; box((x-.45,y-.12,4.8),(x+.45,y+.05,5.3),mat('dkc',(.02,.02,.02),.5)); box((x-.40,y-.135,4.84),(x+.40,y-.125,5.26),Mat('fl_','#ffffff').glow(38,'#e9f1ff')); lamp('SPOT',(x,y-.3,5.05),1900,(.86,.93,1.),.12,to=(x*.2,2.5,.6),spot=math.radians(62),blend=.6)
    suit={'outfit_male_worksuit01':(1.9,.62,.16),'shoes_shoes02':.35}; W=lambda kk: (lambda m,R,h: walks(m,R,h,kk)); 
    def looks(up=0): 
        def f(m,R,h): feet(m,R,h,(.05,0,-.14),(-.05,0,.15)); bend(m,R,.10); y=m.X0[AT['LeftArm']][1]; m.reach(R,h,'Left',(.10,h[1]-.02,-.27),(-.6,1.2,-.5)); m.reach(R,h,'Right',(.10,y+.52,.20) if up else (.36,h[1]+.12,.22),(-.3,1.1,.6)); return h
        return f
    P={1:((-1.05,5.2,math.radians(-25),looks()),(.10,6.4,math.radians(-120),looks(1)),(1.25,5.6,math.radians(200),looks()),(-.35,8.6,math.radians(60),W(.8))),2:((-.85,6.4,math.radians(66),W(1)),(.25,7.6,math.radians(84),W(-1)),(1.25,6.8,math.radians(98),W(1)),(-.10,10.4,math.radians(80),W(.9))),3:((.42,9.4,math.radians(86),W(1)),(1.30,8.6,math.radians(94),W(-1))),4:((1.20,11.2,math.radians(90),W(1)),),5:()}[k]
    for x,y,a,f in P:
        m=Man(1.75,ok({MALE:1,YM+'averagemuscle-averageweight':1.}),('outfit_male_worksuit01','hair_short01','shoes_shoes02')); stand(m,f,(x,y,.60),a,suit); helm(a,-.02,'#e8e8e4'); d=np.array([math.cos(a),math.sin(a),0]); q=np.array(stand.hand('','Head'))+d*.17+np.array([0,0,.155]); b=ball(tuple(q),.026,Mat('hl_','#ffffff').glow(160,'#fff2d8')); b.visible_diffuse=False; b.visible_shadow=False; lamp('SPOT',tuple(q+d*.05),160,(1.,.94,.82),.02,to=tuple(q+d*4-np.array([0,0,1.1])),spot=math.radians(34),blend=.5)
        if f not in (): r=np.array(stand.hand('Right')); t=u(d-np.array([0,0,.30])); rod(tuple(r),tuple(r+t*.17),.02,mat('dkc',(.02,.02,.02),.5)); lamp('SPOT',tuple(r+t*.2),210,(1.,.95,.86),.02,to=tuple(r+t*4),spot=math.radians(22),blend=.4)
    m=him() # and he, with one arm out
    def calls(m,R,h): bend(m,R,-.02); m.turn(R,'Neck',about([0,0,1],.10)); m.turn(R,'Head',about([0,0,1],.12)); y=m.X0[AT['LeftArm']][1]; feet(m,R,h,(0,0,-.12),(0,0,.12)); far=k<4; m.reach(R,h,'Right',(.40,y+.42,.16) if far else (.34,y+.10,.20),(.1,y-.2,.7)); m.reach(R,h,'Left',(.30,y+.02,-.24),(-.1,y-.3,-.6)); return h
    stand(m,calls,(-.46,.80,-1.17),N-.16,{'outfit_male_worksuit01':(.62,.60,.58),'body':(.8,.76,.72)}); helm(N-.16,-.16); lamp('AREA',(.6,-.6,1.2),2.6,(.45,.58,1.),to=(-.4,.8,.1),shape=(.6,.6)); air((-14,2.0,.61),(14,24,8),.010,.034,3.); eye((.0,-.62,.42),(.03,4,1.24),35.)
# ---------- and it was finished after all. the same place, the same child
def home(what):
    fresh(w,h,spp); stuff(); dusk((.34,.20,.20),(.12,.13,.26),(.012,.020,.065),.75,.5); crayon(TEX+'draw.png'); G=np.random.default_rng(4); pv=mat('pave',(.24,.235,.23),.55); br=pv.node('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1.; [setattr(br.inputs[n_],'default_value',v) for n_,v in (('Color1',(.27,.26,.25,1)),('Color2',(.19,.185,.18,1)),('Mortar',(.07,.07,.07,1)),('Mortar Size',.012),('Brick Width',.6),('Row Height',.3))]; pv.L(pv.world(),br.inputs['Vector']); pv.color(br.outputs[0]); pv.rough(pv.ramp(pv.noise(.7,5,.6),.42,.62,.12,.6)); box((-60,-6,-.3),(60,90,0),pv)
    X0,X1,Y0=-11.6,8.6,23.4; wl=mat('wallh',(.62,.58,.52),.8); wl.times(wl.ramp(wl.noise(.5,6,.6),.3,.75,.86,1.04)); w2=mat('wallh2',(.34,.25,.20),.8); fr=mat('frm',(.05,.05,.055),.4); gl=mat('glas',(.02,.03,.045),.06); box((X0,Y0,0),(X1,Y0+9,20.2),wl); box((X0-.1,Y0-.12,0),(X1+.1,Y0,3.1),w2); box((X0-.2,Y0-.25,20.0),(X1+.2,Y0+9,20.6),w2); box((-4,Y0+3,20.6),(0,Y0+7,23.),wl)
    for f in range(6):
        z=f*3.3+.95; box((X0,Y0-.10,f*3.3+3.12),(X1,Y0,f*3.3+3.30),wl)
        for i in range(6):
            x=X0+1.75+i*3.35
            if f==0 and 1.0<x<5.2: continue
            t=G.random(); col=((1.,.72,.40),(1.,.80,.52),(1.,.66,.34),(.86,.90,1.))[G.integers(4)] if t<.82 else None; box((x-1.1,Y0-.05,z),(x+1.1,Y0-.005,z+1.65),gl if col is None else Mat('w%d_%d'%(f,i),col,.4).glow(float(G.uniform(1.1,2.6)),col)); [box((a-.03,Y0-.09,z-.03),(a+.03,Y0,z+1.68),fr) for a in (x-1.1,x-.02,x+1.1)]; [box((x-1.13,Y0-.09,b-.03),(x+1.13,Y0,b+.03),fr) for b in (z,z+1.65)]
            if col is not None and G.random()<.7: s_=G.choice((-1,1)); a=x+s_*.72; box((min(a,x+s_*1.08),Y0-.062,z+.03),(max(a,x+s_*1.08),Y0-.052,z+1.62),Mat('cu%d_%d'%(f,i),tuple(.55*v for v in col),.9).glow(.45,col))
            if f: box((x-1.25,Y0-.75,z-.55),(x+1.25,Y0-.10,z-.45),wl); [rod((x-1.2+.2*q,Y0-.72,z-.45),(x-1.2+.2*q,Y0-.72,z+.35),.013,fr,6) for q in range(13)]; rod((x-1.25,Y0-.72,z+.36),(x+1.25,Y0-.72,z+.36),.025,fr,8)
    x=3.15; box((x-1.9,Y0-2.2,3.0),(x+1.9,Y0,3.22),w2); [box((x+s_*1.75-.1,Y0-2.1,0),(x+s_*1.75+.1,Y0-1.9,3.),w2) for s_ in (-1,1)]; box((x-1.4,Y0-.14,0),(x+1.4,Y0-.125,2.7),Mat('door_',(1.,.80,.52),.3).glow(3.4,(1.,.78,.48))); [box((a-.035,Y0-.17,0),(a+.035,Y0-.12,2.7),fr) for a in (x-1.4,x-.7,x,x+.7,x+1.4)]; lamp('AREA',(x,Y0-1.1,2.95),160,(1.,.80,.52),to=(x,Y0-1.1,0),shape=(3.,1.6)); lamp('SPOT',(x,Y0-.6,2.2),900,(1.,.78,.48),.5,to=(.6,3.,.2),spot=math.radians(40),blend=.8)
    lw=mat('lawn',(.035,.075,.022),.95); lw.bump(lw.noise(60,6,.8),.9,.05); [box((a,15.5,0),(b,22.4,.12),lw) for a,b in ((-16,.6),(5.7,16))]; lf=mat('leaf',(.07,.15,.035),.6); lf.times(lf.ramp(lf.noise(5.,4,.6),.3,.75,.55,1.35)); VL=[]
    for x,y,s_ in ((-9.5,17.5,1.),(-5.4,18.2,.9),(-1.4,17.4,.95),(7.4,17.8,1.),(11.3,17.,1.1)):
        rod((x,y,0),(x+.05,y,2.3*s_),.055,mat('bark',(.10,.07,.05),.9),10); [rod((x+.75*math.cos(a),y+.75*math.sin(a),0),(x+.05,y,1.3),.022,mat('plank',(.24,.16,.08),.8),6) for a in (.5,2.6,4.7)]
        bl_=[(G.uniform(-.55,.55),G.uniform(-.5,.5),G.uniform(-.5,.75),G.uniform(.34,.62)) for _ in range(9)]
        for i in range(1300): b0=bl_[i%9]; a=G.normal(0,1,3); a=a/np.linalg.norm(a)*G.uniform(.1,1.15)**.5*b0[3]; c_=np.array([x,y,2.3*s_+.85])+(a+np.array(b0[:3]))*s_; q_=u(G.normal(0,1,3)); b_=u(np.cross(q_,[.3,.5,.8])); r_=G.uniform(.05,.10); VL+=[c_+q_*r_,c_+b_*r_*.55,c_-q_*r_,c_-b_*r_*.55]
    mesh('lf',VL,[(i*4,i*4+1,i*4+2,i*4+3) for i in range(len(VL)//4)],lf,smooth=False)
    for x,y in ((-6.8,11.5),(8.2,12.5)): rod((x,y,0),(x,y,3.9),.045,fr); b=ball((x,y,4.02),.16,Mat('gl_','#fff0d0').glow(26,'#ffd9a0')); b.visible_shadow=False; lamp('POINT',(x,y,4.02),190,(1.,.80,.52),.15)
    dk=mat('far',(.035,.035,.05),.9)
    for i,(x,w_,z) in enumerate(((-34,9,14.),(-23,8,20.),(-15.5,3.5,11.),(12.,6,13.),(20,9,22.),(32,10,16.))): box((x,44+i%2*6,0),(x+w_,54,z),dk); [box((x+.8+1.6*q,43.9+i%2*6,1.2+3.*f),(x+1.7+1.6*q,43.96+i%2*6,2.4+3.*f),Mat('fw%d%d%d'%(i,q,f),(1,.8,.5)).glow(float(G.uniform(.5,1.3)),((1.,.74,.42),(1.,.84,.62),(.8,.88,1.))[G.integers(3)])) for q in range(int((w_-1)/1.6)) for f in range(int(z/3.)-1) if G.random()<.42]
    box((-60,38,0),(60,38.4,1.3),mat('hedge',(.02,.04,.018),.95)); k=son(); a=N+.02
    def alone(m,R,h): feet(m,R,h,(-.02,0,-.07),(.03,0,.075)); y=m.X0[AT['LeftArm']][1]; two=what=='e2'; m.turn(R,'Neck',about([0,0,1],-.16 if two else .14)); m.turn(R,'Head',about([0,0,1],-.24 if two else .22)); m.reach(R,h,'Left',(.0,h[1]-.04,-.20),(-.5,.8,-.4)); m.reach(R,h,'Right',(.03,h[1]+.02,.225),(-.5,.8,.5)); fist(m,R,h,'Right',.8); return h
    stand(k,alone,(.135,3.47),a,{'shoes_shoes06':.6,'hair_short02':(1.8,1.6,1.5)}); r=np.array(stand.hand('Right')); f=np.array(stand.hand('Right','ForeArm')); r=r+u(r-f)*.055; P=Mat('draw',(.8,.8,.8),.8); P.color(P.picture(TEX+'draw.png')); nu,nv=22,16; V=[]; U_=[]; t=math.radians(-14)
    for j in range(nv):
        for i in range(nu): u_,v_=i/(nu-1),j/(nv-1); lx,lz=(u_-.16)*.235,(v_-.97)*.171; V.append(r+np.array([lx*math.cos(t)-lz*math.sin(t)+.004,-.022-.016*math.sin(u_*3.)*(1-v_)-.02*(1-v_)**2,lx*math.sin(t)+lz*math.cos(t)])); U_.append((u_,v_))
    mesh('draw',V,[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)],P,uv=U_)
    lamp('AREA',(-2.4,.6,2.6),16,(.55,.68,1.),to=(.1,3.4,.8),shape=(1.2,1.2)); lamp('AREA',(2.2,1.9,1.6),5,(1.,.80,.56),to=(.2,3.4,.7),shape=(.8,.8))
    if what=='e1': eye((.0,-.05,1.02),(0,20,4.3),38.6)
    else: c=eye((.52,2.02,.98),(.24,3.5,.717),36.); c.data.dof.use_dof=True; c.data.dof.focus_distance=1.46; c.data.dof.aperture_fstop=2.6
F_={'c1':site,'c3':site,'c2':lunch,'d1':cellar,'d2':cellar,**{k:hole for k in ('h1','h2','h3')},**{k:above for k in ('u1','u2','u3','u4','u5')},'e1':home,'e2':home}
if __name__=='__main__':
    for k in W_: n,g=(k.split(':')+['base'])[:2]; F_[n](n); [shot(f'{n}_{x}',[x]) for x in g.split(',')]
