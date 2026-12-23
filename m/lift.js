// the elevator. it brings you to a floor, waits somewhere else on it, and only ever goes up
export function lift(app,G,MK){
  const {M,HERE,me,snd,RUN,$}=app, H=M.H, N=Math.PI/2, rand=(a,b)=>a+Math.random()*(b-a), ss=(a,b,x)=>{ const t=Math.max(0,Math.min(1,(x-a)/(b-a))); return t*t*(3-2*t); }, cell=v=>Math.floor(v/H), key=(i,j)=>i+','+j;
  const U={at:null,from:null,ride:null,moves:0,log:[],bars:[]}; let old=[], stale=true, near=0, met=false, lost=0, out=0, still_=0, ghost=null;
  const note=(...a)=>{ U.log.push([+G.t.toFixed(1),...a]); if(U.log.length>50) U.log.shift(); }, buzz=p=>{ try{ navigator.vibrate?.(p); }catch(e){} };
  // floors are counted upwards: B4, B3, B2, B1, and then the street
  const low=n=>4-(n%4), last=(n=RUN.lv)=>n%4===3; app.floor=(n=RUN.lv)=>`지하 ${low(n)}층`;
  // ---------- one elevator: the cell in front of it, on which side of that the door is, the cell behind that holds the cabin
  function make(i,j,o,s){ const yaw=o?(s<0?0:Math.PI):(s<0?N:-N), L={i,j,o,s,yaw,ci:o?i:i+(s<0?-1:1),cj:o?j+(s<0?-1:1):j,w:[o,o?i:i+(s<0?0:1),o?j+(s<0?0:1):j],x:o?(i+.5)*H:(i+(s<0?0:1))*H,z:o?(j+(s<0?0:1))*H:(j+.5)*H,k:0,to:0,gap:false,on:true,num:low(RUN.lv)===4?0:4-low(RUN.lv),up:false}; L.c=Math.cos(yaw); L.n=Math.sin(yaw); return L; }
  const out_=(L,a,b)=>[L.x+L.c*a+L.n*b,L.z-L.n*a+L.c*b], in_=(L,x,z)=>[L.c*(x-L.x)-L.n*(z-L.z),L.n*(x-L.x)+L.c*(z-L.z)], box=(L,a,b,c,d)=>{ const p=out_(L,a,b),q=out_(L,c,d); return [Math.min(p[0],q[0]),Math.min(p[1],q[1]),Math.max(p[0],q[0]),Math.max(p[1],q[1])]; };
  U.world=out_; U.local=in_; const inside=L=>{ const [a,b]=in_(L,me.x,me.z); return Math.abs(a)<.82&&b<-.28&&b>-1.7; }; U.inside=()=>!!(U.ride||(U.from&&U.from.gap&&inside(U.from))||(U.at&&U.at.gap&&inside(U.at)));
  // the walls around it, the lamp in it and what is built into the two cells
  function carve(L,light=true){ const side=[[0,L.ci,L.cj],[0,L.ci+1,L.cj],[1,L.ci,L.cj],[1,L.ci,L.cj+1]]; for(const q of side) M.force(...q,q.join()===L.w.join()&&L.gap?[H/2-.47,H/2+.47,2.135]:M.NONE); const [lx,lz]=out_(L,0,-.87); M.cabin(L.ci,L.cj,{x:lx,z:lz,y:2.29,ax:L.o?0:1,type:1,lit:L.gap?1:0,c:[2.9,3.0,2.8]});
    const t=(k,a,b,y=0,yw=0)=>{ const [x,z]=out_(L,a,b); return {k,x,y,z,yaw:L.yaw+yw,s:1,far:62}; }, F={t:[t(L.on?'liftF':'liftX',0,0)],l:[]}, C={t:[],l:[],r:[]}; if(L.on){ const [x,z]=out_(L,.255,.20); F.l.push({k:'lan',bare:1,x,y:2.37,z,r:.30,c:[.0045,.030,.0125]}); }
    if(L.gap){ C.t.push(t('cab',0,0)); C.r.push(box(L,-1.0,-1.78,1.0,-1.585),box(L,-.98,-1.7,-.765,-.10),box(L,.765,-1.7,.98,-.10),box(L,-.98,-.17,-.45,-.09),box(L,.45,-.17,.98,-.09)); } else F.t.push(t('leafL',0,.106),t('leafR',0,.106)); M.EXTRA.set(key(L.i,L.j),F); M.EXTRA.set(key(L.ci,L.cj),C); if(light){ app.redo([[L.i,L.j],[L.ci,L.cj]],1); app.B_().change([[L.i,L.j],[L.ci,L.cj]],3); } stale=true; }
  // a lamp behind shut doors is not seen: from inside only the one in the cabin, from outside not that one
  U.hides=l=>{ for(const L of [U.at,U.from]) if(L&&L.gap&&L.k<.30){ const mine=Math.abs(l.x-L.x-L.n*-.87)<.05&&Math.abs(l.z-L.z-L.c*-.87)<.05; if(inside(L)?!mine:mine) return true; } return false; };
  U.within=()=>{ for(const L of [U.at,U.from]) if(L&&L.gap&&inside(L)) return L; return null; };
  U.keep=()=>{ const K=[]; for(const L of [U.at,U.from]) if(L) for(const [a,b] of [[L.i,L.j],[L.ci,L.cj]]) for(const [x,y] of [[0,0],[1,0],[0,1],[-1,0],[0,-1]]) K.push(key(a+x,b+y)); return K; };
  // it stops working: shut for good, dark display
  function quit(L){ L.gap=false; L.on=false; L.k=L.to=0; carve(L); if(U.at===L) U.at=null; if(U.from===L) U.from=null; G.rekeep(); note('out of order',L.i,L.j); }
  // ---------- where one can be: a wall that is closed, a cell behind it that nobody needs
  function seat(lo,hi,o={}){ const ci=cell(me.x),cj=cell(me.z),R=Math.min(hi+3,13),f=M.steps(ci,cj,R),S=o.S||G.sight(),L=[], shy=(i,j)=>{ for(let b=-1;b<=1;b++) for(let a=-1;a<=1;a++) if(S.has(key(i+a,j+b))) return true; return false; }, home=(i,j)=>Math.abs(i-.5)<=3.6&&Math.abs(j-1)<=3.6, taken=(i,j)=>M.EXTRA.has(key(i,j))||M.isCabin(i,j);
    for(let j=cj-R;j<=cj+R;j++) for(let i=ci-R;i<=ci+R;i++){ const n=f(i,j); if(n<lo||n>hi||home(i,j)||shy(i,j)||taken(i,j)||MK.holds(i,j)) continue; for(const [q,s] of [[0,-1],[0,1],[1,-1],[1,1]]){ const c=make(i,j,q,s); if(M.side(...c.w)[2]!==0||(!(c.ci&1)&&!(c.cj&1))||home(c.ci,c.cj)||shy(c.ci,c.cj)||taken(c.ci,c.cj)||MK.holds(c.ci,c.cj)||MK.holds(c.ci+1,c.cj)||MK.holds(c.ci,c.cj+1)) continue; const w=(o.fix?M.rnd(i*4+q*2+(s>0?1:0),j,931):Math.random())+Math.abs(n-(lo+hi)*.55)*.06+(!o.fix&&G.SEEN.has(key(i,j))?.4:0)+(M.zone(i,j)===1?.12:0); L.push([w,c,n]); } }
    L.sort((a,b)=>a[0]-b[0]); const count=()=>{ const g=M.steps(ci,cj,R); let k=0; for(let j=cj-R;j<=cj+R;j++) for(let i=ci-R;i<=ci+R;i++) if(g(i,j)>=0) k++; return k; }, was=count();
    for(const [,c,n] of L.slice(0,90)){ // nothing in front of it, nothing that reaches into it
      const A=box(c,-.80,.02,.98,1.75),B=box(c,-1.02,-1.85,1.02,-.05); let bad=false; for(let y=-2;y<=2&&!bad;y++) for(let x=-2;x<=2&&!bad;x++){ const a=c.i+x,b=c.j+y; if(a===c.ci&&b===c.cj) continue; for(const t of app.cellAt(a,b).items){ const Q=t.box,y0=t.y+t.m.lo[1]*(t.d[10]||1),y1=y0+t.m.sp[1]*(t.d[10]||1); if(y1<.05) continue; if(y0<2.5&&Q[2]>A[0]&&Q[0]<A[2]&&Q[3]>A[1]&&Q[1]<A[3]){ bad=true; break; } if(y0<2.4&&Q[2]>B[0]&&Q[0]<B[2]&&Q[3]>B[1]&&Q[1]<B[3]){ bad=true; break; } } } if(bad) continue; const P=out_(c,0,.9); if(!M.free(P[0]-.6,P[1]-.6,P[0]+.6,P[1]+.6)) continue;
      if(o.room){ let k=0; for(let q=0;q<30;q++){ const r=rand(1.2,3.4),t=rand(-1.25,1.25),g=out_(c,Math.sin(t)*r,Math.cos(t)*r); if(M.free(g[0]-.3,g[1]-.3,g[0]+.3,g[1]+.3)&&M.sees([P[0],1.4,P[1]],[g[0],1.4,g[1]])) k++; } if(k<o.room) continue; }
      // the cell behind it is closed off: the rest must stay connected
      const E=[[0,c.ci,c.cj],[0,c.ci+1,c.cj],[1,c.ci,c.cj],[1,c.ci,c.cj+1]], F0=E.map(q=>M.FORCE.get(q.join())); for(const q of E) M.force(...q,M.NONE); const g=M.steps(ci,cj,R), ok=g(c.i,c.j)>=0&&was-count()<=3; if(ok) return Object.assign(c,{steps:g(c.i,c.j)}); E.forEach((q,k)=>{ if(F0[k]) M.force(...q,F0[k]); else { M.FORCE.delete(q.join()); M.forget(...q); } }); } return null; }
  function open(L){ L.gap=true; L.on=true; carve(L); G.rekeep(); }
  const place=(lo,hi,o)=>{ for(const k of [0,2,4]){ const c=seat(lo,Math.min(hi+k,13),o); if(c){ c.k=c.to=1; open(c); U.at=c; met=false; lost=0; note('waits',c.i,c.j,'steps',c.steps); return c; } } note('no place'); return null; }; U.place=place; U.seat=seat;
  U.dist=()=>U.at?Math.hypot(U.at.x-me.x,U.at.z-me.z):99; const seen=()=>{ const L=U.at; if(!L) return false; return [[0,.35,1.3],[-.3,.35,1.8],[.3,.35,1.8],[0,.35,.5]].some(([a,b,y])=>{ const [x,z]=out_(L,a,b); return M.sees([me.x,1.55,me.z],[x,y,z],20); }); }; U.seen=seen;
  // ---------- the button in your hand calls it: it answers where it is
  U.call=()=>{ const L=U.at; if(!L){ G.say('아무 소리도 안 나네… 조금 더 걸어 보자',2.6); if(!U.ride) place(6,11); return; } if(U.moves>0&&U.dist()<16&&!seen()){ const c=U.at; if(!shown(c)&&again()) U.moves--; } const A=U.at; snd.ding(A.x,A.z); app.HU?.noise(A.x,A.z,30); buzz(18); A.wink=G.t; G.say(`띵 소리다! ${G.where(A.x,A.z)}`,3); note('answers',+U.dist().toFixed(1)); };
  const shown=L=>{ const S=G.sight(); return S.has(key(L.i,L.j)); };
  // it goes away to another place while nobody looks
  function again(){ const L=U.at; U.at=null; const c=place(7,11); if(!c){ U.at=L; return false; } quit(L); return true; }
  // or shuts in your face
  function away(){ const L=U.at; U.moves--; L.to=0; L.gone=true; snd.liftDoor(L.x,L.z,0); note('shuts in your face',+U.dist().toFixed(1)); }
  // ---------- up
  const LINE=()=>['','지하 3층이야. 바닥이 다 젖어 있네',G.with('지하 2층… 불이 거의 다 나갔어. 손전등을 켜자','F'),'지하 1층! 한 층만 더 올라가면 밖이야','또 지하 4층이라고? …아까랑 뭔가 달라'];
  U.line=n=>{ const L=LINE(); return n<L.length?L[n]:n%4===0?L[4]:'또 한 층 올라왔어. 이번엔 진짜 나갈 수 있을까'; };
  const voice=(k,t)=>{ snd.announce?.(k); if(t) G.say(`“${t}”`,2.6); };
  U.go=()=>{ const L=U.at; if(U.ride||!L||!L.gap||G.hold) return; if(last()){ L.final=true; app.end?.ready(); } U.ride={m:'shut',t:0,L}; L.to=0; snd.click(); snd.liftDoor(L.x,L.z,0); voice('close','문이 닫힙니다.'); note('doors close'); };
  U.offer=()=>{ const L=U.at; if(!L||U.ride||!L.gap||L.to<1||!inside(L)) return null; return {text:'올라가기',ride:1,run:()=>U.go()}; };
  function swap(){ // in the dark the cabin becomes the one of the next floor
    const R=U.ride,L=R.L,[a,b]=in_(L,me.x,me.z); RUN.lv++; app.save(); M.setSeed(RUN.seed,RUN.lv); MK.fresh(); app.fresh(); U.at=null; const A=make(0,0,1,-1); U.from=A; A.num=L.num; A.up=true; A.k=A.to=0; A.gap=true; carve(A,false); const p=out_(A,a,b); me.x=p[0]; me.z=p[1]; const d=L.yaw-A.yaw; me.yaw+=d; me.ty+=d; me.vx=me.vz=0; R.L=A; R.swapped=true; app.around(cell(me.x),cell(me.z)); app.hurry=true; G.enter(true,true); note('floor',RUN.lv); }
  const lamp=v=>app.veil(v);
  // what happens between two floors: something every time, never the same twice in a row
  const EV=['ghost','stuck'];
  function event(R,dt){ const t=R.t-R.e0, e=R.ev; if(t<0) return; if(e==='stuck'){ if(!R.a){ R.a=1; snd.liftJolt(1); snd.motor(0); buzz([80,40,160]); app.lurch0=-.03; } lamp(t<.25||t>1.9?1:t<.9?.012:t<1.05?.6:.012); if(t>1.0&&!R.b){ R.b=1; for(let k=0;k<4;k++) setTimeout(()=>snd.knock?.(...out_(R.L,rand(-.5,.5),-2.2)),k*330); } if(t>2.5&&!R.c){ R.c=1; lamp(1); snd.liftJolt(.7); snd.motor(1); app.lurch0=.015; } R.shake=t<2.4?0:.6; if(t>3.1) R.ev=null; }
    if(e==='ghost'){ if(!R.a){ R.a=1; snd.blink(); } lamp(t<.75?.010:t<3.0?1:t<3.45?.010:1); if(t>.45&&!R.b){ R.b=1; appear(R.L); } if(t>.9&&!R.c&&ghost){ R.c=1; snd.gasp?.(ghost.x,ghost.z); } if(ghost) breathe(t); if(t>3.12&&ghost){ vanish(); } if(t>3.5) R.ev=null; } }
  // somebody in the corner, face to the wall
  function appear(L){ const BO=app.BO; if(!BO.C||!BO.dressed) return; let best=null; const [pa,pb]=in_(L,me.x,me.z); for(const [a,b] of [[.50,-1.32],[-.50,-1.32],[.52,-.46],[-.42,-.50]]){ const [x,z]=out_(L,a,b),d=Math.hypot(a-pa,b-pb), s=d+(app.inView(x,1.3,z,.1)?1.4:0); if(d>.62&&(!best||s>best[0])) best=[s,x,z,a,b]; } if(!best) return; const f=ghost=BO.make('woman'); f.s=1.72; f.x=best[1]; f.y=0; f.z=best[2]; const q=out_(L,Math.sign(best[3])*.9,best[4]<-.9?-1.8:.1); f.yaw=Math.atan2(q[0]-f.x,-(q[1]-f.z)); note('somebody is in the cabin'); breathe(0); }
  const breathe=t=>{ const f=ghost; if(!f) return; f.pose('stand',2+.8*Math.sin(t*1.3)); f.fk(); f.look(f.out([.40,.02,0]),.55,1.4,.10*Math.sin(t*2.3)); f.send(); };
  const vanish=()=>{ if(ghost){ app.BO.drop(ghost); ghost=null; } };
  function riding(dt){ const R=U.ride,L=R.L; R.t+=dt; if(R.m==='shut'){ if(L.k<=0){ R.m='up'; R.t=0; const H_=app.HU, after=H_.list.some(b=>!b.tame&&Math.hypot(b.x-L.x,b.z-L.z)<7); H_.clear(); H_.quiet=true; snd.liftJolt(.5); if(after){ note('hands on the door'); for(let k=0;k<5;k++) setTimeout(()=>{ snd.knock?.(...out_(L,rand(-.3,.3),.5)); app.lurch0=.006; },200+k*210); R.t=-1.3; } R.ev=EV[(RUN.lv+Math.floor(M.rnd(RUN.lv,3,941)*3))%EV.length]; R.e0=3.0; if(L.final) R.ev=null; } return; }
    if(R.m==='up'){ if(R.t<0) return; const t=R.t; if(!R.s){ R.s=1; voice('up','올라갑니다.'); L.up=true; stale=true; snd.motor(1); app.lurch0=-.022; } R.shake=R.ev&&t>R.e0?R.shake:.55; if(!L.final){ if(!R.swapped){ if(t>.55){ lamp(.008); if(t>.70) swap(); } } else if(t>1.05&&!R.lit){ R.lit=1; lamp(1); } if(R.lit&&t<1.7) lamp(Math.sin(t*61)>.3?.45:1); else if(R.lit&&!R.lit2){ R.lit2=1; lamp(1); } if(R.ev) event(R,dt); else if(t>4.2&&!R.n){ R.n=1; R.nT=t; R.L.num=low(RUN.lv)===4?0:4-low(RUN.lv); stale=true; snd.click(); }
        const left=app.B_().left(); if(!R.ev&&R.n&&t>Math.max(7.2,R.nT+1.6)&&(left<500||t>16)){ R.m='stop'; R.t=0; snd.motor(0); snd.liftJolt(.6); app.lurch0=.016; } }
      else { // the last one goes all the way
        const from=4-low(RUN.lv), all=4-from, step=Math.min(all,Math.floor(t/1.9)); if(step!==R.n){ R.n=step; L.num=from+step; stale=true; if(step) snd.click(); } if(t>all*1.9+2.2){ R.m='stop'; R.t=0; snd.motor(0); snd.liftJolt(.5); } } return; }
    if(R.m==='stop'){ R.shake=0; if(R.t>.5&&!R.d){ R.d=1; const n=L.final?'g1':'b'+low(RUN.lv); snd.ding(L.x,L.z); voice(n,L.final?'1층입니다. 문이 열립니다.':`${app.floor()}입니다. 문이 열립니다.`); L.up=false; stale=true; } if(R.t>2.4&&!R.o){ R.o=1; if(L.final){ U.ride=null; app.end.finish(); return; } L.to=1; snd.liftDoor(L.x,L.z,1); app.hurry=false; } if(R.o&&L.k>=1){ U.ride=null; app.HU.quiet=false; app.HU.next=G.t+rand(7,12); out=0; const n=RUN.lv; setTimeout(()=>{ if(!G.hold) G.say(U.line(n),4); },350); } } }
  // the first floor: the doors open and you are there
  // on the very first one the room before the elevator has a wall straight ahead, a lamp over it, and on it what one has to know
  const lobby=()=>{ MK.unsign(); if(RUN.lv) return; M.force(1,0,1,M.NONE); M.spot(0,0,{x:H/2,z:H/2-.05,y:2.566,ax:0,type:0,lit:1,c:[1,1.04,.95],rail:1}); if(app.how) MK.sign(app.how,{k:'w',o:1,i:0,j:1,s:0,u:H/2,y:1.99,w:1.85}); };
  U.arrive=again_=>{ const A=make(0,0,1,-1); U.from=A; A.gap=true; A.k=A.to=0; out=0; carve(A,!!again_); const p=out_(A,0,-1.06); Object.assign(me,{x:p[0],z:p[1],yaw:Math.PI,ty:Math.PI,pitch:-.02,tp:-.02,vx:0,vz:0}); U.first={t:again_?-1e9:0}; };
  // the bell, and the doors open: now
  U.doors=()=>{ if(U.first) U.first.t=0; };
  U.enter=(first,riding_)=>{ if(!riding_){ if(U.ride) lamp(1); U.ride=null; app.hurry=false; vanish(); snd.motor?.(0); app.lurch0=0; app.HU&&(app.HU.quiet=false); if(!first){ const L=U.at, S={S:M.viewSet(1.2,3.35)}; U.at=null; U.arrive(true); if(L&&L.final) U.at=L; else if(!place(7,11,S)) U.at=L; else if(L) quit(L); } } U.moves=Math.min(3,1+(RUN.lv>>1)); if(first){ lobby(); if(!riding_){ if(app.still){ const A=make(0,0,1,-1); A.on=false; U.from=null; carve(A,false); } else U.arrive(); } place(7,11,{fix:true,S:M.viewSet(1.2,3.35)}); } G.rekeep(); stale=true; };
  // ---------- the parts that move
  const NUM=n=>[(n%4)*68/1024,Math.floor(n/4)*44/1024];
  function parts(){ stale=false; const T=[]; for(const L of [U.at,U.from]){ if(!L||!L.gap||Math.hypot(L.x-me.x,L.z-me.z)>46) continue; const e=ss(0,1,L.k), add=(k,a,b,y,yw=0,o={})=>{ const [x,z]=out_(L,a,b),t=app.thing({k,x,y,z,yaw:L.yaw+yw,s:1,far:62,...o}); if(t) T.push(t); }; add('leafL',-.442*e,-.055,0); add('leafR',.442*e,-.055,0); const blink=!L.up||Math.sin(G.t*7)>-.35; add('num',-.075,.1385,2.365,0,{uv:NUM(L.num)}); add('num',.085,.1385,2.365,0,{uv:NUM(L.on&&blink?5:6)}); add('num',.075,-.1385,2.225,Math.PI,{uv:NUM(L.num)}); add('num',-.075,-.1385,2.225,Math.PI,{uv:NUM(L.up&&blink?5:6)}); add('num',-.615,-.152,1.385,Math.PI,{uv:NUM(L.num),s:1.05}); } HERE.lift=T; }
  U.bar=()=>{ U.bars.length=0; for(const L of [U.at,U.from]) if(L&&L.gap&&L.k<.72) U.bars.push(box(L,-.45,-.085,.45,-.025)); };
  let blinkT=0; U.step=dt=>{ for(const L of [U.at,U.from]) if(L&&L.k!==L.to){ const [a,b]=in_(L,me.x,me.z); if(L.to<L.k&&Math.abs(a)<.62&&b>-.34&&b<.40&&!L.gone){ L.to=1; if(U.ride&&U.ride.m==='shut') U.ride=null; } L.k+=Math.sign(L.to-L.k)*dt/(L.gone?1.15:1.55); if(Math.abs(L.k-L.to)<dt/1.2){ L.k=L.to; if(L.k===0) snd.liftShut(L.x,L.z); if(L.k===0&&L.gone){ quit(L); G.blink(); setTimeout(()=>{ if(!G.hold&&!U.at&&place(8,12)){ const A=U.at; snd.ding(A.x,A.z); app.HU?.noise(A.x,A.z,30); G.say(`어? 이번엔 다른 데서 났어. ${G.where(A.x,A.z)}`,3.4); } },1900); } } stale=true; }
    if((blinkT-=dt)<0){ blinkT=.12; if((U.at&&U.at.up)||(U.from&&U.from.up)) stale=true; if((near-=.12)<0){ near=1; stale=true; } } U.bar();
    // the way it sinks and trembles
    app.lurch0=(app.lurch0||0)*Math.exp(-dt*3.2); const s=U.ride?U.ride.shake||0:0; app.lurch=app.lurch0+s*(.0016*Math.sin(G.t*47)+.0011*Math.sin(G.t*71+1)); if(U.first){ const F=U.first; F.t+=dt; if(F.t>.9&&!F.a){ F.a=1; snd.ding(U.from.x,U.from.z); snd.announce?.('b'+low(RUN.lv)); } if(F.t>1.7){ U.from.to=1; snd.liftDoor(U.from.x,U.from.z,1); U.first=null; } }
    if(U.ride) riding(dt); if(stale) parts(); if(G.hold||U.ride) return;
    // the one you came with leaves when you have
    const A=U.from; if(A&&A.gap&&A.k>=1){ const [a,b]=in_(A,me.x,me.z); if(b>.5) out+=dt; if(out>1.3&&(b>1.5||b<-2)){ A.to=0; A.end=true; snd.liftDoor(A.x,A.z,0); } } if(A&&A.end&&A.k===0&&A.gap){ quit(A); }
    // the one that waits
    const L=U.at; if(L&&!L.gone&&L.to===1&&!L.final){ const d=U.dist(), see=d<24&&seen(); if(see){ met=true; lost=0; } else if(met) lost+=dt; if(U.moves>0&&see&&d<6.2&&app.inView(L.x,1.2,L.z,.8)) away(); else if(U.moves>0&&met&&lost>3&&d>9&&!shown(L)){ if(again()) U.moves--; } } if(!L&&!A?.gap&&(still_-=dt)<0){ still_=4; if(!U.at) place(6,12); }
    if(L&&L.to===1&&inside(L)){ L.wait=(L.wait||0)+dt; if(L.wait>4) U.go(); } else if(L) L.wait=0; };
  G.keepers.push(U.keep); G.more.push(U.offer); return U; }
