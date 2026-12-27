// the floor without current. three switchboards hang somewhere on its walls. each of them wakes the tubes around it, and whoever walks his rounds down there comes to see who that was. the elevator only comes when all three are on
import {PANEL} from './more.js'; const PIN=[.375,1.38,.10], DOWN=-.95, UP=.95, ARM=.172; // where the lever turns, how far, and where on it a hand is
export function power(app,G){
  const {M,me,snd,RUN,HERE}=app, H=M.H, N=Math.PI/2, cell=v=>Math.floor(v/H), key=(i,j)=>i+','+j, clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)), FAR=4.6, U={list:[],log:[],busy:null}; let F=null;
  const note=(...a)=>{ U.log.push([+G.t.toFixed(1),...a]); if(U.log.length>30) U.log.shift(); }, buzz=p=>{ try{ navigator.vibrate?.(p); }catch(e){} };
  U.here=()=>M.rule().dead===1; U.left=()=>U.here()?U.list.filter(p=>!p.on).length:0; U.ready=()=>U.left()===0;
  const out_=(L,a,b)=>[L.x+L.c*a+L.n*b,L.z-L.n*a+L.c*b], in_=(L,x,z)=>[L.c*(x-L.x)-L.n*(z-L.z),L.n*(x-L.x)+L.c*(z-L.z)];
  // one that hangs on a side of a cell, so far along it. the middle of it is the place, its front looks into the cell
  const make=(i,j,o,s,u)=>{ const yaw=o?(s<0?0:Math.PI):(s<0?N:-N), L={i,j,o,s,u,yaw,x:o?i*H+u:(i+(s<0?0:1))*H,z:o?(j+(s<0?0:1))*H:j*H+u,on:false,name:'배전반'}; L.c=Math.cos(yaw); L.n=Math.sin(yaw); L.still=()=>U.list.includes(L)&&!L.on; return L; };
  const box=(L,a,b,c,d)=>{ const p=out_(L,a,b),q=out_(L,c,d); return [Math.min(p[0],q[0]),Math.min(p[1],q[1]),Math.max(p[0],q[0]),Math.max(p[1],q[1])]; };
  // room for the thing itself and for whoever stands before it
  const fits=(L,wide)=>{ const A=box(L,-.42,.02,.46,.36), B=wide?box(L,-1.3,.10,1.3,3.6):box(L,-.42,.10,.42,1.25); for(let b=-1;b<=1;b++) for(let a=-1;a<=1;a++) for(const t of app.cellAt(L.i+a,L.j+b).items){ const Q=t.box, y0=t.y+t.m.lo[1]*(t.d[10]||1), y1=y0+t.m.sp[1]*(t.d[10]||1); if(y1<.05) continue; if(y0<2.0&&Q[2]>A[0]&&Q[0]<A[2]&&Q[3]>A[1]&&Q[1]<A[3]||y0<1.7&&y1>(wide?.75:.05)&&Q[2]>B[0]&&Q[0]<B[2]&&Q[3]>B[1]&&Q[1]<B[3]) return false; } const p=out_(L,0,.75); return M.free(p[0]-.45,p[1]-.45,p[0]+.45,p[1]+.45)&&app.HU.net.dist(F,p[0],p[1])<Infinity; };
  function seat(k,from,lo,hi,S){ const f=M.steps(from[0],from[1],12), L=[]; for(let j=-10;j<=12;j++) for(let i=-11;i<=12;i++){ const n=f(i,j); if(n<lo||n>hi||Math.max(Math.abs(i-.5),Math.abs(j-1))<=3.6||M.EXTRA.has(key(i,j))||M.isCabin(i,j)||S.has(key(i,j))||U.list.some(p=>Math.hypot(p.i-i,p.j-j)<5.5)) continue; for(const [o,s] of [[0,-1],[0,1],[1,-1],[1,1]]) if(M.side(o,o?i:i+(s<0?0:1),o?j+(s<0?0:1):j)[2]===0) L.push([M.rnd(i*4+o*2+(s>0?1:0),j,960+k)+Math.abs(n-(lo+hi)/2)*.05,i,j,o,s]); } L.sort((a,b)=>a[0]-b[0]); /* best where no car stands before it: then it is seen from afar */ for(const wide of [true,false]) for(const [,i,j,o,s] of L.slice(0,70)) for(const u of [H/2,H/2-.85,H/2+.85]){ const p=make(i,j,o,s,u); if(fits(p,wide)) return p; } return null; }
  // what hangs there: the cabinet, and a small lamp that shows whether it is on. in the dark one sees it from afar
  const hang=p=>{ const [x,z]=out_(p,PANEL.lamp[0],.42), [X,Z]=out_(p,0,M.TH); M.EXTRA.set(key(p.i,p.j),{t:[{k:p.on?'brk1':'brk0',x:X,y:0,z:Z,yaw:p.yaw,s:1,far:46}],l:[{k:'lan',bare:1,x,y:PANEL.lamp[1],z,r:.26,c:p.on?[.004,.028,.010]:[.052,.0026,.0014]}]}); };
  // the levers move by themselves: they are drawn beside what is worked out once for each cell
  U.show=null; const levers=()=>{ U.show=U.here()&&U.list.length?U.list.map(p=>{ const [x,z]=out_(p,PIN[0],M.TH+PIN[2]); p.a??=p.on?UP:DOWN; return p.it=app.thing({k:'lvr',x,y:PIN[1],z,yaw:p.yaw-N,s:1,far:46,uv:[(p.a/6.28+1)%1,0]}); }):null; }, swing=(p,a)=>{ p.a=a; if(p.it) p.it.d[8]=(a/6.28+1)%1; };
  const wake=(p,r)=>{ const L=M.wake(p.i,p.j,r); app.redo(L,0); app.B_().change(L,2); return L; };
  // ---------- a floor begins
  U.enter=first=>{ U.busy=null; if(!first) return; U.list=[]; U.show=null; if(!U.here()) return; const net=app.HU.net, S=M.viewSet(1.2,3.35); F=F||net.make(); for(let j=-12;j<=13;j++) for(let i=-12;i<=13;i++) app.cellAt(i,j); net.fill(F,1.2,3.4,2400); let from=[0,0]; for(let k=0;k<3;k++){ const p=seat(k,from,k?5:5,k?10:9,S)||seat(k,from,3,13,S)||seat(k,[0,0],3,13,S); if(!p) continue; p.k=k; p.on=!!((RUN.pw||0)>>k&1); U.list.push(p); hang(p); from=[p.i,p.j]; } levers(); app.redo(U.list.map(p=>[p.i,p.j]),0); for(const p of U.list) if(p.on) wake(p,FAR); if(U.list.length) app.B_().change(U.list.map(p=>[p.i,p.j]),2); note('hangs',...U.list.map(p=>key(p.i,p.j)+(p.on?' on':''))); };
  U.keep=()=>U.list.map(p=>key(p.i,p.j)); G.keepers.push(U.keep);
  // ---------- where to: the nearest one that is still off
  U.next=()=>{ const net=app.HU.net, P=app.HU.player(); let best=null; for(const p of U.list){ if(p.on) continue; const q=out_(p,0,.8), d=P.ok?net.dist(P,q[0],q[1]):Infinity, w=d<Infinity?d:200+Math.hypot(q[0]-me.x,q[1]-me.z); if(!best||w<best[0]) best=[w,p]; } return best?.[1]||null; };
  U.call=()=>{ const p=U.next(); if(!p) return false; app.lift.point(p,0); note('leads to',p.k); return true; };
  // ---------- the lever
  U.find=()=>{ if(U.busy||!U.here()||app.lift?.ride) return null; const fx=Math.sin(me.yaw), fz=-Math.cos(me.yaw); for(const p of U.list){ if(p.on) continue; const [a,b]=in_(p,me.x,me.z); if(Math.abs(a)<.85&&b>.15&&b<1.5&&-(fx*p.n+fz*p.c)>.35) return p; } return null; };
  U.offer=()=>{ const p=U.find(); return p?{text:'배전반 켜기',id:'brk',at:[p.x,1.35,p.z],run:()=>U.pull(p)}:null; }; G.more.push(U.offer);
  U.pull=p=>{ if(U.busy||p.on) return; U.busy={p,t:0,n:0}; app.release?.(); snd.one('latch',p.x,p.z,1.1,.8); snd.one('creak',p.x,p.z,.7,1.25); note('opens',p.k); };
  const SAY=['두 개 남았어','하나 남았어','됐다! 이제 엘리베이터가 올 거야'];
  // the right hand comes, closes round the red grip, throws it up and lets go
  function hand(p,t){ const Y=app.use; if(!Y?.ready()||t>1.62) return; const {ss,mix}=Y, a=p.a, c=Math.cos(a), s=Math.sin(a), [x,z]=out_(p,PIN[0]+.022,M.TH+PIN[2]+c*ARM), P=[x,PIN[1]+s*ARM,z], ax=out_(p,0,1), n=[ax[0]-p.x,0,ax[1]-p.z], A=[-n[0]*c,-s,-n[2]*c], k=ss(.10,.52,t)*(1-ss(1.18,1.58,t)), from=Y.at([.34,-.56,.26]), shut=ss(.42,.62,t)*(1-ss(1.12,1.30,t)); Y.grasp('r',mix(from,P,k),mix(Y.dir([-.2,.3,.9]),A,k),mix(add_(P,Y.dir([.22,-.42,-.40])),Y.at([.40,-.60,.02]),.5),{pose:'open',to:'torch',k:shut}); }
  const add_=(a,b)=>a.map((v,i)=>v+b[i]);
  U.step=dt=>{ const B=U.busy; if(!B) return; if(G.hold||app.HU?.scene){ /* somebody has got hold of one before the lever was up */ if(!B.n){ U.busy=null; swing(B.p,DOWN); } return; } const p=B.p; B.t+=dt; if(B.t<1.7){ const u=Math.max(0,Math.min(1,(B.t-.80)/.17)); swing(p,DOWN+(UP-DOWN)*u*u*(2-u)); app.look?.(); hand(p,B.t); }
    // while one's hands are on it one stands with one's back to everything
    if(B.t<1.45){ app.stuck=Math.max(app.stuck||0,.12); const [X,Z]=out_(p,.17,.2), w=1-Math.exp(-dt*7); me.ty=me.ty+wrap(Math.atan2(X-me.x,-(Z-me.z))-me.ty)*w; me.tp+=(-.24+.10*Math.max(0,Math.min(1,(B.t-.75)/.3))-me.tp)*w; /* not with one's nose against the metal */ const [x,z]=out_(p,.06,.80), v=1-Math.exp(-dt*4.5), a=me.x+(x-me.x)*v, b=me.z+(z-me.z)*v; if(M.free(a-.24,b-.24,a+.24,b+.24)){ me.x=a; me.z=b; } }
    if(B.n===0&&B.t>.95){ B.n=1; p.on=true; B.n=1; RUN.pw=(RUN.pw||0)|1<<p.k; app.save(); hang(p); app.redo([[p.i,p.j]],0); snd.trip(p.x,p.z,1.15); snd.one('plate',p.x,p.z,.9,1.5,12); buzz([30,30,90]); app.lurch0=-.012; G.shiver=Math.max(G.shiver||0,.5); app.HU?.noise(me.x,me.z,26); }
    if(B.n===1&&B.t>1.35){ B.n=2; for(const [i,j] of wake(p,2.3)){ const l=M.lamp(i,j); if(l&&l.lit) setTimeout(()=>snd.relay(l.x,l.z,.9),Math.random()*260); } }
    if(B.n===2&&B.t>2.05){ B.n=3; for(const [i,j] of wake(p,FAR)){ const l=M.lamp(i,j); if(l&&l.lit&&Math.random()<.5) setTimeout(()=>snd.relay(l.x,l.z,.7),Math.random()*500); } const n=U.left(); G.say(SAY[2-n],2.2); note('on',p.k,'left',n); if(n) app.HU?.alarm?.(...out_(p,0,1.1),4.5); }
    if(B.n===3&&B.t>4.2){ U.busy=null; if(!U.left()&&!app.lift.at&&!app.lift.ride){ const L=app.lift.place(6,12); if(L){ snd.ding(L.x,L.z); app.lift.point(L,0); } } } };
  // by hand: straight before it
  U.hop=()=>{ const L=U.next(); if(!L) return false; const p=out_(L,0,1.15); Object.assign(me,{x:p[0],z:p[1],vx:0,vz:0}); me.yaw=me.ty=Math.atan2(-L.n,L.c); me.pitch=me.tp=0; app.around(cell(me.x),cell(me.z)); return true; };
  return U; }
