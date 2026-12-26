# the cards, the little signs, his glove, his radio: everything that is a drawn point -> m/d/pix.png + m/d/pixmap.json (for the page over the picture), m/d/cards.webp (for what flies about in the picture)
# the faces in src/ were taken in the game itself by bust.py: everybody alone, on magenta. cards.py [folder with the .bdf files]
import os,sys,json,math,numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from font import bdf
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); BDF=sys.argv[1] if len(sys.argv)>1 else 'node_modules/galmuri/dist'
INK=['#09090b','#201f22','#3d3b3e','#676463','#98948c','#c6c1b3','#efe9d9']; RED=['#2c080a','#7c1214','#d62a20','#ff7a5e']; C=[tuple(int(h[i:i+2],16) for i in(1,3,5))+(255,) for h in INK+RED]; NONE=(0,0,0,0)
KEY={**{str(i):C[i] for i in range(7)},'a':C[7],'b':C[8],'c':C[9],'d':C[10],'.':NONE,' ':NONE}
class Pix:
    def __init__(s,w,h,c=None): s.w,s.h=w,h; s.a=np.zeros((h,w,4),np.uint8); s.a[:]=NONE if c is None else col(c)
    def set(s,x,y,c):
        if 0<=x<s.w and 0<=y<s.h and c is not None: s.a[y,x]=col(c)
    def rect(s,x,y,w,h,c):
        for j in range(y,y+h):
            for i in range(x,x+w): s.set(i,j,c)
    def disc(s,cx,cy,r,c):
        for j in range(int(cy-r)-1,int(cy+r)+2):
            for i in range(int(cx-r)-1,int(cx+r)+2):
                if (i-cx)**2+(j-cy)**2<=r*r: s.set(i,j,c)
    def line(s,x0,y0,x1,y1,c):
        n=max(abs(x1-x0),abs(y1-y0),1)
        for k in range(int(n)+1): s.set(round(x0+(x1-x0)*k/n),round(y0+(y1-y0)*k/n),c)
    def put(s,o,x,y):
        for j in range(o.h):
            for i in range(o.w):
                if o.a[j,i,3] and 0<=x+i<s.w and 0<=y+j<s.h: s.a[y+j,x+i]=o.a[j,i]
    def edge(s,c=0):
        m=s.a[:,:,3]>0; p=np.pad(m,1); n=p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]; s.a[m&~n]=col(c)
    def cut(s,r):  # round the corners by whole points
        for i in range(r):
            for j in range(r):
                if (r-i-.5)**2+(r-j-.5)**2>r*r:
                    for x,y in((i,j),(s.w-1-i,j),(i,s.h-1-j),(s.w-1-i,s.h-1-j)): s.a[y,x]=NONE
    def text(s,k,t,x,y,c,mid=False,out=None):
        asc,G=FONT[k]
        if mid: x-=sum(G[q][0] for q in t if q in G)//2
        for q in t:
            dw,(w,h,ox,oy),rows=G[q]
            for r,row in enumerate(rows):
                v=int(row,16); n=len(row)*4
                for i in range(w):
                    if v>>(n-1-i)&1: s.set(x+ox+i,y+asc-(oy+h)+r,c)
            x+=dw
        return x
def col(c): return c if isinstance(c,tuple) else C[c] if isinstance(c,int) else KEY[c]
def art(t):
    L=[l for l in t.strip('\n').split('\n')]; w=max(map(len,L)); p=Pix(w,len(L))
    for y,l in enumerate(L):
        for x,q in enumerate(l): p.a[y,x]=KEY[q]
    return p
