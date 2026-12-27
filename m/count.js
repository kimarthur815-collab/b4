// the one who still wears his gloves. he won the fight of his life because the other one ran out of the ring: ten were counted over nobody, and the papers wrote that he had paid for it.
// as long as you keep moving he only keeps his distance. stand still, or hide, and he counts; at ten he comes and gets you
import {add,sub,unit,qrot} from './bodies.js';
import {RED} from './glove.js';
const NUM=['하나','둘','셋','넷','다섯','여섯','일곱','여덟','아홉','열'], S=2.02;
export function counting(app,G,o){
  const {U,net,go,aim,player,D,sees,tell,note,grab,gone,lone,rand,wrap,bearing,HID,speed,eye,clamp,ss,pull}=o, {me,cam,snd,BO,P}=app, Z={}, hard=()=>app.hard?.id??1, one=a=>a[Math.floor(Math.random()*a.length)];
  const beat=b=>[1.25,1,.82][hard()]*(b.green?1.15:1), set=(b,m)=>{ if(b.mode!==m) note('boxer',m,+D(b).toFixed(1)); b.mode=m; b.t=0; };
  // a number: a heavy fist on concrete, and the word stands before your eyes for a moment
  let el=null; const call=Z.call=(b,n)=>{ el??=document.getElementById('count'); if(!el){ el=document.createElement('p'); el.id='count'; el.setAttribute('role','status'); app.$('stage').append(el); } el.textContent=NUM[n-1]; el.style.setProperty('--n',n/10); el.className=''; void el.offsetWidth; el.className=n>9?'go ten':'go'; snd.count?.(n,b.x,b.z); if(n>5) G.shiver=Math.max(G.shiver||0,.10+.05*(n-5)); if(n===3) G.think('count','…세고 있어. 멈추면 안 돼',null,{max:3,gap:40,now:true,s:2.6}); try{ if(n>7) navigator.vibrate?.(n>9?[80,40,160]:40); }catch(e){} note('boxer','counts',n); };
  const away=b=>{ set(b,'spar'); b.c=0; b.sus=0; b.shun=G.t+rand(15,22); b.box=0; b.hot=G.t+60; b.goal=null; b.done=true; };
  Z.dare=b=>{ if(b.mode==='out'||b.out||b.mode==='rush') return; set(b,'rush'); b.c=0; b.lost=0; b.shun=0; snd.guard?.(b.x,b.z,'alert'); U.spotted?.(b); };
  Z.act=(b,dt)=>{ const f=b.f, hid=HID(), d=D(b), see=d<26&&sees(b,1.7), v=speed(), ox=b.x, oz=b.z, C=f.F.clips; b.t+=dt; b.c??=0; b.lost??=0; b.k0??=rand(0,9); if(!b.mode){ set(b,'spar'); b.box=rand(9,14); } else if(b.mode!=='spar'&&b.mode!=='face'&&b.mode!=='rush') set(b,'rush');
    const turn=Math.abs(bearing(b,me.x,me.z)), aware=!b.tame&&!app.cloth?.on&&!(b.shun>G.t)&&(see&&(d<15&&turn<1.7||d<7)||d<4||hid&&d<12||v>2.6&&d<13);
    if(b.tame){ b.mode='face'; b.v=0; b.yaw+=clamp(bearing(b,me.x,me.z),-dt*2,dt*2); if(d>28) return gone(b,'left alone'); }
    else if(b.mode==='spar'){ b.sus=clamp((b.sus||0)+(aware?dt*(b.green?1.0:2.0)*(app.hard?.see??1):-dt),0,1);
      if(b.sus>=1){ set(b,'face'); b.c=0; b.lost=0; b.jab=null; snd.guard?.(b.x,b.z,'lost'); tell(b); }
      else if(b.box>0){ b.v*=Math.exp(-dt*8); if((b.box-=dt)<=0) b.done=true; }
      else { if(!b.goal||b.done){ b.done=false; b.t=0; const far=b.shun>G.t, p=net.pick(player(),far?11:4,far?25:12,()=>Math.random()); if(p) aim(b,p[0],p[1],true); } if(b.goal){ const w=go(b,b.F,1.25,dt,2.4); if(w<.6||b.t>24||w===Infinity){ b.done=true; b.v=0; b.box=rand(6,10); } } } }
    else if(b.mode==='face'&&app.cloth?.on) away(b); /* over a sheet nobody counts */
    else if(b.mode==='face'){ const still=!!hid||v<.40; b.lost=see||hid&&d<14?0:b.lost+dt; const was=Math.floor(b.c); b.c=still?b.c+dt/beat(b):Math.max(0,b.c-dt*.45); const n=Math.floor(b.c); if(still&&n>was&&n<11) call(b,n);
      // while you walk he stays a few steps off. while you stand he comes a little closer with every number
      let w=0; if(still){ if(d>3.2) w=go(b,player(),.55,dt,5); else b.v*=Math.exp(-dt*7); } else if(d>4.6) go(b,player(),Math.min(2.2,1.0+(d-4.6)*.35),dt,5); else { b.v*=Math.exp(-dt*7); if(d<3.0){ const x=b.x+(b.x-me.x)/d*.9*dt, z=b.z+(b.z-me.z)/d*.9*dt; if(net.free(b.F,x,z)){ b.x=x; b.z=z; } } } if(see||hid) b.yaw+=clamp(bearing(b,me.x,me.z),-dt*7,dt*7);
      if(n>=10){ set(b,'rush'); b.c=0; b.lost=0; snd.guard?.(b.x,b.z,'alert'); U.spotted?.(b); G.shiver=Math.max(G.shiver||0,.8); } else if(b.lost>4.5||d>25) away(b); }
    else { const sp=b.t<2.4?5.3:Math.max(3.2,5.3-(b.t-2.4)*.8) /* a heavy man is soon out of breath */, w=go(b,player(),sp,dt,7); b.lost=see||hid?0:b.lost+dt; if(hid){ if(w<.75||d<1.5) return pull(b); } else if(see&&d<1.2||d<.85) return grab(b); if(b.lost>3.2&&!(b.scorn>G.t)||b.t>13){ away(b); snd.guard?.(b.x,b.z,'lost'); } }
    // how he stands and goes
    const fight=b.mode==='face'||b.mode==='spar'&&b.box>0, run=ss(2.4,3.6,b.v), go_=ss(.06,.5,b.v), k=1-Math.exp(-dt*5); b.up=(b.up||0)+((fight?1:0)-(b.up||0))*k; b.ph+=dt*b.v/(S*C.patrol.s); b.pr=(b.pr||0)+dt*b.v/(S*C.run.s); f.pose('look',G.t+b.k0); if(go_>0) f.pose('patrol',b.ph,go_*(1-b.up)); if(run>0) f.pose('run',b.pr,run); if(b.up>.01) f.pose('b-stance',G.t+b.k0,b.up*(1-run));
    // alone in the dark he hits somebody who is not there
    if(b.mode==='spar'&&b.box>0&&!b.jab&&(b.jt2=(b.jt2??.7)-dt)<0) b.jab={k:one(['jab','jab','cross','hook']),t:0};
    if(b.jab){ const J=b.jab, c=C['b-'+J.k], e=Math.min(c.d,c.hit+.45); J.t+=dt*1.05; f.pose('b-'+J.k,J.t,ss(0,.1,J.t)*(1-ss(e-.22,e,J.t))*b.up); if(!J.s&&J.t>c.hit-.12){ J.s=1; snd.one(one(['h_huff0','h_huff1','h_huff2']),b.x,b.z,.95,rand(.62,.74),9); snd.swish(b.x,b.z,.7,.7); } if(J.t>=e){ b.jab=null; b.jt2=Math.random()<.5?.04:rand(.4,1.5); } }
    f.x=b.x; f.y=0; f.z=b.z; f.yaw=b.yaw; f.fk(); b.vx=(b.x-ox)/Math.max(dt,.004); b.vz=(b.z-oz)/Math.max(dt,.004); if(b.up>.6&&run<.1&&app.box.helpers) app.box.helpers.feet(b,dt); else b.feet=undefined; if(b.mode!=='spar') f.look(eye(),.9,1.2); f.send();
    if((b.beat=(b.beat||0)+Math.hypot(b.x-ox,b.z-oz))>(b.v>2.5?1.5:.78)){ b.beat=0; snd.one('s'+Math.floor(Math.random()*6),b.x,b.z,b.v>2.5?2.0:1.2,rand(.52,.62),b.v>2.5?12:8); }
    if(b.mode==='spar'&&(lone(b,dt,19)&&(b.age>70||d>38)||d>60)) gone(b,'went on'); };
  // caught: one blow, and it is dark
  Z.scene=(s,b,dir,ty)=>{ const f=b.f, t=s.t, C=f.F.clips['b-over'], u=Math.max(0,t-.30), near=1.34-.10*ss(.3,.7,t); f.x=cam.x+Math.sin(ty)*near; f.y=0; f.z=cam.z-Math.cos(ty)*near; f.pose('b-stance',t); if(u>0) f.pose('b-over',u,ss(0,.12,u)); f.fk(); const own=f.F.gloved, aim=own?ss(.12,C.hit-.03,u)*(1-ss(C.hit+.10,C.hit+.3,u)):0; if(aim>0){ /* a long arm finds the face */ const H=f.out(f.at('RightHandMiddle2')), T=[cam.x,cam.y-.04,cam.z], g=add(T,unit(sub(T,H)),-.27); f.reach('RightArm','RightForeArm','RightHandMiddle2',f.in(add(H,sub(g,H),aim)),f.at('RightForeArm')); } f.look(eye(),.9,1.2); f.send(); const h=u-C.hit+.03; if(h<0) app.jolt=null; else { if(!s.hit){ s.hit=1; snd.punch('big',undefined,undefined,1.7,.88); snd.daze?.(1); } app.jolt=[.10*ss(0,.06,h),.16*ss(0,.10,h),-.55*ss(0,.12,h)]; if(h>.09) app.veil(0); } };
  // his gloves hang round his neck by their laces until he needs them
  const hang=b=>{ const f=b.f, F=f.F, i=F.at.Spine2, I=F.ibm, L=b.hang??=[-1,1].map(k=>app.mitts.make(k,RED.map(c=>c*.45),.98)); const q=f.rot('Spine2'), c=f.at('Spine2'), O=[f.x,f.y,f.z], sw=.05*Math.sin(G.t*2.1+(b.k0||0))+.03*Math.min(3,b.v||0)*Math.sin((b.ph||0)*11); L.forEach((m,n)=>{ const s=n?1:-1, v=[.112,.752,s*.034], l=[0,1,2].map(r=>I[(i*3+r)*4]*v[0]+I[(i*3+r)*4+1]*v[1]+I[(i*3+r)*4+2]*v[2]+I[(i*3+r)*4+3]), w=f.out(add(c,qrot(q,l))), D3=a=>sub(f.out(a),O), y=unit(D3([.10+sw*.6,-1,s*.16+sw])), z=unit(D3([1,.1,s*.35])); m.on=true; app.mitts.put(m,w,y,z); m.at=w; m.dir=y; }); return L; };
  const shown=()=>app.mitts?.ready!==false&&P.mitt?U.list.filter(b=>b.who==='boxer'&&!b.f.F.gloved&&b.f.on&&b.mode&&!b.out&&D(b)<24):[];
  let last=[]; Z.draw=()=>{ let n=0; last=[]; for(const b of shown()) last.push(...hang(b)); for(const b of U.list) if(b.hang&&!last.includes(b.hang[0])) for(const m of b.hang) m.on=false; if(last.length){ const f=app.mitts.front; app.mitts.front=!!U.scene; n=app.mitts.draw(P.mitt,last); app.mitts.front=f; } return n; };
  Z.went=(V,s)=>{ if(last.length) app.mitts.went(V,s,last); };
  Z.drop=b=>{ for(const m of b.hang||[]) app.mitts.drop(m); b.hang=null; };
  return Z; }
