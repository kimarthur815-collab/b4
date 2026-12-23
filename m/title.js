// the first screen: a wall down here with the name painted on it, one tube that will not last much longer,
// and the elevator, whose display counts the floors while everything is being fetched.
// two pictures of the same place, lamp on and lamp dead, laid over how far away every point is, so that the eye can move a little
const HERE=new URL('.',import.meta.url).href, $=i=>document.getElementById(i);
const VS=`attribute vec2 p; varying vec2 v; void main(){ v=p*.5+.5; gl_Position=vec4(p,0.,1.); }`;
const FS=`precision highp float; varying vec2 v;
uniform sampler2D tOn,tOff,tFar,tBit; uniform vec4 uFit; uniform vec2 uMove, uPx; uniform vec4 uLamp; uniform float uFloor, uSeed; // place on the picture | how the head moves | lamp, eye that gets used to the dark, somebody there, all of it
const vec4 LED=vec4(.425,.376296,.05,.059259), MAN=vec4(.285,.474074,.088333,.334815);
float hash(vec2 q){ vec3 a=fract(vec3(q.xyx)*.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
float frame(vec2 q, float e){ vec2 d=min(q,1.-q); return smoothstep(0.,e,min(d.x,d.y)); }
void main(){ vec2 s=vec2(v.x,1.-v.y), p=s*uFit.xy+uFit.zw; float k=texture2D(tFar,p).r; p+=uMove*(k-.36);
 vec3 a=texture2D(tOn,p).rgb, b=texture2D(tOff,p).rgb;
 vec2 q=(p-LED.xy)/LED.zw*vec2(120.,80.); float w=clamp(min(min(q.x-24.,68.-q.x),min(q.y-27.5+(q.x-23.)*.148,59.-(q.x-23.)*.0986-q.y)),0.,1.); if(w>0.){ vec3 c=texture2D(tBit,vec2(q.x,q.y+uFloor*80.)/512.).rgb; a=mix(a,c,w); b=mix(b,c,w); }
 q=(p-MAN.xy)/MAN.zw; w=frame(q,.12)*uLamp.z; if(w>0.) b=mix(b,texture2D(tBit,(vec2(128.,0.)+q*vec2(212.,452.))/512.).rgb,w);
 a*=a; b*=b; vec3 c=mix(b*uLamp.y,a,uLamp.x); vec2 u=s-.5; c*=1.-smoothstep(.08,.60,dot(u,u))*.75; c=sqrt(c*uLamp.w);
 float g=hash(floor(gl_FragCoord.xy/uPx.x)+uSeed*vec2(37.,71.))+hash(floor(gl_FragCoord.xy/uPx.x)+uSeed*vec2(91.,13.))-1.; c+=g*(.018+.034*c.g*(1.-c.g))*uLamp.w; gl_FragColor=vec4(c,1.); }`;

