// the last way of all: not on foot. a car, the hall in the dark, and whoever steps into its light
import {H} from './world.js';
const N=Math.PI/2, X=a=>(2*a+1)*H, Z=b=>(2*b+1)*H, SEED=6071; // blocks of two by two cells: every second row of them is a lane, between them stand cars
// corner by corner, in blocks: along, across. the last one ends before the shutter
const TURNS=[[0,0],[8,0],[8,2],[18,2],[18,-2],[28,-2],[28,2],[40,2]], END={i:81,j:5}, R=5.6;
// ---------- the way: straight pieces and quarter circles. s: metres from where one starts
function lay(){ const P=TURNS.map(([a,b])=>[X(a),Z(b)]), L=[]; let s=0; const go=(x0,z0,x1,z1)=>{ const l=Math.hypot(x1-x0,z1-z0); if(l<.01) return; L.push({s,l,x:x0,z:z0,yaw:Math.atan2(x1-x0,-(z1-z0)),k:0}); s+=l; }; let [x,z]=P[0]; for(let i=1;i<P.length;i++){ const a=P[i-1],b=P[i],c=P[i+1], y0=Math.atan2(b[0]-a[0],-(b[1]-a[1])); if(!c){ go(x,z,b[0],b[1]); break; } const y1=Math.atan2(c[0]-b[0],-(c[1]-b[1])), d=Math.atan2(Math.sin(y1-y0),Math.cos(y1-y0)), e=[b[0]-Math.sin(y0)*R,b[1]+Math.cos(y0)*R]; go(x,z,...e); const l=Math.abs(d)*R; L.push({s,l,x:e[0],z:e[1],yaw:y0,k:Math.sign(d)/R}); s+=l; x=b[0]+Math.sin(y1)*R; z=b[1]-Math.cos(y1)*R; } return {L,all:s}; }
export const WAY=lay();
// place and direction so far along; o: so far to the right
export function at(s,o=0){ const L=WAY.L; let q=L[0]; for(const p of L) if(s>=p.s) q=p; const t=s-q.s; let x,z,yaw=q.yaw; if(!q.k){ x=q.x+Math.sin(yaw)*t; z=q.z-Math.cos(yaw)*t; } else { const r=1/q.k, cx=q.x+Math.cos(yaw)*r, cz=q.z+Math.sin(yaw)*r; yaw+=t*q.k; x=cx-Math.cos(yaw)*r; z=cz-Math.sin(yaw)*r; } return {x:x+Math.cos(yaw)*o,z:z+Math.sin(yaw)*o,yaw,k:q.k}; }
// which cells it goes through
const CELLS=new Set(); for(let n=1;n<TURNS.length;n++){ const [a,b]=TURNS[n-1],[c,d]=TURNS[n]; for(let i=2*Math.min(a,c);i<=2*Math.max(a,c)+1;i++) for(let j=2*Math.min(b,d);j<=2*Math.max(b,d)+1;j++) CELLS.add(i+','+j); }
const road=(i,j)=>CELLS.has(i+','+j), side=(o,i,j)=>{ const a=road(i,j), b=o?road(i,j-1):road(i-1,j); if(a&&b) return 'open'; if(!o&&i===END.i+1&&(j===4||j===5)) return 'wall'; return null; };
export function drive(app,G){
  const {M,me,cam,snd,$}=app, U={on:false,ready:false,s:0,o:0,v:0}, clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), ss=(a,b,x)=>{ const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t); };
  // where the eyes are in the car, where its lamps
  const EYE=[-.36,1.08,-.20], LAMP=[0,.60,2.02];
  U.load=()=>U.coming??=(async()=>{ U.ready=true; })();
  // ---------- the hall is another one, always the same
  U.hall=()=>{ M.setSeed(SEED,3); M.plan({road,side}); app.marks.fresh(); app.fresh(); };
  // everything that hangs on where the car is
  function place(){ const p=at(U.s,U.o), y=p.yaw+(U.turn||0), fx=Math.sin(y), fz=-Math.cos(y), rx=Math.cos(y), rz=Math.sin(y); U.car={x:p.x,z:p.z,yaw:y}; me.x=p.x+rx*EYE[0]+fx*EYE[2]; me.z=p.z+rz*EYE[0]+fz*EYE[2]; me.eye=EYE[1]; me.yaw=me.ty=y+(U.look?.[0]||0); me.pitch=me.tp=-.035+(U.look?.[1]||0); me.vx=me.vz=0; app.beams={p:[p.x+fx*LAMP[2],LAMP[1],p.z+fz*LAMP[2]],yaw:y,pitch:-.012}; }
  U.show=(s,o=0)=>{ U.on=true; U.s=s; U.o=o; U.v=0; app.force=3; place(); app.around(Math.floor(me.x/H),Math.floor(me.z/H)); };
  U.step=dt=>{ if(!U.on) return; place(); };
  return U; }
