from pen import *
SK=dict(base='#f6e2d9',sh='#e2bdb8',deep='#c4959c',line='#6b4247',light='#fff6ef',blush='#ee9c98')
X=700.0
# ---------- the face: seen from the front, a grown woman: long lower half, small chin, eyes not too big
R_FACE=cr([(700,717),(724,713),(750,698),(786,668),(824,630),(853,585),(872,530),(881,465),(883,390),(870,310),(820,240),(760,214),(700,208)],30)
FACE=join(R_FACE,flip(R_FACE)[::-1])
def skin(p):
    p.fill([(716,150),(734,150),(770,236),(678,236)],'#e3c1bb'); p.fill(FACE,SK['base'])
    def f():
        p.fill(FACE,None,1,0,None,down(210,720,[(0,'#e9c9c4',.85),(.34,'#f3dcd3',.35),(.55,'#f6e2d9',0),(1,'#f6e2d9',0)]))
        # the side away from the lamp, a soft edge
        p.fill(cr([(470,420),(530,470),(552,560),(590,632),(650,690),(700,722),(620,760),(460,700)],16,True),SK['sh'],.62,7)
        p.fill(cr([(480,420),(516,480),(532,560),(566,630),(620,684),(560,740),(460,700)],16,True),SK['deep'],.25,10)
        # the jaw catches a little light from the wet street
        p.ink(cr([(852,560),(812,626),(764,676),(722,704)]),[0,9,11,0],'#fff3e6',.75,4)
        # cheeks
        for s in (-1,1): p.oval(X+s*120,566,50,24,SK['blush'],.24,15); p.oval(X+s*126,560,28,10,'#f08c8c',.10,8)
        for s in (-1,1):
            for k in range(4): p.ink([(X+s*(100+k*13)+4,560),(X+s*(100+k*13)-3,571)],[0,1.8,0],'#d9777c',.30)
        p.oval(701,592,17,9,'#f2a59d',.22,7)
        # a small mark under one eye
        p.oval(X+118,546,2.7,2.7,'#5a353c',.92)
        # a light on the nose, on the lip, on the forehead
        p.oval(704,566,4.4,8,'#ffffff',.55,2.6); p.oval(X,392,70,40,'#fff8f2',.35,20)
    p.inside(FACE,f)
def nose(p):
    p.ink(cr([(712,566),(716,578),(715,589),(707,595)]),[0,1.0,2.0,.8],SK['line'],.36); p.fill(cr([(692,598),(701,601),(711,598),(702,605)],10,True),SK['deep'],.45,1.5); p.ink(cr([(690,597),(694,600),(698,600)]),[0,1.6,0],SK['line'],.42)
