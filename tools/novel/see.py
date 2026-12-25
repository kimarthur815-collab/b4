import OpenEXR,numpy as np,cv2,sys
def exr(f): c=OpenEXR.File(f).channels(); return next(iter(c.values())).pixels[:,:,:3].astype(np.float32)
def tone(a,ex=1.6,k=.35): b=np.clip(a*ex,0,None); b=b/(1+b*k); return np.clip(np.where(b<.0031308,b*12.92,1.055*np.power(np.maximum(b,1e-6),1/2.4)-.055),0,1)
if __name__=='__main__': cv2.imwrite(sys.argv[2],(tone(exr(sys.argv[1]))*255).astype(np.uint8)[:,:,::-1],[1,92])
