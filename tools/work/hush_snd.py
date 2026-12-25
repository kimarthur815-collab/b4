import sys,asyncio,json,base64,numpy as np
sys.path.insert(0,'/home/claude/work'); from lib import *
JS="""async()=>{ const M=await import('./m/world.js'); const {sound}=await import('./m/sound.js'); M.setSeed(5,0); const R=32000,L=24,ctx=new OfflineAudioContext(2,R*L,R); const S=sound(M); S.on=true; S.wake(ctx); for(let k=0;k<200&&!S.ready;k++) await new Promise(r=>setTimeout(r,50)); const me={x:1.2,z:3.35,yaw:1.57}; const lamps=[]; for(let j=-6;j<7;j++)for(let i=-6;i<9;i++){ const l=M.lamp(i,j); if(l&&l.lit) lamps.push(l); } const o={lamps,flick:1,veil:1,odd:0,hush:false,swell:0}; const at=[]; for(let t=.05;t<L-.1;t+=.033) at.push([t,()=>{ o.swell=t<8?Math.max(0,(t-2)/6):0; o.hush=t>=8&&t<15; S.listen(me,.033,o); }]);
 for(let k=0;k<3;k++) at.push([1+k*.6,()=>S.step(0,.85)]); for(let k=0;k<4;k++) at.push([10+k*.6,()=>S.step(0,.85)]);
 at.sort((a,b)=>a[0]-b[0]); const groups=new Map(); for(const [t,f] of at){ const q=Math.ceil(t*R/128)*128/R; if(!groups.has(q)) groups.set(q,[]); groups.get(q).push(f); } for(const [t,F] of groups) ctx.suspend(t).then(()=>{ for(const f of F) try{ f(); }catch(e){ console.error(e.message); } ctx.resume(); }); const b=await ctx.startRendering(); const a=b.getChannelData(0),c=b.getChannelData(1),o2=new Int16Array(a.length*2); for(let i=0;i<a.length;i++){ o2[i*2]=Math.max(-1,Math.min(1,a[i]))*32767; o2[i*2+1]=Math.max(-1,Math.min(1,c[i]))*32767; } const u=new Uint8Array(o2.buffer); let s=''; for(let i=0;i<u.length;i+=32768) s+=String.fromCharCode(...u.subarray(i,i+32768)); return btoa(s); }"""
async def main():
    port=serve()
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required']); pg=await b.new_page(); pg.on('console',lambda m: print('[c]',m.text[:300]) if m.type=='error' and '404' not in m.text else None)
        await pg.goto(f'http://127.0.0.1:{port}/README.md'); await pg.set_content('x'); r=await pg.evaluate(JS); d=np.frombuffer(base64.b64decode(r),'<i2').reshape(-1,2).astype('f4')/32768; R=32000
        db=lambda x: 20*np.log10(max(np.sqrt((x**2).mean()),1e-6))
        print('level every quarter of a second'); print(' '.join(f'{db(d[int(k*.25*R):int((k*.25+.25)*R)]):.0f}' for k in range(int(len(d)/R*4))))
        m=d.mean(1); lo=lambda a,b,f0: (lambda x: (np.abs(np.fft.rfft(x*np.hanning(len(x))))**2)[int(f0*len(x)/R):].sum()/len(x))(m[int(a*R):int(b*R)])
        print('above 400 Hz: before',round(10*np.log10(lo(7,7.9,400)+1e-12),1),'in the silence',round(10*np.log10(lo(8.9,9.8,400)+1e-12),1)); await b.close()
asyncio.run(main())
