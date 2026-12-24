import ctypes as C,numpy as np,json,glob,os,time,embreex
d=os.path.dirname(embreex.__file__)+'/../embreex.libs/'; C.CDLL(glob.glob(d+'libtbb*')[0],mode=C.RTLD_GLOBAL); C.CDLL(glob.glob(d+'libembree*')[0],mode=C.RTLD_GLOBAL); lib=C.CDLL('./bake.so'); f=lambda a:a.ctypes.data_as(C.c_void_p)
P=np.fromfile('P.bin',np.float32).reshape(-1,3); N=np.fromfile('N.bin',np.float32).reshape(-1,3); U=np.fromfile('U.bin',np.float32).reshape(-1,2); K=np.fromfile('C.bin',np.float32).reshape(-1,3); M=np.fromfile('M.bin',np.uint8); I=np.fromfile('I.bin',np.uint32); W=np.fromfile('crowd.bin',np.float32).reshape(-1,6)
lib.init(C.c_long(len(P)),f(P),C.c_long(len(I)//3),f(I)); t=time.time()
base={0:(.52,.53,.54),1:(.16,.10,.10),2:(1,1,1),3:(1,1,1),4:(.20,.195,.19),5:(0,0,0),6:(1,1,1),7:(.05,.03,.03)}; A=np.stack([np.array(base[m]) for m in range(8)])[M]*K; A=A.astype(np.float32)
rig=[[*l['p'],*l['d'],.14,9.,*(np.array([1.0,.965,.90])*s)] +[0] for l in json.load(open('lamps.json')) for s in [2.55]]
# a little cold light under the roof, so that one can tell how many have come
wash=[[x,10.2,z,-x*.02,-1,-z*.02,.5,1.,*(np.array([.55,.75,1.])*s),0] for x,z,s in [(-13,-13,2.6),(13,-13,2.6),(-13,13,2.6),(13,13,2.6),(0,-15,1.8),(0,15,1.8),(-15,0,1.8),(15,0,1.8)]]
for l in wash: v=np.array(l[3:6]); l[3:6]=list(v/np.linalg.norm(v))
def direct(P,N,L,ns): L=np.array(L,np.float32); o=np.zeros_like(P); lib.direct(C.c_long(len(P)),f(P),f(N),len(L),f(L),ns,C.c_float(.004),f(o)); return o
def gather(P,N,B,nr): o=np.zeros_like(P); B=np.ascontiguousarray(B,np.float32); lib.gather(C.c_long(len(P)),f(P),f(N),nr,f(B),C.c_float(.004),f(o)); return o
key=direct(P,N,rig,24); cold=direct(P,N,wash,8); E=key+cold; first=E.copy(); led=(M==7)[:,None]*np.array([.9,.35,.2],np.float32)*.35
tot=E.copy(); B=E*A+led; ind=np.zeros_like(E)
for b in range(4): g=gather(P,N,B,[484,256,144,100][b]); ind+=g; B=g*A
E=E+ind; c=(np.abs(P[:,1])<.02)&(M==0)&(np.abs(P[:,0])<2.6)&(np.abs(P[:,2])<2.6); print('canvas',E[c].mean(0),E[c].min(),E[c].max(),'seconds',round(time.time()-t,1))
s=1/E[c].mean(); print('scale',s); np.save('E.npy',(E*s).astype(np.float32)); np.save('key.npy',(key*s).astype(np.float32))
# those who watch: the light on their faces, half a turn towards the ring and a little upwards
h=W[:,:3].copy(); h[:,1]+=1.35*W[:,3]; n=-h.copy(); n[:,1]=2.0; n/=np.linalg.norm(n,axis=1)[:,None]; h=np.ascontiguousarray(h,np.float32); n=np.ascontiguousarray(n,np.float32); e=direct(h,n,rig,16)+direct(h,n,wash,8)+gather(h,n,first*A+ind*A+led,256); np.save('W.npy',(e*s).astype(np.float32)); r=np.hypot(W[:,0],W[:,2]); 
for a,b in [(6,7.5),(7.5,9),(9,11),(11,14),(14,18),(18,30)]: q=(r>=a)&(r<b); print('watchers',a,b,q.sum(),(e*s)[q].mean(0).round(4) if q.any() else '')
for m in range(8): print('stuff',m,(E*s)[M==m].mean().round(3),(E*s)[M==m].max().round(2))
