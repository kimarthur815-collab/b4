// one car down here has been one's own all along. on the last floor it stands somewhere near the shutter, and it answers its key
export function mine(app,G){
  const {M,me,snd,car}=app, U={at:null,out:false,log:[]}, note=(...a)=>{ U.log.push([+G.t.toFixed(1),...a]); if(U.log.length>20) U.log.shift(); }, AMBER=[1,.40,.045], CORNER=[2.06,.62,.76,-2.12,.70,.72]; let blink=0, near=0, F=null;
  // a parking place some way off, that one can walk up to: L is the shutter, from: the place before it
  U.park=(L,from)=>{ U.at=null; U.out=false; blink=0; const net=app.HU.net; F=F||net.make(); net.fill(F,from[0],from[1],3600); let best=null; for(let j=-14;j<=14;j++) for(let i=-14;i<=14;i++) for(const b of M.bays(i,j)){ if(Math.max(Math.abs(i-.5),Math.abs(j-1))<=2||!M.fits(b)||M.EXTRA.has(i+','+j)) continue; const z=b.z+(b.A?-2.75:2.75), d=net.free(F,b.x,z)?net.dist(F,b.x,z):Infinity; if(!(d>15&&d<52)) continue; const s=Math.abs(d-27)*.05+M.rnd(i,j,733+b.b)*.9; if(!best||s<best[0]) best=[s,b,z,d]; }
    if(!best){ note('no place'); return false; } const [,b,z,d]=best, yaw=b.A?Math.PI/2:-Math.PI/2; Object.assign(M.CAR,{on:true,x:b.x,z:b.z,yaw}); app.redo([[b.i,b.j]],1); app.B_?.()?.change?.([[b.i,b.j]],2); U.at={x:b.x,z,cx:b.x,cz:b.z,yaw,i:b.i,j:b.j,name:'내 차',still:()=>U.out&&!!U.at}; note('stands',b.i,b.j,Math.round(d)); return true; };
  // it chirps twice, and its lamps answer
  U.chirp=()=>{ const A=U.at; if(!A) return; snd.beep(A.cx,A.cz); const c=Math.cos(A.yaw), s=Math.sin(A.yaw); if(app.flash){ app.flash.lamps=[[0,1],[0,-1],[3,1],[3,-1]].map(([k,q])=>{ const x=CORNER[k], y=CORNER[k+1], z=CORNER[k+2]*q; return [A.cx+c*x+s*z,y,A.cz+c*z-s*x]; }); } car.lamp(A.cx,.95,A.cz,0,AMBER); blink=1.5; note('answers',Math.round(Math.hypot(A.cx-me.x,A.cz-me.z))); };
  U.call=()=>{ if(!U.out||!U.at) return false; U.chirp(); app.lift.point(U.at,0); return true; };
  U.offer=()=>{ const A=U.at; if(!A||!U.out||G.hold||app.HU?.scene||Math.hypot(A.cx-me.x,A.cz-me.z)>3.3) return null; return {text:'차에 타기',id:'mycar',at:[A.cx,1.05,A.cz],run:()=>U.go?.()}; }; G.more.push(U.offer);
  U.step=dt=>{ const A=U.at; if(!A) return; if(blink>0){ blink-=dt; const t=1.5-blink, on=t<.26||t>.42&&t<.80; car.glow(on?2.4:0); if(blink<=0){ if(app.flash) app.flash.lamps=null; car.lamp(0,0,0,0); } } if(!U.out&&!near&&!G.hold&&Math.hypot(A.cx-me.x,A.cz-me.z)<4.2&&(Math.sin(me.yaw)*(A.cx-me.x)-Math.cos(me.yaw)*(A.cz-me.z))>2){ near=1; G.think('mycar0','이거… 내 차잖아. 왜 여기 있지?',null,{max:1,now:true,s:2.8}); } };
  U.go=()=>app.drive?.go();
  U.leave=()=>{ U.at=null; U.out=false; near=0; blink=0; M.CAR.on=false; };
  return U; }
