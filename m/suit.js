// the smiling man under the sheet: a body with twice the joints, folded up like a ruler. how it folds, unfolds, runs and gets through a door
import {qmul,qinv,qrot,sub,add,dot,len,unit,cross,about,arc} from './bodies.js';
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), ss=(a,b,x)=>{ const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t); }, D=Math.PI/180, X=[1,0,0], Y=[0,1,0], Z=[0,0,1];
// a joint does not glide, it snaps over and trembles a little
export const snap=t=>t<=0?0:1-Math.exp(-t*30)*Math.cos(t*44);
// anything made of numbers, k of the way from a to b
export const mix=(a,b,k)=>typeof a==='number'?a+(b-a)*k:Array.isArray(a)?a.map((v,i)=>mix(v,b[i],k)):Object.fromEntries(Object.keys(a).map(i=>[i,mix(a[i],b[i],k)]));
// three directions (the third stands on the first two) before and after -> the turn between them
const frame=(a,f)=>{ a=unit(a); f=unit(add(f,a,-dot(f,a))); return [a,f,cross(a,f)]; };
const turn=(A,B)=>{ const m=(r,c)=>B[0][r]*A[0][c]+B[1][r]*A[1][c]+B[2][r]*A[2][c], a=m(0,0),b=m(1,1),c=m(2,2),t=a+b+c; let q; if(t>0){ const s=Math.sqrt(t+1)*2; q=[(m(2,1)-m(1,2))/s,(m(0,2)-m(2,0))/s,(m(1,0)-m(0,1))/s,s/4]; } else if(a>b&&a>c){ const s=Math.sqrt(1+a-b-c)*2; q=[s/4,(m(0,1)+m(1,0))/s,(m(0,2)+m(2,0))/s,(m(2,1)-m(1,2))/s]; } else if(b>c){ const s=Math.sqrt(1+b-a-c)*2; q=[(m(0,1)+m(1,0))/s,s/4,(m(1,2)+m(2,1))/s,(m(0,2)-m(2,0))/s]; } else { const s=Math.sqrt(1+c-a-b)*2; q=[(m(0,2)+m(2,0))/s,(m(1,2)+m(2,1))/s,s/4,(m(1,0)-m(0,1))/s]; } const l=Math.hypot(...q); return q.map(v=>v/l); };
const CHAIN={}; for(const s of ['Left','Right']){ CHAIN[s+'Arm']=['Arm','Arm2','ForeArm','ForeArm2','Hand'].map(n=>s+n); CHAIN[s+'Leg']=['UpLeg','UpLeg2','Leg','Leg2','Foot'].map(n=>s+n); }
const FING=['Thumb','Index','Middle','Ring','Pinky'];
// what never changes about him: how long each piece is and which way it lies at rest
function bones(f){ if(f.F.man) return f.F.man; const o=f.F.off, at=n=>f.F.at[n], v=n=>[o[at(n)*3],o[at(n)*3+1],o[at(n)*3+2]], C={}; for(const k in CHAIN){ const L=CHAIN[k], seg=L.slice(1).map(v), sum=seg.reduce((a,b)=>add(a,b),[0,0,0]), a=unit(sum), fr=frame(a,X); C[k]={id:L.map(at),seg,fr,L:len(sum)}; } const H={}; for(const s of ['Left','Right']){ const q=s==='Left'?-1:1, h=unit(add(v(s+'Middle'),v(s+'Middle2'))), p=[0,0,-q], fr=frame(h,p); H[s]={fr,curl:cross(fr[0],fr[1])}; } return f.F.man={C,H,foot:f.F.rest_y??0}; }
const setW=(f,i,Q)=>{ const p=f.F.par[i]; f.q.set(p<0?Q:qmul(qinv([f.R[p*4],f.R[p*4+1],f.R[p*4+2],f.R[p*4+3]]),Q),i*4); };
// a limb of four pieces (or the neck of three) to a place. w: how far each piece turns out of the straight line, and to which side. so one shape can be a knee, a folding ruler or a broken stick
function limb(f,k,T,pole,w){ const B=bones(f).C[k], n0=B.fr[2], S=f.at(B.id[0]), d=sub(T,S), l=len(d)||1e-4; const e=s=>{ let p=[0,0,0]; B.seg.forEach((v,i)=>{ p=add(p,qrot(about(n0,s*w[i]),v)); }); return p; }; let s=0; if(l<len(e(0))*.9995){ let a=0,b=1.52/Math.max(...w.map(Math.abs),.2); for(let i=0;i<15;i++){ s=(a+b)/2; if(len(e(s))>l) a=s; else b=s; } } const Q=qmul(turn(B.fr,frame(d,pole)),arc(e(s),B.fr[0])); B.seg.forEach((v,i)=>{ setW(f,B.id[i],qmul(Q,about(n0,s*w[i]))); f.fk(); }); return s; }
// the arm turns with the hand, a little more in every piece, so that the wrist is not wrung out
function wring(f,k,Qh){ const B=bones(f).C[k], id=B.id, n=B.seg.length, R=B.seg.map((_,i)=>f.rot(id[i])), ax=unit(B.seg[n-1]), r=qmul(qinv(R[n-1]),Qh); let t=2*Math.atan2(r[0]*ax[0]+r[1]*ax[1]+r[2]*ax[2],r[3]); t=t>Math.PI?t-2*Math.PI:t<-Math.PI?t+2*Math.PI:t; B.seg.forEach((v,i)=>{ setW(f,id[i],qmul(R[i],about(unit(v),t*[.12,.38,.68,.94][i]))); f.fk(); }); }
// how the whole body stands: numbers in metres, seen from himself: forward, up, to his right
export function strike(f,P){ const m=1/f.s, B=bones(f), v=a=>[a[0]*m,a[1]*m,a[2]*m]; f.q.set(f.F.rest); f.h=v(P.hip); const sp=P.spine; setW(f,f.B('Hips'),qmul(about(Y,P.turn||0),qmul(about(X,P.roll||0),about(Z,-sp[0]*D)))); f.fk();
  ['Spine','Spine1','Spine2'].forEach((n,i)=>{ const b=f.B(n); f.q.set(qmul(about(Z,-sp[i+1]*D),qmul(about(X,(P.side||0)*D/3),about(Y,(P.twist||0)*D/3))),b*4); }); f.fk();
  for(const [s,q] of [['Left',-1],['Right',1]]){ const A=P[s]; if(A.sh){ const b=f.B(s+'Shoulder'); f.q.set(qmul(about(X,-q*A.sh*D),about(Y,0)),b*4); f.fk(); }
    limb(f,s+'Leg',v(P['f'+s].at),P['f'+s].pole||X,P['f'+s].w); const F=P['f'+s]; setW(f,f.B(s+'Foot'),qmul(about(Y,F.yaw||0),about(Z,-(F.tip||0)*D))); f.q.set(about(Z,Math.max(0,F.tip||0)*.8*D),f.B(s+'ToeBase')*4);
    limb(f,s+'Arm',v(A.at),A.pole,A.w); const H=B.H[s], Qh=turn(H.fr,frame(A.aim,A.palm)); wring(f,s+'Arm',Qh); setW(f,f.B(s+'Hand'),Qh); FING.forEach((n,i)=>{ const o=i?(i-2.5)*(A.fan||0)*D:-(A.fan||0)*D*1.2, g=(A.curl||0)*D*(i?1:.6); f.q.set(qmul(about(H.fr[1],-q*o),about(H.curl,g*.8)),f.B(s+n)*4); f.q.set(about(H.curl,g*1.2),f.B(s+n+'2')*4); }); }
  return f.fk(); }
