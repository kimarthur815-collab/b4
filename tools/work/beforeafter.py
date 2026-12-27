import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',26,index=1)
S=[cv2.imread('/home/claude/out/물건 1.jpg'),cv2.imread('/home/claude/out/물건 2.jpg')]
def cell(s,r,c): a=S[s][10+r*355:10+r*355+345,10+c*470:10+c*470+460].copy(); return a[0:300,0:460] # without the old name
def fit(a,W,H): h,w=a.shape[:2]; k=max(W/w,H/h); a=cv2.resize(a,(int(w*k+.5),int(h*k+.5)),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); y,x=(a.shape[0]-H)//2,(a.shape[1]-W)//2; return a[y:y+H,x:x+W]
def crop(f,cx=.5,cy=.5,z=1.): a=cv2.imread(f'/tmp/lay/af/{f}.png'); h,w=a.shape[:2]; H=int(h*z); W=int(H*640/417); x=int(np.clip(w*cx-W/2,0,w-W)); y=int(np.clip(h*cy-H/2,0,h-H)); return a[y:y+H,x:x+W]
B=[('소화전',cell(0,1,2),crop('hyd',.42,.5,1)),('비상벨',cell(0,2,0),crop('bell',.47,.5,.95)),('문틀',cell(0,4,1),crop('fr1',.5,.5,1)),('형광등, 환기관',cell(0,5,0),crop('duct',.52,.45,.86)),('셔터 손잡이',cell(1,0,2),crop('gear',.45,.52,.86))]
def sheet(rows,out,W,H,g=10):
    im=Image.new('RGB',(W*2+g*3,(H+g)*len(rows)+g),(18,18,18)); d=ImageDraw.Draw(im)
    for i,(n,a,b) in enumerate(rows):
        y=g+i*(H+g)
        for j,(q,t) in enumerate(((a,n+' 전'),(b,n+' 후'))):
            q=Image.fromarray(cv2.cvtColor(fit(q,W,H),cv2.COLOR_BGR2RGB)); x=g+j*(W+g); im.paste(q,(x,y)); w=d.textlength(t,font=F); d.rectangle((x,y+H-46,x+w+24,y+H),fill=(12,12,12)); d.text((x+12,y+H-42),t,font=F,fill=(240,236,224))
    im.save(out,quality=88); print(out,im.size)
sheet(B,'/home/claude/out/물건 전후.jpg',640,417)
R=lambda D,f:cv2.imread(f'/tmp/lay/{D}/{f}.png')
sheet([(t,R('dk0',f),R('dk2',f)) for f,t in (('01','지하 4층'),('13','지하 3층'),('20','지하 2층'),('33','지하 1층'))],'/home/claude/out/밝기 전후.jpg',640,360)
