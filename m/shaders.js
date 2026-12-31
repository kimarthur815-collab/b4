// surfaces, things and the camera. the light itself is worked out in bake.js and only looked up here
import {GRID,COME,PILLAR} from './bake.js';
export const HEAD = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray;
layout(std140) uniform Frame { mat4 uVP; vec4 uCam; vec4 uTone; vec4 uPix; vec4 uSea; vec4 uFx; vec4 uTor; vec4 uTdir; mat4 uSm; vec4 uSh; vec4 uGp[4]; vec4 uGa[4]; vec4 uGc[4]; }; // camera+time | exposure, flicker, grain seed, air | 1/w 1/h | water on the floor | switches, grain, dark corners, halo | torch | its direction | torch shadow | nearest lamps: place, axis, colour
layout(std140) uniform Car { vec4 uCar; vec4 uCd[64]; vec4 uGl[16]; vec4 uCc; vec4 uNg; vec4 uNs; vec4 uCb; vec4 uPa[8]; vec4 uPb[8]; }; // on the floor nearby: where, how big, what (0 water, 1 oil) | what shape, how long ago a drop fell into it // place x z, height, how bright the hazard lights are now | free distance in 256 directions | the green lamps nearby: place and power, where the walls around it are | the colour of the first one | in the games the tubes go out: around which place, how far, is there an elevator that stays lit | where its doors are and which way they look | the cabin that has a glass in it: the same, and by how much this is longer than one, so wide its doors stand open
layout(std140) uniform Beam { vec4 uBm; vec4 uBd; vec4 uBr[16]; }; // somebody else's torch: place and power | direction | free distance across the cone
#define OFF(b) ((int(uFx.x)&b)!=0)
// what is below nothing has no power: some phones make a hole in the picture of it
float sqr(float x){ return x*x; }
${GRID}
// near the player the fine light, further away the coarse one
float farther(vec2 q){ return clamp((distance(q,uCam.xz)-18.5)/6.,0.,1.); }
float night(vec2 q){ if(uNg.z<=0.) return 1.; float k=smoothstep(uNg.z-4.4,uNg.z+1.,distance(q,uNg.xy)); if(uNg.w>0.){ vec2 v=q-uNs.xy, l=vec2(v.x*uNs.z-v.y*uNs.w,v.x*uNs.w+v.y*uNs.z); k=max(k,l.y<-.02?step(abs(l.x),.92)*step(-1.9,l.y):1.-smoothstep(.34,1.,length(l/vec2(2.02,3.1)))); } return mix(.010,1.,k); }
vec4 lightFlat(vec2 q, float lay){ float k=farther(q); vec4 a=vec4(0.); if(k<1.) a=(textureLod(tFlat,vec3(uvFlat(q,64.,16.),lay),0.)+textureLod(tIfl,vec3(uvFlat(q,16.,16.),lay),0.))*(1.-k); if(k>0.) a+=farFlat(q,lay)*k; return a*night(q); }
vec4 lightWall(vec4 a, vec4 b, vec2 q){ float k=farther(q); vec4 c=vec4(0.); if(k<1.) c=(textureLod(tWal,a.xy,0.)+textureLod(tIwa,a.zw,0.))*(1.-k); if(k>0.) c+=(textureLod(tFwa,b.xy,0.)+textureLod(tFiw,b.zw,0.))*k; return c*night(q); }
// number of a wall piece and the place on it -> where that is on the fine and on the wide pictures
void spots(vec4 l, out vec4 a, out vec4 b){ const vec2 A=vec2(2048.,1904.), B=vec2(512.,476.), C=vec2(1024.,952.);
  if(l.y<63.5){ vec2 t=mod(l.xy,32.); a=vec4((t*TD+l.zw*(TD-1.)+.5)/A,(t*TI+l.zw*(TI-1.)+.5)/B); b=vec4((l.xy*TF+l.zw*(TF-1.)+.5)/C,(l.xy*TG+l.zw*(TG-1.)+.5)/B); }
  else { int k=int(l.x+.5), n=(((k>>6)&7)*8+((k>>2)&7))*4+(k&3); const vec2 q=vec2(.25,1.); vec2 t=vec2(float(n&127),float(32+(n>>7))), w=vec2(float(k&255),float(64+(k>>8))); a=vec4((t*TD*q+l.zw*(TD*q-1.)+.5)/A,(t*TI*q+l.zw*(TI*q-1.)+.5)/B); b=vec4((w*TF*q+l.zw*(TF*q-1.)+.5)/C,(w*TG*q+l.zw*(TG*q-1.)+.5)/B); } }
// what a cheap torch throws: a hot spot a little beside the middle, a field with the rings of its mirror in it, a rim, and far out the faint light that never met the mirror. w: from the torch outwards
// the lamps of a car, when it is not a torch (uTdir.w): two hot spots side by side under a sharp edge that rises to the right, and a wide low field
vec3 beams(vec3 w, float c){ if(c<.12) return vec3(0.); vec3 r=normalize(vec3(-uTdir.z,0.,uTdir.x)), u=cross(r,uTdir.xyz); vec2 v=vec2(dot(w,r),dot(w,u))/c; float x=abs(v.x), y=v.y-max(v.x,0.)*.12, cut=smoothstep(.030,-.012,y); float k=cut*(1.15*exp(-sqr((x-.085)*7.5)-sqr((y+.030)*17.))+.40*exp(-sqr(v.x*2.1)-sqr((y+.080)*8.5))+.12*exp(-sqr(v.x*1.15)-sqr((y+.30)*3.4)))+.62*exp(-sqr(v.x*5.2)-sqr((y-.03)*10.5))+.018*exp(-sqr(v.x*1.1)-sqr(v.y*1.6)); return vec3(1.,.93,.78)*k; }
vec3 pool(vec3 w){ float c=dot(w,uTdir.xyz); if(uTdir.w>.5) return beams(w,c); if(c<.70) return vec3(0.); vec3 r=normalize(vec3(-uTdir.z,0.,uTdir.x)), u=cross(r,uTdir.xyz); vec2 v=vec2(dot(w,r),dot(w,u))/c, h=(v-vec2(.012,-.009))*vec2(1.,1.2); float q=length(v), k=.78*exp(-dot(h,h)*88.); k+=.47*smoothstep(.392,.300,q)*(1.+.040*sin(q*88.+1.5*sin(v.x*9.+v.y*7.)))*(1.+.15*sin(v.x*17.+2.1*sin(v.y*11.+.7))*sin(v.y*14.-1.3*sin(v.x*13.))); k+=.085*smoothstep(.026,.0,abs(q-.338));
  vec3 t=mix(vec3(1.,.985,.93),vec3(1.,.915,.77),smoothstep(.24,.36,q)); return t*k+vec3(.88,.95,1.)*(.050*smoothstep(1.,.90,q)); }
// dust in the air sends a little of it back before it gets anywhere: what lies on the way to p, seen from right behind the torch
vec3 dusty(vec3 p){ if(uTor.w<.01) return vec3(0.); vec3 w=p-uCam.xyz; float L=length(w), c=dot(w,uTdir.xyz)/L; if(c<.90) return vec3(0.); float q2=(1.-c*c)/(c*c); return vec3(1.,.97,.90)*(uTor.w*(uTdir.w>.5?.00011:.00036)*(.75*exp(-q2*46.)+.25*smoothstep(.19,.03,q2))*atan(L*.437)); }
#ifdef RING_
// in the ring: four rows of lamps, one above each side
layout(std140) uniform Ring { mat4 uSk[4]; vec4 uRw; vec4 uRg; vec4 uRh; }; // what each row sees | how bright each is just now | time, how loud it is in the stands, how soft a shadow is, are there any | light that hangs in the air, 0, 0, 0
#define ALLROWS dot(uRw,vec4(.25))
// everything turned so that this row hangs at z 3.35
vec3 side(int k, vec3 v){ return k==0?v:k==1?vec3(-v.z,v.y,v.x):k==2?vec3(-v.x,v.y,-v.z):vec3(v.z,v.y,-v.x); }
float lamp3(vec3 p, vec3 n, float x, vec3 to){ vec3 l=vec3(x,5.3,3.35)-p; float d=inversesqrt(dot(l,l)); l*=d; float c=max(dot(l,to),0.); c*=c; c*=c; c*=c; return max(dot(n,l),0.)*c*d*d; }
float row(vec3 p, vec3 n){ return 6.2*(lamp3(p,n,0.,vec3(0.,.8692,.4945))+lamp3(p,n,2.3,vec3(.2381,.8442,.4802))+lamp3(p,n,-2.3,vec3(-.2381,.8442,.4802))); }
vec4 rows(vec3 p, vec3 n){ return vec4(row(p,n),row(side(1,p),side(1,n)),row(side(2,p),side(2,n)),row(side(3,p),side(3,n))); }
#endif
`;
// switches: 1 plain light, 2 no scans, 4 smooth surfaces, 8 clean, 16 dry floor, 32 dull metal, 64 no film curve, 128 lens pass follows, 256 several pictures are put together
export const PIC = `
uniform sampler2DArray tCol, tNor, tGr; uniform highp sampler2DShadow tSh; const vec3 COOL=vec3(1.,1.04,.95);
float gOpen=0.; // 1: nothing throws a shadow here. who holds you must not darken his own face with his arms
float blocked(vec3 p, vec3 n){ if(uSh.x<.5||gOpen>.5) return 1.; vec4 q=uSm*vec4(p+n*.015,1.); if(q.w<.15) return 1.; vec3 s=q.xyz/q.w*.5+.5; s.z-=.00012+.0009/q.w; float r=uSh.y; vec2 e=abs(s.xy-.5); if(max(e.x,e.y)>.497) return 1.; float c=0.; c+=texture(tSh,vec3(s.xy+vec2(-.9,-.4)*r,s.z)); c+=texture(tSh,vec3(s.xy+vec2(.4,-.9)*r,s.z)); c+=texture(tSh,vec3(s.xy+vec2(.9,.4)*r,s.z)); c+=texture(tSh,vec3(s.xy+vec2(-.4,.9)*r,s.z)); return c*.25; }
#ifdef RING_
// is somebody between this place and that row?
float veil(int k, vec3 p, vec3 n){ vec4 q=uSk[k]*vec4(p+n*.014,1.); vec3 s=q.xyz/q.w*.5+.5; if(max(abs(s.x-.5),abs(s.y-.5))>.49||s.z>.999) return 1.; s.z-=.0011; vec2 o=vec2(float(k&1),float(k>>1))*.5; float r=uRg.z*mix(1.,2.1,smoothstep(.30,.0,p.y)), c=0.;
#ifdef TA_
 float g=6.2831853*fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))+uTone.z*5.+float(k)*.27); vec2 m=vec2(cos(g),sin(g))*r;
#else
 vec2 m=vec2(.92,.39)*r;
#endif
 #define TAP(a,b) texture(tSh,vec3(o+clamp(s.xy+vec2(m.x*(a)-m.y*(b),m.y*(a)+m.x*(b)),.003,.997)*.5,s.z))
 c+=TAP(1.,0.); c+=TAP(-.15,.72); c+=TAP(-.95,-.25); c+=TAP(.10,-.45); return c*.25; }
vec4 veils(vec3 p, vec3 n){ if(uRg.w<.5||p.y<-.3) return vec4(1.); return vec4(veil(0,p,n),veil(1,p,n),veil(2,p,n),veil(3,p,n)); }
vec3 rig(vec3 p, vec3 n, vec3 g){ return vec3(1.036,1.,.933)*dot(rows(p,n),uRw*veils(p,g)); }
#endif
vec3 whole(vec4 l){ return l.rgb+l.a*uTone.y*COOL+vec3(.0011,.0012,.0011); }
vec3 plain(vec3 n){ return vec3(.50,.51,.49)*(.62+.38*dot(n,vec3(.31,.86,.40)))/uTone.x; }
vec3 torch(vec3 p, vec3 n){
#ifdef RING_
 return vec3(0.);
#else
 if(uTor.w<.01) return vec3(0.); vec3 l=uTor.xyz-p; float d2=dot(l,l), d=sqrt(d2); if(uTdir.w>.5&&d>67.) return vec3(0.); l/=d; float lit=max(dot(n,l),0.); if(lit<.0005) return vec3(0.); vec3 k=pool(-l); if(k.r<.0005) return k; return k*(uTor.w*(lit*.88+.12)/(uTdir.w>.5?(d2*.075+24.)/smoothstep(68.,36.,d):d2*.42+2.2))*blocked(p,l); 
#endif
}
// one of four numbers, chosen while drawing. written v[i], windows (direct3d) cannot build the program and draws nothing at all
float one4(vec4 v, int i){ return dot(v,vec4(equal(ivec4(i),ivec4(0,1,2,3)))); }
float room(int k){ k&=255; return one4(uCd[k>>2],k&3); }
// the torch of the one on patrol; walls and pillars stop it. below: the light of the guide lamp that is brightest just now
vec3 beam(vec3 p, vec3 n){ vec3 l=uBm.xyz-p; float d2=dot(l,l), d=sqrt(d2); if(d>26.) return vec3(0.); vec3 m=l/d; float c=dot(-m,uBd.xyz), k=smoothstep(.85,.97,c)*.42+smoothstep(.95,.995,c)*.85+smoothstep(.66,.90,c)*.035; if(k<.002) return vec3(0.); float q=length(l.xz); vec2 f=normalize(uBd.xz), v=-l.xz/max(q,1e-3); float t=clamp(atan(f.x*v.y-f.y*v.x,dot(f,v))/1.4*64.+31.5,0.,62.99); int i=int(t), e=i+1; float s=mix(smoothstep(-.45,.05,one4(uBr[i>>2],i&3)-q),smoothstep(-.45,.05,one4(uBr[e>>2],e&3)-q),fract(t)); return vec3(1.,.93,.80)*(uBm.w*k*s*(max(dot(n,m),0.)*.95+.05)/(d2+.5)); }
// lamps that show the way: each lights its own piece of the room, as far as the walls. its housing keeps the light from the ceiling right above it
vec3 green(vec3 p, vec3 n){ float s=0.; for(int k=0;k<8;k++){ vec4 a=uGl[k*2], b=uGl[k*2+1]; if(a.w<=0.) break; vec3 l=a.xyz-p; float r=dot(l,l); if(r>40.||p.x<b.x||p.z<b.y||p.x>b.z||p.z>b.w) continue; float i=inversesqrt(r); s+=a.w*(max(dot(n,l)*i,0.)*.92+.05)/(r+.75)*smoothstep(40.,9.,r)*(1.-.93*smoothstep(.62,.86,-l.y*i)); } return vec3(.075,1.,.30)*s; }
vec3 hazard(vec3 p, vec3 n, float self){
#ifdef RING_
 return vec3(0.);
#else
 vec3 o=green(p,n); if(uBm.w>.01) o+=beam(p,n); if(uCar.w<.002) return o; vec3 l=vec3(uCar.x,uCar.z,uCar.y)-p; float d2=dot(l.xz,l.xz), d=sqrt(d2); if(d>27.) return o; float k=(atan(-l.x,l.z)/6.2831853+.5)*256.-.5, f=fract(k); int i=int(floor(k)); float s=mix(smoothstep(-.45,.05,room(i)-d),smoothstep(-.45,.05,room(i+1)-d),f); float r2=d2+l.y*l.y, c=max(dot(n,l)*inversesqrt(r2),0.); return o+uCc.rgb*uCar.w*self*(s*(c*.86+.14)/(r2+1.6)+.05/(d2+9.))*(1.-smoothstep(16.,27.,d)); 
#endif
}
vec3 hazard(vec3 p, vec3 n){ return hazard(p,n,1.); }
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031+uTone.z); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }

#ifdef TA_
float away(vec3 p){ float D=1./gl_FragCoord.w; return clamp(D/(D+1.)+(fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))+uTone.z*5.)-.5)/255.,.01,.996); } // a little unrest: many pictures together know it better than one
#else
float away(vec3 p){ float d=distance(p,uCam.xyz); return OFF(128)?d/(d+3.):1.; }
#endif

vec3 dusk(vec3 c, float d){ return mix(vec3(.0034,.0038,.0036)*exp(-d*.03),c,exp(-d*uTone.w))*(1.-smoothstep(45.,60.,d)*.985); }
// when he has shown himself all colour is gone: what is near stands out hard, what is far drowns in black
vec3 ash(vec3 c, float d){ if(uSea.z<.004) return c; float y=dot(c,vec3(.33,.57,.10))*(.70*exp(-max(d-1.8,0.)*.115)+.03); y=clamp(1.2*(y-.012),0.,1.); y=mix(y,y*y*(3.-2.*y),.55); vec3 w=vec3(1.,.993,.968)*y; /* only what is red stays red, while he deals */ if(uSea.w>.004) w=mix(w,vec3(2.5,.20,.15)*y,uSea.w*smoothstep(.46,.72,(c.r-max(c.g,c.b))/max(c.r,.02))); return mix(c,w,uSea.z); }
#ifdef RING_
// dust and breath hang in the light above the ring: what lies on the way to p. brighter close to the lamps
vec3 air(vec3 c, vec3 p){ vec3 e=uCam.xyz, v=p-e; float L=max(length(v),1e-3); v/=L; v+=vec3(equal(v,vec3(0.)))*1e-5; vec3 a=(vec3(-4.3,-.05,-4.3)-e)/v, b=(vec3(4.3,5.5,4.3)-e)/v, lo=min(a,b), hi=max(a,b); float t0=max(max(lo.x,lo.z),max(lo.y,0.)), t1=min(min(hi.x,hi.z),min(hi.y,L)), s=max(t1-t0,0.), h=clamp(e.y+v.y*(t0+t1)*.5,0.,5.5); return c*exp(-L*.010)+vec3(.90,.97,1.04)*(uRh.x*ALLROWS*s*(.45+.085*h*h))+vec3(.0011,.0016,.0025)*(1.-exp(-L*.045)); }
#endif
vec3 photo(vec3 c, vec3 p){ // thin dusty air, then a night photo: soft shoulder, lifted grain
  float d=distance(p.xz,uCam.xz);
#ifdef RING_
 c=air(c,p);
#else
 c=dusk(c,d)+dusty(p);
#endif
 c*=uTone.x;
  if(OFF(64)) c=pow(clamp(c*1.2,0.,1.),vec3(1./2.2)); else { c=(c*(2.51*c+.055))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.2)); c=mix(c,c*c*(3.-2.*c),.18); }
 
  c=ash(c,d);
  if(OFF(128)) return OFF(256)?c+(hash(gl_FragCoord.xy)-.5)/255.:c;
  vec2 v=gl_FragCoord.xy*uPix.xy-.5; c*=1.-dot(v,v)*.42*uFx.z; float L=dot(c,vec3(.3,.6,.1)), g=hash(gl_FragCoord.xy)+hash(gl_FragCoord.xy+71.)-1.; return c+g*mix(.050,.018,smoothstep(0.,.5,L))*uFx.y; }
