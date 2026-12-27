// whoever has not got what he wanted does not stay behind on his floor. he rides on the roof of the elevator: one hears him land up there, walk about and try the hatch.
// and when the doors have opened and one is out, the hatch opens too
import {about,arc,sub} from './bodies.js';
import {fall} from './fall.js';
export const HATCH={a:.34,b0:-1.50,b1:-.86,T:2.32,up:.060}; // the hole in the ceiling: half its width, from where to where, how high, how thick the roof is
export function roof(app,G){
  const {M,me,cam,snd,RUN,BO}=app, U={on:null,log:[],lid:{L:null,k:0,y:0,v:0,s:1}}, T=HATCH.T, MID=(HATCH.b0+HATCH.b1)/2, clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), rand=(a,b)=>a+Math.random()*(b-a), ss=(a,b,x)=>{ const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t); }, buzz=p=>{ try{ navigator.vibrate?.(p); }catch(e){} };
  const note=(...a)=>{ U.log.push([+G.t.toFixed(1),...a]); if(U.log.length>40) U.log.shift(); }, at=(L,a,b)=>app.lift.world(L,a,b), own=(L,x,z)=>app.lift.local(L,x,z), stale=()=>app.lift.redraw();
  let who=[], T0=0, step=0;
  const HU=()=>app.HU, inside=L=>{ const [a,b]=own(L,me.x,me.z); return Math.abs(a)<.86&&b<.12&&b>-1.75; };
  // the lid lies loosely on its frame: it jumps when somebody treads near it
  const jump=(L,v)=>{ if(U.lid.L!==L) Object.assign(U.lid,{L,k:0,y:0,v:0}); U.lid.v=Math.max(U.lid.v,v); };
  U.cover=L=>U.lid.L===L?[U.lid.s*U.lid.k*.78,T+HATCH.up+.001+U.lid.y+(U.lid.k>0?.012:0)]:[0,T+HATCH.up+.001];
  // ---------- on the way up
  U.board=n=>{ const w=U.want; U.want=null; who=!HU()||!BO.C||!BO.dressed?[]:w?[w]:HU().mode==='auto'&&!HU().none?HU().trail(n).slice(0,2):[]; step=0; return who.length>0; };
  function land(L,v){ const [x,z]=at(L,rand(-.3,.3),rand(-1.0,-.5)); snd.one('thud',x,z,2.0*v,.46,14); snd.one('slam',x,z,1.1*v,.56,14,700); snd.one('plate',x,z,1.5*v,.50,14,1500); snd.liftJolt(1.1*v); app.lurch0=-.036*v; U.dim=.42*v; jump(L,.55*v); buzz([70,30,110]); }
  // how each of them goes about up there
  const GAIT={crawler:[.17,10,(x,z,k)=>{ snd.slap?.(x,z,.42); if(k%2) snd.one('plate',x,z,.34,rand(1.3,1.7),8,3200); }],guard:[.55,4,(x,z)=>{ snd.boot?.(x,z,.75); snd.one('plate',x,z,.8,.72,10,1500); }],woman:[.62,4,(x,z)=>{ snd.wet?.(x,z,1.3); snd.one('plate',x,z,.42,.85,8,1300); }],boxer:[.24,9,(x,z)=>{ snd.one('thud',x,z,.75,rand(.82,1),10,1500); snd.one('plate',x,z,.34,1.0,8,1500); }],cover:[.8,3,(x,z,k)=>{ snd.drag?.(x,z,1.5); if(k===2) snd.chuckle?.(x,z,.9); }],long:[.9,3,(x,z)=>{ snd.one('thud',x,z,1.3,.55,12,900); snd.crack?.(x,z,.7); }]};
  U.ride=(R,t,dt)=>{ const L=R.L, w=who[0]; if(!w) return true; U.dim=Math.max(0,(U.dim||0)-dt); app.veil(U.dim>0&&Math.sin(t*83)+Math.sin(t*57)>-.3?.42:1);
    if(step===0){ step=1; land(L,1); note('lands on the roof',...who); } if(step===1&&t>.75){ step=2; G.think('land','지붕에 뭐가 떨어졌어',null,{now:true,s:2}); } if(step===2&&t>1.15){ step=3; if(who[1]) land(L,.75); T0=t+.35; U.n=0; }
    if(step===3){ const [every,n,f]=GAIT[w]; if(t>T0+U.n*every){ const k=U.n++/Math.max(1,n-1), [x,z]=at(L,.34*Math.sin(U.n*2.1),-.30+(MID+.30)*k); f(x,z,U.n-1); if(k>.7) jump(L,.12); } if(U.n>=n){ step=4; T0=t+.40; } }
    if(step===4&&t>T0){ step=5; const [x,z]=at(L,0,MID); HU().cry({who:w,x,z},.62); G.think('rider','누가 타고 있어…!',null,{now:true,s:2}); T0=t+.75; U.n=0; }
    if(step===5&&t>T0+[0,.24,.62,9][U.n]){ const [x,z]=at(L,0,MID); U.n++; snd.knock?.(x,z); jump(L,U.n===3?.62:.40); app.lurch0=-.007; U.dim=.09; buzz(40); if(U.n>2){ step=6; T0=t+.55; } }
    if(step===6&&t>T0){ app.veil(1); return true; } return false; };
  // ---------- the doors are open
  U.open=L=>{ if(!who.length) return; const list=who; who=[]; U.on={L,who:list[0],m:'wait',t:0,out:0,r:0}; const H=HU(); H.next=Math.max(H.next,G.t+rand(42,60)*(app.hard?.gap??1)); note('is still up there',list[0]); };
  U.holds=L=>!!U.on&&U.on.L===L; U.clear=()=>{ if(U.on?.b&&HU().list.includes(U.on.b)&&U.on.b.gate) HU().gone(U.on.b,'cleared'); U.on=null; who=[]; Object.assign(U.lid,{L:null,k:0,y:0,v:0}); };
  // what falls down the shaft stays between its walls, and then between those of the cabin
  const keep=L=>(p,r)=>{ let [a,b]=own(L,p[0],p[2]); const a0=a,b0=b; if(p[1]>T-.05){ a=clamp(a,-HATCH.a+r*.5,HATCH.a-r*.5); b=clamp(b,HATCH.b0+r*.5,HATCH.b1-r*.5); } else if(b<-.02){ a=clamp(a,-.70+r,.70-r); b=Math.max(b,-1.52+r); if(b>-.17-r&&Math.abs(a)>.45-r) b=-.17-r; } else return HU().walls(p,r); if(a!==a0||b!==b0){ const q=at(L,a,b); p[0]=q[0]; p[2]=q[1]; } };
  // head first, looking at you: how he stands otherwise, what his voice is
  const HANG={crawler:{clip:'crawl',y:1.80,crawl:1},guard:{clip:'look',y:1.84},boxer:{clip:'look',y:1.82},long:{clip:'bend',y:1.72}};
  // a figure that hangs down out of the hatch. k: how far out he is already
  function hang(D,k,t){ const b=D.b,f=b.f,h=HANG[D.who],L=D.L,[X,Z]=at(L,.035*Math.sin(t*1.7),MID+.02+.03*Math.sin(t*1.1)), Y=T+.62+(h.y-T-.62)*k, y0=Math.atan2(me.x-X,-(me.z-Z)); D.yaw=D.yaw===undefined?y0:D.yaw+(((y0-D.yaw)%6.2831853+9.424778)%6.2831853-3.1415927)*.12; f.yaw=D.yaw+(h.crawl?Math.PI:0); f.x=X; f.y=0; f.z=Z; f.pose(h.clip,h.crawl?.55:1.2+.25*Math.sin(t*.9)); f.fk(); f.spin('Hips',h.crawl?about([0,0,1],-1.45):about([1,0,0],Math.PI)); f.fk(); f.spin('Hips',arc(sub(f.at('Hips'),f.at('Neck')),[0,1,0])); f.fk(); /* the trunk straight up the shaft */
    const place=()=>{ const q=f.out(f.at('Head')); f.x+=X-q[0]; f.y+=Y-q[1]; f.z+=Z-q[2]; f.fk(); }; place(); f.look([cam.x,cam.y,cam.z],k,2.5,.22*Math.sin(t*1.3)); place();
    // one hand holds the frame, the other feels about below
    const s=f.s, side=Math.cos(D.yaw), fx=Math.sin(D.yaw), fz=-Math.cos(D.yaw), rim=[X+fz*-.27-fx*.02,T-.02,Z+fx*.27-fz*.02], low=[X+fz*.24+fx*(.30+.10*Math.sin(t*1.9)),Y-.34*k-.10*Math.sin(t*2.6),Z-fx*.24+fz*(.30+.10*Math.sin(t*1.9))];
    f.reach('LeftArm','LeftForeArm','LeftHand',f.in(rim),f.in([rim[0]+fx*.3,T-.5,rim[2]+fz*.3])); f.reach('RightArm','RightForeArm','RightHand',f.in(low),f.in([low[0]+fz*.4,Y+.1,low[2]-fx*.4])); f.send(); f.low=Y-.5; f.top=T; b.x=X; b.z=Z; b.tall=2; if(D.who==='guard') light(b,k); }
  const light=(b,k)=>{ const f=b.f,B=BO.beam; if(!f.F.lens) return; const p=f.out(f.at('RightHand')), d=[cam.x-p[0],cam.y-.35-p[1],cam.z-p[2]], l=Math.hypot(...d)||1; B.x=p[0]; B.y=p[1]; B.z=p[2]; B.d=d.map(v=>v/l); B.p=k>.5?3.0*(Math.random()<.94?1:.3):0; };
  // she does not fall. first there are her feet, and then more and more of her
  function sink(D,y,t){ const b=D.b,f=b.f,[X,Z]=at(D.L,.02*Math.sin(t*1.2),MID); if(D.yaw===undefined) D.yaw=Math.atan2(me.x-X,-(me.z-Z)); f.yaw=D.yaw+.10*Math.sin(t*.8)*Math.min(1,y); f.x=X; f.y=y; f.z=Z; f.pose('stand',2.2+.5*Math.sin(t*.7)); f.fk(); const p=ss(.0,.35,y); if(p>0) for(const s of ['Left','Right']){ f.spin(s+'Foot',about([0,0,1],-.85*p)); f.fk(); } f.spin('Neck',about([0,0,1],-.38*ss(0,.8,D.up?1-D.up:1))); f.fk(); if(D.up) f.look([cam.x,cam.y,cam.z],D.up,1.5,.35*D.up); f.send(); f.low=Math.max(0,y); f.top=Math.min(T+.1,y+1.75); b.x=X; b.z=Z; b.yaw=f.yaw; b.tall=1.6; }
  // a bundle that squeezes itself through
  function lump(D,y,w,h){ const b=D.b,f=b.f,[X,Z]=at(D.L,0,MID); f.x=X; f.z=Z; f.y=y; f.s=w; f.sy=h/w; f.yaw=b.yaw; f.show('sit',.6+D.t*.3); f.send(); b.x=X; b.z=Z; b.tall=1.05; }
  const seen=(D,y)=>{ const [x,z]=at(D.L,0,MID); return app.inView(x,y,z,.05)&&M.sees([cam.x,cam.y,cam.z],[x,Math.min(y,2.0),z],24); };
  // up there it opens: one looks. not in the middle of running away
  const eyes=(L,x,z,y)=>{ if(Math.hypot(me.vx,me.vz)>2.4&&!inside(L)||app.hide?.on) return; const d=Math.hypot(x-me.x,z-me.z); if(d<8&&(inside(L)||M.sees([cam.x,cam.y,cam.z],[x,1.9,z],12))) HU().look(x,y,z,-.3,{high:1.05,wide:true,near:true,ride:true,stay:inside(L),hold:1.3,till:G.t+2.2}); };
  U.step=dt=>{ const l=U.lid; if(l.L&&(l.v||l.y)){ l.v-=dt*6.5; l.y+=l.v*dt; if(l.y<=0){ if(l.v<-.25){ const [x,z]=at(l.L,0,MID); snd.one('plate',x,z,Math.min(1,-l.v*1.3),rand(.8,.95),9,2600); } l.y=0; l.v=l.v<-.3?-l.v*.32:0; } stale(); }
    const D=U.on; if(!D||G.hold||G.view) return; const H=HU(), L=D.L, [x,z]=at(L,0,MID); if(D.b&&!H.list.includes(D.b)){ U.on=null; return; } if(H.scene) return; D.t+=dt; const go=m=>{ D.m=m; D.t=0; };
    if(D.m==='wait'){ /* whoever stays in the cabin is given time: he only knocks, then he tries the lid, and only then he opens it */ const i=inside(L); if(!i) D.out+=dt; if(D.r<1&&D.t>(i?3.2:.2)){ D.r=1; snd.knock?.(x,z); jump(L,.42); U.dim=.1; }
      if(i&&D.r<2&&D.t>6.0){ D.r=2; snd.knock?.(x,z); snd.one('creak2',x,z,.9,.8,10); jump(L,.62); app.lurch0=-.007; U.dim=.12; buzz(40); G.think('hatch','뚜껑이 열려! 빨리 나가!',null,{max:3,gap:5,now:true,s:2.4}); } if(i&&D.r<3&&D.t>9.2){ D.r=3; const f=GAIT[D.who]; f?.[2](x,z,2); snd.one('drag2',x,z,.8,1.4,10); jump(L,.5); } if(D.out>.7||D.t>12) go('lid'); return; }
    if(D.m==='lid'){ if(!D.l){ D.l=1; if(l.L!==L) Object.assign(l,{L,y:0,v:0}); l.s=Math.random()<.5?1:-1; snd.one('drag2',x,z,1.7,1.25,12); snd.one('plate',x,z,1.5,.78,14); snd.one('creak',x,z,1.0,.8,12); if(D.who!=='cover') H.cry({who:D.who,x,z},.8); else snd.chuckle?.(x,z,1); if(inside(L)) app.lurch0=-.01; note('opens the hatch',D.who); eyes(L,x,z,2.12); } l.k=ss(0,.5,D.t); stale(); if(D.t>.55){ snd.one('plate',x,z,1.1,.6,12); const b=D.b=H.born(D.who,x,z,Math.atan2(me.x-x,-(me.z-z))); b.gate=1; b.roof=1; b.age=1; b.green=false; go('hang'); D.see=0; } return; }
    const b=D.b, f=b.f; if(b.gate) b.yaw=D.who==='cover'?b.yaw:(D.yaw??b.yaw);
    if(D.m==='hang'){ const w=D.who, y=w==='woman'?1.95:1.75; if(D.t>.5&&seen(D,y)) D.see+=dt; const on=D.see>(inside(L)?2.8:w==='woman'?1.3:1.0)||D.t>(inside(L)?4.2:3.4); if(!D.eyes&&D.t>.35){ D.eyes=1; if(D.see<.2) eyes(L,x,z,w==='woman'?1.9:1.85); }
      if(w==='cover'&&inside(L)){ /* seen from right below it is only a rag: it comes down at once */ lump(D,T+.35,.46,1.05); if(D.t>1.6){ go('come'); D.y0=T+.2; } return; }
      if(w==='cover') lump(D,T+.35-.78*ss(0,1.3,D.t)+.02*Math.sin(D.t*9)*(1-ss(.8,1.4,D.t)),.46,1.05+.10*Math.sin(D.t*5)); else if(w==='woman'){ sink(D,T+.10-.52*ss(0,1.6,D.t),D.t); if((D.wet=(D.wet??.3)-dt)<0){ D.wet=rand(.35,.6); snd.wet?.(x,z,.9); } } else hang(D,ss(0,1.0,D.t),D.t);
      if(D.t-dt<.25&&D.t>=.25) snd.crack?.(x,z,1.1); if(D.t-dt<.8&&D.t>=.8&&w!=='cover') snd.crack?.(x,z,.8); if(on&&D.t>1.35){ go('come'); D.y0=f.y; } return; }
    if(D.m==='come'){ const w=D.who;
      if(w==='cover'){ const y=Math.max(0,D.y0-4.9*D.t*D.t), q=y>0?0:(D.q=(D.q||0)+dt); if(q&&!D.hit){ D.hit=1; snd.one('h_fall',x,z,1.1,1.25,11); snd.cloth?.(x,z,1.4); if(inside(L)) app.lurch0=-.02; } const k=y>0?.46+.40*(1-y/D.y0):1, s=q?1-.42*Math.exp(-q*7)*Math.cos(q*17):1.15; lump(D,y,q?1+.16*Math.exp(-q*7)*Math.cos(q*17):k,s*(q?1:1)); if(q>.9){ f.s=1; f.sy=1; b.gate=0; b.mode='sit'; b.pic=['sit',.6+D.t*.3]; b.from=null; b.t=0; b.tw=0; b.awake=true; landed(D); } }
      else if(w==='woman'){ const k=ss(0,2.6,D.t); if((D.wet-=dt)<0&&k<1){ D.wet=rand(.3,.5); snd.wet?.(x,z,1); } D.up=ss(2.7,3.5,D.t); sink(D,Math.max(0,D.y0*(1-k)),D.t+1.6); if(D.t-dt<2.9&&D.t>=2.9) H.cry(b,.9); if(D.t>3.6||inside(L)&&D.t>2.2){ b.gate=0; b.mode='stand'; b.t=0; b.g=0; b.v=0; landed(D); } }
      else { b.gate=0; b.yaw=f.yaw; b.out={t:0,sec:.5,soon:1.45,rag:fall(f,{vel:[0,-1.4,0],push:[{at:'Head',v:[rand(-.4,.4),-.6,rand(-.4,.4)]},{at:'LeftFoot',v:[rand(-1,1),0,rand(-1,1)]}],spin:rand(-2,2),keep:keep(L),fit:14}),then:()=>landed(D)}; b.mode='out'; b.t=0; b.v=0; if(w==='guard') BO.beam.p=0; snd.one('slam',x,z,.9,.7,14,1200); go('down'); note('lets go',w); if(inside(L)&&!app.cloth?.on){ const o=b.out; b.out=null; H.lunge(b); H.grab(b); if(!H.scene) b.out=o; } }
      return; }
    if(D.m==='down') return;
    // down here. the doors wait until he is out as well
    if(D.m==='out'){ const o=own(L,b.x,b.z)[1]; if(o>.45){ U.on=null; note('is out',D.who); } else if(D.t>9&&!H.shows(b)){ H.gone(b,'stays in the cabin'); U.on=null; } } };
  function landed(D){ const b=D.b, H=HU(); D.m='out'; D.t=0; { const [a,c]=own(D.L,b.x,b.z), q=at(D.L,clamp(a,-.40,.40),c>-.1?c:clamp(c,-1.22,-.5)); b.x=q[0]; b.z=q[1]; } /* away from the walls, or he finds no way out */ D.up=0; b.roof=0; b.age=Math.max(b.age,1); H.follow(b); note('comes after you',b.who); if(!G.think('roof1','아래층에서 따라왔어…!',null,{now:true,s:2.2})) G.think('roof2','한을 풀어 줘야 떨어지나 봐',null,{now:true,s:2.6}); if(inside(D.L)&&b.who!=='cover') H.grab(b); }
  return U; }
