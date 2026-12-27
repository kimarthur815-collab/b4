// a small sculptor: smooth solids, one soft lamp, seen without perspective. every picture is one function `map`
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;} V; typedef struct{float d;int m;} R;
static inline V v(float x,float y,float z){V a={x,y,z};return a;} static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);} static inline V mul(V a,float k){return v(a.x*k,a.y*k,a.z*k);} static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline float len(V a){return sqrtf(dot(a,a));} static inline V nrm(V a){float l=len(a);return l>1e-9f?mul(a,1/l):a;} static inline V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} static inline V mix3(V a,V b,float k){return add(a,mul(sub(b,a),k));}
static inline float mn(float a,float b){return a<b?a:b;} static inline float mx(float a,float b){return a>b?a:b;} static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float ss(float a,float b,float x){float t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
#define DG .01745329f
static inline V ry(V p,float a){float c=cosf(a*DG),s=sinf(a*DG);return v(c*p.x+s*p.z,p.y,-s*p.x+c*p.z);} static inline V rx(V p,float a){float c=cosf(a*DG),s=sinf(a*DG);return v(p.x,c*p.y-s*p.z,s*p.y+c*p.z);} static inline V rz(V p,float a){float c=cosf(a*DG),s=sinf(a*DG);return v(c*p.x-s*p.y,s*p.x+c*p.y,p.z);}
// smooth union: k is how wide the seam is
static inline float sm(float a,float b,float k){float h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;} static inline float smx(float a,float b,float k){return -sm(-a,-b,k);}
static inline float ball(V p,V c,float r){return len(sub(p,c))-r;}
static inline float cap(V p,V a,V b,float r){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,h)))-r;}
// a limb: thick at one end, thin at the other
static inline float limb(V p,V a,V b,float r1,float r2){V ba=sub(b,a);float l2=dot(ba,ba),rr=r1-r2,a2=l2-rr*rr,il2=1/l2;V pa=sub(p,a);float y=dot(pa,ba),z=y-l2;V q=sub(mul(pa,l2),mul(ba,y));float x2=dot(q,q),y2=y*y*l2,z2=z*z*l2,k=(rr>0?1:-1)*rr*rr*x2;if((z>0?1:-1)*a2*z2>k)return sqrtf(x2+z2)*il2-r2;if((y>0?1:-1)*a2*y2<k)return sqrtf(x2+y2)*il2-r1;return(sqrtf(x2*a2*il2)+y*rr)*il2-r1;}
static inline float egg(V p,V c,V r){V q=sub(p,c);float k0=len(v(q.x/r.x,q.y/r.y,q.z/r.z)),k1=len(v(q.x/(r.x*r.x),q.y/(r.y*r.y),q.z/(r.z*r.z)));return k1<1e-6f?-mn(r.x,mn(r.y,r.z)):k0*(k0-1)/k1;}
static inline float box(V p,V b,float r){V q=v(fabsf(p.x)-b.x+r,fabsf(p.y)-b.y+r,fabsf(p.z)-b.z+r);return len(v(mx(q.x,0),mx(q.y,0),mx(q.z,0)))+mn(mx(q.x,mx(q.y,q.z)),0)-r;}
static inline float cyl(V p,V a,V b,float r,float e){V ba=sub(b,a);float L=len(ba);V n=mul(ba,1/L),pa=sub(p,a);float h=dot(pa,n);float x=len(sub(pa,mul(n,h)))-r+e,y=fabsf(h-L*.5f)-L*.5f+e;return mn(mx(x,y),0)+sqrtf(mx(x,0)*mx(x,0)+mx(y,0)*mx(y,0))-e;}
static inline R un(R a,R b){return a.d<b.d?a:b;} static inline R r(float d,int m){R q={d,m};return q;}
// ---------- the man that everybody is: a ball for a head, no face. angles in degrees, forward is +x, his sides are z
typedef struct{V at;float yaw,lean,tilt;float hl,kl,al,hr,kr,ar;float sl,ol,el,sr,or_,er;float wide,nod,turn,fl,fr;float fat;} Man;
typedef struct{V pel,che,nk,hd,hL,kL,aL,tL,hR,kR,aR,tR,sL,eL,wL,sR,eR,wR;} Jo;
static V dirS(float a,float o,float z){V d=v(sinf(a*DG),-cosf(a*DG),0);float s=sinf(o*DG),c=cosf(o*DG);return v(d.x*c,d.y*c,s*z);}
static Jo joints(Man m){ Jo j; float f=m.fat?m.fat:1; V up=nrm(v(sinf(m.lean*DG),cosf(m.lean*DG),sinf(m.tilt*DG)*.6f)); V P=v(0,0,0); j.pel=P; j.che=add(P,mul(up,.40f)); j.nk=add(P,mul(up,.56f)); V hd=nrm(v(sinf((m.lean*.6f+m.nod)*DG),cosf((m.lean*.6f+m.nod)*DG),sinf(m.turn*DG)*.35f+up.z)); j.hd=add(j.nk,mul(hd,.185f));
 j.hL=add(P,v(0,-.04f,.095f*f)); j.hR=add(P,v(0,-.04f,-.095f*f)); j.kL=add(j.hL,mul(dirS(m.hl,m.al,1),.43f)); j.aL=add(j.kL,mul(dirS(m.hl-m.kl,m.al*.5f,1),.42f)); j.kR=add(j.hR,mul(dirS(m.hr,m.ar,-1),.43f)); j.aR=add(j.kR,mul(dirS(m.hr-m.kr,m.ar*.5f,-1),.42f)); j.tL=add(j.aL,mul(v(cosf(m.fl*DG),sinf(m.fl*DG),.12f),.17f)); j.tR=add(j.aR,mul(v(cosf(m.fr*DG),sinf(m.fr*DG),-.12f),.17f));
 float w=m.wide?m.wide:.215f; V sc=add(P,mul(up,.475f)); j.sL=add(sc,v(0,0,w)); j.sR=add(sc,v(0,0,-w)); j.eL=add(j.sL,mul(dirS(m.sl,m.ol,1),.29f)); j.wL=add(j.eL,mul(dirS(m.sl+m.el,m.ol*.35f,1),.27f)); j.eR=add(j.sR,mul(dirS(m.sr,m.or_,-1),.29f)); j.wR=add(j.eR,mul(dirS(m.sr+m.er,m.or_*.35f,-1),.27f));
 float lo=mn(j.aL.y,j.aR.y); lo=mn(lo,mn(j.tL.y,j.tR.y)); float h=m.at.y-lo+.055f; V*J=(V*)&j; for(int i=0;i<(int)(sizeof(Jo)/sizeof(V));i++){ J[i].y+=h; J[i]=ry(J[i],m.yaw); J[i].x+=m.at.x; J[i].z+=m.at.z; } return j; }
