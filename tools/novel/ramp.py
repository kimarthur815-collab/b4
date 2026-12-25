# the way down: a ramp that winds to the right, one floor after the other. ramp.py W H SPP out floor(1..3) [z]
# on every floor fewer lamps are on. there is a mirror at the bend, and in it one sees who is walking down there
import sys,math
exec(open('/home/claude/vn/set.py').read().split('# ---------- the ground')[0])
FL=int(sys.argv[5]); ONLYZ=len(sys.argv)>6
RC,RI,RO,SL,HT=7.3,5.1,9.5,.150,2.45   # radius on which one walks, of the inner and the outer wall, the slope, how high
def P(th,r,h=0): return (RC-r*math.cos(th),r*math.sin(th),-SL*RC*th+h)
def strip(rows,m,th0=-.55,th1=2.3,n=110,close=False):
    me=bpy.data.meshes.new('s'); V=[]; Fa=[]; k=len(rows)
    for i in range(n+1):
        th=th0+(th1-th0)*i/n; V+=[P(th,r,h) for r,h in rows]
    for i in range(n):
        for j in range(k-1): a=i*k+j; Fa.append((a,a+1,a+k+1,a+k))
    me.from_pydata(V,[],Fa); me.update(); o=bpy.data.objects.new('s',me); sc.collection.objects.link(o); o.data.materials.append(m); [setattr(p,'use_smooth',True) for p in me.polygons]; return o