`;
// what a shiny surface sees: slab above, floor below, and the nearest tubes as real highlights
export const LOOK = `
${PILLAR}
#define uWin ivec2(0)
#define OUT(w) false
#define FAR_ 9
#define LOST farFlat(p.xz+d.xz*min(nx.x,nx.y),0.)*vec4(.12,.12,.115,.12)
${COME}
// a mirror image must not look through a wall
vec2 stay(vec3 p, vec2 q){ ivec2 c=ivec2(floor(p.xz/H)); vec2 a=vec2(c)*H; bool hi=q.x>a.x+H; if(hi||q.x<a.x){ vec4 e=edgeAt(0,c+ivec2(hi?1:0,0)); float u=p.z-a.y; if(u<e.x||u>e.y||p.y>e.z) q.x=hi?a.x+H-.14:a.x+.14; } hi=q.y>a.y+H; if(hi||q.y<a.y){ vec4 e=edgeAt(1,c+ivec2(0,hi?1:0)); float u=p.x-a.x; if(u<e.x||u>e.y||p.y>e.z) q.y=hi?a.y+H-.14:a.y+.14; } return q; }
// skin right under a lamp shines, but it is no mirror: gSkin 1
float gSkin=0.;
// below 0: the old way. otherwise how much the way a surface is turned changes within one point of the picture: a thin pipe far away shows a faint gleam then, not a row of white dots
float gRough=-1.;
// how: 0 only floor and ceiling, 1 the room as in a mirror, 2 the room as in brushed steel
vec3 env(vec3 p, vec3 r, float gloss, float open_, int how){
#ifdef RING_
 // the canvas below, the stands around, darkness above
 vec3 c=vec3(.008,.009,.011)+vec3(.014,.015,.018)*smoothstep(.45,.0,abs(r.y-.08)); if(r.y<-.005&&p.y>0.){ vec2 q=p.xz+r.xz*(max(p.y,.02)/-r.y); float k=smoothstep(3.95,3.45,max(abs(q.x),abs(q.y))); c=mix(c,vec3(.61,.59,.565)*ALLROWS*(1.-.035*dot(q,q)*k),k*smoothstep(-.005,-.10,r.y)); }
#else
 // what is not smooth shows no picture of the room: only how light it is above and below, and that without any edge. the picture itself comes in with the polish, and goes again further away
 float far_=distance(p,uCam.xyz), w=gRough<0.?(how>0&&far_<13.?1.:-1.):(how>1?1.:smoothstep(.55,.80,gloss)*(how>0?1.:.0))*smoothstep(13.,9.5,far_); vec3 c=vec3(0.), soft=vec3(0.); if(w>=0.&&w<1.) soft=mix(whole(lightFlat(p.xz,0.))*.19,whole(lightFlat(p.xz,1.))*.36,smoothstep(-.7,.7,r.y));
 if(w>0.){ vec4 k; if(how<2) k=come(p+r*.01,r); else { float j=fract(sin(floor(p.y*430.)*12.9898)*43758.5453); k=vec4(0.); 
#ifdef TA_
 float t=fract(j+uTone.z*7.+dot(floor(gl_FragCoord.xy),vec2(.7548777,.5698403))); k=come(p+r*.01,normalize(r+vec3(0.,(t-.5)*(.16+.36*abs(t-.5)),0.)));
#else
 for(int i=0;i<3;i++){ float t=(float(i)+.5+(j-.5)*.62)/3.; k+=come(p+r*.01,normalize(r+vec3(0.,(t-.5)*(.16+.36*abs(t-.5)),0.)))/3.; }
#endif
 } c=whole(k*night(p.xz)); } if(w>=0.) c=mix(soft,c,w); else { float up=smoothstep(-.10,.10,r.y), t=min((r.y>0.?2.9-p.y:p.y)/max(abs(r.y),.12),4.); vec2 q=stay(p,p.xz+r.xz*t); c=mix(whole(lightFlat(q,0.))*.19,whole(lightFlat(q,1.))*.36,up); }
#endif
  float n=mix(20.,3000.,pow(gloss,4.)); for(int k=0;k<4;k++){ if(uGp[k].w<.01) continue; vec3 a=uGa[k].xyz, L0=uGp[k].xyz-a-p, Ld=2.*a; float rl=dot(r,Ld), t2=clamp((dot(r,L0)*rl-dot(L0,Ld))/max(dot(Ld,Ld)-rl*rl,1e-4),0.,1.); vec3 v=L0+Ld*t2; float d2=dot(v,v), ca=max(dot(v,r)*inversesqrt(d2),0.); float s=uGc[k].w/d2*(n+2.)*.159, top=min(14.,1.8+1.6*d2); if(gSkin>.5&&s>top) s=top*pow(ca,n*1.2/max(log(s/top),1.2)); else if(gRough<0.) s=min(s*pow(ca,n),14.); else { /* a bar of light as wide as a hand: in a mirror it is as bright as it is, the rougher the surface the wider and the fainter it gets, and it never ends in an edge */ float u=1./n+gRough, h=1./(d2*u), cs=dot(v,r)*inversesqrt(d2), y=sqrt(max(1.-cs*cs,0.)); y=max((cs<0.?2.-y:y)-max(.06*inversesqrt(d2+.0036)-sqrt(u),0.),0.); if(y*y>u*13.) continue; /* its own housing, a hand away from it, has light enough of its own */ s=uGc[k].w*7.1*sqrt((1.-exp(-.0023*h))*(1.-exp(-.22*h)))*exp(-.5*y*y/u)*smoothstep(.01,.12,d2); } c+=uGc[k].rgb*(uGa[k].w>.5?uTone.y:1.)*(open_*uGp[k].w*s); } return c; }
`;
const SOIL = `float soil(vec3 g){ g*=g*2.; return 1./max(max(g.r,max(g.g,g.b)),.06); }
`;
// years of use: pillars lose their paint along the edges, dirt gathers where a wall meets the floor
const WORN=` if(!flat_&&!OFF(8)&&distance(P,uCam.xyz)<26.){
  if(k==1&&!OFF(2)){ vec2 nd=floor(P.xz/(2.*H)+.5)*2.*H, q=P.xz-nd; bool fx=abs(vN.x)>.5; float e=fx?.40-abs(q.y):.30-abs(q.x); if(e<.075){ float n1=texture(tCol,vec3(uv*1.35+.17,4.)).g, n2=texture(tCol,vec3(uv*.23+.6,4.)).g, n5=texture(tCol,vec3(y*.13+nd.x*.37,nd.y*.21+.5*float(fx),4.)).g, low=smoothstep(1.75,.25,y)*.75+.25, bite=-.0075+max((n5-.60)*.50,0.)*low+max((n2-.62)*.16,0.)*low+max((n1-.62)*.085,-.004), ch=smoothstep(.0015,-.0015,e-bite), rim=smoothstep(.006,0.,abs(e-bite))*(1.-ch)*step(.007,bite);
    d=mix(d,vec3(.40,.385,.355)*(n1*n1*2.6)*(.55+.45*smoothstep(0.,.008,bite-e)),ch); d*=1.-.25*rim; float ro=smoothstep(.014,0.,e)*.5; // the edge is a little round: the light of the next side comes in
    if(ro>0.){ int f2=fx?(q.y>0.?2:3):(q.x>0.?0:1); vec2 g2=vec2(fx?(q.x>0.?1.:0.):(q.y>0.?1.:0.),clamp(y/CH,0.,1.)); ivec2 nn=ivec2(floor(P.xz/(2.*H)+.5))*2; El=mix(El,(textureLod(tWal,uvCol(nn,f2,g2,TD,16),0.)+textureLod(tIwa,uvCol(nn,f2,g2,TI,16),0.))*night(P.xz),ro); } } }
  if(y<.22&&(k==0||k==1||k==7)){ float n3=texture(tCol,vec3(uv*vec2(.8,.35),4.)).g; d*=mix(vec3(1.),vec3(.52,.49,.44),.75*smoothstep(.085,0.,y-(n3-.6)*.25)); }
  if(y<1.6&&k!=1&&k!=2){ float n4=texture(tCol,vec3(uv.yx*.5,4.)).g; d*=1.-.10*smoothstep(.55,.70,n4)*smoothstep(1.6,.2,y); } }
