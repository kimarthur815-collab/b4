# the typeface, cut to what the game says (a), and the other common syllables (b), which a browser only fetches when a new text needs them
import re,glob,subprocess,sys,os,json
from fontTools.ttLib import TTFont
from fontTools import subset
R='/home/claude/b4-no-exit/'; B='fonts/node_modules/@fontsource/gothic-a1/files/gothic-a1-'; O='ui/'
txt=''.join(open(f,encoding='utf8').read() for f in glob.glob(R+'m/*.js')+[R+'index.html'] if not f.endswith(('novel.js','deal.js','duel.js','hud.js'))); used=set(re.findall('[가-힣ㄱ-ㅣ]',txt))
# everything recorded voices say, too
for f in ('calls','lift'): 
    j=json.load(open(R+f'm/d/{f}.json')); used|=set(re.findall('[가-힣]',json.dumps({k:(v.get('c') if isinstance(v,dict) else '') for k,v in j.items()},ensure_ascii=False)))
extra=set('이어하기새로시작조작미로번호소리켬끔계속처음화면으로돌아가기출처불러오는중지하층지상탈출분째붙잡힌횟수가장빠른기록보내기넣지움멈춤메뉴폰옆돌려주세요잠시손전등스페이스길게누르거절받끊자동차모델색과재질고쳐썼음발걸문괴물목소리글꼴표면물건사진그림설정닫친구같은숫판')
used|=extra
ks=set(); 
for a in range(0xb0,0xc9):
    for b in range(0xa1,0xff):
        try: ks.add(bytes([a,b]).decode('euc-kr'))
        except Exception: pass
print('used',len(used),'ks',len(ks),'used outside ks',''.join(sorted(used-ks)))
def cut(src,chars,out):
    o=subset.Options(); o.flavor='woff2'; o.layout_features=['kern','palt','halt','ccmp','locl','mark','mkmk','tnum','lnum']; o.hinting=False; o.desubroutinize=True; o.notdef_outline=True; o.name_IDs=[0,1,2,3,4,5,6,13,14]
    f=TTFont(src); have=f.getBestCmap(); miss=[c for c in chars if ord(c) not in have]; s=subset.Subsetter(o); s.populate(unicodes=[ord(c) for c in chars if ord(c) in have]); s.subset(f); f.flavor='woff2'; f.save(out); print(out,os.path.getsize(out)//1024,'KB','missing',''.join(sorted(miss))[:80]); return [c for c in chars if ord(c) in have]
def ranges(chars):
    L=sorted(ord(c) for c in chars); r=[]; 
    for c in L:
        if r and c==r[-1][1]+1: r[-1][1]=c
        else: r.append([c,c])
    return ','.join(f'U+{a:X}' if a==b else f'U+{a:X}-{b:X}' for a,b in r)
latin=''.join(chr(c) for c in range(32,127))+'·…–—‘’“”′″×÷°©®▲▼△▽←→↑↓●○■□%'
for w in (500,700):
    cut(B+f'latin-{w}-normal.woff2',latin,O+f'g{w}l.woff2'); cut(B+f'korean-{w}-normal.woff2',sorted(used)+list('…·“”‘’'),O+f'g{w}a.woff2'); cut(B+f'korean-{w}-normal.woff2',sorted(ks-used),O+f'g{w}b.woff2')
open('ui/ranges.json','w').write(json.dumps({'a':ranges(used),'b':ranges(ks-used)}))
print(len(ranges(used)),len(ranges(ks-used)))