const slerp=(a,b,k)=>{ const g=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3]<0?-1:1, q=a.map((v,i)=>v+(g*b[i]-v)*k), l=Math.hypot(...q); return q.map(v=>v/l); };
// the face: towards a place (in his own space, metres), the head leaning to a shoulder, or beyond. the long neck bends evenly from the chest to there
export function face(f,T,roll,k=1){ f.fk(); const C=f.rot('Spine2'), eye=f.F.eye||[.05,.05,0], t=[T[0]/f.s,T[1]/f.s,T[2]/f.s]; let Q=slerp(C,[0,0,0,1],.5); for(let n=0;n<3;n++){ if(n){ const e=add(f.at('Head'),qrot(f.rot('Head'),eye)), d=unit(sub(t,e)); Q=qmul(about(d,roll*D),turn([X,Y,Z],frame(d,Math.abs(d[1])>.95?add([d[1]<0?1:-1,0,0],Y,.2):Y))); if(k<1) Q=slerp(C,Q,k); } [['Neck',.20],['Neck1',.46],['Neck2',.73],['Head',1]].forEach(([b,u])=>{ setW(f,f.B(b),slerp(C,Q,u)); f.fk(); }); } return f; }
// ---------- how he can stand
const L4={ruler:[1,-1,1,-1], knee:[1,1,-1,-1], back:[-1,-1,1,1], zed:[1,-1,-1,1], stick:[.3,1,-1,-.3], claw:[.2,.5,1,-1.7]};
const two=(l,r)=>({Left:l,Right:r}), hand=(q,at,pole,w,aim,palm,curl,fan,sh=0)=>({at:[at[0],at[1],at[2]*q],pole:[pole[0],pole[1],pole[2]*q],w,aim:[aim[0],aim[1],aim[2]*q],palm:[palm[0],palm[1],palm[2]*q],curl,fan,sh}), both=(...a)=>two(hand(-1,...a),hand(1,...a)), foot=(q,x,z,w,y=.086,tip=0)=>({at:[x,y,z*q],w,pole:X,yaw:-q*.12,tip}), feet=(x,z,w)=>({fLeft:foot(-1,x,z,w),fRight:foot(1,x,z,w)});
export const POSE={
  // under the sheet: knees and elbows laid together, hands folded before him as mourners do, the head bowed
  fold:{hip:[-.24,.84,0],spine:[12,14,16,22],side:0,twist:0,roll:0,turn:0,...both([.30,.86,.035],[-1,0,.30],L4.ruler,[.15,-1,-.35],[0,-.1,-1],25,1),...feet(-.10,.13,L4.ruler)},
  // up to the ceiling, arms hanging down to the knees
  tall:{hip:[-.10,1.60,0],spine:[4,6,8,14],side:0,twist:0,roll:0,turn:0,...both([.24,.98,.62],[-1,.1,.4],L4.stick,[.18,-1,.05],[.2,0,-1],14,7),...feet(-.02,.20,L4.zed)},
  // halfway: the arms have snapped out to the sides, every elbow the wrong way
  wide:{hip:[-.20,1.16,0],spine:[10,12,14,18],side:6,twist:-8,roll:0,turn:0,Left:hand(-1,[.42,1.72,.98],[-.2,1,.3],L4.claw,[.50,.72,.46],[.8,-.3,.1],30,13,10),Right:hand(1,[.50,1.36,1.02],[-.4,1,.2],[.9,-.5,-.9,.6],[.72,-.35,.58],[.45,.6,-.6],34,13,12),fLeft:foot(-1,.10,.24,L4.ruler),fRight:foot(1,-.22,.22,L4.zed)},
  // bent down over somebody: the face at the height of his eyes
  loom:{hip:[-.62,1.52,0],spine:[34,22,18,14],side:0,twist:0,roll:0,turn:0,...both([.46,1.02,.60],[-.5,.9,.6],L4.claw,[.75,-.62,-.18],[-.5,-.6,-.5],26,12,8),fLeft:foot(-1,-.72,.24,L4.knee),fRight:foot(1,-.46,.24,L4.zed)},
  // down on the floor, to look under a car
  under:{hip:[-.95,.92,0],spine:[62,30,22,4],side:0,twist:0,roll:0,turn:0,...both([.10,.12,.62],[-.6,1,.5],L4.claw,[.95,-.12,-.25],[.05,-1,0],12,14,6),fLeft:foot(-1,-1.15,.26,L4.knee),fRight:foot(1,-.85,.30,L4.knee)},
};

