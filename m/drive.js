// the last way of all: not on foot. a car, the hall in the dark, and whoever steps into its light
import {H} from './world.js';
import {HEAD,PIC,LIT,LOOK,finer} from './shaders.js';
import {cab,EYE as SEAT} from './cab.js';
import {chase} from './chase.js';
const N=Math.PI/2, X=a=>(2*a+1)*H, Z=b=>(2*b+1)*H, SEED=6071; // blocks of two by two cells: every second row of them is a lane, between them stand cars
// corner by corner, in blocks: along, across. the last one ends before the shutter
const TURNS=[[0,0],[8,0],[8,2],[18,2],[18,-2],[28,-2],[28,2],[54,2]], END={i:109,j:5}, R=5.6;
// ---------- the way: straight pieces and quarter circles. s: metres from where one starts
function lay(){ const P=TURNS.map(([a,b])=>[X(a),Z(b)]), L=[]; let s=0; const go=(x0,z0,x1,z1)=>{ const l=Math.hypot(x1-x0,z1-z0); if(l<.01) return; L.push({s,l,x:x0,z:z0,yaw:Math.atan2(x1-x0,-(z1-z0)),k:0}); s+=l; }; let [x,z]=P[0]; for(let i=1;i<P.length;i++){ const a=P[i-1],b=P[i],c=P[i+1], y0=Math.atan2(b[0]-a[0],-(b[1]-a[1])); if(!c){ go(x,z,b[0],b[1]); break; } const y1=Math.atan2(c[0]-b[0],-(c[1]-b[1])), d=Math.atan2(Math.sin(y1-y0),Math.cos(y1-y0)), e=[b[0]-Math.sin(y0)*R,b[1]+Math.cos(y0)*R]; go(x,z,...e); const l=Math.abs(d)*R; L.push({s,l,x:e[0],z:e[1],yaw:y0,k:Math.sign(d)/R}); s+=l; x=b[0]+Math.sin(y1)*R; z=b[1]-Math.cos(y1)*R; } return {L,all:s}; }
export const WAY=lay();
// place and direction so far along; o: so far to the right
export function at(s,o=0){ const L=WAY.L; let q=L[0]; for(const p of L) if(s>=p.s) q=p; const t=s-q.s; let x,z,yaw=q.yaw; if(!q.k){ x=q.x+Math.sin(yaw)*t; z=q.z-Math.cos(yaw)*t; } else { const r=1/q.k, cx=q.x+Math.cos(yaw)*r, cz=q.z+Math.sin(yaw)*r; yaw+=t*q.k; x=cx-Math.cos(yaw)*r; z=cz-Math.sin(yaw)*r; } return {x:x+Math.cos(yaw)*o,z:z+Math.sin(yaw)*o,yaw,k:q.k}; }
// how fast the bends let one go here
const SLOW=5.4, bends=WAY.L.filter(q=>q.k), limit=s=>{ let v=99; for(const q of bends){ if(s>q.s+q.l) continue; v=Math.min(v,s>=q.s?SLOW:Math.sqrt(SLOW*SLOW+2*3.2*(q.s-s))); } return v; };
// which cells it goes through. behind a bend the lane does not run on for ever
const CELLS=new Set(), WALLS=new Set(); for(let n=1;n<TURNS.length;n++){ const [a,b]=TURNS[n-1],[c,d]=TURNS[n]; for(let i=2*Math.min(a,c);i<=2*Math.max(a,c)+1;i++) for(let j=2*Math.min(b,d);j<=2*Math.max(b,d)+1;j++) CELLS.add(i+','+j); }
for(let n=1;n<TURNS.length-1;n++){ const [a,b]=TURNS[n], [p,q]=TURNS[n-1]; if(q===b) for(const j of [2*b,2*b+1]) WALLS.add('0,'+(a>p?2*a+4:2*a-2)+','+j); }
const road=(i,j)=>CELLS.has(i+','+j), side=(o,i,j)=>{ if(WALLS.has(o+','+i+','+j)) return 'wall'; const a=road(i,j), b=o?road(i,j-1):road(i-1,j); if(a&&b) return 'open'; if(!o&&i===END.i+1&&(j===4||j===5)) return 'wall'; return null; };
// ---------- the bonnet before one's eyes, and at the very end of what one sees nothing but air
const HOOD=(()=>{ const V=[],I=[],nx=30,ny=16, y=(x,k)=>.884-.058*k**1.5-.085*k**9-.032*(x/.78)**4+.011*Math.exp(-(((Math.abs(x)-.42)/.05)**2)); for(let j=0;j<=ny;j++) for(let i=0;i<=nx;i++){ const x=-.78+1.56*i/nx, k=j/ny, e=.004, a=(y(x+e,k)-y(x-e,k))/(2*e), b=(y(x,Math.min(1,k+e))-y(x,Math.max(0,k-e)))/((Math.min(1,k+e)-Math.max(0,k-e))*1.12), l=Math.hypot(a,1,b); V.push(x,y(x,k),1.00+1.12*k,-a/l,1/l,-b/l); } for(let j=0;j<ny;j++) for(let i=0;i<nx;i++){ const a=j*(nx+1)+i; I.push(a,a+1,a+nx+2,a,a+nx+2,a+nx+1); } return {V:new Float32Array(V),I:new Uint16Array(I)}; })();
const VS=HEAD+LIT+`layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; uniform vec4 uM[3]; out vec3 vP, vN, vL; out vec4 vE; void main(){ vec4 q=vec4(aP,1.); vL=aP; vP=vec3(dot(uM[0],q),dot(uM[1],q),dot(uM[2],q)); vN=vec3(dot(uM[0].xyz,aN),dot(uM[1].xyz,aN),dot(uM[2].xyz,aN)); vE=lit(vP,normalize(vN)); gl_Position=uVP*vec4(vP,1.); }`;
const FS=HEAD+PIC+LOOK+`uniform vec4 uB; in vec3 vP, vN, vL; in vec4 vE; out vec4 o; // how much comes back from where the lamps point, red from behind
void main(){ vec3 N=normalize(vN), V=normalize(uCam.xyz-vP); if(dot(N,V)<0.) N=-N; float nv=max(dot(N,V),.03), F=.045+.955*pow(1.-nv,5.), d=texture(tCol,vec3(vL.xz*1.3,3.)).g, seam=smoothstep(.0035,.0015,abs(abs(vL.x)-.735+.05*(vL.z-1.)))+smoothstep(.003,.001,abs(vL.z-2.075)); vec3 a=vec3(.30,.305,.30)*(.72+.45*d), E=whole(vE)+vec3(.93,1.,1.06)*uB.x*(.25+.75*max(dot(N,normalize(vec3(uTdir.x,.55,uTdir.z))),0.));
 vec3 c=a*E*(1.-.8*min(seam,1.)); c+=min(F*env(vP,reflect(-V,N),.80,1.,1),vec3(.5)); o=vec4(photo(c,vP),OFF(256)?0.:away(vP)); }`;
