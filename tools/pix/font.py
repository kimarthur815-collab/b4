# the pixel letters: takes from Galmuri (OFL, github.com/quiple/galmuri) only the letters that are used -> m/d/pix.json
# font.py [folder with the .bdf files]   the texts are looked for in m/deal.js, m/duel.js and m/hud.js
import re,sys,json,base64,os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); SRC=sys.argv[1] if len(sys.argv)>1 else 'node_modules/galmuri/dist'
def bdf(path,want):
    out={}; cur=None; rows=None; asc=desc=0
    for l in open(path,encoding='utf-8',errors='replace'):
        l=l.rstrip('\n')
        if l.startswith('FONT_ASCENT'): asc=int(l.split()[1])
        elif l.startswith('FONT_DESCENT'): desc=int(l.split()[1])
        elif l.startswith('ENCODING'): cur=int(l.split()[1])
        elif l.startswith('DWIDTH'): dw=int(l.split()[1])
        elif l.startswith('BBX'): bb=[int(v) for v in l.split()[1:5]]
        elif l.startswith('BITMAP'): rows=[]
        elif l.startswith('ENDCHAR'):
            if chr(cur) in want: out[chr(cur)]=(dw,bb,rows)
            rows=None
        elif rows is not None: rows.append(l)
    return asc,desc,out
def pack(path,want):
    asc,desc,G=bdf(path,want); H=asc+desc; miss=[c for c in want if c not in G]; chars=sorted(G); W=max(max(1,G[c][1][0]+max(0,G[c][1][2])) for c in chars); bits=[]
    for c in chars:
        dw,(w,h,x,y),rows=G[c]; g=[[0]*W for _ in range(H)]
        for r,row in enumerate(rows):
            v=int(row,16); n=len(row)*4
            for i in range(w):
                if v>>(n-1-i)&1:
                    yy=asc-(y+h)+r; xx=i+max(0,x)
                    if 0<=yy<H and xx<W: g[yy][xx]=1
        for r in g: bits+=r
    bits+=[0]*(-len(bits)%8); b=bytes(sum(bits[i+k]<<(7-k) for k in range(8)) for i in range(0,len(bits),8))
    return {'h':H,'w':W,'asc':asc,'chars':''.join(chars),'adv':[G[c][0] for c in chars],'bits':base64.b64encode(b).decode()},miss
if __name__=='__main__':
    T=''.join(open(os.path.join(ROOT,'m',f),encoding='utf-8').read() for f in('deal.js','duel.js','hud.js')); used=set(re.findall('[가-힣ㄱ-ㅎㅏ-ㅣ]',T))|set(chr(i) for i in range(32,127))|set('…·“”‘’×♪♥')
    J={}
    for k,f in(('a','Galmuri11'),('b','Galmuri11-Bold'),('s','Galmuri9')):
        J[k],miss=pack(os.path.join(SRC,f+'.bdf'),used); print(k,f,len(J[k]['chars']),'letters',J[k]['w'],'x',J[k]['h'],'missing',''.join(miss) or '-')
    json.dump(J,open(os.path.join(ROOT,'m','d','pix.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(os.path.getsize(os.path.join(ROOT,'m','d','pix.json')),'bytes')