// ---------- running: ph goes from 0 to 1 for two steps. wide strides on folded knees, the trunk far forward, one arm after you while the other folds up
const step=(p,A,lift)=>{ p=((p%1)+1)%1; if(p<.46){ const u=p/.46; return [A*(1-2*u),0,0,u>.72?(u-.72)/.28*38:0]; } const u=(p-.46)/.54, e=u*u*(3-2*u); return [A*(-1+2*e),lift*Math.sin(Math.PI*Math.pow(u,.8)),1,38*(1-ss(0,.3,u))-16*ss(.7,1,u)]; };
export function run(ph,v=4.8,low=0){ const k=clamp(v/4.8,.15,1.1), A=.80*Math.min(1,.35+.65*k), P=JSON.parse(JSON.stringify(POSE.loom)), l=step(ph,A,.44*k), r=step(ph+.5,A,.44*k), b=Math.sin(ph*4*Math.PI), c=Math.sin(ph*2*Math.PI);
  P.hip=[-.52,1.30-.40*low+.045*b*k,.05*c]; P.spine=[30+22*low,16+5*low,12,10-6*low]; P.side=7*c; P.twist=-13*c; P.roll=.05*c;
  const put=(q,s)=>{ const z=.15, f=foot(q,-.42+s[0],z,s[2]?mix(L4.zed,L4.knee,.35):mix(L4.knee,L4.zed,.35+.4*(s[0]<0?1:0)),.086+s[1]+.05*Math.sin(Math.min(38,Math.max(0,s[3]))*D),s[3]); f.yaw=0; return f; }; P.fLeft=put(-1,l); P.fRight=put(1,r);
  const arm=(q,p)=>{ const g=.5+.5*Math.sin(p*2*Math.PI), e=ss(.12,.88,g), far=hand(q,[1.30,1.42-.30*low,.20],[-.3,1,.7],[.35,.9,-.5,-.7],[.92,.14,-.30],[.12,-.9,-.35],10,14,10), near=hand(q,[.42,1.52-.45*low,.52],[-.7,1,.9],L4.claw,[.42,.45,.10],[.75,-.55,-.25],44,8,4); return mix(near,far,e); }; P.Left=arm(-1,ph+.02); P.Right=arm(1,ph+.52); return P; }
