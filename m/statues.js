// the tall one plays the game he was playing that day: his face to a pillar, his eyes covered. he says his line, and turns round. nobody may move then.
// one step while he looks, and it is over. that day nobody was there any more when he turned. whoever comes all the way up to him and is still there has ended it
import {add,about,qrot} from './bodies.js';
const LINE=['무','궁','화 ','꽃','이 ','피','었','습','니','다'], BEAT=[.34,.34,.60,.34,.64,.27,.27,.27,.27,.40], TONE=[1,1,1.10,1.24,1.10,1,1,1.10,1,.80];
export function statues(app,G){
  const {M,me,cam,BO,snd}=app, H=M.H, U={on:false,log:[]}, rand=(a,b)=>a+Math.random()*(b-a), ss=(a,b,x)=>{ const t=Math.max(0,Math.min(1,(x-a)/(b-a))); return t*t*(3-2*t); }, hard=()=>app.hard?.id??1, eye=()=>[cam.x,cam.y,cam.z], speed=()=>Math.hypot(me.vx,me.vz);
  let A=null, f=null, t=0, el=null, foot=0; const note=(...a)=>{ U.log.push([+U.T.toFixed(1),...a]); if(U.log.length>60) U.log.shift(); }, set=m=>{ U.m=m; t=0; note(m); };
  // a wall or a pillar with a long free way in front of it, not far from here
  function lane(){ const N=app.HU.net, F=app.HU.player(), g=N.G, n=44, x0=Math.round(me.x/g)*g, z0=Math.round(me.z/g)*g, ok=(x,z)=>N.free(F,x,z)&&N.free(F,x+.5,z+.5)&&N.free(F,x-.5,z-.5)&&N.free(F,x+.5,z-.5)&&N.free(F,x-.5,z+.5); let best=null;
    const end=(x,z,ox,oz,L)=>{ /* the last free place, and the way out of the wall */ const h=M.cast([x,1.6,z],[-ox,0,-oz],1.7,3); if(!h) return; const cx=x-ox*h.t, cz=z-oz*h.t, lit=Math.min(1,(M.floorLight(cx+ox*.7,cz+oz*.7)*.5+M.floorLight(cx+ox*2.2,cz+oz*2.2)*.5)/.09), l=Math.min(L+h.t-.4,16.5), s=l+16*lit*lit-Math.hypot(cx-me.x,cz-me.z)*.05; if(!best||s>best.s) best={s,cx,cz,dx:ox,dz:oz,hw:0,L:l,yaw:Math.atan2(-ox,oz)}; };
    for(const ax of [0,1]) for(let b=-n;b<=n;b+=2){ let run=-1; for(let a=-n;a<=n+1;a++){ const x=x0+(ax?b:a)*g, z=z0+(ax?a:b)*g, o=a<=n&&ok(x,z); if(o&&run<0) run=a; else if(!o&&run>=0){ const L=(a-1-run)*g; if(L>=9.5){ const P=q=>[x0+(ax?b:q)*g,z0+(ax?q:b)*g]; end(...P(run),ax?0:1,ax?1:0,L); end(...P(a-1),ax?0:-1,ax?-1:0,L); } run=-1; } } } return best; }
  const home=()=>{ Object.assign(me,{x:A.cx+A.dx*A.L,z:A.cz+A.dz*A.L,yaw:A.yaw,ty:A.yaw,pitch:.02,tp:.02,vx:0,vz:0,run:0}); }, D=()=>Math.hypot(f.x-me.x,f.z-me.z);
  const row=()=>{ if(!el){ el=document.createElement('p'); el.id='flower'; el.setAttribute('role','status'); document.body.append(el); } return el; };
  // his line: every syllable a knuckle on the concrete. sometimes slowly, sometimes the end comes in a rush
  function begin(){ const old=U.turns++, v=[.92,1.10,1.28][hard()]*(old?rand(.80,1.25):.86), k=old&&Math.random()<.42?rand(1.7,2.4):1; /* the first time he takes it slowly */ let a=.35; U.at=BEAT.map((b,n)=>{ const s=a; a+=b/v/(n>4?k:1); return s; }); U.last=a; U.n=0; row().replaceChildren(); el.className=''; set('line'); }
  function syl(n){ const s=document.createElement('span'); s.textContent=LINE[n]; el.append(s); snd.one('kn'+(n%4),f.x,f.z,2.3,TONE[n]*.62,18); snd.one('thud',f.x,f.z,.85,TONE[n]*1.25,18); }
  // ---------- how he stands: long arms up on the pillar, the face between them. only the head comes round
  function pose(){ const {cx,cz,dx,dz,hw,yaw}=A, k=U.arms, rx=Math.cos(yaw), rz=Math.sin(yaw); f.y=0; if(!U.near){ f.x=cx+dx*(hw+.60); f.z=cz+dz*(hw+.60); f.yaw=yaw+Math.PI*U.turn*U.side; } f.pose('stalk',.8+.12*Math.sin(U.T*.9)); if(U.bend>0) f.pose('bend',2.7,U.bend); f.fk();
    if(U.near){ /* too late: his face is right before yours */ const y=me.yaw, q=[cam.x+Math.sin(y)*.58,cam.y-.02+.010*Math.sin(U.T*41),cam.z-Math.cos(y)*.58]; f.yaw=y+Math.PI; for(let n=0;n<2;n++){ const h=f.out(add(f.at('Head'),qrot(f.rot('Head'),f.F.eye))); f.x+=q[0]-h[0]; f.y+=q[1]-h[1]; f.z+=q[2]-h[2]; f.look(eye(),1,2.6,.40+.05*Math.sin(U.T*47)); } f.jaw(.62+.05*Math.sin(U.T*53)); f.send(); return; }
    if(k>.01) for(const [S,q] of [['Left',-1],['Right',1]]) f.reach(S+'Arm',S+'ForeArm',S+'Hand',f.in([cx+dx*(hw+.05)+rx*q*.20,2.02,cz+dz*(hw+.05)+rz*q*.20]),add(f.at(S+'Arm'),[.1,-.3,q*.6]),k);
    if(U.head>.01){ const g=2.75*U.head*U.side; f.spin('Neck',about([0,1,0],-g*.42)); f.fk(); f.spin('Head',about([0,1,0],-g*.58)); f.fk(); f.look(eye(),U.head,.9,.18*Math.sin(U.T*1.3)); } else if(U.turn>.5) f.look(eye(),1,1.5,.12*Math.sin(U.T)); else f.look([cx,1.55,cz],.9,.8); f.jaw(.10+.10*U.head); f.send(); }
  const out=v=>app.veil(v?.012:1);
  U.step=dt=>{ if(!U.on) return; U.T+=dt; t+=dt; G.t+=dt; const v=speed(), m=U.m, k=1-Math.exp(-dt*26);
    { const n=Math.floor(me.ph/Math.PI); if(n!==foot){ foot=n; if(v>.35) snd.step(G.floorOf(me.x,me.z),Math.min(1,.45+v*.25)); } }
    // nobody walks out of the game
    if(m!=='moved'&&m!=='met'&&m!=='done'){ const a=(me.x-A.cx)*A.dx+(me.z-A.cz)*A.dz, b=Math.abs((me.x-A.cx)*A.dz-(me.z-A.cz)*A.dx); if(a>A.L+3||b>4.2){ U.lost=true; set('moved'); } }
    if(m==='dark'){ if(t>.9){ out(0); G.say('무궁화 꽃이야… 돌아볼 때 한 번이라도 움직이면 끝이야',3.6); set('wait'); U.wait=2.0; } }
    else if(m==='wait'){ if(t>U.wait) begin(); }
    else if(m==='line'){ while(U.n<10&&t>=U.at[U.n]) syl(U.n++); if(D()<1.45){ return meet(); } if(t>U.last){ set('look'); U.side=Math.random()<.5?1:-1; U.T0=rand(1.5,2.7); el.className='seen'; snd.crack(f.x,f.z,2.0); snd.one('bone0',f.x,f.z,1.5,.8,16); try{ navigator.vibrate?.(30); }catch(e){} } }
    else if(m==='look'){ U.head+=(1-U.head)*k; if(D()<1.45&&v<.3&&t>.5) return meet(); if(t>[.62,.46,.36][hard()]&&v>.30){ U.lost=false; U.strikes++; snd.sting(f.x,f.z); try{ navigator.vibrate?.([60,40,120]); }catch(e){} note('moved',+v.toFixed(2),U.strikes); set('moved'); } else if(t>U.T0){ el.className='seen off'; snd.crack(f.x,f.z,1.1); set('back'); } }
    else if(m==='back'){ U.head*=1-k; if(t>.5){ U.head=0; begin(); } }
    else if(m==='moved'){ const end=U.strikes>0; if(U.lost&&t<.02) U.head=0; if(!U.lost&&t<.75) U.head+=(1-U.head)*k; if(t>.75&&!U.o){ U.o=1; out(1); el.className='off'; snd.crack(f.x,f.z,1.6); if(!end){ home(); U.head=0; } }
      if(!end){ if(t>1.75){ U.o=0; out(0); G.say('도망은 못 가나 봐. 다시 처음이야',3); U.wait=1.5; set('wait'); } }
      else { if(t>1.5&&!U.near){ U.near=1; U.arms=0; U.turn=1; U.head=0; U.bend=1; f.front=true; f.x=me.x; f.z=me.z; snd.crack(f.x,f.z,2); } if(t>1.9&&U.o===1){ U.o=2; app.veil(.8); snd.one('moan',f.x,f.z,2,1.4,8); } if(U.near) me.tp=me.pitch=0; if(t>2.45&&U.o===2){ U.o=3; out(1); snd.caught?.('long'); } if(t>3.0) return finish(false); } }
    else if(m==='met'){ // he turns round, and this time somebody is there
      U.head*=1-k; if(t>1.1){ U.arms+=(0-U.arms)*(1-Math.exp(-dt*3)); U.turn=ss(1.1,3.0,t); } if(t>3.1) U.bend=ss(3.1,4.6,t); const y=Math.atan2(f.x-me.x,-(f.z-me.z)); me.ty+=Math.atan2(Math.sin(y-me.ty),Math.cos(y-me.ty))*(1-Math.exp(-dt*3)); { const h=f.out(f.at('Head')); me.tp+=(Math.min(.8,Math.atan2(h[1]+.05-cam.y,Math.hypot(h[0]-me.x,h[2]-me.z)))-me.tp)*(1-Math.exp(-dt*3)); } me.vx=me.vz=0; if(t>4.9&&!U.said){ U.said=1; G.say('“돌아봤는데… 이번엔 있네”',3.6); snd.one('moan',f.x,f.z,.7,.72,6); } if(t>8.7&&!U.o){ U.o=1; out(1); snd.relay?.(f.x,f.z,1.2); f.on=false; } if(t>10){ out(0); set('done'); } }
    else if(m==='done'){ if(t>.8&&!U.bye){ U.bye=1; G.say('…갔어',2); } if(t>2.8) return finish(true); }
    if(U.on&&f) pose(); snd.listen(me,dt,{lamps:app.HERE.lamps,flick:app.flick(),veil:U.o?0:1,odd:0,hush:m==='look'||m==='met'}); };
  function meet(){ if(el) el.className='off'; me.vx=me.vz=0; app.stuck=0; set('met'); snd.one('inhale',f.x,f.z,1.2,.8,6); }
  const finish=v=>{ const r=U.r; U.r=null; U.m='over'; r?.(v); };
  U.bout=async(who,ready)=>{ U.log=[]; Object.assign(U,{T:0,m:'dark',strikes:0,turns:0,head:0,arms:1,turn:0,bend:0,side:1,near:0,o:0,said:0,bye:0}); A=lane(); if(!A){ note('no room'); return false; } home(); await app.light(); app.release?.(); document.body.classList.add('play'); f=BO.make('long'); f.s=2.8; U.f=f; U.A=A; foot=Math.floor(me.ph/Math.PI); U.on=true; set('dark'); out(1); pose(); ready?.(); return new Promise(r=>{ U.r=r; }); };
  U.end=()=>{ document.body.classList.remove('play'); if(f){ BO.drop(f); f=null; } if(el){ el.remove(); el=null; } U.on=false; app.veil(1); };
  return U; }
