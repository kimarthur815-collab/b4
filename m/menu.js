// the menu, on the first screen and when the game is halted: go on, the keys, the number of this maze to give to a friend, sound. and how far one came
export function menu(app,FRONT){
  const {RUN,$,snd,touch}=app, U={on:false,mode:'first'}, box=$('menu'), list=$('list'); let page='', typed='', best={lv:0,outs:0}, busy=false, hit=-1e9;
  try{ best={...best,...JSON.parse(localStorage.getItem('b4-best'))}; }catch(e){}
  const keep=()=>{ try{ localStorage.setItem('b4-best',JSON.stringify(best)); }catch(e){} };
  U.record=out=>{ if(RUN.lv>best.lv){ best.lv=RUN.lv; keep(); } if(!out) return false; best.outs++; const m=mins(), first=!best.min||m<best.min; if(first) best.min=m; keep(); return first; };
  const mins=()=>Math.max(1,Math.round((RUN.t||0)/60)), floor=(n=RUN.lv)=>`지하 ${4-n%4}층`;
  // ---------- what can be done, and with what
  const pic=id=>`<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">${$(id).querySelector('svg').innerHTML.replace(/<path class="beam".*?\/?>(<\/path>)?/,'')}</svg>`;
  const HOW=touch?[['걷기','화면 왼쪽을 끌기'],['뛰기','왼쪽을 원 밖으로 멀리 밀기'],['둘러보기','화면 오른쪽을 끌기'],['엘리베이터',pic('key')+'부르기. 천장에 켜지는 초록 등을 따라간다'],['손전등',pic('lamp')+'건전지는 벽에 걸린 비상조명등에 있다'],['숨기','사물함이나 차 가까이에서'],['숨 참기','숨어서 누르고 있기']]
    :[['걷기','<kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd>'],['뛰기','<kbd>Shift</kbd>'],['둘러보기','마우스'],['엘리베이터','<kbd>E</kbd>부르기. 천장에 켜지는 초록 등을 따라간다'],['손전등','<kbd>F</kbd>건전지는 벽에 걸린 비상조명등에 있다'],['숨기, 전화','<kbd>E</kbd>'],['숨 참기','<kbd>스페이스</kbd>누르고 있기'],['메뉴','<kbd>Esc</kbd>']];
  $('how').innerHTML=HOW.map(([a,b])=>`<dt>${a}</dt><dd>${b}</dd>`).join('');
  // ---------- drawing it
  const sound=()=>{ $('loud').textContent=snd.on?'켬':'끔'; }; U.sound=sound;
  function paint(){ const first=U.mode==='first', far=RUN.lv>0; box.classList.toggle('halt',!first); if(!busy) $('go').innerHTML=first?(far?`이어하기<small>${floor()}</small>`:'시작'):'계속하기'; $('again').hidden=!first||!far; $('which').textContent=RUN.seed; sound();
    $('here').innerHTML=`${floor()}<small>${mins()}분째${RUN.n?`, ${RUN.n}번 붙잡힘`:''}</small>`; $('num').textContent=RUN.seed; $('score').textContent=best.outs?`탈출 ${best.outs}번, 가장 빠른 기록 ${best.min}분`:''; }
  function turn(p){ page=p; if(p) box.dataset.page=p; else delete box.dataset.page; const mine=p==='pad'?'num':p; for(const b of list.querySelectorAll('button')) b.setAttribute('aria-current',b.dataset.id===mine); if(p!=='num') $('note2').textContent=''; if(p==='pad'){ typed=''; show(); } if(U.mode==='first') FRONT.dark(!!p); }
  // ---------- on the first screen
  U.first=()=>{ U.on=true; U.mode='first'; paint(); box.classList.add('on'); };
  // how much is there already; pressed before it is all there, the button stays lit and the game begins by itself
  U.load=k=>{ if(U.mode!=='first') return; const g=$('go'); let s=g.querySelector('small.k'); if(k>=1){ s?.remove(); return; } if(!s){ s=document.createElement('small'); s.className='k'; g.append(s); } s.textContent=Math.floor(k*100)+'%'; };
  U.wait=()=>{ busy=true; $('go').classList.add('lit'); };
  U.away=()=>{ U.on=false; turn(''); box.classList.add('cut'); box.classList.remove('on'); setTimeout(()=>{ box.classList.remove('cut'); $('go').classList.remove('lit'); busy=false; U.mode='halt'; paint(); },1500); };
  U.fail=t=>{ $('msg').textContent=t; box.classList.add('on','broken'); };
  // ---------- while playing
  U.open=()=>{ const G=app.G; if(U.on||!G||U.mode==='first'||G.hold||app.HU?.scene||app.hide?.moving()) return false; U.on=true; app.release?.(); app.freeMouse?.(); G.hold=G.read=true; document.body.classList.add('reading'); paint(); turn(''); box.classList.add('on'); if(!touch) $('go').focus({preventScroll:true}); return true; };
  U.close=()=>{ if(!U.on||U.mode==='first') return; U.on=false; turn(''); box.classList.remove('on'); box.classList.add('cut'); setTimeout(()=>box.classList.remove('cut'),60); app.G.hold=app.G.read=false; document.body.classList.remove('reading'); app.catchMouse?.(true); };
  // the number goes to a friend: the phone's own sheet first, the clipboard next, and else it can be read out
  U.send=async()=>{ const web=/^https?:/.test(location.protocol)&&!/claude/.test(location.hostname)&&window.top===window, url=web?location.origin+location.pathname+'#'+RUN.seed:'', text=`B4 미로 번호 ${RUN.seed}. ${best.outs?`나는 ${best.min}분 만에 탈출했어.`:'나는 아직 못 나갔어.'} 같은 미로에서 먼저 나가는 사람이 이기는 거야.`; try{ if(navigator.share){ await navigator.share(url?{text,url}:{text}); return; } }catch(e){ if(e.name==='AbortError') return; } try{ await navigator.clipboard.writeText(url?text+' '+url:text); $('note2').textContent='복사했다. 친구한테 붙여 넣자.'; }catch(e){ $('note2').textContent=`친구한테 이 번호를 알려 주자: ${RUN.seed}`; } };
  // ---------- another number, on the buttons of an elevator
  const good=()=>+typed>0&&+typed<100000, show=()=>{ $('typed').textContent=typed||'00000'; $('typed').classList.toggle('empty',!typed); $('goto').disabled=!good(); };
  const digit=d=>{ if(d==='x') typed=typed.slice(0,-1); else if(typed.length<5&&!(typed===''&&d==='0')) typed+=d; snd.click(); show(); };
  for(const d of ['1','2','3','4','5','6','7','8','9','x','0','go']){ const b=document.createElement('button'); b.type='button'; b.textContent=d==='x'?'지움':d==='go'?'시작':d; if(d==='x'||d==='go') b.className='word'; if(d==='go') b.id='goto'; b.addEventListener('click',()=>{ snd.wake(); if(d!=='go') digit(d); else if(good()) other(+typed); }); $('digits').append(b); }
  const other=n=>U.mode==='first'?U.start?.(n):app.anew(n);
  // begins a maze from its top floor; everything that belonged to the old one is put away
  U.wipe=n=>{ try{ for(const k of ['b4-maze2','b4-marks','b4-tale','b4-calls','b4-bat']) localStorage.removeItem(k); if(n) localStorage.setItem('b4-maze2',JSON.stringify({seed:n,lv:0})); }catch(e){} try{ if(location.hash) history.replaceState(null,'',location.pathname+location.search); }catch(e){} };
  app.anew=n=>{ U.wipe(n); location.reload(); };
  // ---------- pressing
  const DO={ go:()=>U.mode==='first'?U.start?.(0):U.close(), again:()=>U.start?.(-1), keys:()=>turn(page==='keys'?'':'keys'), num:()=>turn(page==='num'?'':'num'), made:()=>turn('made'), sound:()=>{ snd.toggle(); sound(); }, out:()=>{ app.save(); location.reload(); } };
  for(const k of ['pointerup','touchend']) addEventListener(k,()=>{ if(U.on) snd.wake(); },{capture:true}); /* on a phone only the lifted finger counts as permission to make a sound */
  box.addEventListener('click',e=>{ if(!U.on) return; snd.wake(); if(U.mode==='first') U.tap?.(); const b=e.target.closest('button'), id=b?.dataset.id, now=performance.now(); if(b) hit=now; /* one touch arrives twice, and the second time the button may be gone */ if(id&&DO[id]){ if(id==='sound'){ DO.sound(); snd.click(); } else { snd.click(); DO[id](); } } else if(!b&&!e.target.closest('a')&&page&&now-hit>700) turn(page==='pad'?'num':''); });
  $('send').addEventListener('click',U.send); $('other').addEventListener('click',()=>{ snd.click(); turn('pad'); }); $('halt').addEventListener('click',()=>{ snd.wake(); if(U.open()) snd.click(); });
  // with keys: up and down, enter; escape goes back one step
  addEventListener('keydown',e=>{ if(e.metaKey||e.ctrlKey||e.altKey||/^F\d/.test(e.key)) return; if(!U.on){ if(!e.repeat&&(e.code==='Escape'||e.code==='KeyN')&&U.open()) e.preventDefault(); return; } e.stopPropagation(); snd.wake(); const c=e.code, L=[...box.querySelectorAll('button')].filter(b=>b.offsetParent&&!b.disabled), i=L.indexOf(document.activeElement);
    if(page==='pad'&&/^[0-9]$/.test(e.key)){ digit(e.key); return; } if(page==='pad'&&c==='Backspace'){ digit('x'); return; } if(page==='pad'&&c==='Enter'&&good()&&(i<0||!L[i].closest('#digits'))){ e.preventDefault(); other(+typed); return; }
    const d=c==='ArrowDown'||c==='ArrowRight'||c==='KeyS'?1:c==='ArrowUp'||c==='ArrowLeft'||c==='KeyW'?-1:0; if(d){ e.preventDefault(); L[i<0?(d>0?0:L.length-1):(i+d+L.length)%L.length]?.focus(); return; }
    if((c==='Enter'||c==='Space'||c==='KeyE')&&!e.repeat){ e.preventDefault(); (i<0?$('go'):L[i]).click(); return; } if(c==='Escape'&&!e.repeat){ e.preventDefault(); if(page) turn(page==='pad'?'num':''); else U.close(); } if(c==='KeyM'&&!e.repeat) DO.sound(); },{capture:true});
  return U; }