// ---------- unfolding, one joint after the other. every entry: when, how loud it cracks
export const CRACKS=[[.10,1],[.55,.6],[.95,.9],[1.08,1],[1.25,.9],[1.38,1],[1.58,1.1],[1.66,.8],[1.98,1.1],[2.08,.9],[2.42,.7]], OPEN=2.95;
export function unfold(t,top=3.2){ const k=(t0,q=1)=>snap((t-t0)*q), F=POSE.fold, W=POSE.wide, T=clone(POSE.tall); T.hip[1]=Math.min(T.hip[1],top-1.27); const up=k(1.58)*.62+k(1.66)*.38, end=k(1.98), P=mix(mix(F,W,up),T,end), j=.0035*Math.sin(t*63)*(1-ss(2.1,2.6,t));
  // an arm first swings out folded, then the lower half snaps open
  const arm=(s,q,t0)=>{ const a=k(t0),b=k(t0+.13), M_=clone(W[s]); M_.at=[W[s].at[0]*.55+.1,W[s].at[1]-.06,W[s].at[2]*.62]; M_.w=L4.ruler; return mix(mix(mix(F[s],M_,a),W[s],b),T[s],k(2.08)); }; P.Left=arm('Left',-1,.95); P.Right=arm('Right',1,1.25); P.hip[1]+=j; P.hip[2]+=j*1.6; P.jaw=0; { const L=clone(POSE.loom), g=k(2.42); L.hip[1]=Math.min(L.hip[1],top-1.1); const jaw=P.jaw; Object.assign(P,mix(P,Object.assign(L,{jaw}),g)); } P.bow=1-k(.10); P.lean=-34*k(.55)+20*k(.95)-26*k(1.38)+58*k(1.98)-30*k(2.42); P.jaw=.10*k(1.98)+.62*ss(2.42,2.7,t); return P; }
