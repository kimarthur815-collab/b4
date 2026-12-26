async()=>{ const B=await import('/m/bodies.js?film'); const {add,about,qrot}=B; const g=window.__game,app=g.app,U=app.statues; const ss=(a,b,x)=>{ const t=Math.max(0,Math.min(1,(x-a)/(b-a))); return t*t*(3-2*t); };
 window.__add=add; window.__about=about; window.__qrot=qrot; window.__ss=ss;
 // how he stands: arms (1 up on the pillar), head (0 to the wall, 1 all the way round), turn (0 back, 1 front), bend, jaw, T. eye: where he looks
 window.__him=(o={})=>{ const f=U.f,A=U.A,{cx,cz,dx,dz,yaw}=A, q={arms:1,head:0,turn:0,side:1,bend:0,jaw:.10,T:0,off:.60,...o}; f.on=true; f.rest(); f.y=0; f.x=cx+dx*q.off; f.z=cz+dz*q.off; f.yaw=yaw+Math.PI*q.turn*q.side; f.pose('stalk',.8+.12*Math.sin(q.T*.9)); if(q.bend>0) f.pose('bend',2.7,q.bend); f.fk();
  const rx=Math.cos(yaw), rz=Math.sin(yaw); if(q.arms>.01) for(const [S,k] of [['Left',-1],['Right',1]]) f.reach(S+'Arm',S+'ForeArm',S+'Hand',f.in([cx+dx*.05+rx*k*(q.wide||.20),q.hand||2.02,cz+dz*.05+rz*k*(q.wide||.20)]),add(f.at(S+'Arm'),[.1,-.3,k*.6]),q.arms);
  const e=q.eye?(()=>{ const w=q.eye; return [cx+dx*w[0]+rx*w[2],w[1],cz+dz*w[0]+rz*w[2]]; })():[g.cam.x,g.cam.y,g.cam.z];
  if(q.head>.01){ const G=(q.spin??2.75)*q.head*q.side; f.spin('Neck',about([0,1,0],-G*.42)); f.fk(); f.spin('Head',about([0,1,0],-G*.58)); f.fk(); f.look(e,q.head,.9,q.tilt||0); } else if(q.turn>.5) f.look(e,1,1.5,q.tilt||0); else f.look([cx,1.55,cz],.9,.8); f.jaw(q.jaw); f.send(); return f.out(f.at('Head')); };
 return [Object.keys(U.f.F.clips),U.f.s]; }
