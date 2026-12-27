# one more layer for the shadows on the floor: wet feet. layer 25 of 'gr'
import json,base64,io,numpy as np,cv2,astc_encoder as ae; from PIL import Image
R='/home/claude/b4/m/'; b64=lambda b:base64.b64encode(b).decode(); g=cv2.imread('/home/claude/work/things/out/feet.png',0); assert g.shape==(512,512); a=np.dstack([g,g,g,np.full_like(g,255)]); size=lambda p:len(open(p,encoding='utf-8').read())
P=json.load(open(R+'x/t1.json')); J=json.load(open(R+'x/1.json')); w0,s0=size(R+'x/t1.json'),size(R+'x/1.json'); f=io.BytesIO(); Image.fromarray(a[...,:3]).save(f,'WEBP',quality=92,method=6); P['gr/25']=b64(f.getvalue()); L=[a]
while max(L[-1].shape[:2])>1: x=L[-1]; L.append(cv2.resize(x,(max(1,x.shape[1]//2),max(1,x.shape[0]//2)),interpolation=cv2.INTER_AREA))
ctx=ae.ASTCContext(ae.ASTCConfig(ae.ASTCProfile.LDR,8,8,1,98.)); sw=ae.ASTCSwizzle.from_str('RGBA'); out=b''
for m in L: hh,ww=m.shape[:2]; out+=ctx.compress(ae.ASTCImage(ae.ASTCType.U8,ww,hh,1,np.ascontiguousarray(m).tobytes()),sw)
J['gr/25']=b64(out); assert len(out)==len(base64.b64decode(J['gr/24'])),(len(out),len(base64.b64decode(J['gr/24'])))
for q,j in (('x/t1.json',P),('x/1.json',J)): json.dump(j,open(R+q,'w'),separators=(',',':'))
S=json.load(open(R+'d/scene.json')); S['tex']['gr']['l']=26; S['total'][0]+=size(R+'x/1.json')-s0; S['total'][1]+=size(R+'x/t1.json')-w0; json.dump(S,open(R+'d/scene.json','w'),separators=(',',':'),ensure_ascii=False); print('feet',len(P['gr/25'])*3//4,len(out),S['total'])
