# more_glyphs.py letters fonts : these letters into the two typefaces of the drawn scene, nothing else in them is touched. fonts: node_modules/@fontsource (gowun-batang and gowun-dodum 5.3.1)
import sys,glob,os
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.merge import Merger
D=os.path.dirname(os.path.abspath(__file__))+'/../../m/d/novel/'; L=sys.argv[1]
for out,pk,w in(('batang','gowun-batang',700),('dodum','gowun-dodum',400)):
    old=TTFont(D+out+'.woff2'); need=[c for c in L if ord(c) not in old.getBestCmap()]; P=['/tmp/old.ttf']; old.flavor=None; old.save(P[0])
    for f in glob.glob(f'{sys.argv[2]}/{pk}/files/{pk}-*-{w}-normal.woff2'):
        t=TTFont(f); have=[c for c in need if ord(c) in t.getBestCmap()]
        if not have: continue
        o=subset.Options(); o.layout_features=['*']; o.notdef_outline=True; o.name_IDs=['*']; o.drop_tables+=['GSUB','GPOS','GDEF','DSIG']; s=subset.Subsetter(o); s.populate(unicodes=[ord(c) for c in have]); s.subset(t); t.flavor=None; P.append(f'/tmp/add{len(P)}.ttf'); t.save(P[-1]); need=[c for c in need if c not in have]
    if need: sys.exit(f'{out}: not found {need}')
    if len(P)==1: print(out,'has them all'); continue
    m=Merger().merge(P); n=m.getBestCmap(); a=old.getBestCmap(); assert set(a)<=set(n) and all(ord(c) in n for c in L)
    for k in ('ascent','descent','lineGap'): assert getattr(m['hhea'],k)==getattr(old['hhea'],k),k
    for u in a: assert old['hmtx'][a[u]]==m['hmtx'][n[u]] and old['glyf'][a[u]].getCoordinates(old['glyf'])[0]==m['glyf'][n[u]].getCoordinates(m['glyf'])[0],chr(u)
    m.flavor='woff2'; m.save(D+out+'.woff2'); print(out,len(a),'->',len(n),os.path.getsize(D+out+'.woff2')//1024,'KB')
