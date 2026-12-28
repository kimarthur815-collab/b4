# the builder's story: the site at dusk, the cellar, the hole, and the house when it was done. crawl_.py picture:lamps …
from park import *; from folks import *; from long_ import walks
OLD=(.46,.44,.42); WORK={'outfit_male_worksuit01':(.95,.95,.98),'shoes_shoes02':.5}
def him(): return Man(1.71,ok({MALE:1,YM+'averagemuscle-averageweight':1.}),('outfit_male_worksuit01','hair_short03','shoes_shoes02'))
CHILD='macrodetails/asian-male-child'
def son(tall=1.12): return Man(tall,ok({CHILD:1}),('outfit_male_casualsuit06','hair_short04','shoes_shoes06'))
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
        stand(k,s_,(q[0]+.215,3.47),a+.05,{'outfit_male_casualsuit06':(.95,.42,.34),'shoes_shoes06':.6}); lamp('AREA',(3.0,.9,2.4),26,(1.,.60,.32),to=(0,3.5,.9),shape=(1.2,1.2)); eye((.0,-.05,1.02),(0,20,4.3),38.6)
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
    im=Image.new('L',(W__,H_),0); d=ImageDraw.Draw(im); f=[ImageFont.truetype(HAN,z) for z in (128,120,136,126,132)]; [d.text((250+i*122+(40 if i>1 else 0),60+y),t,font=f[i],fill=255,stroke_width=5,stroke_fill=255) for i,(t,y) in enumerate(zip('아빠최고!',(10,-4,8,0,6)))]; m=cv2.warpAffine(np.asarray(im),cv2.getRotationMatrix2D((560,110),2.5,1),(W__,H_)); m=cv2.erode(m,np.ones((3,3),np.uint8)); k=(cv2.GaussianBlur(m,(0,0),1.3)/255.)*np.clip(.66+.42*tooth,0,1); a[:]=a*(1-k[...,None]*.9)+np.array((190,92,48),np.float32)*k[...,None]*.9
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
F_={'c1':site,'c3':site,'c2':lunch,'d1':cellar,'d2':cellar}
if __name__=='__main__':
    for k in W_: n,g=(k.split(':')+['base'])[:2]; F_[n](n); [shot(f'{n}_{x}',[x]) for x in g.split(',')]
