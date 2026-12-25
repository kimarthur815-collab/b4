# the newborn: MakeHuman's child, made younger, wrapped in a cloth that a simulation has laid around her
from shoot import *
NEWBORN={'own/asian-female-baby':1,'own/female-baby-averagemuscle-averageweight-minheight':1.}
def shut(V,open_=0.):
    """closes the eyes: the upper lid slides over the eye down to the lower one. the library's own closing is meant for grown eyes"""
    V=V.copy()
    for q,k in(('l','left'),('r','right')):
        E=V[G0[f'joint-{q}-eye'][0].ravel()].mean(0); i,d=target(f'expression/units/asian/eye-{k}-closure'); P=V-E; b=np.unique(G0['body'][0]); low=[v for v in b if abs(P[v,0])<.15 and -.036<P[v,1]<.012 and P[v,2]>.085 and v not in set(i[np.abs(d[:,1])>.03])]
        # the lower edge, as a curve over x
        xs=np.array([P[v,0] for v in low]); ys=np.array([P[v,1] for v in low]); c=np.polyfit(xs,ys,4) if len(low)>8 else [-.03]
        for v,dv in zip(i,d):
            x,y,z=P[v]; r=np.sqrt(y*y+z*z); y2=y+dv[1]*.47*(1-open_); lo=np.polyval(c,np.clip(x,-.12,.12))-.002
            if y>lo: y2=max(y2,lo)
            m=min(1,abs(dv[1])/.09); z2=np.sqrt(max(r*r-y2*y2,1e-6)); z2=max(z2,z)+.006*m; V[v]=E+[x,y2,z*(1-m)+z2*m]
    return V
def newborn(tall=.52,**k): return Man(tall,NEWBORN,limbs=lambda V:shut(younger(V)),**k)
def younger(V):
    """a rounder back of the head, fuller cheeks"""
    V=V.copy(); H_=V[G0['joint-head'][0].ravel()].mean(0) if 'joint-head' in G0 else None; return V
def babyskin(m,k=.90):
    """her skin, and where the first hair grows on her head a dark thin down"""
    s=skin('skin_young_asian_female_bare.jpg',k,.05); s.p.inputs['Roughness'].default_value=.5; at=s.node('ShaderNodeAttribute'); at.attribute_name='down'; old=s.p.inputs['Base Color'].links[0].from_socket; n=s.noise(420,4,.7,.4,(1,.22,1)); w=s.math('MULTIPLY',at.outputs['Fac'],s.ramp(n,.25,.70,.84,1.)); s.grey(s.math('MULTIPLY',old,s.math('SUBTRACT',1.,s.math('MULTIPLY',w,.90)))); s.bump(n,.10,.0008); return s
def down(m,o):
    V=m.V; c=m.X0[AT['Head']]; top=V[np.unique(G0['body'][0]),1].max(); H_=top-c[1]; x=(V[:,0]-c[0])/H_; y=(V[:,1]-c[1])/H_; line=.80-.62*np.clip((.42-x)/.62,0,1)**1.15; w=np.clip((y-line)/.10,0,1); w=w*w*(3-2*w)*(V[:,1]>c[1]-.02); a=o.data.attributes.new('down','FLOAT','POINT'); a.data.foreach_set('value',w.astype(np.float32)); return o
def only(m,keep=('Head','Neck')):
    """the faces of her that are to be seen: the head and the arm that lies outside"""
    k=m.W[:,[AT[b] for b in('Head','Neck','LeftForeArm','LeftForeArm2','LeftHand','LeftF1','LeftF2','LeftF3','LeftT1','LeftT2','LeftT3')]].sum(1)>.5; return ~k
if __name__=='__main__':
    fresh(480,360,12); m=newborn(); a=Actor(m,{'body':skin('skin_young_asian_female_bare.jpg',.95,.05)}); R,h=m.rest(); a.pose(R,h); lamp('AREA',(.6,.8,.5),6,.5,(0,.3,0)); lamp('AREA',(.3,.6,-.8),2,.6,(0,.3,0)); eye((.42,.50,.12),(0,.445,0),60); shot('/home/claude/film/b0.png'); eye((.42,.46,-.28),(0,.445,0),60); shot('/home/claude/film/b1.png')
