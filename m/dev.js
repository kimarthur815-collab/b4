// F1: to look at what has been built without having to walk to it. which game is played, what lies in the hand, who comes, which floor it is.
// it only opens where the hidden number has been typed once. a telephone has no F1: there a word in the corner does it
import {KINDS} from './hunt.js';
export function dev(app){
  const {RUN,me,$,snd,M,touch}=app, U={on:false}, KEY='b4-dev', may=()=>{ try{ return localStorage.getItem(KEY)==='1'; }catch(e){ return !!RUN.ring; } }; let word=null, box=null, want=false, coming=null, ready=false; const B={}, G=()=>app.G, HU=()=>app.HU;
  const wait=s=>new Promise(r=>setTimeout(r,s*1000)), say=(t,s=3)=>G().say(t,s);
  // from now on nothing of this maze is written down: what is done here is not how far one came
  const open_=()=>{ RUN.dev=true; RUN.ring=true; return coming??=(async()=>{ while(!app.came||!app.BO.C||!app.BO.dressed) await wait(.2); await app.hidden(); ready=true; paint(); })(); };
  const clear=()=>{ for(const b of [...HU().list]) HU().gone(b,'by hand'); };
  const play=who=>{ if(HU().scene) return; G().hold=true; app.release?.(); G().bout(who,clear); };
  const drawn=()=>app.novel?.ready?play('woman'):say('지금은 열 수 없어');
  const call=who=>{ const r=HU().ask(who); if(r==='narrow') say('여긴 너무 좁아. 조금 더 걸어가자'); };
  const floor=async n=>{ const f=$('floor'), g=G(); f.className='cut on'; f.innerHTML=''; g.hold=g.dark=true; app.veil(1); g.veil=0; try{ clear(); RUN.lv=n; RUN.pw=0; RUN.gone={}; HU().settle(n); /* as if one had come up from below */ M.setSeed(RUN.seed,n); app.marks.fresh(); app.fresh(); g.enter(true); await wait(.05); await app.light(); }catch(e){ console.error(e); } g.dark=false; app.lift?.doors(); f.className='wake'; g.hold=false; setTimeout(()=>{ if(!g.hold){ f.innerHTML=''; f.className=''; } },1500); };
  /* into the elevator at once, with somebody on its roof */ const hop=who=>{ app.roof.want=who; if(!app.lift.hop()){ app.roof.want=null; say(RUN.lv%4===3?'지하 1층에서는 더 올라갈 층이 없어':'지금은 탈 엘리베이터가 없어'); } };
  /* what somebody remembers, while the game stands still */ const reel=async k=>{ const g=G(); if(g.hold||HU().scene) return; g.hold=g.dark=true; app.phone?.wait?.(true); let ok=false; try{ ok=await app.past.show(k); }catch(e){} snd.hall?.(false); app.phone?.wait?.(false); g.dark=g.hold=false; app.release?.(); if(!ok&&app.past.last!=='skip') say('이야기를 못 불러왔어'); };
  /* the page that comes when one is caught */ const page=async k=>{ const g=G(); if(g.hold||HU().scene) return; g.hold=g.dark=true; app.phone?.hush?.(); app.phone?.wait?.(true); try{ await (typeof k==='number'?app.card.hands(k):app.card.show(k)); }catch(e){ console.warn(e); } app.phone?.wait?.(false); g.dark=g.hold=false; app.release?.(); };
  const flip=(k,get,set)=>({k,get,run:()=>{ set(!get()); paint(); },stay:true});
  const LIST=[
    ['게임',[['리듬 게임 (기는 것)',()=>play('crawler')],['딸 찾기 (경비원)',()=>play('guard')],['무궁화 꽃 (긴 사람)',()=>play('long')],['복싱 (복서)',()=>play('boxer')],['비주얼노벨 (젖은 여자)',drawn],['카드 싸움 (도박꾼)',()=>app.deal.ready?play('cover'):say('지금은 열 수 없어')]]],
    ['물건',[['망치',()=>G().mine(()=>app.hammer.give())],['눈부신 손전등',()=>G().mine(()=>app.burst.give())],['메두사 머리',()=>G().mine(()=>app.gorgon.give())],['글러브',()=>G().mine(()=>app.fists.give('boxer'))],['러브레터',()=>G().mine(()=>app.letter.give())],['도박꾼의 천',()=>G().mine(()=>app.cloth.give())]]],
    ['생전 이야기',[...KINDS.filter(k=>k.id!=='woman').map(k=>[k.name,()=>reel(k.id)]),['복서',()=>reel('boxer')]]],
    ['붙잡힌 그림',[...KINDS.map(k=>[k.name,()=>page(k.id)]),['복서',()=>page('boxer')],...[1,2,3].map(n=>[`손자국 ${n}개`,()=>page(n)])]],
    ['괴물',[...KINDS.map(k=>[k.name,()=>call(k.id)]),['복서',()=>call('boxer')]]],
    ['엘리베이터 지붕',[...KINDS.map(k=>[k.name,()=>hop(k.id)]),['복서',()=>hop('boxer')]]],
    ['일',[['저절로 깜빡이는 차',()=>{ if(!app.flash.start()) say('앞에 차가 보이는 데서 다시 해 보자'); }],['거울 속 사람',()=>{ app.round.soon(); say('다음 볼록거울에 서 있을 거야'); }],['배전반 앞으로 (지하 2층)',()=>{ if(!app.power?.hop()) say('지하 2층에서만 쓸 수 있어'); }],['출구 셔터 앞으로 (지하 1층)',()=>{ if(!app.exit?.hop()) say('지하 1층에서만 쓸 수 있어'); }]]],
    ['층',[...[4,3,2,1].map((n,i)=>[`지하 ${n}층`,()=>floor(i)]),['지상 (끝)',()=>{ app.end.ready(); app.end.finish(); }]]],
    ['켜고 끄기',[['안 붙잡힘',flip('safe',()=>!!HU().safe,v=>{ HU().safe=v; })],['괴물 세워 놓고 보기',flip('tame',()=>HU().tame,v=>HU().view(v))],['저절로 안 나옴',flip('none',()=>!!HU().none,v=>{ HU().none=v; if(v) clear(); })],['밝게',flip('bright',()=>document.body.classList.contains('bright'),v=>document.body.classList.toggle('bright',v))],['빨리 걷기',flip('fast',()=>(app.fast||1)>1,v=>{ app.fast=v?2.4:1; })]]]];
  function build(){ box=document.createElement('section'); box.id='dev'; box.setAttribute('aria-label','개발자 모드'); const h=document.createElement('h2'), dl=document.createElement('dl'); h.innerHTML='개발자 모드<small></small>'; box.append(h,dl); /* dark things brighter, lit ones hardly */ document.body.insertAdjacentHTML('beforeend','<svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="lift" color-interpolation-filters="sRGB"><feComponentTransfer>'+['R','G','B'].map(c=>`<feFunc${c} type="gamma" exponent=".56"/>`).join('')+'</feComponentTransfer></filter></svg>');
    for(const [name,row] of LIST){ const dt=document.createElement('dt'), dd=document.createElement('dd'); dt.textContent=name; dl.append(dt,dd); for(const [t,f] of row){ const b=document.createElement('button'); b.type='button'; b.textContent=t; if(f.k) B[f.k]=[b,f]; b.addEventListener('click',()=>{ snd.wake(); snd.click(); if(f.stay) return f.run(); if(!ready) return; U.close(); f(); }); dd.append(b); } } $('stage').append(box); }
  function paint(){ if(!box) return; for(const k in B) B[k][0].setAttribute('aria-pressed',!!B[k][1].get()); box.classList.toggle('busy',!ready); box.querySelector('small').textContent=ready?(touch?'':'F1을 다시 누르면 닫힘'):'불러오는 중'; }
  function show(){ if(!touch||word||!may()) return; word=document.createElement('button'); word.id='devb'; word.type='button'; word.textContent='개발자'; word.addEventListener('click',()=>{ snd.wake(); snd.click(); U.toggle(); }); $('stage').append(word); }
  U.unlock=()=>{ try{ localStorage.setItem(KEY,'1'); }catch(e){} show(); };
  U.open=()=>{ const g=G(); if(U.on||!g||app.book.mode==='first'||HU().scene||app.hide?.moving()) return false; if(app.book.on) app.book.close(); if(g.hold) return false; open_(); if(!box) build(); U.on=true; app.release?.(); app.freeMouse?.(); g.hold=g.read=true; app.phone?.wait?.(true); document.body.classList.add('reading'); paint(); box.classList.add('on'); if(word) word.textContent='닫기'; return true; };
  U.close=()=>{ if(!U.on) return; U.on=false; box.classList.remove('on'); if(word) word.textContent='개발자'; G().hold=G().read=false; app.phone?.wait?.(false); document.body.classList.remove('reading'); app.catchMouse?.(true); };
  // on the first screen it starts the game as well, and is there as soon as one stands in the elevator
  U.toggle=()=>{ if(U.on) return U.close(); const first=app.book.mode==='first', quit=G()?.quit; if(!first&&!quit) return U.open(); if(want) return; want=true; /* in the middle of a game: out of it, and back to the list */ if(first) app.book.start?.(0); else { if(app.book.on) app.book.close(); quit(); } const t=setInterval(()=>{ if(U.open()){ want=false; clearInterval(t); } },250); };
  addEventListener('keydown',e=>{ const f1=e.key==='F1'||e.code==='F1'; if(f1?!may():!(U.on&&e.code==='Escape')) return; e.preventDefault(); e.stopImmediatePropagation(); if(!e.repeat) f1?U.toggle():U.close(); },{capture:true});
  show(); return U; }
