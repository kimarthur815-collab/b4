// a parked car begins to blink by itself, all four corners, and the tubes sink. there is somebody in its light. in the dark between two flashes he is not there, and with every flash he stands closer
export function flash(app,G){
  const {M,me,cam,HERE,snd,car}=app, U={on:null,lamps:null,dim:1,log:[]}, rand=(a,b)=>a+Math.random()*(b-a), note=(...a)=>{ U.log.push([+G.t.toFixed(1),...a]); if(U.log.length>20) U.log.shift(); };
  // where their indicators are: along the car, up, across
  const AT={kiri10:[2.02,.66,.70,-2.14,.86,.66],kiri86:[2.06,.62,.76,-2.12,.70,.72],milano:[1.72,.66,.72,-1.86,1.0,.78],shvan:[2.42,.70,.92,-2.46,.80,1.0]}, BEAT=.98, LIT=.52, FAR=[0,0,11,8.8,6.8,5,3.5,2.2,1.12], LAST=FAR.length-1, AMBER=[1,.40,.045];
  let next=0, look=0, f=null; const quiet=()=>!G.hold&&!app.hide?.on&&!app.lift?.ride&&!app.lift?.within?.()&&!app.HU.hush()&&!app.HU.list.length&&!app.HU.scene&&!app.round?.who&&!(app.hands?.up>.05)&&!(app.stuck>0);
  U.enter=()=>{ stop(); next=Math.max(next||G.t+rand(95,150),G.t+24); };
  const stop=()=>{ if(!U.on) return; U.on=null; U.lamps=null; U.dim=1; if(f) f.on=false; car.lamp(0,0,0,0); car.busy=false; };
  // a car that is in front of you, not too near, with nothing in between
  const find=()=>{ let best=null; for(let b=-3;b<=3;b++) for(let a=-3;a<=3;a++){ const C=app.peek(HERE.i+a,HERE.j+b); if(C) for(const t of C.items){ if(!AT[t.k]) continue; const dx=t.cx-me.x,dz=t.cz-me.z,d=Math.hypot(dx,dz),c=(dx*Math.sin(me.yaw)-dz*Math.cos(me.yaw))/d; if(d<5.5||d>13||c<.80||!M.sees([me.x,1.6,me.z],[t.cx,1.35,t.cz],16)) continue; const s=Math.abs(d-8.5)+(1-c)*9; if(!best||s<best[0]) best=[s,t,d]; } } return best?.[1]; };
  // a place at that distance: first beside the car, at the end wherever you look
  const spot=(o,n)=>{ const F=app.HU.player(), D=FAR[n], c=Math.atan2(o.c.cx-me.x,-(o.c.cz-me.z)), y=n>5?me.yaw:c, k=n&1?1:-1; for(const s of [1,.86,1.14,.74]) for(const g of [.10,-.10,.26,-.26,.44,-.44,.66,-.66,0]){ const a=y+g*k,x=me.x+Math.sin(a)*D*s,z=me.z-Math.cos(a)*D*s; if(app.HU.net.free(F,x,z)&&M.sees([me.x,1.55,me.z],[x,1.5,z],16)) return [x,z]; } return null; };
  function begin(c){ if(!app.self?.ready()) return false; const o={c,t:0,n:-1,lit:false,k:0,lost:0,w:null}; let ok=0; for(let n=2;n<=LAST;n++) if(spot(o,n)) ok++; if(ok<LAST-2) return false; f=f||app.self.stranger(); f.on=false; const g=c.d[3],cs=Math.cos(g),sn=Math.sin(g),A=AT[c.k]; U.lamps=[[A[0],A[1],A[2]],[A[0],A[1],-A[2]],[A[3],A[4],A[5]],[A[3],A[4],-A[5]]].map(([x,y,z])=>[c.x+cs*x+sn*z,y,c.z+cs*z-sn*x]); U.on=o; U.dim=.17; car.busy=true; car.lamp(c.cx,.95,c.cz,0,AMBER); app.HU.next=Math.max(app.HU.next,G.t+16); note('blinks',c.k,+Math.hypot(c.cx-me.x,c.cz-me.z).toFixed(1)); return true; }
  U.start=()=>{ const c=find(); return !!c&&begin(c); };
  U.step=dt=>{ const o=U.on; if(!o){ if(G.t<next||(look-=dt)>0) return; look=.4; if(quiet()&&U.start()) next=G.t+rand(230,360); return; }
    if(G.hold){ stop(); return; } o.t+=dt; const n=Math.floor(o.t/BEAT), p=o.t-n*BEAT, lit=p<LIT&&n<=LAST&&!o.end;
    if(lit!==o.lit){ o.lit=lit; snd.relay(o.c.cx,o.c.cz,lit?1.25:.9); if(lit){ o.n=n; if(n===1&&G.think('blinks','저 차… 혼자 깜빡거려',null,{max:3,gap:30,s:2.4})) app.HU.look(o.c.cx,.95,o.c.cz,-.4,{stay:1,hold:1.2}); const at=n>1&&o.lost<1?spot(o,n):null; if(at){ const near=n>=LAST; o.w={x:at[0],z:at[1],yaw:Math.atan2(me.x-at[0],-(me.z-at[1])),n:2,t:9,q:{p:[cam.x,cam.y,cam.z]},tilt:n<4?0:(n&1?.24:-.20),stride:n>3&&!near?(n&1?.22:.72):0,reach:near?.92:n===LAST-1?.45:0}; f.on=true; f.dark=1+(near?1.3:n>5?.8:.3); if(near){ snd.gasp?.(at[0],at[1]); app.jolt=null; try{ navigator.vibrate?.(140); }catch(e){} } } else f.on=false; }
      else { f.on=false; if(o.n>=LAST){ o.end=o.t; G.veil=0; } } }
    // whoever leaves is not followed: the lights blink on for a while, that is all
    const d=Math.hypot(o.c.cx-me.x,o.c.cz-me.z); if(o.n<6&&(d>17||!M.sees([me.x,1.6,me.z],[o.c.cx,1.35,o.c.cz],18))) o.lost+=dt; if(o.lost>=1&&!o.end&&o.n>1) o.end=o.t;
    // bulbs take a moment to glow and a moment to fade
    o.k+=((lit?1:0)-o.k)*(1-Math.exp(-dt*(lit?26:15))); car.glow(o.k<.004?0:o.k*2.1/Math.max(.17,app.sag??1)); if(f.on) app.self.stands(f,o.w);
    if(o.end&&o.t-o.end>(o.lost>=1?.2:.95)){ const all=o.lost<1; note(all?'gone':'left alone'); stop(); if(!all) next=G.t+rand(60,100); else { next=G.t+rand(230,360); G.think('flash2','…없어졌어',null,{max:2,gap:30,now:true,s:2.4}); app.HU.next=Math.min(app.HU.next,G.t+rand(16,26)); } } };
  return U; }
