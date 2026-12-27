// the torch he had looked for her with. he does not need it any more. it can do one thing the other one cannot: everything it has, at once. whoever looks into that sees nothing for a while, but still hears
export function burst(app,G){
  const {cam,me,snd,M,RUN,touch}=app, U={ready:true,log:[]}, wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)); let m='', t=0, hit=false;
  U.left=()=>RUN.beam?.n||0; U.has=()=>U.left()>0; const free=()=>!app.box?.on&&!G.hold&&!G.read&&!G.dark&&!app.hide?.on&&!app.hide?.moving?.()&&!app.lift?.ride&&!app.HU?.scene&&!(app.stuck>0)&&!(app.hands?.up>.05)&&!app.drawing?.();
  U.drop=()=>{ RUN.beam=null; m=''; document.body.classList.remove('flash'); };
  U.give=()=>{ RUN.beam={n:3}; m=''; t=0; app.lampOn(); G.admire('burst','경비원의 손전등',6.4,touch?'번쩍 터뜨리면 괴물 눈이 멀 거야. 가까이 오면 불빛 버튼을 누르자':'번쩍 터뜨리면 괴물 눈이 멀 거야. 가까이 오면 클릭하자'); app.save(); };
  U.use=()=>{ if(!U.has()||!free()||m) return false; m='load'; t=0; hit=false; app.lampOn(); snd.click(); return true; };
  function flash(){ let n=0, blind=0; for(const b of app.HU.list){ if(b.out||b.gate||b.stone||b.tame) continue; const d=Math.hypot(b.x-me.x,b.z-me.z); if(d>14||Math.abs(wrap(Math.atan2(b.x-me.x,-(b.z-me.z))-me.yaw))>(d<2?1.1:.62)||!M.sees([cam.x,cam.y,cam.z],[b.x,Math.min(1.5,(b.tall||1.6)*.85),b.z],16)) continue; if(b.who==='crawler'){ blind++; continue; } if(app.HU.dazzle(b,10)) n++; }
    RUN.beam.n--; app.save(); const l=RUN.beam.n; U.log.push([+G.t.toFixed(1),n,l]); setTimeout(()=>{ if(!G.hold) G.think('beam',!n&&blind?'저건 눈이 없잖아… 안 통해':l?`${n?'눈이 멀었어. 뛰면 소리 듣고 와':'…아무도 안 맞았어'}. ${l>1?'두':'한'} 번 남았어`:'전구가 나갔어. 이제 보통 손전등이야',null,{max:9,gap:2,now:true,s:3}); },700); }
  // just given: up before the eyes with it, and it is tried out twice, the way it blinds somebody (the hand is that of grip.js)
  const ss=(a,b,x)=>{ const q=Math.max(0,Math.min(1,(x-a)/(b-a))); return q*q*(3-2*q); };
  function show(dt){ const v=G.view?.of==='burst'?G.view:null, g=app.grip; if(!v){ if(g) g.aim=m==='load'||m==='go'&&t<.75?1:0; return; } const q=v.t; if(g) g.aim=q>1.5&&q<2.75||q>3.5&&q<4.7?1:0; for(const [n,b] of [[1,1.95],[2,3.95]]){ if(q>b&&(v.clk||0)<n*2-1){ v.clk=n*2-1; snd.click(); } if(q>b+.05&&(v.clk||0)<n*2){ v.clk=n*2; snd.one('snap3',undefined,undefined,.7,1.7); } const e=q-b-.05; if(e>=0&&e<1.2) app.glare=e<.08?.5:.5*Math.exp(-(e-.08)*6); else if(e>=1.2&&e<1.3) app.glare=0; } }
  U.shows=()=>false; U.draw=()=>0; U.went=()=>{};
  U.step=dt=>{ show(dt); if(!U.has()&&!m) return; t+=dt;
    if(m==='load'){ app.dim=.12+.25*(Math.sin(t*70)>0?1:0); if(t>.26&&!hit){ hit=true; m='go'; t=0; snd.one('snap3',undefined,undefined,1.6,1.5); snd.relay?.(cam.x,cam.z,1.6); try{ navigator.vibrate?.([30,20,70]); }catch(e){} flash(); } }
    if(m==='go'){ app.glare=t<.10?1.9:1.9*Math.exp(-(t-.10)*7); app.dim=t<.9?.05:t<1.7?(Math.sin(t*37)>.1?.5:.15):1; if(t>1.9){ app.glare=0; m=''; if(!U.left()){ snd.one('snap5',undefined,undefined,.5,1.8); RUN.beam=null; app.save(); } } }
    let near=false; if(free()&&!m&&U.has()) for(const b of app.HU.list) if(!b.out&&!b.tame&&!b.stone&&!b.blind&&Math.hypot(b.x-me.x,b.z-me.z)<11&&M.sees([me.x,1.5,me.z],[b.x,1.2,b.z],12)){ near=true; break; } document.body.classList.toggle('flash',!!(touch&&near)); };
  { const b=document.getElementById('burst'); b?.addEventListener('pointerdown',e=>{ e.preventDefault(); snd.wake(); if(U.use()){ b.classList.add('lit'); setTimeout(()=>b.classList.remove('lit'),200); } }); }
  return U; }
