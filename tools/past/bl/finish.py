# finish.py [name…] : the pictures as the game loads them, graded: m/d/past/*.webp. from big/ if it is there, else from the small trial
import sys,os; sys.path.insert(0,'/home/claude/cut/bl'); import grade as G; from grade import *
R='/home/claude/b4/m/d/past/'; S={ # what lamps are in it, how strong | how long it is exposed | how much bleeds | colour
'pair':([('street_pair',1)],.95,.16),'wait':([('street_wait',1)],.95,.16),
**{a:([('street_'+a,1)],e,b) for a,e,b in (('soak',1.1,.12),('tel1',1.1,.14),('tel2',1.0,.10),('s1',.98,.16),('s2',1.03,.16),('s3',1.12,.16),('late',1.32,.16),('shut',1.4,.16),('far',1.4,.16),('let0',1.35,.12),('let1',1.35,.12),('let2',1.35,.12),*((f'past{k}{n}',1.42,.15) for k in (1,2,3) for n in ('','n')))},
'l1':([('l1_base',1)],1.7,.10),'l2':([('l2_base',1)],1.7,.10),'w1':([('w1_base',1)],2.3,.10),'w2':([('w2_base',1)],2.2,.10),'w3':([('w3_base',1)],2.3,.10),'p1':([('p1_base',1)],2.2,.10),'p2':([('p2_base',1)],2.2,.10),'p3':([('p3_base',1)],2.2,.10),'p3a':([('p3_base',.7),('p3_far',1.5)],1.7,.10),'p3b':([('p3_base',.6),('p3_near',2.3)],1.8,.12),
'q1':([('q1_base',1)],1.55,.10,(.80,.95,1.05),.45),'q2':([('q2_base',1)],1.55,.10,(.80,.95,1.05),.45),'q3':([('q3_base',1)],1.55,.10,(.80,.95,1.05),.45),
'wall':([('wall_base',1)],1.75,.10),'wall1':([('wall_base',.8),('wall_far',1.7)],1.5,.10),'wall2':([('wall_base',.7),('wall_near',2.6)],1.6,.12),
'site':([('site_base',1.4),('site_head',1)],1.4,.12),'site1':([('site_base',1.4),('site_head',1),('site_haz',.8)],1.4,.12),
'run':([('run_base',1)],1.15,.12),'hold':([('hold_base',1)],1.0,.12),**{b:([(b+'_base',1)],.92,.08) for b in ('jump','land')},'room':([('room_base',1)],1.45,.10),**{b:([(b+'_base',1)],1.6,.10) for b in ('call','call1','call2')},'g2':([('g2_base',1)],1.9,.11),'g1':([('g1_base',1)],2.1,.11),**{b:([(b+'_base',1)],1.9,.11) for b in ('g3','g4')},
'boot':([('boot_base',1.4),('boot_head',1)],1.4,.12),'boot1':([('boot_base',1.4),('boot_head',1),('boot_haz',.8)],1.4,.12),'boot2':([('boot_base',1.4),('boot_head',1),('boot_red',1.5)],1.4,.12),'boot3':([('boot_base',1.4),('boot_head',1),('boot_blue',2.2)],1.4,.12),
'lane':([('lane_base',2.0)],1.6,.12),'lane1':([('lane_base',1.2),('lane_torch',2.2)],1.6,.10),
'bet':([('bet_base',1)],2.0,.10),'slip':([('slip_base',1)],1.7,.08),'hunt':([('hunt_base',1)],1.9,.12),**{b:([(b+'_base',1)],2.2,.10) for b in ('b0','b1','b2','b3','r0')},'r1':([('r1_base',1),('r1_head',1)],2.2,.12),'r2':([('r2_base',1),('r2_head',.8)],2.2,.13),'r3':([('r3_base',.9),('r3_head',.5)],2.2,.14),
**{b:([(b+'_base',1)],1.5,.12) for b in ('gy1','gy2')},**{b:([(b+'_base',1)],1.2,.09) for b in ('fight','fight2','gone','gone2','gone3','ten1','ten2')},'won':([('won_base',1)],1.05,.09),'news':([('news_base',1)],1.45,.08),'press':([('press_base',2.2)],1.3,.10),'press1':([('press_base',1.5),('press_fl',1.1)],1.3,.12),'lone':([('lone_base',1.5)],1.5,.10),'lone1':([('lone_base',1),('lone_bulb',1)],1.35,.12),'alone1':([('alone_base',2),('alone_bulb',.55)],1.4,.13),'alone2':([('alone2_base',4.4)],1.6,.08),
'c1':([('c1_base',1)],1.5,.11),'c2':([('c2_base',1)],1.35,.08),'c3':([('c3_base',1)],1.5,.11),'d1':([('d1_base',1),('d1_bulb',1)],1.5,.12),'d2':([('d2_base',1),('d2_bulb',1.1)],1.5,.13),'d3':([('d2_base',3)],1.3,.08),
**{a+t:([(a+'_base',b),(a+'_ray',r)],1.55,.12,c) for a in ('h1','h2') for t,b,r,c in (('',1.6,1.05,(1,1,1)),('b',1.35,.50,(.93,.98,1.06)),('c',1.15,.20,(.84,.95,1.16)))},'h3':([('h3_base',1.1),('h3_ray',.13)],1.55,.12,(.82,.95,1.18)),
**{b:([(b+'_base',1.15)],1.5,.13) for b in ('u1','u2','u3','u4')},'u5':([('u5_base',.45)],1.5,.10,(.85,.95,1.12)),'e1':([('e1_base',1)],1.4,.12),'e2':([('e2_base',1.1)],1.4,.11),
'after':([('after_base',1.8),('after_head',.6)],2.2,.12),'after1':([('after_base',1.8),('after_head',.6),('after_haz',.45)],2.2,.12),'feet':([('feet_base',1)],2.1,.10),
'low':([('low_base',1.6)],1.5,.12),'low1':([('low_base',1.4),('low_far',.9)],1.4,.12),'low2':([('low_base',1.2),('low_near',.8)],1.3,.12),'low3':([('low_base',.9),('low_haz',3.)],1.4,.12)}
def src(n):
    for d in ('big/','out/'):
        if os.path.exists('/home/claude/cut/bl/'+d+n+'.exr'): return '/home/claude/cut/bl/'+d
    return None
