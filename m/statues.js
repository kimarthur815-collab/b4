// the tall one plays the game he was playing that day: his face to a pillar, his eyes covered. he says his line, and turns round. nobody may move then.
// he always says it to the end before he turns. but he has ears: when somebody runs, the rest of it comes in a rush
// three times, every time somewhere else, and every time it is harder. one step while he looks, and it is over. that day nobody was there any more when he turned. whoever comes all the way up to him and is still there has ended it
import {add,about,qrot,qmul,qinv} from './bodies.js';
import {chant,SR} from './chant.js';
const LINE=['무','궁','화 ','꽃','이 ','피','었','습','니','다'], BEAT=[.34,.34,.60,.34,.64,.27,.27,.27,.27,.40], TONE=[1,1,1.10,1.24,1.10,1,1,1.10,1,.80];
const TELL=['무궁화 꽃이야… 돌아보기 전에 멈춰야 해. 뛰면 말이 빨라져','없어졌어… 저기 또 있어. 이번엔 고개도 돌리면 안 돼','또 저기야… 불이 꺼져도 말할 때만 가자'];
export function statues(app,G){
  const {M,me,cam,BO,snd,$}=app, H=M.H, U={on:false,log:[]}, rand=(a,b)=>a+Math.random()*(b-a), clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), ss=(a,b,x)=>{ const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t); }, wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)), hard=()=>app.hard?.id??1, eye=()=>[cam.x,cam.y,cam.z], speed=()=>Math.hypot(me.vx,me.vz);
  // easy, as it is, hard: how long after he has begun to turn one has to have come to rest (one slides for a quarter of a second: whoever only lets go when he sees him turn is too late), how long a syllable takes him when he has heard somebody run, how far the head may turn, how long he looks into a face
  const LOUD=1.3, SEES=[.46,.32,.23], RUSH=[.14,.11,.085], TAPE=[1.7,1.9,2.1], tape=(v,i)=>v>1?Math.min(2.5,v*(1+.04*i)):1, /* the longer it runs, the faster it winds */ HEAD=[.056,.040,.030], STARE=[2.2,3.0,3.7], STOP=1.25;
  const V=U.voice=chant(snd); let W=null, A=null, f=null, F=null, t=0, el=null, foot=0; const note=(...a)=>{ U.log.push([+U.T.toFixed(1),...a]); if(U.log.length>60) U.log.shift(); }, set=m=>{ U.m=m; t=0; note(m); }, buzz=p=>{ try{ navigator.vibrate?.(p); }catch(e){} };
  // what he remembers of that day, once somebody has come all the way up to him for the last time
  const tale=()=>G.story('long');
  // a wall or a pillar with a long free way in front of it, not far from here. not where he has stood already, and not under one of the round mirrors. where everything is narrow a shorter way has to do
  function lane(){ const N=app.HU.net, F=app.HU.player(), g=N.G, x0=Math.round(me.x/g)*g, z0=Math.round(me.z/g)*g, ok=(x,z)=>N.free(F,x,z)&&N.free(F,x+.5,z+.5)&&N.free(F,x-.5,z-.5)&&N.free(F,x+.5,z-.5)&&N.free(F,x-.5,z+.5);
    const glass=(x,z)=>{ const i=Math.floor(x/H), j=Math.floor(z/H); for(let b=-1;b<=1;b++) for(let a=-1;a<=1;a++) if(app.peek(i+a,j+b)?.items.some(q=>q.k==='cvx'&&Math.hypot(q.x-x,q.z-z)<1.5)) return true; return false; };
    const find=(need,n,again)=>{ let best=null; const end=(x,z,ox,oz,L)=>{ /* the last free place, and the way out of the wall */ const h=M.cast([x,1.6,z],[-ox,0,-oz],1.7,3); if(!h) return; const cx=x-ox*h.t, cz=z-oz*h.t; if(!again&&U.spots.some(q=>Math.hypot(q[0]-cx,q[1]-cz)<6)) return; const lit=Math.min(1,(M.floorLight(cx+ox*.7,cz+oz*.7)*.5+M.floorLight(cx+ox*2.2,cz+oz*2.2)*.5)/.09), l=Math.min(L+h.t-.4,16.5); let s=l+16*lit*lit-Math.hypot(cx-me.x,cz-me.z)*.05; if(best&&s<=best.s) return; if(glass(cx,cz)) s-=8; if(!best||s>best.s) best={s,cx,cz,dx:ox,dz:oz,L:l,yaw:Math.atan2(-ox,oz)}; };
      for(const ax of [0,1]) for(let b=-n;b<=n;b+=2){ let run=-1; for(let a=-n;a<=n+1;a++){ const x=x0+(ax?b:a)*g, z=z0+(ax?a:b)*g, o=a<=n&&ok(x,z); if(o&&run<0) run=a; else if(!o&&run>=0){ const L=(a-1-run)*g; if(L>=need){ const P=q=>[x0+(ax?b:q)*g,z0+(ax?q:b)*g]; end(...P(run),ax?0:1,ax?1:0,L); end(...P(a-1),ax?0:-1,ax?-1:0,L); } run=-1; } } } return best; };
    return find(9.5,44)||find(7.5,56)||find(5.5,56)||find(5.5,56,true); }
  const home=()=>{ Object.assign(me,{x:A.cx+A.dx*A.L,z:A.cz+A.dz*A.L,yaw:A.yaw,ty:A.yaw,pitch:.02,tp:.02,vx:0,vz:0,run:0}); }, D=()=>Math.hypot(f.x-me.x,f.z-me.z);
  const place=()=>{ A=lane(); if(!A) return false; U.A=A; U.spots.push([A.cx,A.cz]); Object.assign(U,{turns:0,peers:0,head:0,arms:1,turn:0,bend:0,go:0,ph:0,heard:0,quick:0,eyes:null}); f&&Object.assign(f,{x:A.cx+A.dx*.6,z:A.cz+A.dz*.6}); home(); return true; };
  const row=()=>{ if(!el){ el=document.createElement('p'); el.id='flower'; el.setAttribute('role','status'); $('stage').append(el); } return el; };
  // the lamps belong to him: in the last round they are out as long as he speaks
  const dark=v=>{ if(U.out===v) return; U.out=v; app.night.set(me.x,me.z,v?1e4:0,true); app.dim=v?.05:1; if(v) snd.trip(f.x,f.z,.8); else snd.relay(f.x,f.z,1.6); };
  // his line. sometimes slowly, sometimes the end comes in a rush. from the second round on he also falls silent in the middle of it, and then all the rest comes at once
  function begin(){ const r=U.round, old=U.turns++, v=[1.50,1.82,2.08][hard()]*[1,1.08,1.16][r]*(old||r?rand(.80,1.25):.80), gap=r&&(old===1||Math.random()<.4)?[3,5,7][Math.floor(Math.random()*3)]:0, k=gap?rand(2.0,2.6):old&&Math.random()<.42?rand(1.7,2.4):1; /* the first time he takes it slowly */ let a=.24; U.len=[]; U.up=BEAT.map((b,n)=>n>=(gap||5)?tape(1+(k-1)*.75,n-(gap||5)):1); /* what comes in a rush is wound forward like a tape, and just as high */ U.at=BEAT.map((b,n)=>{ if(gap&&n===gap) a+=rand(.7,1.5); const s=a, l=b/v/((gap?n>=gap:n>4)?k:1); a+=l; U.len.push(l); return s; }); U.last=a; U.n=U.quick=0; row().replaceChildren(); el.className=''; dark(r>1); set('line'); talk(0); }
  function syl(n){ const s=document.createElement('span'); s.textContent=LINE[n]; el.append(s); if(!W){ /* as long as his voice is not there yet: a knuckle on the concrete */ snd.one('kn'+(n%4),f.x,f.z,2.3,TONE[n]*.62*U.up[n],18); snd.one('thud',f.x,f.z,.85,TONE[n]*1.25*U.up[n],18); } }
  // what is heard: the line from this syllable on, bent to the time he takes for it
  function talk(n,was=1){ W?.cut(.03); W=null; if(!V.ready) return; W=snd.speak(...V.bend(U.at,U.len,n,U.up,was),f.x,f.z,U.at[n]-t,LOUD,22); if(W) W.t0=U.at[n]; }
  // on a slow machine the picture falls behind the sound: then he drawls until both are together again
  function voice(){ if(!W) return; W.at(f.x,f.z); const q=t-W.t0; if(U.m!=='line'){ if(!['look','back'].includes(U.m)){ W.cut(.06); W=null; } return; } if(q>0&&q<W.long-.05){ const e=W.heard()-q, d=Math.abs(e); if(d>.4) W.from(q); else W.pace(d<.04?1:clamp(1-(e-.04*Math.sign(e))*2.2,.55,1.3)); } }
  // he has heard somebody run
  function rush(){ const b=RUSH[hard()], s=Math.max(t+.05,U.n?0:.30), was=U.n?U.up[U.n-1]:1; for(let n=U.n;n<10;n++){ U.at[n]=s+(n-U.n)*b; U.len[n]=b; U.up[n]=tape(TAPE[hard()],n-U.n); } if(U.n<10) talk(U.n,was); U.last=s+(10-U.n)*b+.05; U.quick=1; el.className='quick'; if(!W) snd.one('inhale',f.x,f.z,1.5,1.1,14); note('hears you run',U.n); if(!U.heed){ U.heed=1; G.say('뛰는 소리를 들었어. 말이 빨라졌어!',2.2); } }
  function look(long){ set('look'); U.sees=U.T+SEES[hard()]+(U.round||U.turns>1?0:.12); /* the very first time he is a little slower to notice */ U.eyes=null; U.side=Math.random()<.5?1:-1; U.T0=long?rand(2.2,3.2):rand(1.5,2.7); U.peer=U.round>1&&U.peers<2&&D()>2.4&&(U.turns===2||Math.random()<.35); el.className='seen'; dark(false); snd.crack(f.x,f.z,2.0); snd.one('bone0',f.x,f.z,1.5,.8,16); buzz(30); }
  // who moves now? a step, and from the second round on also a turn of the head. whoever has let go in time may come to rest, but nobody creeps
  function moves(){ U.eyes??=[me.ty,me.tp]; return speed()>.06+.24*Math.exp(-7*(U.T-U.sees))?'step':U.round&&(Math.abs(me.ty-U.eyes[0])>HEAD[hard()]||Math.abs(me.tp-U.eyes[1])>HEAD[hard()])?'turn':''; }
  function caught(why){ U.lost=false; U.strikes++; U.close=D()<2.4; snd.sting(f.x,f.z); buzz([60,40,120]); row().textContent=why==='turn'?'고개 돌렸어':'움직였어'; el.className='seen'; note('caught',why,+speed().toFixed(2),U.round+1); set('moved'); }
  // ---------- how he stands: long arms up on the pillar, the face between them. only the head comes round
  const up=k=>{ const {cx,cz,dx,dz,yaw}=A, rx=Math.cos(yaw), rz=Math.sin(yaw); for(const [S,q] of [['Left',-1],['Right',1]]) f.reach(S+'Arm',S+'ForeArm',S+'Hand',f.in([cx+dx*.05+rx*q*.20,2.02,cz+dz*.05+rz*q*.20]),add(f.at(S+'Arm'),[.1,-.3,q*.6]),k); };
  function pose(dt){ const {cx,cz,dx,dz,yaw}=A, k=U.arms; f.y=0;
    if(U.near){ /* too late: his face is right before yours */ const y=me.yaw; f.yaw=y+Math.PI; f.x=me.x; f.z=me.z; f.pose('bend',2.7); f.fk(); face([cam.x+Math.sin(y)*.58,cam.y-.02+.010*Math.sin(U.T*41),cam.z-Math.cos(y)*.58],2.6,.40+.05*Math.sin(U.T*47)); f.jaw(.62+.05*Math.sin(U.T*53)); f.send(); return; }
    if(U.go>0) return over(dt);
    f.x=cx+dx*.60; f.z=cz+dz*.60; f.yaw=yaw+Math.PI*U.turn*U.side; f.pose('stalk',.8+.12*Math.sin(U.T*.9)); if(U.bend>0) f.pose('bend',2.7,U.bend); f.fk();
    if(k>.01) up(k);
    if(U.head>.01){ const g=2.75*U.head*U.side; f.spin('Neck',about([0,1,0],-g*.42)); f.fk(); f.spin('Head',about([0,1,0],-g*.58)); f.fk(); f.look(eye(),U.head,.9,.18*Math.sin(U.T*1.3)); } else if(U.turn>.5) f.look(eye(),1,1.5,.12*Math.sin(U.T)); else f.look([cx,1.55+.5*(U.quick&&U.m==='line'?1:0),cz],.9,.8); f.jaw(.10+.10*U.head); f.send(); }
  // the whole body is moved so that the eyes are where they should be; k: how far it has got
  function face(q,max,tilt,k=1){ for(let n=0;n<2;n++){ const h=f.out(add(f.at('Head'),qrot(f.rot('Head'),f.F.eye))); f.x+=(q[0]-h[0])*k; f.y+=(q[1]-h[1])*k; f.z+=(q[2]-h[2])*k; f.look(eye(),1,max,tilt); } }
  // he comes over, with long steps, and looks into your face
  function over(dt){ const W=U.walk, l=Math.hypot(me.x-W.x,me.z-W.z)||1, ux=(me.x-W.x)/l, uz=(me.z-W.z)/l; let px=ux, pz=uz; if(l>1.8){ const p=app.HU.net.next(F,W.x,W.z,18), q=p?Math.hypot(p[0]-W.x,p[1]-W.z):0; if(q>.01){ px=(p[0]-W.x)/q; pz=(p[1]-W.z)/q; } } const w=wrap(Math.atan2(px,-pz)-W.yaw), v=W.there?0:clamp(.8+(l-STOP)*.32,0,3.3)*clamp(Math.cos(w)*1.3,.03,1); W.yaw+=clamp(w,-dt*4.5,dt*4.5); W.v+=(v-W.v)*(1-Math.exp(-dt*4)); { const m=Math.min(W.v*dt,Math.max(0,l-STOP)); W.x+=px*m; W.z+=pz*m; }
    const g=ss(.05,.8,W.v), k=ss(0,1.15,U.stare), was=U.ph; U.ph+=dt*W.v/1.02; f.x=W.x; f.y=0; f.z=W.z; f.yaw=W.yaw; f.pose('stalk',U.ph); f.pose('bend',1.2+2.75*k,1-g); f.fk();
    if(g>.02){ const T={}; f.h[1]-=.034*g; for(const S of ['Left','Right']) T[S]=[f.at(S+'Foot'),f.rot(S+'Foot')]; f.fk(); for(const [S,q] of [['Left',-1],['Right',1]]){ const [a,w]=T[S], h=f.at(S+'UpLeg'); f.reach(S+'UpLeg',S+'Leg',S+'Foot',[a[0]*(1+.62*g),a[1],a[2]],add(h,[.9,-.2,q*.10])); f.spin(S+'Foot',qmul(w,qinv(f.rot(S+'Foot')))); f.fk(); } if(Math.floor(U.ph/1.0165)!==Math.floor(was/1.0165)) snd.tread(f.x,f.z,1.1); }
    if((U.arms*=Math.exp(-dt*4))>.02) up(U.arms); if(k>0){ const s=Math.sin(U.stare*1.15), y=Math.atan2(ux,-uz)+Math.PI, d=.60-.10*k; face([cam.x+Math.sin(y)*d+Math.cos(y)*.10*s,cam.y+.02+.015*Math.sin(U.T*1.7),cam.z-Math.cos(y)*d+Math.sin(y)*.10*s],1.6,.42*s*k,k); f.jaw(.08+.22*k*ss(1.4,2.4,U.stare)); } else { /* his face has been on you before the rest of him has turned */ const a=wrap(Math.atan2(ux,-uz)-W.yaw), e=a-clamp(a,-.9,.9); if(e){ f.spin('Neck',about([0,1,0],-e*.42)); f.fk(); f.spin('Head',about([0,1,0],-e*.58)); f.fk(); } f.look(eye(),1,1.5,.10*Math.sin(U.T*1.1)); f.jaw(.12); } f.send(); }
  const out=v=>app.veil(v?.012:1);
  U.step=dt=>{ if(!U.on) return; U.T+=dt; t+=dt; G.t+=dt; const v=speed(), m=U.m, k=1-Math.exp(-dt*26), near=D()<1.45;
    { const n=Math.floor(me.ph/Math.PI); if(n!==foot){ foot=n; if(v>.35) snd.step(G.floorOf(me.x,me.z),Math.min(1,.45+v*.25)); } }
    // nobody walks out of the game
    if(['line','look','back'].includes(m)){ const a=(me.x-A.cx)*A.dx+(me.z-A.cz)*A.dz, b=Math.abs((me.x-A.cx)*A.dz-(me.z-A.cz)*A.dx); if(a>A.L+3||b>4.2){ U.lost=true; set('moved'); } }
    // whoever runs is heard, also between two lines
    U.heard=m!=='line'&&m!=='back'?0:v>2.3?U.heard+dt:Math.max(0,U.heard-dt*2);
    if(m==='dark'){ if(t>.9){ out(0); /* where one is comes before what one has to do */ U.tell=G.new?2.7:0; G.say(U.tell?'아까 거기가 아니야… 저 끝에 누가 서 있어':TELL[0],U.tell||4); U.wait=2.2+U.tell; set('wait'); } }
    else if(m==='wait'){ app.stuck=.1; if(U.tell&&t>U.tell){ U.tell=0; G.say(TELL[0],4); } if(t>U.wait) begin(); }
    else if(m==='line'){ app.stuck=0; while(U.n<10&&t>=U.at[U.n]) syl(U.n++); if(near) return meet(); if(U.heard>.18&&!U.quick) rush(); if(t>U.last) look(U.quick); }
    else if(m==='look'){ U.head+=(1-U.head)*k; if(near&&v<.3&&t>.5) return meet(); if(U.T>U.sees&&moves()) caught(moves()); else if(U.peer&&t>.9) come(); else if(t>U.T0){ el.className='seen off'; snd.crack(f.x,f.z,1.1); set('back'); } }
    else if(m==='come'){ if(moves()) caught(moves()); else { const W=U.walk; if(Math.hypot(me.x-W.x,me.z-W.z)<STOP+.06) W.there=(W.there||0)+dt; if(W.there>.4){ snd.crack(f.x,f.z,1.5); snd.one('breath',f.x,f.z,1.1,.8,4); set('stare'); } } }
    else if(m==='stare'){ U.stare+=dt; if(moves()) caught(moves()); else { if(U.stare>1.9&&!U.crk){ U.crk=1; snd.crack(f.x,f.z,1.2); } if(U.stare>1.1+STARE[hard()]) leave(); } }
    else if(m==='back'){ U.head*=1-k; if(near) return meet(); if(t>U.rest){ U.head=0; U.rest=.34; begin(); } }
    else if(m==='moved'){ const end=!U.lost, q=U.close?{o:.35,n:.55,s:.62,c:1.25,e:1.8}:{o:.75,n:1.5,s:1.9,c:2.45,e:3.0}; if(end&&t<q.o&&!U.go) U.head+=(1-U.head)*k; if(t>q.o&&!U.o){ U.o=1; out(1); el.className='off'; snd.crack(f.x,f.z,1.6); if(!end){ home(); U.head=0; } }
      if(!end){ if(t>1.75){ U.o=0; out(0); G.say('도망은 못 가나 봐. 다시 처음이야',3); U.wait=1.5; dark(false); set('wait'); } }
      else { if(t>q.n&&!U.near){ U.near=1; f.front=true; dark(false); snd.crack(me.x,me.z,2); } if(t>q.s&&U.o===1){ U.o=2; app.veil(.8); snd.one('moan',f.x,f.z,2,1.4,8); } if(U.near) me.tp=me.pitch=0; if(t>q.c&&U.o===2){ U.o=3; out(1); snd.caught?.('long'); } if(t>q.e) return finish(false); } }
    // not yet: his head is about to come round, and the lamps go out. somewhere else he begins again
    else if(m==='slip'){ app.stuck=.2; U.head=.30*ss(.3,1.1,t); if(t>1.1&&!U.o){ U.o=1; out(1); snd.trip(f.x,f.z,1); snd.crack(f.x,f.z,1.6); } if(t>1.7) move(); }
    else if(m==='move'){ app.stuck=.2; if(U.ask){ const q=U.ask; U.ask=0; U.o=0; out(0); if(q==='met') set('met'); else { G.say(TELL[U.round],4.2); U.wait=2.4; set('wait'); } } }
    else if(m==='met'){ app.stuck=.2; // he turns round, and this time somebody is there
      U.head*=1-k; if(t>1.1){ U.arms+=(0-U.arms)*(1-Math.exp(-dt*3)); U.turn=ss(1.1,3.0,t); } if(t>3.1) U.bend=ss(3.1,4.6,t); const y=Math.atan2(f.x-me.x,-(f.z-me.z)); me.ty+=wrap(y-me.ty)*(1-Math.exp(-dt*3)); { const h=f.out(f.at('Head')); me.tp+=(Math.min(.8,Math.atan2(h[1]+.05-cam.y,Math.hypot(h[0]-me.x,h[2]-me.z)))-me.tp)*(1-Math.exp(-dt*3)); } if(t>4.9&&!U.said){ U.said=1; G.say('“돌아봤는데… 이번엔 있네”',4.4); if(V.word) snd.speak(...V.word,f.x,f.z,.15,LOUD*1.15,22); else snd.one('moan',f.x,f.z,.7,.72,6); } if(t>8.7&&!U.o){ U.o=1; out(1); snd.relay?.(f.x,f.z,1.2); f.on=false; } if(t>10){ out(0); set('done'); } }
    else if(m==='done'){ if(t>.8&&!U.bye){ U.bye=1; G.say('…갔어',2); } if(t>2.8) return finish(true); }
    if(U.on&&f){ pose(dt); voice(); } snd.listen(me,dt,{lamps:U.out?[]:app.HERE.lamps,flick:app.flick(),veil:U.o?0:1,odd:0,hush:U.out||!['dark','wait','line','back'].includes(U.m)}); };
  // he lets go of the wall and walks up to whoever stands there
  function come(){ F??=app.HU.net.make(); app.HU.net.fill(F,me.x,me.z); U.peers++; U.walk={x:f.x,z:f.z,yaw:f.yaw+.25*U.side,v:0,there:0}; U.go=1; U.stare=0; U.crk=0; el.className='seen off'; G.say('이리 온다… 움직이지 마',2.6); snd.crack(f.x,f.z,1.4); set('come'); }
  // the lamps go out, and his steps go back to the wall
  function leave(){ const W=U.walk, x=f.x, z=f.z; dark(true); for(let i=0;i<5;i++) setTimeout(()=>{ if(U.on&&U.out) snd.tread(x+(A.cx+A.dx*.6-x)*(i+1)/5,z+(A.cz+A.dz*.6-z)*(i+1)/5,1.2); },90+i*190); U.go=0; U.stare=0; U.head=0; U.rest=1.1; set('back'); }
  function meet(){ el&&(el.className='off'); dark(false); me.vx=me.vz=0; snd.one('inhale',f.x,f.z,1.2,.8,6); note('reached',U.round+1); set(U.round<2||G.tale('long')?'slip':'met'); }
  function move(){ set('move'); (async()=>{ G.dark=true; const last=U.round>1; if(last) await tale(); else await app.shard?.show('long',U.round); if(!U.on) return; if(!last){ U.round++; const was=A; if(!place()){ A=U.A=was; home(); } await app.light(); if(!U.on) return; } G.dark=false; app.release?.(); U.ask=last?'met':'on'; })(); }
  const finish=v=>{ const r=U.r; U.r=null; U.m='over'; r?.(v); };
  U.bout=async(who,ready)=>{ V.load(); U.log=[]; Object.assign(U,{T:0,m:'dark',round:0,spots:[],strikes:0,side:1,near:0,o:0,said:0,heed:0,bye:0,ask:0,rest:.5,out:undefined,lost:false}); if(!place()){ note('no room'); return false; } app.guide?.off(true); await app.light(); app.release?.(); document.body.classList.add('play'); f=BO.make('long'); f.s=2.8; U.f=f; f.x=A.cx+A.dx*.6; f.z=A.cz+A.dz*.6; foot=Math.floor(me.ph/Math.PI); dark(false); U.on=true; set('dark'); out(1); pose(0); ready?.(); return new Promise(r=>{ U.r=r; }); };
  U.end=()=>{ W?.cut(.05); W=null; document.body.classList.remove('play'); if(f){ BO.drop(f); f=null; } if(el){ el.remove(); el=null; } app.night.enter(); app.dim=1; app.stuck=0; U.on=false; app.veil(1); };
  return U; }
