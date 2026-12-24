// the last floor under the ground: the tubes go out, a few at a time, from behind. the dark keeps a little way back as long as one walks on. whoever dawdles is caught up, and in there more of them come. only the elevator that waits stays lit
export function night(app,G){
  const {M,me,snd,car,RUN,HERE}=app, U={r:0,deep:0,log:[]}, clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), ss=(a,b,x)=>{ const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t); }, rand=(a,b)=>a+Math.random()*(b-a), note=(...a)=>{ U.log.push([+G.t.toFixed(1),...a]); if(U.log.length>40) U.log.shift(); };
  // easy, as it is, hard: how fast it always comes, how far back it stays, when it begins, how long it stays dark
  const HOW=[[.26,17,20,20],[.44,13,13,32],[.70,10,8,55]], how=()=>HOW[app.hard?.id??1];
  let on=false, x=0, z=0, R=0, wait=0, due=0, step=3.6, jump=9, from=0, back=9, then=null; const V=new Float32Array(8); let alone=false;
  const lift=()=>{ const L=app.lift?.at; return L&&L.gap&&!L.gone?L:null; };
  // the same sums as in the picture: how much of the light is left at a place
  U.at=(px,pz)=>{ if(U.r<=0) return 1; let L=0; if(V[3]>0){ const u=px-V[4],v=pz-V[5],a=Math.abs(u*V[6]-v*V[7]),b=u*V[7]+v*V[6]; L=b<-.02?(a<.92&&b>-1.9?1:0):1-ss(.34,1,Math.hypot(a/2.02,b/3.1)); } return .010+.990*Math.max(L,ss(U.r-4.4,U.r+1,Math.hypot(px-x,pz-z))); };
  U.out=(px,pz)=>U.r>0&&U.at(px,pz)<.5;
  const send=()=>{ const L=alone?null:lift(); V[0]=x; V[1]=z; V[2]=U.r; V[3]=L?1:0; V[4]=L?L.x:0; V[5]=L?L.z:0; V[6]=L?L.c:0; V[7]=L?L.n:0; car.night(V); };
  U.enter=()=>{ alone=false; on=RUN.lv%4===3; R=U.r=0; U.deep=0; jump=back=9; then=null; due=0; x=app.lift?.from?.x??0; z=app.lift?.from?.z??0; wait=G.t+how()[2]; send(); };
  U.step=dt=>{ if(!on) return; const [v0,far,,stay]=how(), ride=!!app.lift?.ride, inside=!!app.lift?.within?.(); if(ride){ if(U.r){ R=U.r=0; send(); } return; }
    const d=Math.hypot(me.x-x,me.z-z), gap=d-R;
    if(G.t>wait&&!then&&!G.hold&&!app.HU?.scene&&!(inside&&app.lift.within()===app.lift.at)){ if(gap>-9) due+=dt*(v0+Math.max(0,gap-far)*.34)*(app.hide?.on?.4:1);
      if(due>=step){ due=0; from=R; R+=step; step=rand(2.9,4.6); jump=0; const g=Math.hypot(me.x-x,me.z-z)||1, q=Math.min(R,g+3); snd.trip(x+(me.x-x)/g*q,z+(me.z-z)/g*q,clamp(1.25-Math.abs(gap)/40,.5,1.2)); note('out',+R.toFixed(0),+(g-R).toFixed(0)); G.think('night1','뒤에서부터 불이 꺼지고 있어. 멈추지 말자',null,{max:3,gap:60,now:true,s:3.2}); } }
    // tubes do not simply go: they jump on once or twice
    jump+=dt; back+=dt; if(then&&back>=.95){ [x,z]=then; then=null; R=0; jump=9; wait=G.t+how()[2]; } U.r=then?(Math.sin(back*41)>back*1.6-.5?R:0):jump<.30?(jump<.05||jump>.12&&jump<.19?R:from):R; send();
    const lit=U.at(me.x,me.z); if(lit<.30&&!inside&&!then){ U.deep+=dt; if(U.deep>.8&&U.deep-dt<=.8){ note('caught up'); G.think('night2',G.with(app.torch()?'어둠에 따라잡혔어! 빨리 빠져나가자':'어둠에 따라잡혔어! 손전등 켜고 빨리 가자',app.torch()?null:'F'),null,{max:4,gap:30,now:true,s:3}); app.HU.next=Math.min(app.HU.next,G.t+rand(4,7)); } } else if(lit>.6) U.deep=0;
    // after a while the current comes back, and it begins again from behind
    if(U.deep>stay&&!then&&!app.HU.list.some(b=>!b.tame&&app.HU.after(b))){ back=0; U.deep=0; due=0; const L=lift(), a=L?Math.atan2(me.x-L.x,-(me.z-L.z)):me.yaw+Math.PI; then=[me.x+Math.sin(a)*15,me.z-Math.cos(a)*15]; note('light again'); snd.blink(); G.think('night3','불이 다시 들어왔어. 지금 가자',null,{max:3,gap:40,now:true,s:2.6}); } };
  U.gap=()=>on?Math.hypot(me.x-x,me.z-z)-R:null; /* by hand: dark as far as that; alone: not even the elevator stays lit */ U.set=(px,pz,r,a=false)=>{ alone=a; on=true; x=px; z=pz; R=U.r=r; jump=back=9; wait=1e9; send(); };
  return U; }
