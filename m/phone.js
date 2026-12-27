// the phone in your pocket. it should have no signal down here. it rings loud enough for those who listen
const FROM={office:'관리사무소',mom:'엄마',blank:'발신번호 표시 제한',self:'내 번호',guard:'지하 경비실'};
export function phone(app,G){
  const {M,me,HERE,snd,RUN,$}=app, rand=(a,b)=>a+Math.random()*(b-a), H=M.H, cell=v=>Math.floor(v/H), U={on:null,did:new Set(),log:[]}; let Q=[], msg=null, big=null, lines=null, wait=0, told=0;
  const key=()=>`${RUN.seed}`; try{ const v=JSON.parse(localStorage.getItem('b4-calls')); if(v&&v.seed===RUN.seed) for(const q of v.did) U.did.add(q); told=+localStorage.getItem('b4-rang')||0; }catch(e){}
  const save=()=>{ try{ localStorage.setItem('b4-calls',JSON.stringify({seed:RUN.seed,did:[...U.did]})); }catch(e){} }, note=(...a)=>{ U.log.push([+G.t.toFixed(1),...a]); if(U.log.length>40) U.log.shift(); }, buzz=p=>{ try{ navigator.vibrate?.(p); }catch(e){} };
  const TEXT={find:()=>['안전 안내 문자',`${app.floor()}에서 실종된 분을 찾습니다. 휴대폰을 들고 혼자 걷고 있습니다. 보신 분은 대답하지 마세요.`],
    mom2:()=>['엄마','방에 있던 애가 방금 밖으로 나갔어. 너 데리러 간대'],
    behind:()=>['발신번호 표시 제한','여기 계셨네요'],
    back:()=>['내 번호','뒤에서 부르면 돌아보지 마. 나는 돌아봤어'],
    count:()=>['발신번호 표시 제한',`지금 이 층에 ${2+Math.floor(rand(0,3))}명 있어요. 당신 빼고요`]};
  // when what comes: seconds after a floor begins. everything comes once
  const PLAN=[[['call','office',55,80],['text','count',170,220]],[['call','mom',45,65],['text','mom2',105,125],['photo','behind',150,185],['call','blank',240,290]],[['call','guard',45,65],['text','find',110,140],['call','self',175,215]],[['text','back',40,60],['photo','behind2',110,150],['call','blank',200,240]]];
  U.enter=first=>{ stop(true); hideMsg(); Q=[]; const L=PLAN[RUN.lv]||[['photo','deep'+RUN.lv,60,120],['text','count'+RUN.lv,150,220]]; for(const [k,id,a,b] of L) if(!U.did.has(id)) Q.push({k,id,at:G.t+rand(a,b)*(first?1:.6)}); };
  U.busy=()=>!!U.on;
  // time went by that does not count
  U.later=s=>{ for(const q of Q) q.at+=s; };
  // the game waits: the voice too
  U.wait=v=>{ U.on?.w?.wait?.(v); };
  // both hands are needed: put away at once
  U.hush=()=>{ stop(true); if(msg){ msg.open=false; hideMsg(); } };
  // ---------- it is held in the hand: hands.js draws it. here only what it says and what can be pressed
  const HD=app.hands, busy=()=>app.HU.list.some(b=>b.awake||['chase','rush','alert','wake'].includes(b.mode)); let view=null;
  const card=(m,from,o={})=>{ view={m,from,beat:0,...o}; HD.show(view); $('phone').hidden=false; $('no').hidden=!(m==='ring'||m==='talk'); $('yes').hidden=m!=='ring'; $('look').hidden=m==='ring'||m==='talk'; $('look').textContent=m==='photo'?'사진 넣기':o.pic?'사진 보기':'휴대폰 넣기'; $('words').textContent=m==='ring'?from+'에서 전화가 왔어요':m==='talk'?from+'와 통화 중':from+'. '+(o.words||''); }, away=()=>{ view=null; HD.away(); $('phone').hidden=true; };
  const clock=t=>`${String(Math.floor(t/60)).padStart(2,'0')}:${String(Math.floor(t%60)).padStart(2,'0')}`;
  function ring(q){ hideMsg(); U.on={q,t:0,m:'ring',beat:0}; card('ring',FROM[q.id]); snd.talkReady?.(); note('rings',q.id); setTimeout(()=>{ if(U.on&&U.on.m==='ring') G.think('ring','벨 소리를 듣고 뭔가 올 것 같아. 빨리 받자','E',{max:2,gap:5,now:true,s:3.6}); },1100); }
  function stop(quiet){ const o=U.on; if(!o) return; U.on=null; o.w?.stop?.(); away(); if(!quiet) snd.click(); }
  const done=id=>{ U.did.add(id); save(); };
  U.take=async()=>{ const o=U.on; if(!o||o.m!=='ring') return; o.m='talk'; o.t=0; done(o.q.id); note('takes',o.q.id); snd.pick?.(); buzz(0); HD.buzz(0); card('talk',FROM[o.q.id],{state:'00:00'}); const w=await snd.talk?.(o.q.id,{vol:1.9}).catch(()=>null); if(U.on!==o){ w?.stop?.(); return; } if(!w){ card('talk',FROM[o.q.id],{state:'신호가 없어요'}); o.w=null; o.end=1.6; return; } o.w=w; o.t=0; o.n=0; };
  U.deny=()=>{ const o=U.on; if(!o) return; note(o.m==='ring'?'refuses':'hangs up',o.q.id); if(o.m==='ring'&&!o.q.again&&!U.did.has(o.q.id)){ Q.push({...o.q,again:true,must:false,at:G.t+rand(35,55)}); } else done(o.q.id); buzz(0); stop(); after(o.q.id); };
  const HM={office:'뒤에… 누가 있다고?',mom:'나는 여기 있는데… 그럼 집에 있는 건 누구야?',blank:'소리 나는 데로 온다고…? 여기로?',self:'방금 그거… 내 목소리였어',guard:'불을 끄라고…? 껐다가 아무것도 안 보이면?'}, after=(id,all)=>{ if(all&&HM[id]) setTimeout(()=>{ if(!G.hold&&!U.on) G.say(HM[id],3.4); },900); if(id==='guard'||id==='blank'||id==='self') app.HU.due?.(id==='guard'?'guard':'crawler',rand(6,12)); };
  function calling(dt){ const o=U.on; o.t+=dt; if(o.m==='ring'){ if(view) view.beat=Math.floor(o.t*2); if((o.beat-=dt)<0){ o.beat=2.6; snd.ring?.(); buzz([420,180,420]); HD.buzz(1.0); app.HU.hear?.(me.x,me.z,17); if(!app.HU.list.length&&Math.random()<.5) app.HU.due?.(Math.random()<.5?'crawler':'guard',rand(5,9)); } if(o.t>15){ note('missed',o.q.id); const q=o.q; stop(true); if(!q.again) Q.push({...q,again:true,must:false,at:G.t+rand(30,50)}); else done(q.id); text(FROM[q.id],'부재중 전화 1통',null,'missed'); } return; }
    if(!o.w){ if(o.end&&o.t>o.end){ const id=o.q.id; stop(); after(id); } return; } if(view) view.state=clock(o.t); while(o.n<o.w.c.length&&o.t>=o.w.c[o.n][0]){ const [a,l]=o.w.c[o.n++], z=o.n<o.w.c.length?o.w.c[o.n][0]:o.w.t; G.say(l,Math.min(6,Math.max(1.2,z-a+.1))); } if((o.beat-=dt)<0){ o.beat=1.6; app.HU.noise(me.x,me.z,4); } if(o.t>o.w.t+.25){ const id=o.q.id; note('over',id); stop(true); snd.hang?.(); after(id,true); } }
  // ---------- messages
  function text(from,words,img,kind){ const alarm=kind==='alarm'; msg={t:0,img,from,words}; card(kind||'note',from,{words,pic:img}); alarm?snd.alarm?.():kind==='missed'||snd.ping?.(); buzz(alarm?[300,120,300,120,500]:[90,60,90]); HD.buzz(alarm?1.3:.35); app.HU.hear?.(me.x,me.z,alarm?19:kind==='missed'?0:9); note('message',from); }
  function hideMsg(){ if(!msg) return; const m=msg; msg=null; if(!U.on) away(); if(m.open){ const a=me.yaw+(m.how==='locker'&&app.hide?.on?0:Math.PI); setTimeout(()=>snd.boot?.(me.x+Math.sin(a)*3,me.z-Math.cos(a)*3,.7),250); setTimeout(()=>{ if(!G.hold) G.say(SAW[m.how||''],3.2); },1300); } }
  // the picture fills the glass; put away, and somebody takes a step behind you
  U.look=()=>{ if(!msg) return; if(msg.img&&!msg.open){ msg.open=true; msg.t=0; card('photo',msg.from,{words:msg.how?'내가 숨은 곳을 방금 찍은 사진이에요':'방금 내 뒤에서 찍은 사진이에요',pic:msg.img}); snd.click(); } else { snd.click(); hideMsg(); } };
  // a picture of you, taken just now from behind. where you hide it is one of that place: the shut locker, seen from before it, or the car with you lying under it
  function shot(C,y,T,ty,fov,f,style={}){ const L=app.BO.list, own=L.filter(b=>b.on), d=Math.hypot(T[0]-C[0],T[1]-C[1]); for(const b of own) b.on=false; if(f){ f.on=true; L.push(f); } const o={x:C[0],z:C[1],y,yaw:Math.atan2(T[0]-C[0],-(T[1]-C[1]))+rand(-.04,.04),pitch:Math.atan2(ty-y,d),roll:rand(-.05,.05),fov,torch:0,expo:Math.max(9,app.expo()*1.05),fx:{style:1},...style}; let c; try{ c=app.shoot(o,486,1080); /* a telephone would have made more of so little light */ const l=bright(c); if(l<48) c=app.shoot({...o,expo:o.expo*Math.min(8,Math.max(1.6,(66/Math.max(l,4))**1.7))},486,1080); }finally{ if(f){ f.on=false; L.splice(L.indexOf(f),1); } for(const b of own) b.on=true; } return c; }
  const bright=c=>{ const t=document.createElement('canvas'); t.width=12; t.height=27; const x=t.getContext('2d'); x.drawImage(c,0,0,12,27); const D=x.getImageData(0,5,12,17).data; let s=0; for(let k=0;k<D.length;k+=4) s+=D[k]*.3+D[k+1]*.59+D[k+2]*.11; return s/(D.length/4); };
  // is there anything on the floor between two places? what one of them lies in does not count
  const clear=(a,b)=>!HERE.rects.some(r=>{ if(b[0]>r[0]&&b[0]<r[2]&&b[1]>r[1]&&b[1]<r[3]) return false; let u=0,v=1; for(const k of [0,1]){ const d=b[k]-a[k], lo=r[k]-.12, hi=r[k+2]+.12; if(Math.abs(d)<1e-6){ if(a[k]<lo||a[k]>hi) return false; continue; } const p=(lo-a[k])/d,q=(hi-a[k])/d; u=Math.max(u,Math.min(p,q)); v=Math.min(v,Math.max(p,q)); if(u>v) return false; } return true; });
  function behind(){ const hid=app.hide?.on, me_=app.self?.ready?.();
    if(hid){ const car=hid.kind==='car', a0=car?hid.yaw+Math.PI:hid.yaw, T=car?[me.x-Math.sin(hid.yaw)*.95,me.z+Math.cos(hid.yaw)*.95]:[hid.t.x,hid.t.z]; let B=null; for(let k=-10;k<=10;k++) for(let d=car?3.6:2.9;d>=(car?1.9:1.45);d-=.25){ const a=a0+k*(car?.13:.085), C=[T[0]+Math.sin(a)*d,T[1]-Math.cos(a)*d]; if(!M.free(C[0]-.25,C[1]-.25,C[0]+.25,C[1]+.25)||HERE.rects.some(r=>C[0]>r[0]-.2&&C[0]<r[2]+.2&&C[1]>r[1]-.2&&C[1]<r[3]+.2)||!M.sees([C[0],car?.8:1.4,C[1]],car?[T[0],.3,T[1]]:[T[0]+Math.sin(hid.yaw)*.35,1.3,T[1]-Math.cos(hid.yaw)*.35],8)||!clear(C,T)) continue; const v=Math.min(d,car?3.1:2.3)-Math.abs(k)*(car?.10:.13); if(!B||v>B.v) B={C,v}; } if(!B) return null; HOW=hid.kind; return shot(B.C,car?.78:1.42,T,car?.34:1.02,car?60:62,car&&me_?app.self.lies(me.x,me.z,hid.yaw):null); }
    /* all of you in the picture, not half of you behind a pillar */ let B=null; for(let k=-9;k<=9;k++) for(const e of [4.6,3.6,2.7,1.9]){ const a=me.yaw+Math.PI+k*.11,s=Math.sin(a),c=-Math.cos(a),x=me.x+s*e,z=me.z+c*e; if(!M.free(x-.22,z-.22,x+.22,z+.22)||[-.42,0,.42].some(u=>!M.sees([x-c*u*.25,1.36,z+s*u*.25],[me.x-c*u,1.2,me.z+s*u],9))) continue; const v=e-Math.abs(k)*.09-(clear([x,z],[me.x,me.z])?0:.8); if(!B||v>B.v) B={a,d:e,v}; } if(!B) return null; HOW=''; const C=[me.x+Math.sin(B.a)*B.d,me.z-Math.cos(B.a)*B.d]; return shot(C,1.36,[me.x,me.z],1.36-.07*B.d,B.d>3?56:70,me_?app.self.pose(true):null,me_?{}:{extra:[{k:'man',x:me.x,y:0,z:me.z,yaw:Math.PI-me.yaw,s:1,far:60}]}); }
  let HOW=''; const SAW={'':'방금… 내 뒤에서 찍은 거잖아',locker:'방금… 이 사물함을 찍은 거잖아. 바로 앞에서',car:'방금… 이 차를 찍은 거잖아. 바로 뒤에서'};
  U.behind=behind;
  // ---------- every frame
  U.step=dt=>{ if(U.on) calling(dt); if(msg){ msg.t+=dt; if(msg.t>(msg.open?14:msg.img?12:8)) hideMsg(); } if((wait-=dt)>0) return; wait=.4; if(U.on||app.flash?.on||G.veil>0||app.HU.scene||HD.shout>0||app.hide?.moving()||app.lift?.ride||app.stuck>0||app.letter?.busy()) return; const k=Q.findIndex(q=>G.t>=q.at); if(k<0) return; const q=Q.splice(k,1)[0]; if(q.k==='call'){ if(U.did.has(q.id)) return; ring(q); return; } done(q.id);
    if(q.k==='photo'){ const i=behind(); if(i){ text(...TEXT.behind(),i); msg.how=HOW; } else { U.did.delete(q.id); Q.push({...q,at:G.t+4}); } } else { const id=q.id.replace(/\d+$/,''), t=(TEXT[q.id]||TEXT[id])(); text(t[0],t[1],null,id==='find'?'alarm':''); } };
  $('yes')?.addEventListener('click',()=>{ snd.wake(); U.take(); }); $('no')?.addEventListener('click',()=>{ snd.wake(); U.deny(); }); $('look')?.addEventListener('click',()=>{ snd.wake(); U.look(); });
  // the one key. ringing: press it to answer, hold it to refuse. what stands before you goes first as soon as somebody is after you, or while you only talk or read
  let hold=0; const first=now=>now&&(busy()||(U.on?.m!=='ring')); U.wants=now=>!!(U.on||msg)&&!first(now);
  U.press=now=>{ if(G.read||!(U.on||msg)||first(now)) return false; if(U.on){ if(U.on.m==='ring'){ clearTimeout(hold); hold=setTimeout(()=>{ hold=0; if(U.on?.m==='ring') U.deny(); },550); } else U.deny(); } else U.look(); return true; };
  addEventListener('keyup',e=>{ if(e.code==='KeyE'&&hold){ clearTimeout(hold); hold=0; if(U.on?.m==='ring') U.take(); } });
  U.text=text; U.ring=ring; U.queue=()=>Q; return U; }
