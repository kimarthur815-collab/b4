// what you carry: a torch that runs down. fresh batteries hang on the walls, in the holders for emergency torches
export function gear(app,G){
  const {M,me,HERE,$,snd,RUN}=app, LIFE=165, U={bat:1,warn:0}; let shown=-1, save=0; try{ const v=JSON.parse(localStorage.getItem('b4-bat')); if(v&&v.seed===RUN.seed) U.bat=Math.max(.1,Math.min(1,v.b)); }catch(e){}
  const keep=()=>{ try{ localStorage.setItem('b4-bat',JSON.stringify({seed:RUN.seed,b:+U.bat.toFixed(3)})); }catch(e){} };
  U.full=()=>{ U.bat=1; keep(); };
  U.step=dt=>{ if(app.torch()){ U.bat-=dt/LIFE; if(U.bat<.16&&!U.warn){ U.warn=1; G.say('손전등이 약해지고 있어요. 벽에 걸린 비상조명등에서 건전지를 꺼내세요',5); } if(U.bat<=0){ U.bat=0; app.lampOff(); snd.click(); G.say('건전지가 다 됐어요',3); keep(); } } else if(U.bat<.05) U.bat=Math.min(.05,U.bat+dt*.0016); if(U.bat>.3) U.warn=0;
    // the light goes yellow and shaky before it dies
    const b=U.bat, t=G.t, shake=b<.16?(Math.sin(t*31)+Math.sin(t*47+1)+Math.sin(t*7.3)>1.15+b*8?.35:1):1; app.dim=(b>.22?1:.34+.66*b/.22)*shake; if((save-=dt)<0){ save=6; keep(); } const v=Math.round(b*50)/50; if(v!==shown){ shown=v; const e=$('lamp'); e.style.setProperty('--bat',v); e.classList.toggle('weak',v<.18); } };
  // may it be switched on?
  U.can=()=>{ if(U.bat>.012) return true; G.say('건전지가 없어요. 벽에 걸린 비상조명등을 찾아보세요',3.5); return false; };
  U.find=()=>{ const fx=Math.sin(me.yaw),fz=-Math.cos(me.yaw); let best=null; for(const t of HERE.items) if(t.k==='ebox'){ const dx=t.x-me.x,dz=t.z-me.z,d=Math.hypot(dx,dz); if(d<1.45&&(dx*fx+dz*fz)/d>.45&&(!best||d<best.d)) best={t,d}; } return best; };
  U.take=b=>{ const i=Math.round(b.t.x/M.H-.001),j=Math.round(b.t.z/M.H-.001); let k=null; for(const [a,c] of [[Math.round(b.t.x/M.H),Math.round(b.t.z/M.H)],[Math.floor(b.t.x/M.H),Math.floor(b.t.z/M.H)]]) if(!k&&!M.TAKEN.has(a+','+c)&&M.things(a,c).some(q=>q.k==='ebox'&&Math.hypot(q.x-b.t.x,q.z-b.t.z)<.05)) k=[a,c]; if(!k) return; M.TAKEN.add(k.join()); app.redo([k],0); U.bat=Math.min(1,U.bat+.62); U.warn=0; keep(); snd.take?.(); try{ navigator.vibrate?.(25); }catch(e){} G.say(`건전지를 갈아 끼웠어요. ${Math.round(U.bat*100)}%`,2.6); G.log.push([+G.t.toFixed(1),'battery',...k]); };
  return U; }
