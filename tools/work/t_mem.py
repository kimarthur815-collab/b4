# how much of the phone's memory the pictures and shapes take: t_mem.py W H [touch]
import asyncio,sys,json
from lib import *
JS=r"""
(()=>{ const P=WebGL2RenderingContext.prototype, M=window.__mem={t:new Map(),r:new Map(),b:new Map(),peak:0}, bt={}, S=(o)=>{};
 const bytes=f=>({0x8058:4,0x8C43:4,0x881A:8,0x8C3A:4,0x822D:2,0x8F97:4,0x822F:4,0x8229:1,0x822B:2,0x8814:16,0x8D62:2,0x81A5:2,0x81A6:4,0x8CAC:4,0x88F0:4,0x1908:4,0x1907:3,0x8051:3,0x9278:1,0x9274:.5,0x9270:.5,0x93B0:1,0x822E:4,0x8230:8,0x1903:1,0x8C41:3,0x9279:1,0x8227:2,0x8226:1,0x1909:1}[f]??(M.odd=(M.odd||new Set()).add(f.toString(16)),4));
 const sum=()=>{ let a=0; for(const k of ['t','r','b']) for(const v of M[k].values()) a+=v.n; if(a>M.peak) M.peak=a; };
 const now=new Map(); let unit=0; const w=(n,f)=>{ const o=P[n]; P[n]=function(...a){ const r=o.apply(this,a); try{ f.call(this,a,r); }catch(e){} return r; }; };
 w('activeTexture',a=>unit=a[0]); w('bindTexture',a=>now.set(unit+':'+a[0],a[1])); let rb=null, bb=new Map(); w('bindRenderbuffer',a=>rb=a[1]); w('bindBuffer',a=>bb.set(a[0],a[1]));
 const tex=t=>now.get(unit+':'+(t>=0x8515&&t<=0x851A?0x8513:t));
 w('texStorage2D',a=>{ let n=0,x=a[3],y=a[4]; for(let l=0;l<a[1];l++){ n+=x*y; x=Math.max(1,x>>1); y=Math.max(1,y>>1); } M.t.set(tex(a[0]),{n:n*bytes(a[2])*(a[0]===0x8513?6:1),w:[a[3],a[4],1,a[2].toString(16),a[1]]}); sum(); });
 w('texStorage3D',a=>{ let n=0,x=a[3],y=a[4]; for(let l=0;l<a[1];l++){ n+=x*y; x=Math.max(1,x>>1); y=Math.max(1,y>>1); } M.t.set(tex(a[0]),{n:n*bytes(a[2])*a[5],w:[a[3],a[4],a[5],a[2].toString(16),a[1]]}); sum(); });
 w('texImage2D',a=>{ if(a[1]) return; let x=a[3],y=a[4]; if(a.length<9){ const s=a[5]; x=s.width; y=s.height; } M.t.set(tex(a[0]),{n:x*y*bytes(a[2]),w:[x,y,1,a[2].toString(16),1]}); sum(); });
 w('texImage3D',a=>{ if(a[1]) return; M.t.set(tex(a[0]),{n:a[3]*a[4]*a[5]*bytes(a[2]),w:[a[3],a[4],a[5],a[2].toString(16),1]}); sum(); });
 w('generateMipmap',a=>{ const v=M.t.get(tex(a[0])); if(v&&v.w[4]===1){ v.n*=1.333; v.w[4]='m'; } sum(); });
 w('renderbufferStorage',a=>{ M.r.set(rb,{n:a[2]*a[3]*bytes(a[1]),w:[a[2],a[3],a[1].toString(16)]}); sum(); }); w('renderbufferStorageMultisample',a=>{ M.r.set(rb,{n:a[3]*a[4]*bytes(a[2])*Math.max(1,a[1]),w:[a[3],a[4],a[2].toString(16),'x'+a[1]]}); sum(); });
 w('bufferData',a=>{ M.b.set(bb.get(a[0]),{n:typeof a[1]==='number'?a[1]:a[1].byteLength}); sum(); });
 w('deleteTexture',a=>M.t.delete(a[0])); w('deleteRenderbuffer',a=>M.r.delete(a[0])); w('deleteBuffer',a=>M.b.delete(a[0]));
 window.__memory=()=>{ const s=k=>+([...M[k].values()].reduce((a,v)=>a+v.n,0)/1e6).toFixed(1); return {textures:s('t'),targets:s('r'),shapes:s('b'),peak:+(M.peak/1e6).toFixed(1),big:[...M.t.values(),...M.r.values()].sort((a,b)=>b.n-a.n).slice(0,14).map(v=>(v.n/1e6).toFixed(1)+' MB '+v.w.join('x')),odd:[...(M.odd||[])]}; };
})();
"""
async def main():
    port=serve(); W,H=int(sys.argv[1]),int(sys.argv[2]); touch=len(sys.argv)>3
    async with async_playwright() as p:
        b=await browser(p); c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=3 if touch else 1,has_touch=touch,is_mobile=touch,locale='ko-KR'); pg=await c.new_page(); pg.on('pageerror',lambda e:print('E',str(e)[:300]))
        await pg.add_init_script("window.__seed=48213;window.__test=true;"+JS); await pg.goto(f'http://127.0.0.1:{port}/index.html'); await pg.wait_for_function("window.__ready===true",timeout=200000); print('ready',json.dumps(await pg.evaluate("__memory()"),ensure_ascii=False))
        await pg.evaluate("()=>{ __game.later(); }"); await pg.wait_for_function("(()=>{ const a=__game.app; return __game.BO.dressed&&a.card.ready&&a.novel?.ready&&a.beat.ready&&a.deal.ready&&a.seek.ready&&a.box.ready; })()",timeout=250000); await pg.wait_for_timeout(4000); print('all',json.dumps(await pg.evaluate("__memory()"),ensure_ascii=False)); print(await pg.evaluate("(()=>{ const c=__game.app.gl?.canvas||document.getElementById('view'); return [c.width,c.height,performance.memory&&Math.round(performance.memory.usedJSHeapSize/1e6)]; })()"))
        await b.close()
asyncio.run(main())
