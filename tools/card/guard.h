#define STEP .88f
static Jo A,J; static V T0,T1,N; static void setup(){ Man m={0}; m.at=v(-1.12f,0,.06f); m.yaw=-14; m.lean=7; m.hl=15; m.kl=4; m.hr=-17; m.kr=8; m.fl=6; m.fr=-14; m.sr=62; m.er=26; m.sl=-14; m.el=22; m.ol=12; m.or_=0; m.nod=2; m.fat=1.17f; m.wide=.262f; A=joints(m);
 Man n={0}; n.at=v(1.10f,0,0); n.yaw=192; n.lean=-7; n.hl=8; n.kl=8; n.hr=-11; n.kr=6; n.sl=128; n.el=42; n.sr=122; n.er=48; n.ol=24; n.or_=24; n.nod=-5; J=joints(n); N=nrm(add(sub(A.wR,A.eR),v(.02f,-.02f,0))); N=nrm(v(N.x,.02f,N.z*.4f)); T0=add(A.wR,mul(N,-.02f)); T1=add(A.wR,mul(N,.27f)); }
static R map(V p){ R q=man(p,&J,30,1); R g=man(p,&A,0,1.17f); V u=nrm(sub(A.hd,A.nk)); V h=sub(p,A.hd); h=ry(h,14); h=rz(h,3);
 // the cap: a flat crown, a band, a peak
 float c=egg(h,v(-.005f,.128f,0),v(.205f,.070f,.195f)); c=smx(c,-(h.y-.090f),.02f); c=sm(c,cyl(h,v(0,.035f,0),v(0,.105f,0),.163f,.012f),.012f); float b=egg(h,v(.125f,.046f,0),v(.150f,.020f,.128f)); g=un(g,r(c,5)); g=un(g,r(b,6)); g=un(g,r(egg(h,v(.166f,.112f,0),v(.018f,.032f,.028f)),7));
 V w=nrm(sub(A.sL,A.sR)); g=un(g,r(mx(fabsf(body(p,&A,1.17f))-.010f,fabsf(p.y-A.pel.y-.050f)-.026f),6)); q=un(q,g); float t=cyl(p,T0,T1,.030f,.008f); V e=add(T1,mul(N,.055f)); t=sm(t,limb(p,mix3(T0,T1,.9f),e,.032f,.052f),.02f); t=smx(t,dot(sub(p,e),N),.006f); q=un(q,r(t,8)); return q; }