static float body(V p,const Jo*j,float f){ V s=nrm(sub(j->sL,j->sR)); float t=1e9; V a=mul(s,.055f*f); t=mn(limb(p,add(j->pel,a),add(j->che,mul(a,1.25f)),.128f*f,.150f*f),limb(p,sub(j->pel,a),sub(j->che,mul(a,1.25f)),.128f*f,.150f*f)); t=sm(t,cap(p,add(j->pel,mul(s,.02f)),j->che,.135f*f),.05f); t=sm(t,cap(p,j->sL,j->sR,.086f*f),.09f);
 float aL=sm(limb(p,j->sL,j->eL,.079f*f,.064f*f),limb(p,j->eL,j->wL,.064f*f,.052f*f),.02f), aR=sm(limb(p,j->sR,j->eR,.079f*f,.064f*f),limb(p,j->eR,j->wR,.064f*f,.052f*f),.02f); aL=sm(aL,ball(p,add(j->wL,mul(nrm(sub(j->wL,j->eL)),.045f)),.061f*f),.025f); aR=sm(aR,ball(p,add(j->wR,mul(nrm(sub(j->wR,j->eR)),.045f)),.061f*f),.025f); t=sm(t,aL,.045f); t=sm(t,aR,.045f); return t; }
static float legs(V p,const Jo*j,float f){ float L=sm(limb(p,j->hL,j->kL,.107f*f,.083f*f),limb(p,j->kL,j->aL,.083f*f,.064f*f),.02f), Q=sm(limb(p,j->hR,j->kR,.107f*f,.083f*f),limb(p,j->kR,j->aR,.083f*f,.064f*f),.02f); L=sm(L,limb(p,j->aL,j->tL,.062f*f,.054f*f),.035f); Q=sm(Q,limb(p,j->aR,j->tR,.062f*f,.054f*f),.035f); return sm(L,Q,.03f); }
static R man(V p,const Jo*j,int m,float f){ R q=r(body(p,j,f),m); float l=legs(p,j,f); l=mx(l,-p.y+.001f); q=un(q,r(l,m+1)); return un(q,r(ball(p,j->hd,.137f*f),m+2)); }
