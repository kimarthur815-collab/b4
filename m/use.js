// what the hands do when they do something: close round a handle, hold a sheet between them, lean against a door. whoever needs a hand says so in every step; as soon as nobody does it is gone. the hands themselves are in hold.js
import {add,sub,unit,cross,dot,len} from './bodies.js';
export function using(app,G){
  const {cam,me}=app, HO=app.hold, U={own:true}, clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), ss=(a,b,x)=>{ const q=clamp((x-a)/(b-a),0,1); return q*q*(3-2*q); }, mix=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k); U.ss=ss; U.mix=mix;
  // from the eyes: so far to the right, up and ahead -> a direction in the room, a place in it
  const axes=()=>{ const cy=Math.cos(cam.yaw),sy=Math.sin(cam.yaw),cp=Math.cos(cam.pitch),sp=Math.sin(cam.pitch),cr=Math.cos(cam.roll||0),sr=Math.sin(cam.roll||0), r=[cy,0,sy], f=[sy*cp,sp,-cy*cp], u=cross(r,f); return [r.map((v,i)=>v*cr+u[i]*sr),u.map((v,i)=>v*cr-r[i]*sr),f]; };
  U.dir=v=>{ const A=axes(); return [0,1,2].map(i=>A[0][i]*v[0]+A[1][i]*v[1]+A[2][i]*v[2]); }; U.at=v=>add([cam.x,cam.y,cam.z],U.dir(v)); U.eyes=p=>{ const A=axes(), d=sub(p,[cam.x,cam.y,cam.z]); return A.map(a=>dot(a,d)); };
  U.fresh=()=>HO.away(); U.taken=s=>!!HO.hands[s]?.on; U.ready=()=>HO.ready;
  const turned=(side,o,a0,b0,c0,A,B,C,P)=>{ const m=side==='r'?-1:1, f=v=>[v[0]*m,v[1],v[2]], a=f(a0),b=f(b0),c=f(c0), q=f(o), R=k=>[0,1,2].map(r=>A[r]*a[k]+B[r]*b[k]+C[r]*c[k]), X=R(0),Y=R(1),Z=R(2); return {x:X,y:Y,z:Z,o:[0,1,2].map(i=>P[i]-X[i]*q[0]-Y[i]*q[1]-Z[i]*q[2])}; };
  // a hand round something long: a point of it, which way it runs (towards the thumb), and where the elbow is
  U.grasp=(side,P,A,elbow,o={})=>{ if(!HO.ready) return null; const h=HO.at[o.like||'torch'], a=unit(h.a), y=unit([-a[1]*a[0],1-a[1]*a[1],-a[1]*a[2]].map(v=>-v)), z=cross(a,y); A=unit(A); let e=sub(elbow,P); e=unit(sub(e,A.map(c=>c*dot(e,A)))); const m=turned(side,add(h.o,h.a,o.slide||0),a,y,z,A,e,side==='r'?cross(e,A):cross(A,e),P); return HO.put(side,{pose:'torch',obj:false,back:0,...m,...o}); };
  // a hand that touches a sheet or a wall: where, which way that looks (out of the hand into the wall; from the finger to the thumb), and which way the fingers (the thumb) point on it
  U.meet=(side,pose,P,N,D,o={})=>{ if(!HO.ready) return null; const h=HO.at[pose], n=unit(h.n), d=unit(sub(h.d,n.map(c=>c*dot(h.d,n)))), e=cross(n,d); N=unit(N); D=unit(sub(D,N.map(c=>c*dot(D,N)))); const m=turned(side,h.o,n,d,e,N,D,side==='r'?cross(D,N):cross(N,D),P); return HO.put(side,{pose,obj:false,back:0,...m,...o}); };
  // ---------- a door that one walks against: the left hand is on it before the shoulder is
  let lean=0, at_=null; const busy=()=>!HO.ready||app.fists?.on||app.box?.on||app.playing?.()||G.hold||G.read||G.dark||G.view||app.hide?.on||app.hide?.moving?.()||app.HU?.scene||app.lift?.ride||app.hands?.up>.02||app.hands?.arms>.02||app.cloth?.under?.()||app.drawing?.()||U.taken('l');
  U.push=dt=>{ let q=null; const v=Math.hypot(me.vx,me.vz); if(!busy()&&v>.25) q=app.doors?.ahead?.(); if(q){ const g=[q.p[0],q.p[1],...q.n]; at_=at_&&lean>.02?mix(at_,g,1-Math.exp(-dt*22)):g; } lean=clamp(lean+(q&&q.s<.22?dt/.15:-dt/.20),0,1); if(!lean||!at_||busy()&&lean<1&&!q){ lean=0; at_=null; return; }
    const k=ss(0,1,lean), n=[at_[2],0,at_[3]], P=[at_[0],cam.y-.25,at_[1]], from=U.at([-.27,-.52,.22]), p=mix(from,P,k), N=unit(mix(U.dir([.25,.1,.9]),n.map(c=>-c),k)), D=unit(mix(U.dir([.1,.8,.5]),add([0,1,0],U.dir([.30,0,0])),k)); U.meet('l','open',p,N,D); };
  U.shows=()=>HO.shows()&&!app.box?.on; U.draw=()=>0; U.went=()=>{};
  return U; }
