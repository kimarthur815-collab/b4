// cars that have been standing down here for a long time. one of them has lost a wheel: the hub it sat on, and the bricks that hold the car up instead
import {tools} from './pipes.js';
// which points of a loaded car belong to the wheel that is gone. where that one was stands in world.js
export const BARE={ kiri10:{off:[[4335,5070],[6457,6807],[10725,10752],[10765,10776],[11308,11399]]}, kiri86:{off:[[8937,8948],[10107,10468]]}, milano:{off:[[228,255],[4060,4503]]} };
const dim=(c,k)=>c.map(v=>v*k), IRON=[.040,.033,.028], RUST=[.056,.024,.012], WORN=[.105,.088,.072], ZN=[.15,.14,.125], im={k:3,sp:.20,gl:.34}, rm={k:0,sp:.05,gl:.22}, wm={k:3,sp:.34,gl:.50};
export function cars_(A){
  // it looks along +z: a disc with a slot for the air, rusty but for the ring where the pads have run, the face with its five studs, the calliper and its hose
  const hub=Q=>T=>{ const {lathe,box,rod}=tools(T,Q), n=Q?16:30, C=[0,0,0], F=[0,0,1];
    lathe([0,0,-.012],F,[[0,.128],[0,.1485],[.0085,.1500]],IRON,{...im,sides:n}); if(!Q) lathe([0,0,-.0035],F,[[0,.144],[.007,.144]],[.02,.016,.013],{...rm,sides:n}); lathe([0,0,.0035],F,[[0,.1500],[.0080,.1488]],IRON,{...im,sides:n}); lathe([0,0,.0115],F,[[0,.1488],[.0006,.1430]],RUST,{...rm,sides:n}); lathe([0,0,.0121],F,[[0,.1430],[.0002,.0960]],WORN,{...wm,sides:n}); lathe([0,0,.0121],F,[[0,.0960],[.0004,.0890],[.0300,.0860],[.0335,.0820]],RUST,{...rm,sides:n}); lathe([0,0,.0456],F,[[0,.0820],[.0006,.0350]],dim(RUST,.85),{...rm,sides:n}); lathe([0,0,.0456],F,[[0,.0350],[.0060,.0345],[.0090,.0320],[.0095,.0285],[.0060,.0280],[.0055,0]],IRON,{...im,sides:Q?10:18});
    for(let k=0;k<5;k++){ const a=k/5*6.28319+.31, p=[Math.sin(a)*.0540,Math.cos(a)*.0540]; lathe([p[0],p[1],.0460],F,[[0,.0062],[.0245,.0062],[.0262,.0050],[.0262,0]],ZN,{...wm,sides:Q?5:8}); if(!Q) lathe([p[0],p[1],.0460],F,[[0,.0098],[.0014,.0092],[.0015,.006]],dim(IRON,.7),{...rm,sides:10}); }
    // the calliper grips the disc from behind
    const G=[-.128,.052], tilt=[-.93,.37]; box([G[0]-.004,G[1],.012],[.058,.150,.088],dim(IRON,1.15),im); box([G[0]-.032,G[1]+.002,.006],[.028,.108,.060],dim(IRON,.95),im); if(!Q){ for(const y of [-.056,.060]) lathe([G[0]-.012,G[1]+y,.0560],F,[[0,.0088],[.0060,.0086],[.0066,.0060],[.0066,0]],ZN,{...wm,sides:6}); box([G[0]-.004,G[1],.0575],[.034,.084,.003],RUST,rm);
      rod([G[0]-.030,G[1]+.040,-.020],[G[0]-.046,G[1]+.105,-.055],.0058,[.012,.012,.012],{k:0,sp:.06,gl:.45,sides:7}); rod([G[0]-.046,G[1]+.105,-.055],[G[0]+.010,G[1]+.170,-.100],.0058,[.012,.012,.012],{k:0,sp:.06,gl:.45,sides:7}); }
    // what the disc sits on: the stub, and the sheet of steel behind it
    lathe([0,0,-.055],F,[[0,.052],[.043,.052]],dim(IRON,.7),{...rm,sides:Q?8:14}); lathe([0,0,-.020],F,[[0,.128],[.001,.120],[.0012,.052]],dim(IRON,.55),{...rm,sides:n}); };
  A('hub',hub(0),{far:[hub(1)]});
  // a stack of bricks, two and two crosswise, none quite straight, some with a corner gone
  const stack=(rows,Q)=>T=>{ const {quad}=T; let s=rows*77+5; const R=()=>(s=s*16807%2147483647)/2147483647-.5; for(let j=0;j<rows;j++) for(const e of [-1,1]){ const t=(j&1?1.5708:0)+R()*.10, c=Math.cos(t), n=Math.sin(t), cx=(j&1?0:e*.0485)+R()*.008, cz=(j&1?e*.0485:0)+R()*.008, y0=j*.0572, h=.0564, W=.0450, L=.0950, k=.90+R()*.60, col=[.078*k,.031*k*(1+R()*.3),.021*k], g=.0035, w=(x,y,z)=>[cx+c*x+n*z,y0+y,cz+c*z-n*x], N=(x,y,z)=>[c*x+n*z,y,c*z-n*x], q={k:0,sp:.03,gl:.10}, low=p=>.40+.60*Math.min(1,(p[1]-y0)/.030)*Math.min(1,.45+p[1]/.09);
      for(const [a,b,nx,nz] of [[W,L,1,0],[W,L,-1,0],[L,W,0,1],[L,W,0,-1]]){ const P=(u,v,d)=>nx?w(nx*(a-d),v,-nx*u):w(nz*u,v,nz*(a-d)), m=b-g; quad(P(-m,0,0),P(m,0,0),P(m,h-g,0),P(-m,h-g,0),N(nx,0,nz),col,{...q,ao:low}); if(!Q){ quad(P(-m,h-g,0),P(m,h-g,0),P(m-g,h,g),P(-m+g,h,g),N(nx*.7,.7,nz*.7),dim(col,1.25),q); const f=nx?[nx*.7,0,-nx*.7]:[nz*.7,0,nz*.7]; quad(P(m,0,0),nx?w(nx*(a-g),0,-nx*b):w(nz*b,0,nz*(a-g)),nx?w(nx*(a-g),h-g,-nx*b):w(nz*b,h-g,nz*(a-g)),P(m,h-g,0),N(...f),dim(col,1.18),{...q,ao:low}); } }
      quad(w(-W+g,h,L-g),w(W-g,h,L-g),w(W-g,h,-L+g),w(-W+g,h,-L+g),[0,1,0],dim(col,.80),q); } };
  for(const r of [3,4]) A('brk'+r,stack(r,0),{far:[stack(r,1)]}); }
