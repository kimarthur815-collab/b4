# every printed thing down here, drawn once: labels, notices, plates, stripes
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,cv2,json
S=2048; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); C={}
def F(sz,w=700): f=ImageFont.truetype('fonts/kr.ttf',sz); f.set_variation_by_axes([w]); return f
def cell(n,x,y,w,h,bg=None):
    C[n]=(x,y,w,h)
    if bg: d.rectangle((x,y,x+w-1,y+h-1),fill=bg)
def mid(t,cx,cy,sz,col,w=700,sx=1.):
    f=F(sz,w); b=f.getbbox(t); q=Image.new('L',(b[2]-b[0]+4,b[3]-b[1]+4)); ImageDraw.Draw(q).text((2-b[0],2-b[1]),t,font=f,fill=255); q=q.resize((max(1,int(q.width*sx)),q.height),Image.LANCZOS); im.paste(Image.new('RGBA',q.size,col),(int(cx-q.width/2),int(cy-q.height/2)),q)
G=(24,58,46,255); W=(236,236,228,255); K=(22,22,22,255); Y=(232,176,20,255); Rr=(176,22,18,255)
rows='가나다라'
for j in range(4):
    for i in range(7): x,y=i*224,j*224; cell(f'c{i}{j}',x,y,224,224); mid('B4',x+112,y+66,112,G,900); mid(f'{rows[j]}-{i+1:02d}',x+112,y+168,72,G,800)
