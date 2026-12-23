// the phone in your pocket. it should have no signal down here. it rings loud enough for those who listen
const FROM={office:'관리사무소',mom:'엄마',blank:'발신번호 표시 제한',self:'내 번호',guard:'지하 경비실',her:'한수연',last:'발신번호 표시 제한'};
export function phone(app,G){
  const {M,me,snd,RUN,$}=app, rand=(a,b)=>a+Math.random()*(b-a), H=M.H, cell=v=>Math.floor(v/H), U={on:null,did:new Set(),log:[]}; let Q=[], msg=null, big=null, lines=null, wait=0, told=0;
  const key=()=>`${RUN.seed}`; try{ const v=JSON.parse(localStorage.getItem('b4-calls')); if(v&&v.seed===RUN.seed) for(const q of v.did) U.did.add(q); told=+localStorage.getItem('b4-rang')||0; }catch(e){}
  const save=()=>{ try{ localStorage.setItem('b4-calls',JSON.stringify({seed:RUN.seed,did:[...U.did]})); }catch(e){} }, note=(...a)=>{ U.log.push([+G.t.toFixed(1),...a]); if(U.log.length>40) U.log.shift(); }, buzz=p=>{ try{ navigator.vibrate?.(p); }catch(e){} };
  // the bill for a car that has stood here since that night
  const days=()=>Math.floor((Date.now()-Date.UTC(1998,10,16,19,41))/864e5), won=n=>String(n).replace(/\B(?=(\d{3})+(?!\d))/g,',');
  const TEXT={fee:()=>['주차 관리',`38다 4172 차량이 ${won(days())}일째 주차 중입니다. 요금 ${won(days()*30000)}원을 내고 나가 주세요.`],
    find:()=>['안전 안내 문자',`지하 ${4+RUN.lv}층에서 실종된 분을 찾습니다. 휴대폰을 들고 혼자 걷고 있습니다. 보신 분은 대답하지 마세요.`],
    mom2:()=>['엄마','방에 있던 애가 방금 밖으로 나갔어. 너 데리러 간대'],
    behind:()=>['발신번호 표시 제한','여기 계셨네요'],
    back:()=>['내 번호','뒤에서 부르면 돌아보지 마. 나는 돌아봤어'],
    count:()=>['발신번호 표시 제한',`지금 이 층에 ${2+Math.floor(rand(0,3))}명 있어요. 당신 빼고요`]};
  // when what comes: seconds after a floor begins. everything comes once
  const PLAN=[[['call','office',55,80],['text','fee',120,150],['text','count',230,280]],[['call','mom',45,65],['text','mom2',105,125],['photo','behind',150,185],['call','blank',240,290]],[['call','guard',45,65],['text','find',110,140],['call','self',175,215]],[['text','back',40,60],['photo','behind2',110,150],['call','blank',200,240]]];
  U.enter=first=>{ stop(true); hideMsg(); Q=[]; const L=PLAN[RUN.lv]||[['photo','deep'+RUN.lv,60,120],['text','count'+RUN.lv,150,220]]; for(const [k,id,a,b] of L) if(!U.did.has(id)) Q.push({k,id,at:G.t+rand(a,b)*(first?1:.6)}); };
  U.call=(id,sec)=>{ if(U.did.has(id)) return 1; Q=Q.filter(q=>q.id!==id); Q.push({k:'call',id,at:G.t+sec,must:true}); return sec+1; };
  U.found=id=>{ if(id==='pump') U.call('her',9); }; U.busy=()=>!!U.on||Q.some(q=>q.must);
  // ---------- the card at the top of the picture
  const card=(from,state,words,mode)=>{ $('from').textContent=from; $('state').textContent=state; const w=$('words'); w.textContent=words||''; w.hidden=!words; const b=$('phone'); b.className=mode; b.hidden=false; document.body.classList.add('ringing'); }, away=()=>{ $('phone').hidden=true; document.body.classList.remove('ringing'); };
  const clock=t=>`${String(Math.floor(t/60)).padStart(2,'0')}:${String(Math.floor(t%60)).padStart(2,'0')}`, KEYS=app.touch?['','']:[' (Enter)',' (Backspace)'];
  function ring(q){ hideMsg(); U.on={q,t:0,m:'ring',beat:0}; card(FROM[q.id],'전화가 왔어요','','ring'); snd.talkReady?.(); note('rings',q.id); if(told<1){ told=1; try{ localStorage.setItem('b4-rang','1'); }catch(e){} setTimeout(()=>{ if(U.on&&U.on.m==='ring') G.say('벨 소리를 듣고 올 수 있어요. 받거나 끊으세요',4); },1200); } }
  function stop(quiet){ const o=U.on; if(!o) return; U.on=null; o.w?.stop?.(); away(); if(!quiet) snd.click(); }
  const done=id=>{ U.did.add(id); save(); };
  U.take=async()=>{ const o=U.on; if(!o||o.m!=='ring') return; o.m='talk'; o.t=0; done(o.q.id); note('takes',o.q.id); snd.pick?.(); buzz(0); card(FROM[o.q.id],'통화 중 00:00','…','talk'); const w=await snd.talk?.(o.q.id,{vol:1.9}).catch(()=>null); if(U.on!==o){ w?.stop?.(); return; } if(!w){ card(FROM[o.q.id],'신호가 없어요','','talk'); o.w=null; o.end=1.6; return; } o.w=w; o.t=0; o.n=0; };
  U.deny=()=>{ const o=U.on; if(!o) return; note(o.m==='ring'?'refuses':'hangs up',o.q.id); if(o.m==='ring'&&!o.q.again&&!U.did.has(o.q.id)){ Q.push({...o.q,again:true,must:false,at:G.t+rand(35,55)}); } else done(o.q.id); buzz(0); stop(); after(o.q.id); };
  const after=id=>{ if(id==='guard'||id==='blank'||id==='self') app.HU.due?.(id==='guard'?'guard':'crawler',rand(6,12)); };
  function calling(dt){ const o=U.on; o.t+=dt; if(o.m==='ring'){ if((o.beat-=dt)<0){ o.beat=2.6; snd.ring?.(); buzz([420,180,420]); app.HU.hear?.(me.x,me.z,17); if(!app.HU.list.length&&Math.random()<.5) app.HU.due?.(Math.random()<.5?'crawler':'guard',rand(5,9)); } if(o.t>15){ note('missed',o.q.id); const q=o.q; stop(true); if(!q.again) Q.push({...q,again:true,must:false,at:G.t+rand(30,50)}); else done(q.id); text('부재중 전화',FROM[q.id]); } return; }
    if(!o.w){ if(o.end&&o.t>o.end){ const id=o.q.id; stop(); after(id); } return; } $('state').textContent='통화 중 '+clock(o.t); while(o.n<o.w.c.length&&o.t>=o.w.c[o.n][0]){ const w=$('words'); w.hidden=false; w.textContent=o.w.c[o.n++][1]; } if((o.beat-=dt)<0){ o.beat=1.6; app.HU.noise(me.x,me.z,4); } if(o.t>o.w.t+.25){ const id=o.q.id; note('over',id); stop(true); snd.hang?.(); after(id); } }
  // ---------- messages
  function text(from,words,img,alarm){ msg={t:0,img}; card(from,alarm?'':'지금',words,'text'+(alarm?' alarm':'')); const i=$('thumb'); i.hidden=!img; if(img) i.src=img; alarm?snd.alarm?.():snd.ping?.(); buzz(alarm?[300,120,300,120,500]:[90,60,90]); app.HU.hear?.(me.x,me.z,alarm?19:9); note('message',from); }
  function hideMsg(){ if(!msg) return; msg=null; if(!U.on) away(); $('thumb').hidden=true; }
  // a picture of you, taken just now from behind
  function behind(){ let B=null; for(let k=-9;k<=9;k++){ const a=me.yaw+Math.PI+k*.11,h=M.cast([me.x,1.4,me.z],[Math.sin(a),0,-Math.cos(a)],5.2,8),d=Math.min(h?h.t-.35:4.9,4.6),v=d-Math.abs(k)*.09; if(!B||v>B.v) B={a,d,v}; } if(B.d<1.5) return null; const x=me.x+Math.sin(B.a)*B.d,z=me.z-Math.cos(B.a)*B.d, man={k:'man',x:me.x,y:0,z:me.z,yaw:Math.PI-me.yaw,s:1,far:60}, own=app.BO.list.filter(f=>f.on); for(const f of own) f.on=false; const c=app.shoot({x,z,y:1.36,yaw:B.a+Math.PI+rand(-.05,.05),pitch:-.07,roll:rand(-.05,.05),fov:B.d>3?52:66,torch:0,expo:Math.max(9,app.expo()*1.05),extra:[man],fx:{style:1}},640,360); for(const f of own) f.on=true; return c.toDataURL('image/jpeg',.82); }
  U.behind=behind;
  // ---------- every frame
  U.step=dt=>{ if(U.on) calling(dt); if(msg){ msg.t+=dt; if(msg.t>(msg.img?11:8)) hideMsg(); } if((wait-=dt)>0) return; wait=.4; if(U.on||G.veil>0||app.HU.scene||app.drawing?.()||app.hide?.moving()) return; const k=Q.findIndex(q=>G.t>=q.at); if(k<0) return; const q=Q.splice(k,1)[0]; if(q.k==='call'){ if(U.did.has(q.id)) return; ring(q); return; } done(q.id);
    if(q.k==='photo'){ const i=behind(); if(i) text(...TEXT.behind(),i); else { U.did.delete(q.id); Q.push({...q,at:G.t+4}); } } else { const id=q.id.replace(/\d+$/,''), t=(TEXT[q.id]||TEXT[id])(); text(t[0],t[1],null,id==='find'); } };
  $('yes')?.addEventListener('click',()=>{ snd.wake(); U.take(); }); $('no')?.addEventListener('click',()=>{ snd.wake(); U.deny(); }); if(!app.touch){ $('yes').title='받기'+KEYS[0]; $('no').title='끊기'+KEYS[1]; }
  $('phone')?.addEventListener('click',e=>{ if(!msg||e.target.closest('button')) return; const m=msg, f=$('from').textContent, w=$('words').textContent; hideMsg(); if(m.img) app.tale?.photo(m.img,f,w+'. 방금 내 뒤에서 찍은 사진이에요.',()=>{ const a=me.yaw+Math.PI; setTimeout(()=>snd.boot?.(me.x+Math.sin(a)*3,me.z-Math.cos(a)*3,.7),250); }); });
  addEventListener('keydown',e=>{ if(e.repeat||!U.on||G.read) return; if(e.code==='Enter'&&U.on.m==='ring'){ e.preventDefault(); U.take(); } else if(e.code==='Backspace'){ e.preventDefault(); U.deny(); } });
  U.text=text; U.ring=ring; U.queue=()=>Q; return U; }
