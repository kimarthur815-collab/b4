# people in clothes, and the long man
from shoot import *
YM='macrodetails/universal-male-young-'; MALE='macrodetails/asian-male-young'
LONG={MALE:1,YM+'maxmuscle-minweight':.75,YM+'averagemuscle-minweight':.25,'torso/torso-vshape-incr':.2,'neck/neck-scale-vert-incr':1.,'stomach/stomach-tone-incr':1.,'armslegs/upperlegs-height-incr':1.,'armslegs/lowerlegs-height-incr':1.}
for q in 'lr': LONG.update({f'armslegs/{q}-upperarm-scale-vert-incr':1.,f'armslegs/{q}-lowerarm-scale-vert-incr':1.})
LONG={k:v for k,v in LONG.items() if os.path.exists(TG+k.replace('/','_')+'.pack')}
def thin(k=.76): return lambda V: V*np.array([k,1.,k])
def longman(tall=2.45,wear=('shoes_shoes05',),k=.76): return Man(tall,LONG,wear,limbs=thin(k))
def cloth_mat(n,tex,k=1.,rough=.9,coat=0.):
    c=Mat(n,.2,rough,coat=coat,sheen=.25); im=c.image(TX+tex); g=c.node('ShaderNodeRGBToBW'); c.L(im.outputs[0],g.inputs[0]); c.grey(c.math('MULTIPLY',g.outputs[0],k)); nm=TX+tex.rsplit('.',1)[0]+'_normal.jpg'
    if os.path.exists(nm): i2=c.image(nm,True); q=c.node('ShaderNodeNormalMap'); q.inputs[0].default_value=1.3; c.L(i2.outputs[0],q.inputs[1]); c.L(q.outputs[0],c.p.inputs['Normal'])
    c.bump(c.noise(700,2),.05,.0008); return c
def hair_mat(n,tex):
    k=Mat(n,.05,.5); im=k.image(TX+tex); k.L(im.outputs['Alpha'],k.p.inputs['Alpha']); g=k.node('ShaderNodeRGBToBW'); k.L(im.outputs[0],g.inputs[0]); k.grey(k.math('MULTIPLY',g.outputs[0],k.ramp(k.noise(260,3,.6,0,(1,1,.10)),.35,.70,.02,.15))); k.p.inputs['Specular IOR Level'].default_value=.15; k.rough(k.ramp(k.noise(240,3,.6,0,(1,1,.12)),.3,.7,.42,.85)); return k
SHARED={}
def eyes(man):
    """so that nobody has holes in his head"""
    V=man.V; E=[]; F=[]
    for q in 'lr':
        c=V[G0[f'joint-{q}-eye'][0].ravel()].mean(0); r=.0122*V[:,1].max()/1.72; o=sum(len(e) for e in E); a=np.linspace(0,np.pi,9); b=np.arange(14)/14*2*np.pi; P=np.array([[c[0]+r*np.sin(x)*np.cos(y),c[1]+r*np.cos(x),c[2]+r*np.sin(x)*np.sin(y)] for x in a for y in b]); E.append(P); F+=[(o+i*14+j,o+i*14+(j+1)%14,o+(i+1)*14+(j+1)%14,o+(i+1)*14+j) for i in range(8) for j in range(14)]
    E=np.concatenate(E); W=np.zeros((len(E),len(BONES)),np.float32); W[:,AT['Head']]=1; man.parts['eyes']=dict(F=np.array(F),FT=np.array(F),V=E,W=W,T=np.zeros((len(E),2)),tex=None,meta={})
def EYES():
    if 'eyes' not in SHARED: SHARED['eyes']=Mat('eyes',.10,.15,coat=.6)
    return SHARED['eyes']
def seeing(b): eyes(b.m); b.mats['eyes']=EYES(); return b
class Folk:
    """somebody in clothes. tone: how light each piece is"""
    def __init__(s,man,tone={},skink=.72,sweat=.05):
        s.m=man; s.F=[]; s.mats={}; key=('skin',skink,sweat)
        if key not in SHARED: SHARED[key]=skin(k=skink,sweat=sweat)
        s.mats['body']=SHARED[key]; hid=np.zeros(len(man.V),bool)
        for n in man.parts:
            if n=='body': continue
            t=man.parts[n]['tex']; h=man.parts[n].get('hide'); 
            if h is not None and not n.startswith('hair'): hid[h if h.dtype!=np.uint8 else np.nonzero(h[:len(hid)])[0]]=True
            k=tone.get(n,1.); key=(n,k)
            if key not in SHARED: SHARED[key]=hair_mat(n,t) if n.startswith('hair') else cloth_mat(n,t,k,.45 if n.startswith('shoes') else .9)
            s.mats[n]=SHARED[key]
        if any(n.startswith('shoes') for n in man.parts): hid|=man.W[:,[AT[q+b] for q in('Left','Right') for b in('Foot','ToeBase')]].sum(1)>.6
        s.hid=hid; eyes(man); s.mats['eyes']=EYES()
    def add(s,R,h,move=None): s.F.append((R.copy(),np.array(h,float),move))
    def stage(s,tag,skip=()):
        m=s.m; s.o={}
        for k,q in m.parts.items():
            if k in skip: continue
            P=np.zeros((len(s.F),len(q['V']),3),np.float32)
            for i,(R,h,mv) in enumerate(s.F): A=m.skin_(R,m.fk(R,h),k); P[i]=A if mv is None else A@mv[0].T+mv[1]
            F_,FT_=q['F'],q['FT']; 
            if k=='body': kp=~s.hid[F_].any(1); F_=F_[kp]; FT_=FT_[kp]
            o=mesh(tag+k,P[0],F_,s.mats[k],uv=None if k=='eyes' else (q['T'],FT_,F_)); s.o[k]=o
            if len(P)>1: play(o,P,tag+k)
            if k=='body': d=o.modifiers.new('s','SUBSURF'); d.levels=0; d.render_levels=1
        return s
