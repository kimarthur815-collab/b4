# his picture sheets: his own colours, a little used: grime in the folds, dust on the feet, no two places quite alike
import ub1,ub2,glb,make,pickle,json; from ub1 import *; from paint import *
from scipy.spatial import cKDTree
D='/home/claude/work/mon/'; make.low=ub2.low
def wrongs(P):
    # where a glove touched the body in the crouch, a bit of it can stick to the body's sheet
    r=make.low('boxer'); g=glb.read(D+'glb/boxer_rig.glb'); T=weights(g); t=cKDTree(g['V']); names=g['names']; H=[i for i,k in enumerate(names) if 'Hand' in k]; hand=T[:,H].sum(1); lh=r['W'][:,H].sum(1); lo=r['V']
    for p,(vm,F,uv,part) in zip(P,r['parts']):
        tri,bc=make.grid(uv,F,1024); q=np.where(tri>=0)[0]; f=vm[F[tri[q]]]; b=bc[q].astype(float); a=(lh[f]*b).sum(1); x=np.einsum('nk,nkj->nj',b,lo[f]); h=p['pos'].reshape(-1,3)[q]; _,k=t.query(h,workers=-1); hm=np.zeros(1024*1024,np.float32); hm[q]=a; p['hand']=cv2.dilate(hm.reshape(1024,1024),np.ones((9,9))); bad=np.zeros(1024*1024,np.uint8); z=(np.abs(hand[k]-a)>.5)|(np.linalg.norm(h-x,axis=1)>.011); bad[q]=z; bad=bad.reshape(1024,1024); C=p['col']; bad|=((part==0)&(C[...,2]>C[...,1]*2.1)&(C[...,2]>70)).astype(np.uint8); bad=cv2.dilate(bad,np.ones((13,13) if part==0 else (5,5),np.uint8)); print('part',part,'wrong',round(float(z.mean()*100),2),'%')
        c=np.clip(p['col'],0,255).astype(np.uint8); p['col']=np.where(bad[...,None]>0,cv2.inpaint(c,bad,4,cv2.INPAINT_TELEA).astype(np.float32),p['col']); o=np.clip(p['orm'],0,255).astype(np.uint8); p['orm']=np.where(bad[...,None]>0,cv2.inpaint(o,bad,4,cv2.INPAINT_TELEA).astype(np.float32),p['orm']); p['nor']=np.where(bad[...,None]>0,np.array([0,0,1],np.float32),p['nor']); a_=(p['ao']*255).clip(0,255).astype(np.uint8); p['ao']=np.where(bad>0,cv2.inpaint(a_,bad,4,cv2.INPAINT_TELEA)/255.,p['ao'])
def boxer(P):
    for part,p in enumerate(P):
        c,q,ao=p['col'].astype(np.float32),p['pos'],p['ao']; y=q[...,1]; B,G_,R_=c[...,0],c[...,1],c[...,2]; hi=c.max(-1); lo=c.min(-1); red=ss(1.9,2.6,R_/np.maximum(G_,1))*ss(38,58,R_); white=ss(138,160,lo)*(1-red); eye=ss(168,200,lo) if part==0 else np.zeros_like(lo); inside=ss(62,40,hi)*(1-red) if part==0 else np.zeros_like(lo); skin=np.clip(1-red-white-inside-eye,0,1)
        n1=noise(q,24,41); n2=noise(q,95,42); n3=noise(q,8,43); fold=1-ao
        s=c*(1+.26*(n1[...,None]-.5)+.14*(n2[...,None]-.5)); s=mixc(s,s*np.array([.66,.64,.80]),skin*np.clip(fold*1.1,0,.75)); s=mixc(s,s*np.array([.78,.86,.95]),skin*ss(.52,.80,n3)*.45); dirt=ss(.075,.012,y)*ss(.30,.70,n1); s=mixc(s,(40,46,54),np.clip(skin*dirt*.75,0,1))
        s=np.where((red>.5)[...,None],mixc(s*(.84+.30*(n2[...,None]-.4)),(44,48,58),ss(.60,.82,n3*.6+n2*.4)*.28+fold*.15),s); s=mixc(s,s*np.array([.72,.80,.86])*(.86+.3*(n2[...,None]-.5)),white*(part==1)*.75)
        g_=lum(s); pale=g_*np.array([1.03,1.0,1.02])*1.10; s=mixc(s,pale,skin*.50); shorts=red*(p['hand']<.5)
        r=skin*(.62+.07*(n2-.5)-.03*ss(.5,.8,n1)+.16*dirt)+(red-shorts)*(.47+.22*(n1-.5)+.10*fold)+shorts*(.60+.16*(n1-.5)+.10*fold)+white*.78+eye*.14+inside*.42; p['c2']=s; p['r2']=np.clip(r,.10,.96); p['skin']=skin*.45
if __name__=='__main__':
    import paint; json.dump({'boxer':{}},open(D+'bk/marks.json','w')); P=pickle.load(open(D+'bk/boxer_bake.pkl','rb')); wrongs(P); boxer(P); out=[]
    for part,p in enumerate(P):
        p['c2']=np.clip(p['c2'],0,255); lin=(p['c2']/255.)**2.2; g=np.sqrt(lin)*255; a=np.clip(p['ao'],0,1); rgba=np.dstack([g,a*255]).clip(1,255).round().astype(np.uint8); x=p['nor']; nr=np.dstack([p['r2']*255,x[...,1]*127.5+127.5,x[...,0]*127.5+127.5,np.clip(p['skin'],0,1)*254+1]).clip(1,255).round().astype(np.uint8); cv2.imwrite(f'{D}bk/boxer_{part}_c.png',rgba); cv2.imwrite(f'{D}bk/boxer_{part}_n.png',nr); cv2.imwrite(f'/tmp/ubp{part}.jpg',cv2.resize(p['c2'].astype(np.uint8),(620,620),interpolation=cv2.INTER_AREA))
    cv2.imwrite('/tmp/ubp.jpg',np.hstack([cv2.imread('/tmp/ubp0.jpg'),cv2.imread('/tmp/ubp1.jpg')]))