WORDS='경비원긴 사람기는 것젖은 여자복서도박꾼주차권지하층꽝나B4번호0123456789-:'
FONT={k:(lambda r:(r[0],r[2]))(bdf(os.path.join(BDF,f+'.bdf'),set(WORDS))) for k,f in(('a','Galmuri11'),('b','Galmuri11-Bold'),('s','Galmuri9'))}
SIGN={'guard':'''
.........c.
..000..c...
.00600....c
0066600.c..
0006000....
.0000000.c.
..000000...
....00000..
.....00000.
......0000.
.......00..''','long':'''
...........
...00000...
.000...000.
00..000..00
0..00c00..0
0..0ccc0..0
0..00c00..0
00..000..00
.000...000.
...00000...
...........''','crawler':'''
...........
...........
0.........0
00.......00
.000...000.
0..00000..0
.0..0.0..0.
...0...0...
...0...0...
...........
...........''','woman':'''
.....0.....
.....0.....
....000....
....000....
...00000...
..0060000..
..0600000..
.006000000.
.000000000.
..0000000..
....000....''','boxer':'''
...cccccc..
..cccccccc.
.cccccccccc
.cdcccccccc
.cdccccccc.
.ccccc.ccc.
.cccccc.cc.
..cccccccc.
..00000000.
..06666660.
..00000000.''','man':'''
.....0.....
....000....
...00000...
..0000000..
.000000000.
00000000000
00000000000
.0000.0000.
..00.0.00..
.....0.....
...00000...''','me':'''
.....00....
..00.00.00.
..00.00.00.
..00.00.00.
0.00.00.00.
0000000000.
.000000000.
.00000000..
..0000000..
...00000...
...00000...'''}
GLOVE='''
....00000000000.....
....01111111110.....
....01112111110.....
....01112111110.....
....01112111110.....
....00000000000.....
.....066666660......
.....055555550......
.....000000000......
....06666666660.....
...0666666666660....
..066666666666660...
..0666066606660660..
.06666066606660660..
.066660666066606660.
0666660666066606660.
06666666666666666660
06660666666666666660
06600666666666666650
0660066066606660650.
0650066066606660650.
050.06605660566050..
.0..0660.00..00.0...
....0660............
....0660............
....0660............
....0660............
....0650............
.....00.............'''
HAND='''
.00...........
0660..........
0660..........
0660..........
06660.000.....
.0660066000...
.066606606600.
0066660660660.
06066666666660
06606666666660
.0666666666660
.0066066066660
..066066066600
...0660660660.
...0066666600.
....00000000..
....0cccccc0..
....00000000..'''
# ---------- what is behind a face: his own pattern, in the darkest reds
def ground(k,w,h):
    p=Pix(w,h,7 if k!='man' else 0); cx,cy=w/2-.5,h*.40
    for y in range(h):
        for x in range(w):
            a=math.atan2(y-cy,x-cx); r=math.hypot(x-cx,y-cy); on=False
            if k=='guard': on=int((r+1)//6)%2==0                       # rings of light
            elif k=='long': on=(x//5)%2==0                             # a long corridor
            elif k=='crawler': row=y//8; on=not(y%8==0 or (x+(row%2)*8)%16==0)  # bricks
            elif k=='woman': on=(x+y*2+((x*7+3)%5)*0)%9<2 or (x*3+y*5)%23==0    # rain
            elif k=='man': on=((x//7)+(y//10))%2==0 if False else (abs((x%16)-8)*1.0/8+abs((y%22)-11)*1.0/11)<=1  # a fool's coat
            if on: p.a[y,x]=C[8] if k!='man' else C[7]
    if k=='boxer':                                                     # the ropes of a ring, and the lamps above it
        p=Pix(w,h,1); B=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5]
        for y in range(h):
            for x in range(w):
                if (1-y/h*1.5)*16>B[(x&3)+((y&3)<<2)]: p.a[y,x]=C[2]
        for i,y in enumerate((22,38,54)): p.rect(0,y,w,4,0); p.rect(0,y,w,3,5); p.rect(0,y+2,w,1,3)
    if k=='woman':
        q=Pix(w,h,7)
        for n in range(60):
            x,y=(n*37)%(w+20)-4,(n*53)%h; L=5+n%5
            for t in range(L): q.set(x-t//3,y+t,8)
        p=q
    return p
def face(k):
    m=np.array(Image.open(os.path.join(HERE,'src',k+'.png')).convert('RGB')).astype(int); on=~((m[:,:,0]>240)&(m[:,:,1]<20)&(m[:,:,2]>240)); a=np.zeros(m.shape[:2]+(4,),np.uint8); a[:,:,:3]=m; a[:,:,3]=on*255; p=Pix(1,1); p.a=a; p.h,p.w=m.shape[:2]; return p
AT={'guard':(0,0),'long':(-3,-3),'crawler':(0,2),'woman':(-2,0),'boxer':(-3,-6),'man':(10,-2)}; NAME={'guard':'경비원','long':'긴 사람','crawler':'기는 것','woman':'젖은 여자','boxer':'복서','man':'도박꾼'}
W,H=70,102; WW,WH=60,74
def window(k,w=WW,h=WH):
    f=face(k); g=ground(k,w,h); dx,dy=AT[k]; x0=f.w//2-w//2+dx; y0=dy
    # a dark line around him, so that he stands out of the pattern
    on=np.zeros((h+2,w+2),bool)
    for y in range(h):
        for x in range(w):
            i,j=x+x0,y+y0
            if 0<=i<f.w and 0<=j<f.h and f.a[j,i,3]: on[y+1,x+1]=True
            elif j>=f.h and 0<=i<f.w and f.a[f.h-1,i,3]: on[y+1,x+1]=True
    fat=on.copy()
    for a in(-1,0,1):
        for b in(-1,0,1): fat|=np.roll(np.roll(on,a,0),b,1)
    for y in range(h):
        for x in range(w):
            if fat[y+1,x+1]: g.a[y,x]=C[0]
            i,j=x+x0,min(y+y0,f.h-1)
            if on[y+1,x+1] and j>=0: g.a[y,x]=f.a[j,i]
    return g
def card(k):
    p=Pix(W,H,6); p.cut(4); p.edge(0); p.rect(4,4,WW+2,WH+2,0); p.put(window(k),5,5); p.rect(4,4,15,15,0); p.rect(4,4,14,14,6); p.put(art(SIGN[k]),5,5); p.text('b',NAME[k],W//2,81,0,True); 
    for x in range(8,W-8,2): p.set(x,H-4,4)
    return p
def back():
    p=Pix(W,H,6); p.cut(4); p.edge(0); p.rect(4,4,W-8,H-8,8)
    for y in range(4,H-4):
        for x in range(4,W-4):
            if (x+y)%8==0 or (x-y)%8==0: p.a[y,x]=C[9]
            elif (x+y)%8==4 and (x-y)%8==4: p.a[y,x]=C[10]
    for i in(4,): 
        for x in range(4,W-4): p.set(x,4,0); p.set(x,H-5,0)
        for y in range(4,H-4): p.set(4,y,0); p.set(W-5,y,0)
    # his smile
    p.disc(W/2-.5,H/2-.5,21,0); p.disc(W/2-.5,H/2-.5,19,6); p.disc(W/2-.5,H/2-.5,18,0)
    cx,cy=W//2,H//2
    for x in range(-14,14):
        u=x/14; top=int(-3+7*u*u*-1+2); bot=int(9-9*u*u)
        for y in range(int(-1-4*u*u*-1)-4,bot): p.set(cx+x,cy+y-1,6)
    for x in range(-12,13,4):
        for y in range(-6,10):
            if tuple(p.a[cy+y,cx+x])==C[6]: p.set(cx+x,cy+y,0)
    for x in range(-13,13):
        u=x/14; p.set(cx+x,cy+int(2-2*u*u),0)
    for q in(-1,1): p.disc(cx+q*8-.5,cy-10,3,6); p.set(cx+q*8,cy-10,0); p.set(cx+q*8-1,cy-10,0)
    return p
def radio():
    p=Pix(84,54,2); p.cut(5); p.rect(0,0,84,2,3); p.cut(5); p.edge(0); p.disc(23,29,20,0); p.disc(23,29,18,1)
    for y in range(-17,18,3):
        for x in range(-17,18,3):
            if x*x+y*y<250: p.rect(23+x,29+y,2,2,4)
    p.rect(47,8,32,15,0); p.rect(48,9,30,13,6)
    for i in range(0,28,3): p.rect(49+i,10,1,4 if i%9==0 else 2,0)
    p.rect(66,9,1,13,9); p.rect(50,17,24,1,4)
    for x in(54,71): p.disc(x,38,7,0); p.disc(x,38,6,4); p.disc(x-1,37,4,5); p.rect(x,32,1,5,0)
    p.rect(8,3,30,3,1); return p
def ticket():
    p=Pix(92,44,6)
    for y in range(3,44,6):
        for x in(0,91): p.disc(x,y,1.6,NONE)
    p.edge(0); p.text('b','주차권',8,4,0); p.text('a','B4',46,4,9); p.rect(8,19,50,1,4); p.text('s','지하 4층',8,22,0); p.text('s','486-1673',8,32,3); x=66
    for i,w in enumerate([2,1,1,3,1,2,1,1,2,1]):
        if i%2==0: p.rect(x,6,w,32,0)
        x+=w+(0 if i%2 else 0)
        if i%2==1: pass
    return p
def coin(t):
    p=Pix(34,34); p.disc(16.5,16.5,16.4,0); p.disc(16.5,16.5,15,5); p.disc(16.5,16.5,12.6,3); p.disc(16.5,16.5,11.6,4)
    if t: p.text('b','꽝',17,9,0,True)
    else: p.put(art(SIGN['man']),11,11)
    return p
def scrap(i):
    p=Pix(17,17); rnd=np.random.RandomState(i+3); a=np.sort(rnd.uniform(0,2*math.pi,6)); r=rnd.uniform(5,8.4,6)
    for y in range(17):
        for x in range(17):
            t=math.atan2(y-8,x-8)%(2*math.pi); j=np.searchsorted(a,t)%6; q=(t-a[j-1])%(2*math.pi)/max(1e-3,(a[j]-a[j-1])%(2*math.pi)); 
            if math.hypot(x-8,y-8)<r[j-1]*(1-q)+r[j]*q: p.a[y,x]=C[[6,9,5,8][i]]
    return p
def note():
    p=Pix(50,36,5); p.rect(1,1,48,34,6); p.edge(0); p.line(1,1,25,18,4); p.line(48,1,25,18,4); h=art('''
.cc.cc.
ccccccc
cdccccc
.ccccc.
..ccc..
...c...'''); p.put(h,22,15); return p
if __name__=='__main__':
    # the page
    P={**{'c_'+k:card(k) for k in NAME},'c_back':back(),'glove':art(GLOVE),'hand':art(HAND),'coin0':coin(0),'coin1':coin(1),**{'i_'+k:art(v) for k,v in SIGN.items()}}
    x=y=0; row=0; wide=512; M={}; L=[]
    for n,p in sorted(P.items(),key=lambda q:-q[1].h):
        if x+p.w>wide: x=0; y+=row+1; row=0
        M[n]=[x,y,p.w,p.h]; L.append((p,x,y)); x+=p.w+1; row=max(row,p.h)
    S=Pix(wide,y+row)
    for p,a,b in L: S.a[b:b+p.h,a:a+p.w]=p.a
    im=Image.fromarray(S.a,'RGBA'); im.save(os.path.join(ROOT,'m/d/pix.png'),optimize=True); json.dump(M,open(os.path.join(ROOT,'m/d/pixmap.json'),'w'),separators=(',',':'))
    # and what flies: four points for every one, so that they stay square when they turn
    A=np.zeros((1024,2048,4),np.uint8); T={}
    def lay(n,p,x,y,k=4): q=p.a.repeat(k,0).repeat(k,1); A[y:y+q.shape[0],x:x+q.shape[1]]=q; T[n]=[x,y,q.shape[1],q.shape[0]]
    for i,k in enumerate(['guard','long','crawler','woman','boxer']): lay(k,P['c_'+k],i*284,0)
    lay('back',P['c_back'],5*284,0); lay('joker',P['c_man'],6*284,0); lay('front',radio(),0,412); lay('ticket',ticket(),340,412); lay('stub',P['c_back'] if False else ticket(),340,592); lay('head',coin(0),712,412); lay('tail',coin(1),852,412); lay('note',note(),992,412)
    for i in range(4): lay('bit%d'%i,scrap(i),1200+i*72,412)
    side=Pix(24,54,1); side.rect(0,0,24,2,2); side.edge(0); lay('side',side,0,632); top=Pix(84,24,2); top.edge(0); top.rect(30,9,24,5,1); lay('top',top,100,632)
    # colour goes on a little beyond the edges, otherwise they get dark rims from far away
    im=Image.fromarray(A,'RGBA'); im.save(os.path.join(ROOT,'m/d/cards.webp'),lossless=True,quality=100,method=6,exact=True); print(json.dumps(T)); print(os.path.getsize(os.path.join(ROOT,'m/d/pix.png')),os.path.getsize(os.path.join(ROOT,'m/d/cards.webp')))
    # to look at
    V=Pix(7*74+60,110,1); 
    for i,k in enumerate(['guard','long','crawler','woman','boxer','man']): V.put(P['c_'+k],2+i*74,4)
    V.put(P['c_back'],2+6*74,4); V.put(P['glove'],7*74+4,4)
    for i,k in enumerate(SIGN): V.rect(7*74+4+(i%3)*17,40+(i//3)*17,15,15,6); V.put(art(SIGN[k]),7*74+6+(i%3)*17,42+(i//3)*17)
    Image.fromarray(V.a,'RGBA').resize((V.w*3,V.h*3),0).save('/tmp/cards_look.png')
