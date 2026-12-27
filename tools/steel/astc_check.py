# unpacks what the telephone gets and lays it beside what the computer gets
import json,base64,io,numpy as np,cv2,texture2ddecoder as td; from PIL import Image
R='/home/claude/b4/m/x/'; J1=json.load(open(R+'1.json')); J2=json.load(open(R+'22.json')); P=json.load(open(R+'t2.json')); O=json.load(open('/tmp/x_before/22.json')); O1=json.load(open('/tmp/x_before/1.json'))
def dec(b,w,h,B): a=np.frombuffer(td.decode_astc(b,w,h,B,B),np.uint8).reshape(h,w,4); return a
for k,S,B in (('ob/3',2048,6),('ob/4',2048,6),('obn/3',1024,8),('obn/4',1024,8)):
    b0=base64.b64decode(J2[k]); a=dec(b0,S,S,B); w=cv2.cvtColor(np.array(Image.open(io.BytesIO(base64.b64decode(P[k]))).convert('RGBA')),cv2.COLOR_RGBA2BGRA); old=dec(base64.b64decode(O[k]),S,S,B); x0,y0=(S*3//4,S*3//4) if k.endswith('3') else (S//2,S*3//4); d=np.abs(a[...,:3].astype(int)-w[...,:3]).mean(2); same=np.abs(a.astype(int)-old).max(2); out=np.ones((S,S),bool); out[y0-6:,x0-6:]=False; print(k,'new part differs from the computer copy by',d[y0:,x0:].mean().round(2),'| rest changed:',int((same[out]>0).sum()))
    s=base64.b64decode(J1[k]); W=S//2; n=((W+B-1)//B)**2*16; m=dec(s[:n],W,W,B); ww=cv2.resize(w,(W,W),interpolation=cv2.INTER_AREA); print('   half size differs by',np.abs(m[y0//2:,x0//2:,:3].astype(int)-ww[y0//2:,x0//2:,:3]).mean().round(2))
    if k=='ob/3': cv2.imwrite('/tmp/lay/astc3.png',a[y0:,x0:,:3]); print('   alpha of the chips',a[1974:2028,1538:2042,3].mean().round(1))
