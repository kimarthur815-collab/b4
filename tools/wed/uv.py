import bpy,numpy as np,time; exec(open('low.py').read().split('bpy.ops.wm.read_factory')[0])
bpy.ops.wm.read_factory_settings(use_empty=True); d=np.load('l0.npz'); V,T=d['V'],d['T']; c=V[T].mean(1)
# two sheets: 0 head, hair, bodice and arms, 1 the skirt
arm=np.abs(c[:,1])>.125+.0; hairlow=np.zeros(len(T),bool)
import cv2; 
from scipy.spatial import cKDTree as KD
h=np.load('cull.npz'); im=cv2.imread('/home/claude/bride/col2.png')[::4,::4].astype(np.float32); R=im.shape[0]; vc=np.zeros((len(h['V']),3),np.float32); u=h['UL'].reshape(-1,2); vc[h['T'].ravel()]=im[np.clip(((1-u[:,1])*R).astype(int),0,R-1),np.clip((u[:,0]*R).astype(int),0,R-1)]
kd=KD(h['V']); lum=(vc@np.array([.11,.59,.30])); vl=lum[kd.query(V,8)[1]].mean(1); np.savez('hair.npz',l=vl)
hair=(vl[T].mean(1)<95); r=np.hypot(c[:,0],c[:,1]); waist=.632
skirt=(c[:,2]<waist)&~hair
# the arms hang beside the skirt: whatever is connected to a hand without touching it
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
k=np.where(skirt)[0]; t=T[k]; n=len(V); g=cc(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(n,n)),False)[1][t[:,0]]; s=np.bincount(g); print('pieces under the waist',[(int(s[i]),c[k[g==i]].mean(0).round(3).tolist()) for i in np.argsort(-s)[:6]])
sk=np.zeros(len(T),bool); sk[k[g==np.argmax(s)]]=True; np.savez('sheet.npz',s=sk); print('skirt',sk.sum(),'hair',hair.sum())
q=np.zeros((len(T),3,2),np.float32)
for i,ang in ((0,62),(1,70)):
    bpy.ops.object.select_all(action='DESELECT') if bpy.context.view_layer.objects.active else None
    t=T[sk==i]; u,inv=np.unique(t,return_inverse=True); o=mesh(V[u],inv.reshape(-1,3)); m=o.data; m.uv_layers.new(name='u'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(ang),island_margin=.004,area_weight=.3,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True,margin=.004); bpy.ops.object.mode_set(mode='OBJECT'); e=np.zeros(len(m.loops)*2,np.float32); m.uv_layers['u'].data.foreach_get('uv',e); q[sk==i]=e.reshape(-1,3,2)
    e=q[sk==i]; p,r_=e[:,1]-e[:,0],e[:,2]-e[:,0]; a=np.abs(p[:,0]*r_[:,1]-p[:,1]*r_[:,0])/2; A=np.linalg.norm(np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]),axis=1)/2; print('sheet',i,'scale',np.percentile(np.sqrt(a/np.maximum(A,1e-12)),[1,50,99,100]).round(3))
np.savez('uv.npz',UL=q)
for i in (0,1): e=q[sk==i]; p,r_=e[:,1]-e[:,0],e[:,2]-e[:,0]; a=np.abs(p[:,0]*r_[:,1]-p[:,1]*r_[:,0]).sum()/2; print('sheet',i,'filled',round(float(a),3),e.min().round(3),e.max().round(3))
print(round(time.time()-t0,1))
