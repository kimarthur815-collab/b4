#define STEP .62f
static Jo J; static V H; static void setup(){ Man m={0}; m.at=v(-.98f,0,.10f); m.yaw=-16; m.lean=20; m.hl=16; m.kl=10; m.hr=-14; m.kr=10; m.fl=0; m.fr=-6; m.sl=50; m.el=30; m.sr=-8; m.er=34; m.ol=3; m.or_=10; m.nod=4; J=joints(m); H=add(J.wL,mul(nrm(sub(J.wL,J.eL)),.085f)); }
static __thread float FR_;
static R map(V p){ R q=man(p,&J,0,1); V o=v(.42f,0,0); V c=ry(sub(p,o),24); float th=atan2f(c.z,c.x), y=c.y; 
 float d=egg(rz(sub(c,v(.02f,1.30f,.05f)),-14),v(0,0,0),v(.185f,.225f,.180f)); d=sm(d,cap(c,v(-.05f,1.00f,.27f),v(-.05f,1.07f,-.25f),.150f),.15f); d=sm(d,limb(c,v(-.02f,.98f,0),v(.02f,.05f,0),.29f,.50f),.18f); d=sm(d,egg(c,v(.20f,.46f,.02f),v(.26f,.34f,.30f)),.16f);
 // the corner he has hold of
 V h=ry(sub(H,o),24); float g=limb(c,v(-.34f,.34f,.05f),h,.13f,.010f); d=sm(d,g,.17f);
 float a=.034f*ss(1.20f,.12f,y)+.006f*ss(1.5f,1.1f,y), f=sinf(6*th+1.9f*sinf(2.3f*y+.6f)+.8f)+.55f*sinf(11*th-2.6f*y+2.f*sinf(th*2))+.30f*sinf(19*th+3.1f*y); d-=a*f; d-=.010f*sinf(9*y+3*sinf(3*th))*ss(1.35f,.85f,y)*ss(.55f,.95f,y); float hem=.045f+.030f*sinf(5*th+1)+.016f*sinf(9*th); d=smx(d,(hem-y)*.8f,.03f);
 // what has soaked through: eyes and a mouth
 V e=sub(c,v(.02f,1.30f,.05f)); e=ry(e,40); e=v(e.x,e.y*.985f+e.z*.17f,e.z*.985f-e.y*.17f); float sp=0; if(e.x>0){ float l=ss(.074f,.010f,len(v((e.y-.030f)*1.05f,(e.z-.072f)*1.0f,0))), r_=ss(.066f,.010f,len(v((e.y-.022f)*.95f,(e.z+.070f)*1.1f,0))), mo=ss(.110f,.012f,len(v((e.y+.112f)*1.25f,(e.z-.010f)*.82f,0))); sp=mx(mx(l*.92f,r_*.86f),mo*.80f); }
 R s=r(d*.80f,0); q=un(q,r(s.d,20)); if(q.m==20&&sp>.01f) { q.m=20; } FR_=(q.m==20)?sp:0; 
 // long fingers under the hem, on this side
 for(int i=0;i<4;i++){ V b=add(o,v(-.02f+.062f*i,.0f,.545f+.008f*i)); float z=limb(p,add(b,v(0,.045f,-.16f)),add(b,v(.004f*i,.050f,-.03f)),.016f,.014f); z=mn(z,limb(p,add(b,v(.004f*i,.050f,-.03f)),add(b,v(.010f*i-.01f,.014f,.075f)),.014f,.008f)); q=un(q,r(z,10)); } return q; }
static float fr(V p){ R q=map(p); return q.m==20?cl(FR_,0,.97f):0; }
#define FRAC(p) fr(p)
