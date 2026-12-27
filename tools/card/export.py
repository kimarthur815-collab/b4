# export.py q outdir names... : each figure on its own with what is behind it left open, and the sheet
import sys,os; from build import *
from PIL import Image
q=float(sys.argv[1]); out=sys.argv[2]; os.makedirs(out,exist_ok=True); N=sys.argv[3:]
for n in N:
    if n=='sheet': s=tint(sheet(1600,900)); Image.fromarray((np.clip(s[...,::-1],0,1)*255+np.random.default_rng(1).random(s.shape)).clip(0,255).astype(np.uint8)).save(f'{out}/sheet.png'); continue
    g,a=figure(n,q); X=np.where(a.max(0)>.06)[0]; Y=np.where(a.max(1)>.06)[0]; dx=int(round(g.shape[1]/2-(X[0]+X[-1])/2)); dy=int(590-Y[-1]); M=np.float32([[1,0,dx],[0,1,dy]]); g,a=[cv2.warpAffine(i,M,(i.shape[1],i.shape[0]),flags=cv2.INTER_NEAREST) for i in (g,a)]; print(n,'moved',dx,dy,'height',Y[-1]-Y[0]); c=np.stack([g*.915+.010,g*.905+.012,g*1.0+.018,a],-1); Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8),'RGBA').save(f'{out}/{n}.png')
