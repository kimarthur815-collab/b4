# a rainy evening before the arena: the way down to the car park, a street behind it. blender builds it, paint.py turns it into a painting
import bpy, math, random, sys, numpy as np
from mathutils import Vector
W,H,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); OUT=sys.argv[4]; R=random.Random(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(h): h=h.lstrip('#'); return [((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in(0,2,4)]
M={}
def mat(name,col='#888888',rough=.7,emit=None,power=0,metal=0,noise=0,scale=3,spec=.4):
    if name in M: return M[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n.get('Principled BSDF') or n.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(*lin(col),1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*lin(emit),1); b.inputs['Emission Strength'].default_value=power
    if noise:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=8; c=n.new('ShaderNodeTexCoord'); l.new(c.outputs['Object'],t.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); a=lin(col); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.72; r.color_ramp.elements[0].color=(*[v*(1-noise) for v in a],1); r.color_ramp.elements[1].color=(*[min(1,v*(1+noise)) for v in a],1); l.new(t.outputs['Fac'],r.inputs['Fac']); l.new(r.outputs['Color'],b.inputs['Base Color'])
    M[name]=m; return m
def box(c,s,m,rot=0,bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=(0,0,rot)); o=bpy.context.object; o.scale=s; o.data.materials.append(m)
    if bev: bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=2
    return o
def cyl(a,b,r,m,n=14):
    a,b=Vector(a),Vector(b); d=b-a; bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d.length,location=(a+b)/2); o=bpy.context.object; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.data.materials.append(m); return o
F=bpy.data.fonts.load('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
def text(t,c,size,m,rot=(math.pi/2,0,0),ext=.004):
    k=bpy.data.curves.new(t,'FONT'); k.body=t; k.font=F; k.size=size; k.align_x='CENTER'; k.align_y='CENTER'; k.extrude=ext; o=bpy.data.objects.new(t,k); sc.collection.objects.link(o); o.location=c; o.rotation_euler=rot; k.materials.append(m); return o
# ---------- the ground: asphalt with water standing in every dip
def wet():
    m=bpy.data.materials.new('road'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n.get('Principled BSDF') or n.new('ShaderNodeBsdfPrincipled'); c=n.new('ShaderNodeTexCoord')
    big=n.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value=.42; big.inputs['Detail'].default_value=5; l.new(c.outputs['Object'],big.inputs['Vector']); mp=n.new('ShaderNodeMapping'); 
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.44; r.color_ramp.elements[1].position=.60; r.color_ramp.elements[0].color=(.035,.035,.035,1); r.color_ramp.elements[1].color=(.30,.30,.30,1); l.new(big.outputs['Fac'],r.inputs['Fac']); l.new(r.outputs['Color'],b.inputs['Roughness'])
    f=n.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=55; f.inputs['Detail'].default_value=6; l.new(c.outputs['Object'],f.inputs['Vector']); cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.010,.012,.015,1); cr.color_ramp.elements[1].color=(.050,.054,.060,1); l.new(f.outputs['Fac'],cr.inputs['Fac']); l.new(cr.outputs['Color'],b.inputs['Base Color'])
    rp=n.new('ShaderNodeTexNoise'); rp.inputs['Scale'].default_value=7; rp.inputs['Detail'].default_value=3; l.new(c.outputs['Object'],rp.inputs['Vector']); mu=n.new('ShaderNodeMath'); mu.operation='ADD'; a=n.new('ShaderNodeMath'); a.operation='MULTIPLY'; a.inputs[1].default_value=.35; l.new(f.outputs['Fac'],a.inputs[0]); l.new(a.outputs[0],mu.inputs[0]); l.new(rp.outputs['Fac'],mu.inputs[1]); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.05; l.new(mu.outputs[0],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal']); return m
road=wet()
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,30,0)); g=bpy.context.object; g.scale=(90,90,1); bpy.ops.object.transform_apply(scale=True); g.data.materials.append(road)
white=mat('paint','#c9c9c2',.45,noise=.25,scale=9); yellow=mat('yellow','#d79a1c',.45,noise=.2,scale=7); black=mat('black','#17181a',.5); conc=mat('conc','#787a78',.75,noise=.35,scale=1.4); dark=mat('dark','#23262b',.6,noise=.3,scale=2); tile=mat('tile','#5d5a57',.35,noise=.25,scale=5); brick=mat('brick','#5e3f36',.8,noise=.35,scale=6); steel=mat('steel','#4b5157',.35,metal=.7)
def goods(name,col,power,sc_):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n.get('Principled BSDF') or n.new('ShaderNodeBsdfPrincipled'); c=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,1.7); l.new(c.outputs['Object'],mp.inputs[0]); g=n.new('ShaderNodeNewGeometry'); v=n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=sc_; l.new(g.outputs['Position'],mp.inputs[0]); l.new(mp.outputs[0],v.inputs['Vector']); h=n.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=.55; h.inputs['Value'].default_value=1.0; l.new(v.outputs['Color'],h.inputs['Color']); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.72; mx.inputs[6].default_value=(*lin(col),1); l.new(h.outputs[0],mx.inputs[7]); sp=n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'],sp.inputs[0]); r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.2; r.inputs[2].default_value=2.4; r.inputs[3].default_value=.35*power; r.inputs[4].default_value=power; l.new(sp.outputs['Z'],r.inputs[0]); l.new(mx.outputs[2],b.inputs['Emission Color']); l.new(r.outputs[0],b.inputs['Emission Strength']); M[name]=m; return m
warmg=goods('warmg','#ffc987',2.7,2.6); coolg=goods('coolg','#d6e9ff',2.4,3.2)
warm=mat('warm',emit='#ffce8f',power=7); warm2=mat('warm2',emit='#ffb468',power=4.2); cool=mat('cool',emit='#cfe6ff',power=6); red=mat('red',emit='#ff3b2a',power=9); blue=mat('blue',emit='#2f7dff',power=3.0); teal=mat('teal',emit='#53d6c4',power=3); pink=mat('pink',emit='#ff6f91',power=3); paper=mat('paper',emit='#fff2dc',power=3.2); ink=mat('ink','#16181d',.6)
# road marks
for y in range(9,60,5): box((3.1,y,.004),(.13,2.4,.004),white)
box((-.6,31,.004),(.10,46,.004),white); box((7.2,30,.05),(.25,60,.14),conc); box((8.7,30,.06),(2.8,60,.12),tile)
for k in range(7): box((1.2+k*.72,15.5,.004),(.42,2.6,.004),white)
# ---------- left: the arena and the way down to its car park
box((-6.9,15.0,4.95),(6.0,9.0,4.5),conc); box((-6.9,17.4,1.35),(6.0,4.2,2.7),conc); box((-9.75,12.6,1.35),(.3,4.4,2.7),conc); box((-4.05,12.6,1.35),(.3,4.4,2.7),conc); box((-3.86,15.0,6.1),(.10,9.0,1.5),dark)
# the mouth of the ramp faces us
box((-6.9,10.42,4.9),(6.0,.22,4.6),conc); box((-9.55,10.42,1.35),(.7,.24,2.7),conc); box((-4.18,10.42,1.35),(.56,.24,2.7),conc); box((-6.9,12.6,.02),(4.7,4.6,.04),black)
void=mat('void','#050607',1); box((-6.9,15.2,1.3),(5.4,.05,2.6),void); [box((-6.9,12.0+k*.8,.012),(4.6,.10,.02),yellow) for k in range(3)]
for k in range(12): box((-9.05+k*.42,10.29,2.70),(.21,.05,.20),yellow if k%2 else black)
for x in(-9.24,-4.48):
    for k in range(6): box((x,10.27,.18+k*.30),(.12,.05,.15),yellow if k%2 else black)
box((-6.9,10.22,3.42),(3.9,.14,.78),mat('board',emit='#1c5fd6',power=1.5),bev=.02); text('P',(-8.28,10.13,3.42),.74,paper); text('지하주차장',(-6.42,10.13,3.44),.50,paper); text('복싱 경기장',(-6.9,10.26,5.15),.78,mat('gold',emit='#ffd9a0',power=1.2))
box((-6.9,10.1,2.42),(4.0,.05,.16),yellow); text('높이 제한 2.3m',(-6.9,10.06,2.42),.14,ink)
box((-3.55,9.7,.55),(.32,.32,1.1),mat('gate','#c4502b',.5)); cyl((-3.6,9.7,1.0),(-7.4,9.7,1.06),.045,white); 
box((-6.9,12.6,2.62),(1.3,.12,.07),mat('tube',emit='#dff0ff',power=22)); box((-9.57,13.4,1.5),(.04,1.0,.5),mat('exit',emit='#35d07a',power=2.4))
# posters behind glass, a pipe, a box on the wall
for k,(x,c1,c2) in enumerate(((-3.80,'#a7382d','#e6d6b8'),)):
    for j,y in enumerate((11.6,13.2,14.8,16.4)): box((x,y,2.2),(.05,1.15,1.6),mat(f'po{j}',emit=('#c84436','#2f5a78','#c98c2b','#6b3a5e')[j],power=.45)); box((x+.03,y,2.55),(.03,.8,.35),mat('po_',emit='#f0e2c6',power=.6)); box((x+.02,y,1.36),(.06,1.25,.07),steel); box((x+.02,y,3.04),(.06,1.25,.07),steel)
cyl((-3.74,10.9,0),(-3.74,10.9,7.2),.055,steel); box((-3.5,14,3.45),(.8,9.0,.07),dark)
# ---------- right: shops, their light on the water
def shop(x,y,w,h,sign,col,lit,fl=3):
    box((x+2.6,y,h/2),(5.2,w,h),brick if fl%2 else tile); box((x-.03,y,1.35),(.06,w*.86,2.1),lit); 
    for k in range(int(w//1.1)+1): box((x-.07,y-w*.43+k*w*.86/(int(w//1.1)),1.35),(.05,.06,2.1),dark)
    box((x-.06,y,.30),(.05,w*.86,.10),dark); box((x-.35,y,2.72),(.75,w*.92,.07),dark); box((x-.16,y,3.12),(.20,w*.80,.62),mat('sg'+col,emit=col,power=1.9)); text(sign,(x-.275,y,3.13),.50,paper,(math.pi/2,0,-math.pi/2)); text(sign,(x-.275,y,3.13),.50,ink,(math.pi/2,0,-math.pi/2),.001) if col=='#e9e2cf' else None
    for f in range(1,int(h//2.9)):
        for k in range(int(w//1.5)): q=R.random(); box((x-.02,y-w/2+.95+k*1.5,3.2+f*2.4+.5),(.05,.86,1.05),warm2 if q<.28 else cool if q<.36 else mat('glass','#1b2733',.08,metal=.2))
shop(10.1,12.0,5.4,8.5,'김밥 분식','#c8362b',warmg); shop(10.1,17.8,5.6,11,'세탁','#2c6cc4',coolg,2); shop(10.1,23.6,5.4,7.5,'약국','#1f9a62',coolg); shop(10.1,29.6,6.0,13,'노래방','#b33a86',warmg,2); shop(10.1,36,6,9.5,'부동산','#c98a24',warmg); shop(10.1,43,7,14,'치킨','#d0452c',warmg,2)
# a vending machine, its own small light
box((8.0,8.6,.95),(.75,.95,1.86),mat('vend','#b8231f',.35),rot=.0,bev=.03); box((7.61,8.6,1.20),(.03,.78,.92),mat('vlit',emit='#eaf6ff',power=5)); [box((7.585,8.3+k*.15,1.0+j*.29),(.03,.075,.17),mat(f'can{(k+j)%4}',('#d8432f','#2f7ad8','#e8b430','#3aa564')[(k+j)%4],.3)) for k in range(5) for j in range(3)]
# ---------- the end of the street
for k in range(9): x=-14+k*5.2+R.uniform(-1,1); h=R.uniform(9,26); y=R.uniform(58,72); box((x,y,h/2),(4.4,5,h),mat(f'far{k%3}',('#3b4250','#343a48','#414654')[k%3],.9)); [box((x-1.6+c*.8,y-2.53,1.8+f*1.5),(.42,.05,.7),warm2 if R.random()<.55 else cool) for f in range(int(h/1.5)-1) for c in range(5) if R.random()<.42]
for k in range(4): y=26+k*9; h=R.uniform(7,13); box((-7.2,y,h/2),(6.4,8,h),brick if k%2 else tile); [box((-3.97,y-3+c*1.5,3.2+f*2.4),(.05,.86,1.05),warm2 if R.random()<.4 else mat('glass','#1b2733',.08,metal=.2)) for f in range(int((h-2)/2.4)) for c in range(5)]; box((-3.9,y,1.4),(.06,5.2,1.9),warm2 if k%2 else mat('shutter','#3c4046',.5,metal=.4))
# lamps, poles and all the wires
def pole(x,y,h=8.2,lamp=None):
    cyl((x,y,0),(x,y,h),.13,conc); cyl((x-.9,y,h-.7),(x+.9,y,h-.7),.05,steel); cyl((x-.7,y,h-1.3),(x+.7,y,h-1.3),.045,steel); cyl((x+.24,y-.1,h-2.4),(x+.24,y-.1,h-1.6),.20,steel)
    if lamp: cyl((x,y,h-2.6),(x+lamp,y-.2,h-2.3),.04,steel); box((x+lamp*1.1,y-.2,h-2.36),(.55,.24,.09),steel); box((x+lamp*1.1,y-.2,h-2.42),(.46,.18,.03),mat('bulb',emit='#ffd39a',power=60)); L=bpy.data.lights.new('l','SPOT'); L.energy=2300; L.color=(1,.72,.42); L.spot_size=2.5; L.spot_blend=.9; L.shadow_soft_size=.25; o=bpy.data.objects.new('l',L); sc.collection.objects.link(o); o.location=(x+lamp*1.1,y-.2,h-2.5)
P=[(7.5,10.4),(7.5,21),(7.5,33),(7.5,47)]
for i,(x,y) in enumerate(P): pole(x,y,8.4,-1.5)
def wire(a,b,sag):
    pts=[tuple(np.array(a)*(1-t)+np.array(b)*t-np.array([0,0,4*sag*t*(1-t)])) for t in np.linspace(0,1,13)]; k=bpy.data.curves.new('w','CURVE'); k.dimensions='3D'; k.bevel_depth=.014; s=k.splines.new('POLY'); s.points.add(12); [setattr(s.points[i],'co',(*map(float,p),1)) for i,p in enumerate(pts)]; o=bpy.data.objects.new('w',k); sc.collection.objects.link(o); k.materials.append(black)
Q=[(7.5,-6)]+P
for (x0,y0),(x1,y1) in zip(Q,Q[1:]):
    for dx,z,s in((-.85,7.75,.45),(-.3,7.75,.5),(.4,7.75,.42),(.85,7.75,.55),(-.6,7.15,.6),(.6,7.15,.5),(0,6.4,.75)): wire((x0+dx,y0,z),(x1+dx,y1,z),s)
for y0,y1,z in((10.4,14,6.4),(21,19,6.9),(21,27,6.0),(33,30,6.5)): wire((7.5,y0,7.1),(-3.9,y1,z),.7)
# a traffic light far off
cyl((-1.2,40,0),(-1.2,40,5.6),.09,steel); cyl((-1.2,40,5.4),(2.6,40,5.5),.06,steel); box((2.2,39.9,5.3),(1.1,.2,.38),black); box((1.85,39.78,5.3),(.26,.04,.26),red)
# parked at the kerb, only shapes and two lamps
def car(x,y,c): box((x,y,.62),(1.74,4.2,.62),mat('car'+c,c,.12,metal=.4),bev=.16); box((x,y+.1,1.16),(1.5,2.3,.56),mat('carg','#0f1318',.05),bev=.18); [box((x+s*.62,y-2.1,.72),(.30,.06,.13),red) for s in(-1,1)]
car(6.05,19.5,'#6d7680'); car(6.05,26.5,'#2b3440'); car(6.0,34,'#8a8d90')
# ---------- the sky after sunset, all cloud
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; bg=n.get('Background') or n.new('ShaderNodeBackground'); tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sp.inputs[0]); rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=.0; e[0].color=(.23,.19,.24,1); e[1].position=.75; e[1].color=(.022,.036,.075,1); x=rp.color_ramp.elements.new(.10); x.color=(.17,.17,.25,1); x=rp.color_ramp.elements.new(.30); x.color=(.065,.088,.155,1)
ns=n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=2.6; ns.inputs['Detail'].default_value=7; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.2); l.new(tc.outputs['Generated'],mp.inputs[0]); l.new(mp.outputs[0],ns.inputs['Vector']); ma=n.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=.34; ma.inputs[2].default_value=-.17; l.new(ns.outputs['Fac'],ma.inputs[0]); ad=n.new('ShaderNodeMath'); ad.operation='ADD'; l.new(sp.outputs['Z'],ad.inputs[0]); l.new(ma.outputs[0],ad.inputs[1]); l.new(ad.outputs[0],rp.inputs['Fac']); l.new(rp.outputs['Color'],bg.inputs['Color']); bg.inputs['Strength'].default_value=1.25; l.new(bg.outputs[0],(n.get('World Output') or n.new('ShaderNodeOutputWorld')).inputs['Surface'])
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; co.location=(1.9,-2.6,1.62); c.lens=26; tgt=Vector((-.55,14,2.62)); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); c.clip_end=300
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SPP; cy.use_denoising=True; cy.max_bounces=5; cy.sample_clamp_indirect=4; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.render.filepath=OUT+'_rgb.exr'; cy.device='CPU'
bpy.ops.render.render(write_still=True)
# how far away everything is, and which way it faces: for the mist, the lens and the drawn lines
o=bpy.data.materials.new('z'); o.use_nodes=True; n=o.node_tree.nodes; l=o.node_tree.links; n.clear(); cd=n.new('ShaderNodeCameraData'); ge=n.new('ShaderNodeNewGeometry'); sep=n.new('ShaderNodeSeparateXYZ'); l.new(ge.outputs['Normal'],sep.inputs[0]); cb=n.new('ShaderNodeCombineXYZ'); l.new(cd.outputs['View Z Depth'],cb.inputs[0]); l.new(sep.outputs['X'],cb.inputs[1]); l.new(sep.outputs['Z'],cb.inputs[2]); em=n.new('ShaderNodeEmission'); l.new(cb.outputs[0],em.inputs['Color']); ou=n.new('ShaderNodeOutputMaterial'); l.new(em.outputs[0],ou.inputs['Surface'])

if len(sys.argv)>5: sys.exit()
sc.view_layers[0].material_override=o; bg.inputs['Strength'].default_value=0; cy.samples=8; cy.use_denoising=False; cy.max_bounces=0; cy.sample_clamp_direct=0; sc.render.filepath=OUT+'_z.exr'; bpy.ops.render.render(write_still=True)