def load_(n): G.O=src(n); return G.load(n)
if __name__=='__main__':
    tot=0
    for k in sys.argv[1:] or S:
        if k=='front': # the car alone, laid over the others
            G.O=src('front'); a=whole('front'); al=a[...,3:4]; y=curve(a[:,:,2::-1]/np.maximum(al,1e-3)*(al>0),1.5); o=np.dstack([y*255,np.clip(al*255,0,255)]).round().astype(np.uint8); h=np.where(al[...,0].max(1)>.01)[0]; w=np.where(al[...,0].max(0)>.01)[0]; o=o[h[0]:h[-1]+1,w[0]:w[-1]+1]; cv2.imwrite(R+'car.webp',o,[cv2.IMWRITE_WEBP_QUALITY,88]); print('car',o.shape,os.path.getsize(R+'car.webp')//1024,'KB'); continue
        L,e,b,*c=S[k]
        if any(src(n) is None for n,_ in L): print(k,'is not there yet'); continue
        P=[load_(n)*np.float32(w) for n,w in L]; h=max(p.shape[0] for p in P); P=[p if p.shape[0]==h else cv2.resize(p,(max(q.shape[1] for q in P),h),interpolation=cv2.INTER_CUBIC) for p in P]; x=sum(P)
        if c: x=x*np.array(c[0][::-1],np.float32)
        y=curve(bloom(x,b),e,*c[1:2]); g=np.random.default_rng(1).normal(0,.006,y.shape[:2]+(1,)).astype(np.float32); save(np.clip(y+g*(.4+y),0,1),R+k+'.webp',80); n=os.path.getsize(R+k+'.webp'); tot+=n; print(k,y.shape[:2],n//1024,'KB',src(L[0][0])[-4:],flush=True)
    print('all',tot//1024,'KB')
