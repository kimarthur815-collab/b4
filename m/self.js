// your own body. you only ever meet it in a looking glass
import {qrot,add,sub,unit,cross,about,arc} from './bodies.js';
export function self(app,G){
  const {BO,me,cam}=app, U={f:null,yaw:null,lens:null}, clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), ss=(a,b,x)=>{ const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t); }, wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
  let t=0, turn=false, lit=0, tele=0, cry=0, off=null, was=0; const HID=.13;
  U.ready=()=>!!(BO.F?.me&&BO.mine);
  const body=()=>{ if(!U.f){ U.f=BO.make('me'); BO.list.splice(BO.list.indexOf(U.f),1); /* nobody else ever sees it */ const F=U.f.F; F.off=Float32Array.from(F.off); off=[...F.off.slice(F.nb*3,F.nb*3+3)]; } return U.f; };
  // what goes on all the time: which way the feet stand, and what the hands are at
  U.step=dt=>{ t+=dt; const v=Math.hypot(me.vx,me.vz); if(U.yaw===null) U.yaw=me.yaw; let to=me.yaw; if(v>.35){ const g=wrap(Math.atan2(me.vx,-me.vz)-me.yaw); to=me.yaw+clamp(Math.abs(g)>1.7?wrap(g+Math.PI):g,-.6,.6); turn=true; } const w=wrap(to-U.yaw); if(Math.abs(w)>.62) turn=true; if(turn){ U.yaw+=w*(1-Math.exp(-dt*(v>.35?8:5))); if(Math.abs(w)<.04) turn=false; }
    const k=1-Math.exp(-dt*9), H=app.hands||{}; lit+=((app.torch()?1:0)-lit)*k; tele+=((H.up||0)-tele)*k; cry+=((H.arms>.05?1:0)-cry)*k; };
  // somebody who wears what you wear and has no face. only the round mirrors know him
  let two=null, base=null; const stranger=()=>{ body(); const f=BO.make('me'); f.dark=1; f.s=1.03; f.fk(); base??=Math.min(f.at('LeftToeBase')[1],f.at('RightToeBase')[1]); return f; }; U.stranger=stranger; U.other=w=>{ if(!two){ two=stranger(); BO.list.splice(BO.list.indexOf(two),1); } return stands(two,w); };
  const stands=U.stands=(f,w)=>{ const F=f.F; f.pose('look',2.6+.10*Math.sin(t*.37)); if(w.stride) f.pose('walk',w.stride*F.clips.walk.d,.85); for(const s of ['Left','Right']) for(const b of ['Shoulder','Arm','ForeArm','Hand']){ const i=F.at[s+b]*4; for(let c=0;c<4;c++) f.q[i+c]=F.rest[i+c]; }
    const H=F.at.Phone*3; for(let c=0;c<3;c++) F.off[H+c]=-F.fingerL[c]*HID; f.x=w.x; f.z=w.z; f.y=0; f.yaw=w.yaw; f.fk(); f.y=(base-Math.min(f.at('LeftToeBase')[1],f.at('RightToeBase')[1]))*f.s; f.look([w.q.p[0],w.q.p[1]-.1,w.q.p[2]],1,1.1,w.tilt??(w.n>1?.20*ss(.4,3,w.t):0));
    if(w.reach) for(const [s,q] of [['Left',-1],['Right',1]]){ const rx=Math.cos(cam.yaw)*.13*q, rz=Math.sin(cam.yaw)*.13*q; f.reach(s+'Arm',s+'ForeArm',s+'Hand',f.in([cam.x-rx,cam.y-.10,cam.z-rz]),add(f.at(s+'Arm'),[-.1,-.5,.45*q]),w.reach); full_(f,s+'Hand',arc(qrot(f.rot(s+'Hand'),s==='Left'?F.fingerL:F.fingerR),unit(sub(f.in([cam.x-rx,cam.y+.06,cam.z-rz]),f.at(s+'Hand'))))); f.fk(); } f.send(); return f; }, full_=(f,b,q)=>f.spin(b,q);
  // flat on one's face: the eyes at that place, the feet away from where one looks. only for a picture that somebody else takes
  U.lies=(x,z,yaw)=>{ const f=body(), F=f.F, tip=a=>about([0,0,1],a); f.pose('look',1.7); for(const s of ['Left','Right']) for(const b of ['Shoulder','Arm','ForeArm','Hand']){ const i=F.at[s+b]*4; for(let c=0;c<4;c++) f.q[i+c]=F.rest[i+c]; } const H=F.at.Phone*3; for(let c=0;c<3;c++) F.off[H+c]=-F.fingerL[c]*HID; f.mitts=0; f.x=f.y=f.z=0; f.yaw=yaw; f.fk(); f.spin('Hips',tip(-Math.PI/2)); f.fk(); f.spin('Neck',tip(.40)); f.fk(); f.spin('Head',tip(.55)); f.fk(); for(const s of ['Left','Right']){ f.spin(s+'Foot',tip(-.75)); f.fk(); }
    const e=f.out(add(f.at('Head'),qrot(f.rot('Head'),F.eye))); f.x+=x-e[0]; f.z+=z-e[2]; f.y=.085-Math.min(...['Hips','Spine1','LeftLeg','RightLeg','LeftHand','RightHand','LeftToeBase','RightToeBase'].map(b=>f.out(f.at(b))[1])); f.send(); return f; };
  // the whole figure, only when it is about to be looked at. plain: nothing in its hands
  U.pose=plain=>{ const f=body(), F=f.F, v=Math.hypot(me.vx,me.vz), fw=(me.vx*Math.sin(U.yaw)-me.vz*Math.cos(U.yaw))<-.2?-1:1, w=ss(.12,.9,v), r=ss(2.2,4.2,v), ph=me.ph/6.2831853*fw, cp=Math.cos(cam.pitch), look=[Math.sin(cam.yaw)*cp,Math.sin(cam.pitch),-Math.cos(cam.yaw)*cp];
    f.pose('look',1.5+.22*Math.sin(t*.61)); if(w>0) f.pose('walk',ph*F.clips.walk.d,w); if(r>0) f.pose('run',ph*F.clips.run.d,r);
    // the arms hang by themselves
    for(const s of ['Left','Right']) for(const b of ['Shoulder','Arm','ForeArm','Hand']){ const i=F.at[s+b]*4; for(let c=0;c<4;c++) f.q[i+c]=F.rest[i+c]; }
    const lit_=plain?0:lit, tele_=plain?0:tele, cry_=plain?0:cry, H=F.at.Phone*3; { const o=tele_>.03?off:F.fingerL.map(c=>-c*HID); for(let c=0;c<3;c++) F.off[H+c]=o[c]; }
    f.x=f.y=f.z=0; f.yaw=U.yaw; f.fk(); const br=Math.sin(t*1.45)*.010, step=clamp((f.at('LeftFoot')[0]-f.at('RightFoot')[0])*.95,-.62,.62)*w*(1+.5*r);
    f.spin('Spine1',about([0,0,1],br+.05*r)); f.fk(); for(const [s,q] of [['Left',-1],['Right',1]]){ const g=q*step; f.spin(s+'Arm',about([0,0,1],g*.62)); f.fk(); f.spin(s+'ForeArm',about([0,0,1],.10+.9*r+Math.max(0,g)*.55)); f.fk(); }
    // the head goes with the eyes, and the eyes are where you look from
    const stand=()=>{ const e=f.out(add(f.at('Head'),qrot(f.rot('Head'),F.eye))); f.x+=cam.x-e[0]; f.y+=cam.y-e[1]; f.z+=cam.z-e[2]; }, far=()=>[cam.x+look[0]*6,cam.y+look[1]*6,cam.z+look[2]*6]; stand(); f.look(far(),1,1.35); stand();
    const dir=d=>unit(sub(f.in([f.x+d[0],f.y+d[1],f.z+d[2]]),f.in([f.x,f.y,f.z]))), rx=Math.cos(cam.yaw), rz=Math.sin(cam.yaw), at=(a,b,c)=>f.in([cam.x+rx*a+look[0]*b,cam.y+c+look[1]*b,cam.z+rz*a+look[2]*b]), L=dir(look), full=(b,q,k)=>f.spin(b,k>=.999?q:about(unit(q[3]<0?[-q[0],-q[1],-q[2]]:[q[0],q[1],q[2]+1e-9]),2*Math.acos(Math.min(1,Math.abs(q[3])))*k));
    // the torch is held where one sees it oneself, and where its light comes from
    const g=app.grip, k=lit_*(1-cry_), T0=g?.lens?at(.215,.10,-.285).map((v,i,A)=>v+(f.in(g.lens)[i]-v)*g.k):at(.215,.10,-.285); if(k>.01){ let T=add(T0,L,-.09); for(let n=0;n<3;n++){ f.reach('RightArm','RightForeArm','RightHand',T,add(f.at('RightArm'),[-.10,-.6,.34]),n?1:k); const q=arc(qrot(f.rot('RightHand'),F.torchL),L); full('RightHand',q,k); f.fk(); if(k<.98) break; const e=add(f.at('RightHand'),qrot(f.rot('RightHand'),F.lensL)); T=add(T,sub(T0,e)); } }
    // the telephone before the face
    if(tele_>.03){ const q=tele_*(1-cry_); f.reach('LeftArm','LeftForeArm','LeftHand',at(-.085,.27,-.27),add(f.at('LeftArm'),[-.05,-.7,-.30]),q); const up=unit(add([0,1,0],L,.35)); full('LeftHand',arc(qrot(f.rot('LeftHand'),F.fingerL),up),q); f.fk(); const p=qrot(f.rot('LeftHand'),F.palmL), a=qrot(f.rot('LeftHand'),F.fingerL), want=[-L[0],-L[1],-L[2]], c=cross(p,want), g=Math.atan2(c[0]*a[0]+c[1]*a[1]+c[2]*a[2],p[0]*want[0]+p[1]*want[1]+p[2]*want[2]); f.spin('LeftHand',about(a,g*q)); f.fk(); }
    // shouting with both hands up
    if(cry_>.02) for(const [s,q] of [['Left',-1],['Right',1]]){ f.reach(s+'Arm',s+'ForeArm',s+'Hand',at(.20*q,.30,-.06+.012*Math.sin(t*21+q)),add(f.at(s+'Arm'),[-.1,-.6,.5*q]),cry_); full(s+'Hand',arc(qrot(f.rot(s+'Hand'),s==='Left'?F.fingerL:F.fingerR),unit([.25,1,.12*q])),cry_); f.fk(); }
    const gl_=!!app.fists?.on; f.mitts=gl_?.044:0; f.send(); if(gl_) app.fists.glass(f); U.lens=f.out(add(f.at('RightHand'),qrot(f.rot('RightHand'),F.lensL))); return f; };
  return U; }
