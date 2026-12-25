# the three short pieces
import join,cv2,numpy as np,shutil
P=dict(seek1=[('flow_g4',.95),('card','s_a',20),('flow_g1',1.06)],seek2=[('flow_g2',1.02,1,9),('card','s_b',24),('seek_g3',1.0)],seek3=[('seek_dark',1.0),('seek_boot',1.0)])
V=[]
for i,(n,p) in enumerate(P.items()):
    K,m=join.build(n,p,crf=25,seed=11+i); shutil.copy(f'/home/claude/film/{n}.mp4','/home/claude/b4-no-exit/m/d/film/'); idx=np.linspace(3,len(K)-6,6).astype(int); V.append(np.hstack([cv2.resize(K[j],(320,240),interpolation=cv2.INTER_AREA) for j in idx]))
cv2.imwrite('/tmp/seekf.jpg',np.vstack(V),[1,88])
