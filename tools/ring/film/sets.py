from bl import *
def plaster(n='plaster',c=.55,d=.12,sc=1.): m=Mat(n,c,.85); f=m.noise(1.3*sc,7,.62); g=m.noise(.35*sc,4,.6); col=m.math('MULTIPLY',m.ramp(f,.3,.72,c-d,c+d*.4),m.ramp(g,.3,.65,.72,1.05)); m.grey(col); m.bump(m.noise(28*sc,6,.6),.18,.01); return m
def terrazzo(c=.34): m=Mat('floor',c,.22,coat=.0); v=m.node('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=95; m.L(m.coord(),v.inputs['Vector']); s=m.node('ShaderNodeSeparateColor'); m.L(v.outputs['Color'],s.inputs[0]); w=m.ramp(m.noise(1.1,6,.6),.3,.75,.75,1.1); m.grey(m.math('MULTIPLY',m.ramp(s.outputs[0],0,1,c-.16,c+.16),w)); m.rough(m.ramp(m.noise(2.6,6,.65),.35,.72,.10,.36)); return m
def concrete(c=.30): m=Mat('concrete',c,.75); m.grey(m.math('MULTIPLY',m.ramp(m.noise(2.2,8,.65),.3,.75,c-.10,c+.08),m.ramp(m.noise(.6,4,.6),.35,.7,.65,1.05))); m.rough(m.ramp(m.noise(1.3,6,.6),.42,.62,.28,.85)); m.bump(m.noise(40,8,.65),.25,.006); return m
def wood(c=.16,sc=1.): m=Mat('wood',c,.45,coat=.1); g=m.noise(3.2*sc,6,.6,1.2,(1,14,14)); m.grey(m.ramp(g,.25,.8,c*.45,c*1.5)); m.bump(g,.12,.004); m.rough(m.ramp(g,.2,.8,.32,.6)); return m
def paint(c=.42,rough=.38): m=Mat('paint',c,rough,coat=.15); f=m.noise(2.0,7,.62); chips=m.ramp(m.noise(9,8,.7),.62,.66); m.grey(m.math('MULTIPLY',m.ramp(f,.3,.75,c*.75,c*1.08),m.math('SUBTRACT',1.,m.math('MULTIPLY',chips,.72)))); m.bump(m.math('ADD',m.noise(60,3),m.math('MULTIPLY',chips,-1.)),.15,.003); return m
def metal(c=.5,rough=.3): m=Mat('metal',c,rough,metal=1); m.rough(m.ramp(m.noise(7,6,.65),.3,.75,rough*.7,min(1,rough*1.8))); return m
def skin(tex='skin_young_asian_male_bare.jpg',k=.72,sweat=.35):
    m=Mat('skin',.5,.42,spec=.45,coat=0); im=m.image(TX+tex); g=m.node('ShaderNodeRGBToBW'); m.L(im.outputs[0],g.inputs[0]); m.grey(m.math('MULTIPLY',g.outputs[0],k)); m.p.inputs['Subsurface Weight'].default_value=0; n=m.noise(150,3,.6); m.bump(n,.12,.002); m.bump(g.outputs[0],.25,.004); m.p.inputs['Coat Weight'].default_value=sweat; m.p.inputs['Coat Roughness'].default_value=.22; w=m.ramp(m.noise(420,2,.5),.52,.62); m.L(m.math('MULTIPLY',m.math('ADD',.35,m.math('MULTIPLY',w,.65)),sweat),m.p.inputs['Coat Weight']); return m
def satin(c=.05): m=Mat('satin',c,.34,spec=.6,sheen=.35); m.p.inputs['Anisotropic'].default_value=.4; m.bump(m.noise(600,2),.05,.001); return m
def leather(c=.10): m=Mat('leather',c,.32,spec=.5,coat=.35); m.bump(m.noise(330,3,.6),.18,.0012); m.grey(m.ramp(m.noise(14,6,.6),.3,.75,c*.6,c*1.25)); m.rough(m.ramp(m.noise(22,5,.6),.3,.7,.22,.5)); return m
SW=[]
# ---------- a corridor of a hospital of long ago. from x=0 to L, its doors on both sides
def corridor(L=26.,W=2.5,H=3.1,sign='분만실',lamps=True,power=1.):
    P=plaster('wallu',.60,.10); T=tiles(Mat('tile',.6,.2),(.15,.15),.005,'xz',.66,.16,.05); F=terrazzo(); w=W/2; D=wood(.13); br=metal(.55,.25)
    box('floor',(-2,-.1,-w),(L,0,w),F); box('ceil',(-2,H,-w),(L,H+.1,w),plaster('ceil',.66,.06)); 
    doors=[(3.2,-1),(7.6,-1),(12.0,-1),(16.4,-1),(5.4,1),(9.8,1),(14.2,1),(18.6,1)]; DW,DH=1.05,2.12
    for s in(-1,1):
        x0=-2.
        for x,q in sorted(doors)+[(L+.6,0)]:
            if q not in(s,0): continue
            a=x-DW/2 if q else L; box('t',(x0,0,s*w-.0),(a,1.45,s*(w+.1)),T); box('p',(x0,1.45,s*w),(a,H,s*(w+.1)),P); box('rail',(x0,1.45,s*w-.012*s),(a,1.49,s*w),D,.004)
            if q:
                box('over',(a,DH+.42,s*w),(a+DW,H,s*(w+.1)),P); box('door',(a+.05,0,s*(w+.03)),(a+DW-.05,DH,s*(w+.075)),D,.006)
                for k in((a,a+.05),(a+DW-.05,a+DW)): box('jamb',(k[0],0,s*(w-.02)),(k[1],DH+.42,s*(w+.09)),D,.005)
                box('lint',(a,DH,s*(w-.02)),(a+DW,DH+.05,s*(w+.09)),D,.005); g=Mat('milk',.75,.5).glow(.35 if (x*7)%3<1 else .02); box('trans',(a+.05,DH+.05,s*(w+.03)),(a+DW-.05,DH+.42,s*(w+.05)),g); g2=Mat('milk2',.6,.45).glow(.18 if (x*7)%3<1 else .01); box('pane',(a+.25,1.15,s*(w+.022)),(a+DW-.25,1.95,s*(w+.04)),g2,.004)
                lathe('knob',[(0,0),(.022,.004),(.028,.02),(.018,.038),(0,.045)],br,20,'z',(a+.13,1.02,s*(w+.03)-(.045 if s>0 else 0)))
            x0=x+DW/2
    # at the end: two swinging doors with round windows, light behind them, the sign above
    P2=box('end',(L,2.25,-w),(L+.1,H,w),P); 
    for s in(-1,1):
        box('endw',(L,0,s*w),(L+.1,2.25,s*1.0),P); d=paint(.55,.35); o=box('swing',(0,.02,0),(.05,2.22,-s*.98),d,.006,at=(L,0,s*.99)); SW.append((o,s))
        Q=[lathe('ring',[(.20,0),(.225,0),(.225,.02),(.20,.02)],br,40,'x',(-.02,1.55,-s*.49)),lathe('disc',[(0,0),(.20,0)],Mat('bright',.9,.4).glow(5.5*power),40,'x',(-.004,1.55,-s*.49)),box('kick',(-.004,.08,-s*.08),(0,.42,-s*.92),metal(.5,.3)),box('push',(-.012,1.05,-s*.78),(0,1.25,-s*.88),br,.003)]
        for q in Q: q.parent=o
    sb=box('sign',(L-.16,2.40,-.62),(L-.02,2.78,.62),paint(.10,.4),.01); g=box('signg',(L-.165,2.44,-.58),(L-.16,2.74,.58),Mat('signl',.9,.5).glow(1.5*power)); words(sign,.27,Mat('ink',.01,.6),(L-.168,2.585,0),(math.pi/2,0,-math.pi/2))
    if lamps:
        for i,x in enumerate(np.arange(2.2,L-1,4.4)):
            lathe('rose',[(0,H),(.07,H),(.06,H-.03),(.012,H-.04),(.012,H-.38),(.05,H-.40),(.05,H-.43),(0,H-.43)],br,24,at=(x,0,0)); a=np.linspace(0,np.pi,14); lathe('globe',[(max(.001,.15*np.sin(t)),H-.56+.15*np.cos(t)) for t in a],Mat('globe',.9,.4).glow(9*power),28,at=(x,0,0)); lamp('POINT',(x,H-.56,0),34*power,.15)
        for o in bpy.data.objects:
            if o.name.startswith('globe'): o.visible_shadow=False
    # a bench
    for x in(1.2,10.6): 
        for z in(0,.12,.24): box('slat',(x,.44,-w+.08+z),(x+1.5,.47,-w+.18+z),D,.006)
        for k in(.12,1.38): box('leg',(x+k-.02,0,-w+.09),(x+k+.02,.44,-w+.42),br,.004)