export const FRONT=(()=>{
  const box=$('front'), cv=$('art'), stage=$('stage'), still=matchMedia('(prefers-reduced-motion:reduce)').matches, U={on:true,flick:1,hear:null};
  let gl=null, prog=null, L={}, raf=0, t0=0, was=0, seen=null, w=0, h=0;
  // what the lamp does: a list of [second, how bright it wants to be]. it goes out a little slower than it comes on
  let plan=[[0,0],[.75,.5],[.82,0],[1.02,.9],[1.08,.05],[1.42,1]], at=0, next=9, want=0, f=0, eye=1, man=0, all=0, page=false, leaving=0, last=0, floor=0, goal=0, led=0;
  U.shown=new Promise(r=>seen=r);
  const pic=u=>new Promise((ok,no)=>{ const i=new Image(); i.decoding='async'; i.onload=()=>ok(i); i.onerror=()=>no(new Error(u)); i.src=HERE+'ui/'+u; });
  async function open(){ const [on,off,far,bit]=await Promise.all(['on.webp','off.webp','depth.webp','bits.webp'].map(pic)); gl=cv.getContext('webgl',{alpha:false,antialias:false,depth:false,stencil:false}); if(!gl) throw new Error('no webgl');
    prog=gl.createProgram(); for(const [k,s] of [[gl.VERTEX_SHADER,VS],[gl.FRAGMENT_SHADER,FS]]){ const o=gl.createShader(k); gl.shaderSource(o,s); gl.compileShader(o); gl.attachShader(prog,o); } gl.linkProgram(prog); if(!gl.getProgramParameter(prog,gl.LINK_STATUS)) throw new Error('title '+gl.getProgramInfoLog(prog)); gl.useProgram(prog);
    gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW); const a=gl.getAttribLocation(prog,'p'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a,2,gl.FLOAT,false,0,0);
    [['tOn',on],['tOff',off],['tFar',far],['tBit',bit]].forEach(([n,i],k)=>{ gl.activeTexture(gl.TEXTURE0+k); gl.bindTexture(gl.TEXTURE_2D,gl.createTexture()); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE); gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,i); for(const [q,v] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D,q,v); gl.uniform1i(gl.getUniformLocation(prog,n),k); });
    for(const n of ['uFit','uMove','uPx','uLamp','uFloor','uSeed']) L[n]=gl.getUniformLocation(prog,n); }
  function size(){ const W=stage.clientWidth,H=stage.clientHeight; if(!W||!H) return false; const d=Math.min(devicePixelRatio||1,2,1920/W), a=Math.round(W*d), b=Math.round(H*d); if(a!==w||b!==h){ w=cv.width=a; h=cv.height=b; gl.viewport(0,0,w,h); } const A=16/9,S=W/H,z=.965, x=(S>A?1:S/A)*z, y=(S>A?A/S:1)*z; gl.uniform4f(L.uFit,x,y,Math.min(1-x-.01,Math.max(.01,.56-x/2)),Math.min(1-y-.01,Math.max(.01,.475-y/2))); gl.uniform2f(L.uPx,Math.max(1,Math.round(d*.75)),0); return true; }
  // mostly it burns. now and then it stumbles, and once in a while it stays dark long enough to see that you are not alone
  let mx=0,my=0,hx=0,hy=0; if(matchMedia('(pointer:fine)').matches) addEventListener('mousemove',e=>{ mx=e.clientX/innerWidth-.5; my=e.clientY/innerHeight-.5; });
  function lamp(t,dt){ if(leaving||page||still) { /* told what to do */ } else if(t>next){ const r=Math.random(), R=(a,b)=>a+Math.random()*(b-a); at=t; if(r<.24){ const d=R(1.5,2.3); plan=[[0,0],[.06,.6],[.13,0],[d,.5],[d+.05,0],[d+.22,1]]; last=1; next=t+d+R(9,16); } else { plan=r<.6?[[0,.25],[.07,1]]:[[0,.1],[.06,.8],[.13,.05],[.20,1]]; last=0; next=t+R(4,10); } }
    for(const [s,v] of plan) if(t-at>=s) want=v; f+=(want-f)*(1-Math.exp(-dt*(want>f?70:want>.02?40:22))); if(f<.003) f=0; const g=f<.05?1:.26; eye+=(g-eye)*(1-Math.exp(-dt*(g>eye?1.5:30))); man=last&&f<.05&&(leaving||t-at>.5)?1:0; }
  function step(ts){ if(!gl) return; raf=requestAnimationFrame(step); if(!t0) t0=ts; const t=(ts-t0)/1000, dt=Math.min(.1,t-was); was=t; if(document.hidden||!size()) return; lamp(t,dt); if(leaving){ const k=t-leaving; all=k<.95?1:Math.max(0,1-(k-.95)/.42); } else all=Math.min(1,all+dt*1.6);
    // the display never skips a floor
    if((led-=dt)<0&&floor<goal){ floor++; led=.42; } U.flick=f; const q=1-Math.exp(-dt*2.2); hx+=(mx-hx)*q; hy+=(my-hy)*q; const m=still?0:1; gl.uniform2f(L.uMove,m*(.0062*Math.sin(t*.31)+.0030*Math.sin(t*.73+1)-.020*hx),m*(.0040*Math.sin(t*.43+2)+.0018*Math.sin(t*1.57)-.012*hy)); gl.uniform4f(L.uLamp,f,eye,man,all); gl.uniform1f(L.uFloor,floor); gl.uniform1f(L.uSeed,Math.floor(t*24)%97+1); gl.drawArrays(gl.TRIANGLES,0,3); U.hear?.(dt,f); }
  // how far everything is: 0 .. 1, the last floor only when it is really there
  U.load=k=>{ goal=Math.max(goal,k>=1?4:Math.min(3,Math.floor(k*4))); };
  // a page of the menu is open: the lamp stays dead and the eye gets used to it
  U.dark=v=>{ if(page===v||leaving) return; page=v; at=was; last=0; plan=v?[[0,.3],[.05,0]]:[[0,.6],[.05,.1],[.12,1]]; next=was+6; };
  // away: the lamp goes, for a moment there is only the light of the elevator, then nothing
  U.leave=()=>new Promise(done=>{ if(!raf){ box.classList.add('black'); setTimeout(done,500); return; } page=false; leaving=was; at=was; last=1; plan=[[0,.2],[.05,1],[.13,0]]; floor=goal=4; setTimeout(done,1420); });
  U.gone=()=>{ U.on=false; cancelAnimationFrame(raf); raf=0; box.classList.add('off'); setTimeout(()=>{ box.hidden=true; gl?.getExtension('WEBGL_lose_context')?.loseContext(); gl=null; cv.width=cv.height=1; },1000); };
  open().then(()=>{ if(U.on===false){ seen(true); return; } raf=requestAnimationFrame(step); requestAnimationFrame(()=>{ box.classList.add('lit'); seen(true); }); }).catch(e=>{ console.warn(e); box.classList.add('plain','lit'); seen(false); });
  setTimeout(()=>seen(false),4000);
  return U; })();
