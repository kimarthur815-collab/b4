// the notebook: how to play, the number of this maze to give to a friend, and how far one came
export function book(app,G){
  const {RUN,$,snd}=app, U={on:false}; let typed='', best={lv:0,outs:0};
  try{ best={...best,...JSON.parse(localStorage.getItem('b4-best'))}; }catch(e){}
  const keep=()=>{ try{ localStorage.setItem('b4-best',JSON.stringify(best)); }catch(e){} };
  U.record=out=>{ if(RUN.lv>best.lv){ best.lv=RUN.lv; keep(); } if(!out) return false; best.outs++; const m=Math.max(1,Math.round((RUN.t||0)/60)), first=!best.min||m<best.min; if(first) best.min=m; keep(); return first; };
  const mins=()=>Math.max(1,Math.round((RUN.t||0)/60));
  const HOW=app.touch?[['왼쪽 끌기','걷기. 원 밖으로 멀리 밀면 뛴다'],['오른쪽 끌기','둘러보기'],['손전등 버튼','켜고 끄기. 건전지는 벽에 걸린 비상조명등에 있다'],['엘리베이터 버튼','부르기. 띵 소리가 나는 쪽으로 가면 된다'],['사물함, 차','가까이 가면 숨을 수 있다']]:[['W A S D','걷기'],['Shift','뛰기'],['마우스','둘러보기. Esc를 누르면 화살표가 나온다'],['F','손전등. 건전지는 벽에 걸린 비상조명등에 있다'],['E','엘리베이터 부르기, 타기, 숨기, 전화 받기'],['Space','숨 참기'],['N','수첩']];
  function paint(){ const L=$('keys'); if(!L.firstChild) for(const [a,b] of HOW){ const t=document.createElement('dt'),d=document.createElement('dd'); t.textContent=a; d.textContent=b; L.append(t,d); }
    $('num').textContent=RUN.seed; $('score').innerHTML=`지금 ${app.floor()}, ${mins()}분째, 붙잡힌 횟수 ${RUN.n||0}번${best.outs?`<br>탈출 ${best.outs}번, 가장 빠른 기록 ${best.min}분`:''}`; }
  const page=n=>{ $('mine').hidden=n!=='mine'; $('pad').hidden=n!=='pad'; };
  U.open=()=>{ if(G.hold||app.HU?.scene||app.hide?.moving()) return; U.on=true; app.release?.(); app.freeMouse?.(); G.hold=G.read=true; document.body.classList.add('reading'); $('book').hidden=false; $('note2').textContent=''; page('mine'); paint(); snd.paper?.('note'); $('bookshut').focus({preventScroll:true}); };
  const close=()=>{ if(!U.on) return; U.on=false; $('book').hidden=true; G.hold=G.read=false; document.body.classList.remove('reading'); }; U.close=close;
  // the number goes to a friend: the phone's own sheet first, the clipboard next, and else it can be read out
  U.send=async()=>{ const web=/^https?:/.test(location.protocol)&&!/claude/.test(location.hostname)&&window.top===window, url=web?location.origin+location.pathname+'#'+RUN.seed:'', text=`B4 미로 번호 ${RUN.seed}. ${best.outs?`나는 ${best.min}분 만에 탈출했어.`:'나는 아직 못 나갔어.'} 같은 미로에서 먼저 나가는 사람이 이기는 거야.`; try{ if(navigator.share){ await navigator.share(url?{text,url}:{text}); return; } }catch(e){ if(e.name==='AbortError') return; } try{ await navigator.clipboard.writeText(url?text+' '+url:text); $('note2').textContent='복사했다. 친구한테 붙여 넣자.'; }catch(e){ $('note2').textContent=`친구한테 이 번호를 알려 주자: ${RUN.seed}`; } };
  const show=()=>{ $('typed').textContent=typed||'번호'; $('typed').classList.toggle('empty',!typed); $('goto').disabled=!(+typed>0&&+typed<100000); };
  const digit=d=>{ if(d==='x') typed=typed.slice(0,-1); else if(typed.length<5&&!(typed===''&&d==='0')) typed+=d; snd.click(); show(); };
  // begins a maze from its top floor; everything that belonged to the old one is put away
  app.anew=n=>{ try{ for(const k of ['b4-maze2','b4-marks','b4-tale','b4-calls','b4-bat']) localStorage.removeItem(k); if(n) localStorage.setItem('b4-maze2',JSON.stringify({seed:n,lv:0})); }catch(e){} try{ if(location.hash) history.replaceState(null,'',location.pathname+location.search); }catch(e){} location.reload(); };
  if($('digits')) for(const d of ['1','2','3','4','5','6','7','8','9','x','0']){ const b=document.createElement('button'); b.type='button'; b.textContent=d==='x'?'지움':d; b.addEventListener('click',()=>digit(d)); $('digits').append(b); }
  $('open')?.addEventListener('click',()=>{ snd.wake(); U.open(); }); $('bookshut')?.addEventListener('click',close); $('book')?.addEventListener('click',e=>{ if(e.target===$('book')) close(); }); $('send')?.addEventListener('click',U.send); $('other')?.addEventListener('click',()=>{ typed=''; show(); page('pad'); }); $('back')?.addEventListener('click',()=>page('mine')); $('goto')?.addEventListener('click',()=>app.anew(+typed));
  addEventListener('keydown',e=>{ if(e.repeat) return; if(!U.on){ if(e.code==='KeyN'&&!G.hold) U.open(); return; } if(e.code==='Escape'||e.code==='KeyN'){ e.preventDefault(); close(); return; } if(!$('pad').hidden){ if(/^[0-9]$/.test(e.key)) digit(e.key); else if(e.code==='Backspace') digit('x'); else if(e.code==='Enter'&&!$('goto').disabled) app.anew(+typed); } });
  U.dot=()=>{}; return U; }