# stripes for guards and stops
cell('haz',1600,0,192,192); a=np.zeros((192,192,4),'u1'); yy,xx=np.mgrid[0:192,0:192]; m=((xx+yy)//48)%2==0; a[m]=(226,170,18,255); a[~m]=(26,26,25,255); im.paste(Image.fromarray(a),(1600,0))
cell('exit',1600,200,384,192,(18,120,62,255)); mid('비상구',1600+262,200+66,78,(240,255,244,255),800); mid('EXIT',1600+262,200+140,50,(240,255,244,255),700)
gx,gy=1600+78,200+96; L=(240,255,244,255) # running figure
d.ellipse((gx-2,gy-72,gx+28,gy-42),fill=L); d.line((gx+6,gy-36,gx-12,gy+14),fill=L,width=24); d.line((gx+4,gy-26,gx+42,gy-6),fill=L,width=11); d.line((gx-2,gy-26,gx-36,gy-12),fill=L,width=11); d.line((gx-12,gy+12,gx+20,gy+36,gx+14,gy+74),fill=L,width=14,joint='curve'); d.line((gx-14,gy+12,gx-26,gy+46,gx-58,gy+54),fill=L,width=14,joint='curve')
cell('hyd',1600,400,256,128); mid('소화전',1728,440,66,W,800); mid('FIRE HYDRANT',1728,500,30,W,700)
cell('sos',1864,400,160,160,Y); mid('비상벨',1944,440,48,K,900); mid('SOS',1944,508,64,Rr,900)
cell('mach',0,904,448,176,(208,208,202,255)); mid('기계실',224,960,92,K,800); mid('관계자 외 출입금지',224,1042,40,Rr,800)
cell('lift',456,904,512,144,(232,232,226,255)); mid('엘리베이터',712,956,76,G,800); mid('ELEVATOR',712,1018,34,G,600)
cell('cctv',976,904,256,176,(238,238,232,255)); mid('CCTV',1104,952,72,(20,48,120,255),900); mid('24시간 녹화중',1104,1032,36,K,700)
cell('led',1240,904,192,96,(8,6,6,255)); mid('B4',1336,950,84,(255,46,20,255),700)
cell('led2',1440,904,256,96,(8,6,6,255)); mid('점검중',1568,950,66,(255,60,20,255),700)
cell('fl',1704,904,320,176,(24,58,46,255)); mid('지하 4층',1864,960,84,W,800); mid('B4  PARKING',1864,1042,38,W,600)
# plates, sample style numbers
for k,t in enumerate(('12가 3456','34나 5678','56다 7890','123가 4568','78라 9012','90마 1234')):
    x=(k%3)*420; y=1096+(k//3)*104; cell(f'p{k}',x,y,412,96,(222,224,220,255)); d.rounded_rectangle((x+3,y+3,x+408,y+92),10,outline=(60,62,64,255),width=3); mid(t,x+206,y+48,70,K,700,.93)
# papers
def paper(n,x,y,w,h,title,lines,bg=(228,225,212,255),tc=K,ts=44,ls=22):
    cell(n,x,y,w,h,bg); mid(title,x+w/2,y+46,ts,tc,900); yy=y+104
    for l in lines: f=F(ls,500); d.text((x+26,yy),l,font=f,fill=(34,34,36,255)); yy+=int(ls*1.75)
paper('n1',0,1312,360,500,'안 내 문',['지하 4층은 현재','사용하지 않습니다.','','주차된 차량은 빠른 시일 내에','이동해 주시기 바랍니다.','','야간에는 출입을 삼가 주세요.','','                      관리사무소'],ls=24)
paper('n2',368,1312,360,500,'누수 공사 안내',['공사 구간 : 지하 4층 전체','공사 기간 : 미정','','조명이 불안정할 수 있으니','보행에 주의하시기 바랍니다.','','문의 : 관리사무소','','                      관리사무소'],ls=24)
paper('n3',736,1312,360,500,'찾습니다',['','','','','','','','지하주차장에서 마지막으로','보았습니다.'],bg=(236,234,226,255),tc=Rr,ts=58,ls=24)
q=Image.new('L',(220,210),150); qd=ImageDraw.Draw(q); qd.rectangle((0,0,220,210),fill=172); qd.ellipse((58,22,162,150),fill=52); qd.ellipse((74,40,146,136),fill=128); qd.rectangle((40,152,180,210),fill=70); q=q.filter(ImageFilter.GaussianBlur(9)); n=np.array(q).astype('f4')+np.random.default_rng(2).normal(0,13,(210,220)); im.paste(Image.fromarray(n.clip(0,255).astype('u1')).convert('RGBA'),(736+70,1312+92))   # a worn copy, no face left
cell('btn',1104,1312,128,256,(150,152,152,255)); d.ellipse((1104+34,1312+40,1104+94,1312+100),fill=(210,212,208,255),outline=(60,60,60,255),width=4); d.polygon([(1168,1354),(1150,1384),(1186,1384)],fill=(230,120,20,255)); mid('비상통화',1168,1312+200,26,K,700)
cell('max',1240,1312,256,256,(0,0,0,0)); d.ellipse((1244,1316,1492,1564),fill=(230,230,224,255),outline=Rr,width=30); mid('10',1368,1440,128,K,900)
cell('low',1504,1312,512,128,Y); mid('높이제한 2.3m',1760,1376,72,K,900)
cell('grate',1504,1448,128,128,(12,12,12,255)); [d.rectangle((1504+k,1448,1504+k+7,1576),fill=(96,98,96,255)) for k in range(4,128,18)]; d.rectangle((1504,1448,1632,1454),fill=(96,98,96,255)); d.rectangle((1504,1568,1632,1576),fill=(96,98,96,255))
cell('white',1640,1448,64,64,(255,255,255,255)); cell('tape',1712,1448,256,64,(214,208,190,255))
# more floor names and a few things nobody painted on purpose: two rows at the foot of the page
for k,t in enumerate(['B5','B6','B7','B8','B9','B10','B11','B12','B13','B0','B44','B-4','B?','4B','B','','','']):
    if t: x,y=(k%9)*224,1824+(k//9)*112; cell(f'f{k}',x,y,224,112); mid(t,x+112,y+58,112 if len(t)<3 else 96,G,900)
for k,t in enumerate(['뒤','돌아가','여기','봤어','너','가지마','나','또왔네']):
    x,y=1264+(k%3)*224,1096+(k//3)*0; 
    x,y=[(6*224,1936),(7*224,1936),(8*224,1936),(1280,1096),(1504,1096),(1728,1096),(1280,1208),(1504,1208)][k]; cell(f'w{k}',x,y,224,104 if y<1300 else 112); mid(t,x+112,y+54,72,G,800)
# age: paper stains, scratches, faded print
b=np.array(im).astype('f4'); r=np.random.default_rng(6); n1=cv2.resize(r.random((40,40)).astype('f4'),(S,S),interpolation=cv2.INTER_CUBIC); n2=cv2.resize(r.random((260,260)).astype('f4'),(S,S),interpolation=cv2.INTER_CUBIC); n3=cv2.GaussianBlur(r.normal(0,1,(S,S)).astype('f4'),(0,0),1.); b[...,:3]*=(1-.20*np.clip(n1*1.4-.3,0,1)-.12*n2+n3*.10)[...,None]; b[...,:3]*=np.array([1,.985,.95]); a=b[...,3]; lab=np.zeros((S,S),bool); lab[:900,:1600]=1; lab[400:528,1600:1856]=1; lab[1816:2048,:]=1; lab[1092:1312,1264:]=1; a[lab]*=(cv2.GaussianBlur(((n2*.55+n1*.35+n3*.9*.25+.02)<.66).astype('f4'),(0,0),.8))[lab]; b[...,3]=a
b[...,:3]=np.where(b[...,3:]<8,np.array(G[:3]),b[...,:3]); cv2.imwrite('t/o1.png',b.clip(0,255).round().astype('u1')[...,[2,1,0,3]]); json.dump(C,open('cells.json','w')); v=b.clip(0,255); w=v[...,:3]*(v[...,3:]/255)+130*(1-v[...,3:]/255); cv2.imwrite('z1.jpg',cv2.resize(w[...,::-1].astype('u1'),(1300,1300),interpolation=cv2.INTER_AREA))