`;
// walls first lay down their depth, so nothing hidden is ever coloured in: both programs must land on exactly the same depth
export const SOLID_VS = (m)=>HEAD+`invariant gl_Position;
layout(location=0) in vec3 aP; layout(location=1) in vec4 aL; layout(location=2) in vec4 aN; layout(location=3) in uvec4 aM; layout(location=4) in float aO; out vec3 vP; out vec4 vL, vF; flat out vec3 vN; flat out ivec4 vM; flat out float vO;
void main(){ vP=aP; spots(aL,vL,vF); vN=aN.xyz; vM=ivec4(aM); vO=aO; gl_Position=uVP*vec4(aP,1.); }`;
// dim: how light the walls are, and how light they are in the torch
export const SOLID_FS = (m,dim=[1,1])=>HEAD+PIC+SOIL+`
uniform sampler2D tGc; in vec3 vP; in vec4 vL, vF; flat in vec3 vN; flat in ivec4 vM; flat in float vO; out vec4 o; // material, stain picture, mirrored stain, lit like: 0 wall 1 ceiling
const vec3 WHITE=vec3(.80,.80,.76), GREEN=vec3(.235,.330,.285), LINE=vec3(.72,.72,.66), BARE=vec3(.62,.60,.56), RAW=vec3(.55,.55,.52);
void main(){ vec3 P=vP; bool flat_=abs(vN.y)>.5; float s=abs(vN.x)>.5?P.z:P.x, y=P.y, w=max(fwidth(y)*.8,.0008), lay, tile=2.025; vec3 t; int k=vM.x; vec2 uv=flat_?P.xz:vec2(s,y);
 #define EDGE(h) smoothstep(h-w,h+w,y)
 if(k==0){ t=mix(mix(mix(RAW,GREEN,EDGE(.12)),LINE,EDGE(1.12)),WHITE,EDGE(1.17)); lay=y<.12?4.:3.; } else if(k==1){ t=mix(mix(mix(mix(vec3(.50,.50,.47),vec3(.50,.36,.055),EDGE(.10)),LINE,EDGE(1.30)),vec3(.76,.76,.71),EDGE(1.36)),BARE,EDGE(2.36)); lay=y<.10?4.:y<2.36?3.:2.; }
 else if(k==2){ t=BARE; lay=2.; tile=1.8; } else if(k==3){ t=vec3(.62,.61,.58); lay=1.; tile=2.7; } else if(k==4){ t=mix(vec3(.30,.235,.10),vec3(.64,.535,.195),EDGE(.085)); lay=y<.085?3.:7.; tile=1.35; } else if(k==5){ t=vec3(.64,.635,.57); lay=9.; tile=1.35; } else if(k==6){ t=WHITE*.92; lay=3.; } else { t=vec3(.60,.59,.55); lay=4.; }
 if(k==2){ t=BARE; lay=2.; tile=1.8; } // said once more on its own: in the chain above some windows drivers lose the blue of it
 uv=vec2(uv.x,-uv.y)/tile; vec3 d=texture(tCol,vec3(uv,lay)).rgb; d*=d*2.6; if(OFF(2)) d=vec3(1.); d*=t; vec3 g=flat_||k==2?texture(tGc,(flat_?P.xz:vec2(s,P.y+(abs(vN.x)>.5?P.x:P.z)))/24.3).rgb:texture(tGr,vec3(vM.z==1?1.-(s-vO)/H:(s-vO)/H,1.-y/CH,float(vM.y))).rgb; if(k==5) g=mix(vec3(.7071),g,.55); if(OFF(8)) g=vec3(.7071); d*=g*g*2.;
 vec4 El=vM.w==1?lightFlat(P.xz,1.):lightWall(vL,vF,P.xz);
${m?'':`${WORN}`} vec3 E=whole(El); if(OFF(1)) E=plain(vN); E+=hazard(P,vN); vec3 c=d*E${dim[0]===1?'':`*${dim[0].toFixed(3)}`};${dim[1]===1?'':` d*=${dim[1].toFixed(3)};`}
${m?`c+=d*torch(P,vN); o=vec4(dusk(c,distance(P.xz,uCam.xz)),distance(P,uCam.xyz));`:`vec4 n=texture(tNor,vec3(uv,lay)); if(OFF(4)) n=vec4(.5); float up=flat_?(n.x-.5)*.9:(n.y-.5)*1.5; c*=max(1.+up,.2); if(uTor.w>.01){ vec3 T=flat_?vec3(1.,0.,0.):abs(vN.x)>.5?vec3(0.,0.,1.):vec3(1.,0.,0.), B=flat_?vec3(0.,0.,1.):vec3(0.,1.,0.); c+=d*torch(P,normalize(T*(n.x*2.-1.)+B*(n.y*2.-1.)+vN)); } o=vec4(photo(c,P),away(P));`} }`;
export const FLOOR_VS = HEAD+`layout(location=0) in vec2 aP; out vec3 vP; void main(){ vP=vec3(aP.x,0.,aP.y); gl_Position=uVP*vec4(vP,1.); }`;
export const FLOOR_FS = (carpet)=>HEAD+PIC+SOIL+`
uniform sampler2D tMask, tRefl, tDirt, tGc; in vec3 vP; out vec4 o;
void main(){ vec2 p=vP.xz, l=p/48.6; vec4 m=texture(tMask,l); vec3 g=texture(tDirt,l).rgb; if(OFF(8)){ m.g=0.; g=vec3(.7071); } g*=g*2.; vec3 E=whole(lightFlat(p,0.)); if(OFF(1)) E=plain(vec3(0.,1.,0.)); E+=hazard(vP,vec3(0.,1.,0.));
${carpet?`  vec3 cc=texture(tCol,vec3(p/2.025,8.)).rgb; vec4 cn=texture(tNor,vec3(p/2.025,8.)); cc*=cc*2.6; if(OFF(2)) cc=vec3(1.); if(OFF(4)) cn=vec4(.5,.5,.54,1.);
  float st=smoothstep(.30,1.,m.a)*.42+smoothstep(.42,.85,m.g)*.22; if(uSea.x>0.) st+=uSea.x*.35*smoothstep(.40,.60,texture(tGc,p/31.).g); if(OFF(8)) st=0.; vec3 k=cc*vec3(.42,.345,.195)*(1.-st*.62)*mix(1.,g.g,.6); vec3 n=normalize(vec3((cn.x-.5)*1.6,1.,-(cn.y-.5)*1.6)); vec3 c=k*(E*(.86+.14*n.y*n.y)+torch(vP,n)); o=vec4(photo(c,vP),away(vP)); }`:`  vec2 ua=p/3.0375, ub=mat2(.8,.6,-.6,.8)*p/1.9+.31; vec3 a=texture(tCol,vec3(ua,0.)).rgb, b=texture(tCol,vec3(ub,6.)).rgb; vec4 na=texture(tNor,vec3(ua,0.)), nb=texture(tNor,vec3(ub,6.)); a*=a*2.6; b*=b*2.6; if(OFF(2)) a=b=vec3(1.); if(OFF(4)) na=nb=vec4(.5,.5,.54,1.); vec3 V=uCam.xyz-vP; float D=length(V); V/=D;
  float lb=dot(b,vec3(.3,.6,.1)), la=dot(a,vec3(.3,.6,.1)), w=smoothstep(.40,.60,m.g+(lb-1.)*.32-(la-1.)*.20), lane=step(1.,infoAt(ivec2(floor(p/H))).z); /* nobody parks in a narrow passage: bare concrete, and no lines */ w=mix(w,max(w,.86),lane);
  vec3 coat=a*mix(vec3(.150,.178,.160),vec3(.205,.212,.205),m.b), bare=b*mix(vec3(.225,.218,.200),vec3(.200,.196,.182),m.b); vec3 c=mix(coat,bare,w);
  float e=(m.r-.5)*.08, f=max(fwidth(e)*.7,.0012), ln=smoothstep(-f,f,e)*(1.-.94*smoothstep(.44,.66,m.g+(lb-1.)*.42-(la-1.)*.15))*(1.-lane); c=mix(c,a*vec3(.60,.60,.55),ln); c*=g; if(D<16.&&!OFF(8)){ vec2 cp=p/.62, ci=floor(cp), cf=cp-ci; vec3 h=fract(sin(vec3(dot(ci,vec2(127.1,311.7)),dot(ci,vec2(269.5,183.3)),dot(ci,vec2(419.2,371.9))))*43758.5453); float dn=length((cf-.2-.6*h.xy)*.62+(lb-1.)*.004), rd=.004+.013*h.z*h.z*h.z; c*=1.-.62*smoothstep(rd+.003,rd-.001,dn)*step(.45,fract(h.x*7.3)); }
  float pud=0., oil=0.; vec2 rip=vec2(0.); if(uPa[0].z>0.&&D<20.) for(int i=0;i<8;i++){ vec4 q=uPa[i]; if(q.z<=0.) break; vec2 v=p-q.xy; float d=length(v); if(d>q.z*2.1) continue; vec4 e=uPb[i]; float a=atan(v.y,v.x), R=q.z*(1.+.19*sin(a*2.+e.x*6.3)+.11*sin(a*3.+e.x*17.)+.05*sin(a*7.+e.x*29.)), k=d/R+(textureLod(tGc,p*.23+q.xy*.1,0.).g-.5)*.9+(lb-1.)*.10; if(q.w<.5){ float m_=smoothstep(1.03,.90,k); pud=max(pud,m_); c*=1.-.46*smoothstep(1.80,.95,k); /* the ring that runs outwards */ float w_=d-.02-e.y*.40; rip+=v/max(d,.01)*m_*exp(-e.y*2.4)*smoothstep(.085,0.,abs(w_))*sin(w_*92.); } else { float m_=smoothstep(1.40,.45,k), t_=smoothstep(.80,.40,k+.25*sin(e.x*40.)); oil=max(oil,m_*(.45+.55*t_)); c*=mix(vec3(1.),vec3(.34,.31,.27),m_*(.55+.45*t_)); } } float sea=0.; if(uSea.x>0.&&!OFF(16)){ float ht=texture(tGc,p/31.).g*.72+texture(tGc,p.yx/9.7+.3).g*.28+(lb-1.)*.012; sea=smoothstep(.700,.688,ht)*uSea.x; c*=1.-.42*smoothstep(.724,.690,ht)*uSea.x; } vec3 alb=c; c*=E; float wet=max(max(smoothstep(.86,.97,m.a),sea),pud), gl=max(m.a*mix(1.,.62,w)*(1.-.25*ln),oil*.78); vec2 n=mix((na.xy-.5)*vec2(1.,-1.),((nb.xy-.5)*vec2(1.,-1.)),w); gl=clamp(gl-(1.-wet)*(mix(na.z,nb.z,w)-.54)*.55,0.05,1.); n*=(1.-wet)*mix(1.,.35,smoothstep(2.,12.,D)); n+=rip*.9;
  if(uTor.w>.01) c+=alb*torch(vP,normalize(vec3(n.x*1.2,1.,n.y*1.2)));
  if(!OFF(16)){ float F=.04+.96*pow(1.-clamp(V.y,0.,1.),5.); F*=mix(gl*gl*.9+.10*gl,1.,wet); vec2 rt=normalize(vec2(V.z,-V.x)), fw=-normalize(V.xz); vec2 s=gl_FragCoord.xy*uPix.xy; float wave=OFF(4)?0.:(texture(tNor,vec3(p*.21,3.)).x-.5)*.05*(1.-wet*.7); vec2 off=(vec2(dot(n,rt),dot(n,fw))*.10+vec2(wave,wave*1.6))*min(1.,3./D)*vec2(1.,uPix.x/uPix.y*1.);
  vec2 z=clamp(s+off,uPix.xy,1.-uPix.xy); float t=max(textureLod(tRefl,z,3.).a-D,.05), rough=mix(.19,.030,gl); rough=mix(rough,.004,wet); float px=rough*t/(t+D)*uPix.z*.5, lod=log2(1.+px*.55); float st=px*1.5*uPix.y*2.; 
#ifdef TA_
 float ja=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))+uTone.z*5.); vec3 r=(textureLod(tRefl,z+vec2(0.,st*2.1*ja*ja),lod+.25).rgb+textureLod(tRefl,z-vec2(0.,st*2.1*(1.-ja)*(1.-ja)),lod+.25).rgb)*.5;
#else
 vec3 r=textureLod(tRefl,z,lod).rgb*.34; r+=(textureLod(tRefl,z+vec2(0.,st),lod).rgb+textureLod(tRefl,z-vec2(0.,st),lod).rgb)*.22; r+=(textureLod(tRefl,z+vec2(0.,st*2.2),lod+.5).rgb+textureLod(tRefl,z-vec2(0.,st*2.2),lod+.5).rgb)*.11;
#endif

  c=c*(1.-F)*(1.-.35*wet)+r*F; } o=vec4(photo(c,vP),away(vP)); }`}`;
const PLACE = `layout(location=0) in vec3 aP; layout(location=1) in vec2 aU; layout(location=2) in vec4 aN; layout(location=3) in vec4 aC; layout(location=4) in uvec4 aK; layout(location=5) in vec4 iA; layout(location=6) in vec4 iB; layout(location=7) in vec4 iC;
vec3 turn(vec3 v){ float c=cos(iA.w), s=sin(iA.w); return vec3(c*v.x+s*v.z,v.y,c*v.z-s*v.x); }
// what moves by itself: 9 turns round the middle of the thing, 13 round an upright axis, 10 hangs and sways, 11 falls, 12 spreads where that has fallen. the instance says when it began and how fast, or from how high. gives what it is made of
float live(inout vec3 p, inout vec3 n, float kind){ float T=uCam.w, ph=iC.x; if(kind<9.5||kind>12.5){ bool y_=kind>12.5; float a=y_?T*7.:T*iC.y+ph*6.28+iC.y*.12*sin(T*.53+ph*9.), c=cos(a), s=sin(a); if(y_){ p.xz=aU+mat2(c,s,-s,c)*(p.xz-aU); n.xz=mat2(c,s,-s,c)*n.xz; } else { p.xy=mat2(c,s,-s,c)*p.xy; n.xy=mat2(c,s,-s,c)*n.xy; } return 5.; }
 if(kind<10.5){ float h=aU.x*aU.x; p.x+=iC.y*h*(sin(T*1.13+ph*6.28)+.35*sin(T*2.31+ph*17.)); p.z+=iC.y*.7*h*(sin(T*.87+ph*11.)+.3*sin(T*1.9+ph*5.)); return 5.; }
 float P=1.9+2.4*ph, t=fract(T/P+ph)*P, f=sqrt(2.*iC.y/9.81); if(kind<11.5){ float y=iC.y-4.905*t*t; if(y<0.) p=vec3(0.,-1.,0.); else { p.y=p.y*(1.+t*2.2)+y; } return 3.; }
 float q=(t-f)/.62; if(q<0.||q>1.) p=vec3(0.,-1.,0.); else { float r=.012+.150*sqrt(q); p=vec3(p.x*(r+aU.x*.0075*(1.-q)),.0046,p.z*(r+aU.x*.0075*(1.-q))); } return 0.; }
`;
export const LIT = `float shut(vec4 e, float u, float y){ return (u<e.x||u>e.y||y>e.z)?1.:0.; }
vec2 reach(vec3 p, vec2 d){ ivec2 c=ivec2(floor(p.xz/H)); vec2 a=vec2(c)*H, q=p.xz+d; if(q.x<a.x&&shut(edgeAt(0,c),p.z-a.y,p.y)>.5) q.x=a.x+.14; if(q.x>a.x+H&&shut(edgeAt(0,c+ivec2(1,0)),p.z-a.y,p.y)>.5) q.x=a.x+H-.14; if(q.y<a.y&&shut(edgeAt(1,c),p.x-a.x,p.y)>.5) q.y=a.y+.14; if(q.y>a.y+H&&shut(edgeAt(1,c+ivec2(0,1)),p.x-a.x,p.y)>.5) q.y=a.y+H-.14; return q; }
// light that reaches a thing standing in the room, from the pictures of the floor's and the ceiling's light
vec4 lit(vec3 p, vec3 n){
#ifdef RING_
 // the bright canvas throws the light back up
 float h=max(p.y,0.), F=8.714/(8.714+h*h)*max(1.-.051*dot(p.xz,p.xz),.2); vec3 D=normalize(vec3(-p.x*.07,-max(h,.25),-p.z*.07)); return vec4(vec3(1.03,1.,.964)*.647*F*pow(clamp((1.+dot(n,D))*.5,0.,1.),.9+.662*h)*ALLROWS+vec3(.011,.012,.015),0.);
#else
 float hi=smoothstep(2.15,2.5,p.y); vec4 dn=lightFlat(p.xz,0.), sd=lightFlat(reach(p,n.xz*1.25),0.), ce=lightFlat(p.xz,1.), cs=lightFlat(reach(p,n.xz*.5),1.); float u=max(n.y,0.), d=max(-n.y,0.), s=1.-abs(n.y);
 vec4 low=u*dn*(1.+.30*min(p.y,1.6))+s*(sd*.50+dn*.10+ce*.12)+d*(dn*.19), top=u*ce*.42+s*(cs*.62+dn*.12)+d*(dn*.22+ce*.10); return mix(low,top,hi); 
#endif
}
`;
export const THING_VS = (m)=>HEAD+PLACE+`out vec3 vP, vC; ${m?'':'centroid '}out vec3 vN; out vec2 vU; out vec4 vE; flat out vec4 vK; out float vA;${m?'':' out vec3 vI; flat out vec4 vJ;'}
${LIT}void main(){ float kind=float(aK.z), em=aC.a*255.; vec3 q_=aP, n_=aN.xyz; bool brushed=kind>13.5&&kind<14.5; if(kind>14.5){ /* turned by hand: how far says the instance. 254: painted, not metal */ live(q_,n_,9.); kind=aK.w==254u?0.:3.; } else if(brushed) kind=3.; else if(kind>8.5) kind=live(q_,n_,kind); vec3 p=turn(q_*iC.z)+iA.xyz; vP=p; vN=turn(n_); vC=aC.rgb*aC.rgb; vU=aU+iC.xy; vK=vec4(float(aK.x)/255.,float(aK.y)/255.,kind,float(aK.w)); if(kind>4.5&&kind<5.5&&iB.a>=0.){ vC=iB.rgb; vK.y=iB.a; } if(iB.a<-1.5) vC*=-iB.rgb; if(kind>1.5&&kind<2.5&&iB.a>0.) vK.y=iB.a; if(kind>7.5){ vK.z=0.; vK.w=300.; } else if(kind>6.5){ vK.z=1.; vK.w=300.; float n=floor(iC.w+.5); vU=(vec2(mod(n,4.),floor(n/4.))+clamp((aU*2048.-vec2(0.,1096.))/vec2(412.,96.),.006,.994))/vec2(4.,16.); } if(em>.5) vK.z=4.+(em>1.5&&em<254.?.5:0.); vA=aN.w;${m?'':` /* the window of a car: where it is in the car, and from where one looks at it */ vI=aP; vJ=vec4(0.,0.,0.,brushed?9.:0.); if(kind>1.5&&kind<2.5&&aK.w>239u&&aK.w<244u){ vK.w=float(aK.w)+.01+.97*fract(sin(dot(floor(iA.xz*4.),vec2(12.9898,78.233)))*43758.5453); vJ=vec4(iA.xyz,iA.w); }`}
 vE=lit(p,normalize(vN))*vA; gl_Position=uVP*vec4(p,1.); }`;
// what the glass in the cabin throws back as long as nobody looks into it: the walls of the cabin, its lamp, the doors. a is 0 where the doors stand open
// b: how soft the edges in it are
const CABIN = `vec4 cabin(vec3 p, vec3 R, vec3 E, float b){ float l=length(uCb.zw); if(l<.5) return vec4(0.); vec2 k=uCb.zw/l, v=p.xz-uCb.xy; vec3 q=vec3(v.x*k.x-v.y*k.y,p.y,v.x*k.y+v.y*k.x), d=vec3(R.x*k.x-R.z*k.y,R.y,R.x*k.y+R.z*k.x); if(abs(q.x)>.8||q.z>0.||q.z<-1.8) return vec4(0.); d+=vec3(equal(d,vec3(0.)))*1e-5; vec3 t=(vec3(d.x>0.?.78:-.78,d.y>0.?2.30:.012,d.z>0.?-.10:-1.6)-q)/d; float m=min(t.x,min(t.y,t.z)); vec3 h=q+d*m; float a=abs(h.x);
 if(m==t.y) return vec4(d.y<0.?.075*E:mix(vec3(.46,.45,.41)*E,vec3(3.4,3.5,3.3)*uTone.y*(b>.05?.36:1.),smoothstep(.54+b,.54-b,a)*smoothstep(-.72-b,-.72+b,h.z)*smoothstep(-.26+b,-.26-b,h.z)),1.); vec3 c=vec3(.66,.655,.615)*E*(.72+.28*min(1.,h.y/.45)); if(m==t.x) return vec4(c*.92,1.); float e=l-1.; if(a<e&&h.y<2.1) return vec4(0.);
 if(b>.05) return vec4(c,1.); c*=1.-.85*smoothstep(.010,.004,abs(a-e))*step(h.y,2.1); c*=1.-.75*smoothstep(.014,.006,abs(a-.452))*step(h.y,2.12); c*=1.-.6*smoothstep(.014,.006,abs(h.y-2.12))*step(a,.46); return vec4(c,1.); }
`;
// what is seen through the windows of a car: seats, a bench, the wheel, a card with a number to call. nothing of it is there: every point of the glass works out what lies behind it. lengths as the car is built, its nose at +x, whoever drives sits at -z
const WITHIN = `const float SPOT5=1640./2048.;
bool part(vec3 o, vec3 d, vec3 c, vec3 h, float r, vec2 w, inout float t, inout vec3 n){ vec3 q=o-c, e=d; q.xy=vec2(w.x*q.x+w.y*q.y,w.x*q.y-w.y*q.x); e.xy=vec2(w.x*e.x+w.y*e.y,w.x*e.y-w.y*e.x); e+=vec3(equal(e,vec3(0.)))*1e-5; vec3 m=1./e, a=-q*m-abs(m)*h, b=-q*m+abs(m)*h; float k=max(max(a.x,a.y),a.z), f=min(min(b.x,b.y),b.z); if(k>f||k<0.||k>t) return false; vec3 s=(q+e*k)/h; vec2 z=max(abs(s.yz)*h.yz-(h.yz-r),0.); if(k==a.x?dot(z,z)>r*r:min(z.x,z.y)>r*.5) return false; vec3 g=s*s; g=g*g*s/h; g/=max(length(g),1e-5); n=vec3(w.x*g.x-w.y*g.y,w.y*g.x+w.x*g.y,g.z); t=k; return true; }
// the torch in there. whether it gets in at all is known from the glass
vec3 beam(vec3 p, vec3 n, float open_){ if(uTor.w<.01||open_<.01) return vec3(0.); vec3 l=uTor.xyz-p; float d2=dot(l,l); l*=inversesqrt(d2); float i=max(dot(n,l),0.); return pool(-l)*(uTor.w*(i*.88+.05)/(d2*.42+2.2))*open_; }
vec3 inside(vec3 p, vec3 P, vec3 N, float w_, vec3 E, vec4 J){ float id=floor(w_-240.), sd=fract(w_), co=cos(J.w), si=sin(J.w); vec3 D=normalize(P-uCam.xyz), d=vec3(co*D.x-si*D.z,D.y,si*D.x+co*D.z);
 // where the seats are and how high, half as wide as it is, its floor | the edge of the dashboard, its top, the foot of the windscreen, the roof | the bench, its top, where the windows begin, the wheel
 vec4 A=id<.5?vec4(-.36,1.10,.62,.28):id<1.5?vec4(-.34,1.00,.64,.26):id<2.5?vec4(-.40,1.06,.62,.28):vec4(.72,1.58,.84,.75), B=id<.5?vec4(.66,1.005,1.16,1.43):id<1.5?vec4(.46,.90,.90,1.29):id<2.5?vec4(.48,.95,.92,1.39):vec4(1.36,1.455,1.92,1.95), C=id<.5?vec4(-1.22,1.07,1.02,.46):id<1.5?vec4(-1.12,.94,.88,.28):id<2.5?vec4(-1.18,1.02,.93,.29):vec4(.42,1.95,1.46,1.14);
 bool van=id>2.5, side=abs(dot(N,vec3(si,0.,co)))>.6; if(p.x>B.z+.10||p.x<C.x-.62||p.y<C.z-.12) return vec3(0.); /* lamps are of glass too */ float T=side?.46:.66;
 vec3 lo=vec3(van?C.x:C.x-.46,A.w,-A.z), hi=vec3(B.z+.05,B.w,A.z), m=1./(d+vec3(equal(d,vec3(0.)))*1e-5), f3=max((lo-p)*m,(hi-p)*m); float t=min(min(f3.x,f3.y),f3.z); if(t<=0.) return vec3(0.);
 vec3 q=p+d*t, n, al; bool go=false; if(t==f3.y){ n=vec3(0.,-sign(d.y),0.); al=d.y>0.?vec3(.19,.18,.16):vec3(.016); } else if(t==f3.z){ n=vec3(0.,0.,-sign(d.z)); float y=q.y-C.z; go=y>.02&&q.y<B.w-.09&&q.x<B.z-.33-y*1.25&&q.x>C.x+.02+y*.5&&abs(q.x-A.x+.03)>.045; al=y<-.02&&y>-.10?vec3(.060,.057,.052):vec3(.030,.029,.028); } else { n=vec3(-sign(d.x),0.,0.); go=!van&&q.y>(d.x>0.?B.y:C.y)+.05&&q.y<B.w-.06&&abs(q.z)<A.z-.05; al=vec3(.026); }
 float sb=A.w+.31, hb=(A.y-sb)*.5, z0=A.z*.56; vec2 L=vec2(.976,.218), O=vec2(1.,0.); vec3 seat=sd<.42?vec3(.026,.026,.029):sd<.74?vec3(.085,.082,.078):vec3(.21,.160,.105); bool hit=false;
 for(int k=0;k<2;k++){ float z=k==0?-z0:z0; vec3 c=vec3(A.x,sb+hb,z); if(part(p,d,c,vec3(.078,hb+.02,.228),.095,L,t,n)){ hit=true; } if(part(p,d,c+vec3(-L.y,L.x,0.)*(hb+.115)+vec3(.012,0.,0.),vec3(.046,.082,.125),.055,L,t,n)) hit=true; if(part(p,d,vec3(A.x+.30,sb-.075,z),vec3(.27,.085,.235),.06,vec2(.995,.10),t,n)) hit=true; }
 if(!van){ if(part(p,d,vec3(C.x,(C.y+sb)*.5,0.),vec3(.085,(C.y-sb)*.5,A.z-.03),.08,L,t,n)) hit=true; if(part(p,d,vec3(C.x+.31,sb-.075,0.),vec3(.27,.085,A.z-.03),.05,vec2(.995,.10),t,n)) hit=true; }
 if(hit){ q=p+d*t; float u=abs(abs(q.z)-z0); al=seat*(1.-.45*smoothstep(.007,.0,abs(u-.118)))*(.80+.35*smoothstep(.12,.10,u)); go=false; }
 bool dk=false; if(part(p,d,vec3((B.x+B.z)*.5+.08,B.y-.16,0.),vec3((B.z-B.x)*.5+.08,.16,A.z),.03,O,t,n)) dk=true; if(part(p,d,vec3(B.x+.07,B.y+.012,-z0),vec3(.10,.045,.205),.04,O,t,n)) dk=true; if(part(p,d,vec3(A.x+.45,A.w+.17,0.),vec3(.40,.15,.085),.04,O,t,n)) dk=true; if(part(p,d,vec3(B.z-(van?.42:.60),B.w-.115,0.),vec3(.014,.032,.115),.02,O,t,n)) dk=true; if(!van&&part(p,d,vec3(C.x-.31,C.y-.10,0.),vec3(.21,.085,A.z),.02,O,t,n)) dk=true; if(dk){ al=vec3(.024,.024,.025); go=false; }
 // paper handkerchiefs on the shelf at the back, as in every second car
 if(!van&&sd<.5&&part(p,d,vec3(C.x-.30,C.y+.030,.24),vec3(.062,.045,.118),.012,O,t,n)){ q=p+d*t; al=q.y>C.y+.066?vec3(.50,.49,.46):vec3(.34,.17,.16); go=false; }
 // the wheel
 { vec2 a=van?vec2(.60,.80):vec2(.91,.41); vec3 w=vec3(-a.x,a.y,0.), c=vec3(C.w,B.y-.055,-z0); float dn=dot(d,w), k=dot(c-p,w)/(abs(dn)<1e-4?1e-4:dn); if(k>0.&&k<t){ vec3 v=p+d*k-c; float r=length(v), up=dot(v,vec3(a.y,a.x,0.)), g=abs(r-.180); if(g<.0165||r<.060||r<.18&&(abs(up-.012)<.016||abs(v.z)<.015&&up<0.)){ t=k; n=normalize(w*(dn<0.?1.:-1.)+(g<.0165?v/r*(r-.180)/.0165:vec3(0.))); al=r<.024?vec3(.09):vec3(.020); go=false; } } }
 // the card, leaning behind the windscreen
 if(sd>.13){ vec3 w=vec3(.80,.60,0.), c=vec3(B.z-(van?.17:.235),B.y+.042,sd>.60?-.27:.22); float dn=dot(d,w), k=dot(c-p,w)/(abs(dn)<1e-4?1e-4:dn); if(k>0.&&k<t){ vec3 v=p+d*k-c; vec2 u=vec2(.5-v.z/.164,.5-dot(v,vec3(-.60,.80,0.))/.059); if(abs(u.x-.5)<.5&&abs(u.y-.5)<.5){ t=k; n=dn<0.?w:-w; go=false; if(dn<0.){ float r=floor(fract(sd*7.31)*4.); vec3 x=textureLod(tOb,vec3((vec2(1640.,4.)+vec2(clamp(u.x,.006,.994)*256.,(r+clamp(u.y,.015,.985))*92.))/2048.,5.),max(log2(1600.*(k+length(uCam.xyz-P))/uPix.z),0.)).rgb; al=x*x; } else al=vec3(.34,.31,.25); } } }
 vec3 W=P+D*t; if(go){ vec3 far_=distance(P,uCam.xyz)<13.?whole(come(W+D*.02,D)*night(W.xz)):E*.10; return far_*T*.46; }
 q=p+d*t; vec3 nw=vec3(co*n.x+si*n.z,n.y,co*n.z-si*n.x); float hi_=smoothstep(A.w,C.z+.22,q.y); return al*(E*(.10+.42*hi_)*(.62+.38*n.y)+beam(W,nw,blocked(P,N))*T*1.25)*T; }
`;
export const THING_FS = (m)=>HEAD+PIC+(m?'':LOOK+CABIN)+`
uniform sampler2DArray tOb, tObN; uniform sampler2D tPl; in vec3 vP, vC; ${m?'':'centroid '}in vec3 vN; in vec2 vU; in vec4 vE; flat in vec4 vK; in float vA;${m?'':' in vec3 vI; flat in vec4 vJ;'} out vec4 o; // shine, gloss, kind (0 plain 1 paint 2 glass 3 metal 4 lamp 5 dusty paint 6 print), picture
${m?'':WITHIN+`// all of the torch that gets to a place, whichever way the place is turned (l: where from), and how much of it a surface there takes. worked out once: it lights the thing and shines in it
vec3 ray(vec3 p, out vec3 l){ l=uTor.xyz-p; float d2=dot(l,l); l/=sqrt(d2); vec3 k=pool(-l); return k.r<.0005?k:k*(uTor.w/(d2*.42+2.2))*blocked(p,l); }
float takes(vec3 n, vec3 l){ float c=max(dot(n,l),0.); return c<.0005?0.:c*.88+.12; }
`}void main(){ vec3 a=abs(vC); float al=1., steel=1.; if(vK.w>280.){ vec4 t=texture(tPl,vU); a*=t.rgb*t.rgb; ${m?'if(t.a<.5) discard;':'al=clamp((t.a-.45)/max(fwidth(t.a),.06)+.5,0.,1.); if(OFF(128)){ if(al<.5) discard; al=1.; }'} } if(vK.w<200.){ vec4 t=texture(tOb,vec3(vU,vK.w)); steel=t.a; if(vC.r<0.){ float l=dot(t.rgb,vec3(.34,.40,.26)); t.rgb=mix(vec3(pow(l,.72)*.80),t.rgb,.22); } if(OFF(2)&&vK.w!=1.) t.rgb=textureLod(tOb,vec3(vU,vK.w),7.).rgb; a*=t.rgb*t.rgb; if(vK.z>5.5){ ${m?'discard;':'al=clamp((t.a-.45)/max(fwidth(t.a),.06)+.5,0.,1.); if(OFF(128)){ if(al<.5) discard; al=1.; }'} } } vec3 E=whole(vE), c; if(OFF(1)) E=plain(normalize(vN)); E+=hazard(vP,normalize(vN),smoothstep(2.35,2.9,distance(vP.xz,uCar.xy)))*mix(.4,1.,vA);
 if(vK.z>3.9&&vK.z<4.9){ c=a*(vK.z>4.2?uTone.y:1.)*(vC.r<0.?16.:16.*max(night(vP.xz)-.0105,0.)); ${m?'o=vec4(dusk(c,distance(vP.xz,uCam.xz)),distance(vP,uCam.xyz)); return;':'o=vec4(photo(c,vP),away(vP)); return;'} }
 ${m?`c=a*(E+torch(vP,normalize(vN))); if(vK.z>1.5&&vK.z<2.5) c*=.3; o=vec4(dusk(c,distance(vP.xz,uCam.xz)),distance(vP,uCam.xyz));`:`vec3 N=normalize(vN), V=normalize(uCam.xyz-vP), L_=vec3(0.,1.,0.), T0=vec3(0.); { /* what is flat may be seen from behind. what is round is not: at its rim the normal only seems to look away, and turned round it would show lamps that are not there */ vec3 e=abs(dFdx(vN))+abs(dFdy(vN)); float f=dot(N,V); if(f<0.) N=f<-.4||e.x+e.y+e.z<1e-4?-N:normalize(N-V*f*1.01); } vec3 N0=N;
 if(vK.w<200.&&!OFF(4)){ vec3 b=texture(tObN,vec3(vU,vK.w)).xyz; b.xy=b.xy*2.-1.; if(dot(b.xy,b.xy)<.006){ /* a picture knows only so many steps, on a telephone only so many for each little square of it, and where something shines every one of them would show. so what changes slowly is taken from a small version of it, where one step flows into the next, and of the rest only what is more than a step or two */ vec2 q=textureLod(tObN,vec3(vU,vK.w),3.).xy*2.-1., e=b.xy-q; b.xy=q+e*smoothstep(.0003,.0018,dot(e,e)); } if(dot(b.xy,b.xy)>1e-6){ vec3 px=dFdx(vP),py=dFdy(vP); vec2 ux=dFdx(vU),uy=dFdy(vU); vec3 qx=cross(py,N),qy=cross(N,px); vec3 T=qx*ux.x+qy*uy.x,B=qx*ux.y+qy*uy.y; float iv=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20)); vec3 n2=normalize((T*b.x-B*b.y)*iv+N); E*=clamp(1.+(n2.y-N.y)*.9,.3,1.8); N=n2; } }
 { vec3 x_=dFdx(N), y_=dFdy(N); gRough=min(.5*(dot(x_,x_)+dot(y_,y_)),.35); }
 float g=vK.y, s=vK.x, du=0.; bool gls=vK.z>1.5&&vK.z<2.5, win=gls&&vK.w>239.5; if(((vK.z>4.9&&vK.z<5.5)||gls)&&!OFF(8)){ float dk=gls?clamp((.98-g)*2.6,.06,.7):clamp((.98-g)*4.6,.12,1.); vec3 k=abs(N); vec2 q=k.y>.6?vP.xz:(k.x>k.z?vP.zy:vP.xy); float d=texture(tCol,vec3(q*.9,3.)).g, d2=texture(tCol,vec3(q*.31+.4,4.)).g; float dust=clamp((N.y*.80+.24)*(.45+1.5*(d2-.40))+(d-.62)*1.6,0.,1.)*dk; float low=smoothstep(.75,.15,vP.y-(N.y>.5?1.:0.)); dust=clamp(dust+low*.45*dk*(.4+d2),0.,.93); if(win) dust*=.55; du=dust; a=mix(a,vec3(.120,.112,.098),dust); s*=1.-dust*.95; g=mix(.955,.62,dust); }
 if(uTor.w>.01&&(s>.004||dot(N,normalize(uTor.xyz-vP))>0.)) T0=ray(vP,L_);
 if(vJ.w>8.5&&!OFF(32)){ // sheets of steel, brushed from top to bottom, in the cabin. across the lines everything in them is smeared out, along them hardly. whoever stands before it finds a dark shape in it
  /* where the lines of the brush run says the sheet, not its dents: far from the middle of the world the smallest dent would push them aside by a hand */ vec3 T=abs(N0.y)>.9?vec3(0.,0.,1.):vec3(0.,1.,0.), H=normalize(cross(T,N0)); T=cross(N0,H); vec2 q=vec2(dot(vP,H),dot(vP,T)); vec3 k1=vec3(q.x*7.,q.y*.10,3.), k2=vec3(q.x*1.9+.37,q.y*.031,4.); float ln=texture(tCol,k1).g-textureLod(tCol,k1,8.).g, l2=texture(tCol,k2).g-textureLod(tCol,k2,8.).g; ln=clamp(1.+ln*.9+l2*.5,.55,1.5);
  vec3 R=reflect(-V,N), r=vec3(0.); float w=0.;
#ifdef TA_
  float j=OFF(16)?0.:fract(sin(dot(gl_FragCoord.xy+uTone.z*61.,vec2(12.9898,78.233)))*43758.5453)-.5; // only where many pictures become one. in a single one it is a flicker of little squares, and in the glass, which is drawn with fewer points, of big ones
#else
  const float j=0.;
#endif

  for(int i=-2;i<3;i++){ float f=(float(i)+j)*.5, e=1.-.45*abs(f); vec3 d=normalize(R+H*(f*.62)+T*((ln-1.)*.10+f*f*.03)); vec4 z=cabin(vP,d,E,.27); r+=e*(z.a<.5?whole(lightFlat(vP.xz+d.xz*1.6,1.))*.5:z.rgb); w+=e; } r/=w;
  vec2 v=vP.xz-uCam.xz; float t=-dot(v,R.xz)/max(dot(R.xz,R.xz),1e-3), y=vP.y+R.y*t-uCam.y; if(t>0.) r=mix(r,vec3(.050,.048,.052)*E,.78*smoothstep(.40-.17*smoothstep(-.30,-.12,y),.10,length(v+R.xz*t))*smoothstep(.24,.08,y));
  float nv=max(dot(N,V),0.), F=pow(1.-nv,5.); vec3 m=a*(E*.30+T0*(takes(N,L_)*.34))+r*mix(a*1.10,vec3(.9),F*.7)*ln*mix(.45,1.,vA); if(uTor.w>.01){ vec3 h=normalize(L_+V); float n=max(dot(h,N),.05), x=dot(h,H)/n, u=dot(h,T)/n; m+=T0*a*exp(-(x*x*9.+u*u*170.))*1.7*ln; }
  c=mix(a*(E+T0*takes(N,L_)),m,steel); o=vec4(photo(c,vP),OFF(128)?away(vP):al); return; }
 if(OFF(32)&&!gls) s=0.; bool met=vK.z>2.5&&vK.z<3.5; if(met&&vK.x>.44&&s>.004){ E*=.5; s=min(s*1.5,.9); }
 c=a*(E+T0*takes(N,L_)); if(win&&distance(vP,uCam.xyz)<17.) c+=inside(vI,vP,N,vK.w,E,vJ)*(1.-du*.85); if(uTor.w>.01&&s>.004){ vec3 h=normalize(L_+V); float q=1./(1./(win?2600.:mix(30.,900.,g*g))+gRough*.25); c+=T0*s*pow(max(dot(N,h),0.),q)*q*(win?.022:.05); } if(s>.004){ float nv=max(dot(N,V),0.), F=s+(1.-s)*pow(max(1.-nv,0.),5.)*g*mix(1.,smoothstep(.02,.34,nv),smoothstep(.0008,.012,gRough)); /* the very rim of a pipe mirrors like glass, but it is thinner than a point: it would be a row of dots */ vec3 R=reflect(-V,N); float op=clamp(dot(E,vec3(.33))/.035,.0,1.)*vA; vec4 q=gls?cabin(vP,R,E,.004):vec4(0.); vec3 r=q.rgb; if(q.a<.5) r=env(vP,R,g,op,met?(vK.x>.44?2:0):gls||max(abs(vC.r),max(abs(vC.g),abs(vC.b)))<.25?1:0); c=c*(1.-F)+r*F*(met?a*2.2+.1:vec3(1.))*mix(.35,1.,vA); } o=vec4(photo(c,vP),OFF(128)?away(vP):al);`} }`;
// those who live down here: bent by their bones; skin lets a little light through, wet places shine
// where a point of a figure was in the last picture: only then the pictures that are put together can follow it
const WENT = `uniform mat4 uWasV; uniform vec2 uSide; out vec3 vOld, vNew; void went(vec3 p){ vec4 a=uWasV*vec4(p,1.); vOld=a.xyw; vNew=vec3(gl_Position.xy-uSide*gl_Position.w,gl_Position.w); }
`;
export const WENT_FS = HEAD+`in vec3 vOld, vNew; out vec4 o; void main(){ o=vec4((vOld.xy/vOld.z-vNew.xy/vNew.z)*.5,0.,1.); }`;
const BENT = (ta)=>`layout(std140) uniform Bones { vec4 uBn[192]; vec4 uWho; vec4 uLo; vec4 uSp; vec4 uMore; ${ta?'vec4 uBo[192]; vec4 uWhoO; vec4 uLoO; vec4 uSpO; vec4 uMoreO; ':''}}; // rows of 64 bones | first picture, wetness, 1: nothing shades it, 1: no face | size of the packed mesh | -, bones that are not to be seen, sleeves go into gloves
layout(location=0) in vec4 aP; layout(location=1) in vec2 aU; layout(location=2) in vec4 aN; layout(location=3) in uvec4 aJ; layout(location=4) in vec4 aW;
// a sleeve that goes into a glove is gathered towards the wrist. elbow and how wide it may be, wrist and which bone
vec3 tuck(vec3 p, vec4 a, vec4 b){ float k=dot(vec4(equal(aJ,uvec4(uint(b.w)))),aW); if(k<.02) return p; vec3 d=b.xyz-a.xyz, v; float t=dot(p-a.xyz,d)/dot(d,d); if(t<.40) return p; vec3 c=a.xyz+d*t; v=p-c; float r=length(v), m=mix(1.,a.w,smoothstep(.40,.70,t)); return r>m?mix(p,c+v*(m/r),smoothstep(.0,.35,k)):p; }
bool hid(){ return uMore.y>.5&&dot(vec4(equal(aJ,uvec4(uint(uMore.y)-1u)))+vec4(equal(aJ,uvec4(uint(uMore.z)-1u))),aW)>.30; }
// they breathe: the ribs go out, in front more than behind, and whatever lies upon them goes along. uBn 191: middle of the chest in the mesh as it was built, how far | 183: which way the back runs there, how high and how wide it is
vec4 built(vec4 r, vec4 s){ vec4 q=vec4(uLo.xyz+aP.xyz*uSp.xyz,1.); if(r.w>0.){ vec3 d=q.xyz-r.xyz; vec2 n=vec2(s.y,-s.x), o=vec2(dot(d.xy,n),d.z); float a=dot(d.xy,s.xy)/s.z, l=max(length(o),1e-4); o/=l; o*=r.w*exp(-a*a)*(1.-smoothstep(s.w*.75,s.w*1.3,abs(d.z)))*(.30+.70*smoothstep(-.3,.7,o.x))*smoothstep(0.,.03,l); q.xyz+=vec3(n*o.x,o.y); } return q; }
void bend(out vec3 p, out vec3 n){ vec4 q=built(uBn[191],uBn[183]); uvec4 j=aJ*3u; vec4 a=uBn[j.x]*aW.x+uBn[j.y]*aW.y+uBn[j.z]*aW.z+uBn[j.w]*aW.w, b=uBn[j.x+1u]*aW.x+uBn[j.y+1u]*aW.y+uBn[j.z+1u]*aW.z+uBn[j.w+1u]*aW.w, c=uBn[j.x+2u]*aW.x+uBn[j.y+2u]*aW.y+uBn[j.z+2u]*aW.z+uBn[j.w+2u]*aW.w; p=vec3(dot(a,q),dot(b,q),dot(c,q)); n=vec3(dot(a.xyz,aN.xyz),dot(b.xyz,aN.xyz),dot(c.xyz,aN.xyz)); if(uMore.w>.5) p=tuck(tuck(p,uBn[184],uBn[185]),uBn[186],uBn[187]); }
${ta?WENT+`vec3 bent(){ vec4 q=built(uBo[191],uBo[183]); uvec4 j=aJ*3u; vec4 a=uBo[j.x]*aW.x+uBo[j.y]*aW.y+uBo[j.z]*aW.z+uBo[j.w]*aW.w, b=uBo[j.x+1u]*aW.x+uBo[j.y+1u]*aW.y+uBo[j.z+1u]*aW.z+uBo[j.w+1u]*aW.w, c=uBo[j.x+2u]*aW.x+uBo[j.y+2u]*aW.y+uBo[j.z+2u]*aW.z+uBo[j.w+2u]*aW.w; vec3 p=vec3(dot(a,q),dot(b,q),dot(c,q)); return uMoreO.w>.5?tuck(tuck(p,uBo[184],uBo[185]),uBo[186],uBo[187]):p; }
`:''}`;
// lids. uBn 188, 189: the middle of each eye in the mesh as it was built, its size, how much of the picture a lid takes | 190: how far each is shut, a piece of skin that is like a lid. vI: where a point lies from the middle of each eye, across and up, vD: and how far in front
export const BODY_VS = (m)=>HEAD+BENT(0)+LIT+`out vec3 vP, vN; out vec2 vU; out vec4 vE, vI; out float vD; flat out vec4 vL, vO; flat out float vSt; flat out vec2 vQ; void main(){ vec3 p,n; bend(p,n); vO=uBn[190]; vI=vec4(9.); vD=9.; vQ=vec2(uBn[189].w,uWho.x); if(vO.x+vO.y>.001){ vec3 b=uLo.xyz+aP.xyz*uSp.xyz, h=normalize(uBn[189].xyz-uBn[188].xyz), u=normalize(vec3(0.,-h.z,h.y)), d=b-uBn[188].xyz, e=b-uBn[189].xyz; vI=vec4(dot(d,h),dot(d,u),dot(e,h),dot(e,u))/uBn[188].w; vD=d.x/uBn[188].w; } vP=p; vN=normalize(n); vU=aU; vL=vec4(uWho.x+floor(aP.w+.5),uWho.yzw); vSt=uMore.x; vE=lit(p,vN); gl_Position=hid()?vec4(0.,0.,9.,1.):uVP*vec4(p,1.); }`;
export const BODY_FS = (m)=>HEAD+PIC+(m?'':LOOK)+`
uniform sampler2DArray tMon, tMoN; in vec3 vP, vN; in vec2 vU; in vec4 vE, vI; in float vD; flat in vec4 vL, vO; out vec4 o; flat in float vSt; flat in vec2 vQ;
// how much of this point is under a lid, and where on it: the upper one comes down, the lower one goes up a little to meet it
float lids(out vec2 q, out float up){ q=vI.xy; up=9.; vec4 w=fwidth(vI); if(vO.x+vO.y<.001||abs(vD)>2.2) return 0.; bool r=dot(vI.zw,vI.zw)<dot(vI.xy,vI.xy); if(r) q=vI.zw; float k=r?vO.y:vO.x, a=max(r?w.w:w.y,.02), h=1.18-q.x*q.x; if(h<=0.||k<.001) return 0.; h=sqrt(h); up=mix(h,-.20-.26*h,k); float lo=mix(-h,-.20-.26*h,k); return smoothstep(h+a,h-a,abs(q.y))*max(smoothstep(up-a,up+a,q.y),1.-smoothstep(lo-a,lo+a,q.y)); }
float sh3(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z); } float sn3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); vec2 e=vec2(0.,1.); return mix(mix(mix(sh3(i),sh3(i+e.yxx),f.x),mix(sh3(i+e.xyx),sh3(i+e.yyx),f.x),f.y),mix(mix(sh3(i+e.xxy),sh3(i+e.yxy),f.x),mix(sh3(i+e.xyy),sh3(i+e.yyy),f.x),f.y),f.z); }
void main(){ gOpen=vL.z; vec4 t=texture(tMon,vec3(vU,vL.x)); vec3 a=t.rgb*t.rgb; float ao=t.a; vec2 lq; float lu, lid=lids(lq,lu); if(lid>0.){ vec3 s=textureLod(tMon,vec3(vO.zw+lq*vQ.x,vQ.y),0.).rgb; s*=s; float e=lq.y-lu; /* the edge with its lashes, and the fold above it */ s*=(1.-.80*exp(-e*e*90.))*(1.-.35*exp(-pow((lq.y-.62)*7.,2.)))*(.80+.20*sqrt(max(1.-dot(lq,lq)*.7,0.))); a=mix(a,s,lid); ao=mix(ao,.92,lid); } float egg=0.; if(vL.w>.01){ egg=min(vL.w,1.)*smoothstep(.15,.55,texture(tMoN,vec3(vU,vL.x)).a); a=mix(a,vec3(.86,.84,.79)*ao,egg); } /* who has no face */ if(vSt>.001){ /* who has looked at the head */ float n=sn3(vP*23.),f=sn3(vP*88.),k=smoothstep(0.,.16,vSt*1.35-clamp(1.-vP.y/2.2,0.,1.)-.22*n), l=dot(a,vec3(.3,.6,.1)); a=mix(a,(vec3(.27,.265,.25)*(.55+.55*n)+.05*f)*(.55+1.9*sqrt(l))*(1.-.5*smoothstep(.05,.0,abs(n-.52))*step(.98,vSt)),k); } vec3 N=normalize(vN), V=normalize(uCam.xyz-vP); if(OFF(2)) a=vec3(.30); vec3 E=whole(vE)*ao; if(OFF(1)) E=plain(N);
 ${m?`vec3 c=a*(E+hazard(vP,N)+torch(vP,N)); o=vec4(dusk(c,distance(vP.xz,uCam.xz)),distance(vP,uCam.xyz));`:`if(dot(N,V)<0.) N=-N; vec4 b=texture(tMoN,vec3(vU,vL.x)); b=mix(b,vec4(.5,.5,.58,.6),lid); if(!OFF(4)){ vec2 q=b.xy*2.-1.; vec3 px=dFdx(vP),py=dFdy(vP); vec2 ux=dFdx(vU),uy=dFdy(vU); vec3 qx=cross(py,N),qy=cross(N,px), T=qx*ux.x+qy*uy.x, B=qx*ux.y+qy*uy.y; float iv=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20)); q*=1.-egg; vec3 n2=normalize((T*q.x+B*q.y)*iv+N*sqrt(max(1.-dot(q,q),.02))); E*=clamp(1.+(n2.y-N.y)*.85,.30,1.8); N=n2; }
 vec3 ex=dFdx(N),ey=dFdy(N); float ro=clamp(b.b*(1.-vL.y),.05,1.); ro=min(sqrt(sqrt(ro*ro*ro*ro+min(.5*(dot(ex,ex)+dot(ey,ey)),.20))),1.); /* fine folds far away must not sparkle */ float g=1.-ro, skin=b.a, rf=0., nv=max(dot(N,V),.04); if(vL.x>12.5){ rf=smoothstep(.55,.92,b.a); skin=min(b.a*2.,1.)*(1.-rf); } /* tape that sends the light back where it came from */ if(vL.x<3.5) skin*=1.-egg; E+=hazard(vP,N)*ao; vec3 c=a*(E+egg*ao*(.010+.060*max(vL.w-1.,0.)));

#ifdef RING_
 a=a*1.35+.004; vec3 rg=rig(vP,N,normalize(vN)); c+=a*(rg+rig(vP,normalize(N+V*.8),normalize(vN))*vec3(.16,.07,.05)*skin)*mix(.40,1.,ao)+rg*(pow(max(1.-nv,0.),3.)*.085*mix(.3,1.,ao)); E=rg;
#endif
 if(uTor.w>.01){ vec3 l=normalize(uTor.xyz-vP), I=torch(vP,l), h=normalize(l+V); float nl=dot(N,l), nh=max(dot(N,h),0.); vec3 w=vec3(.34,.15,.10)*skin; c+=a*I*max((nl+w)/(1.+w),0.)*mix(.45,1.,ao); float al=max(ro*ro,.012), a2=al*al, d=nh*nh*(a2-1.)+1., F=.04+.96*pow(1.-clamp(dot(h,V),0.,1.),5.), k=al*.5, G=.25/((nv*(1.-k)+k)*(max(nl,0.)*(1.-k)+k)); c+=I*max(nl,0.)*min(a2/(d*d)*F*G,OFF(32)?0.:14.)*ao; if(rf>0.) c+=rf*I*vec3(66.,70.,74.)*pow(max(dot(l,V),0.),260.)*(.2+.8*smoothstep(.10,.55,nv)); }
 if(!OFF(32)&&g>.12){ float F=(.04+.96*pow(max(1.-nv,0.),5.))*g*g*ao; if(F>.002){ vec3 R=reflect(-V,N); gSkin=1.; c=c*(1.-F)+env(vP,R,g,clamp(dot(E,vec3(.33))/.035,0.,1.),0)*F; } } if(vL.x>7.5&&uSea.z>.004){ float y=dot(a,vec3(.33,.57,.10)); c=c*(1.+uSea.z*.7)+a*uSea.z*ao*(.35+.65*nv)*.018*smoothstep(.02,.45,y); } o=vec4(photo(c,vP),OFF(256)?0.:away(vP));`} }`;
export const BODYD_VS = HEAD+BENT(0)+`void main(){ vec3 p,n; bend(p,n); gl_Position=uVP*vec4(p,1.); }`;
export const BODYW_VS = HEAD+BENT(1)+`void main(){ vec3 p,n; bend(p,n); gl_Position=uVP*vec4(p,1.); went(bent()); if(hid()) gl_Position=vec4(0.,0.,9.,1.); }`;
// a sheet over somebody: every moment of it is a page of places; two pages are mixed, and two movements when one runs into the other
const PAGES = (ta)=>`layout(std140) uniform Bones { vec4 uBn[192]; vec4 uWho; vec4 uLo; vec4 uSp; vec4 uMore; ${ta?'vec4 uBo[192]; vec4 uWhoO; vec4 uLoO; vec4 uSpO; vec4 uMoreO; ':''}}; uniform highp isampler2DArray tClk; // place rows | page a, page b, how far, 0 | columns, rows, 0, 0 | second movement | how much of the second
vec4 page(ivec2 c){ c=clamp(c,ivec2(0),ivec2(uLo.xy)-1); vec4 p=mix(vec4(texelFetch(tClk,ivec3(c,int(uWho.x)),0)),vec4(texelFetch(tClk,ivec3(c,int(uWho.y)),0)),uWho.z); if(uMore.x>.001) p=mix(p,mix(vec4(texelFetch(tClk,ivec3(c,int(uSp.x)),0)),vec4(texelFetch(tClk,ivec3(c,int(uSp.y)),0)),uSp.z),uMore.x); return p/vec4(8192.,8192.,8192.,32767.); }
vec3 put(vec3 p){ return vec3(dot(uBn[0],vec4(p,1.)),dot(uBn[1],vec4(p,1.)),dot(uBn[2],vec4(p,1.))); }
${ta?WENT+`vec3 bent(ivec2 c){ vec4 p=mix(vec4(texelFetch(tClk,ivec3(c,int(uWhoO.x)),0)),vec4(texelFetch(tClk,ivec3(c,int(uWhoO.y)),0)),uWhoO.z); if(uMoreO.x>.001) p=mix(p,mix(vec4(texelFetch(tClk,ivec3(c,int(uSpO.x)),0)),vec4(texelFetch(tClk,ivec3(c,int(uSpO.y)),0)),uSpO.z),uMoreO.x); p=vec4(p.xyz/8192.,1.); return vec3(dot(uBo[0],p),dot(uBo[1],p),dot(uBo[2],p)); }
`:''}`;
export const SHEET_VS = HEAD+PAGES(0)+LIT+`layout(location=0) in vec3 aUV; layout(location=1) in vec2 aM; out vec3 vP, vN, vC; out vec2 vU, vM; out vec4 vE; flat out vec4 vK; out float vA;
void main(){ vM=aM; int w=int(uLo.x); ivec2 c=ivec2(gl_VertexID%w,gl_VertexID/w); vec4 q=page(c); vec3 dx=page(c+ivec2(1,0)).xyz-page(c-ivec2(1,0)).xyz, dz=page(c+ivec2(0,1)).xyz-page(c-ivec2(0,1)).xyz; vec3 n=cross(dz,dx); n=vec3(dot(uBn[0].xyz,n),dot(uBn[1].xyz,n),dot(uBn[2].xyz,n)); vP=put(q.xyz); vN=normalize(n); vU=aUV.xy; vC=-uBn[3].rgb*(1.-aUV.z); vK=vec4(0.); vA=mix(.16,1.,smoothstep(.0,.72,q.a)); vE=lit(vP,vN)*vA; gl_Position=uVP*vec4(vP,1.); }`;
// creased, dusty cover cloth: seams with two rows of stitches, threads that show when it is at your face
export const SHEET_FS = HEAD+PIC+LOOK+`
uniform sampler2DArray tOb; uniform sampler2D tFab; in vec3 vP, vN, vC; in vec2 vU, vM; in vec4 vE; flat in vec4 vK; in float vA; out vec4 o;
void main(){ vec3 N=normalize(vN), V=normalize(uCam.xyz-vP); if(dot(N,V)<0.) N=-N; vec4 t=texture(tOb,vec3(vU,vK.w)); float l=dot(t.rgb,vec3(.34,.40,.26)); vec3 a=abs(vC); t.rgb=mix(vec3(pow(l,.72)*.80),t.rgb,.22); if(OFF(2)) t.rgb=vec3(.55); a*=t.rgb*t.rgb;
 vec4 f=texture(tFab,vM/.83), g=texture(tFab,vec2(vM.y,-vM.x)/.37+.31); float calm=.30+.70*smoothstep(.35,.75,texture(tFab,vM/3.1+.17,3.).b); vec2 q=((f.xy*2.-1.)*.62+(g.xy*2.-1.)*.20)*calm; float deep=f.b*.68+g.b*.32; vec2 fw=fwidth(vM);
 // seams: a ridge of doubled cloth, small puckers, two rows of stitches
 vec2 sd=vec2(vM.y-.335,vM.x+.262); float sw=.0085; vec2 h=1.-smoothstep(vec2(sw),vec2(sw+.004)+fw.yx,abs(sd)); float sm=max(h.x,h.y); q.y+=h.x*clamp(sd.x/sw,-1.,1.)*.5; q.x+=h.y*clamp(sd.y/sw,-1.,1.)*.5; vec2 al=vec2(vM.x,vM.y); vec2 near=exp(-sd*sd/.0009); q.x+=near.x*.34*sin(al.x*230.+3.*f.x)*step(.2,1.-h.x); q.y+=near.y*.34*sin(al.y*230.+3.*f.y)*step(.2,1.-h.y);
 vec2 st=(1.-smoothstep(vec2(.0006),vec2(.0014)+fw.yx,abs(abs(sd)-.0055)))*smoothstep(-.2,.2,sin(al*1400.)+.35); float sti=max(st.x,st.y)*(1.-smoothstep(.0012,.0035,max(fw.x,fw.y)));
 a*=mix(1.,mix(.80,1.07,smoothstep(.15,.85,deep)),calm)*(1.-.16*sm)*1.10; a=mix(a,a*.35,sti);
 // threads
 float fine=(1.-smoothstep(.00022,.00062,max(fw.x,fw.y)))*(1.-smoothstep(.7,1.2,distance(vP,uCam.xyz))); if(fine>.01){ vec2 w=sin(vM*6.2831853/.00155); float th=w.x*w.y; a*=1.+fine*.17*th; q+=fine*.16*cos(vM*6.2831853/.00155)*vec2(w.y,w.x); }
 vec4 E4=vE; vec3 E=whole(E4); if(!OFF(4)){ vec3 px=dFdx(vP),py=dFdy(vP); vec2 ux=dFdx(vM),uy=dFdy(vM); vec3 qx=cross(py,N),qy=cross(N,px); vec3 T=qx*ux.x+qy*uy.x,B=qx*ux.y+qy*uy.y; float iv=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20)); vec3 n2=normalize((T*q.x+B*q.y)*iv+N*sqrt(max(1.-dot(q,q),.05))); E*=clamp(1.+(n2.y-N.y)*1.05,.25,1.9); N=n2; } if(OFF(1)) E=plain(N);
 E+=hazard(vP,N,smoothstep(2.35,2.9,distance(vP.xz,uCar.xy)))*mix(.4,1.,vA); vec3 c=a*(E+torch(vP,N)); float nv=max(dot(N,V),0.); c+=a*E*pow(max(1.-nv,0.),3.)*.55; o=vec4(photo(c,vP),OFF(256)?0.:away(vP)); }`;
export const SHEETD_VS = HEAD+PAGES(0)+`void main(){ int w=int(uLo.x); gl_Position=uVP*vec4(put(page(ivec2(gl_VertexID%w,gl_VertexID/w)).xyz),1.); }`;
export const SHEETW_VS = HEAD+PAGES(1)+`void main(){ int w=int(uLo.x); ivec2 c=ivec2(gl_VertexID%w,gl_VertexID/w); gl_Position=uVP*vec4(put(page(c).xyz),1.); went(bent(c)); }`;
// the dark under a body, a soft round spot for every part that is close to the floor
export const SPOT_VS = HEAD+`layout(location=0) in vec2 aQ; layout(location=1) in vec4 iA; out vec2 vQ; flat out float vK; void main(){ vQ=aQ; vK=iA.w; gl_Position=uVP*vec4(iA.x+aQ.x*iA.z,.003,iA.y+aQ.y*iA.z,1.); }`;
export const SPOT_FS = HEAD+`in vec2 vQ; flat in float vK; out vec4 o; void main(){ float r=dot(vQ,vQ); if(r>1.) discard; float k=1.-r; o=vec4(vec3(1.-vK*k*k),1.); }`;
// soft dark patches where things touch the floor
export const PATCH_VS = HEAD+`layout(location=0) in vec2 aQ; layout(location=1) in vec4 iA; layout(location=2) in vec4 iR; layout(location=3) in vec2 iL; out vec3 vU; out vec3 vP; void main(){ vec2 a=mix(iR.xy,iR.zw,aQ)*iL.y; float c=cos(iA.w), s=sin(iA.w); vec3 p=vec3(c*a.x+s*a.y,.004,c*a.y-s*a.x)+vec3(iA.x,0.,iA.z); vU=vec3(aQ,iL.x); vP=p; gl_Position=uVP*vec4(p,1.); }`;
export const PATCH_FS = HEAD+`uniform sampler2DArray tGr; in vec3 vU; in vec3 vP; out vec4 o; void main(){ float a=texture(tGr,vU).g; a=min(a*a*2.,1.); if(OFF(1)) a=1.; o=vec4(vec3(pow(a,.62)),1.); }`;
// a bright tube veils the lens around it, as large on the picture from near as from far
export const GLARE_VS = HEAD+`layout(location=0) in vec2 aQ; layout(location=1) in vec4 aA; layout(location=2) in vec4 aB; layout(location=3) in vec4 aC; out vec2 vQ; flat out vec4 vS; flat out vec4 vC; flat out float vK;
void main(){ vK=aC.a>1.5?0.:1.; vec4 a=uVP*vec4(aA.xyz,1.), b=uVP*vec4(aB.xyz,1.); float n=.12; if(a.w<n&&b.w<n){ gl_Position=vec4(2.,2.,2.,1.); return; } if(a.w<n) a=mix(a,b,(n-a.w)/(b.w-a.w)); if(b.w<n) b=mix(b,a,(n-b.w)/(a.w-b.w)); vec2 px=.5/uPix.xy; vec2 s=a.xy/a.w*px, e=b.xy/b.w*px; float R=aB.w*px.y; vec2 u=e-s; float l=length(u); u=l>.5?u/l:vec2(1.,0.); vec2 v=vec2(-u.y,u.x), p=(s+e)*.5+u*aQ.x*(l*.5+R)+v*aQ.y*R; vQ=p; vS=vec4(s,e); vC=vec4(aC.rgb*(mod(aC.a,2.)>.5?uTone.y:1.)*aA.w,R); gl_Position=vec4(p/px,0.,1.); }`;
export const GLARE_FS = HEAD+`in vec2 vQ; flat in vec4 vS; flat in vec4 vC; flat in float vK; out vec4 o; void main(){ vec2 a=vQ-vS.xy, b=vS.zw-vS.xy; float t=clamp(dot(a,b)/max(dot(b,b),1.),0.,1.), r=length(a-b*t)/vC.w; if(r>1.) discard; float k=1.-r; float g=vK*(.55*exp(-r*r*420.)+.26*exp(-r*17.)*k)+.085*k*k*k; o=vec4(mix(vC.rgb,vec3(dot(vC.rgb,vec3(.33,.57,.10))*.34),uSea.z)*g,0.); }`;
export const GLOW_VS = HEAD+`layout(location=0) in vec2 aQ; layout(location=1) in vec4 aP; layout(location=2) in vec4 aC; out vec2 vQ; out vec3 vC; void main(){ vQ=aQ; vec4 c=uVP*vec4(aP.xyz+normalize(uCam.xyz-aP.xyz)*min(.7,.5*distance(uCam.xyz,aP.xyz)),1.); float d=c.w; vC=aC.rgb*(aC.a>1.5?uCar.w:aC.a>.5?uTone.y:aC.a>.2?1.:max(night(aP.xz)-.0105,0.))*smoothstep(.2,1.2,d)*exp(-d*uTone.w*1.5)*(1.-smoothstep(42.,58.,d))*uFx.w; c.xy+=aQ*vec2(uPix.x/uPix.y,1.)*aP.w*vec2(1.6,1.)*uPix.w; gl_Position=d>.1?c:vec4(2.,2.,2.,1.); }`;
export const GLOW_FS = HEAD+`in vec2 vQ; in vec3 vC; out vec4 o; void main(){ float r=length(vQ); float g=pow(max(1.-r,0.),3.)*.34; o=vec4(mix(vC,vec3(dot(vC,vec3(.33,.57,.10))*.30),uSea.z)*g,0.); }`;
// what the torch can reach: depth only. 2: how far away what stands close is, before it is coloured in. there nothing may count that has holes, moves by itself or is laid on something
export const DARK_VS = (inst)=>HEAD+(inst>1?PLACE+`void main(){ gl_Position=(aK.z<6u||aK.z==14u)?uVP*vec4(turn(aP*iC.z)+iA.xyz,1.):vec4(2.,2.,2.,1.); }`:inst?PLACE+`void main(){ vec3 q=aP, n=aN.xyz; if(aK.z>8u&&aK.z!=14u) live(q,n,aK.z==15u?9.:float(aK.z)); gl_Position=uVP*vec4(turn(q*iC.z)+iA.xyz,1.); if(aK.z==6u||aK.z==11u||aK.z==12u||aC.a>.002) gl_Position=vec4(2.,2.,2.,1.); }`:`invariant gl_Position; layout(location=0) in vec3 aP; void main(){ gl_Position=uVP*vec4(aP,1.); }`);
export const DARK_FS = HEAD+`out vec4 o; void main(){ o=vec4(1.); }`;
export const MARK_VS = HEAD+`layout(location=0) in vec3 aP; layout(location=1) in vec4 aL; layout(location=2) in vec3 aU; layout(location=3) in vec3 aN; out vec3 vP; out vec4 vL, vF; out vec3 vU; flat out vec3 vN; void main(){ vP=aP; spots(aL,vL,vF); vU=aU; vN=aN; gl_Position=uVP*vec4(aP,1.); }`;
export const MARK_FS = HEAD+PIC+`uniform sampler2DArray tMk; in vec3 vP; in vec4 vL, vF; in vec3 vU; flat in vec3 vN; out vec4 o; void main(){ float m=texture(tMk,vU).r; if(m<.02) discard; vec2 q=abs(vN.y)>.5?vP.xz:abs(vN.x)>.5?vP.zy:vP.xy; float g=texture(tCol,vec3(q*.95,3.)).g*.55+texture(tCol,vec3(q*2.7+.3,4.)).g*.45; vec3 t_=texture(tNor,vec3(q*1.9,4.)).xyz; vec2 gr=floor(q*620.); float gn=fract(sin(dot(mod(gr,97.),vec2(12.9898,78.233)))*43758.5453); float a=smoothstep(.30,.86,m*1.02+(g-.63)*3.4+(t_.x+t_.y-1.)*1.5+(gn-.5)*.42)*.93*smoothstep(.02,.24,m); vec3 E=whole(abs(vN.y)>.5?lightFlat(vP.xz,0.):lightWall(vL,vF,vP.xz)); if(OFF(1)) E=plain(vN); E+=hazard(vP,vN)+torch(vP,vN); o=vec4(photo(vec3(.46,.040,.030)*(.7+.6*g)*E,vP),a); }`;
// a looking glass, or the polished steel of a door. the room as it is seen from behind it has been drawn before; here it is laid where the glass is, the wrong way round, with what the years have left on it
export const PANE_VS = HEAD+LIT+`layout(location=0) in vec3 aP; layout(location=1) in vec2 aQ; uniform vec3 uN; out vec3 vP; out vec2 vQ; out vec4 vE; void main(){ vP=aP; vQ=aQ; vE=lit(aP,uN); gl_Position=uVP*vec4(aP,1.); }`;
export const PANE_FS = (steel)=>HEAD+PIC+`uniform sampler2D tVel; uniform vec3 uN; uniform vec4 uAt, uHow, uRim, uE; in vec3 vP; in vec2 vQ; in vec4 vE; out vec4 o; // how far beside both pictures were drawn | -, how much of it is there already, how far away it is, a number of its own | where on the sheet something has been drawn | how far the leaves stand open, how much of the sheet has been used
vec3 done(vec3 c){ if(OFF(128)) return c; vec2 v=gl_FragCoord.xy*uPix.xy-.5; c*=1.-dot(v,v)*.42*uFx.z; float L=dot(c,vec3(.3,.6,.1)), g=hash(gl_FragCoord.xy)+hash(gl_FragCoord.xy+71.)-1.; return c+g*mix(.050,.018,smoothstep(0.,.5,L))*uFx.y; }
vec3 film(vec3 c){ c*=uTone.x; c=(c*(2.51*c+.055))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.2)); return mix(c,c*c*(3.-2.*c),.18); }
void main(){ vec2 s=(gl_FragCoord.xy*uPix.xy*2.-1.-uAt.xy)*vec2(-1.,1.)+uAt.zw, u=clamp(s*.5+.5,.002,.998); vec3 E=whole(vE)+torch(vP,uN);
${steel?` // polished steel: nearly a looking glass. but the sheet was never quite flat, each leaf hangs a hair out of true, it keeps a part of the light, and the fine lines from the grinding draw a veil up and down out of everything bright
 float leaf=step(0.,vQ.x), y=vP.y, id=uHow.w*17., X=vQ.x-(leaf*2.-1.)*uE.x, ed=abs(vQ.x)-uE.x; u*=uE.yz; u+=uE.yz*vec2(sin(y*2.6+id+leaf*2.4)*.0026+sin(y*6.1+X*5.+id*1.7)*.0010+(leaf-.5)*.0046,sin(X*7.3+id*2.3+leaf*3.1)*.0024+sin(y*4.3+leaf*1.9+id)*.0014);
 float j=fract(sin(floor(y*520.)*12.9898)*43758.5453), t0=fract(j+hash(gl_FragCoord.xy)); vec3 c=vec3(0.), v=vec3(0.); float w=0.; for(int i=0;i<7;i++){ float t=(float(i)+t0)/7.*2.-1., k=exp(-t*t*1.6); c+=textureLod(tVel,clamp(u+vec2((fract(float(i)*.618+t0)-.5)*.0052,t*.0165)*uE.yz,uRim.xy,uRim.zw),1.3).rgb*k; w+=k; } c/=w; for(int i=0;i<4;i++){ float t=(float(i)+t0)*.5-1.; v+=textureLod(tVel,clamp(u+vec2(0.,t*.11*uE.z),uRim.xy,uRim.zw),3.4).rgb; } v*=.25;
 // hands have been on it, most of all where the two leaves meet; shoes and mops at the bottom
 float n=texture(tCol,vec3(vec2(X,y)*vec2(.8,.33)+uHow.w,3.)).g, n2=texture(tCol,vec3(vec2(X,y)*vec2(1.9,1.1)+uHow.w,4.)).g, hand=exp(-sqr((y-1.18)/.34)-sqr(ed/.20)), g=smoothstep(.50,.82,n*.6+n2*.4), low=smoothstep(.55,.0,y)*(.35+.65*n2);
 c=mix(c,v,.21); c=mix(c,v*.93+.012,clamp(g*(.30+.55*hand),0.,.75))*vec3(.845,.85,.84); c*=1.+(j-.5)*.05*(1.-smoothstep(.25,.7,fwidth(y*520.)));
 vec3 b=film(vec3(.36,.355,.34)*E); c=mix(b,c,.86-.22*low-.06*g); c*=mix(.10,1.,smoothstep(.0012,.0040,ed))*(.78+.22*smoothstep(.004,.016,ed));
 o=vec4(done(c),uHow.y<1.?uHow.y:texelFetch(tVel,ivec2(clamp(u,uRim.xy,uRim.zw)*vec2(textureSize(tVel,0))),0).a);`:
` vec3 c=textureLod(tVel,u,0.).rgb*vec3(.905,.935,.915); float z=texelFetch(tVel,ivec2(u*vec2(textureSize(tVel,0))),0).a;
 // the silver has gone along the edges and in spots; somebody has wiped it with a wet cloth; dust in the corners
 float n=texture(tCol,vec3(vQ*vec2(1.7,1.9)+uHow.w,4.)).g, n2=texture(tCol,vec3(vQ*vec2(.55,.21)+uHow.w*1.7,3.)).g, n3=texture(tCol,vec3(vQ*5.3+uHow.w,4.)).g, e=min(.594-abs(vQ.x),min(vQ.y-1.026,2.034-vQ.y)), gone=smoothstep(.014,-.006,e-max(n-.56,0.)*.16-(n2-.5)*.03)*.94; float low=smoothstep(.20,.0,vQ.y-1.026); gone=max(gone,smoothstep(.70,.82,n*.8+n3*.2+low*.09)*.80);
 float wipe=smoothstep(.45,.80,n2+.10*sin((vQ.y+vQ.x*.35)*11.+n*6.))*.050*(.6+.8*n3), dust=clamp(wipe+.045*smoothstep(.12,.0,e)+.05*low*n3,0.,1.); vec3 g=film(vec3(.52,.51,.48)*E); c=mix(c,g,dust); c=mix(c,film(mix(vec3(.010,.009,.0075),vec3(.034,.030,.025),n3)*E),gone);
 float f=1.-smoothstep(5.5,10.5,uHow.z); c=mix(film(vec3(.10,.105,.10)*E),c,f); o=vec4(done(c),gone>.5||f<.5?away(vP):z);`} }`;
// the bulging glass of a round mirror: a sheet with everything that lies before it has been drawn, here every point of the glass looks up what it throws back
export const ORB_VS = HEAD+LIT+`layout(location=0) in vec2 aQ; uniform vec3 uC, uN, uR, uU; uniform vec4 uHow; out vec3 vP; out vec2 vQ; out vec4 vE; void main(){ float k=dot(aQ,aQ); vP=uC+(uR*aQ.x+uU*aQ.y)*uHow.y+uN*(.5*uHow.y*uHow.x*(1.-k)+.0025); vQ=aQ; vE=lit(uC,uN); gl_Position=uVP*vec4(vP,1.); }`;
export const ORB_FS = HEAD+PIC+`uniform sampler2D tVel; uniform vec3 uN, uR, uU, uX, uY, uZ; uniform vec4 uHow; in vec3 vP; in vec2 vQ; in vec4 vE; out vec4 o; // how much it bends at the edge, its size, how much of the picture is there already, a number of its own
vec3 done(vec3 c){ if(OFF(128)) return c; vec2 v=gl_FragCoord.xy*uPix.xy-.5; c*=1.-dot(v,v)*.42*uFx.z; float L=dot(c,vec3(.3,.6,.1)), g=hash(gl_FragCoord.xy)+hash(gl_FragCoord.xy+71.)-1.; return c+g*mix(.050,.018,smoothstep(0.,.5,L))*uFx.y; }
vec3 film(vec3 c){ c*=uTone.x; c=(c*(2.51*c+.055))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.2)); return mix(c,c*c*(3.-2.*c),.18); }
// from close by the dots of the sheet would show: a soft curve through sixteen of them
vec3 curve(vec2 u){ vec2 z=vec2(textureSize(tVel,0)), p=u*z-.5, i=floor(p), f=p-i, e=1.-f, w0=e*e*e/6., w1=(4.-6.*f*f+3.*f*f*f)/6., w3=f*f*f/6., g0=w0+w1, g1=1.-g0, a=(i-.5+w1/g0)/z, b=(i+1.5+w3/g1)/z; return (textureLod(tVel,a,0.).rgb*g0.x+textureLod(tVel,vec2(b.x,a.y),0.).rgb*g1.x)*g0.y+(textureLod(tVel,vec2(a.x,b.y),0.).rgb*g0.x+textureLod(tVel,b,0.).rgb*g1.x)*g1.y; }
void main(){ float r=length(vQ); vec3 n=normalize(uN+(uR*vQ.x+uU*vQ.y)*uHow.x), d=reflect(normalize(vP-uCam.xyz),n); float w=dot(uZ,d); vec2 s=vec2(dot(uX,d),dot(uY,d))/max(w,.08)*.5+.5; vec2 q=clamp(s,.004,.996); float t=length(fwidth(q))*float(textureSize(tVel,0).x)*.707, out_=max(max(abs(s.x-.5),abs(s.y-.5))*2.,w<.1?1.2:0.); vec3 c=texture(tVel,q,-.55).rgb; c=mix(c,curve(q),smoothstep(1.,.55,t)); /* what lies so far to the side that it is not on the sheet: only its colour */ c=mix(c,textureLod(tVel,q,3.).rgb*.8,smoothstep(.95,1.06,out_)); c*=vec3(.93,.95,.93);
 // dust has settled in the lower half, rain and hands have drawn through it, the edge is dull
 float n1=texture(tCol,vec3(vQ*.47+uHow.w,4.)).g, n2=texture(tCol,vec3(vQ.x*.95+uHow.w*1.7,vQ.y*.16,3.)).g, k=clamp(.030+.11*smoothstep(.45,.85,n2*.6+n1*.4)*smoothstep(.7,-.9,vQ.y)+.30*smoothstep(.86,1.,r)*(.4+n1),0.,1.); c=mix(c,film(vec3(.50,.49,.45)*(whole(vE)+torch(vP,n)*.4)),k); c*=1.-.45*smoothstep(.955,1.,r); o=vec4(done(c),uHow.z<1.?uHow.z:0.); }`;
// hands have been here, and they were not clean
export const SMEAR_VS = HEAD+LIT+`layout(location=0) in vec3 aP; layout(location=1) in vec3 aU; layout(location=2) in vec3 aN; out vec3 vP, vU; flat out vec3 vN; out vec4 vE; void main(){ vP=aP; vU=aU; vN=aN; vE=lit(aP,aN); gl_Position=uVP*vec4(aP,1.); }`;
export const SMEAR_FS = HEAD+PIC+`uniform sampler2DArray tMk; in vec3 vP, vU; flat in vec3 vN; in vec4 vE; out vec4 o; void main(){ float m=texture(tMk,vU).r; if(m<.012) discard; vec3 E=whole(vE)+torch(vP,vN), a=mix(vec3(.062,.0125,.0085),vec3(.0150,.0052,.0042),smoothstep(.20,.80,m)); o=vec4(photo(a*E,vP),smoothstep(.015,.55,m)*.94); }`;
// a board of small lamps. near by every one of them can be seen, also those that are dark; from further away they run together
export const LED_VS = HEAD+`layout(location=0) in vec3 aP; layout(location=1) in vec2 aU; layout(location=2) in vec4 aS; out vec3 vP; out vec2 vU; flat out vec4 vS; void main(){ vP=aP; vU=aU; vS=aS; gl_Position=uVP*vec4(aP,1.); }`;
export const LED_FS = (m)=>HEAD+PIC+`uniform sampler2D tPl; in vec3 vP; in vec2 vU; flat in vec4 vS; out vec4 o; // where its picture lies on the sheet, which way the arrow points, how bright
void main(){ vec2 c=floor(vU), f=vU-c-.5, w=fwidth(vU); float q=max(max(w.x,w.y),1e-4), r=length(f), on=step(.5,texelFetch(tPl,ivec2(vS.xy+clamp(c,vec2(0.),vec2(71.,19.))),0).g); vec2 u=(vS.xy+vU)/1024.;
 float all_=textureLod(tPl,u,max(log2(q*1.15),0.)).g*.46, k=smoothstep(.42,.95,q), d=smoothstep(.37+q*.6,.37-q*.6,r), m=mix(on*d*(.75+.65*exp(-r*r*22.)),all_,k), un=mix(d,.46,k)*.0055;
 // a wave of light runs along the arrow; the word stays as it is
 vec2 a=vU-vec2(vS.z>.5&&vS.z<1.5?53.:1.,1.); float s=vS.z<.5?17.-a.x:vS.z<1.5?a.x:17.-a.y; bool ar=a.x>-1.&&a.x<18.5; float t=fract(uCam.w*1.15-s/18.); if(ar) m*=.50+.95*exp(-t*3.2); else m*=.80;
 float D=distance(vP.xz,uCam.xz); vec3 e=(vec3(.016,1.02,.120)*m*vS.w*1.55+vec3(.75,1.,.80)*un*(whole(lightFlat(vP.xz,0.)).g*1.4+.02))*exp(-D*uTone.w)*(1.-smoothstep(45.,60.,D));
 ${m?'':'e*=uTone.x; e=(e*(2.51*e+.055))/(e*(2.43*e+.59)+.14); e=pow(clamp(e,0.,1.),vec3(1./2.2)); e=mix(e,vec3(dot(e,vec3(.33,.57,.10))*.8),uSea.z); '}o=vec4(e,0.); }`;
// inside a locker: a steel door a hand's breadth before the eyes, with slots stamped into it. worked out for every point of the picture, so that the near edges are soft, as they are for an eye that looks past them, and the lamps outside throw their light through the slots
export const LOCK_VS = `#version 300 es
out vec2 vQ; void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); vQ=p; gl_Position=vec4(p,0.,1.); }`;
export const LOCK_FS = HEAD+PIC+`
uniform vec4 uBox, uFr; uniform vec3 uR, uU, uF; uniform vec4 uLp[4], uLa[4], uLc[4]; in vec2 vQ; out vec4 o; // where the locker stands, its turn | place before the door, how much light somebody takes away | lamps: place and how much of it arrives, axis and flicker, colour
const float X=.318, BACK=-.242, DOOR=.238, TOP=1.862, MID=1.562, STEP=.050, OPEN=.0165, WIDE=.176;
const vec3 PAINT=vec3(.150,.178,.165);
float line(vec2 p, vec2 a, vec2 b){ vec2 d=b-a; return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.)); }
// how far a point of the door is from the edge of the nearest slot; k: which one
float slot(vec2 q, out float mid){ float k=clamp(floor((q.y-MID)/STEP+.5),-3.,3.); mid=MID+k*STEP; const float r=.011; vec2 d=vec2(abs(q.x)-WIDE+r,abs(q.y-mid)-OPEN+r); return length(max(d,0.))+min(max(d.x,d.y),0.)-r; }
// light of the lamps on a point inside, through the slots
vec3 through(vec3 p, vec3 n){ vec3 s=vec3(0.); for(int k=0;k<4;k++){ if(uLp[k].w<.002) continue; vec3 l=uLp[k].xyz-p; if(l.z<.01) continue; float d2=dot(l,l), c=dot(n,l)*inversesqrt(d2); if(c<=0.) continue; float u=(DOOR-p.z)/l.z; vec3 q=p+l*u; float m, w=length(q-p), b=.0016+.010*w, e=slot(q.xy,m); float v=smoothstep(b,-b,e+.0035)*smoothstep(-b,b,m+OPEN-.008-q.y-l.y/l.z*.015); s+=uLc[k].rgb*(uLa[k].w>.5?uTone.y:1.)*(uLp[k].w*uLc[k].w/d2*c*v); } return s; }
void main(){ vec3 d=uF+uR*vQ.x+uU*vQ.y; float c=uBox.z, s=uBox.w; vec2 q=uCam.xz-uBox.xy; vec3 O=vec3(c*q.x-s*q.y,uCam.y,s*q.x+c*q.y), D=vec3(c*d.x-s*d.z,d.y,s*d.x+c*d.z);
 vec3 t3=vec3(((D.x>0.?X:-X)-O.x)/D.x,((D.y>0.?TOP:.045)-O.y)/D.y,((D.z>0.?DOOR:BACK)-O.z)/D.z); float t=min(t3.x,min(t3.y,t3.z)); vec3 P=O+D*t; bool door=t==t3.z&&D.z>0.; vec3 N=t==t3.x?vec3(-sign(D.x),0.,0.):t==t3.y?vec3(0.,-sign(D.y),0.):vec3(0.,0.,-sign(D.z));
 // what the room outside gives: from above, thrown back by the floor
 vec3 up=whole(lightFlat(uFr.xy,0.))*1.35*uFr.z, dn=whole(lightFlat(uFr.xy,1.))*uFr.z; vec2 w=abs(N.x)>.5?P.zy:abs(N.y)>.5?P.xz:P.xy; float g1=texture(tCol,vec3(w*1.7+.31,3.)).g, g2=texture(tCol,vec3(w*.45+.7,4.)).g, g3=texture(tCol,vec3(w*5.1,4.)).g;
 vec3 a=PAINT*mix(.62,1.18,g1)*mix(.80,1.12,g2); float rust=smoothstep(.62,.80,g2*.62+g3*.40+.10*smoothstep(1.35,1.0,P.y)); a=mix(a,vec3(.115,.050,.022)*(.6+.8*g3),rust*.85); a*=1.-.22*smoothstep(.50,.66,g3)*(1.-rust);
 float near=exp(-sqr((P.y-MID)/.23)), al=1.; vec3 E=(up*.6+dn*1.6)*(.052+.062*near)+vec3(.00035); 
 if(door){ float m, e=slot(P.xy,m), b=.0030; al=smoothstep(-b,b,e); // open where there is a slot; the sheet is bent outwards above it and hangs over the upper part
   float yl=m+OPEN, u=(yl-P.y)/max(D.y*.0+1.,1.); vec2 r=D.yz/D.z; float yo=P.y+r.x*.016, hood=smoothstep(-b*.8,b*.8,yo-(yl-.0095)); 
   // where the ray meets that bent piece: lit by the floor outside
   float h=clamp((P.y+r.x*.008-(yl-.0095))/.0095,0.,1.); vec3 Hc=a*(dn*1.1+up*.30)*(.22+.78*(1.-h)); 
   float lip=exp(-max(e,0.)/.0024)*smoothstep(m+.002,m-.006,P.y), edge=exp(-max(e,0.)/.0035)*smoothstep(m-.002,m+.006,P.y); vec3 body=a*E*(1.-.45*exp(-max(e-.004,0.)/.007))+a*up*lip*1.25+a*dn*edge*.40;
   // somebody has counted something in here
   float sc=9.; for(int i=0;i<13;i++){ float f=float(i), gq=floor(f/5.), x=.292-mod(f,5.)*.0125, y=1.602-gq*.052; if(mod(f,5.)<3.5) sc=min(sc,line(P.xy,vec2(x+.0018*sin(f*7.),y+.002*sin(f*3.1)),vec2(x-.0022*cos(f*5.),y+.034+.003*sin(f*4.7)))); else sc=min(sc,line(P.xy,vec2(.299,y+.004),vec2(.246,y+.029))); } body=mix(body,vec3(.36,.36,.34)*E*1.25,(1.-smoothstep(.0004,.0017,sc))*(.35+.65*g3));
   vec3 col=mix(Hc,body,al); float cover=max(al,hood); o=vec4(col,cover); a=col; al=cover; }
 else { E+=through(P,N)*.95; // the light of the lamps lies in stripes on the sheet at the side
   float corner=smoothstep(0.,.05,min(min(X-abs(P.x)+(abs(N.x)>.5?1.:0.),TOP-P.y+(abs(N.y)>.5?1.:0.)),DOOR-P.z+(abs(N.z)>.5?1.:0.))); a*=E*(.45+.55*corner); float seam=abs(N.x)>.5?abs(P.z-.205):1.; a*=1.-.6*(1.-smoothstep(.0008,.0030,seam)); }
 // a broom stands in the corner, much too near to be sharp
 for(int i=0;i<2;i++){ vec3 S=i==0?vec3(-.212,.182,.0125):vec3(-.268,.150,.0095); vec2 v=normalize(D.xz), f=S.xy-O.xz; float k=dot(f,v), x=f.x*v.y-f.y*v.x; if(k<.02) continue; float cv=smoothstep(S.z+.0032,S.z-.0032,abs(x)); if(cv<.003) continue; float y=O.y+D.y*k/length(D.xz); vec2 nn=normalize(-v*sqrt(max(1.-x*x/(S.z*S.z),.05))+vec2(-v.y,v.x)*x/S.z); vec3 p=vec3(S.x+nn.x*S.z,y,S.y+nn.y*S.z), n=vec3(nn.x,0.,nn.y); float gr=texture(tCol,vec3(vec2(x*9.,y*.35)+S.xy,3.)).g; vec3 wood=(i==0?vec3(.29,.205,.115):vec3(.16,.17,.18))*mix(.7,1.15,gr); vec3 L=wood*((up*.6+dn*1.6)*(.034+.060*exp(-sqr((y-MID)/.23)))*(.55+.45*nn.y)+through(p,n)); a=mix(a,L,cv/max(1.-(1.-cv)*(1.-al),.001)); al=1.-(1.-cv)*(1.-al); }
 vec3 P3=uCam.xyz+d*t; if(OFF(1)) a=vec3(.02); vec3 col=photo(a,P3); o=vec4(col,1.-pow(1.-clamp(al,0.,1.),.50)); }`;
export const LENS_VS = (ta)=>`#version 300 es
precision highp float; uniform highp sampler2D tScene, tDep; uniform vec4 uBlur; uniform vec2 uZ, uPart; out vec2 vQ; flat out float vFoc;
void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); vQ=p; gl_Position=vec4(p,0.,1.); vFoc=0.; if(uBlur.x>0.){ float s=0.; for(int i=0;i<15;i++){ vec2 u=vec2(.5)+vec2(float(i%5)-2.,float(i/5)-1.)*vec2(.045,.03); ${ta?'s+=(uZ.y-textureLod(tDep,u*uPart,0.).r)/uZ.x;':'float a=textureLod(tScene,u,0.).a; s+=(1.-a)/max(3.*a,.01);'} } vFoc=s/15.; } }`;
export const LENS_FS = (ta)=>`#version 300 es
precision highp float; precision highp int; uniform highp sampler2D tScene, tDep; uniform vec2 uZ, uPart; uniform vec4 uSz, uLens, uBlur, uLook; uniform mat4 uPrev; uniform vec3 uEye, uR, uU, uF; in vec2 vQ; flat in float vFoc; out vec4 o; // size | bend, colour shift, corners, grain | focus, motion, sharpen, samples | style, time, seed
float sqr(float x){ return x*x; }
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031+uLook.z); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float dist(float a, vec2 u){ return ${ta?'uZ.x/(uZ.y-textureLod(tDep,clamp(u,0.,1.)*uPart,0.).r)':'3.*a/max(1.-a,.004)'}; }
float coc(float d){ return min(abs(1./max(d,.12)-vFoc)*uBlur.x*uSz.y,uSz.y*.014); }
void main(){ float as=uSz.x*uSz.w, rc=as*as+1.; vec2 a2=vQ*vec2(as,1.); float r2=dot(a2,a2); vec2 q=vQ*(1.+uLens.x*r2)/(1.+uLens.x*rc), uv=q*.5+.5; float h=hash(gl_FragCoord.xy); int style=int(uLook.x); vec3 c;
 if(style==3){ // old tape: few lines, wandering, colour lags behind brightness
  float H=400., T=floor(uLook.y*25.), y=floor(uv.y*H), roll=fract(uLook.y*.11), near=exp(-sqr((uv.y-1.1+roll*1.2)*26.)); float j=(hash(vec2(y,T))-.5)*(.0016+near*.022); vec2 p=vec2(uv.x+j,(y+.5+smoothstep(.2,.8,fract(uv.y*H))-.5)/H); float s=.0032/as; vec3 k=texture(tScene,p).rgb*.4+texture(tScene,p-vec2(s,0.)).rgb*.3+texture(tScene,p+vec2(s,0.)).rgb*.3; float Y=dot(k,vec3(.3,.59,.11)); vec3 m=vec3(0.); for(int i=0;i<6;i++) m+=texture(tScene,p-vec2((float(i)*.006-.004)/as,0.)).rgb; m/=6.; m-=dot(m,vec3(.3,.59,.11)); c=vec3(Y)+m*1.15; c=c*vec3(.90,.86,.90)+vec3(.040,.042,.055); c+=(hash(vec2(floor(gl_FragCoord.x/3.),y)+T)-.5)*(.070+near*.22); c*=.93+.07*cos(6.2831853*uv.y*H); }
 else { vec4 m=texture(tScene,uv); c=m.rgb; int N=int(uBlur.w); if(N>1){ float d=dist(m.a,uv), cc=uBlur.x>0.?coc(d):0.; vec2 vel=vec2(0.), rad=vQ*uLens.y*r2/rc*uSz.zw; if(uBlur.y>0.){ vec4 p=uPrev*vec4(uEye+${ta?'':'normalize'}(uF+uR*q.x+uU*q.y)*d,1.); vel=(uv-(p.xy/p.w*.5+.5))*uBlur.y; float L=length(vel*uSz.xy); vel*=L<.6?0.:min(1.,uSz.y*.04/L); }
   vec3 s=vec3(0.), k=vec3(1e-4); for(int i=0;i<N;i++){ float f=float(i), t=(f+.5)/float(N), an=f*2.399963+h*6.2831853, rr=sqrt(fract(f*.618034+h))*cc; vec2 u=uv+vec2(cos(an),sin(an))*rr*uSz.zw+vel*(fract(f*.7548777+h)-.5)+rad*(t*2.-1.); vec4 x=textureLod(tScene,u,0.); float dx=dist(x.a,u), w=(uBlur.x<=0.||dx>=d-.08)?1.:clamp(coc(dx)-rr+1.,0.,1.); vec3 g=uLens.y>0.?vec3(clamp(2.*t-.6,0.,1.),1.-abs(2.*t-1.),clamp(1.4-2.*t,0.,1.)):vec3(1.); s+=x.rgb*g*w; k+=g*w; } c=s/k; }
  if(uBlur.z>0.){ vec2 e=uSz.zw*1.3; vec3 b=(texture(tScene,uv+vec2(e.x,0.)).rgb+texture(tScene,uv-vec2(e.x,0.)).rgb+texture(tScene,uv+vec2(0.,e.y)).rgb+texture(tScene,uv-vec2(0.,e.y)).rgb)*.25; c+=clamp((m.rgb-b)*uBlur.z,-.14,.14); }
  if(style==1){ c=pow(max(c,0.),vec3(.76)); float Y=dot(c,vec3(.3,.59,.11)); c=mix(vec3(Y),c,1.22)*vec3(1.01,1.,.985); }
  if(style==2){ float Y=dot(c,vec3(.3,.59,.11)); c=mix(vec3(Y),c,.74)*vec3(.95,1.02,1.); c=mix(c,smoothstep(0.,1.,c),.45)*1.12; } }
 vec2 v=vQ*.5; c*=1.-min(dot(v,v)*.42*uLens.z,1.); if(style==2) c*=1.-smoothstep(.80,1.12,sqrt(r2/rc))*.85; float L=dot(c,vec3(.3,.6,.1)), g=h+hash(gl_FragCoord.xy+71.)-1.; o=vec4(c+g*mix(.050,.018,smoothstep(0.,.5,L))*uLens.w,1.); }`;
// ---------- several pictures become one. every new one was drawn a little beside the last: its points are put where they belong on a finer sheet
export const MIX_VS = `#version 300 es
out vec2 vQ; void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); vQ=p; gl_Position=vec4(p,0.,1.); }`;
export const MIX_FS = (fig)=>`#version 300 es
precision highp float; precision highp int; uniform highp sampler2D tScene, tPast, tVel; uniform vec4 uIn, uOut, uJ; uniform mat4 uWas; in vec2 vQ; out vec4 o; // points drawn, 1/sheet | points shown, 1/that | how far beside, share of the new picture at least, only the new one | the camera of the last picture
// the old sheet, read sharply with five looks
vec4 past(vec2 u){ vec2 p=u*uOut.xy, c=floor(p-.5)+.5, f=p-c, w0=f*(-.5+f*(1.-.5*f)), w1=1.+f*f*(-2.5+1.5*f), w2=f*(.5+f*(2.-1.5*f)), w3=f*f*(-.5+.5*f), w=w1+w2; vec2 t0=(c-1.)*uOut.zw, t3=(c+2.)*uOut.zw, t=(c+w2/w)*uOut.zw; float a=w.x*w0.y, b=w0.x*w.y, d=w.x*w.y, e=w3.x*w.y, g=w.x*w3.y; vec4 m=textureLod(tPast,t,0.); return vec4((textureLod(tPast,vec2(t.x,t0.y),0.).rgb*a+textureLod(tPast,vec2(t0.x,t.y),0.).rgb*b+m.rgb*d+textureLod(tPast,vec2(t3.x,t.y),0.).rgb*e+textureLod(tPast,vec2(t.x,t3.y),0.).rgb*g)/(a+b+d+e+g),m.a); }
void main(){ vec2 p=(vQ*.5+.5)*uIn.xy+uJ.xy, c=clamp(floor(p),vec2(1.),uIn.xy-2.)+.5, d=c-p, q=c*uIn.zw; vec4 m=textureLod(tScene,q,0.); if(uJ.w>.5){ o=vec4(m.rgb,m.a<.002?0.:1.); return; }
 vec4 r=textureLodOffset(tScene,q,0.,ivec2(1,0)), l=textureLodOffset(tScene,q,0.,ivec2(-1,0)), u=textureLodOffset(tScene,q,0.,ivec2(0,1)), b=textureLodOffset(tScene,q,0.,ivec2(0,-1));
 vec3 lo=min(m.rgb,min(min(r.rgb,l.rgb),min(u.rgb,b.rgb))), hi=max(m.rgb,max(max(r.rgb,l.rgb),max(u.rgb,b.rgb))), e=(hi-lo)*.12+.004; lo-=e; hi+=e;
 // the nearest thing among the five says where this place was in the last picture. figures are marked with nothing at all: they say themselves where they were
 vec4 a=vec4(r.a,l.a,u.a,b.a); vec2 s=vec2(0.); float n=m.a; if(a.x<n){ n=a.x; s=vec2(1.,0.); } if(a.y<n){ n=a.y; s=vec2(-1.,0.); } if(a.z<n){ n=a.z; s=vec2(0.,1.); } if(a.w<n){ n=a.w; s=vec2(0.,-1.); }
 float D=n/max(1.-n,.003); vec4 w=uWas*vec4(vQ*D,D,1.); vec2 v=w.xy/w.w*.5+.5; ${fig?'bool who=n<.002, lost=false; if(who){ vec2 z=textureLod(tVel,q+s*uIn.zw,0.).xy; lost=z.x>4.; v=vQ*.5+.5+(lost?vec2(0.):z); } ':''}vec2 g=d*uOut.xy/uIn.xy, f=abs(v-.5), k2=abs(d); bool out_=max(f.x,f.y)>.5;
 float k=max(.025+.105*exp2(-1.5*dot(g,g)),uJ.z);
 vec3 soft=m.rgb*(1.-k2.x-k2.y)+(d.x<0.?r.rgb:l.rgb)*k2.x+(d.y<0.?u.rgb:b.rgb)*k2.y, now=mix(m.rgb,soft,clamp(k*2.2-.3,0.,1.)); vec4 O=out_?vec4(now,1.):past(v); vec3 h=O.rgb, hc=clamp(h,lo,hi);
${fig?` // where somebody has just been, or an arm has just come from, there is nothing old to lean on: the new points are read softly, without steps at the edges
 float mv=out_?1.:who?max(smoothstep(.025,.10,distance(h,hc)),uJ.z):O.a<.6?1.:0.; if(mv>.02){ vec2 F=-d, A=.5*(.5-F)*(.5-F), B=.5*(.5+F)*(.5+F), M=(.75-F*F)*.5, G1=A+M, G2=B+M, t1=(c-A/G1)*uIn.zw, t2=(c+B/G2)*uIn.zw; vec3 sp=(textureLod(tScene,t1,0.).rgb*G1.x+textureLod(tScene,vec2(t2.x,t1.y),0.).rgb*G2.x)*G1.y+(textureLod(tScene,vec2(t1.x,t2.y),0.).rgb*G1.x+textureLod(tScene,t2,0.).rgb*G2.x)*G2.y; now=mix(now,sp,mv); } if(who) k=max(k,lost?mix(.20,.62,mv):mix(.075,.34,mv)); else if(mv>.5) k=max(k,.75);
`:''} if(out_) k=1.; o=vec4(mix(hc,now,k),${fig?'who?0.:1.':'1.'}); }`;
// shown: a little sharper, darker towards the corners, with the grain of a night photo
export const SHOW_FS = `#version 300 es
precision highp float; uniform highp sampler2D tScene; uniform vec4 uOut, uHow; in vec2 vQ; out vec4 o; float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031+uHow.w); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec2 u=vQ*.5+.5; vec3 c=textureLod(tScene,u,0.).rgb; if(uHow.x>0.){ vec2 e=uOut.zw; vec3 b=(textureLod(tScene,u+e*.75,0.).rgb+textureLod(tScene,u-e*.75,0.).rgb)*.5; c+=clamp((c-b)*uHow.x*1.6,-.09,.09); }
 vec2 v=vQ*.5; c*=1.-dot(v,v)*.42*uHow.y; float L=dot(c,vec3(.3,.6,.1)), g=hash(gl_FragCoord.xy)+hash(gl_FragCoord.xy+71.)-1.; o=vec4(c+g*mix(.050,.018,smoothstep(0.,.5,L))*uHow.z,1.); }`;
// a picture drawn with fewer points still looks up its photos as finely as it will be shown
const finest=src=>{ const T=['tCol','tNor','tOb','tObN','tMon','tMoN','tFab','tPl','tR0','tR1','tR2']; let out='',i=0; for(;;){ const a=src.indexOf('texture(',i); if(a<0) return out+src.slice(i); let k=a+8,deep=0,commas=0; for(;;k++){ const c=src[k]; if(c==='(') deep++; else if(c===')'){ if(!deep) break; deep--; } else if(c===','&&!deep) commas++; } const name=src.slice(a+8,src.indexOf(',',a)); const body=src.slice(a+8,k); out+=src.slice(i,a)+'texture('+(commas===1&&T.includes(name)?finest(body)+',uSea.y)':finest(body)+')'); i=k+1; } };
export const finer=src=>finest(src).replace('\n','\n#define TA_\n'), ringed=src=>src.replace('\n','\n#define RING_\n');
// the hand that holds the telephone. drawn on a sheet of its own, sharp and in front of everything
// the light at this place from six sides is worked out once in every picture, in six points; the hand then only looks it up
export const ROUND_VS = `#version 300 es
void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); gl_Position=vec4(p,0.,1.); }`;
export const ROUND_FS = HEAD+PIC+LIT+`uniform vec3 uAt; out vec4 o; void main(){ int i=int(gl_FragCoord.x); vec3 n=vec3(0.); float s=(i&1)==0?1.:-1.; if(i<2) n.x=s; else if(i<4) n.y=s; else n.z=s; vec4 l=mix(lit(uAt,n),lit(uAt,vec3(0.,1.,0.))*.40+lit(uAt,vec3(0.,-1.,0.))*.35,.62); o=vec4(sqrt(clamp(whole(l)*uTone.x/16.,0.,1.)),1.); }`;
export const HAND_VS = HEAD+`layout(location=0) in vec3 aP; layout(location=1) in vec2 aU; layout(location=2) in vec4 aN; uniform mat4 uHm; uniform mat3 uAx; uniform vec4 uFo; uniform sampler2D tVel; out vec3 vM, vK, vP, vN, vE; out vec2 vU;
vec3 six(int i){ vec3 c=texelFetch(tVel,ivec2(i,0),0).rgb; return c*c*16./uTone.x; }
void main(){ vec4 v=uHm*vec4(aP,1.); vM=aP; vK=aN.xyz; vU=aU; vP=uCam.xyz+uAx*v.xyz; vN=uAx*(mat3(uHm)*aN.xyz); vec3 n=normalize(vN), k=n*n; vE=six(n.x>0.?0:1)*k.x+six(n.y>0.?2:3)*k.y+six(n.z>0.?4:5)*k.z; gl_Position=vec4(v.x*uFo.x,v.y*uFo.y,-v.z*1.0408-.0408,-v.z); }`;
export const HAND_FS = HEAD+PIC+LOOK+`
uniform sampler2D tHa, tHn, tHs; uniform vec4 uGlow, uRect; uniform vec2 uPl; in vec3 vM, vK, vP, vN, vE; in vec2 vU; out vec4 o; // light of the telephone's own picture, how much it is on | where that picture is on the model: corners, and its depth
vec3 film(vec3 c){ c=(c*(2.51*c+.055))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.2)); return mix(c,c*c*(3.-2.*c),.18); }
void main(){ vec3 a=texture(tHa,vU).rgb; a*=a; vec4 b=texture(tHn,vU); vec3 N=normalize(vN), V=normalize(uCam.xyz-vP), Ng=N; if(dot(N,V)<0.) N=-N; float skin=smoothstep(.02,.12,a.r-a.b), nm=0.;
 { vec2 q=(b.xy*2.-1.)*vec2(1.,-1.); vec3 px=dFdx(vP),py=dFdy(vP); vec2 ux=dFdx(vU),uy=dFdy(vU); vec3 qx=cross(py,N),qy=cross(N,px), T=qx*ux.x+qy*uy.x, B=qx*ux.y+qy*uy.y; float iv=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20)); vec3 n2=(T*q.x+B*q.y)*iv*1.25; N=normalize(n2+N*sqrt(max(1.-dot(q,q),.02))); nm=dot(n2,V); }
 vec3 E=vE*clamp(1.+(N.y-Ng.y)*.8,.3,1.8); // own torch: what comes back from the place it shines at
 vec3 fw=uTdir.xyz; E+=vec3(1.,.96,.88)*uTor.w*.0016*(.55+.45*dot(N,fw))*(.7+.3*N.y);
 // the lit glass throws its light on the thumb and the finger tips
 float z0=uPl.x+uPl.y*vM.y; vec3 r=vec3(clamp(vM.xy,uRect.xy+.004,uRect.zw-.004)-vM.xy,z0-vM.z); float d2=dot(r,r), h=vM.z-z0; vec3 L=r*inversesqrt(d2+1e-9), nk=normalize(vK); float g=max(dot(nk,L)*.8+.2,0.)*smoothstep(-.004,.010,h)/(1.+d2*2200.); vec3 G=uGlow.rgb*g*1.7+uGlow.rgb*.045*(.5+.5*nk.z)*smoothstep(-.012,.0,h);
 float ro=clamp(b.b,.25,1.), nv=max(dot(N,V),.03), F=(.035+.96*pow(max(1.-nv,0.),5.))*(1.-ro); vec3 warm=mix(vec3(1.),vec3(1.06,.97,.93),skin);
 vec3 c=a*warm*(E+hazard(vP,N)); vec3 ex=dFdx(N), ey=dFdy(N); float sp=min(1.-ro,.62)*(1.-smoothstep(.02,.30,dot(ex,ex)+dot(ey,ey))); c+=min(F*env(vP,reflect(-V,N),sp,1.,0)*mix(.8,.24,skin),a*E*1.1+.02/uTone.x); c=film(c*uTone.x+a*warm*G);
 // the glass
 vec2 sq=(vM.xy-uRect.xy)/(uRect.zw-uRect.xy); sq.y=1.-sq.y; vec2 sz=vec2(textureSize(tHs,0)), sx=dFdx(sq)*sz, sy=dFdy(sq)*sz; float lod=max(0.,.5*log2(max(dot(sx,sx),dot(sy,sy)))-.4);
 vec2 m=(uRect.xy+uRect.zw)*.5, s=(uRect.zw-uRect.xy)*.5-.0078, e2=abs(vM.xy-m)-s; float e=length(max(e2,0.))+min(max(e2.x,e2.y),0.)-.0078, w=max(fwidth(e),1e-6), k=smoothstep(w,-w,e)*step(abs(h),.003)*step(.6,nk.z);
 if(k>.001){ vec3 t=textureLod(tHs,sq,lod).rgb; vec3 n=normalize(vN); float f=.04+.96*pow(1.-clamp(dot(n,V),0.,1.),5.); vec3 R=env(vP,reflect(-V,n),.985,1.,0)*f; c=mix(c,t*uGlow.a*.96+film(R*uTone.x)*(1.-.96*uGlow.a),k); }
 o=vec4(c,1.); }`;
// that sheet laid over the finished picture, with the same grain and the same dark corners
export const OVER_VS = `#version 300 es
uniform vec4 uAt; void main(){ vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1); gl_Position=vec4(mix(uAt.xy,uAt.zw,p),0.,1.); }`;
export const OVER_FS = `#version 300 es
precision highp float; uniform sampler2D tHs; uniform vec4 uOv; uniform vec4 uSz; out vec4 o; // where the sheet begins across, grain, dark corners | size of the picture, seed, how grey
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031+uSz.z); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec4 t=texelFetch(tHs,ivec2(gl_FragCoord.xy-vec2(uOv.x,0.)),0); if(t.a<.004) discard; vec2 v=gl_FragCoord.xy/uSz.xy-.5; vec3 c=t.rgb/t.a; if(uSz.w>.004){ float y=dot(c,vec3(.33,.57,.10))*.72; y=mix(y,y*y*(3.-2.*y),.55); c=mix(c,vec3(1.,.993,.968)*y,uSz.w); } c*=1.-dot(v,v)*.42*uOv.z; float L=dot(c,vec3(.3,.6,.1)), g=hash(gl_FragCoord.xy)+hash(gl_FragCoord.xy+71.)-1.; c+=g*mix(.050,.018,smoothstep(0.,.5,L))*uOv.y; o=vec4(c*t.a,t.a); }`;
// breath in the cold: small clouds, thin at the edges, bright where the torch goes through them
export const BREATH_VS = HEAD+`layout(location=0) in vec4 iA; layout(location=1) in vec4 iB; uniform mat3 uAx; out vec2 vQ; out vec3 vP; flat out vec4 vB; flat out vec3 vE; void main(){ vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; vQ=q; vB=iB; vP=iA.xyz+(uAx[0]*q.x+uAx[1]*q.y)*iA.w; vec4 l=lightFlat(uCam.xz,0.)*.50+lightFlat(uCam.xz,1.)*.42; vE=l.rgb+l.a*uTone.y+vec3(.0011,.0012,.0011); gl_Position=uVP*vec4(vP,1.); }`;
export const BREATH_FS = HEAD+PIC+`in vec2 vQ; in vec3 vP; flat in vec4 vB; flat in vec3 vE; out vec4 o; // how thick, its number, how old, turn
float ns(vec2 p){ vec2 i=floor(p), f=p-i; f=f*f*(3.-2.*f); vec4 h=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1.,0.),vec2(127.1,311.7)),dot(i+vec2(0.,1.),vec2(127.1,311.7)),dot(i+1.,vec2(127.1,311.7))))*43758.5453); return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y); }
void main(){ float r=dot(vQ,vQ); if(r>1.) discard; float c=cos(vB.w), s=sin(vB.w); vec2 q=mat2(c,s,-s,c)*vQ*1.5+vB.y; q+=.55*vec2(ns(q*1.3+vB.z),ns(q*1.3+7.-vB.z)); float n=ns(q*1.5+vec2(0.,vB.z*.7))*.56+ns(q*3.7-vB.z*.5)*.29+ns(q*8.3)*.15; float k=(1.-r); k*=k; float w=smoothstep(.38,.74,n+.10*k); float al=min(vB.x*k*w*w*3.1,.7); if(al<.003) discard;
 vec3 l=uTor.xyz-vP; float d2=dot(l,l), co=dot(-l,uTdir.xyz)*inversesqrt(d2); vec3 T=vec3(1.,.985,.93)*uTor.w*(smoothstep(.62,.99,co)*.30+smoothstep(.95,.99,co)*.45)/(d2*.42+2.2); vec3 E=vE*1.5+T*.16+vec3(.0010); if(uBm.w>.01) E+=beam(vP,normalize(uBm.xyz-vP))*.5; o=vec4(photo(vec3(.92,.95,1.)*E,vP),al); }`;
