// how the ring is drawn: the place itself, those who watch, the lamps and the dust in their light. what happens in it is decided in box.js
import {HEAD,PIC,LIT,ringed,finer,BODY_VS,BODY_FS} from './shaders.js';
import {build,crowd,lamps} from './arena.js';
// ---------- the place. the light on every point of it is known beforehand; only who stands in the way is asked now
const PLACE_VS=HEAD+`layout(location=0) in vec3 aP; layout(location=1) in vec4 aN; layout(location=2) in vec2 aU; layout(location=3) in vec4 aC; layout(location=4) in vec4 aL; out vec3 vP, vN, vC, vL; out vec2 vU; out vec4 vW; flat out int vM;
void main(){ vP=aP; vN=aN.xyz; vU=aU; vC=aC.rgb*aC.rgb; vM=int(aC.a*255.+.5); vL=aL.rgb*aL.rgb*aL.rgb*1.6; vec4 w=rows(aP,normalize(aN.xyz)); float s=dot(w,vec4(1.)); vW=(s>1e-5?w/s:vec4(.25))*aL.a; gl_Position=uVP*vec4(aP,1.); }`;
const PLACE_FS=HEAD+PIC+`uniform sampler2DArray tFab_; uniform sampler2D tR0, tR1, tR3, tFab; in vec3 vP, vN, vC, vL; in vec2 vU; in vec4 vW; flat in int vM; out vec4 o;
// what the four rows of lamps leave on something that shines
vec3 gleam(vec3 p, vec3 r, float n){ vec3 c=vec3(0.); for(int k=0;k<4;k++){ vec3 a=uGa[k].xyz, L0=uGp[k].xyz-a-p, Ld=2.*a; float rl=dot(r,Ld), t=clamp((dot(r,L0)*rl-dot(L0,Ld))/max(dot(Ld,Ld)-rl*rl,1e-4),0.,1.); vec3 v=L0+Ld*t; float d2=dot(v,v), ca=max(dot(v,r)*inversesqrt(d2),0.); c+=uGc[k].rgb*min(uGc[k].w/d2*(n+2.)*.159*pow(ca,n),14.); } return c; }
void main(){ vec3 N=normalize(vN), V=normalize(uCam.xyz-vP), a=vC; float g=0., F0=.04, d=distance(vP,uCam.xyz);
 if(vM==7){ // the wall of lamps
  vec2 G=vec2(208.,70.), q=vU*G, f=fract(q)-.5; vec3 t=texture(tR3,(floor(q)+.5)/G).rgb; t*=t; float w=max(fwidth(q.x),fwidth(q.y)), m=mix(smoothstep(.46,.30,length(f))*2.2,1.,smoothstep(.25,.7,w)); o=vec4(photo((t*2.2*m+vec3(.004,.0045,.005))*uRh.y+vL*vec3(.03),vP),away(vP)); return; }
 if(vM==5){ int k=abs(vP.x)>abs(vP.z)?(vP.x>0.?1:3):(vP.z>0.?0:2); if(abs(abs(vP.x)-3.35)<.35&&abs(abs(vP.z)-3.35)<.35) k=abs(N.x)>abs(N.z)?(N.x<0.?1:3):(N.z<0.?0:2); o=vec4(photo(vec3(1.02,1.,.95)*(.05+15.*one4(uRw,k)),vP),away(vP)); return; }
 if(vM==0){ vec3 t=texture(tR0,vU).rgb; a*=t*t; vec2 u=vP.xz; vec4 f=texture(tFab,u/1.9), f2=texture(tFab,u.yx/.31+.37); float up=step(.5,N.y); a*=mix(1.,.86+.26*f2.b,.55*up)*(.94+.10*f.b); N=normalize(N+vec3((f.x-.5)*.10+(f2.x-.5)*.12,0.,(f.y-.5)*.10+(f2.y-.5)*.12)*up); g=.12; }
 else if(vM==1){ vec3 t=texture(tR1,vU).rgb; a*=t*t; vec4 f=texture(tFab,vec2(vP.x+vP.z,vP.y)/.9); a*=.86+.24*f.b; g=.10; }
 else if(vM==2){ vec3 t=texture(tCol,vec3((vec2(vP.x+vP.z,vP.y))/.7,3.)).rgb; a*=.80+.30*t.g; g=.50; F0=.040; }
 else if(vM==3){ g=vP.y>4.5?0.:.50; F0=.16; }
 else if(vM==4){ vec2 u=abs(vN.y)>.5?vP.xz:vec2(vP.x+vP.z,vP.y); vec3 t=texture(tCol,vec3(u/2.1,4.)).rgb; t*=t*2.6; a*=t*vec3(.40,.39,.375); g=.2; }
 vec4 v=max(abs(vP.x),abs(vP.z))<3.9?veils(vP,normalize(vN)):vec4(1.); float own=dot(vW,vec4(1.)); vec3 E=vL*(dot(vW,uRw*v)+(1.-own)*ALLROWS); if(vM==0) E*=clamp(1.+(N.y-1.)*.0+dot(N.xz,normalize(vP.xz+1e-3))*-.35,.7,1.3);
 vec3 c=a*E; if(g>.05){ float nv=max(dot(N,V),0.), F=(F0+(1.-F0)*pow(max(1.-nv,0.),5.))*g, sh=clamp(dot(vW,uRw*v)*1.2+.05,0.,1.)*smoothstep(.0,.05,dot(E,vec3(.33))); c+=F*sh*gleam(vP,reflect(-V,N),mix(6.,900.,g*g*g))+F*vec3(.016,.017,.02)*E; }
 o=vec4(photo(c,vP),away(vP)); }`;
