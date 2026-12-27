# the things of the game on numbered sheets, for somebody who is to say which of them look wrong
from PIL import Image,ImageDraw,ImageFont
import os
O='/tmp/objs/%s.png'; S='/tmp/situ/%s.png'; D='/home/claude/b4/docs/%s.jpg'
L=[('흰 차',O%'kiri10'),('은색 차',O%'kiri86'),('초록 차',O%'milano'),('승합차',O%'shvan'),('덮개 씌운 차',O%'cover'),('소화전',O%'hydrant'),('비상벨',O%'bell'),('소화기',O%'ext'),('사물함',O%'locker'),('비상조명등',O%'ebox'),('볼록거울',O%'cvx'),('CCTV',O%'cam'),('철문',S%'leaf'),('문틀',S%'fr15'),('비상구 표시',O%'exit'),('형광등과 환기관',S%'duct'),('빨간 배관',S%'main'),('전선 받침대',S%'tray'),
('파란 전기함',O%'util'),('배전반',O%'brk0'),('셔터 손잡이',O%'gear'),('엘리베이터',D%'lift'),('초록 유도등',D%'lamps'),('노란 방 벽',S%'pn3'),('휠체어',O%'wheel'),('손수레',O%'truck'),('사다리',O%'ladder'),('쓰레기봉투',O%'bag'),('종이 상자',O%'box'),('플라스틱 상자',O%'crate'),('타이어',O%'tyre'),('미끄럼 표지판',O%'wet'),('바퀴 멈춤턱',S%'stop'),('기계실 배관',S%'ppV'),('기둥',S%'pn1'),('천장',S%'lamp0')]
W,H=460,345; F=lambda s,b=1: ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'%('Black' if b else 'Bold'),s,index=1)
for p in (0,1):
    Q=L[p*18:p*18+18]; im=Image.new('RGB',(3*W+4*10,6*(H+10)+10),(16,17,16)); d=ImageDraw.Draw(im)
    for n,(t,f) in enumerate(Q):
        a=Image.open(f).convert('RGB'); k=max(W/a.width,H/a.height); a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS); x0=(a.width-W)//2; y0=(a.height-H)//2; a=a.crop((x0,y0,x0+W,y0+H)); x=10+(n%3)*(W+10); y=10+(n//3)*(H+10); im.paste(a,(x,y)); s=str(p*18+n+1); w=d.textlength(s,font=F(40)); d.rectangle([x,y,x+w+26,y+56],fill=(227,170,23)); d.text((x+13,y+27),s,font=F(40),fill=(18,17,12),anchor='lm'); tw=d.textlength(t,font=F(26,0)); d.rectangle([x,y+H-42,x+tw+24,y+H],fill=(11,12,11)); d.text((x+12,y+H-22),t,font=F(26,0),fill=(236,233,223),anchor='lm')
    im.save('/home/claude/out/물건 %d.jpg'%(p+1),quality=88); print(im.size)
