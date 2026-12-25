# puts everything the scene needs into m/d/novel, and, if asked, one page that needs nothing else: pack.py [out.html]
import sys,os,re,json,base64,glob,subprocess
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.merge import Merger
REPO='/home/claude/b4-no-exit'; VN='/home/claude/vn'; D=f'{REPO}/m/d/novel'; os.makedirs(D,exist_ok=True)
for f in glob.glob(f'{VN}/out/layers/*'): subprocess.run(['cp',f,D])
Image.open(f'{VN}/out/bg2.jpg').save(f'{D}/bg.webp',quality=84,method=6); Image.open(f'{VN}/out/ghost.png').convert('RGB').save(f'{D}/ghost.webp',quality=82,method=6)
js=open(f'{REPO}/m/novel.js',encoding='utf8').read(); used={c for c in js if ord(c)>0x2000}|set(map(chr,range(32,127)))
for out,pk,w in(('batang','gowun-batang',700),('dodum','gowun-dodum',400)):
    P=[]
    for part in('korean','latin'):
        f=TTFont(f'{VN}/fonts/x/fontsource-{pk}-5.3.1/package/files/{pk}-{part}-{w}-normal.woff2'); have=set(f.getBestCmap()); o=subset.Options(); o.layout_features=['*']; o.notdef_outline=True; o.name_IDs=['*']; o.drop_tables+=['GSUB','GPOS','GDEF','DSIG']; s=subset.Subsetter(o); take=[ord(c) for c in used if ord(c) in have and (part=='latin' or ord(c)>126)]; s.populate(unicodes=take); s.subset(f); f.flavor=None; t=f'/tmp/{out}_{part}.ttf'; f.save(t); P.append(t)
    m=Merger().merge(P); m.flavor='woff2'; m.save(f'{D}/{out}.woff2'); miss=[c for c in used if ord(c) not in m.getBestCmap() and c.strip()]; print(out,os.path.getsize(f'{D}/{out}.woff2')//1024,'KB','missing:',''.join(miss) or '-')
print('pictures',sum(os.path.getsize(f) for f in glob.glob(f'{D}/*'))//1024,'KB in all')
if len(sys.argv)>1:
    b=lambda f,t:f'data:{t};base64,'+base64.b64encode(open(f,'rb').read()).decode(); F={os.path.basename(f):b(f,'image/webp') for f in glob.glob(f'{D}/*.webp')}; F['her.json']=open(f'{D}/her.json').read(); css=open(f'{REPO}/m/novel.css',encoding='utf8').read(); css=re.sub(r'url\((d/novel/[^)]+)\)',lambda m:f"url({b(REPO+'/m/'+m[1],'font/woff2')})",css)
    page=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>비 오는 저녁 (B4 비주얼노벨)</title><meta name="claude:search" content="One short scene of a Japanese-style 2D visual novel in Korean, played by tapping. A rainy evening street with neon shop signs and a car park entrance, a grown woman with long wet black hair in a trench coat, a dialogue window that slowly gets covered in raindrops, three answers to choose from and an affection gauge shaped like a heart that fills with water. Dating sim mood with a hint of horror. Hand-coded anime illustration, rain sound, about half a minute long."><style>html,body{{margin:0;height:100%;background:#04060b;overflow:hidden}}#stage{{position:fixed;inset:0;container-type:size;overflow:hidden}}#go{{position:absolute;inset:0;border:0;padding:0;background:#04060b;color:#f4f6f9;font:700 max(20px,4.6cqh)/1.5 Novel,serif;cursor:pointer}}#go small{{display:block;font:400 max(13px,2.4cqh)/1.6 NovelS,sans-serif;color:#b9c8d6}}
{css}</style></head><body><main id="stage"><button id="go" type="button">비 오는 저녁<small>눌러서 시작 (소리 있음)</small></button></main><script type="module">
{js.replace("export function","function")}
const files={json.dumps(F)}; const N=novel({{files}}), go=document.getElementById('go'); window.__novel=N;
go.addEventListener('click',async()=>{{ go.hidden=true; const whole=await N.play(); go.firstChild.textContent=whole?'다시 보기':'비 오는 저녁'; go.hidden=false; }});
</script></body></html>'''; open(sys.argv[1],'w',encoding='utf8').write(page); print('page',len(page)//1024,'KB')