# ---------- the eyes. e: how far open, 1 is as she looks at you; w: wide with surprise; s: lower lid pushed up by a smile
def eye(p,side,e=1.0,look=(0,0),s=0.0,wide=0.0,dead=0):
    M=(lambda P:np.asarray(P,float)+[0,0]) if side>0 else flip
    ox,oy=755,488       # inner corner
    A=lambda P:M([(ox+x,oy+y) for x,y in P]); k=e+.16*wide
    up=[(-7,11),(6,-6+7*(1-e)),(28,-25*k+13*(1-e)),(54,-30*k+16*(1-e)),(81,-19*k+18*(1-e)),(101,6+6*(1-e))]
    lo=[(101,6+6*(1-e)),(90,20-3*s),(64,29-7*s),(36,27-6*s),(12,19-3*s),(-7,11)]
    U=cr(A(up),16); L=cr(A(lo),16)
    if e<=.06:
        C=cr(A([(-4,14),(14,24),(42,31),(72,28),(100,12)] if s<.5 else [(-4,22),(16,8),(46,-2),(76,4),(100,20)]),18)
        p.ink(C,[1.5,5,7.5,8,4],'#33222a'); 
        for a,b in (((84,23),(94,36)),((94,16),(108,27)),((70,29),(76,40))) if s<.5 else (((92,14),(106,10)),((97,18),(110,22))): p.ink(cr(A([a,((a[0]+b[0])/2+1,(a[1]+b[1])/2+2),b])),[4,2.4,0],'#33222a')
        p.ink(cr(A([(10,0),(40,8),(74,6),(98,-2)] if s<.5 else [(12,-10),(44,-20),(76,-15),(98,-2)])),[0,2.2,2.2,0],SK['line'],.5); return
    E=join(U,L); cx,cy=A([(47+look[0],-1+look[1]+2*(1-e))])[0]
    def gone():
        if dead==1:
            p.fill(E,'#d9dde2'); rx,ry=21,25; p.oval(cx,cy,rx+2,ry+2,'#8d98a2',.55,4); p.oval(cx,cy,rx,ry,None,1,0,None,down(cy-ry,cy+ry,[(0,'#39424b',1),(.5,'#5d6a70',1),(1,'#9aa9a8',1)])); p.oval(cx,cy,rx,ry*.99,'#20262c',.0); p.oval(cx,cy,5.2,6.2,'#0b0c10'); p.fill(join(U,(U+[0,19])[::-1]),'#262233',.62,4)
        else:
            p.fill(E,'#0c090f'); p.oval(cx,cy,17,20,'#d5e2e0',.95,.8); p.oval(cx,cy,12.5,15,'#0c090f',1,1.4); p.oval(cx,cy,3.0,3.8,'#f3fbf8',1,.6); p.oval(cx,cy,24,28,'#9fb4b4',.16,5); p.fill(join(U,(U+[0,12])[::-1]),'#000000',.6,3)
    def f():
        if dead: return gone()
        p.fill(E,'#f3eff1'); p.oval(*A([(-1,11)])[0],7,6,'#e59a9c',.8,2.2); 
        # the iris: dark above, glowing below, like deep water
        rx,ry=(27.5-2.5*wide,33.5-3*wide)
        p.oval(cx,cy,rx,ry,'#1d2733'); p.oval(cx,cy,rx-1.8,ry-1.8,None,1,0,None,down(cy-ry,cy+ry,[(0,'#1f2a37',1),(.36,'#2f4a5b',1),(.68,'#5d8f9d',1),(1,'#b5dcd9',1)]))
        # threads of the iris
        rnd=random.Random(3)
        for i in range(34):
            a=i/34*math.tau+rnd.uniform(-.05,.05); r0=.46+rnd.uniform(-.06,.05); r1=.90+rnd.uniform(-.1,.06); p.ink([(cx+math.cos(a)*rx*r0,cy+math.sin(a)*ry*r0),(cx+math.cos(a)*rx*r1,cy+math.sin(a)*ry*r1)],[1.5,.2],'#d8f1ee' if math.sin(a)>.1 else '#0f1a24',.30 if math.sin(a)>.1 else .35)
        p.oval(cx,cy-1,rx*.46,ry*.47,'#0d1118'); p.oval(cx,cy+ry*.60,rx*.60,ry*.24,'#cdf0ea',.55,3.5)
        # the shadow of the upper lid
        p.fill(join(U,(U+[0,15])[::-1]),'#2a2433',.55,3.2); p.fill(join(U,(U+[0,8])[::-1]),'#1b1520',.40,1.2)
        # what is reflected: the street lamp and the grey sky
        d=1 # the light comes from the right for both
        p.oval(cx+d*9,cy-12,7.6,9.6,'#ffffff',.97,.6,rot=18); p.oval(cx-d*11,cy+12,3.9,5,'#ffffff',.85,.6); p.oval(cx-d*12,cy-14,3.2,2.2,'#cfe6f2',.7,.8)
    p.inside(E,f)
    # wet: a thin line of light along the lower lid
    p.ink(part(L,.12,.80),[0,2.2,2.6,0],'#ffffff',.75,.5); p.ink(part(L,.06,.62)+[0,1.6],[2.6,2.0,.9,0],'#7a4d53',.75)
    # lashes: thin at the nose, heavy at the outer end
    top=join(U,cr(A([(101,6+6*(1-e)),(107,8+5*(1-e)),(116,5+4*(1-e))]),6)[1:]); p.ink(top-[0,1.5],[1.4,4.5,7.8,9.4,10.5,10.8,8,0],'#2a1b22'); p.ink(part(top,.05,.55)-[0,2.5],[0,2.2,2.6,0],'#6a3f45',.75)
    for a,m,b,w in (((86,-9*k+4*(1-e)),(98,-12+6*(1-e)),(112,-12+6*(1-e)),5.4),((95,-1+5*(1-e)),(107,-3+5*(1-e)),(121,-4+5*(1-e)),5.8),((74,-20*k+12*(1-e)),(84,-27*k+13*(1-e)),(95,-31*k+14*(1-e)),4.2),((58,-29*k+14*(1-e)),(65,-37*k+15*(1-e)),(73,-43*k+16*(1-e)),3.0)): p.ink(cr(A([a,m,b])),[w,w*.62,0],'#2a1b22')
    for a,b in (((90,20-2*s),(97,29-2*s)),((80,26-4*s),(85,36-4*s)),((68,30-6*s),(70,39-6*s))): p.ink(A([a,b]),[2.4,0],'#4a2f36',.8)
    # the fold above
    p.ink(cr(A([(10,-22*k+10*(1-e)),(30,-39*k+14*(1-e)),(58,-44*k+16*(1-e)),(86,-33*k+16*(1-e)),(104,-15+8*(1-e))])),[0,2.0,2.4,2.0,0],SK['line'],.62)
