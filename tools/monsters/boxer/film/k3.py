# the boxer alone in the dark ring: once from far away, then his face. k3.py wide|face [test]
import sys; ARG=sys.argv[1:]; sys.argv=['l3.py','a']
src=open('/home/claude/film/l3.py').read(); src=src[:src.index('\n# he\n')]; i=src.index("bn=Mat('banner'"); j=src.index("def hanging("); src=src[:i]+'\n'+src[j:]; i=src.index("LAMP=("); src=src[:i]; exec(src)
sys.path.insert(0,'/home/claude/work/mon'); import ub1,glb; from ub1 import read,stand,skin
part=ARG[0]; test='test' in ARG; S=2.02
G=read('/home/claude/work/mon/glb/boxer_rig.glb'); N,Y,_=stand(G); nm=G['names']; at={k:i for i,k in enumerate(nm)}; par=G['parent']
def rot(ax,d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax],float)
def posed(T):
    D=[None]*len(nm); X=np.zeros_like(Y); M=np.zeros_like(N)
    for i,k in enumerate(nm): p=par[i]; d=np.eye(3) if p<0 else D[p]; X[i]=Y[i] if p<0 else X[p]+D[p]@(Y[i]-Y[p]); D[i]=T[k]@d if k in T else d; M[i]=D[i]@N[i]
    return M,X
def man(bow,head,breath=0,tilt=0):
    T={'LeftArm':rot('x',-77),'RightArm':rot('x',77),'LeftForeArm':rot('z',16),'RightForeArm':rot('z',13),'Spine1':rot('z',-3-breath),'Spine2':rot('z',-3),'Neck':rot('z',-bow),'Head':rot('x',tilt)@rot('z',-head)}; M,X=posed(T); V,NN=skin(G,M,X); return V*S+np.array([0,RY,0])
import tempfile; TX_='/tmp/k3_'
for k in('col','orm','nor'):
    if not os.path.exists(TX_+k+'.png'): a=G['im'][k]; cv2.imwrite(TX_+k+'.png',np.clip(a,0,255).astype(np.uint8))
sk=Mat('him',.5,.5,spec=.45); im=sk.image(TX_+'col.png'); g_=sk.node('ShaderNodeRGBToBW'); sk.L(im.outputs[0],g_.inputs[0]); sk.grey(sk.math('MULTIPLY',g_.outputs[0],1.25)); o_=sk.image(TX_+'orm.png',raw=True); sp=sk.node('ShaderNodeSeparateColor'); sk.L(o_.outputs[0],sp.inputs[0]); sk.rough(sk.math('ADD',.34,sk.math('MULTIPLY',sp.outputs[1],.42))); n_=sk.image(TX_+'nor.png',raw=True); nm_=sk.node('ShaderNodeNormalMap'); sk.L(n_.outputs[0],nm_.inputs['Color']); sk.L(nm_.outputs[0],sk.p.inputs['Normal'])
sk.bump(sk.noise(260,4,.65),.16,.0016); sk.bump(sk.noise(38,5,.6),.10,.004)
I=G['I']; me=bpy.data.meshes.new('him'); me.vertices.add(len(G['V'])); me.loops.add(len(I)*3); me.polygons.add(len(I)); me.loops.foreach_set('vertex_index',I.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start',np.arange(0,len(I)*3,3,dtype=np.int32)); uv=me.uv_layers.new(name='UVMap'); U_=G['U'][I.ravel()].astype(np.float32).copy(); U_[:,1]=1-U_[:,1]; uv.data.foreach_set('uv',U_.ravel()); him=link(bpy.data.objects.new('him',me)); me.materials.append(sk.m)
def put(V): me.vertices.foreach_set('co',bx(V).astype(np.float32).ravel()); me.update(); me.shade_smooth()
put(man(20,30)); me.validate()
OUT='/home/claude/film/out/k3_'; s.render.image_settings.color_mode='BW'
if part=='wide':
    big=hanging((.10,RY+2.62,.05),430,.27,40,.05); s.render.resolution_x,s.render.resolution_y=(640,480) if test else (1280,960); eye((8.4,RY+.62,-2.3),(0,RY+1.05,.15),46,4,8.6); _,t=picture(OUT+'wide.png',20 if test else 44); print('wide',round(t))
else:
    big=hanging((.62,RY+2.46,.10),95,.24,30,.05); s.render.resolution_x,s.render.resolution_y=(400,300) if test else (736,552)
    # head: bow of the neck, bow of the head, breath, how far it lies on its side
    P=[(26,44,0,0),(24,38,0,-2),(16,18,.4,-7),(4,-6,1,-14),(-3,-13,1.2,-17),(-1,-10,1.2,-16)]; H=(0.30,RY+1.80,0); eye((1.62,RY+1.60,-.34),(.26,RY+1.74,.0),50,3.2,1.32)
    for i,p in enumerate(P):
        if test and i not in(0,2,5): continue
        put(man(*p)); _,t=picture(OUT+f'face{i}.png',16 if test else 34); print(i,round(t),flush=True)
