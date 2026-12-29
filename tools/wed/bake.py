# from the fine figure onto the light one. one sheet at a time: python3 bake.py 0|1
import bpy,numpy as np,time,sys; exec(open('low.py').read().split('bpy.ops.wm.read_factory')[0]); S=int(sys.argv[1]); R=2048; D='/home/claude/bride/'
bpy.ops.wm.read_factory_settings(use_empty=True); h=np.load('cull.npz'); a=h['V'][h['T']][:,:,2]; hi=mesh(h['V'],h['T'],h['UL']); l=np.load('l0.npz'); s=np.load('sheet.npz')['s']; uv=np.load('uv.npz')['UL']; k=s==S; lo=mesh(l['V'],l['T'][k],uv[k])
hm=bpy.data.materials.new('h'); hm.use_nodes=True; N=hm.node_tree; N.nodes.clear(); L=N.links; im=lambda p:(lambda i:(setattr(i,'image',bpy.data.images.load(D+p)),setattr(i.image.colorspace_settings,'name','Non-Color'),i)[2])(N.nodes.new('ShaderNodeTexImage')); out_=N.nodes.new('ShaderNodeOutputMaterial'); em=N.nodes.new('ShaderNodeEmission'); df=N.nodes.new('ShaderNodeBsdfDiffuse'); nm=N.nodes.new('ShaderNodeNormalMap'); nm.uv_map='u'; c,o_,n_=im('col2.png'),im('dl/orm.png'),im('nor2.png'); L.new(n_.outputs[0],nm.inputs['Color']); L.new(nm.outputs[0],df.inputs['Normal']); hi.data.materials.append(hm)
lm=bpy.data.materials.new('l'); lm.use_nodes=True; t=lm.node_tree.nodes.new('ShaderNodeTexImage'); I=bpy.data.images.new('t',R,R,float_buffer=True,alpha=True); I.colorspace_settings.name='Non-Color'; t.image=I; lm.node_tree.nodes.active=t; lo.data.materials.append(lm)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.use_denoising=False; s.render.threads_mode='FIXED'; s.render.threads=2; W=bpy.data.worlds.new('w'); s.world=W; b=s.render.bake; b.use_selected_to_active=True; b.cage_extrusion=.0045; b.max_ray_distance=.010; b.margin=0; b.normal_space='OBJECT'
bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active=lo; t0=time.time(); O={}
def go(name,kind,spp,link):
    for l_ in list(out_.inputs['Surface'].links): L.remove(l_)
    if link is None: L.new(df.outputs[0],out_.inputs['Surface'])
    else:
        for l_ in list(em.inputs[0].links): L.remove(l_)
        L.new(link,em.inputs[0]); L.new(em.outputs[0],out_.inputs['Surface'])
    s.cycles.samples=spp; I.pixels.foreach_set(np.zeros(R*R*4,np.float32)); bpy.ops.object.bake(type=kind,margin=0,use_clear=True); p=np.zeros(R*R*4,np.float32); I.pixels.foreach_get(p); O[name]=p.reshape(R,R,4)[::-1].astype(np.float16); print(S,name,round(time.time()-t0,1),flush=True)
go('col','EMIT',4,c.outputs[0]); go('orm','EMIT',4,o_.outputs[0]); go('nor','NORMAL',4,None); go('ao','AO',12,None); np.savez(f'bake{S}.npz',**O)
