# the three pieces of the one who was left behind
import join,cv2,numpy as np,shutil
P=dict(beat1=[('card','b_a',22),('b_work',1.0)],beat2=[('b_quake',1.0),('b_black',1.0),('b_fall',1.05),('card','b_b',24)],beat3=[('b_hand',1.05),('card','b_c',25)])
V=[]
for i,(n,p) in enumerate(P.items()):
    K,m=join.build(n,p,crf=25,seed=21+i); shutil.copy(f'/home/claude/film/{n}.mp4','/home/claude/b4-no-exit/m/d/film/'); idx=np.linspace(4,len(K)-7,5).astype(int); V.append(np.hstack([cv2.resize(K[j],(360,270),interpolation=cv2.INTER_AREA) for j in idx]))
cv2.imwrite('/tmp/beatf.jpg',np.vstack(V),[1,88])
