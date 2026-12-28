// who was that? between the grip and what comes after it: a page as if out of an old manual, he and one line about how he is.
// and when one wakes up in the elevator, how many hands there are on the wall by now. with the third one it begins again from the top
const LINE={
  long:['긴 사람은 안 볼 때만 움직인다.','He only moves when you look away.'],
  cover:['덮개는 천을 벗기지 않으면 따라오기만 한다.','It only follows you, as long as the sheet stays on.'],
  crawler:['기는 것은 눈이 없다. 뛰는 소리를 듣고 온다.','It has no eyes. It hears you run.'],
  guard:['경비원은 불빛에 걸린 사람을 쫓는다.','He chases whoever his light falls on.'],
  woman:['젖은 여자는 오래 쳐다보면 깨어난다.','She wakes up when you stare.'],
  boxer:['복서는 내가 멈추면 열까지 센다.','Stand still, and he counts to ten.']};
const HANDS=[null,['손자국 하나. 세 개가 되면 처음부터다.','One handprint. Three, and you start over.'],['손자국 둘. 하나만 더 찍히면 처음부터다.','Two handprints. One more, and you start over.'],['손자국 셋. 지하 4층부터 다시 시작한다.','Three handprints. Back to B4.']];
export function card(app,G){
  const {$,snd}=app, U={on:false,ready:false,log:[]}, V=new URL(import.meta.url).search, got={}, wait=s=>new Promise(r=>setTimeout(r,s*1000)); let el=null, fig, one, two;
  function build(){ if(el) return; el=document.createElement('section'); el.id='card'; el.innerHTML='<div class="sheet"></div><div class="fig"></div><p role="status"><b></b><i lang="en"></i></p>'; $('floor').after(el); fig=el.querySelector('.fig'); one=el.querySelector('b'); two=el.querySelector('i'); }
  // the pictures come while one still walks about. what is not there yet is left out: the words are enough
  const pic=n=>got[n]??=fetch(new URL('d/card/'+n+'.webp'+V,import.meta.url)).then(r=>{ if(!r.ok) throw new Error(n+' '+r.status); return r.blob(); }).then(async b=>{ const u=URL.createObjectURL(b), i=new Image(); i.src=u; await i.decode(); got[n].url=u; return u; }).catch(e=>{ got[n]=null; throw e; });
  U.load=async()=>{ if(U.ready) return; build(); document.fonts?.load?.('20px Card','긴 a').catch(()=>{}); try{ for(const n of ['sheet','crawler','hands','woman','cover','boxer','guard','long']){ await pic(n); if(n==='sheet') el.querySelector('.sheet').style.backgroundImage=`url(${got.sheet.url})`; } U.ready=true; }catch(e){ console.warn('card',e); } };
  // on the table for t seconds, or until somebody has read it (then early is told). it does not go before what is done behind it is done
  async function lay(t,until,early){ let go, free=!until, asked=false; const over=new Promise(r=>go=r), t0=performance.now(); const press=e=>{ if(e.metaKey||e.ctrlKey||e.altKey) return; e.preventDefault(); e.stopImmediatePropagation(); if(e.repeat||performance.now()-t0<700) return; asked=true; if(free) go(); }; U.on=true; addEventListener('pointerdown',press,{capture:true}); addEventListener('keydown',press,{capture:true});
    try{ el.className='cut'; void el.offsetWidth; el.className='on'; Promise.resolve(until).catch(()=>{}).then(()=>{ free=true; if(asked) go(); }); await Promise.race([over,Promise.all([Promise.resolve(until).catch(()=>{}),wait(t)])]); if(asked) early?.(); el.className=''; await wait(.36); }finally{ removeEventListener('pointerdown',press,{capture:true}); removeEventListener('keydown',press,{capture:true}); U.on=false; el.className=''; } }
  const words=([a,b])=>{ one.textContent=a; two.textContent=b; };
  U.show=async who=>{ const L=LINE[who]; if(!L) return false; build(); words(L); fig.className='fig'; fig.replaceChildren(); fig.style.backgroundImage=got[who]?.url?`url(${got[who].url})`:''; U.log.push(who); snd.one?.('thud',undefined,undefined,.5,.44); await lay(3.6,null,snd.page?.()); return true; };
  // n: how many by now. the last one is just being laid on
  U.hands=async(n,until)=>{ build(); n=Math.max(1,Math.min(3,n)); words(HANDS[n]); fig.style.backgroundImage=''; fig.className='fig three'; fig.replaceChildren(...[0,1,2].map(k=>{ const h=document.createElement('span'); h.className=k<n-1?'was':k===n-1?'new':''; if(got.hands?.url) h.style.backgroundImage=`url(${got.hands.url})`; h.style.backgroundPosition=`${k*50}% 0`; return h; })); U.log.push('hands '+n); setTimeout(()=>{ snd.one?.('thud',undefined,undefined,1.0,.74); snd.slap?.(app.me.x,app.me.z,1.3); try{ navigator.vibrate?.(n>2?[60,40,160]:45); }catch(e){} },620); await lay(n>2?5.6:4.6,until); };
  return U; }
