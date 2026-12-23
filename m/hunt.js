// what the five want, how each of them can be escaped, and when they come
import {nav} from './nav.js';
import {qrot,qinv,add,sub,unit,about,cross,dot} from './bodies.js';
export const KINDS=[
 {id:'long',name:'긴 사람',s:2.8,tall:2.35,how:'안 볼 때만 움직여요. 눈을 떼지 말고 뒷걸음질하세요.'},
 {id:'cover',name:'덮개',s:1,tall:1.6,how:'덮개를 쓰고 앉아 있다가, 지나치면 일어나 따라와요. 손전등을 비추면 멈춰요.'},
 {id:'crawler',name:'기는 것',s:1.85,tall:.8,how:'눈이 없어서 소리를 듣고 와요. 뛰지 말고, 가까이 오면 멈춰 서세요.'},
 {id:'guard',name:'경비원',s:1.9,tall:1.8,how:'불빛을 보면 쫓아와요. 손전등을 끄고 숨으세요.'},
 {id:'woman',name:'젖은 여자',s:1.72,tall:1.6,how:'오래 쳐다보면 깨어나요. 보지 말고 지나가세요.'}];
const KIND=Object.fromEntries(KINDS.map(k=>[k.id,k]));
export function hunt(app,G){
  const {M,me,cam,BO,snd,HERE}=app, H=M.H, net=nav(app), rand=(a,b)=>a+Math.random()*(b-a), clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), ss=(a,b,x)=>{ const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t); }, wrap=a=>{ a%=6.2831853; return a>Math.PI?a-6.2831853:a<-Math.PI?a+6.2831853:a; }, cell=v=>Math.floor(v/H);
  const U={list:[],mode:'auto',tame:true,want:null,next:0,scene:null,log:[],caught:0,net}, P=net.make(); let pAt=[1e9,1e9], pT=0, S=null, met={}; try{ U.mode=localStorage.getItem('b4-mon')||'auto'; U.tame=localStorage.getItem('b4-tame')!=='0'; met=JSON.parse(localStorage.getItem('b4-met'))||{}; }catch(e){}
  const note=(...a)=>{ U.log.push([+G.t.toFixed(1),...a]); if(U.log.length>80) U.log.shift(); };
  const FLOOR=[['long','cover'],['crawler','cover'],['guard','long'],['woman','crawler']];
  // ---------- senses ----------
  const D=b=>Math.hypot(b.x-me.x,b.z-me.z), eye=()=>[cam.x,cam.y,cam.z], speed=()=>Math.hypot(me.vx,me.vz), lights=()=>app.torch();
  const gaze=(x,y,z)=>{ const dx=x-cam.x,dy=y-cam.y,dz=z-cam.z,l=Math.hypot(dx,dy,dz)||1,cp=Math.cos(me.pitch); return Math.acos(clamp((dx*Math.sin(me.yaw)*cp+dy*Math.sin(me.pitch)-dz*Math.cos(me.yaw)*cp)/l,-1,1)); };
  // is any part of it in the picture?
  const shows=b=>{ const d=D(b); if(d>46) return false; const px=(me.z-b.z)/(d||1),pz=-(me.x-b.x)/(d||1),t=b.tall; for(const y of [t*.92,t*.5,.2]) for(const o of [0,-.38,.38]){ const x=b.x+px*o+(b.lean||0)*px*(y>t*.8?1:0),z=b.z+pz*o+(b.lean||0)*pz*(y>t*.8?1:0); if(app.inView(x,y,z,.22)&&M.sees(eye(),[x,y,z],24)) return true; } return false; };
  const sees=(b,h=1.6)=>M.sees([b.x,h,b.z],[cam.x,cam.y,cam.z],24), lit=b=>lights()&&D(b)<13&&gaze(b.x,b.tall*.55,b.z)<.38&&sees(b,b.tall*.7);
  const bearing=(b,x,z)=>wrap(Math.atan2(x-b.x,-(z-b.z))-b.yaw);
  const player=()=>{ const d=Math.hypot(me.x-pAt[0],me.z-pAt[1]); if(d>.45||G.t-pT>.9||P.maps!==app.maps){ if(G.t-pT<.22&&P.ok) return P; net.fill(P,me.x,me.z); P.maps=app.maps; pAt=[me.x,me.z]; pT=G.t; } return P; };
  // ---------- coming and going ----------
  function born(who,x,z,yaw){ const k=KIND[who], f=BO.make(who); f.s=k.s; f.x=x; f.z=z; f.yaw=yaw; const b={who,k,f,x,z,yaw,v:0,t:0,age:0,mode:'',tall:k.tall,F:net.make(),goal:null,ph:Math.random()*9,j:[0,0,0],jt:0,seen:0,voice:null}; U.list.push(b); note('comes',who,+x.toFixed(1),+z.toFixed(1)); return b; }
  function gone(b,why){ const i=U.list.indexOf(b); if(i<0) return; U.list.splice(i,1); b.voice?.stop(); b.voice2?.stop(); BO.drop(b.f); if(b.who==='guard') BO.beam.p=0; note('leaves',b.who,why||''); if(!U.list.length&&U.next<G.t) U.next=G.t+rand(38,75)*(1-.35*M.strange(cell(me.x),cell(me.z))); }
  U.clear=()=>{ for(const b of [...U.list]) gone(b,'cleared'); U.scene=null; app.force=null; app.jolt=null; BO.beam.p=0; U.next=G.t+rand(40,58); };
  U.busy=()=>U.list.length>0;
  const hidden=(x,z)=>{ S=G.sight(); for(let b=-1;b<=1;b++) for(let a=-1;a<=1;a++) if(S.has((cell(x)+a)+','+(cell(z)+b))) return false; return true; };
  const roomy=(x,z,r)=>{ for(let k=0;k<8;k++){ const a=k/8*6.283; if(!net.free(P,x+Math.sin(a)*r,z-Math.cos(a)*r)) return false; } return true; };
  // a low door nearby? the tall one has to stoop there
  const lowRoof=(x,z)=>{ const i=cell(x),j=cell(z); for(const [o,a,b] of [[0,i,j],[0,i+1,j],[1,i,j],[1,i,j+1]]){ const e=M.side(o,a,b); if(e[2]>0&&e[2]<2.6&&Math.abs(o?z-b*H:x-a*H)<.75) return true; } return false; };
  // where each of them likes to be found
  function find(who){ const F=player(); if(!F.ok) return null;
    if(who==='cover'){ let best=null; const ci=cell(me.x),cj=cell(me.z); for(let j=cj-6;j<=cj+6;j++) for(let i=ci-6;i<=ci+6;i++) for(const q of M.bays(i,j)){ if(!M.fits(q)||(M.CAR.on&&Math.hypot(M.CAR.x-q.x,M.CAR.z-q.z)<3)) continue; const z=q.z+(q.A?-.3:.3); if(!hidden(q.x,z)||!roomy(q.x,z,.7)) continue; const d=net.dist(F,q.x,z); if(d<7||d>24) continue; const ahead=Math.cos(Math.atan2(q.x-me.x,-(z-me.z))-me.yaw), s=Math.abs(d-13)*.1-ahead*1.2+Math.random()-Math.min(M.floorLight(q.x,z),.08)*10; if(!best||s<best[0]) best=[s,q.x,z,q.A?0:Math.PI]; } if(best) return best.slice(1); const p=net.pick(F,8,22,(x,z)=>hidden(x,z)&&roomy(x,z,.95)?Math.random():null); return p&&[p[0],p[1],Math.random()*6.283]; }
    if(who==='woman'){ const p=net.pick(F,11,26,(x,z,d)=>hidden(x,z)&&roomy(x,z,.5)?Math.abs(M.floorLight(x,z)-.03)*8-Math.cos(Math.atan2(x-me.x,-(z-me.z))-me.yaw)+Math.random()*.6:null); return p&&[p[0],p[1],Math.atan2(me.x-p[0],-(me.z-p[1]))+rand(-.6,.6)]; }
    const [lo,hi]=who==='long'?[9,22]:who==='guard'?[14,30]:[11,26]; const p=net.pick(F,lo,hi,(x,z)=>hidden(x,z)?Math.random():null); return p&&[p[0],p[1],Math.atan2(me.x-p[0],-(me.z-p[1]))]; }
  // called by hand: the lights fail for a moment, and there it stands
  // to be looked at: right in front, the view turns to it, and it stays where it is
  U.show=who=>{ if(!BO.C||!BO.dressed||G.hold||U.scene) return false; for(const b of [...U.list]) gone(b,'called another'); G.blink(); const F=player(), D0={long:4.3,cover:3.3,crawler:3.3,guard:3.6,woman:3.4}[who]; let best=null; for(let q=0;q<140;q++){ const a=me.yaw+rand(-1,1)*(q<40?.15:q<80?.8:3.1),d=D0*(q<100?rand(.9,1.08):rand(.6,1.5)),x=me.x+Math.sin(a)*d,z=me.z-Math.cos(a)*d; if(!net.free(F,x,z)||!roomy(x,z,who==='cover'?.7:.45)||!M.sees([me.x,1.5,me.z],[x,.5,z])||!M.sees([me.x,1.5,me.z],[x,1.6,z])) continue; const s=Math.abs(wrap(a-me.yaw))+Math.abs(d-D0)*.4+(M.floorLight(x,z)<.02?.35:0); if(!best||s<best[0]) best=[s,x,z]; } if(!best) return false; const b=born(who,best[1],best[2],Math.atan2(me.x-best[1],-(me.z-best[2]))); b.called=b.tame=true; me.ty=me.yaw+wrap(Math.atan2(best[1]-me.x,-(best[2]-me.z))-me.yaw); me.tp=who==='long'?-.06:who==='crawler'?-.24:-.13; if(!lights()) app.$('lamp')?.click(); /* the face should be seen */ U.next=G.t+60; return true; };
  U.view=v=>{ U.tame=v; try{ localStorage.setItem('b4-tame',v?'1':'0'); }catch(e){} for(const b of [...U.list]) if(b.called) gone(b,'other way'); };
  // a wish that came before the figures were there is kept
  U.ask=who=>{ U.want=null; if(U.tame?U.show(who):U.call(who)) return 'here'; if(!BO.C||!BO.dressed){ U.want=who; return 'soon'; } return 'narrow'; };
  U.call=who=>{ if(!BO.C||!BO.dressed||G.hold||U.scene) return false; for(const b of [...U.list]) gone(b,'called another'); G.blink(); const F=player(); let best=null; for(let q=0;q<90;q++){ const a=me.yaw+rand(-.5,.5)*(q<50?1:4),d=rand(who==='guard'?9:who==='cover'?5:6,who==='guard'?16:10),x=me.x+Math.sin(a)*d,z=me.z-Math.cos(a)*d; if(!net.free(F,x,z)||net.dist(F,x,z)>26||(who==='cover'&&!roomy(x,z,.7))) continue; const s=(M.sees([me.x,1.5,me.z],[x,1,z])?0:3)+Math.abs(wrap(a-me.yaw))+Math.random()*.3; if(!best||s<best[0]) best=[s,x,z]; } if(!best) return false; const b=born(who,best[1],best[2],Math.atan2(me.x-best[1],-(me.z-best[2]))); b.called=true; U.next=G.t+90; return true; };
  U.set=v=>{ U.mode=v; try{ localStorage.setItem('b4-mon',v); }catch(e){} if(v==='off') for(const b of [...U.list]) gone(b,'off'); else U.next=Math.min(U.next,G.t+rand(12,20)); };
  // ---------- walking ----------
  // along the net towards the goal of a field; gives the distance left
  function go(b,F,v,dt,turn=5){ const p=net.next(F,b.x,b.z,18); if(!p){ b.v*=.8; return net.dist(F,b.x,b.z); } const dx=p[0]-b.x,dz=p[1]-b.z,l=Math.hypot(dx,dz); const w=wrap(Math.atan2(dx,-dz)-b.yaw); b.yaw+=clamp(w,-turn*dt,turn*dt); b.v+=(v*clamp(Math.cos(w)*1.2,.12,1)-b.v)*(1-Math.exp(-dt*7)); const m=Math.min(l,b.v*dt); if(l>1e-4){ b.x+=dx/l*m; b.z+=dz/l*m; } if(!net.free(F,b.x,b.z)){ const q=net.near(F,b.x,b.z); if(q){ b.x+=(q[0]-b.x)*Math.min(1,dt*8); b.z+=(q[1]-b.z)*Math.min(1,dt*8); } } return net.dist(F,b.x,b.z); }
  const slide=(b,F,m)=>{ const L=net.way(F,b.x,b.z,Math.ceil(m/net.G)+2); for(const [x,z] of L){ const l=Math.hypot(x-b.x,z-b.z); if(l>m){ b.x+=(x-b.x)/l*m; b.z+=(z-b.z)/l*m; return; } b.x=x; b.z=z; m-=l; } };
  const aim=(b,x,z,force)=>{ if(!b.goal||force||Math.hypot(b.goal[0]-x,b.goal[1]-z)>.6||b.F.maps!==app.maps){ net.fill(b.F,x,z); b.F.maps=app.maps; b.goal=[x,z]; } return b.F; };
  const put=(b,o={})=>{ const f=b.f; f.x=b.x; f.y=o.y||0; f.z=b.z; f.yaw=b.yaw; };
  // the head is never quite at rest
  const jerk=(b,dt,often,far)=>{ if((b.jt-=dt)<0){ b.jt=rand(.3,1.7)*often; b.jw=[rand(-1,1)*far,rand(-1,1)*far*.5,rand(-1,1)*far*.8]; } const k=1-Math.exp(-dt*26); for(let i=0;i<3;i++) b.j[i]+=((b.jw?.[i]||0)-b.j[i])*k; };
  const HIP=['Spine','Spine1','Spine2'];
  // ---------- the tall one: it moves only while nobody looks ----------
  function pose(b){ const f=b.f,d=D(b); b.lean=0; b.yaw=Math.atan2(me.x-b.x,-(me.z-b.z)); const low=lowRoof(b.x,b.z); b.tall=2.35;
    if(b.peek&&d>3.6){ const [x,z,side,cx,cz]=b.peek; b.x=x; b.z=z; b.yaw=Math.atan2(me.x-x,-(me.z-z)); put(b); f.pose('bend',.4+.5*Math.random()); f.fk(); const t=side*.235; for(const n of HIP){ f.spin(n,about([1,0,0],t)); f.fk(); } f.spin('Neck',about([1,0,0],side*.10)); f.look(eye(),1,1.8,side*rand(.15,.6)); const h=f.out(f.at('Head')); b.lean=.55*side; // long fingers around the edge
      const s=side>0?'Right':'Left', ex=me.x-cx,ez=me.z-cz,l=Math.hypot(ex,ez)||1, ux=ex/l,uz=ez/l, rx=-uz*side,rz=ux*side, w=Math.abs(rx)*M.HALF[0]+Math.abs(rz)*M.HALF[1]; const T=f.in([cx+rx*(w+.03)+ux*.12,h[1]-.62,cz+rz*(w+.03)+uz*.12]); f.reach(s+'Arm',s+'ForeArm',s+'Hand',T,add(f.at(s+'Arm'),[-.2,-.25,side*.35]),1); f.send(); return; }
    if(low||d<3.4){ f.pose('bend',low?rand(3.2,4.4):rand(1.7,3.2)); b.tall=low?1.7:1.95; } else if(Math.random()<.3) f.pose('bend',rand(0,.9)); else f.pose('stalk',rand(0,9));
    put(b); f.fk(); f.look(eye(),1,2.2,rand(-1,1)*(d<6?.75:.5)); if(d<4.6) for(const s of ['Left','Right']){ const q=s==='Left'?-1:1, T=f.in([cam.x+Math.cos(b.yaw)*q*.36+(b.x-cam.x)*.40,cam.y-.10+rand(-.15,.15),cam.z+Math.sin(b.yaw)*q*.36+(b.z-cam.z)*.40]); f.reach(s+'Arm',s+'ForeArm',s+'Hand',T,add(f.at(s+'Arm'),[-.1,-.4,q*.4]),clamp(1.35-d*.2,.35,1)); } f.send(); }
  // a pillar to look out from behind?
  function lurk(b){ const d=D(b); if(d<5||d>19) return null; const i0=Math.round(b.x/H/2)*2,j0=Math.round(b.z/H/2)*2; for(const [i,j] of [[i0,j0]]){ if(M.column(i,j)===2&&d<5) continue; const cx=i*H,cz=j*H; if(Math.hypot(cx-b.x,cz-b.z)>2.3) continue; const ex=me.x-cx,ez=me.z-cz,l=Math.hypot(ex,ez),ux=ex/l,uz=ez/l, side=Math.random()<.5?-1:1; for(const s of [side,-side]){ const rx=-uz*s,rz=ux*s, x=cx-ux*.78+rx*.10,z=cz-uz*.78+rz*.10, hx=cx-ux*.6+rx*.66,hz=cz-uz*.6+rz*.66; if(net.free(P,x,z)&&M.sees(eye(),[hx,2.05,hz],24)) return [x,z,s,cx,cz]; } } return null; }
  // the two that wait in one place: as long as nobody has seen them they can wait somewhere else, on the way you are going
  const ahead=(b,dt)=>{ if(b.called||b.seen>.05||(b.far=(b.far||0)+(net.dist(player(),b.x,b.z)>19?dt:-dt))<4) { b.far=Math.max(0,b.far||0); return; } b.far=0; if(!hidden(b.x,b.z)) return; const p=find(b.who); if(!p) return; [b.x,b.z,b.yaw]=p; note(b.who,'waits elsewhere',+D(b).toFixed(1)); };
  const act={
  long(b,dt){ if(b.tame){ const f=b.f,t=b.t+=dt,d=D(b); b.tall=2.35; b.yaw+=clamp(bearing(b,me.x,me.z),-dt*.7,dt*.7); put(b); f.pose('bend',1.35+1.25*Math.sin(t*.31-1.2)); f.fk(); jerk(b,dt,1.3,.16); f.look(eye(),1,2.2,.6*Math.sin(t*.43)+b.j[2]); const k=ss(.35,1,Math.sin(t*.23-.6))*ss(6,3.5,d); if(k>.01) for(const s of ['Left','Right']){ const q=s==='Left'?-1:1,T=f.in([cam.x+Math.cos(b.yaw)*q*.36+(b.x-cam.x)*.42,cam.y-.12+.05*Math.sin(t*1.1+q),cam.z+Math.sin(b.yaw)*q*.36+(b.z-cam.z)*.42]); f.reach(s+'Arm',s+'ForeArm',s+'Hand',T,add(f.at(s+'Arm'),[-.1,-.4,q*.4]),k*.8); } f.jaw(.42*ss(.3,1,Math.sin(t*.37))); f.send(); if((b.lap=(b.lap||rand(1,3))-dt)<0){ b.lap=rand(2,5); snd.crack?.(b.x,b.z,.6); } if(d>28) gone(b,'left alone'); return; }
    const F=player(), d=D(b), out=G.veil>0&&G.veil<.31, seen=!out&&shows(b);
    if(!b.mode){ b.mode='hunt'; b.wait=0; b.patience=rand(4,8); pose(b); }
    if(seen){ if(!b.was){ b.was=true; if(d<18) tell(b); if(b.moved>1.2&&d<14){ snd.sting?.(b.x,b.z); G.log.push([+G.t.toFixed(1),'long seen',+d.toFixed(1)]); } b.moved=0; } b.seen+=dt; b.watch=(b.watch||0)+dt; b.unseen=0; if(b.watch>b.patience&&d<17){ b.watch=0; b.patience=rand(3.5,7.5); G.blink(); b.hop=Math.min(rand(1.8,3.4),Math.max(0,d-1.9)); } return; }
    b.was=false; b.unseen=(b.unseen||0)+dt; b.watch=Math.max(0,(b.watch||0)-dt*.35);
    if(out){ if(b.hop){ b.peek=null; slide(b,F,b.hop); b.moved=(b.moved||0)+b.hop; b.hop=0; pose(b); snd.crack?.(b.x,b.z,1); } return; }
    if(b.unseen<.18) return; // give the eye a moment
    if(b.wait>0){ b.wait-=dt; if(b.wait<=0) b.peek=null; }
    else { const v=d>13?3.4:d>5?2.7:2.1, x=b.x,z=b.z; slide(b,F,v*dt); const m=Math.hypot(b.x-x,b.z-z); b.moved=(b.moved||0)+m; b.lap=(b.lap||0)+m; if(b.lap>1.15){ b.lap=0; snd.crack?.(b.x,b.z,.75); if(Math.random()<.45){ const p=lurk(b); if(p){ b.peek=p; b.wait=rand(2.5,6); pose(b); return; } } } }
    if((b.re=(b.re||0)-dt)<0){ b.re=.30; pose(b); }
    const w=net.dist(F,b.x,b.z); if((w<1.25||d<.95)&&b.unseen>.4) return grab(b); if(w>34||b.age>110||(b.age>60&&d>18)) gone(b,'lost you'); },
  // ---------- the one under the sheet: it plays dead in the light ----------
  cover(b,dt){ if(b.mode==='sit'&&!b.awake) ahead(b,dt); const f=b.f,d=D(b),light=lit(b),seen=shows(b), on=(m,o)=>{ b.from=b.pic?[...b.pic]:null; b.mode=m; b.t=0; b.mix=o||.25; note('cover',m); }; b.t+=dt; if(!b.mode){ on('sit'); b.from=null; b.dead=0; }
    if(seen&&d<16) b.seen+=dt; if(light) b.dead=2.6; else b.dead-=dt;
    if(b.tame){ b.tall=b.mode==='sit'||b.mode==='drop'?1.05:1.6; if(b.mode==='sit'&&b.t>2.2){ b.awake=true; on('rise',.4); snd.cloth?.(b.x,b.z,1); } else if(b.mode==='rise'&&b.t>1.9) on('walk',.3); else if(b.mode==='walk'&&b.t>11){ on('drop',.18); snd.cloth?.(b.x,b.z,1.2); } else if(b.mode==='drop'&&b.t>1.5) on('sit',.7); if(b.mode!=='sit') b.yaw+=clamp(bearing(b,me.x,me.z),-dt*.8,dt*.8); if(d<7) snd.near?.(b); if(d>28) return gone(b,'left alone'); }
    else if(b.mode==='sit'){ b.tall=1.05; if(b.awake){ if(b.dead<=0&&b.t>.8) on('rise'); } else if(b.seen>.6&&((!seen&&d<(b.called?22:9))||d<2.1)&&(b.itch=(b.itch||0)+dt)>(d<2.1?1.3:.9)){ b.awake=true; on('rise',.4); snd.cloth?.(b.x,b.z,1); tell(b); } if(d<7) snd.near?.(b); }
    else if(b.mode==='rise'){ b.tall=1.0+.6*ss(0,1.7,b.t); if(b.dead>0){ on('drop',.18); snd.cloth?.(b.x,b.z,1.2); } else if(b.t>1.9){ on('walk',.3); b.step=0; } b.yaw+=clamp(bearing(b,me.x,me.z),-dt*.9,dt*.9); }
    else if(b.mode==='walk'){ b.tall=1.62; if(b.dead>0){ on('drop',.18); snd.cloth?.(b.x,b.z,1.2); } else { const F=player(), v=(b.age>45?1.75:1.35)*(d<4&&!seen?1.35:1), w=go(b,F,v,dt,2.2); if((b.step+=b.v*dt)>.85){ b.step=0; snd.drag?.(b.x,b.z,.8); } if((w<1.05||d<.85)) return grab(b); if(w>32||b.age>130) { if(!seen) return gone(b,'lost you'); } } }
    else if(b.mode==='drop'){ b.v=0; b.tall=1.05; if(b.t>1.5) on('sit',.7); }
    const T=b.mode==='walk'?(b.tw=(b.tw||0)+dt*clamp(b.v/1.15,.25,1.6)):b.t, pic=[b.mode==='sit'?'sit':b.mode,b.mode==='sit'?b.t+(b.off||(b.off=rand(0,2.9))):T]; put(b); const k=b.from?clamp(b.t/b.mix,0,1):1; if(k<1) f.show(pic[0],pic[1],b.from[0],b.from[1],1-k*k*(3-2*k)); else f.show(pic[0],pic[1]); b.pic=pic; f.send(); if(b.mode==='sit'&&!b.awake&&!b.called&&(net.dist(player(),b.x,b.z)>34||b.age>150)&&!seen) gone(b,'never met'); },
  // ---------- the crawling one: it hears ----------
  crawler(b,dt){ const f=b.f,d=D(b),v=speed(),noisy=b.ear; b.ear=null; b.t+=dt; const set=m=>{ if(b.mode!==m) note('crawler',m,+d.toFixed(1)); b.mode=m; b.t=0; }; if(!b.mode){ set('roam'); b.v=0; }
    if(b.tame){ b.v=0; b.yaw+=clamp(bearing(b,me.x,me.z),-dt*1.1,dt*1.1); if(b.mode==='roam'||b.t>(b.mode==='alert'?1.7:b.mode==='sniff'?4.5:3.5)){ set(b.mode==='search'?'sniff':b.mode==='sniff'&&!b.cried?'alert':b.mode==='roam'?'sniff':'search'); if(b.mode==='alert'){ b.cried=true; snd.shriek?.(b.x,b.z,.6); } } if(d>28) return gone(b,'left alone'); } else {
    if(noisy&&b.mode!=='rush'&&b.mode!=='alert'){ if(b.mode==='sniff') return grab(b); set('alert'); b.goal2=noisy; snd.shriek?.(b.x,b.z,d<9?1:.8); tell(b); } else if(noisy) b.goal2=noisy;
    let want=0; if(b.mode==='alert'){ b.yaw+=clamp(bearing(b,b.goal2[0],b.goal2[1]),-dt*7,dt*7); b.v*=Math.exp(-dt*8); if(b.t>.55) set('rush'); }
    if(b.mode==='rush'){ if(d<3.2&&v>1.0) b.goal2=[me.x,me.z]; const w=go(b,aim(b,b.goal2[0],b.goal2[1]),5.9,dt,9); want=5.9; if(w<.55||b.t>9){ set('search'); b.left=rand(3,5); } if(d<.95) return grab(b); }
    else if(b.mode==='search'){ b.v*=Math.exp(-dt*6); if(d<1.9&&v>.7) return grab(b); if(b.t>b.left){ set('roam'); b.goal=null; } if(d<1.5) set('sniff'); }
    else if(b.mode==='sniff'){ b.v*=Math.exp(-dt*6); b.yaw+=clamp(bearing(b,me.x,me.z),-dt*2.4,dt*2.4); if(v>.55) return grab(b); if(b.t>3.4){ set('roam'); b.goal=null; b.shun=G.t+9; } }
    else if(b.mode==='roam'){ if(!b.goal||b.reach){ b.reach=false; const p=net.pick(player(),b.shun>G.t?8:2.5,b.shun>G.t?18:11,(x,z)=>Math.random()+Math.hypot(x-b.x,z-b.z)*.03); if(p) aim(b,p[0],p[1],true); } if(b.goal){ const w=go(b,b.F,1.25,dt,3); want=1.25; if(w<.5||b.t>16||w===Infinity){ b.reach=true; set('search'); b.left=rand(1.6,3.2); } } if(d<1.35&&b.shun<G.t) set('sniff'); } }
    if((b.beat=(b.beat||0)+b.v*dt)>(b.v>3?.62:.42)){ b.beat=0; snd.slap?.(b.x,b.z,b.v>3?1:.55); } snd.near?.(b);
    const still=b.mode==='search'||b.mode==='sniff'||b.mode==='alert'; b.low=(b.low||0)+((still&&b.mode!=='alert'?1:0)-(b.low||0))*(1-Math.exp(-dt*5)); b.ph+=dt*clamp(b.v/1.17,0,4.4); f.pose('crawl',b.ph*1); if(b.low>.01) f.pose('lie',1.2+G.t%2.4,b.low*.8); put(b); f.fk(); jerk(b,dt,b.mode==='rush'?.25:still?.55:1,b.mode==='rush'?.22:.5);
    if(b.mode==='search') f.look(f.out([.8,.18+b.j[1]*.3,b.j[0]*1.4]),.9,2.2,b.j[2]*1.2); else { const T=b.mode==='sniff'||b.mode==='alert'||(b.mode==='rush'&&d<7)?eye():f.out([1.5,.42+b.j[1]*.3,b.j[0]*.6]); f.look(T,1,2.4,b.j[2]*(b.mode==='sniff'?1.5:.9)); }
    f.jaw(b.mode==='rush'?.12+.10*Math.sin(G.t*31):b.mode==='alert'?.45:still?.10*Math.max(0,Math.sin(G.t*9))*(b.j[0]>.1?1:.2):-.12); f.send(); if(d>30||(b.age>95&&d>9&&!shows(b))) gone(b,'wandered off'); },
  // ---------- the guard: he sees your light ----------
  guard(b,dt){ const f=b.f,d=D(b),see=d<32&&sees(b,1.65),turn=Math.abs(bearing(b,me.x,me.z)),L=BO.beam; b.t+=dt; const set=m=>{ if(b.mode!==m) note('guard',m,+d.toFixed(1)); b.mode=m; b.t=0; }; if(!b.mode){ set('patrol'); b.sus=0; b.ba=[b.yaw,-.12]; }
    const inBeam=see&&d<13&&L.p>0&&((me.x-L.x)*L.d[0]+(me.z-L.z)*L.d[2])/Math.max(.1,Math.hypot(me.x-L.x,me.z-L.z)*Math.hypot(L.d[0],L.d[2]))>Math.cos(.27), torch=see&&lights()&&d<30&&turn<2.0, close=see&&d<3.6&&turn<1.5; b.sus=clamp((b.sus||0)+(torch?dt*(d<14?3.4:2):inBeam?dt*2.6:close?dt*3:-dt*.5),0,1);
    if(see&&(torch||inBeam||close||b.mode==='chase')){ b.last=[me.x,me.z]; b.lost=0; } else b.lost=(b.lost||0)+dt; let aimY=null,aimP=-.12;
    if(b.tame){ b.v=0; b.last=[me.x,me.z]; if(b.mode==='patrol') set('look'); else if(b.mode==='look'&&b.t>(b.cried?7:3.5)){ set('alert'); if(!b.cried){ b.cried=true; snd.guard?.(b.x,b.z,'lost'); } } else if(b.mode==='alert'&&b.t>5.5) set('look'); if(b.mode==='alert'){ b.yaw+=clamp(bearing(b,me.x,me.z),-dt*2.4,dt*2.4); aimY=Math.atan2(me.x-b.x,-(me.z-b.z)); aimP=Math.atan2(cam.y-.45-1.25,d); } if(d>28) return gone(b,'left alone'); } else {
    if(b.mode==='patrol'||b.mode==='look'||b.mode==='seek'){ if(b.sus>=1){ set('alert'); snd.guard?.(b.x,b.z,'alert'); tell(b); } }
    if(b.mode==='patrol'){ if(!b.goal||b.done){ b.done=false; const p=net.pick(player(),3,15,(x,z)=>Math.random()+Math.abs(Math.hypot(x-b.x,z-b.z)-9)*.05); if(p) aim(b,p[0],p[1],true); } if(b.goal){ const w=go(b,b.F,1.05,dt,2.2); if(w<.6||b.t>26||w===Infinity){ b.done=true; set('look'); b.v=0; b.left=rand(4,7.5); } } aimY=b.yaw+.42*Math.sin(G.t*.72)+.12*Math.sin(G.t*1.9); }
    else if(b.mode==='look'){ b.v=0; aimY=null; if(b.t>b.left) set('patrol'); }
    else if(b.mode==='alert'){ b.v=0; b.yaw+=clamp(bearing(b,b.last[0],b.last[1]),-dt*6,dt*6); aimY=Math.atan2(b.last[0]-b.x,-(b.last[1]-b.z)); aimP=Math.atan2(cam.y-.25-1.25,d); if(b.t>.75) set('chase'); }
    else if(b.mode==='chase'){ const F=b.lost<1.2?player():aim(b,b.last[0],b.last[1]); const w=go(b,F,4.5,dt,6); aimY=see?Math.atan2(me.x-b.x,-(me.z-b.z)):b.yaw; aimP=see?Math.atan2(cam.y-.3-1.25,d):-.1; if(see&&d<1.05||w<.9&&F===P) return grab(b); if(b.lost>2.4&&w<1||b.lost>7||b.t>45){ set('look'); b.left=rand(5,8); b.sus=.2; b.v=0; snd.guard?.(b.x,b.z,'lost'); } } }
    const run=ss(2,3.2,b.v), go_=ss(.05,.5,b.v); b.ph+=dt*(b.v/.82); b.pr=(b.pr||0)+dt*b.v/2.88; f.pose('look',b.mode==='look'?b.t%8:1.5); if(go_>0) f.pose('patrol',b.ph,go_); if(run>0) f.pose('run',b.pr,run); put(b); f.fk();
    // head, and the arm with the torch
    jerk(b,dt,1.2,.16); if(b.mode==='alert'||b.mode==='chase') f.look(eye(),1,1.5,b.j[2]*1.4); else { const h=f.at('Head'); f.look(f.out([h[0]+1,h[1]-.10+b.j[1]*.4,h[2]+b.j[0]*.8+(b.mode==='look'?Math.sin(b.t*.8)*1.1:0)]),.85,1.3,.12+b.j[2]); }
    if(aimY===null){ const h=qrot(f.rot('Head'),f.F.face),o=f.out(h),c=f.out([0,0,0]); aimY=Math.atan2(o[0]-c[0],-(o[2]-c[2])); } const q=1-Math.exp(-dt*(b.mode==='alert'?16:7)); b.ba[0]+=wrap(aimY-b.ba[0])*q; b.ba[1]+=(aimP-b.ba[1])*q; const lim=wrap(b.ba[0]-b.yaw); if(Math.abs(lim)>1.3) b.ba[0]=b.yaw+Math.sign(lim)*1.3; const cp=Math.cos(b.ba[1]),dir=[Math.sin(b.ba[0])*cp,Math.sin(b.ba[1]),-Math.cos(b.ba[0])*cp], own=unit(sub(f.in([f.x+dir[0],f.y+dir[1],f.z+dir[2]]),f.in([f.x,f.y,f.z])));
    f.reach('RightArm','RightForeArm','RightHand',add(add(f.at('Spine2'),[.03,-.045,.075]),own,.16+.03*Math.sin(b.ph*6.28)*go_),add(f.at('RightArm'),[-.2,-.3,.18]),1); f.aim('RightHand',own); f.send(); const w=f.out(add(f.at('RightHand'),qrot(f.rot('RightHand'),f.F.lens))); L.x=w[0]; L.y=w[1]; L.z=w[2]; L.d=dir; L.p=BO.dressed?5.2*(b.mode==='chase'?.8+.2*Math.sin(G.t*47):1):0;
    if((b.beat=(b.beat||0)+b.v*dt)>(b.v>2.5?1.35:.72)){ b.beat=0; snd.boot?.(b.x,b.z,b.v>2.5?1.1:.8); } snd.near?.(b); if(d>38||(b.age>100&&d>12&&b.mode==='patrol'&&!shows(b))) gone(b,'went on'); },
  // ---------- the wet woman: do not look at her ----------
  woman(b,dt){ if(b.mode==='stand'&&!b.times) ahead(b,dt); const f=b.f,d=D(b),seen=shows(b),mid=seen&&gaze(b.x,1.35,b.z)<.34; b.t+=dt; const set=m=>{ if(b.mode!==m) note('woman',m,+d.toFixed(1)); b.mode=m; b.t=0; }, T=3.5; if(!b.mode){ set('stand'); b.g=0; b.up=0; b.calm=0; } if(seen) b.seen+=dt;
    if(b.tame){ b.v=b.g=0; if(b.mode==='stand'&&b.t>3.2){ set('wake'); if(!b.cried){ b.cried=true; snd.gasp?.(b.x,b.z); } } else if(b.mode==='wake'){ b.yaw+=clamp(bearing(b,me.x,me.z),-dt*1.6,dt*1.6); if(b.t>7) set('stand'); } if(d>28) return gone(b,'left alone'); }
    else if(b.mode==='stand'){ b.g=clamp(b.g+(mid&&d<28?dt*(d<8?1.5:1)*(lights()?1.35:1):-dt*.45),0,T); if(b.g>T*.55&&!b.gasp){ b.gasp=true; snd.gasp?.(b.x,b.z); tell(b); } if(b.g<.3) b.gasp=false; if(b.g>=T||d<1.6&&(b.touch=(b.touch||0)+dt)>.35){ set('wake'); snd.scream?.(b.x,b.z,1); G.shiver=1.6; } if(d<4&&seen===false) b.yaw+=clamp(bearing(b,me.x,me.z),-dt*.8,dt*.8); }
    else if(b.mode==='wake'){ b.yaw+=clamp(bearing(b,me.x,me.z),-dt*2.5,dt*2.5); if(b.t>1.15){ set('chase'); b.calm=0; } }
    else if(b.mode==='chase'){ const F=player(), v=Math.min(4.75,2.2+b.t*.55)+(mid?.75:0), w=go(b,F,v,dt,5); b.calm=seen?Math.max(0,b.calm-dt*1.5):b.calm+dt; if(w<1.0||d<.9) return grab(b); if((b.calm>4.5&&d>8)||b.t>38||w>36){ if(!seen){ if((b.times=(b.times||0)+1)>1) return gone(b,'lost you'); set('stand'); b.g=0; b.v=0; b.gasp=false; b.touch=0; } } if((G.shiver||0)<.3&&d<12) G.shiver=.5; }
    const up=b.mode==='stand'?ss(T*.5,T*.95,b.g):1; b.up+=(up-b.up)*(1-Math.exp(-dt*(up>b.up?5:1.2))); const c=.38*ss(1.6,3.4,b.v), w=ss(.1,.8,b.v); f.pose('stand',2+1.9*Math.sin(G.t*.42)); if(w>0){ b.ph+=dt*clamp(b.v/.72,.4,1.9); f.pose('walk',b.ph,w); } if(c>0){ b.pr=(b.pr||0)+dt*b.v/4.27; f.pose('chase',b.pr,c); } put(b,{y:.02*Math.sin(G.t*2.1)*w}); f.fk();
    jerk(b,dt,b.up>.3?.35:1.6,.35*b.up+.05); if(b.up<.98){ const k=1-b.up; f.spin('Neck',about([0,0,1],-.42*k)); f.fk(); f.spin('Head',about([0,0,1],-.38*k)); f.fk(); } if(b.up>.02) f.look(eye(),b.up,1.6,(.45+b.j[2]*.6)*b.up); f.jaw(b.mode==='wake'?ss(.1,.5,b.t)*.75:b.mode==='chase'?.42+.14*Math.sin(G.t*23):b.up*.06); f.send();
    if((b.beat=(b.beat||0)+b.v*dt)>.8){ b.beat=0; snd.wet?.(b.x,b.z,.8); } snd.near?.(b); if(b.mode==='stand'&&!b.called&&((b.age>75&&!seen&&d>10)||net.dist(player(),b.x,b.z)>36)) gone(b,'was not looked at'); } };
  // ---------- the rule of each of them is told the first times it is met ----------
  function tell(b){ const n=met[b.who]||0; if(n>=2||b.told) return; b.told=true; met[b.who]=n+1; try{ localStorage.setItem('b4-met',JSON.stringify(met)); }catch(e){} setTimeout(()=>{ if(!G.hold&&!U.scene) G.say(b.k.how,4.5); },250); }
  // ---------- noises you make ----------
  U.noise=(x,z,r)=>{ for(const b of U.list) if(b.who==='crawler'){ const d=Math.hypot(b.x-x,b.z-z)*(M.sees([b.x,.6,b.z],[x,1,z])?1:1.35); if(d<r){ const e=.25+.10*d; b.ear=[x+rand(-e,e),z+rand(-e,e)]; } } };
  // ---------- caught ----------
  function grab(b){ if(U.scene||G.hold||b.tame) return; note('caught by',b.who); U.scene={b,t:0,yaw:me.yaw,pitch:me.pitch}; G.hold=true; app.release?.(); for(const o of [...U.list]) if(o!==b){ gone(o,'scene'); } b.voice?.stop(); b.voice2?.stop(); b.voice=b.voice2=null; if(b.who==='guard') BO.beam.p=0; snd.caught?.(b.who); try{ navigator.vibrate?.([60,40,160,30,260]); }catch(e){} U.caught++; met[b.who]=Math.min(met[b.who]||0,1); }
  U.grab=grab;
  function scene(dt){ const s=U.scene,b=s.b,f=b.f; s.t+=dt; const t=s.t; if(s.dir===undefined) s.dir=Math.atan2(b.x-me.x,-(b.z-me.z));
    // the view is torn round to the face
    const k=ss(0,.17,t), ty=s.yaw+wrap(s.dir-s.yaw)*k, tp=s.pitch+((b.who==='long'?.16:b.who==='crawler'?-.10:.02)-s.pitch)*k; me.yaw=me.ty=ty; me.pitch=me.tp=tp; const hard=ss(.18,.34,t)*(1-ss(.9,1.35,t)*.4); app.jolt=[hard*.030*Math.sin(t*71)+hard*.02*Math.sin(t*43),hard*.028*Math.sin(t*83+1),hard*.09*Math.sin(t*37)]; app.force=.85/Math.max(1.5,app.expo());
    const near=1.25-.80*ss(.14,.33,t)-.09*ss(.33,1.0,t)-.10*ss(1.04,1.30,t)+.022*Math.sin(t*53)*hard, cp=Math.cos(tp), dir=[Math.sin(ty)*cp,Math.sin(tp),-Math.cos(ty)*cp], face=[cam.x+dir[0]*near,cam.y+dir[1]*near-.02,cam.z+dir[2]*near]; f.yaw=s.dir+Math.PI; b.yaw=f.yaw;
    if(b.who==='cover'){ const n=near+.03; f.x=cam.x+dir[0]*n-Math.sin(f.yaw)*.43; f.z=cam.z+dir[2]*n+Math.cos(f.yaw)*.43; f.y=cam.y+dir[1]*n-1.475+.015*Math.sin(t*40)*hard; f.show('walk',.55+t*.55); f.send(); }
    else { const L=b.who; if(L==='long') f.pose('bend',2.5+.6*t); else if(L==='crawler'){ f.pose('crawl',b.ph+t*2.2); f.q.set(qmulA(about([0,0,1],.95*ss(.05,.3,t)),f.loc(0)),0); } else if(L==='guard') f.pose('run',.2+t*.4); else f.pose('chase',.3+t*.5); f.x=0;f.y=0;f.z=0; f.fk(); const far=[cam.x,cam.y,cam.z];
      // twice: the head turns to the eye, then the whole body is moved so that the face is where it should be
      for(let n=0;n<2;n++){ const h=f.out(add(f.at('Head'),qrot(f.rot('Head'),f.F.eye))); f.x+=face[0]-h[0]; f.y+=face[1]-h[1]; f.z+=face[2]-h[2]; f.look(far,1,2.6,n?(L==='long'?.45:.18)*Math.sin(t*9)+(L==='woman'?.25:0)+hard*.10*Math.sin(t*61):0); } const h=f.out(add(f.at('Head'),qrot(f.rot('Head'),f.F.eye))); f.x+=face[0]-h[0]; f.y+=face[1]-h[1]; f.z+=face[2]-h[2]; f.fk();
      const rx=Math.cos(ty),rz=Math.sin(ty); for(const q of [-1,1]){ const sd=q<0?'Left':'Right', w=-q, T=f.in([cam.x+dir[0]*.16+rx*.21*w,cam.y+dir[1]*.16-.10,cam.z+dir[2]*.16+rz*.21*w]); f.reach(sd+'Arm',sd+'ForeArm',sd+'Hand',T,add(f.at(sd+'Arm'),[-.05,-.5,q*.35]),ss(.12,.34,t)); }
      f.jaw(L==='long'?.55*ss(.2,.42,t)+.05*Math.sin(t*47):L==='woman'?.25+.75*ss(.18,.36,t)+.05*Math.sin(t*51):L==='crawler'?.1+.42*ss(.18,.36,t)+.05*Math.sin(t*51):0); f.send(); }
    b.x=f.x; b.z=f.z; if(t>1.35&&!s.out){ s.out=true; const who=b.who; G.fall?.(who,()=>{ U.scene=null; app.force=null; app.jolt=null; for(const o of [...U.list]) gone(o,'after'); U.next=G.t+rand(50,75); }); } }
  const qmulA=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
  // ---------- every frame ----------
  U.step=dt=>{ if(!BO.ready||!BO.C) return; if(U.scene){ if(!U.scene.out) scene(dt); return; } if(G.hold||app.drawing?.()) return; if(U.want&&BO.C&&BO.dressed) U.ask(U.want);
    // what can be heard of you
    const v=speed(); if(v>2.6) U.noise(me.x,me.z,24); else if(v>1.15) U.noise(me.x,me.z,5.5);
    for(const b of [...U.list]){ b.age+=dt; act[b.who](b,dt); if(U.scene) break; }
    // the lights tremble when something is after you
    if(G.shiver>0){ G.shiver-=dt; if(!(G.veil>0)) app.veil(1-.55*Math.min(1,G.shiver*1.5)*(Math.sin(G.t*57)+Math.sin(G.t*91+1)>.4?1:0)); if(G.shiver<=0) app.veil(1); }
    if(U.mode==='auto'&&!U.list.length&&G.t>U.next&&BO.dressed){ const lv=app.RUN.lv, L=FLOOR[lv]||KINDS.map(k=>k.id), C=L.filter(w=>w!==U.lastWho||L.length<2), who=C[Math.floor(Math.random()*C.length)], p=find(who); if(p){ born(who,...p); U.lastWho=who; } else U.next=G.t+2.5; }
    // further down they do not come alone
    if(U.mode==='auto'&&app.RUN.lv>=4&&U.list.length===1&&!U.list[0].called&&U.list[0].age>14&&!U.list[0].pair){ U.list[0].pair=true; if(Math.random()<.6){ const who=KINDS[Math.floor(Math.random()*5)].id; if(who!==U.list[0].who){ const p=find(who); if(p) born(who,...p); } } } };
  U.how=who=>KIND[who]?`${KIND[who].name}. ${KIND[who].how}`:''; U.born=born; U.shows=shows; U.find=find; U.gone=gone; U.player=player; U.pose=pose; U.lurk=lurk; return U; }