const WVS=HEAD+`layout(location=0) in vec3 aP; uniform vec4 uM[3], uMo[3]; uniform mat4 uWasV; uniform vec2 uSide; out vec3 vOld, vNew; void main(){ vec4 q=vec4(aP,1.); gl_Position=uVP*vec4(dot(uM[0],q),dot(uM[1],q),dot(uM[2],q),1.); vec4 a=uWasV*vec4(dot(uMo[0],q),dot(uMo[1],q),dot(uMo[2],q),1.); vOld=a.xyw; vNew=vec3(gl_Position.xy-uSide*gl_Position.w,gl_Position.w); }`, WFS=HEAD+`in vec3 vOld, vNew; out vec4 o; void main(){ o=vec4((vOld.xy/vOld.z-vNew.xy/vNew.z)*.5,0.,1.); }`;
const FAR_VS=HEAD+`uniform vec3 uR, uU, uF; out vec3 vP; void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); vP=uCam.xyz+(uF+uR*p.x+uU*p.y)*100.; gl_Position=uVP*vec4(vP,1.); }`, FAR_FS=HEAD+PIC+`in vec3 vP; out vec4 o; void main(){ o=vec4(photo(vec3(0.),vP),OFF(256)?0.:away(vP)); }`;
export function drive(app,G){
  const {gl,P,UNIT,M,me,cam,snd,car,$}=app, clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), ss=(a,b,x)=>{ const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t); }, ease=(dt,k)=>1-Math.exp(-dt*k), loc=(p,n)=>p[n]??(p[n]=gl.getUniformLocation(p,n));
  // s: how far along, o: how far beside the middle, v and w: how fast that changes. lead: how fast it would like to go. turn: the wheel, brake: the foot; whoever plays gives both, unless somebody else holds them
  const U={on:false,ready:false,s:0,o:0,v:0,w:0,lead:8.6,turn:0,brake:0,own:null,T:0,run:0,lamps:0,look:[0,0],nod:0,acc:0,jolt:[0,0,0],on_:0}; U.at=at; U.WAY=WAY;
  // where the eyes are in the car (to the right, up, ahead), where its lamps
  const EYE=[SEAT[0],SEAT[1],-SEAT[2]], LAMP=[0,.60,2.02]; U.cab=cab(app,U); let va=null,n=0,nil=null,was=null; const MA=new Float32Array(12);
  U.load=()=>U.coming??=(async()=>{ const {prog,ready}=app.kit, FN=app.two?finer:s=>s; await U.cab.load(); U.play=chase(app,G,U); await U.play.load(); P.hood=ready(prog(VS,FN(FS))); P.far=ready(prog(FAR_VS,FN(FAR_FS))); if(app.two) P.hoodW=ready(prog(WVS,WFS)); const buf=(t,d)=>{ const b=gl.createBuffer(); gl.bindBuffer(t,b); gl.bufferData(t,d,gl.STATIC_DRAW); }; va=gl.createVertexArray(); gl.bindVertexArray(va); buf(gl.ARRAY_BUFFER,HOOD.V); for(const k of [0,1]){ gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k,3,gl.FLOAT,false,24,k*12); } buf(gl.ELEMENT_ARRAY_BUFFER,HOOD.I); n=HOOD.I.length; gl.bindVertexArray(null); nil=gl.createVertexArray(); U.ready=true; })().catch(e=>{ console.warn('drive',e); U.coming=null; });
  // ---------- the hall is another one, always the same
  U.hall=()=>{ M.setSeed(SEED,3); M.plan({road,side}); app.marks.fresh(); app.fresh(); };
  // from the car's own space (to the right, up, ahead) into the room, and a direction
  U.out=(x,y,z)=>{ const c=U.car, r=c.ax; return [c.x+r[0]*x+r[3]*y+r[6]*z,r[1]*x+r[4]*y+r[7]*z,c.z+r[2]*x+r[5]*y+r[8]*z]; };
  // everything that hangs on where the car is
  function place(){ const p=at(U.s,U.o), y=p.yaw+(U.slip||0)+U.jolt[0], q=(U.dive||0)+U.jolt[1], r=(U.roll||0)+U.jolt[2], sy=Math.sin(y),cy=Math.cos(y),sq=Math.sin(q),cq=Math.cos(q),sr=Math.sin(r),cr=Math.cos(r), f=[sy*cq,sq,-cy*cq], x0=[cy,0,sy], u0=[x0[1]*f[2]-x0[2]*f[1],x0[2]*f[0]-x0[0]*f[2],x0[0]*f[1]-x0[1]*f[0]], X=x0.map((v,i)=>v*cr+u0[i]*sr), Y=u0.map((v,i)=>v*cr-x0[i]*sr); U.car={x:p.x,z:p.z,yaw:y,pitch:q,roll:r,ax:[...X,...Y,...f],k:p.k}; for(let i=0;i<3;i++){ MA[i*4]=X[i]; MA[i*4+1]=Y[i]; MA[i*4+2]=f[i]; MA[i*4+3]=[p.x,0,p.z][i]; }
    const e=U.out(...EYE); me.x=e[0]; me.z=e[2]; me.eye=e[1]; me.yaw=me.ty=y+U.look[0]; me.pitch=me.tp=clamp(-.030+q+U.nod+U.look[1],-1,1); app.tilt=r*.55; me.vx=me.vz=me.run=0; const l=U.out(...LAMP); app.beams=U.lamps>.01?{p:l,yaw:y,pitch:-.014+q*.7+(U.high||0)}:null; app.force=9.5*U.lamps; }
  // ---------- hands and feet
  const K={}; let el=null, grip=null, foot=null; const CODE={KeyA:'l',ArrowLeft:'l',KeyD:'r',ArrowRight:'r',KeyS:'b',ArrowDown:'b',Space:'b'};
  function board(){ if(el) return el; el=document.createElement('div'); el.id='drv'; el.hidden=true; el.innerHTML='<div class="wh"><i></i><b></b></div><div class="br"><b>브레이크</b></div>'; $('stage').append(el); const w=el.children[0]; el.addEventListener('pointerdown',e=>{ if(!U.on||e.pointerType==='mouse'&&e.button) return; e.preventDefault(); try{ el.setPointerCapture(e.pointerId); }catch(x){} const r=el.getBoundingClientRect(), x=e.clientX-r.left; if(x<r.width*.5){ if(!grip) grip={id:e.pointerId,x:e.clientX,u:0}; } else foot=e.pointerId; }); el.addEventListener('pointermove',e=>{ if(grip?.id===e.pointerId){ const d=(e.clientX-grip.x)/58; grip.u=clamp(d,-1,1); if(Math.abs(d)>1) grip.x=e.clientX-Math.sign(d)*58; } }); const off=e=>{ if(grip?.id===e.pointerId) grip=null; if(foot===e.pointerId) foot=null; }; for(const k of ['pointerup','pointercancel','lostpointercapture']) el.addEventListener(k,off); el.addEventListener('contextmenu',e=>e.preventDefault()); U.el=el; w.style.setProperty('--u',0); return el; }
  addEventListener('keydown',e=>{ const c=CODE[e.code]; if(!U.on||!c) return; K[c]=1; e.preventDefault(); }); addEventListener('keyup',e=>{ const c=CODE[e.code]; if(c) K[c]=0; }); addEventListener('blur',()=>{ for(const k in K) K[k]=0; grip=null; foot=null; });
  const hands=()=>U.own||U.raw();
  U.raw=()=>({turn:grip?grip.u:(K.r?1:0)-(K.l?1:0),brake:foot!=null||K.b?1:0});
  // ---------- on and off
  U.enter=()=>{ Object.assign(U,{on:true,s:4,o:0,v:0,w:0,T:0,turn:0,brake:0,dive:0,roll:0,slip:0,nod:0,acc:0,look:[0,0],lamps:0,lead:0,own:null,far:undefined,expo:6.5,run:0,high:0}); U.jolt=[0,0,0]; was=null; grip=foot=null; for(const k in K) K[k]=0; board(); app.tilt=0; place(); };
  U.leave=()=>{ U.on=false; app.beams=null; app.force=null; app.tilt=0; app.expo0=0; M.plan?.(null); car.lamp(0,0,0,0); if(el) el.hidden=true; snd.motor?.(null); };
  U.show=(s,o=0)=>{ U.on=true; U.s=s; U.o=o; U.v=0; U.lamps=1; place(); app.around(Math.floor(me.x/H),Math.floor(me.z/H)); };
  U.kick=(y=0,p=0,r=0)=>{ U.hit=[y,p,r,0]; };
  U.step=dt=>{ if(!U.on) return; dt=Math.min(dt,.05); U.T+=dt; const h=hands(); U.turn+=(h.turn-U.turn)*ease(dt,h.turn?9:7); U.brake+=(h.brake-U.brake)*ease(dt,h.brake?16:10); U.feet=h.brake>.5;
    // along
    const v0=U.v, want=Math.min(U.lead,limit(U.s)), a=h.brake>.5?-10.5:clamp((want-U.v)*2.4,-6,h.gas?4.4:3.3); U.v=Math.max(0,U.v+a*dt); U.s=Math.min(U.far??WAY.all-3,U.s+(U.v+v0)/2*dt); const acc=dt>0?(U.v-v0)/dt:0; U.acc+=(acc-U.acc)*ease(dt,14);
    // across: it answers the wheel only as long as it rolls, and finds back by itself
    const w=Math.abs(U.turn)>.06?U.turn*3.4*Math.min(1,U.v/4.5):-U.o*.75*Math.min(1,U.v/6); const w0=U.w; U.w+=(w-U.w)*ease(dt,5.5); U.o+=U.w*dt; if(Math.abs(U.o)>2.35){ U.o=Math.sign(U.o)*2.35; if(Math.abs(U.w)>1.2) U.scrape?.(Math.sign(U.o)); U.w*=-.15; } const lat=(U.w-w0)/Math.max(dt,.001);
    // how it leans, and how the head follows
    const c=at(U.s,U.o), k=c.k, g=U.v*U.v*k; U.slip+=(Math.atan2(U.w,Math.max(U.v,3.2))*.95-U.slip)*ease(dt,12); U.roll+=((-g*.0050-lat*.0040)-U.roll)*ease(dt,7); U.dive+=(U.acc*.0046-U.dive)*ease(dt,9); U.nod+=((U.acc<-4?.0060*U.acc:0)-U.nod)*ease(dt,6); const y1=at(U.s+Math.max(4,U.v*.9),0).yaw, ahead=Math.atan2(Math.sin(y1-c.yaw),Math.cos(y1-c.yaw)); const T=U.eyes||[0,0]; U.look[0]+=(clamp(ahead*.42,-.32,.32)-U.slip*.62+T[0]-U.look[0])*ease(dt,U.eyes?5:3.2); U.look[1]+=(T[1]-U.look[1])*ease(dt,5);
    // it trembles, and shakes when something strikes it
    const m=U.run*(.0006+.0011*Math.min(1,U.v/9)); let j=[Math.sin(U.T*61)*m*.3,Math.sin(U.T*83)*m*.8+Math.sin(U.T*47+1)*m*.6,Math.sin(U.T*53)*m]; if(U.hit){ const q=U.hit; q[3]+=dt; const e=Math.exp(-q[3]*6.5), z=Math.cos(q[3]*31); j=j.map((v,i)=>v+q[i]*e*z); if(q[3]>1) U.hit=null; } U.jolt=j;
    U.rot=-(U.turn*.80+k*2.6*Math.min(1,U.v/3)-U.o*(Math.abs(U.turn)>.06?0:.10)); U.cab.rot+=(clamp(U.rot,-1.15,1.15)-U.cab.rot)*ease(dt,9); U.cab.kmh=U.v*3.6*1.25/200; { const g=U.v<4?U.v/4:U.v<7.4?.45+(U.v-4)/7:.50+(U.v-7.4)/12, r=U.run*(.105+.42*g*(h.brake>.5?.7:1)); U.cab.rpm+=(r-U.cab.rpm)*ease(dt,6); }
    place(); U.cab.front=.050*U.lamps; if(el&&!el.hidden){ el.children[0].style.setProperty('--u',U.turn.toFixed(3)); el.children[1].classList.toggle('on',h.brake>.5); } snd.motor?.(U); U.play?.step(dt); };
  U.controls=v=>{ board(); el.hidden=!v; el.classList.toggle('keys',!app.touch); };
  // ---------- what of it lies in the room
  U.world=()=>{ if(!U.ready||!U.car) return 0; const ax=app.axes(); let p=P.far; gl.useProgram(p); gl.uniform3fv(loc(p,'uR'),ax.r); gl.uniform3fv(loc(p,'uU'),ax.u); gl.uniform3fv(loc(p,'uF'),ax.f); gl.bindVertexArray(nil); gl.disable(gl.CULL_FACE); gl.drawArrays(gl.TRIANGLES,0,3); p=P.hood; gl.useProgram(p); gl.uniform4fv(loc(p,'uM'),MA); gl.uniform4f(loc(p,'uB'),.055*U.lamps,0,0,0); gl.bindVertexArray(va); gl.drawElements(gl.TRIANGLES,n,gl.UNSIGNED_SHORT,0); gl.bindVertexArray(null); return n/3+(U.play?.world?.()||0); };
  U.went=(V,j)=>{ if(!P.hoodW||!U.car) return; const p=P.hoodW; was??=new Float32Array(MA); gl.useProgram(p); gl.uniformMatrix4fv(loc(p,'uWasV'),false,V); gl.uniform2f(loc(p,'uSide'),...j); gl.uniform4fv(loc(p,'uM'),MA); gl.uniform4fv(loc(p,'uMo'),was); gl.bindVertexArray(va); gl.drawElements(gl.TRIANGLES,n,gl.UNSIGNED_SHORT,0); gl.bindVertexArray(null); };
  U.done=()=>{ was??=new Float32Array(12); was.set(MA); };
  // the mirror over the windscreen, as long as somebody can be seen in it: the room and who sits behind, drawn once more
  const MC=[.020,1.246,.395], MN=[-.31158,-.13011,-.94127], MX=[.94934,0,-.31425], MY=[-.04089,.99150,-.12352]; U.panes=()=>{ if(!U.mirror||!U.car) return []; const d=v=>{ const a=U.out(0,0,0), b=U.out(...v); return [b[0]-a[0],b[1]-a[1],b[2]-a[2]]; }, c=(x,y)=>U.out(MC[0]+MX[0]*x+MY[0]*y,MC[1]+MX[1]*x+MY[1]*y,MC[2]+MX[2]*x+MY[2]*y); return [{kind:'glass',own:1,f:1,d:.6,p:U.out(...MC),n:d(MN),c:[c(-.126,-.033),c(.126,-.033),c(.126,.033),c(-.126,.033)],at:[Math.floor(me.x/H),Math.floor(me.z/H)],L:{ci:0,cj:0}}]; };
  U.struck=()=>U.cab.hurt();
  U.draw=(ax,S,seed)=>U.cab.draw(ax,S,seed)+(U.play?.draw()||0);
  return U; }
