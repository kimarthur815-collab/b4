// works out the light of the maze on the graphics chip while the player walks.
// the wide pictures hold 32 x 32 cells coarsely: there the light goes from surface to surface.
// the fine pictures hold the cells around the player and are worked out once, from the wide ones
import {H,CH,BX,TH,side,zone,half,rule,lampsNear} from './world.js';
export const GRID=`
const float H=4.05, CH=3.45, BX=2.85; uniform highp sampler2DArray tMap; uniform highp sampler2DArray tFlat, tIfl, tFfl, tFif; uniform highp sampler2D tWal, tIwa, tFwa, tFiw;
const vec2 TD=vec2(64.,56.), TI=vec2(16.,14.), TF=vec2(16.,14.), TG=vec2(8.,7.); // points of one wall: fine and wide, straight and bounced light
vec4 edgeAt(int o, ivec2 e){ return texelFetch(tMap,ivec3(e&63,o),0); }
vec4 infoAt(ivec2 c){ return texelFetch(tMap,ivec3(c&63,2),0); }
vec2 uvFlat(vec2 q, float T, float W){ vec2 c=floor(q/H), f=clamp(q/H-c,0.,1.); return (mod(c,W)*T+f*(T-1.)+.5)/(W*T); }
vec2 uvCell(ivec2 c, vec2 f, float T, int W){ return (vec2(c&(W-1))*T+f*(T-1.)+.5)/(float(W)*T); }
vec2 uvWall(int o, int s, ivec2 e, vec2 f, vec2 T, int W){ return (vec2((e&(W-1))*2+ivec2(s,o))*T+f*(T-1.)+.5)/(vec2(ivec2(W*2,W*2+W/8))*T); }
vec2 uvCol(ivec2 n, int face, vec2 f, vec2 T, int W){ int h=W/2, k=(((n.y>>1)&(h-1))*h+((n.x>>1)&(h-1)))*4+face; vec2 t=vec2(T.x*.25,T.y); return (vec2(ivec2(k%(W*8),W*2+k/(W*8)))*t+f*(t-1.)+.5)/(vec2(ivec2(W*2,W*2+W/8))*T); }
vec4 farFlat(vec2 q, float lay){ return textureLod(tFfl,vec3(uvFlat(q,16.,32.),lay),0.)+textureLod(tFif,vec3(uvFlat(q,8.,32.),lay),0.); }
`;
// a ray against the pillar of a cell, and what a ray meets: colour times light
// how far it reaches into the cell: a pillar, or the block that leaves only a lane free. near: when the ray came into this cell. what it meets of it before that belongs to another one
const HIT=`bool pillar(ivec2 c, vec2 hf, vec3 p, vec3 d, float near, float far, out float t, out int face){ ivec2 n=c+(c&1); vec2 m=vec2(n)*H, a=p.xz-m, inv=1./(abs(d.xz)+1e-7)*mix(vec2(-1.),vec2(1.),greaterThanEqual(d.xz,vec2(0.))); vec2 u=(-hf*sign(inv)-a)*inv, v=(hf*sign(inv)-a)*inv; float t0=max(u.x,u.y),t1=min(v.x,v.y); t=t0; face=u.x>u.y?(d.x>0.?1:0):(d.z>0.?3:2); return t0<t1&&t0>near&&t0<far; }
`;
export const COME=`vec3 tint(float z, float y, int kind){ if(kind==0) return z>1.5?vec3(.25,.205,.115):vec3(.165,.18,.165); if(kind==1) return z>1.5?vec3(.60,.60,.55):vec3(.36,.36,.34); if(z>1.5) return vec3(.54,.45,.17); if(kind==3) return y<1.3?vec3(.36,.25,.05):vec3(.5,.5,.47); return y<1.14?vec3(.17,.24,.20):vec3(.52,.52,.49); }
vec4 come(vec3 p, vec3 d){ ivec2 c=ivec2(floor(p.xz/H)), s=ivec2(d.x>0.?1:-1,d.z>0.?1:-1); vec2 inv=1./max(abs(d.xz),vec2(1e-6)), nx=vec2(s.x>0?float(c.x+1)*H-p.x:p.x-float(c.x)*H, s.y>0?float(c.y+1)*H-p.z:p.z-float(c.y)*H)*inv, dt=H*inv; float tc, te=1e-3; int f;
  for(int k=0;k<FAR_;k++){ ivec2 w=c-uWin; if(OUT(w)) return vec4(0.); vec4 q=infoAt(c); float tf=d.y<0.?-p.y/d.y:(q.y-p.y)/max(d.y,1e-6), t=min(nx.x,nx.y); bool col=pillar(c,q.zw,p,d,te,min(t,tf),tc,f);
    if(col){ ivec2 n=c+(c&1); vec3 h=p+d*tc; vec2 l=h.xz-vec2(n)*H; vec2 g=vec2(clamp((f<2?l.y/q.w:l.x/q.z)*.5+.5,0.,1.),h.y/CH); return (textureLod(tFwa,uvCol(n,f,g,TF,32),0.)+textureLod(tFiw,uvCol(n,f,g,TG,32),0.))*vec4(tint(q.x,h.y,q.z>1.?2:3),.4); }
    if(tf<t){ vec3 h=p+d*tf; float lay=d.y<0.?0.:1.; return farFlat(h.xz,lay)*vec4(tint(q.x,h.y,int(lay)),d.y<0.?.18:.36); }
    float y=p.y+d.y*t; bool X=nx.x<nx.y; ivec2 e=X?ivec2(s.x>0?c.x+1:c.x,c.y):ivec2(c.x,s.y>0?c.y+1:c.y); float u=X?p.z+d.z*t-float(c.y)*H:p.x+d.x*t-float(c.x)*H; vec4 m=edgeAt(X?0:1,e); bool beam=(((X?e.x:e.y)&1)==0)&&y>BX&&q.x<1.5;
    if(u<m.x||u>m.y||y>m.z||beam){ int sd=X?(s.x>0?0:1):(s.y>0?0:1); vec2 g=vec2(clamp(u/H,0.,1.),clamp(y/CH,0.,1.)); return (textureLod(tFwa,uvWall(X?0:1,sd,e,g,TF,32),0.)+textureLod(tFiw,uvWall(X?0:1,sd,e,g,TG,32),0.))*vec4(tint(q.x,y,2),.42); }
    te=max(t-1e-3,1e-3); if(X){ c.x+=s.x; nx.x+=dt.x; } else { c.y+=s.y; nx.y+=dt.y; } } return LOST; }`, PILLAR=HIT;