def brow(p,side,raise_=0.0,worry=1.0):
    M=(lambda P:np.asarray(P,float)) if side>0 else flip; y=431-raise_
    B=M(cr([(748,y+4-9*worry),(778,y-7-5*worry),(816,y-10),(852,y+1+3*worry),(876,y+15+5*worry)])); p.ink(B,[3.6,7.0,6.6,4.4,0],'#3a2c33',.90); p.ink(part(B,.05,.75)-[0,1],[0,2,2,0],'#6d5560',.5)
# ---------- the mouth: closed, a small smile, speaking a little, speaking more, a sigh
def mouth(p,kind='shut'):
    y=646
    if kind in('shut','smile','sad'):
        c={'shut':0,'smile':-6.5,'sad':4.5}[kind]; w=29 if kind!='smile' else 35
        p.fill(cr([(X-w*.62,y+1),(X,y+4),(X+w*.62,y+1),(X+w*.42,y+15),(X,y+19),(X-w*.42,y+15)],12,True),'#e48f8f',.42,4); p.fill(cr([(X-w*.7,y),(X-12,y-7),(X,y-4),(X+12,y-7),(X+w*.7,y),(X,y+3)],12,True),'#d98084',.40,2)
        L=cr([(X-w,y+c),(X-w*.52,y+1.9+c*.10),(X-8,y+1.0),(X,y+2.0),(X+8,y+1.0),(X+w*.52,y+1.9+c*.10),(X+w,y+c)]); p.ink(L,[.8,2.6,2.5,3.1,2.5,2.6,.8],'#7d3b45',.95)
        p.oval(X+2,y+12,11,3.0,'#ffffff',.70,1.5); p.ink(cr([(X-14,y+24),(X,y+27),(X+14,y+24)]),[0,2.4,0],SK['deep'],.60)
    else:
        w,h={'a':(23,15),'o':(14,16),'e':(30,10)}[kind]
        O=cr([(X-w,y-1),(X-w*.45,y-5),(X,y-3.5),(X+w*.45,y-5),(X+w,y-1),(X+w*.72,y+h*.72),(X,y+h),(X-w*.72,y+h*.72)],12,True)
        p.fill(cr([(X-w-3,y-2),(X-w*.45,y-10),(X,y-7),(X+w*.45,y-10),(X+w+3,y-2),(X+w*.78,y+h+4),(X,y+h+9),(X-w*.78,y+h+4)],12,True),'#e08a8c',.55,2.6); p.fill(O,'#5a1f2b')
        p.inside(O,lambda:(p.oval(X,y+h+3,w*.72,h*.58,'#c9626a',1,1.5),p.fill([(X-w,y-6),(X+w,y-6),(X+w*.8,y+h*.18),(X-w*.8,y+h*.18)],'#fbf4f0',.96)))
        p.ink(cr([(X-w-2,y-1),(X-w*.45,y-5),(X,y-3.5),(X+w*.45,y-5),(X+w+2,y-1)]),[1.6,3.4,2.6,3.4,1.6],'#6f2f3a'); p.ink(cr([(X-w*.72,y+h*.72),(X,y+h),(X+w*.72,y+h*.72)]),[.6,2.2,.6],'#8b4650',.8); p.oval(X+2,y+h+5,9,2.2,'#ffffff',.6,1.4); p.ink(cr([(X-12,y+h+14),(X,y+h+17),(X+12,y+h+14)]),[0,2.2,0],SK['deep'],.55)
if __name__=='__main__':
    import cv2
    out=[]
    for a in (dict(),dict(e=.55),dict(e=0),dict(s=.6,m='smile',w=.6),dict(wide=1,m='o',r=9),dict(e=0,s=1,m='smile')):
        p=Pen(1400,1000,1.0); p.c.clear(rgb('#8d95a5')); skin(p); p.ink(R_FACE[:int(len(R_FACE)*.62)],[3.4,3.0,2.6,2.2,0],SK['line']); p.ink(flip(R_FACE)[:int(len(R_FACE)*.62)],[3.4,3.6,3.2,2.6,0],SK['line']); nose(p)
        for sd in(-1,1): eye(p,sd,a.get('e',1),(0,0),a.get('s',0),a.get('wide',0)); brow(p,sd,a.get('r',0),a.get('w',1))
        mouth(p,a.get('m','shut')); out.append(p.array()[200:740,470:930,:3][:,:,::-1])
    cv2.imwrite('out/face.jpg',np.vstack([np.hstack(out[:3]),np.hstack(out[3:])]),[1,92])