// and back together again
export function refold(t,from){ const P=mix(mix(from,POSE.wide,snap(t-.1)),POSE.fold,(snap(t-.42)+snap(t-.60))/2); P.bow=snap(t-.85); P.lean=18*(1-snap(t-.6)); P.jaw=0; return P; }
function clone(o){ return JSON.parse(JSON.stringify(o)); }
// ---------- the one under the sheet. at first he only comes along. who pulls the sheet off him sees the world go grey
export function underSheet(app,G,T){
  const {U,P,net,go,player,D,shows,sees,lowRoof,put,ahead,tell,note,rand,bearing,HID,wrap,gaze}=T, {M,me,cam,BO,snd}=app, H=M.H, cell=v=>Math.floor(v/H), out={}, S=2.0;
  let want=0, rate=1, beat=0, loud=0; app.grey=0; app.stuck=0;
  const on=(b,m,o=.25)=>{ b.from=b.pic?[...b.pic]:null; b.mode=m; b.t=0; b.mix=o; note('cover',m,+D(b).toFixed(1)); };
  const top=(x,z)=>M.zone(cell(x),cell(z))===2?2.60:3.25, eye=(b,k=1)=>b.f.in([cam.x,cam.y-.02,cam.z]).map(v=>v*b.f.s);
  const crack=(b,v)=>snd.snap?.(b.x,b.z,v), dull=v=>{ want=v; rate=v?9:.65; snd.grey?.(v); };
  // the sheet as it hangs or flies just now
  const cloth=(b,f,name,t)=>{ const pic=[name,t], k=b.from?clamp(b.t/b.mix,0,1):1; if(k<1) f.show(name,t,b.from[0],b.from[1],1-k*k*(3-2*k)); else f.show(name,t); b.pic=pic; f.send(); };
  // ---------- while he is covered
  out.step=(b,dt)=>{ if(b.bare) return bare(b,dt); const f=b.f, d=D(b), seen=shows(b); b.t+=dt; if(!b.mode){ on(b,'sit'); b.from=null; b.tw=0; } if(seen&&d<16) b.seen+=dt; if(d<7) snd.near?.(b); const wake=()=>{ b.awake=true; on(b,'rise',.4); snd.cloth?.(b.x,b.z,1); tell(b); };
    if(b.mode==='sit'){ b.tall=1.05; if(!b.awake&&!b.tame) ahead(b,dt); if(b.tame?b.t>2.2:b.awake?b.t>.8:b.seen>.6&&((!seen&&d<(b.called?22:14))||d<2.1)&&(b.itch=(b.itch||0)+dt)>(d<2.1?1.3:.9)) wake(); }
    else if(b.mode==='rise'){ b.tall=1.0+.6*ss(0,1.7,b.t); b.yaw+=clamp(bearing(b,me.x,me.z),-dt*.9,dt*.9); if(b.t>1.9){ on(b,b.tame?'stand':'walk',.3); b.tw=0; b.step=0; b.age=Math.min(b.age,20); } }
    else { b.tall=1.62; const F=player(), w=net.dist(F,b.x,b.z), far=app.lift?.within?.()?2.9:2.0;
      if(b.mode==='walk'){ go(b,F,w>7?2.6:w>3.4?1.8:1.25,dt,2.8); b.tw+=dt*clamp(b.v/1.15,.25,2); if((b.step+=b.v*dt)>.85){ b.step=0; snd.drag?.(b.x,b.z,.8); } if(w<far&&(d<far+.8||HID())){ on(b,'stand',.35); b.wait=0; } }
      else { b.v=0; b.yaw+=clamp(bearing(b,me.x,me.z),-dt*2.2,dt*2.2); const q=b.tw%1.25; b.tw+=(q>.625?1.25-q:-q)*(1-Math.exp(-dt*3)); if(!b.tame&&w>far+.75&&(b.wait+=dt)>.35) on(b,'walk',.3); else if(w<=far+.75) b.wait=0;
        if((b.heh=(b.heh??rand(5,9))-dt)<0){ b.heh=rand(9,20); if(d<5) snd.chuckle?.(b.x,b.z,seen?.55:.85); } if(seen&&d<2.7&&BO.suited&&gaze(b.x,1.2,b.z)<.45) G.think('cloth','이 천… 벗겨 볼까?','E',{max:3,gap:45}); }
      if(!b.tame&&(w>34||b.age>150)&&!seen) return T.gone(b,'lost you'); }
    if(b.tame&&d>28) return T.gone(b,'left alone'); put(b); const T_=b.mode==='sit'?b.t+(b.off||(b.off=rand(0,2.9))):b.mode==='rise'?b.t:b.mode==='walk'?b.tw:b.tw+.035*Math.sin(b.t*1.9); cloth(b,f,b.mode==='sit'?'sit':b.mode==='rise'?'rise':'walk',T_); if(b.mode==='sit'&&!b.awake&&!b.called&&(net.dist(player(),b.x,b.z)>34||b.age>60)&&!seen) T.gone(b,'never met'); };
  // is there somebody whose sheet can be pulled off?
  const near=()=>{ if(!BO.suited||HID()||U.scene||app.lift?.ride) return null; for(const b of U.list) if(b.who==='cover'&&!b.bare&&(b.mode==='stand'||b.mode==='walk')&&D(b)<2.45&&gaze(b.x,1.15,b.z)<.55&&M.sees([me.x,1.4,me.z],[b.x,1.2,b.z],4)) return b; return null; };
  out.offer=()=>{ const b=near(); return b?{text:'천 벗기기',id:'cloth',thin:1,run:()=>pull(b)}:null; };
  function pull(b){ if(b.bare) return; for(const o of [...U.list]) if(o!==b) T.gone(o,'makes room'); note('cover','sheet off',+D(b).toFixed(1)); b.bare=true; b.hs=null; b.sheet=b.f; b.sheet.fly=true; b.f=BO.make('suit'); b.f.s=S; b.f.on=false; b.yaw=Math.atan2(me.x-b.x,-(me.z-b.z)); on(b,'pull',.10); b.n=0; app.stuck=1.5; me.vx=me.vz=0; me.ty=me.yaw+wrap(Math.atan2(b.x-me.x,-(b.z-me.z))-me.yaw); me.tp=-.10; U.next=G.t+60; app.hands?.grab?.(); app.phone?.hush?.(); snd.rip?.(b.x,b.z); try{ navigator.vibrate?.([25,60,90]); }catch(e){} put(b); }
  out.pull=pull;
  // ---------- he himself
  const show=(b,Q,look,roll)=>{ const f=b.f; f.x=b.x; f.z=b.z; f.y=0; f.yaw=b.yaw; strike(f,Q); face(f,look,roll); f.jaw(Q.jaw||0); b.last=Q; f.send(); f.r=1.9; f.wide=.24*S; };
  // the head is never still: it flicks from one shoulder to the other
  const flick=(b,dt,often,far,v)=>{ if((b.ft=(b.ft??.3)-dt)<0){ b.ft=rand(.25,1.1)*often; const n=rand(-1,1)*far*(Math.random()<.3?1.7:.7); if(v&&Math.abs(n-(b.fw||0))>22) crack(b,v); b.fa=b.fr||0; b.fw=n; b.fk=0; } b.fk=(b.fk||0)+dt; return b.fr=(b.fa||0)+((b.fw||0)-(b.fa||0))*snap(b.fk); };
  function bare(b,dt){ const f=b.f, d=D(b), h=b.hs; b.t+=dt; b.tall=2.5; const t=b.t;
    if(b.sheet){ const s=b.sheet; if(b.mode==='pull'){ s.x=b.x; s.z=b.z; s.yaw=b.yaw; s.y=0; b.place=[b.x,b.z,b.yaw]; cloth(b,s,'pull',t*1.02); } else if(Math.hypot(me.x-s.x,me.z-s.z)>24&&!app.inView(s.x,.4,s.z,2)){ BO.drop(s); b.sheet=null; } }
    if(h&&h.m==='near') return peer(b,dt);
    if(b.mode==='pull'){ f.on=t>.22; if(t>.56&&!b.hit){ b.hit=1; dull(1); snd.blow?.(); app.veil(.01); try{ navigator.vibrate?.(180); }catch(e){} } if(t>.66&&b.hit===1){ b.hit=2; app.veil(1); } show(b,Object.assign(clone(POSE.fold),{jaw:0}),[1.05,.62,0],0); if(t>.25&&t<1.5&&d<2.9&&!b.tame0){ const x=me.x-Math.sin(me.yaw)*dt*1.25, z=me.z+Math.cos(me.yaw)*dt*1.25; if(net.free(player(),x,z)){ me.x=x; me.z=z; } } if(t>1.55){ on(b,'open'); b.n=0; } return; }
    if(b.mode==='open'){ const o=t-.55; while(b.n<CRACKS.length&&o>=CRACKS[b.n][0]){ crack(b,CRACKS[b.n][1]); if(CRACKS[b.n][1]>=1) G.shiver=Math.max(G.shiver||0,.18); b.n++; } if(o>-.15&&!b.st){ b.st=1; snd.chuckle?.(b.x,b.z,1); } if(o>1.5&&b.st===1){ b.st=2; snd.stretch?.(b.x,b.z,1); } if(o>2.35&&b.st===2){ b.st=3; snd.inhale?.(b.x,b.z,1); } b.yaw+=clamp(bearing(b,me.x,me.z),-dt*2,dt*2); const Q=unfold(Math.max(0,o),top(b.x,b.z)), E=eye(b); show(b,Q,mix(E,[1.05,.62,0],clamp(Q.bow,0,1)),Q.lean); b.fr=Q.lean; b.fw=Q.lean; if(o>0&&Math.hypot(me.vx,me.vz)<.6){ const e=f.out(f.at('Head')); me.tp+=(clamp(Math.atan2(e[1]-.05-cam.y,Math.max(.6,d-.3)),-.3,.75)-me.tp)*(1-Math.exp(-dt*3)); } if(o>OPEN){ on(b,b.tame?'idle':'hunt'); b.base=b.last; b.lost=0; snd.laugh?.(b.x,b.z,1); if(!b.tame) G.think('fled','도망쳐!!','Shift',{max:2,gap:30,now:true,s:2}); } return; }
    if(b.mode==='idle'){ // only to be looked at: he bends over you, straightens up again, and every joint is heard
      if((b.nx=(b.nx??1.2)-dt)<0){ b.nx=rand(1.6,3.4); b.k0=b.last; b.k1=clone(d<3.2&&Math.random()<.6?POSE.loom:Math.random()<.5?POSE.wide:POSE.tall); b.k1.hip[1]=Math.min(b.k1.hip[1],top(b.x,b.z)-1.27); b.kt=0; crack(b,.9); setTimeout(()=>{ if(U.list.includes(b)) crack(b,.8); },130); } b.kt=(b.kt||0)+dt; b.yaw+=clamp(bearing(b,me.x,me.z),-dt*1.4,dt*1.4); const Q=b.k1?mix(b.k0,b.k1,snap(b.kt*.8)):b.last; Q.jaw=.08+.22*ss(3.5,2,d); show(b,Q,eye(b),flick(b,dt,1.5,34,.5)); snd.near?.(b); if(d>28) return T.gone(b,'left alone'); if(t>40) on(b,'lost'); return; }
    if(b.mode==='lost'){ if(!b.lo){ b.lo=1; b.base=b.last; crack(b,1); b.n=0; } const o=t-.9; if(o>0){ for(const [i,q] of [[0,.1],[1,.42],[2,.6],[3,.85]]) if(b.n===i&&o>q){ b.n++; crack(b,.8); } show(b,refold(o,mix(b.base,POSE.tall,snap(.9))),mix(eye(b),[1.05,.62,0],clamp(snap(o-.85),0,1)),18*(1-snap(o-.6))); } else show(b,mix(b.base,POSE.tall,snap(t)),b.f.out?[2.4*Math.cos(t*5),1.7,2.4*Math.sin(t*5)]:eye(b),30*Math.sin(t*4)); if(t>2.5){ const tame=b.tame, x=b.x, z=b.z, y=b.yaw; G.blink(); T.gone(b,'folded up'); if(tame){ const n=U.born('cover',x,z,y); n.called=n.tame=true; } } return; }
    // ---------- after you
    if(!h){ const see=d<40&&!HID()&&sees(b,1.9); b.lost=see?0:(b.lost||0)+dt; const F=player(), w0=net.dist(F,b.x,b.z);
      // a door is too low for him: he has to fold up to get through, and that takes time
      let door=false; for(const [x,z] of net.way(F,b.x,b.z,7)) if(Math.hypot(x-b.x,z-b.z)<1.15&&lowRoof(x,z)) door=true; if(lowRoof(b.x,b.z)) door=true; if(door!==!!b.door){ b.door=door; crack(b,1); setTimeout(()=>{ if(U.list.includes(b)) crack(b,.8); },90); setTimeout(()=>{ if(U.list.includes(b)) crack(b,.9); },210); } b.low=(b.low||0)+((door?1:0)-(b.low||0))*(1-Math.exp(-dt*(door?11:6)));
      const v=(see||b.lost<2.5?5.5:3.2)*(1-.64*b.low)*ss(0,.5,t+.12), w=go(b,F,v,dt,6.5); if((w<1.25||d<1.2)&&t>.9&&(!b.low||d<.95)) return T.grab(b); if((b.lost>3.6&&w0>6)||t>27||w0>44) { on(b,'lost'); G.say('…안 따라오나?',2.4); return; } }
    b.ph=(b.ph||0)+b.v*dt/2.9; const n=Math.floor(b.ph*2); if(n!==b.fn){ b.fn=n; snd.stride?.(b.x,b.z,b.low>.5?.7:1); } snd.near?.(b); const R=run(b.ph,Math.max(b.v,.4),b.low||0), k=snap(t*.55), Q=b.base&&k<1&&t<.6?mix(b.base,R,clamp(k,0,1.1)):R; Q.jaw=.14+.10*Math.sin(G.t*39)+.30*ss(6,2,d); show(b,Q,HID()?[3,1.5,0]:eye(b),flick(b,dt,.6,38,d<9?.45:0)); }
  // before a hiding place: the face right at the slots, or upside down under the car
  function peer(b,dt){ const s=HID(), h=b.hs; if(!s) return; b.v=0; const fx=Math.sin(s.yaw),fz=-Math.cos(s.yaw), car=s.kind==='car', k=snap(h.t*.8-.2)*(1-ss(h.T-.6,h.T,h.t)), P0=b.base2||(b.base2=b.last), g=car?clone(POSE.under):clone(POSE.loom); b.yaw+=wrap(s.yaw+Math.PI-b.yaw)*(1-Math.exp(-dt*9)); if(!h.c1){ h.c1=1; crack(b,1); setTimeout(()=>crack(b,.8),140); } const Q=mix(P0,g,clamp(k,0,1.05)); Q.jaw=.10+.10*Math.max(0,Math.sin(h.t*23))*(Math.sin(h.t*2.1)>.2?1:0); show(b,Q,eye(b),(car?96:0)+flick(b,dt,.9,car?14:30,.35)); { const f=b.f, e=f.out(add(f.at('Head'),qrot(f.rot('Head'),f.F.eye))), kk=clamp(k,0,1), r=car?.75:.62; f.x+=(cam.x+fx*r-e[0])*kk; f.y=(cam.y-(car?.02:.03)-e[1])*kk; f.z+=(cam.z+fz*r-e[2])*kk; f.send(); f.r=1.9; } snd.near?.(b); if(h.m!=='near') b.base2=null; }
  // ---------- caught: he folds down over you, the long fingers close around your head from both sides
  out.scene=(s,b,dir,ty,hard)=>{ const f=b.f,t=s.t, near=1.5-1.02*ss(.10,.30,t)-.10*ss(.35,1.,t)-.10*ss(1.04,1.32,t)+.016*Math.sin(t*57)*hard, W=[cam.x+dir[0]*near,cam.y+dir[1]*near-.02,cam.z+dir[2]*near], rx=Math.cos(ty), rz=Math.sin(ty), Q=clone(POSE.loom), roll=-30+46*snap(t-.05)-26*snap(t-.52)+30*snap(t-.86)+3*Math.sin(t*61)*hard; f.on=true; f.yaw=s.dir+Math.PI; b.yaw=f.yaw; Q.jaw=.12+.36*ss(.22,.40,t)+.05*Math.sin(t*49); const see=()=>face(f,f.in([cam.x,cam.y,cam.z]).map(v=>v*f.s),roll);
    f.x=f.y=f.z=0; for(let n=0;n<3;n++){ if(n) for(const q of [-1,1]){ const w=-q, c=ss(.12,.36,t), g=.34-.12*c-.05*ss(1.0,1.3,t), a=f.in([cam.x+dir[0]*.40+rx*g*w,cam.y+dir[1]*.40-.19+.03*q,cam.z+dir[2]*.40+rz*g*w]).map(v=>v*f.s), A=Q[q<0?'Left':'Right']; A.at=mix(POSE.loom[q<0?'Left':'Right'].at,a,c); A.aim=[.86,.62,-.30*q]; A.palm=[.25,-.1,-q]; A.curl=18+46*ss(.3,1.2,t); A.fan=11; A.w=L4.claw; } strike(f,Q); see(); const e=f.out(add(f.at('Head'),qrot(f.rot('Head'),f.F.eye))); f.x+=W[0]-e[0]; f.y+=W[1]-e[1]; f.z+=W[2]-e[2]; f.fk(); } f.jaw(Q.jaw); f.send(); f.r=1.9; if(b.sheet){ b.sheet.on=true; } };
  // ---------- the grey comes at once and goes slowly. meanwhile only the own heart is near
  out.over=b=>{ if(b.sheet){ BO.drop(b.sheet); b.sheet=null; } if(b.bare){ if(app.grey>.5&&!b.tame&&!G.dark&&!U.scene) setTimeout(()=>{ if(!G.hold) G.say('색이 돌아왔어… 갔나 봐',3); },1500); dull(0); } };
  out.off=()=>{ want=0; app.grey=0; snd.grey?.(0); app.stuck=0; };
  out.tick=dt=>{ if(app.grey!==want){ const s=Math.sign(want-app.grey); app.grey=clamp(app.grey+s*dt*rate,0,1); if(Math.abs(app.grey-want)<.004) app.grey=want; } const v=app.grey>.3; if(v!==!!loud){ loud=v; document.body.classList.toggle('grey',v); } if(app.grey>.6&&!G.dark&&(beat-=dt)<0){ const b=U.list.find(b=>b.bare), d=b?D(b):12; beat=clamp(.42+d*.035,.46,1.0); snd.pulse?.(1.25); } };
  return out; }
