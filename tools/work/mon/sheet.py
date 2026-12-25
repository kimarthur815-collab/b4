# contact sheets of movements: sheet.py model clip out frames side-angle [row size]
import sys; sys.path.insert(0,'/home/claude/work/mon'); import glb,view,anim,cv2,numpy as np,os,pickle,meshoptimizer as mo
def light(m,n=36000):
    p=f'/home/claude/work/mon/glb/{m}_light.pkl'
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    g=glb.read(f'/home/claude/work/mon/glb/{m}_rig.glb'); I=g['I'].astype(np.uint32).ravel(); d=np.zeros_like(I); V=np.ascontiguousarray(g['V'].astype(np.float32)); k=mo.simplify(d,I,V,target_index_count=n*3,target_error=.02); g['I']=d[:k].reshape(-1,3).astype(np.int64); g['im']={'col':cv2.resize(g['im']['col'],(2048,2048),interpolation=cv2.INTER_AREA)}; pickle.dump(g,open(p,'wb')); return g
if __name__=='__main__':
    m,cl,out=sys.argv[1:4]; c=anim.clip(f'/home/claude/work/mon/clip/{cl}.glb'); T=len(c['t']); fr=[int(x) for x in sys.argv[4].split(',')] if ',' in sys.argv[4] else np.linspace(0,T-1,int(sys.argv[4])).astype(int); a0=float(sys.argv[5]) if len(sys.argv)>5 else 60; g=light(m); ib=np.linalg.inv(g['world']); O=[]; H=c['P'][:,0]; print(cl,T,'frames, hips x',H[::15,0].round(2).tolist(),'z',H[::30,2].round(2).tolist())
    for f in fr:
        W=anim.fk(c['R'][f],c['P'][f],c['par']); V,N=anim.skin(g['V'],g['N'],g['J'],g['W'],W@ib); h=W[0][:3,3]; L=view.Look(V,g['I'],N,g['U'],g['im']['col']); cx=np.array([h[0],.42,h[2]]); d=np.array([np.cos(np.radians(a0)),.15,np.sin(np.radians(a0))]); im=L.shot(cx+d*3.4,cx,20,300,340,ao=0); cv2.putText(im,str(f),(8,20),0,.5,(160,160,160),1,cv2.LINE_AA); O.append(im)
    cv2.imwrite(out,view.sheet(O,8),[1,92])