const MANY=16, ROW=37; // cells whose lamps go over at once; numbers for one cell
const VS=`#version 300 es
layout(location=0) in ivec4 aC; layout(location=1) in vec4 aR; uniform vec2 uSize; flat out ivec4 vC; flat out vec4 vR; // cell x z, what (0 floor 1 ceiling 2 3 walls 4-7 pillar), side + 2 * place in the list | where on the picture
void main(){ vC=aC; vR=aR; gl_Position=vec4((aR.xy+vec2(gl_VertexID&1,gl_VertexID>>1)*aR.zw)/uSize*2.-1.,0.,1.); }`;
const TOP=`#version 300 es
precision highp float; precision highp int; precision highp sampler2DArray; precision highp sampler2D;
flat in ivec4 vC; flat in vec4 vR; out vec4 o;
`;
const NIL=TOP+`void main(){ o=vec4(0.); }`;
// the first guess of a fine cell is simply the wide one, enlarged
const COPY=TOP+GRID+`uniform int uK;
void main(){ vec2 f=clamp((gl_FragCoord.xy-vR.xy-.5)/(vR.zw-1.),0.,1.); int m=vC.z, s=vC.w&1; if(m<2){ o=uK==0?textureLod(tFfl,vec3(uvCell(vC.xy,f,16.,32),float(m)),0.):textureLod(tFif,vec3(uvCell(vC.xy,f,8.,32),float(m)),0.); return; } vec2 T=uK==0?TF:TG, u=m<4?uvWall(m-2,s,vC.xy,f,T,32):uvCol(vC.xy,m-4,f,T,32); o=uK==0?textureLod(tFwa,u,0.):textureLod(tFiw,u,0.); }`;
const FS=(gather)=>TOP+GRID+`
uniform ivec2 uWin; ${gather?'uniform int uRays;':`uniform int uSlim; `+`layout(std140) uniform Lamps { vec4 uL[${MANY*ROW}]; };`}
${HIT}${gather?`
#define OUT(w) (w.x<-16||w.x>15||w.y<-16||w.y>15)
#define FAR_ 14
#define LOST vec4(0.)
${COME}`:`
float seen(vec3 p, vec3 q){ vec3 d=q-p; ivec2 c=ivec2(floor(p.xz/H)), s=ivec2(d.x>0.?1:-1,d.z>0.?1:-1); vec2 inv=1./max(abs(d.xz),vec2(1e-6)), nx=vec2(s.x>0?float(c.x+1)*H-p.x:p.x-float(c.x)*H, s.y>0?float(c.y+1)*H-p.z:p.z-float(c.y)*H)*inv, dt=H*inv; float tc, te=1e-3; int f;
  for(int k=0;k<14;k++){ if(pillar(c,uSlim>0?infoAt(c).zw:vec2(.30,.40),p,d,te,1.,tc,f)) return 0.; bool X=nx.x<nx.y; float t=min(nx.x,nx.y); if(t>=1.) return 1.; float y=p.y+d.y*t; ivec2 e=X?ivec2(s.x>0?c.x+1:c.x,c.y):ivec2(c.x,s.y>0?c.y+1:c.y); float u=X?p.z+d.z*t-float(c.y)*H:p.x+d.x*t-float(c.x)*H; vec4 m=edgeAt(X?0:1,e); if(u<m.x||u>m.y||y>m.z) return 0.; if((((X?e.x:e.y)&1)==0)&&y>BX) return 0.; te=max(t-1e-4,1e-3); if(X){ c.x+=s.x; nx.x+=dt.x; } else { c.y+=s.y; nx.y+=dt.y; } ivec2 w=c-uWin; if(w.x<-21||w.x>20||w.y<-21||w.y>20) return 0.; } return 1.; }`}
void main(){ vec2 f=clamp((gl_FragCoord.xy-vR.xy-.5)/(vR.zw-1.),0.,1.); ivec2 cell=vC.xy; int mode=vC.z, sid=vC.w&1; vec3 P,N; vec2 a=vec2(cell)*H; vec4 q=infoAt(cell);
  if(mode<2){ vec2 g=clamp(f*H,.02,H-.02); P=vec3(a.x+g.x,mode==0?.004:q.y-.004,a.y+g.y); N=vec3(0.,mode==0?1.:-1.,0.); if(mode==1&&q.x<1.5){ ivec2 odd=cell&1; vec2 e=vec2(odd.x==0?g.x:H-g.x,odd.y==0?g.y:H-g.y); if(e.x<.26||e.y<.35) P.y=BX-.004; } }
  else if(mode<4){ float u=clamp(f.x*H,.03,H-.03), y=clamp(f.y*CH,.004,CH-.004), sg=sid==0?-1.:1.; bool X=mode==2; int l=X?cell.x:cell.y; float w=((l&1)==0&&y>BX&&q.x<1.5)?.31:${TH.toFixed(2)}+.006; P=X?vec3(a.x+sg*w,y,a.y+u):vec3(a.x+u,y,a.y+sg*w); N=X?vec3(sg,0.,0.):vec3(0.,0.,sg); }
  else { float y=clamp(f.y*CH,.004,CH-.004), t=f.x*2.-1.; int k=mode-4; float sg=(k&1)==0?1.:-1.; /* each half of a face belongs to another cell */ vec2 hf=infoAt(cell-(k<2?ivec2(k,t<0.?1:0):ivec2(t<0.?1:0,k-2))).zw; P=vec3(a.x,y,a.y)+(k<2?vec3(sg*(hf.x+.006),0.,t*(hf.y-.01)):vec3(t*(hf.x-.01),0.,sg*(hf.y+.006))); N=k<2?vec3(sg,0.,0.):vec3(0.,0.,sg); }
  vec4 E=vec4(0.); float ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
${gather?`
  vec3 T=normalize(cross(abs(N.y)<.9?vec3(0.,1.,0.):vec3(1.,0.,0.),N)), B=cross(N,T); float r0=ig*6.2831853, R=float(uRays);
  for(int i=0;i<uRays;i++){ float u=(float(i)+.5)/R, an=float(i)*2.3999632+r0, r=sqrt(u); vec3 d=T*(r*cos(an))+B*(r*sin(an))+N*sqrt(1.-u); E+=come(P+N*.01,d); } o=E/R;`:`
  int b=(vC.w>>1)*${ROW}, n=int(uL[b].x);
  for(int k=0;k<n;k++){ vec4 lp=uL[b+1+k*3], ld=uL[b+2+k*3], lc=uL[b+3+k*3]; vec3 c=lp.xyz; float ty=lp.w; vec3 ax=vec3(ld.x,0.,ld.y); vec3 v0=c-P; float d0=dot(v0,v0); if(d0>300.) continue; int S=ty>1.5?1:d0<14.?14:d0<60.?9:d0<130.?5:3; float hl=length(ax), sum=0.; vec3 an=hl>0.?ax/hl:vec3(1.,0.,0.);
    for(int s=0;s<S;s++){ vec3 z=c+(ty>1.5?vec3(0.):ax*((float(s)+.15+.7*fract(ig+float(s)*.618034))/float(S)*2.-1.)); vec3 v=z-P; float d2=dot(v,v); vec3 l=v*inversesqrt(d2); float cs=dot(N,l), w; if(cs<=0.) continue; if(ty<.5){ float sn=sqrt(max(1.-dot(l,an)*dot(l,an),0.)); w=.0270*1.18*sn/(float(S)*d2); if(P.y>z.y){ vec3 pr=v-an*dot(v,an); w*=smoothstep(.7,2.0,length(pr.xz)/max(P.y-z.y,.01)); } } else if(ty<1.5) w=.72*max(l.y,0.)/(float(S)*d2); else w=1./(d2+.12); if(w*cs*lc.g<6e-6) continue; sum+=w*cs*seen(P+N*.012,z); }
    if(ld.w>.5) E.a+=sum*dot(lc.rgb,vec3(.3,.6,.1)); else E.rgb+=sum*lc.rgb; } o=E;`}
}`;
export function baker(gl,prog,bind){ // bind(name) gives the texture unit
  const P=[prog(VS,FS(false)),prog(VS,FS(true)),prog(VS,COPY),prog(VS,NIL)], U=P.map(()=>({})), F=gl.RGBA16F;
  const tex=(u,arr,w,h,f,flt=gl.LINEAR)=>{ const t=gl.createTexture(),g=arr?gl.TEXTURE_2D_ARRAY:gl.TEXTURE_2D; gl.activeTexture(gl.TEXTURE0+u); gl.bindTexture(g,t); arr?gl.texStorage3D(g,1,f,w,h,arr):gl.texStorage2D(g,1,f,w,h); for(const k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER]) gl.texParameteri(g,k,flt); gl.texParameteri(g,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE); gl.texParameteri(g,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE); return t; };
  const map=tex(bind.tMap,3,64,64,gl.RGBA32F,gl.NEAREST), PLAN=new Float32Array(64*64*4*3), planOf=new Int32Array(64*64*2).fill(1e9);
  const pair=(a,b,W,T)=>[tex(bind[a],2,W*T,W*T,F),tex(bind[b],0,W*2*T,(W*2+W/8)*T*7/8,F),W,T];
  const FINE=pair('tFlat','tWal',16,64), FINEB=pair('tIfl','tIwa',16,16), WIDE=pair('tFfl','tFwa',32,16), WIDEB=[pair('tFif','tFiw',32,8),pair('tFif','tFiw',32,8)];
  const fb=gl.createFramebuffer(), IA=new ArrayBuffer(32*640), Ii=new Int32Array(IA), If=new Float32Array(IA), ib=gl.createBuffer(), va=gl.createVertexArray(), lb=gl.createBuffer(), LA=new Float32Array(MANY*ROW*4);
  gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER,ib); gl.bufferData(gl.ARRAY_BUFFER,IA.byteLength,gl.DYNAMIC_DRAW); for(const l of [0,1]) gl.enableVertexAttribArray(l); gl.vertexAttribIPointer(0,4,gl.INT,32,0); gl.vertexAttribPointer(1,4,gl.FLOAT,false,32,16); for(const l of [0,1]) gl.vertexAttribDivisor(l,1); gl.bindVertexArray(null);
  gl.bindBuffer(gl.UNIFORM_BUFFER,lb); gl.bufferData(gl.UNIFORM_BUFFER,LA.byteLength,gl.DYNAMIC_DRAW); gl.bindBufferBase(gl.UNIFORM_BUFFER,2,lb);
  const show=k=>{ gl.activeTexture(gl.TEXTURE0+bind.tFif); gl.bindTexture(gl.TEXTURE_2D_ARRAY,WIDEB[k][0]); gl.activeTexture(gl.TEXTURE0+bind.tFiw); gl.bindTexture(gl.TEXTURE_2D,WIDEB[k][1]); };
  let win=[0,0], n=0, lx=1e9,ly=1e9,hx=0,hy=0; const add=(i,j,what,s,b,x,y,w,h)=>{ const o=n++*8; Ii[o]=i; Ii[o+1]=j; Ii[o+2]=what; Ii[o+3]=s|b<<1; If[o+4]=x; If[o+5]=y; If[o+6]=w; If[o+7]=h; lx=Math.min(lx,x); ly=Math.min(ly,y); hx=Math.max(hx,x+w); hy=Math.max(hy,y+h); };
  const u=(k,s)=>s in U[k]?U[k][s]:(U[k][s]=gl.getUniformLocation(P[k],s));
  // paints pieces of cells: program, the two pictures, the cells, which piece (-1 all, 0 floor, 1 ceiling, 2 3 walls, 4 pillar)
  function paint(k,[flat,wal,W,T],L,part=-1){ const TY=T*7/8, m=W-1, h=W/2, go=(w,hh)=>{ if(n){ gl.viewport(0,0,w,hh); gl.scissor(lx,ly,hx-lx,hy-ly); gl.uniform2f(u(k,'uSize'),w,hh); gl.bufferSubData(gl.ARRAY_BUFFER,0,Ii,0,n*8); gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,n); } n=0; lx=ly=1e9; hx=hy=0; };
    gl.useProgram(P[k]); if(k<2) gl.uniform2i(u(k,'uWin'),win[0],win[1]); if(!k) gl.uniform1i(u(k,'uSlim'),rule().slim?1:0); gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER,ib); gl.bindFramebuffer(gl.FRAMEBUFFER,fb); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.enable(gl.SCISSOR_TEST);
    for(const l of [0,1]) if(part<0||part===l){ gl.framebufferTextureLayer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,flat,0,l); for(let b=0;b<L.length;b++){ const [i,j]=L[b]; add(i,j,l,0,b,(i&m)*T,(j&m)*T,T,T); } go(W*T,W*T); }
    if(part<0||part>1){ gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,wal,0); for(let b=0;b<L.length;b++){ const [i,j]=L[b]; for(const o of [0,1]) if(part<0||part===2+o) for(const s of [0,1]) add(i,j,2+o,s,b,((i&m)*2+s)*T,((j&m)*2+o)*TY,T,TY); if(!(i&1)&&!(j&1)&&(part<0||part===4)){ const q=(((j>>1)&(h-1))*h+((i>>1)&(h-1)))*4; for(let f=0;f<4;f++) add(i,j,4+f,0,b,((q+f)%(W*8))*T/4,(W*2+Math.floor((q+f)/(W*8)))*TY,T/4,TY); } } go(W*2*T,(W*2+W/8)*TY); } gl.bindVertexArray(null); }
  function lampsOf(L){ L.forEach(([i,j],b)=>{ const Q=lampsNear(i,j,3.6), o=b*ROW*4; LA[o]=Q.length; Q.forEach((l,k)=>{ const p=o+4+k*12, h=l.type===2?0:.59, s=l.type===0?62:1, off=l.k==='hydrant'||l.k==='bell'?.07:0; LA.set([l.x+Math.sin(l.yaw||0)*off,l.y,l.z+Math.cos(l.yaw||0)*off,l.type,l.ax?0:h,l.ax?h:0,0,l.lit===2?1:0,l.c[0]*s,l.c[1]*s,l.c[2]*s,0],p); }); }); gl.bindBuffer(gl.UNIFORM_BUFFER,lb); gl.bufferSubData(gl.UNIFORM_BUFFER,0,LA,0,L.length*ROW*4); }
  // ---------- what is still to do. wide: 0 lamps, 1 and 2 light thrown back once and twice. fine: 0 lamps, 1 light from all around, which adds a third time
  const WCOST=[.075,.055,.09], RAYS=[0,32,56], FCOST=[[.17,.17,.30,.30,.15],[.09,.09,.16,.16,.08]], R=7.3;
  const st=new Uint8Array(1024), who=new Int32Array(2048).fill(1e9), fine=new Int32Array(512).fill(1e9), slot=(i,j)=>(j&31)*32+(i&31), mine=(i,j)=>{ const s=slot(i,j); return who[s*2]===i&&who[s*2+1]===j; }, fmine=(i,j)=>{ const s=((j&15)*16+(i&15))*2; return fine[s]===i&&fine[s+1]===j; };
  let QW=[], QF=[], cw=0, cf=0; const dist=(q,o=0)=>Math.hypot(q[o]-win[0],q[o+1]-win[1]);
  function plan(i,j,force){ let ch=false; for(let b=j-21;b<=j+20;b++) for(let a=i-21;a<=i+20;a++){ const k=(b&63)*64+(a&63); if(!force&&planOf[k*2]===a&&planOf[k*2+1]===b) continue; planOf[k*2]=a; planOf[k*2+1]=b; ch=true; for(const o of [0,1]){ const e=side(o,a,b),p=(o*4096+k)*4; PLAN[p]=e[0]; PLAN[p+1]=e[1]; PLAN[p+2]=e[2]; } const z=zone(a,b),p=(8192+k)*4; PLAN[p]=z; PLAN[p+1]=z===2?2.70:CH; const h=half(a,b); PLAN[p+2]=h[0]; PLAN[p+3]=h[1]; } if(ch){ gl.activeTexture(gl.TEXTURE0+bind.tMap); gl.bindTexture(gl.TEXTURE_2D_ARRAY,map); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,0,64,64,3,gl.RGBA,gl.FLOAT,PLAN); } }
  const inWide=(a,b)=>a>=win[0]-16&&a<win[0]+16&&b>=win[1]-16&&b<win[1]+16, around=(L,r,ok)=>{ const N=new Map(); for(const [i,j] of L) for(let b=j-r;b<=j+r;b++) for(let a=i-r;a<=i+r;a++) if(ok(a,b)) N.set(a*65536+b,[a,b]); return [...N.values()].sort((p,q)=>dist(p)-dist(q)); };
  const finish=()=>{ show(1); gl.disable(gl.SCISSOR_TEST); gl.bindFramebuffer(gl.FRAMEBUFFER,null); };
  function centre(i,j){ win=[i,j]; plan(i,j); const fresh=[]; for(let b=j-16;b<j+16;b++) for(let a=i-16;a<i+16;a++) if(!mine(a,b)){ const s=slot(a,b); who[s*2]=a; who[s*2+1]=b; st[s]=0; fresh.push([a,b]); }
    if(fresh.length){ fresh.sort((p,q)=>dist(p)-dist(q)); for(let k=0;k<fresh.length;k+=64) for(const A of [WIDE,...WIDEB]) paint(3,A,fresh.slice(k,k+64)); for(const q of fresh) QW.push([0,...q]); const N=around(fresh,1,mine); for(const t of [1,2]) for(const q of N) QW.push([t,...q]); }
    const close=[]; for(let b=j-8;b<j+8;b++) for(let a=i-8;a<i+8;a++) if(!fmine(a,b)&&Math.hypot(a-i,b-j)<=R){ const s=((b&15)*16+(a&15))*2; fine[s]=a; fine[s+1]=b; close.push([a,b]); }
    if(close.length){ close.sort((p,q)=>dist(p)-dist(q)); if(st[slot(i,j)]){ gl.useProgram(P[2]); for(let k=0;k<close.length;k+=48){ const L=close.slice(k,k+48); gl.useProgram(P[2]); gl.uniform1i(u(2,'uK'),0); paint(2,FINE,L); gl.useProgram(P[2]); gl.uniform1i(u(2,'uK'),1); paint(2,FINEB,L); } } for(const q of close) QF.push([0,...q,0],[1,...q,0]); }
    QF=QF.filter(q=>fmine(q[1],q[2])).sort((p,q)=>dist(p,1)-dist(q,1)||p[0]-q[0]); QW=QW.filter(q=>mine(q[1],q[2])); if(fresh.length||close.length) finish(); }
  function wide(n){ const t=QW[0][0], m=Math.max(1,Math.min(t?48:MANY,Math.floor(n/WCOST[t]))), L=[]; while(QW.length&&QW[0][0]===t&&L.length<m){ const q=QW.shift(); if(mine(q[1],q[2])) L.push([q[1],q[2]]); } if(!L.length) return .001;
    if(t===0){ lampsOf(L); paint(0,WIDE,L); } else { show(t&1); gl.useProgram(P[1]); gl.uniform1i(u(1,'uRays'),RAYS[t]); paint(1,WIDEB[t&1?0:1],L); show(1); }
    if(t!==1) for(const q of L){ const s=slot(...q); st[s]=Math.max(st[s],t?2:1); } return L.length*WCOST[t]; }
  // the bounced light of a fine cell has to wait until the wide cells around it are done
  const settled=(i,j)=>{ for(let b=j-3;b<=j+3;b++) for(let a=i-3;a<=i+3;a++) if(mine(a,b)&&st[slot(a,b)]<2) return false; return true; };
  function detail(n){ let k=0; while(k<QF.length&&QF[k][0]===1&&!QF[k][3]&&!settled(QF[k][1],QF[k][2])) k++; if(k>=QF.length) return 0; const q=QF[k],[t,i,j]=q; let c=0; if(t===0) lampsOf([[i,j]]); else { show(1); gl.useProgram(P[1]); gl.uniform1i(u(1,'uRays'),80); }
    const A=t?FINEB:FINE, last=(i&1)||(j&1)?4:5; if(q[3]===0&&n>=(t?.6:1)){ paint(t,A,[[i,j]]); q[3]=last; c=t?.5:1; } else while(q[3]<last&&(c===0||c<n)){ paint(t,A,[[i,j]],q[3]); c+=FCOST[t][q[3]++]; } if(q[3]>=last) QF.splice(k,1); return c; }
  // does about n units of work (one unit: the lamps of one fine cell). wide and fine take turns
  function work(n){ let c=0; for(let g=0;g<600&&c<n&&(QW.length||QF.length);g++){ let d=0; if(QF.length&&(!QW.length||cf<=cw)){ d=detail(n-c); cf+=d; } if(!d&&QW.length){ d=wide(n-c); cw+=d; } if(!d) break; c+=d; } const m=Math.min(cw,cf); cw-=m; cf-=m; if(!QW.length) cw=0; if(!QF.length) cf=0; finish(); return QW.length+QF.length; }
  show(1); return {centre,work,left:()=>QW.length+QF.length,progs:P,win:()=>win,wide:WIDE,forget(){ who.fill(1e9); fine.fill(1e9); planOf.fill(1e9); st.fill(0); QW=[]; QF=[]; cw=cf=0; },
    // walls have moved: everything that could have been lit through them is worked out again
    change(L,r=4){ plan(win[0],win[1],true); const N=around(L,r,mine), M=N.filter(q=>fmine(...q)); for(const q of N) st[slot(...q)]=1; QW=[0,1,2].flatMap(t=>N.map(q=>[t,...q])).concat(QW); const k=new Set(M.map(q=>q[0]*65536+q[1])); QF=QF.filter(q=>!k.has(q[1]*65536+q[2])).concat(M.flatMap(q=>[[0,...q,0],[1,...q,0]])); },
    redo(i,j,r){ this.change(around([[i,j]],Math.max(0,r-4),mine)); }}; }
