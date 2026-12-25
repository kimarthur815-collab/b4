// the menu, on the first screen and when the game is halted: go on, the keys, the number of this maze to give to a friend, sound. and how far one came
export function menu(app,FRONT){
  const {RUN,$,snd,touch}=app, U={on:false,mode:'first'}, box=$('menu'), list=$('list'); let page='', typed='', best={lv:0,outs:0}, busy=false, hit=-1e9;
  try{ best={...best,...JSON.parse(localStorage.getItem('b4-best'))}; }catch(e){}
  const mins=()=>Math.max(1,Math.round((RUN.t||0)/60)), clock=s=>{ s=Math.round(s); return s<60?`${s}초`:`${Math.floor(s/60)}분${s%60?` ${s%60}초`:''}`; }, floor=(n=RUN.lv)=>`지하 ${4-n%4}층`;
  const keep=()=>{ try{ localStorage.setItem('b4-best',JSON.stringify(best)); }catch(e){} };
  // somebody sent his time along with the number: that is what has to be beaten
  let rival=null; try{ rival=JSON.parse(localStorage.getItem('b4-rival')); const [n,s]=location.hash.slice(1).split('.'); if(+s>0&&+n===RUN.seed) localStorage.setItem('b4-rival',JSON.stringify(rival={seed:+n,sec:+s})); }catch(e){} if(rival?.seed!==RUN.seed) rival=null; U.rival=()=>rival?.seed===RUN.seed&&RUN.lv<4?rival.sec:0; U.clock=clock;
  U.record=out=>{ if(RUN.dev) return false; if(RUN.lv>best.lv){ best.lv=RUN.lv; keep(); } if(!out) return false; best.outs++; const s=Math.max(1,Math.round(RUN.t||0)), first=!(best.sec||best.min)||s<(best.sec||best.min*60); if(first){ best.sec=s; best.min=mins(); } keep(); return first; };
  // ---------- what can be done, and with what
  const pic=id=>`<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">${$(id).querySelector('svg').innerHTML.replace(/<path class="beam".*?\/?>(<\/path>)?/,'')}</svg>`;
  const HOW=touch?[['걷기','화면 왼쪽을 끌기'],['뛰기','왼쪽을 원 밖으로 멀리 밀기'],['둘러보기','화면 오른쪽을 끌기'],['엘리베이터',pic('key')+'부르기. 천장에 켜지는 초록 등을 따라간다'],['손전등',pic('lamp')+'건전지는 벽에 걸린 비상조명등에 있다'],['숨기','사물함이나 차 가까이에서'],['숨 참기','숨어서 누르고 있기']]
    :[['걷기','<kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd>'],['뛰기','<kbd>Shift</kbd>'],['둘러보기','마우스'],['엘리베이터','<kbd>E</kbd>부르기. 천장에 켜지는 초록 등을 따라간다'],['손전등','<kbd>F</kbd>건전지는 벽에 걸린 비상조명등에 있다'],['숨기, 전화','<kbd>E</kbd>'],['숨 참기','<kbd>스페이스</kbd>누르고 있기'],['메뉴','<kbd>Esc</kbd>']];
  $('step1').innerHTML=(touch?pic('key')+' 버튼으로':'<kbd>E</kbd>로')+' 엘리베이터를 부르고, 천장에 켜지는 초록 유도등을 따라간다'; $('step2').innerHTML=touch?'엘리베이터에 타면 \'문&nbsp;닫기\'를 누른다. 괴물이 문을 붙잡으면 마구 누른다':'엘리베이터에 타서 <kbd>E</kbd>로 문을 닫는다. 괴물이 문을 붙잡으면 마구 누른다';
  $('how').innerHTML=HOW.map(([a,b])=>`<dt>${a}</dt><dd>${b}</dd>`).join('');
  // ---------- what can be set. easy, as it is, hard: how fast they are, how long until the next one comes, how many at once, breath, battery, how long the lamps burn, how the doors push back
  const HARD=[{id:0,name:'쉬움',say:'괴물이 느리고 뜸하게 나온다. 숨과 건전지가 오래간다. 유도등이 안 꺼진다.',speed:.86,gap:1.6,most:-1,wind:1.35,bat:1.5,see:.8,guide:1.7,push:1.3,pull:.8,rush:.6,moves:-1,hush:3.8},{id:1,name:'보통',say:'괴물이 제 속도로 쫓아온다. 유도등이 안 꺼진다.',speed:1,gap:1,most:0,wind:1,bat:1,see:1,guide:1,push:1,pull:1,rush:1,moves:0,hush:2.8},{id:2,name:'어려움',say:'괴물이 빠르고 자주 나온다. 유도등이 금방 꺼진다.',speed:1.1,gap:.62,most:1,wind:.85,bat:.72,see:1.2,guide:.65,push:.92,pull:1.1,rush:1.6,moves:1,hush:2.1}];
  const set={hard:1,sens:5,shake:1}; try{ Object.assign(set,JSON.parse(localStorage.getItem('b4-set'))); }catch(e){} if(!HARD[set.hard]) set.hard=1;
  // caught twice on the same floor: from now on it gets a little easier there. nobody is told
  const soft=h=>{ const n=RUN.cl===RUN.lv?RUN.c||0:0, m=n<2?0:n<3?.6:1; return m?{...h,speed:h.speed*(1-.13*m),gap:h.gap*(1+.5*m),see:h.see*(1-.3*m),most:h.most-(m<1?0:1),push:h.push*(1+.2*m),pull:h.pull*(1-.15*m),rush:h.rush*(1-.4*m),near:m}:h; }; U.ease=()=>{ app.hard=soft(HARD[set.hard]); };
  const apply=()=>{ U.ease(); app.sens=Math.pow(2,(set.sens-5)/3); app.shake=set.shake; if(U.mode==='halt') RUN.d=Math.min(RUN.d??9,set.hard); /* what counts is the easiest it ever was */ };
  const settings=()=>{ $('level').textContent=HARD[set.hard].name; $('hardly').textContent=HARD[set.hard].say; const now={hard:set.hard,shake:set.shake,sound:snd.on?1:0}; for(const d of box.querySelectorAll('[data-set]')) for(const b of d.querySelectorAll('button')) b.setAttribute('aria-pressed',+b.dataset.v===now[d.dataset.set]); const r=$('sens'); r.value=set.sens; r.style.setProperty('--v',(set.sens-1)/9); };
  const change=(k,v)=>{ if(k==='sound'){ if(!!v!==snd.on) snd.toggle(); } else { set[k]=v; try{ localStorage.setItem('b4-set',JSON.stringify(set)); }catch(e){} apply(); } settings(); }; U.sound=settings; apply();
  $('sens').addEventListener('input',e=>change('sens',+e.target.value));
  // ---------- drawing it
  function paint(){ const first=U.mode==='first', far=RUN.lv>0; box.classList.toggle('halt',!first); if(!busy) $('go').innerHTML=first?(far?`이어하기<small>${floor()}</small>`:'시작'):'계속하기'; $('again').hidden=!first||!far; $('newly').textContent=first&&!told&&!far&&!best.lv&&!best.outs?'처음이면 여기부터':''; $('which').textContent=RUN.seed+(U.rival()?`  친구 기록 ${clock(U.rival())}`:''); settings();
    $('here').innerHTML=`${floor()}<small>${mins()}분째${RUN.n?`, ${RUN.n}번 붙잡힘`:''}</small>`; $('num').textContent=RUN.seed; $('score').textContent=[U.rival()?`이 미로의 친구 기록 ${clock(U.rival())}`:'',best.outs?`탈출 ${best.outs}번, 가장 빠른 기록 ${best.sec?clock(best.sec):best.min+'분'}`:''].filter(Boolean).join('. '); }
  // what it is about, the keys, who lives here: one page, three sheets. who has never played is told where to begin
  let sheet='goal', told=false; try{ told=!!localStorage.getItem('b4-told'); }catch(e){} const tab=k=>{ sheet=k; for(const b of $('tabs').children){ const on=b.dataset.tab===k; b.setAttribute('aria-pressed',on); $(b.dataset.tab).classList.toggle('gone',!on); } }; tab(sheet);
  function turn(p){ page=p; if(p==='help'&&!told){ told=true; $('newly').textContent=''; try{ localStorage.setItem('b4-told','1'); }catch(e){} } if(p) box.dataset.page=p; else delete box.dataset.page; const mine=p==='pad'?'num':p; for(const b of list.querySelectorAll('button')) b.setAttribute('aria-current',b.dataset.id===mine); if(p!=='num') $('note2').textContent=''; if(p==='pad'){ typed=''; show(); } if(U.mode==='first') FRONT.dark(!!p); }
  // ---------- on the first screen
  U.first=()=>{ U.on=true; U.mode='first'; paint(); box.classList.add('on'); };
  // how much is there already; pressed before it is all there, the button stays lit and the game begins by itself
  U.load=k=>{ if(U.mode!=='first') return; const g=$('go'); let s=g.querySelector('small.k'); if(k>=1){ s?.remove(); return; } if(!s){ s=document.createElement('small'); s.className='k'; g.append(s); } s.textContent=Math.floor(k*100)+'%'; };
  U.wait=()=>{ busy=true; $('go').classList.add('lit'); };
  U.away=()=>{ U.on=false; turn(''); box.classList.add('cut'); box.classList.remove('on'); setTimeout(()=>{ box.classList.remove('cut'); $('go').classList.remove('lit'); busy=false; U.mode='halt'; paint(); },1500); };
  U.fail=t=>{ $('msg').textContent=t; box.classList.add('on','broken'); };
  // ---------- while playing
  let held=false; /* a game of one of them can be halted as well, but not while it is dark or a film runs */ const theirs=()=>!!(app.playing?.()||app.box?.on), game=()=>theirs()&&!app.G.dark&&!app.film?.on; U.open=()=>{ const G=app.G; if(U.on||!G||U.mode==='first'||G.hold&&!game()||app.HU?.scene||app.hide?.moving()) return false; U.on=true; held=G.hold; app.release?.(); app.freeMouse?.(); G.hold=G.read=true; app.phone?.wait?.(true); document.body.classList.add('reading'); paint(); turn(''); box.classList.add('on'); if(!touch) $('go').focus({preventScroll:true}); return true; };
  U.close=()=>{ if(!U.on||U.mode==='first') return; U.on=false; turn(''); box.classList.remove('on'); box.classList.add('cut'); setTimeout(()=>box.classList.remove('cut'),60); app.G.hold=held&&theirs(); app.G.read=false; app.phone?.wait?.(false); document.body.classList.remove('reading'); app.catchMouse?.(true); };
  // the number goes to a friend: the phone's own sheet first, the clipboard next, and else it can be read out
  const pass=async(text,frag,note)=>{ const web=/^https?:/.test(location.protocol)&&!/claude/.test(location.hostname)&&window.top===window, url=web?location.origin+location.pathname+'#'+frag:''; try{ if(navigator.share){ await navigator.share(url?{text,url}:{text}); return; } }catch(e){ if(e.name==='AbortError') return; } try{ await navigator.clipboard.writeText(url?text+' '+url:text); note.textContent='복사했다. 친구한테 붙여 넣자.'; }catch(e){ note.textContent=`친구한테 이 번호를 알려 주자: ${RUN.seed}`; } };
  U.send=()=>pass(`B4 미로 번호 ${RUN.seed}. ${best.outs?`나는 ${best.sec?clock(best.sec):best.min+'분'} 만에 탈출했어.`:'나는 아직 못 나갔어.'} 같은 미로에서 먼저 나가는 사람이 이기는 거야.`,RUN.seed,$('note2'));
  // the time goes along behind the number, so that the friend sees what he has to beat
  U.tell=()=>pass(`B4에서 ${clock(RUN.t||0)} 만에 나왔어. ${RUN.n?RUN.n+'번 붙잡혔고':'한 번도 안 붙잡혔고'} 난이도는 ${HARD[RUN.d??1].name}. 같은 미로에서 이겨 봐.`,RUN.seed+'.'+Math.max(1,Math.round(RUN.t||0)),$('sent'));
  // ---------- another number, on the buttons of an elevator
  const good=()=>+typed>0&&+typed<100000, show=()=>{ $('typed').textContent=typed||'00000'; $('typed').classList.toggle('empty',!typed); $('goto').disabled=!good(); };
  const digit=d=>{ if(d==='x') typed=typed.slice(0,-1); else if(typed.length<5&&!(typed===''&&d==='0')) typed+=d; snd.click(); show(); };
  for(const d of ['1','2','3','4','5','6','7','8','9','x','0','go']){ const b=document.createElement('button'); b.type='button'; b.textContent=d==='x'?'지움':d==='go'?'시작':d; if(d==='x'||d==='go') b.className='word'; if(d==='go') b.id='goto'; b.addEventListener('click',()=>{ snd.wake(); if(d!=='go') digit(d); else if(good()) other(+typed); }); $('digits').append(b); }
  const other=n=>U.mode==='first'?U.start?.(n):app.anew(n);
  // begins a maze from its top floor; everything that belonged to the old one is put away
  U.wipe=n=>{ try{ for(const k of ['b4-maze2','b4-marks','b4-tale','b4-calls','b4-bat']) localStorage.removeItem(k); if(n) localStorage.setItem('b4-maze2',JSON.stringify({seed:n,lv:0})); }catch(e){} try{ if(location.hash) history.replaceState(null,'',location.pathname+location.search); }catch(e){} };
  app.anew=n=>{ U.wipe(n); if(n===app.secret) app.dev?.unlock(); if(n===app.secret) try{ localStorage.setItem('b4-maze2',JSON.stringify({seed:n,lv:0,ring:true})); }catch(e){} location.reload(); };
  // ---------- pressing
  const DO={ go:()=>U.mode==='first'?U.start?.(0):U.close(), again:()=>U.start?.(-1), help:()=>turn(page==='help'?'':'help'), num:()=>turn(page==='num'?'':'num'), made:()=>turn('made'), set:()=>turn(page==='set'?'':'set'), out:()=>{ app.save(); location.reload(); } };
  for(const k of ['pointerup','touchend']) addEventListener(k,()=>{ if(U.on) snd.wake(); },{capture:true}); /* on a phone only the lifted finger counts as permission to make a sound */
  box.addEventListener('click',e=>{ if(!U.on) return; snd.wake(); if(U.mode==='first') U.tap?.(); const b=e.target.closest('button'), id=b?.dataset.id, now=performance.now(); if(b) hit=now; /* one touch arrives twice, and the second time the button may be gone */ if(id&&DO[id]){ snd.click(); DO[id](); } else if(b?.dataset.tab){ snd.click(); tab(b.dataset.tab); } else if(b?.closest('[data-set]')){ change(b.closest('[data-set]').dataset.set,+b.dataset.v); snd.click(); } else if(!b&&!e.target.closest('a,#set,#help')&&page&&now-hit>700) turn(page==='pad'?'num':''); });
  $('send').addEventListener('click',U.send); $('other').addEventListener('click',()=>{ snd.click(); turn('pad'); }); $('halt').addEventListener('click',()=>{ snd.wake(); if(U.open()) snd.click(); });
  // with keys: up and down, enter; escape goes back one step
  addEventListener('keydown',e=>{ if(e.metaKey||e.ctrlKey||e.altKey||/^F\d/.test(e.key)) return; if(!U.on){ if(!e.repeat&&(e.code==='Escape'||e.code==='KeyN')&&U.open()) e.preventDefault(); return; } e.stopPropagation(); snd.wake(); const c=e.code, L=[...box.querySelectorAll('button,input')].filter(b=>b.offsetParent&&!b.disabled), i=L.indexOf(document.activeElement);
    if(page==='pad'&&/^[0-9]$/.test(e.key)){ digit(e.key); return; } if(page==='pad'&&c==='Backspace'){ digit('x'); return; } if(page==='pad'&&c==='Enter'&&good()&&(i<0||!L[i].closest('#digits'))){ e.preventDefault(); other(+typed); return; }
    if(L[i]?.type==='range'&&/^Arrow(Left|Right)$/.test(c)){ e.preventDefault(); change('sens',Math.max(1,Math.min(10,set.sens+(c==='ArrowRight'?1:-1)))); return; }
    const d=c==='ArrowDown'||c==='ArrowRight'||c==='KeyS'?1:c==='ArrowUp'||c==='ArrowLeft'||c==='KeyW'?-1:0; if(d){ e.preventDefault(); L[i<0?(d>0?0:L.length-1):(i+d+L.length)%L.length]?.focus(); return; }
    if((c==='Enter'||c==='Space'||c==='KeyE')&&!e.repeat){ e.preventDefault(); if(L[i]?.type!=='range') (i<0?$('go'):L[i]).click(); return; } if(c==='Escape'&&!e.repeat){ e.preventDefault(); if(page) turn(page==='pad'?'num':''); else U.close(); } if(c==='KeyM'&&!e.repeat) change('sound',snd.on?0:1); },{capture:true});
  return U; }
