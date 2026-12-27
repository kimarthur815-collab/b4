// the tubes go out as far as somebody says: the games of the tall man, of the guard and of the crawling one are played in the dark. how much light is left is worked out here just as in the picture
export function night(app,G){
  const {car}=app, U={r:0,log:[]}, clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), ss=(a,b,x)=>{ const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t); };
  let x=0, z=0, alone=false; const V=new Float32Array(8);
  const lift=()=>{ const L=app.lift?.at; return L&&L.gap&&!L.gone?L:null; };
  // the same sums as in the picture: how much of the light is left at a place
  U.at=(px,pz)=>{ if(U.r<=0) return 1; let L=0; if(V[3]>0){ const u=px-V[4],v=pz-V[5],a=Math.abs(u*V[6]-v*V[7]),b=u*V[7]+v*V[6]; L=b<-.02?(a<.92&&b>-1.9?1:0):1-ss(.34,1,Math.hypot(a/2.02,b/3.1)); } return .010+.990*Math.max(L,ss(U.r-4.4,U.r+1,Math.hypot(px-x,pz-z))); };
  U.out=(px,pz)=>U.r>0&&U.at(px,pz)<.5;
  const send=()=>{ const L=alone?null:lift(); V[0]=x; V[1]=z; V[2]=U.r; V[3]=L?1:0; V[4]=L?L.x:0; V[5]=L?L.z:0; V[6]=L?L.c:0; V[7]=L?L.n:0; car.night(V); };
  U.enter=()=>{ alone=false; U.r=0; send(); };
  // dark as far as that from there. alone: not even the elevator stays lit
  U.set=(px,pz,r,a=false)=>{ alone=a; x=px; z=pz; U.r=r; send(); };
  return U; }
