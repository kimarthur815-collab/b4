import bpy,numpy as np,sys,time; t0=time.time()
def mesh(V,T,U=None):
    m=bpy.data.meshes.new('b'); m.vertices.add(len(V)); m.vertices.foreach_set('co',V.astype(np.float32).ravel()); m.loops.add(T.size); m.loops.foreach_set('vertex_index',T.astype(np.int32).ravel()); m.polygons.add(len(T)); m.polygons.foreach_set('loop_start',np.arange(0,T.size,3))
    if U is not None: m.uv_layers.new(name='u').data.foreach_set('uv',U.astype(np.float32).ravel())
    m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',np.ones(len(T),bool)); o=bpy.data.objects.new('b',m); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); return o
def out(o): m=o.data; m.calc_loop_triangles(); V=np.zeros(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',V); T=np.zeros(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get('vertices',T); return V.reshape(-1,3),T.reshape(-1,3)
bpy.ops.wm.read_factory_settings(use_empty=True); d=np.load('cull.npz'); o=mesh(d['V'],d['T'])
# where more is kept: head, hands
V=d['V']; g=o.vertex_groups.new(name='w'); w=np.where((V[:,2]>.835)&(V[:,0]>-.01)&(np.abs(V[:,1])<.045),1,0)
def dec(n,name,grp=None):
    m=o.modifiers.new('d','DECIMATE'); m.ratio=n/len(o.data.polygons); m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d'); v,t=out(o); np.savez(name,V=v,T=t); print(name,len(v),len(t),round(time.time()-t0,1))
dec(200000,'/tmp/l_.npz'); dec(24000,'l0.npz'); dec(9000,'l1.npz'); dec(3400,'l2.npz')
