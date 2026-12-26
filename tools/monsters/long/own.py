# a browser of its own with the stage already set, so that two scenes can be taken at the same time
import sys; sys.path.insert(0,'/home/claude/work')
from lib import browser
D='/home/claude/film/tall/'
async def page(p,W=1280,H=960):
    b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1,locale='ko-KR',timezone_id='Asia/Seoul'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('[e]',str(e)[:300])); await pg.add_init_script('window.__seed=5;window.__still=true;'); await pg.goto('http://127.0.0.1:8101/index.html#777'); await pg.wait_for_function('window.__ready===true',timeout=280000)
    print(await pg.evaluate("async o=>{ const g=window.__game,app=g.app; if(!app.came){ await app.beings(); app.came=true; } app.RUN.ring=true; app.HU.quiet=true; for(const b of [...app.HU.list]) app.HU.gone(b,'x'); return 'beings'; }"))
    await pg.evaluate('window.__at=[-6.3,9]')
    for f in ('stage1.js','pose.js','free.js'): print(await pg.evaluate(open(D+f).read()))
    return pg
