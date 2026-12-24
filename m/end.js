// out into the morning; and pictures that are held in the hands
export function ending(app,G){
  const {snd,RUN,$}=app, U={view:null,dawn:null,timers:[]};
  // nothing moves meanwhile
  const hold=v=>{ if(v){ app.release?.(); app.freeMouse?.(); G.hold=G.read=true; } else G.hold=G.read=false; document.body.classList.toggle('reading',v); };
  U.photo=(src,title,text,end)=>{ if(U.view||G.hold) return false; hold(true); U.view={end}; $('read').hidden=false; const im=$('leaf'); im.src=src; im.alt=text; $('title').textContent=title; $('about').textContent=text; $('lay').focus({preventScroll:true}); return true; };
  U.close=()=>{ const v=U.view; if(!v) return; U.view=null; $('read').hidden=true; hold(false); snd.paper?.('note'); v.end?.(); };
  $('lay')?.addEventListener('click',U.close); $('read')?.addEventListener('click',e=>{ if(e.target===$('read')) U.close(); }); addEventListener('keydown',e=>{ if(U.view&&!e.repeat&&['KeyE','Escape','Space','Enter'].includes(e.code)){ e.preventDefault(); e.stopImmediatePropagation(); U.close(); } },{capture:true});
  // the picture of the street is fetched while the elevator still goes up
  U.ready=()=>U.dawn||fetch(new URL('d/dawn.json',import.meta.url)).then(r=>r.json()).then(j=>{ U.dawn='data:image/webp;base64,'+j.dawn; }).catch(()=>{});
  U.finish=()=>{ hold(true); if(!app.RUN.dev) try{ localStorage.removeItem('b4-maze2'); /* who has got out begins anew next time */ }catch(e){} snd.leave?.(); const b=$('end'), L=$('lines'), took=app.book.clock(RUN.t||0), rival=app.book.rival(), best=app.book.record(true); b.hidden=false; b.className=''; L.innerHTML=''; $('ends').hidden=true; Promise.resolve(U.ready()).then(()=>{ if(U.dawn) $('dawn').src=U.dawn; }); const say=(t,c)=>{ const p=document.createElement('p'); p.textContent=t; if(c) p.className=c; L.append(p); void p.offsetWidth; p.classList.add('on'); };
    const T=[[60,()=>b.classList.add('white')],[2300,()=>{ b.classList.add('day'); snd.morning?.(1); }],[4600,()=>say('지상 1층','big')],[6600,()=>say('밖이다… 벌써 아침이네.')],[9000,()=>say(`${took} 걸렸어. ${RUN.n?RUN.n+'번 붙잡혔고.':'한 번도 안 붙잡혔고.'}${rival?(RUN.t<rival?` 친구보다 ${app.book.clock(rival-RUN.t)} 빨랐어!`:` 친구보다 ${app.book.clock(RUN.t-rival)} 늦었어.`):best?' 지금까지 중에 제일 빨리 나왔어!':''}`)],[10600,()=>{ $('ends').hidden=false; $('sent').textContent=''; if(!app.touch) $('anew').focus({preventScroll:true}); }]]; for(const [t,f] of T) U.timers.push(setTimeout(f,t)); };
  // once more, four floors further down in the same number: everything there is a little more wrong
  $('stay')?.addEventListener('click',()=>{ RUN.lv++; RUN.t=0; RUN.n=0; RUN.d=undefined; app.save(); location.reload(); }); $('anew')?.addEventListener('click',()=>app.anew?.()); $('tell')?.addEventListener('click',()=>app.book.tell()); return U; }
