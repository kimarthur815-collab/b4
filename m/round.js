// the round mirrors at the corners of the car park: which of them can be looked into. and somebody who is only in there. he stands behind you; when you turn round, there is nobody. in the next one he is closer
import {ROUND} from './more.js';
export function round(app,G){
  const {M,me,cam,HERE,snd}=app, H=M.H, U={who:null,n:0,log:[]}, cell=v=>Math.floor(v/H), rand=(a,b)=>a+Math.random()*(b-a), note=(...a)=>{ U.log.push([+G.t.toFixed(1),...a]); if(U.log.length>30) U.log.shift(); };
  let list=[], gen=-1, on=null, away=9, next=0, seen=0, told=false, turned=0;
  // those that hang nearby: middle, the way it looks, to its right, up
  const all=()=>{ if(gen===HERE.gen) return list; gen=HERE.gen; const old=list; list=[]; for(let b=-3;b<=3;b++) for(let a=-3;a<=3;a++){ const C=app.peek(HERE.i+a,HERE.j+b); if(C) for(const t of C.items) if(t.k==='cvx'){ const id=t.x.toFixed(2)+','+t.z.toFixed(2), o=old.find(q=>q.id===id); if(o){ list.push(o); continue; } const g=t.d[3],s=Math.sin(g),c=Math.cos(g),l=ROUND.tilt; list.push({id,p:[t.x+s*ROUND.out,t.y,t.z+c*ROUND.out],n:[s*Math.cos(l),-Math.sin(l),c*Math.cos(l)],r:[c,0,-s],u:[s*Math.sin(l),Math.cos(l),c*Math.sin(l)]}); } } return list; };
  // the one that is worth drawing: before you, near enough, nothing in between, and as large as possible. cam and what is in the picture must be up to date
  const REACH=11; U.live=()=>{ let best=null; for(const q of all()){ const d=[cam.x-q.p[0],cam.y-q.p[1],cam.z-q.p[2]], l=Math.hypot(...d), f=(d[0]*q.n[0]+d[1]*q.n[1]+d[2]*q.n[2])/l; q.d=l; if(l>REACH||l<.4||f<.12||!app.inView(q.p[0],q.p[1],q.p[2],ROUND.r+.03)) continue; if(!M.sees([cam.x,cam.y,cam.z],[q.p[0]+q.n[0]*.06,q.p[1],q.p[2]+q.n[2]*.06],12)) continue; const w=(.35+.65*f)/l*(q===on?1.4:1); if(!best||w>best.w) best={q,w}; } on=best?.q||null; if(on) on.fade=Math.min(1,Math.max(0,(REACH-on.d)/1.6)); return on; };
  // a place on the floor behind you, as seen from the mirror, a little to one side so that you do not hide him yourself
  const behind=(q,far,k)=>{ const dx=me.x-q.p[0],dz=me.z-q.p[2],l=Math.hypot(dx,dz)||1,ux=dx/l,uz=dz/l,F=app.HU.player(); for(const s of [1,.8,1.25,.6]) for(const g of [.24,-.24,.38,-.38,.12,-.12]){ const a=g*k*(far<1.5?2.2:1), x=me.x+(ux*Math.cos(a)-uz*Math.sin(a))*far*s, z=me.z+(uz*Math.cos(a)+ux*Math.sin(a))*far*s; if(app.HU.net.free(F,x,z)&&M.sees(q.p,[x,1.5,z],14)&&M.sees([me.x,1.5,me.z],[x,1.5,z],14)) return [x,z]; } return null; };
  const FAR=[0,3.1,1.7,.80], quiet=()=>!G.hold&&!app.flash?.on&&!(app.hands?.up>.05)&&!app.hide?.on&&!app.lift?.ride&&!app.lift?.within?.()&&!app.HU.hush()&&!app.HU.list.some(b=>!b.tame);
  const before=(p,min)=>{ const d=[p[0]-cam.x,p[1]-cam.y,p[2]-cam.z],l=Math.hypot(...d)||1,c=Math.cos(cam.pitch); return (d[0]*Math.sin(cam.yaw)*c+d[1]*Math.sin(cam.pitch)-d[2]*Math.cos(cam.yaw)*c)/l>min; };
  const call=(p,id,what='거울',o={})=>{ snd.tap?.(p[0],p[2]); if(G.think(id,`${G.side(p[0],p[2])} ${what}에서 소리가 났어`,null,{max:3,gap:25,s:2.6})) app.HU?.look(p[0],p[1],p[2],-.5,{stay:1,wide:1,hold:1.25,high:.75,...o}); };
  // he stands still; only the last time he keeps right behind you
  const place=(w,dt=0)=>{ if(!w.x||w.n===3){ const p=behind(w.q,FAR[w.n],w.k||(w.k=Math.random()<.5?1:-1)); if(p){ if(!w.x){ [w.x,w.z]=p; } else if(Math.hypot(p[0]-w.x,p[1]-w.z)>.45){ const k=1-Math.exp(-dt*7); w.x+=(p[0]-w.x)*k; w.z+=(p[1]-w.z)*k; } } } if(w.x) w.yaw=Math.atan2(w.q.p[0]-w.x,-(w.q.p[2]-w.z)); };
  const gone=used=>{ const w=U.who; U.who=null; away=0; seen=0; if(!w) return; U.last=w.q.id; note('gone',w.n,used?1:0); if(!used){ next=G.t+rand(4,9); return; } U.n=w.n; next=G.t+rand(14,26); if(w.n===3){ U.n=0; U.debt=true; next=G.t+rand(260,420); app.HU.next=Math.min(app.HU.next,G.t+rand(9,15)); } };
  U.enter=()=>{ if(!U.who?.lift) U.who=null; next=G.t+(app.RUN.lv?22:42); away=9; seen=0; };
  U.step=dt=>{ const q=on, w=U.who; if(turned>0) turned-=dt; if(w?.lift){ w.t+=dt; if(app.LK.all.some(q=>q.kind===w.on)&&before(w.q.p,.80)) w.saw+=dt; else if(!w.tap&&w.t>.5){ w.tap=1; call(w.q.p,'tap6',w.on==='door'?'문':'거울',{ride:1}); } return; }
    const look=!!q&&q.d<4.8&&before(q.p,.93);
    if(!w){ // he is there before one looks: never while the glass is already before one's eyes
      if(U.n<3&&G.t>next&&q&&q.id!==U.last&&(q.d>6.8||q.d>4&&!look)&&q.d<10.8&&quiet()){ U.who={q,n:U.n+1,t:0,x:0,z:0,yaw:0,idle:0}; place(U.who); seen=away=0; note('in the glass',U.who.n); }
      if(turned>0&&told&&!look&&Math.cos(me.yaw-U.back)>.55){ turned=0; G.think('round0','…아무도 없는데',null,{max:2,gap:30,s:2.6}); } return; }
    const d=Math.hypot(me.x-w.q.p[0],me.z-w.q.p[2]); w.t+=dt; if(q===w.q){ away=0; if(look&&w.x) seen+=dt; } else { away+=dt; if(w.seen){ if(away>.3) gone(true); return; } }
    if(!w.seen&&(d>11.5||w.t>30||!quiet())) return gone(false); /* as long as nobody looks closely he comes along */ if(!w.seen&&w.n<3&&(!look||q.d>4.2)&&(w.f=(w.f||0)+1)%4===0) w.x=0; place(w,dt);
    // who walks by without looking up hears it from there
    if(!w.seen&&!w.tap&&d<5.4&&!look&&(w.idle+=dt)>.7&&M.sees([me.x,1.6,me.z],[w.q.p[0]+w.q.n[0]*.06,w.q.p[1],w.q.p[2]+w.q.n[2]*.06],10)){ w.tap=1; call(w.q.p,'tap5'); }
    if(seen>.7&&!w.seen){ w.seen=told=true; U.back=Math.atan2(w.x-me.x,-(w.z-me.z)); turned=9; if(w.n===1) G.think('round1','거울에… 내 뒤에 누가 서 있어',null,{max:3,gap:20,now:true,s:3}); else if(w.n===2) G.think('round2','아까 그 사람이야. 더 가까워졌어',null,{max:3,gap:20,now:true,s:3}); note('seen',w.n,q.d.toFixed(1)); }
    if(w.n===3&&seen>1.2){ G.blink(); snd.breathe('gasp'); gone(true); G.think('round3','바로 뒤에 있었어…',null,{max:3,gap:20,now:true,s:3}); } };
  // once he has been that close, he also rides along. only the steel of the doors and the glass on the back wall show him: whichever you are looking at, he stands behind you. see event() in lift.js
  U.due=()=>{ if(!app.self?.ready()||!(U.debt||told&&!U.rode&&Math.random()<.4)) return false; U.debt=false; U.rode=true; return true; };
  U.board=L=>{ const W=app.lift.world, [a0,b0]=app.lift.local(L,me.x,me.z), o=W(L,0,1), door=(o[0]-L.x)*Math.sin(me.yaw)-(o[1]-L.z)*Math.cos(me.yaw)>0, wall=door?-.07:-1.6, far=b=>Math.abs(b-wall); let best=null; for(const a of [.50,.36,-.36,-.50]) for(const b of door?[-1.36,-1.12,-.86]:[-.42]){ const [x,z]=W(L,a,b), d=Math.hypot(x-me.x,z-me.z), cut=a0+(a-a0)*far(b0)/(far(b0)+far(b)), s=Math.min(d,.62)*3+(Math.abs(cut)<.38?1:0)+Math.min(.26,Math.abs(a-a0)/(far(b0)+far(b)))*4+(far(b)>far(b0)?.5:0); if(!best||s>best[2]) best=[x,z,s]; } const g=W(L,0,wall); U.who={lift:true,on:door?'door':'glass',n:3,t:3,saw:0,x:best[0],z:best[1],yaw:Math.atan2(g[0]-best[0],-(g[1]-best[1])),q:{p:[g[0],1.5,g[1]]}}; note('rides along',U.who.on); return U.who; };
  U.leave=()=>{ if(U.who?.lift) U.who=null; }; U.soon=()=>{ U.who=null; U.last=null; if(U.n>2) U.n=0; next=G.t; };
  U.test=(q,n)=>{ U.who={q,n,t:3,x:0,z:0,yaw:0,idle:0}; place(U.who); };
  return U; }
