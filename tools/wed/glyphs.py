# two syllables that the drawn scene did not need until now, put together from parts of the same typeface: 결 = 경 + the lower part of 얼, 줘 = 워 + the upper part of 줬
import sys; from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen; from fontTools.pens.ttGlyphPen import TTGlyphPen; from fontTools.pens.boundsPen import ControlBoundsPen
D='/home/claude/b4/m/d/novel/'
def contours(gs,name):
    p=DecomposingRecordingPen(gs); gs[name].draw(p); C=[]; c=[]
    for op,a in p.value:
        c.append((op,a))
        if op in('closePath','endPath'): C.append(c); c=[]
    return C
def box(c): P=[q for _,a in c for q in a if q]; x=[q[0] for q in P]; y=[q[1] for q in P]; return min(x),min(y),max(x),max(y)
def move(c,f): return [(op,tuple(f(q) if q else q for q in a)) for op,a in c]
def union(L): B=[box(c) for c in L]; return min(b[0] for b in B),min(b[1] for b in B),max(b[2] for b in B),max(b[3] for b in B)
for f in ('batang','dodum'):
    t=TTFont(D+f+'.woff2'); gs=t.getGlyphSet(); cm=t.getBestCmap(); g=lambda ch:contours(gs,cm[ord(ch)])
    for ch in '경얼워줬주열': 
        if ord(ch) in cm: print(f,ch,[tuple(round(v) for v in box(c)) for c in g(ch)])
    def add(ch,C,like):
        n='uni%04X'%ord(ch); p=TTGlyphPen(None)
        for c in C:
            for op,a in c: getattr(p,op)(*a)
        t['glyf'][n]=p.glyph(); 
        if n not in t.getGlyphOrder(): t.setGlyphOrder(t.getGlyphOrder()+[n])
        t['hmtx'][n]=(t['hmtx'][cm[ord(like)]][0],round(union(C)[0]))
        if 'vmtx' in t: t['vmtx'][n]=t['vmtx'][cm[ord(like)]]
        for s in t['cmap'].tables:
            if s.isUnicode(): s.cmap[ord(ch)]=n
    w,j,k,l=g('워'),g('줬'),g('경'),g('얼')
    top=sorted([c for c in j if box(c)[1]>480],key=lambda c:-box(c)[3])[:1]
    ring=[c for c in w if box(c)[1]>470]; vow=[c for c in w if box(c)[1]<=470]
    add('줘',top+vow,'워')
    up=[c for c in k if box(c)[1]>250]; low=min(l,key=lambda c:box(c)[1]); T=box(low)[3]
    # the stem of the vowel ends above the lower part, as it does in 얼, and the left part closes up a little
    want=min(box(c)[1] for c in l if c is not low and box(c)[2]>700); have=min(box(c)[1] for c in up if box(c)[2]>700); d=want-have; m=T+30
    Y=max(union(up)[3],0); S=.93
    def f2(q):
        x,y=q; y=Y-(Y-y)*S
        if x>600 and y<Y-(Y-have)*S+60: y+=want-(Y-(Y-have)*S)
        return (x,round(y))
    add('결',[move(c,f2) for c in up]+[c for c in l if box(c)[1]<200],'경')
    if len(sys.argv)>1: t.flavor='woff2'; t.save(D+f+'.woff2')
    t.flavor=None; t.save('/tmp/'+f+'.ttf')
