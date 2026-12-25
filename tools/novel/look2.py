# both of her, as they stand in the picture: look2.py out.jpg [eyes brows mouth blush]
import sys
from hair import *
from layers import light,grade,paste
import layers
def whole(st,e='open',b='calm',m='shut',bl=0):
    bk,fr,fl,sh=STYLE[st]; W,H=1400,1720
    def und(p): head(p,lambda:bk(p)); torso(p,lambda:body(p)); head(p,lambda:face_(p,st))
    def ov(p): head(p,lambda:(fr(p),fl(p)))
    U=layers.sheet(und); O=layers.sheet(ov); w=paste(U,O); E,C=light(w); r=grade(U,E,C)
    for f in((lambda p:blush(p),) if bl else ())+(lambda p:brows(p,b),lambda p:eyes(p,e),lambda p:lips(p,m)): r=paste(r,grade(layers.sheet(f),E,C))
    return paste(r,grade(O,E,C))
if __name__=='__main__':
    from PIL import Image
    a=sys.argv[2:]; V=[]
    for st in 'ab':
        r=whole(st,*(a[:3] if a else ()),*( [1] if len(a)>3 else [])); B=Image.open('out/bg2.jpg').convert('RGBA'); s=1.27*1080/1720; X=1920*.535-1400*s/2; Y=-.049*1080; i=Image.fromarray(np.clip(r,0,255).astype(np.uint8),'RGBA').resize((round(1400*s),round(1720*s)),Image.LANCZOS); B.alpha_composite(i,(round(X),0),(0,round(-Y))); V.append(np.array(B.convert('RGB'))[:1080,560:1500])
    cv2.imwrite(sys.argv[1],np.hstack(V)[:,:,::-1],[1,93])