def floor_():
    m=bpy.data.materials.new('fl'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n.get('Principled BSDF'); g=n.new('ShaderNodeNewGeometry')
    a=n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=.9; a.inputs['Detail'].default_value=6; l.new(g.outputs['Position'],a.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.40; r.color_ramp.elements[1].position=.62; r.color_ramp.elements[0].color=(.06,.06,.06,1); r.color_ramp.elements[1].color=(.42,.42,.42,1); l.new(a.outputs['Fac'],r.inputs['Fac']); l.new(r.outputs['Color'],b.inputs['Roughness'])
    f=n.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=7; f.inputs['Detail'].default_value=8; l.new(g.outputs['Position'],f.inputs['Vector']); c=n.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].color=(.050,.058,.062,1); c.color_ramp.elements[1].color=(.155,.165,.165,1); l.new(f.outputs['Fac'],c.inputs['Fac']); l.new(c.outputs['Color'],b.inputs['Base Color'])
    w=n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=5; w.inputs['Detail'].default_value=3; l.new(g.outputs['Position'],w.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.16; bp.inputs['Distance'].default_value=.05; l.new(w.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal']); return m
white=mat('wall','#c4c3b8',.72,noise=.16,scale=.8); green=mat('green','#4f7f6e',.5,noise=.20,scale=1.1); yel=mat('yel','#c99a24',.5,noise=.18,scale=4); black=mat('blk','#1c1d1f',.55); grey=mat('grey','#8b8c86',.8,noise=.22,scale=1.0); red=mat('pipe','#8e2320',.42); steel=mat('steel','#5a6066',.4,metal=.7); rubber=mat('rub','#27282a',.7)
strip([(RI,0),(RO,0)],floor_())
strip([(RO,0),(RO,1.12)],green); strip([(RO,1.12),(RO,1.19)],yel); strip([(RO,1.19),(RO,HT)],white); strip([(RI,0),(RI,1.12)],green); strip([(RI,1.12),(RI,1.19)],yel); strip([(RI,1.19),(RI,HT)],white); strip([(RI,HT),(RO,HT)],grey)
strip([(RO-.20,0),(RO-.20,.15),(RO,.15)],mat('curb','#9b9a90',.7,noise=.2)); strip([(RI+.20,0),(RI+.20,.15),(RI,.15)],mat('curb','#9b9a90',.7))
# painted edges: yellow and black, one after the other
for k in range(-6,52):
    a=k*.052; strip([(RO-.204,.02),(RO-.204,.14)],yel if k%2 else black,a,a+.052,2); strip([(RI+.204,.02),(RI+.204,.14)],yel if k%2 else black,a*1.5,a*1.5+.078,2)
# beams under the ceiling, pipes along it
for k in range(9): a=.10+k*.30; strip([(RI,HT),(RI,HT-.24),(RO,HT-.24),(RO,HT)],grey,a,a+.045,2); [strip([(RI,HT-.24),(RI,HT),(RO,HT),(RO,HT-.24)],grey,x,x+.0005,1) for x in(a,a+.045)]
def tube(r,h,rad,m,a0=-.5,a1=2.2):
    k=bpy.data.curves.new('p','CURVE'); k.dimensions='3D'; k.bevel_depth=rad; k.bevel_resolution=4; s=k.splines.new('POLY'); s.points.add(80); [setattr(s.points[i],'co',(*P(a0+(a1-a0)*i/80,r,h),1)) for i in range(81)]; o=bpy.data.objects.new('p',k); sc.collection.objects.link(o); k.materials.append(m); return o
tube(RO-.30,HT-.33,.055,red); tube(RO-.52,HT-.31,.028,steel); tube(RI+.25,HT-.30,.035,steel); tube(RO-.045,.92,.022,steel)
# the lamps. LIT: how bright each of them still is
LIT={1:[1,1,1,1,1,1],2:[1,.9,0,0,0,0],3:[.16,0,0,0,0,0]}[FL]
for k in range(6):
    a=.235+k*.30; c=Vector(P(a,RC+.1,HT-.27)); t=Vector(P(a+.01,RC+.1,HT-.27))-c; rz=math.atan2(t.y,t.x)-math.pi/2; tilt=math.atan2(t.z,math.hypot(t.x,t.y))
    bpy.ops.mesh.primitive_cube_add(size=1,location=c+Vector((0,0,.05)),rotation=(tilt,0,rz)); o=bpy.context.object; o.scale=(.17,1.24,.06); o.data.materials.append(mat('fix','#c9cbc6',.5))
    bpy.ops.mesh.primitive_cylinder_add(radius=.019,depth=1.18,vertices=16,location=c,rotation=(math.pi/2+tilt,0,rz)); o=bpy.context.object; o.data.materials.append(mat(f'tube{k}',emit='#e6f2ee',power=36*LIT[k]) if LIT[k] else mat('off','#6f726f',.3))
# what is written on the wall straight ahead: which floor this is
def onwall(t,a,h,size,m,r=RO-.012): x,y,z=P(a,r,h); return text(t,(x,y,z),size,m,(math.pi/2,math.atan(SL*RC/RO)*0,math.pi/2-a+0),.002)
ink=mat('ink','#23372f',.6); wht=mat('wht','#dfded2',.6)
onwall(f'B{FL}',.250,1.76,.98,ink); onwall('서행',.965,.62,.62,wht)
# an arrow on the floor, half worn off
for (a0,a1,r0,r1) in((.30,.50,RC-.07,RC+.07),): strip([(r0,.004),(r1,.004)],mat('arr','#b9b8ab',.6,noise=.35,scale=9),a0,a1,6)
me_=bpy.data.meshes.new('t'); me_.from_pydata([P(.50,RC-.28,.004),P(.50,RC+.28,.004),P(.60,RC,.004)],[],[(0,1,2)]); o=bpy.data.objects.new('t',me_); sc.collection.objects.link(o); me_.materials.append(mat('arr','#b9b8ab',.6))
# a drain across the way, a hose box
for k in range(18): r=RI+.3+k*.235; strip([(r,.006),(r+.13,.006)],black,.150,.176,1)
x,y,z=P(1.16,RO-.06,1.0); box((x,y,z),(.55,.16,.8),mat('hose','#a23a30',.45),rot=-1.16+math.pi/2*0)
# the mirror at the bend, orange rim, on a bracket
MA=.480; x,y,z=P(MA,RO-.40,1.70); d=Vector((-.0,-1,-.10)).normalized(); d=(Vector((0.05,-.9,1.62))-Vector((x,y,z))).normalized(); d=(d+Vector((.36,.30,-.02))).normalized()
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1.0,location=(0,0,0)); s=bpy.context.object; import bmesh; bm=bmesh.new(); bm.from_mesh(s.data); [bm.verts.remove(v) for v in [v for v in bm.verts if v.co.z<.915]]; bm.to_mesh(s.data); bm.free(); [setattr(p,'use_smooth',True) for p in s.data.polygons]; s.data.materials.append(mat('mirror','#e9edf0',.03,metal=1)); q=d.to_track_quat('Z','Y'); s.rotation_mode='QUATERNION'; s.rotation_quaternion=q; s.location=Vector((x,y,z))-d*.915
bpy.ops.mesh.primitive_torus_add(major_radius=.405,minor_radius=.030,major_segments=64,location=Vector((x,y,z)),rotation=(0,0,0)); t=bpy.context.object; t.rotation_mode='QUATERNION'; t.rotation_quaternion=q; t.data.materials.append(mat('rim','#d8641c',.4))
bpy.ops.mesh.primitive_cylinder_add(radius=.40,depth=.03,location=Vector((x,y,z))-d*.03); t=bpy.context.object; t.rotation_mode='QUATERNION'; t.rotation_quaternion=q; t.data.materials.append(mat('rimb','#8a4415',.5)); w=Vector(P(MA-.02,RO,1.72)); cyl(Vector((x,y,z))-d*.03,w,.022,steel)
# me, as the mirror sees me. nobody else
me1=mat('me','#20242b',.8)
def blob(c,s): bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=1,location=c); o=bpy.context.object; o.scale=s; [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.materials.append(me1); o.visible_camera=False; o.visible_shadow=False; o.visible_diffuse=False; return o
bz=.02; [blob((0,-.55,h+bz),s) for h,s in((1.60,(.095,.115,.125)),(1.18,(.235,.13,.30)),(.86,(.18,.13,.22)),(1.42,(.20,.09,.09)))]; [blob((sx*.095,-.55,.42+bz),(.078,.09,.44)) for sx in(-1,1)]; [blob((sx*.27,-.55,1.08+bz),(.052,.065,.33)) for sx in(-1,1)]
# the evening behind me, on the first floor only; far down something green
def area(c,to,size,power,col):
    L=bpy.data.lights.new('a','AREA'); L.energy=power; L.color=col; L.size=size; o=bpy.data.objects.new('a',L); sc.collection.objects.link(o); o.location=c; o.rotation_euler=(Vector(to)-Vector(c)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=False; return o
if FL==1: area((.3,-4.6,2.3),(.2,4,0),2.6,95,(.62,.72,1.0))
if FL==3: area(P(1.62,RC,2.0),P(.9,RO,.8),.35,16,(.25,1.0,.58))
if FL==2: area(P(1.9,RC,2.0),P(1.2,RO,.8),.3,3.5,(.25,1.0,.58))
wo=bpy.data.worlds.new('w'); sc.world=wo; wo.use_nodes=True; wo.node_tree.nodes['Background'].inputs[0].default_value=(.010,.013,.020,1); wo.node_tree.nodes['Background'].inputs[1].default_value={1:.6,2:.35,3:.28}[FL]
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; co.location=(-.10,-1.45,1.62+SL*1.45*.9); c.lens=22; co.rotation_euler=(Vector((.62,6,.62))-co.location).to_track_quat('-Z','Y').to_euler(); c.clip_end=100
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SPP; cy.use_denoising=True; cy.max_bounces=7; cy.diffuse_bounces=5; cy.sample_clamp_indirect=3; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; cy.device='CPU'
if not ONLYZ: sc.render.filepath=OUT+'_rgb.exr'; bpy.ops.render.render(write_still=True)
else:
    exec(open('/home/claude/vn/set.py').read().split('# how far away everything is')[1].split('\n',1)[1].split('if len(sys.argv)>5')[0]); sc.view_layers[0].material_override=o; wo.node_tree.nodes['Background'].inputs[1].default_value=0; cy.samples=8; cy.use_denoising=False; cy.max_bounces=0; sc.render.filepath=OUT+'_z.exr'; bpy.ops.render.render(write_still=True)
