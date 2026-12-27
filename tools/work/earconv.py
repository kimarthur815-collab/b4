# what an echo costs: convolvers of several lengths and widths, by themselves
import asyncio,sys
from lib import *
JS="""async ()=>{ const out=[]; const noise=(c,n,ch)=>{ const b=c.createBuffer(ch,n,48000); for(let k=0;k<ch;k++){ const d=b.getChannelData(k); for(let i=0;i<n;i++) d[i]=(Math.random()*2-1)*Math.exp(-6.9*i/n); } return b; }; for(const [name,L] of [['none',[]],['2.9 s wide',[[2.9,2]]],['.55 s wide',[[.55,2]]],['both, as now',[[2.9,2],[.55,2]]],['1.0 s wide',[[1.0,2]]],['1.0 s narrow',[[1.0,1]]],['.7 s wide',[[.7,2]]],['1.4 s wide',[[1.4,2]]]]){ let best=1e9; for(let r=0;r<3;r++){ const c=new OfflineAudioContext(2,48000*12,48000), s=c.createBufferSource(); s.buffer=noise(c,48000,1); s.loop=true; const g=c.createGain(); g.gain.value=.1; s.connect(g); g.connect(c.destination); for(const [sec,ch] of L){ const v=c.createConvolver(); v.buffer=noise(c,Math.floor(48000*sec),ch); g.connect(v); v.connect(c.destination); } s.start(); const t=performance.now(); await c.startRendering(); best=Math.min(best,(performance.now()-t)/12); } out.push([name,+best.toFixed(2)]); } return out; }"""
async def main():
    port=serve()
    async with async_playwright() as p:
        b=await browser(p); pg=await b.new_page(); await pg.goto(f'http://127.0.0.1:{port}/README.md') if False else await pg.goto('about:blank'); [print(a,'ms for each second') for a in await pg.evaluate(JS)]; await b.close()
asyncio.run(main())