// ---------- those who watch: a picture of each from three sides, turned towards whoever looks
const CROWD_VS=HEAD+`layout(location=0) in vec4 iA; layout(location=1) in vec4 iB; out vec2 vU; out vec3 vP; flat out vec3 vL; out float vH; // place, height | light, who
float rnd(float n){ return fract(sin(n*12.9898)*43758.5453); }
void main(){ vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1); float n=floor(iB.w+.001), id=float(gl_InstanceID), ph=rnd(id)*6.2831853, r=rnd(id+.37), T=uRg.x, loud=uRg.y; int v=int(mod(n,8.));
 bool sheet_=v<2||v==7; float h=v==5?1.75:v==6?1.60:1.36, y0=sheet_?.10:v==4?.62:v==5?.36:v==6?.46:.50;
 vec2 c=uCam.xz-iA.xz, m=-iA.xz; float ang=atan(m.x*c.y-m.y*c.x,dot(m,c)); float a=ang<-.26?0.:ang>.26?2.:1.;
 float claps=step(r,loud*1.15-.05), beat=fract(T*(1.9+.7*rnd(id+.71))+ph), pose=sheet_?step(.5,fract(T*.23+ph)):claps*step(.42,beat);
 float hop=max(0.,loud-.45)*1.6*step(rnd(id+.9),.75); float up=hop*.17*abs(sin(T*(4.2+1.3*r)+ph))+.012*sin(T*1.3+ph), sway=(.018+.05*loud)*sin(T*(1.1+r)+ph);
 float cell=float(v)*6.+pose*3.+a; vec2 at=vec2(mod(cell,8.),floor(cell/8.)); vU=(at+vec2(mix(.006,.994,q.x),mix(.994,.006,q.y)))/vec2(8.,6.);
 vec2 e=normalize(c); vec3 R=vec3(-e.y,0.,e.x)*-1.; float y=y0+q.y*h; vP=vec3(iA.x,iA.y+up,iA.z)+R*((q.x-.5)*h*.8+sway*y)*iA.w+vec3(0.,y*iA.w,0.); vH=y/1.9; vL=iB.rgb*iB.rgb*iB.rgb*.16*(.75+.5*rnd(id+.55))*2.3; gl_Position=uVP*vec4(vP,1.); }`;
