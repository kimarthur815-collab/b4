// the torch he had looked for her with. he does not need it any more. it can do one thing the other one cannot: everything it has, at once. whoever looks into that sees nothing for a while, but still hears
import {add,sub,unit,cross,arc,qrot} from './bodies.js';
export function burst(app,G){
  const {cam,me,snd,M,RUN,touch}=app, U={ready:true,log:[]}, wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)); let m='', t=0, hit=false, up=0, seen=false;
  U.left=()=>RUN.beam?.n||0; U.has=()=>U.left()>0; const free=()=>!app.box?.on&&!G.hold&&!G.read&&!G.dark&&!app.hide?.on&&!app.hide?.moving?.()&&!app.lift?.ride&&!app.HU?.scene&&!(app.stuck>0)&&!(app.hands?.up>.05)&&!app.drawing?.();
  U.drop=()=>{ RUN.beam=null; m=''; up=0; seen=false; document.body.classList.remove('flash'); };
  U.give=()=>{ RUN.beam={n:3}; m=''; t=0; app.lampOn(); G.admire('burst','경비원의 손전등',6.4,touch?'번쩍 터뜨리면 괴물 눈이 멀 거야. 가까이 오면 불빛 버튼을 누르자':'번쩍 터뜨리면 괴물 눈이 멀 거야. 가까이 오면 클릭하자'); app.save(); };
  U.use=()=>{ if(!U.has()||!free()||m) return false; m='load'; t=0; hit=false; app.lampOn(); snd.click(); return true; };
  function flash(){ let n=0, blind=0; for(const b of app.HU.list){ if(b.out||b.gate||b.stone||b.tame) continue; const d=Math.hypot(b.x-me.x,b.z-me.z); if(d>14||Math.abs(wrap(Math.atan2(b.x-me.x,-(b.z-me.z))-me.yaw))>(d<2?1.1:.62)||!M.sees([cam.x,cam.y,cam.z],[b.x,Math.min(1.5,(b.tall||1.6)*.85),b.z],16)) continue; if(b.who==='crawler'){ blind++; continue; } if(app.HU.dazzle(b,10)) n++; }
    RUN.beam.n--; app.save(); const l=RUN.beam.n; U.log.push([+G.t.toFixed(1),n,l]); setTimeout(()=>{ if(!G.hold) G.think('beam',!n&&blind?'저건 눈이 없잖아… 안 통해':l?`${n?'눈이 멀었어. 뛰면 소리 듣고 와':'…아무도 안 맞았어'}. ${l>1?'두':'한'} 번 남았어`:'전구가 나갔어. 이제 보통 손전등이야',null,{max:9,gap:2,now:true,s:3}); },700); }
  // it is looked at once: across, from the front, and it is tried out
  const D=v=>{ const cy=Math.cos(cam.yaw),sy=Math.sin(cam.yaw),sp=Math.sin(cam.pitch)*.74,cp=Math.sqrt(1-sp*sp),w=v[2]*cp-v[1]*sp; return [cy*v[0]+sy*w,v[2]*sp+v[1]*cp,sy*v[0]-cy*w]; }, ss=(a,b,x)=>{ const q=Math.max(0,Math.min(1,(x-a)/(b-a))); return q*q*(3-2*q); };
  function show(dt){ const v=G.view?.of==='burst'?G.view:null; up+=((v&&v.t>0&&v.t<v.T-.6?1:0)-up)*(1-Math.exp(-dt*7)); seen=up>.03; if(!seen) return; const X=app.box, A=X.helpers.AT, k=ss(0,1,up), q=v?.t??9, a=ss(2.2,3.0,q)*(1-ss(4.4,5.1,q)), s=.004*Math.sin(q*2.1); X.mode='maze'; X.foe=null; X.far=1; Object.assign(X.hands.r,{m:'rest',p:[.150-.020*a,-.55+.38*k+s+.075*a,.42],b:[.55,-.10,.80],e:[.46,-.74,-.06]}); Object.assign(X.hands.l,{m:'rest',p:[...A.l.down[0]],b:[...A.l.down[1]],e:[...A.l.down[2]]}); X.pose(dt); const f=app.fists.fig=X.me, F=f.F; f.mitts=0; f.front=true;
    const w=unit(D([-.95+.42*a+.10*Math.sin(q*1.3),.34+.02*a,.20-1.02*a])), own=unit(sub(f.in(add([f.x,f.y,f.z],w)),f.in([f.x,f.y,f.z]))); f.spin('RightHand',arc(qrot(f.rot('RightHand'),F.torchL),own)); f.fk(); f.send();
    if(v){ if(q>3.35&&!v.clk){ v.clk=1; snd.click(); } if(v.clk){ const g=q-3.4; app.glare=g<0?0:g<.08?.5:.5*Math.exp(-(g-.08)*6); if(g>=0&&v.clk<2){ v.clk=2; snd.one('snap3',undefined,undefined,.7,1.7); } if(g>1.2) app.glare=0; } } }
  U.shows=()=>seen&&!app.box.on; U.draw=()=>0; U.went=()=>{};
  U.step=dt=>{ show(dt); if(!U.has()&&!m) return; t+=dt;
    if(m==='load'){ app.dim=.12+.25*(Math.sin(t*70)>0?1:0); if(t>.26&&!hit){ hit=true; m='go'; t=0; snd.one('snap3',undefined,undefined,1.6,1.5); snd.relay?.(cam.x,cam.z,1.6); try{ navigator.vibrate?.([30,20,70]); }catch(e){} flash(); } }
    if(m==='go'){ app.glare=t<.10?1.9:1.9*Math.exp(-(t-.10)*7); app.dim=t<.9?.05:t<1.7?(Math.sin(t*37)>.1?.5:.15):1; if(t>1.9){ app.glare=0; m=''; if(!U.left()){ snd.one('snap5',undefined,undefined,.5,1.8); RUN.beam=null; app.save(); } } }
    let near=false; if(free()&&!m&&U.has()) for(const b of app.HU.list) if(!b.out&&!b.tame&&!b.stone&&!b.blind&&Math.hypot(b.x-me.x,b.z-me.z)<11&&M.sees([me.x,1.5,me.z],[b.x,1.2,b.z],12)){ near=true; break; } document.body.classList.toggle('flash',!!(touch&&near)); };
  { const b=document.getElementById('burst'); b?.addEventListener('pointerdown',e=>{ e.preventDefault(); snd.wake(); if(U.use()){ b.classList.add('lit'); setTimeout(()=>b.classList.remove('lit'),200); } }); }
  return U; }
