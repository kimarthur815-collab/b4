# his picture sheets: phone format and ordinary copies
import json,base64,io,cv2,numpy as np,astc_encoder as ae,sys; from PIL import Image
R='/home/claude/b4-no-exit/m/'; D='/home/claude/work/mon/bk/'
def astc(im,q=90.):
    r=bytearray(); x=im; ctx=ae.ASTCContext(ae.ASTCConfig(ae.ASTCProfile.LDR,6,6,1,q)); sw=ae.ASTCSwizzle.from_str('RGBA')
    while True:
        h,w=x.shape[:2]; r+=ctx.compress(ae.ASTCImage(ae.ASTCType.U8,w,h,1,np.ascontiguousarray(x).tobytes()),sw)
        if w==1: return bytes(r)
        x=cv2.resize(x,(w//2,h//2),interpolation=cv2.INTER_AREA)
def webp(im,q): f=io.BytesIO(); Image.fromarray(im,'RGBA').save(f,'WEBP',quality=q,method=6,exact=True,alpha_quality=88); return f.getvalue()
b=lambda x:base64.b64encode(x).decode(); m,first,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; A={}; W={}
for p in range(int(sys.argv[4]) if len(sys.argv)>4 else 2):
    for k,s,q in(('mon','c',88),('mon2','n',90)): im=cv2.cvtColor(cv2.imread(f'{D}{m}_{p}_{s}.png',-1),cv2.COLOR_BGRA2RGBA); A[f'{k}/{first+p}']=b(astc(im)); W[f'{k}/{first+p}']=b(webp(im,q))
json.dump(A,open(f'{R}x/m{out}.json','w')); json.dump(W,open(f'{R}x/tm{out}.json','w')); print({k:len(v)//1024 for k,v in A.items()},{k:len(v)//1024 for k,v in W.items()})
