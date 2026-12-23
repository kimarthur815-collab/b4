# everything printed that was added later: labels now, papers and signs further down. one sheet of 1024 x 512, the lower half of the plates' picture
import numpy as np,base64,json,io,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,K=1024,512,3; rg=np.random.default_rng(4)
def F(sz,w=700): f=ImageFont.truetype('fonts/kr.ttf',int(sz)); f.set_variation_by_axes([w]); return f
S=Image.new('RGB',(W,H),(120,120,116))
def dirt(im,k=.16,seed=1,edge=.35):
    r=np.random.default_rng(seed); a=np.asarray(im).astype('f4'); h,w=a.shape[:2]; n=np.zeros((h,w),'f4')
    for s,g in((max(h,w)//4,.5),(max(h,w)//10,.3),(max(h,w)//30,.2)): s=max(2,s); q=r.random((h//s+2,w//s+2)).astype('f4'); n+=g*np.asarray(Image.fromarray(q).resize((w,h),Image.BICUBIC))
    y,x=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(x,w-1-x)/w,np.minimum(y,h-1-y)/h); e=np.exp(-e/.05)*edge; m=1-np.clip((n-.42)*2.6,0,1)*k*2-e*.5*n; a*=m[...,None]; a+=r.normal(0,2.2,(h,w,1)); return Image.fromarray(a.clip(0,255).astype('u1'))
def put(im,x,y,w,h): S.paste(im.resize((w,h),Image.LANCZOS),(x,y))
def mid(d,x,y,t,f,c): d.text((x,y),t,font=f,fill=c,anchor='mm')
# the holder of the emergency torch
w,h=96*K,64*K; i=Image.new('RGB',(w,h),(196,30,24)); d=ImageDraw.Draw(i); mid(d,w/2,h*.24,'휴대용',F(h*.20,600),(245,244,238)); mid(d,w/2,h*.53,'비상조명등',F(h*.27,800),(250,249,243)); mid(d,w/2,h*.83,'평상시 사용 금지',F(h*.13,500),(240,225,215)); put(dirt(i,.14,3),0,0,96,64)
# the broom cupboard
i=Image.new('RGB',(w,h),(222,221,212)); d=ImageDraw.Draw(i); d.rectangle((5,5,w-6,h-6),outline=(60,62,60),width=3); mid(d,w/2,h*.40,'청소도구함',F(h*.27,700),(36,38,38)); mid(d,w/2,h*.76,'미화반 외 사용 금지',F(h*.13,500),(70,72,70)); put(dirt(i,.30,5,.6),96,0,96,64)
b=io.BytesIO(); S.save(b,'WEBP',quality=88); json.dump(dict(sheet=base64.b64encode(b.getvalue()).decode()),open('site/d/prints.json','w')); S.crop((0,0,400,130)).resize((1600,520),Image.LANCZOS).save('/tmp/prints.png'); print('bytes',len(b.getvalue()))
