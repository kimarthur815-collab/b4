# the whole game in that engine: wk1.py W H touch name [seconds of play]
import sys,time,json,http.server,threading,os,base64
sys.path.insert(0,'/home/claude/work'); from wk import start
W,H,T,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]=='1',sys.argv[4]; ROOT=os.environ.get('ROOT','/home/claude/b4')
INJ='''<script>window.__err=[];addEventListener('error',e=>__err.push('E '+(e.error?.stack||e.message)+' '+(e.filename||'')));addEventListener('unhandledrejection',e=>__err.push('R '+(e.reason?.stack||e.reason)));for(const k of ['error','warn']){const o=console[k];console[k]=(...a)=>{__err.push(k+' '+a.map(v=>v?.stack||v?.message||String(v)).join(' '));o.apply(console,a);};}window.__seed=48213;window.__sn=256;'''+('''Object.defineProperty(navigator,'maxTouchPoints',{get:()=>5});{const m=window.matchMedia.bind(window);window.matchMedia=q=>/coarse/.test(q)?{matches:true,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}:/fine|hover: *hover/.test(q)?{matches:false,media:q,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}}:m(q);}window.ontouchstart=null;''' if T else '')+os.environ.get('PRE','')+'</script>'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()
    def do_GET(s):
        p=s.path.split('?')[0]
        if p in('/','/index.html'):
            t=open(ROOT+'/index.html',encoding='utf-8').read().replace('<head>','<head>'+INJ,1); b=t.encode(); s.send_response(200); s.send_header('Content-Type','text/html; charset=utf-8'); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b); return
        super().do_GET()
import functools
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start()
if __name__=='__main__':
    d=start(W,H+38); t=time.time()
    try:
        d.get(f'http://127.0.0.1:{srv.server_port}/index.html'); J=d.execute_script
        def shot(n): open(f'/tmp/lay/{name}_{n}.png','wb').write(base64.b64decode(d.get_screenshot_as_base64()))
        for k in range(60):
            time.sleep(2); s=J("return [document.getElementById('go')?.innerText.replace(/\\n/g,' '),document.getElementById('menu')?.className,document.getElementById('msg')?.textContent,__err.length]"); print(round(time.time()-t),s,flush=True)
            if s[1] and 'on' in s[1] and '%' not in (s[0] or ''): break
            if 'broken' in (s[1] or ''): break
        shot('menu'); print('err',json.dumps(J('return __err.slice(0,12)'),ensure_ascii=False)[:3000])
    finally:
        d.quit()
