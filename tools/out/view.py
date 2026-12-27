import sys,OpenEXR,numpy as np,cv2
def load(f):
    F=OpenEXR.File(f); c=z=None
    for p in F.parts:
        for n,v in p.channels.items():
            if n.endswith('Combined'): c=v.pixels[...,:3].astype('f4')
            if n.endswith('Depth.Z') or n.endswith('.Z'): z=v.pixels.astype('f4')
    return c,z
HAZE=np.array([.52,.55,.63],'f4')
def haze(c,z,D=430.,az=None): # morning mist: the further away the paler
    k=1-np.exp(-np.minimum(z,1e4)/D); k=np.where(z>900,0,k); h=HAZE if az is None else HAZE*(1-az[...,None])+np.array([.95,.76,.62],'f4')*az[...,None]; return c*(1-k[...,None])+h*k[...,None]
def tone(c,k=1.3): c=np.maximum(c,0)*k; return c*(1+c*.15)/(1+c*.55)
if __name__=='__main__':
    im,z=load(sys.argv[1]); k=float(sys.argv[3]) if len(sys.argv)>3 else 1.3
    if z is not None: im=haze(im,z)
    c=tone(im,k); cv2.imwrite(sys.argv[2],(np.clip(c[...,::-1],0,1)**(1/2.2)*255).astype('u1'),[1,92]); print(im.shape,im.mean((0,1)),np.percentile(im,[5,50,95,99.5]),None if z is None else np.percentile(z,[1,50,99]))
