# puts everything the scene needs into m/d/novel, and, if asked, one page that needs nothing else: pack.py [out.html]
import sys,os,re,json,base64,glob,subprocess
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.merge import Merger
REPO='/home/claude/b4-no-exit'; VN='/home/claude/vn'; D=f'{REPO}/m/d/novel'; os.makedirs(D,exist_ok=True)
[os.remove(f) for f in glob.glob(f'{D}/*')]
for f in glob.glob(f'{VN}/out/her/*'): subprocess.run(['cp',f,D])
Image.open(f'{VN}/out/bg2.jpg').save(f'{D}/bg.webp',quality=84,method=6); Image.open(f'{VN}/out/ghost.png').convert('RGB').resize((1600,900),Image.LANCZOS).save(f'{D}/ghost.webp',quality=76,method=6); Image.open(f'{VN}/out/off.jpg').save(f'{D}/off.webp',quality=80,method=6); Image.open(f'{VN}/out/car2.jpg').resize((1600,900),Image.LANCZOS).save(f'{D}/car.webp',quality=76,method=6)
[Image.open(f'{VN}/out/ramp{k}.jpg').resize((1600,900),Image.LANCZOS).save(f'{D}/r{k}.webp',quality=76,method=6) for k in(1,2,3)]; subprocess.run(['cp','/home/claude/letter/out/given.webp',f'{D}/letter.webp'])
Image.open(f'{VN}/her/cg2.png').resize((1840,1110),Image.LANCZOS).save(f'{D}/cg.webp',quality=86,method=6); subprocess.run(['cp',f'{VN}/out/cut.webp',D])
for i in range(8): Image.open(f'{VN}/out/att{i+2}.png').convert('RGB').resize((1024,576),Image.LANCZOS).save(f'{D}/bite{i}.webp',quality=68,method=6)
open(f'{D}/scream.mp3','wb').write(base64.b64decode(json.load(open(f'{REPO}/m/d/voices.json'))['scream2']))
js=open(f'{REPO}/m/novel.js',encoding='utf8').read(); page_='비 오는 저녁 소리 있음, 깜짝 놀랄 수 있음 시작 다시 하기 붙잡혔다. 편지를 받았다. 편지는 못 받았다.'; used={c for c in js+page_ if ord(c)>0x2000}|set(map(chr,range(32,127)))
for out,pk,w in(('batang','gowun-batang',700),('dodum','gowun-dodum',400)):
    P=[]
    for part in('korean','latin'):
        f=TTFont(f'{VN}/fonts/x/fontsource-{pk}-5.3.1/package/files/{pk}-{part}-{w}-normal.woff2'); have=set(f.getBestCmap()); o=subset.Options(); o.layout_features=['*']; o.notdef_outline=True; o.name_IDs=['*']; o.drop_tables+=['GSUB','GPOS','GDEF','DSIG']; s=subset.Subsetter(o); take=[ord(c) for c in used if ord(c) in have and (part=='latin' or ord(c)>126)]; s.populate(unicodes=take); s.subset(f); f.flavor=None; t=f'/tmp/{out}_{part}.ttf'; f.save(t); P.append(t)
    m=Merger().merge(P); m.flavor='woff2'; m.save(f'{D}/{out}.woff2'); miss=[c for c in used if ord(c) not in m.getBestCmap() and c.strip()]; print(out,os.path.getsize(f'{D}/{out}.woff2')//1024,'KB','missing:',''.join(miss) or '-')
print('pictures',sum(os.path.getsize(f) for f in glob.glob(f'{D}/*'))//1024,'KB in all')
if len(sys.argv)>1:
    b=lambda f,t:f'data:{t};base64,'+base64.b64encode(open(f,'rb').read()).decode(); F={os.path.basename(f):b(f,'image/webp') for f in glob.glob(f'{D}/*.webp')}; F['scream.mp3']=b(f'{D}/scream.mp3','audio/mpeg'); F['her.json']=open(f'{D}/her.json').read(); css=open(f'{REPO}/m/novel.css',encoding='utf8').read(); css=re.sub(r'url\((d/novel/[^)]+)\)',lambda m:f"url({b(REPO+'/m/'+m[1],'font/woff2')})",css)
    page=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>비 오는 저녁 (B4 비주얼노벨)</title><meta name="claude:search" content="A short Japanese-style 2D visual novel in Korean, played by tapping, about two minutes long. A rainy evening street with neon shop signs; a grown woman with very long wet black hair in a white shirt leads you out of the rain, down the winding ramp of an underground car park where fewer lamps are lit on every floor. A dialogue window that slowly gets covered in raindrops, three answers to choose from and an affection gauge shaped like a heart that fills with water. Dating sim mood with a hint of horror. Anime illustration, rain sound, three endings; whoever wins her over is given a love letter. Wrong answers slowly turn her into a monster."><style>html,body{{margin:0;height:100%;background:#04060b;overflow:hidden}}#stage{{position:fixed;inset:0;container-type:size;overflow:hidden}}#go{{position:absolute;inset:0;display:grid;place-content:center;justify-items:center;gap:max(12px,2.6cqh);background:#04060b;color:#f4f6f9;text-align:center;word-break:keep-all;text-wrap:balance;padding:0 24px;font:700 max(24px,5.4cqh)/1.4 Novel,serif}}#go p{{margin:0}}#go small{{display:block;margin-top:.5em;font:400 max(13px,2.3cqh)/1.6 NovelS,sans-serif;color:#b9c8d6}}#go button{{min-width:128px;min-height:52px;padding:.5em 1.2em;border:0;box-shadow:inset 0 0 0 1px #c6dcf04d;border-radius:4px;background:#16263a;color:#f4f6f9;font:700 max(17px,3.2cqh)/1.3 Novel,serif;cursor:pointer}}#go button:hover,#go button:focus-visible{{background:#24465c;outline:0}}
{css}</style></head><body><main id="stage"><div id="go"><p>비 오는 저녁<small>소리 있음, 깜짝 놀랄 수 있음</small></p><button type="button">시작</button></div></main><script type="module">
{js.replace("export function","function")}
const files={json.dumps(F)}; const N=novel({{files}}), go=document.getElementById('go'); window.__novel=N;
go.addEventListener('click',async e=>{{ const b=e.target.closest('button'); if(!b||N.on) return; go.style.display='none'; const how=await N.play(); go.querySelector('small').textContent=how==='lost'?'붙잡혔다.':how==='won'?'편지를 받았다.':how==='odd'?'편지는 못 받았다.':'소리 있음, 깜짝 놀랄 수 있음'; b.textContent=how==='left'?'시작':'다시 하기'; go.style.display=''; }});
</script></body></html>'''; open(sys.argv[1],'w',encoding='utf8').write(page); print('page',len(page)//1024,'KB')
