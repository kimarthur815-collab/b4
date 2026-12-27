# ab.py urlA urlB '{"lv":[0,1],"n":5,"r":3,...}' [W H dpr touch] : the same places in two versions, turn by turn in one browser, so that a slow minute of this machine hits both
import asyncio,sys,json
from playwright.async_api import async_playwright
A,B,o=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]); W,H,D,T=(int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]),sys.argv[7]=='1') if len(sys.argv)>4 else (1280,592,1,False); JS=open('/home/claude/work/live/cost.js').read()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']); P=[]
        for u in (A,B):
            c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D,has_touch=T,is_mobile=T); pg=await c.new_page(); pg.on('pageerror',lambda e: print('[e]',str(e)[:300])); await pg.add_init_script('window.__still=true;window.__seed=48213;'); await pg.goto(u); await pg.wait_for_function('window.__ready===true',timeout=280000); P.append(pg)
        lvs=o.pop('lv',[0]); n=o.pop('n',5); tot=[{},{}]; js=[0,0]; opt=[dict(o,**o.pop('A',{})) if 'A' in o else dict(o),None]; opt[1]=dict(o,**o.pop('B',{})) if 'B' in o else dict(o)
        for lv in lvs:
            t=[{},{}]; j=[0,0]
            for k in range(n):
                for i in ((0,1) if k%2==0 else (1,0)):
                    r=await P[i].evaluate(JS,dict(opt[i],lv=lv,only=k,raw=1)); j[i]+=r['js']/n
                    for q,v in r['sum'].items(): t[i][q]=t[i].get(q,0)+v/n
            for i in (0,1):
                js[i]+=j[i]
                for q,v in t[i].items(): tot[i][q]=tot[i].get(q,0)+v
            keys=sorted(set(t[0])|set(t[1]),key=lambda q:-t[0].get(q,0)); print('floor',lv,'all',round(sum(t[0].values())),'->',round(sum(t[1].values())),'| js',round(j[0],2),'->',round(j[1],2),'|',' | '.join(f'{q} {t[0].get(q,0):.0f}>{t[1].get(q,0):.0f}' for q in keys if t[0].get(q,0)+t[1].get(q,0)>2),flush=True)
        await b.close()
asyncio.run(main())
