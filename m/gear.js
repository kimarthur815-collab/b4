// what you carry: a torch that runs down, and your own wind. fresh batteries hang on the walls, in the holders for emergency torches
export function gear(app,G){
  const {M,me,HERE,$,snd,RUN}=app, LIFE=300, RUN_S=8, U={bat:1,warn:0,wind:1,tired:false}; let shown=-1, save=0, puff=0, hushed=true, wv=-1, told=0; try{ told=+localStorage.getItem('b4-wind')||0; }catch(e){} try{ const v=JSON.parse(localStorage.getItem('b4-bat')); if(v&&v.seed===RUN.seed) U.bat=Math.max(.1,Math.min(1,v.b)); }catch(e){}
  const keep=()=>{ try{ localStorage.setItem('b4-bat',JSON.stringify({seed:RUN.seed,b:+U.bat.toFixed(3)})); }catch(e){} };
  U.full=()=>{ U.bat=1; keep(); };
  U.step=dt=>{ U.puff(dt); if(app.torch()){ U.bat-=dt/(LIFE*(app.hard?.bat??1)); if(U.bat<.16&&!U.warn){ U.warn=1; G.say('손전등이 깜빡거려… 벽에 걸린 비상조명등에 건전지가 있을 텐데',4.6); } if(U.bat<=0){ U.bat=0; app.lampOff(); snd.click(); G.say('꺼졌어… 건전지가 다 됐나 봐',3); keep(); } } else if(U.bat<.05) U.bat=Math.min(.05,U.bat+dt*.0016); if(U.bat>.3) U.warn=0;
    // the light goes yellow and shaky before it dies
    const b=U.bat, t=G.t, shake=b<.16?(Math.sin(t*31)+Math.sin(t*47+1)+Math.sin(t*7.3)>1.15+b*8?.35:1):1; app.dim=(b>.22?1:.34+.66*b/.22)*shake; if((save-=dt)<0){ save=6; keep(); } const v=Math.round(b*50)/50; if(v!==shown){ shown=v; const e=$('lamp'); e.style.setProperty('--bat',v); e.classList.toggle('weak',v<.18); } };
  // running costs breath: eight seconds at full speed. who runs until nothing is left has to walk for a while, and is heard
  U.puff=dt=>{ const hid=!!app.hide?.on, go=Math.hypot(me.vx,me.vz), on=me.run>.12&&go>1.9; if(on) U.wind-=dt/(RUN_S*(app.hard?.wind??1))*Math.min(1,.35+.65*me.run); else U.wind+=dt/(go<.3?5:8.5)*(U.tired?.85:1); U.wind=Math.max(0,Math.min(1,U.wind));
    if(U.wind<=0&&!U.tired){ U.tired=true; snd.breathe?.('gasp'); app.HU?.noise(me.x,me.z,8); try{ navigator.vibrate?.(60); }catch(e){} if(told<3){ told++; try{ localStorage.setItem('b4-wind',told); }catch(e){} G.say('헉… 헉… 더는 못 뛰겠어. 조금만 걷자',3.2); } } if(U.tired&&U.wind>.42) U.tired=false;
    if(!hid){ const w=U.wind; if(w<.62){ snd.lungs?.(Math.min(1.5,(.62-w)*2.1+(U.tired?.35:0)),w); hushed=false; if(U.tired&&(puff-=dt)<0){ puff=1.1; app.HU?.noise(me.x,me.z,5); } } else if(!hushed){ hushed=true; snd.lungs?.(0,1); } }
    const e=$('wind'); if(e){ const v=Math.round(U.wind*100)/100; if(v!==wv){ wv=v; e.style.setProperty('--w',v); } const c=(on||U.wind<.995?'on ':'')+(U.tired?'out':U.wind<.3?'low':''); if(e.className!==c) e.className=c; } };
  U.rest=()=>{ U.wind=1; U.tired=false; };
  // may it be switched on?
  U.can=()=>{ if(U.bat>.012) return true; G.say('안 켜져… 벽에 걸린 비상조명등부터 찾자. 건전지가 있을 거야',3.8); return false; };
  U.find=()=>{ const fx=Math.sin(me.yaw),fz=-Math.cos(me.yaw); let best=null; for(const t of HERE.items) if(t.k==='ebox'){ const dx=t.x-me.x,dz=t.z-me.z,d=Math.hypot(dx,dz); if(d<1.45&&(dx*fx+dz*fz)/d>.45&&(!best||d<best.d)) best={t,d}; } return best; };
  U.take=b=>{ const i=Math.round(b.t.x/M.H-.001),j=Math.round(b.t.z/M.H-.001); let k=null; for(const [a,c] of [[Math.round(b.t.x/M.H),Math.round(b.t.z/M.H)],[Math.floor(b.t.x/M.H),Math.floor(b.t.z/M.H)]]) if(!k&&!M.TAKEN.has(a+','+c)&&M.things(a,c).some(q=>q.k==='ebox'&&Math.hypot(q.x-b.t.x,q.z-b.t.z)<.05)) k=[a,c]; if(!k) return; M.TAKEN.add(k.join()); app.redo([k],0); U.bat=Math.min(1,U.bat+.62); U.warn=0; keep(); snd.take?.(); try{ navigator.vibrate?.(25); }catch(e){} G.say(`됐다. 이제 좀 밝네 (${Math.round(U.bat*100)}%)`,2.6); G.log.push([+G.t.toFixed(1),'battery',...k]); };
  return U; }
