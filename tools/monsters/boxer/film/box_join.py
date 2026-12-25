# the three pieces of the boxer. the counting that began in the ring goes on in them
import cv2,numpy as np,shutil,sys,glob
c=lambda k,n:('card',k,n)
P=dict(box1=[c('x_a',22),('x1_wide',1.0),c('n4',8),('x1_ref',1.0),c('n5',8),('x1_stool',1.0),c('n6',8),('x1_head',1.0),c('n7',8)],
 box2=[c('x_b',18),('x2_wide',1.05),c('n4',8),('x2_head',1.05),c('n5',8),('x2_face',1.05),c('n6',8),('x2_name',1.1),c('n7',8)],
 box3=[c('x_c',22),('x3_wide',1.0),c('n4',8),('x3_a',1.0),c('n5',7),('x3_b',1.0),c('n6',6),('x3_c',1.0),c('n7',6),('x3_d',1.0),c('n8',5),('x3_e',1.0),c('n9',5),('x3_black',1.0),c('n10',14),('x3_face',1.0)])
def times(n):
    """when what is seen: name -> second"""
    T={}; k=0
    for p in P[n]:
        q=p[1] if p[0]=='card' else p[0]; T[q]=k/16; k+=p[2] if p[0]=='card' else len(glob.glob('/home/claude/film/out/'+p[0]+'/[0-9]*.png'))
    T['end']=k/16; return T
if __name__=='__main__':
    import join; V=[]
    for n in sys.argv[1:] or P:
        K,m=join.build(n,P[n],crf=25,seed=31+int(n[3:])); shutil.copy(f'/home/claude/film/{n}.mp4','/home/claude/b4-no-exit/m/d/film/'); idx=np.linspace(4,len(K)-6,10).astype(int); V+=[np.hstack([cv2.resize(K[j],(360,270),interpolation=cv2.INTER_AREA) for j in idx[a:a+5]]) for a in(0,5)]
    cv2.imwrite('/tmp/boxf.jpg',np.vstack(V),[1,88])