const CROWD_FS=HEAD+PIC+`uniform sampler2D tR2; in vec2 vU; in vec3 vP; flat in vec3 vL; in float vH; out vec4 o; void main(){ vec4 t=texture(tR2,vU); float al=clamp((t.a-.42)/max(fwidth(t.a),.08)+.5,0.,1.);
#ifdef TA_
 if(al<.5) discard; al=1.;
#else
 if(al<.04) discard;
#endif
 vec3 a=t.rgb*t.rgb*1.5, c=a*(vL*ALLROWS*mix(.45,1.12,smoothstep(.15,.95,vH))+vec3(.0012,.0014,.0018)); o=vec4(photo(c,vP),
#ifdef TA_
 away(vP)
#else
 al
#endif
 ); }`;
// ---------- the light of each lamp in the dust, and the lamp itself when one looks into it
const BEAM_VS=HEAD+`layout(location=0) in vec4 iA; layout(location=1) in vec4 iB; out vec2 vQ; flat out float vK; flat out int vG; // place, which row | where to, 0 the beam 1 the lamp
void main(){ vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1); vG=int(iB.w); vec3 e=uCam.xyz-iA.xyz; float d=length(e); e/=d; float on=one4(uRw,int(iA.w+.5)); vec3 p; if(vG==0){ vec3 c=iA.xyz+iB.xyz*(q.y*4.6); vec3 s=normalize(cross(iB.xyz,uCam.xyz-c)); float w=mix(.15,.85,q.y); p=c+s*(q.x*2.-1.)*w; vQ=vec2(q.x*2.-1.,q.y); vK=on*.24*(1.-.82*abs(dot(e,iB.xyz))); } else { float c=max(dot(e,iB.xyz),0.), r=.42+.9*c*c; vec3 s=normalize(cross(e,vec3(0.,1.,0.))), u=cross(s,e); vQ=q*2.-1.; p=iA.xyz+e*.05+(s*vQ.x+u*vQ.y)*r; vK=on*(.10+1.25*pow(c,3.)); } gl_Position=uVP*vec4(p,1.); }
`.replace('void main()','float one4(vec4 v, int i){ return dot(v,vec4(equal(ivec4(i),ivec4(0,1,2,3)))); }\nvoid main()');
const BEAM_FS=HEAD+`in vec2 vQ; flat in float vK; flat in int vG; out vec4 o; void main(){ float k; if(vG==0){ float x=1.-vQ.x*vQ.x; k=x*x*pow(max(1.-vQ.y,0.),1.6)/(1.+3.2*vQ.y)*smoothstep(0.,.03,vQ.y); } else { float r=length(vQ); k=pow(max(1.-r,0.),3.); } o=vec4((vG==0?vec3(.88,.96,1.04):vec3(1.,.985,.94))*min(k*vK,1.),1.); }`;
// ---------- what a blow throws into the light: dust out of old cloth, drops
const BITS_VS=HEAD+LIT+`layout(location=0) in vec4 iA; layout(location=1) in vec4 iB; out vec2 vQ; flat out vec4 vB; flat out vec3 vL; // place, size | where to, how much, + 2: a drop
void main(){ vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; vQ=q; bool wet=iB.w>1.5; vec3 e=normalize(uCam.xyz-iA.xyz), s=normalize(cross(vec3(0.,1.,0.),e)), u=cross(e,s), p=iA.xyz; if(wet){ vec3 d=iB.xyz-e*dot(iB.xyz,e); float l=length(d); vec3 a=l>1e-4?d/l:u, b=cross(a,e); p+=a*q.y*(iA.w+min(l*.012,.05))+b*q.x*iA.w; } else p+=(s*q.x+u*q.y)*iA.w; vB=iB; vL=lit(iA.xyz,vec3(0.,-.4,0.)).rgb+dot(rows(iA.xyz,vec3(0.,1.,0.)),uRw)*vec3(1.036,1.,.933)*.6; gl_Position=uVP*vec4(p,1.); }`;
const BITS_FS=HEAD+PIC+`uniform sampler2D tFab; in vec2 vQ; flat in vec4 vB; flat in vec3 vL; out vec4 o; void main(){ float r=dot(vQ,vQ); if(r>1.) discard; bool wet=vB.w>1.5; float k=wet?vB.w-2.:vB.w, a; vec3 c; if(wet){ a=(1.-r)*k; c=vL*1.6+.25; } else { a=pow(max(1.-r,0.),1.6)*k*(.35+.9*texture(tFab,vQ*.16+vB.xy).b); c=vL*vec3(.40,.375,.34); } c*=uTone.x; c=(c*(2.51*c+.055))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.2)); a=min(a,1.); o=vec4(c*a,a); }`;
const unit=v=>{ const l=Math.hypot(...v)||1; return v.map(c=>c/l); }, cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
export function ring(app){
  const {gl,P,UNIT,cam,two:TA}=app, D=new Float32Array(64+12), R={on:false,ready:false,rows:[1,1,1,1],loud:.15,t:0,dust:.0027,led:1.25,cast:[],mid:[0,.95,0],wide:1.6,expo:1.15}; let ub=null,mine=null,dk=null,V={},T={},I={},N={},was=null;
  const FN=s=>TA?finer(ringed(s)):ringed(s), nap=t=>new Promise(r=>setTimeout(r,t));
  // ---------- getting everything here while the car park goes on
  R.load=()=>R.coming??=(async()=>{ const {json,unb,prog,ready}=app.kit; Object.assign(P,{arena:prog(FN(PLACE_VS),FN(PLACE_FS)),crowd:prog(FN(CROWD_VS),FN(CROWD_FS)),beams:prog(FN(BEAM_VS),FN(BEAM_FS)),bodyR:prog(ringed(BODY_VS(0)),FN(BODY_FS(0))),bits:prog(ringed(BITS_VS),ringed(BITS_FS))});
    const J=await json('d/ring.json'), L=unb(J.light), W=unb(J.who);
    // the shape is put together by a helper thread, so that nothing stutters
    const make=()=>{ const q=build(); return pack(q); }; let S=null; if(!app.still&&window.Worker) S=await new Promise(ok=>{ try{ const w=new Worker(URL.createObjectURL(new Blob([`import {build} from ${JSON.stringify(import.meta.resolve?.('./arena.js')||new URL('./arena.js',import.meta.url).href)}; const pack=${pack.toString()}; const q=pack(build()); postMessage(q,[q.v,q.i]);`],{type:'text/javascript'})),{type:'module'}); w.onmessage=e=>{ w.terminate(); ok(e.data); }; w.onerror=()=>{ w.terminate(); ok(null); }; }catch(e){ ok(null); } }); S??=make(); if(S.n!==J.n) throw new Error('ring '+S.n+' '+J.n);
    const vao=f=>{ const v=gl.createVertexArray(); gl.bindVertexArray(v); f(); gl.bindVertexArray(null); return v; }, buf=(t,d)=>{ const b=gl.createBuffer(); gl.bindBuffer(t,b); gl.bufferData(t,d,gl.STATIC_DRAW); return b; }, at=(l,n,t,no,st,o,d)=>{ gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l,n,t,no,st,o); if(d) gl.vertexAttribDivisor(l,d); };
    V.place=vao(()=>{ buf(gl.ARRAY_BUFFER,S.v); at(0,3,gl.FLOAT,false,28,0); at(2,2,gl.FLOAT,false,28,12); at(1,4,gl.BYTE,true,28,20); at(3,4,gl.UNSIGNED_BYTE,true,28,24); buf(gl.ARRAY_BUFFER,L); at(4,4,gl.UNSIGNED_BYTE,true,4,0); buf(gl.ELEMENT_ARRAY_BUFFER,S.i); }); N.place=S.i.byteLength/4;
    const C=crowd(), c=new Float32Array(C.length*8); C.forEach((q,k)=>{ c.set([q[0],q[1],q[2],q[3],W[k*3]/255,W[k*3+1]/255,W[k*3+2]/255,WHO(q[4])],k*8); }); N.crowd=C.length; V.crowd=vao(()=>{ buf(gl.ARRAY_BUFFER,c); at(0,4,gl.FLOAT,false,32,0,1); at(1,4,gl.FLOAT,false,32,16,1); });
    const Q=lamps(), b=[]; for(const k of [0,1]) Q.forEach((l,i)=>b.push(...l.p,Math.floor(i/5),...l.d,k)); N.beams=Q.length*2; V.beams=vao(()=>{ buf(gl.ARRAY_BUFFER,new Float32Array(b)); at(0,4,gl.FLOAT,false,32,0,1); at(1,4,gl.FLOAT,false,32,16,1); });
    N.bits=0; V.bits=vao(()=>{ T.bits=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,T.bits); gl.bufferData(gl.ARRAY_BUFFER,MOST*32,gl.DYNAMIC_DRAW); at(0,4,gl.FLOAT,false,32,0,1); at(1,4,gl.FLOAT,false,32,16,1); });
    if(!app.still) await nap(30);
    for(const [k,u] of [['canvas','tR0'],['cloth','tR1'],['crowd','tR2']]){ const big=TA?1:.5, H=k==='crowd'?1920:2048, m=await createImageBitmap(new Blob([unb(J[k])],{type:'image/webp'}),{premultiplyAlpha:'none',colorSpaceConversion:'none',...(big<1?{resizeWidth:1024,resizeHeight:H/2,resizeQuality:'medium'}:{})}); T[u]=pic(UNIT[u],m); m.close?.(); if(!app.still) await nap(40); }
    R.sign(); { const e=gl.getExtension('KHR_parallel_shader_compile'); for(const k of ['arena','crowd','beams','bodyR','bits']){ for(let n=0;n<200&&e&&!app.still&&!gl.getProgramParameter(P[k],e.COMPLETION_STATUS_KHR);n++) await nap(40); ready(P[k]); if(!app.still) await nap(20); } }
    ub=gl.createBuffer(); gl.bindBuffer(gl.UNIFORM_BUFFER,ub); gl.bufferData(gl.UNIFORM_BUFFER,D,gl.DYNAMIC_DRAW); gl.bindBufferBase(gl.UNIFORM_BUFFER,5,ub); mine=gl.createBuffer(); gl.bindBuffer(gl.UNIFORM_BUFFER,mine); gl.bufferData(gl.UNIFORM_BUFFER,112*4,gl.DYNAMIC_DRAW); R.ready=true; })().catch(e=>{ console.warn('ring',e); R.coming=null; throw e; });
  const pic=(u,m,o={})=>{ const t=gl.createTexture(); gl.activeTexture(gl.TEXTURE0+u); gl.bindTexture(gl.TEXTURE_2D,t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false); gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,m); gl.generateMipmap(gl.TEXTURE_2D); for(const [a,v] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D,a,v); const af=gl.getExtension('EXT_texture_filter_anisotropic'); if(af) gl.texParameteri(gl.TEXTURE_2D,af.TEXTURE_MAX_ANISOTROPY_EXT,4); return t; };
  // the more of one kind there are, the calmer the stands look: half of them wear sheets
  const WHO=n=>[0,1,7,0,2,1,4,7,3,0,6,1,7,2,0,5,4,1,0,7,2,1,3,6][n%24];
  // ---------- what the wall of lamps says
  let sheet=null; R.sign=(a='경비원',b='나',top='한풀이 특별전',foot='1 라운드',won='')=>{ sheet??=Object.assign(document.createElement('canvas'),{width:832,height:280}); const g=sheet.getContext('2d'), f='"B4","Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif'; g.fillStyle='#050404'; g.fillRect(0,0,832,280); g.textBaseline='middle'; const put=(t,x,y,s,c,al,w)=>{ g.font=`700 ${s}px ${f}`; g.textAlign=al; g.fillStyle=c; g.fillText(t,x,y,w); }; put(top,416,44,40,'#ff9b2e','center',780); if(won) put(won,416,146,112,'#4aa3ff','center',760); else { put(a,322,146,96,'#ff3a24','right',300); put('VS',416,150,56,'#e9e4d8','center'); put(b,510,146,96,'#4aa3ff','left',300); } put(foot,416,242,40,'#ffc66a','center',780); if(T.tR3){ gl.activeTexture(gl.TEXTURE0+UNIT.tR3); gl.bindTexture(gl.TEXTURE_2D,T.tR3); gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,sheet); gl.generateMipmap(gl.TEXTURE_2D); } else T.tR3=pic(UNIT.tR3,sheet); };
  // ---------- dust and drops: each has a place, a way to go, an age
  const MOST=120, B32=new Float32Array(MOST*8); let BITS=[]; const rnd=(a,b)=>a+Math.random()*(b-a); R.puff=(p,d,n,wet)=>{ for(let i=0;i<n;i++){ const v=wet?rnd(.8,3.2):rnd(.1,.9), s=wet?.85:.7; BITS.push({p:p.map(c=>c+rnd(-.05,.05)),v:[d[0]*v+rnd(-s,s),d[1]*v+rnd(-.2,s*1.1),d[2]*v+rnd(-s,s)],r:wet?rnd(.0022,.0050):rnd(.05,.11),t:0,l:wet?rnd(.25,.6):rnd(.6,1.5),wet,k:wet?rnd(.35,.9):rnd(.05,.16),q:Math.random()*7}); } if(BITS.length>MOST) BITS=BITS.slice(-MOST); };
  R.crumbs=dt=>{ BITS=BITS.filter(b=>(b.t+=dt)<b.l); for(const b of BITS){ const g=b.wet?-7:-.12, f=b.wet?.6:2.6; for(let c=0;c<3;c++){ b.v[c]*=1-Math.min(.9,f*dt); b.p[c]+=b.v[c]*dt; } b.v[1]+=g*dt; if(!b.wet) b.r+=dt*.16*(1-b.t/b.l); if(b.p[1]<.01) b.p[1]=.01; } };
  R.bits=()=>{ N.bits=BITS.length; if(!N.bits) return 0; BITS.forEach((b,i)=>{ const u=b.t/b.l, a=b.k*(b.wet?1-u:Math.min(1,u*8)*(1-u)*(1-u)); B32.set([...b.p,b.r,...(b.wet?b.v:[b.q,b.q*1.7,0]),b.wet?2+a:a],i*8); }); gl.bindBuffer(gl.ARRAY_BUFFER,T.bits); gl.bufferSubData(gl.ARRAY_BUFFER,0,B32,0,N.bits*8); gl.useProgram(P.bits); gl.bindVertexArray(V.bits); gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,N.bits); return N.bits*2; };
  // ---------- in and out. the shadows get a sheet of their own as long as one is in here
  R.enter=()=>{ R.on=true; const n=TA?2048:1024; if(!dk){ const t=gl.createTexture(),f=gl.createFramebuffer(); gl.activeTexture(gl.TEXTURE0+UNIT.tSh); was=gl.getParameter(gl.TEXTURE_BINDING_2D); gl.bindTexture(gl.TEXTURE_2D,t); gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,n,n); for(const [k,v] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL]]) gl.texParameteri(gl.TEXTURE_2D,k,v); gl.bindFramebuffer(gl.FRAMEBUFFER,f); gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,t,0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); dk={t,f,n}; } else { gl.activeTexture(gl.TEXTURE0+UNIT.tSh); was=gl.getParameter(gl.TEXTURE_BINDING_2D); gl.bindTexture(gl.TEXTURE_2D,dk.t); } };
  R.leave=()=>{ R.on=false; gl.activeTexture(gl.TEXTURE0+UNIT.tSh); gl.bindTexture(gl.TEXTURE_2D,was); if(dk){ gl.deleteFramebuffer(dk.f); gl.deleteTexture(dk.t); dk=null; } };
  // ---------- what each row of lamps sees of those who stand in the ring
  const FL=new Float32Array(112); const from=k=>[[0,3.35],[3.35,0],[0,-3.35],[-3.35,0]][k];
  R.dark=()=>{ const C=R.mid, r=R.wide, n=dk.n/2; gl.bindFramebuffer(gl.FRAMEBUFFER,dk.f); gl.viewport(0,0,dk.n,dk.n); gl.disable(gl.SCISSOR_TEST); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.6,3); gl.bindBufferBase(gl.UNIFORM_BUFFER,0,mine);
    for(let k=0;k<4;k++){ const [x,z]=from(k), e=[x,5.3,z], v=C.map((c,i)=>c-e[i]), d=Math.hypot(...v), f=unit(v), s=unit(cross(f,[0,1,0])), u=cross(s,f), q=1/Math.tan(Math.asin(Math.min(.8,r/d))), a=Math.max(1,d-r-.7), b=d+r+4, row=(w,m)=>[w[0]*m,w[1]*m,w[2]*m,-dot(w,e)*m], X=row(s,q),Y=row(u,q),Z=row(f,1),zc=(b+a)/(b-a),zd=-2*b*a/(b-a); for(let c=0;c<4;c++){ D[k*16+c*4]=X[c]; D[k*16+c*4+1]=Y[c]; D[k*16+c*4+2]=Z[c]*zc+(c===3?zd:0); D[k*16+c*4+3]=Z[c]; }
      FL.set(D.subarray(k*16,k*16+16)); gl.bindBuffer(gl.UNIFORM_BUFFER,mine); gl.bufferSubData(gl.UNIFORM_BUFFER,0,FL,0,16); gl.viewport((k&1)*n,(k>>1)*n,n,n); app.BO.draw([P.bodyD,P.sheetD],()=>true,0,0,R.cast); app.mitts?.draw(P.mittD,app.mitts.list,{rough:1}); }
    gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindVertexArray(null); gl.bindBufferBase(gl.UNIFORM_BUFFER,0,app.kit.ubo); D.set(R.rows,64); D.set([R.t%3600,R.loud,.022/R.wide,1, R.dust,R.led,0,0],68); gl.bindBuffer(gl.UNIFORM_BUFFER,ub); gl.bufferSubData(gl.UNIFORM_BUFFER,0,D); };
  // ---------- the numbers for a picture that are different in here
  R.frame=F=>{ F[20]=R.expo*R.veil; F[23]=0; F[28]=0; F[39]=0; F[60]=0; for(let k=0;k<4;k++){ const [x,z]=from(k), b=R.rows[k]; F.set([x,5.3,z,1],64+k*4); F.set([k&1?0:3.05,0,k&1?3.05:0,0],80+k*4); F.set([4.5*b,4.35*b,4.05*b,1.97],96+k*4); } }; R.veil=1;
  R.gear=()=>app.mitts?.draw(P.mittR)||0; R.went=(V,s)=>app.mitts?.went(V,s); R.done=()=>app.mitts?.done();
  R.place=()=>{ gl.useProgram(P.arena); for(const u of ['tR0','tR1','tR3']){ gl.activeTexture(gl.TEXTURE0+UNIT[u]); gl.bindTexture(gl.TEXTURE_2D,T[u]); } gl.bindVertexArray(V.place); gl.drawElements(gl.TRIANGLES,N.place,gl.UNSIGNED_INT,0); return N.place/3; };
  R.crowd=()=>{ gl.useProgram(P.crowd); gl.activeTexture(gl.TEXTURE0+UNIT.tR2); gl.bindTexture(gl.TEXTURE_2D,T.tR2); gl.bindVertexArray(V.crowd); gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,N.crowd); return N.crowd*2; };
  R.beams=()=>{ gl.useProgram(P.beams); gl.bindVertexArray(V.beams); gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,N.beams); return N.beams*2; };
  return R; }
// place 12, picture 8, normal 4, colour and stuff 4
function pack(q){ const n=q.n, v=new ArrayBuffer(n*28), f=new Float32Array(v), b=new Int8Array(v), u=new Uint8Array(v); for(let i=0;i<n;i++){ const o=i*7, c=i*28; f[o]=q.P[i*3]; f[o+1]=q.P[i*3+1]; f[o+2]=q.P[i*3+2]; f[o+3]=q.U[i*2]; f[o+4]=q.U[i*2+1]; for(let k=0;k<3;k++){ b[c+20+k]=Math.round(Math.max(-1,Math.min(1,q.N[i*3+k]))*127); u[c+24+k]=Math.round(Math.sqrt(Math.max(0,Math.min(1,q.C[i*3+k])))*255); } u[c+27]=q.M[i]; } return {n,v,i:q.I.buffer}; }
