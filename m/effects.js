// every trick that makes the picture look real. each can be switched off, and compared half and half
export const FX=[
 {id:'all',at:[15.3,10.4,1.2,-0.05],name:'전체',note:'왼쪽은 효과를 모두 끈 화면, 오른쪽은 지금 켜 둔 효과를 모두 쓴 화면이에요.'},
 {id:'gi',at:[15.3,10.4,1.2,-0.05],name:'튕긴 빛',on:1,note:'형광등 빛이 벽과 바닥에 튕기는 것까지 계산해요. 그림자와 어두운 구석이 여기서 나와요.'},
 {id:'tex',at:[38.8,24.2,2.6,-0.12],name:'스캔 재질',on:1,note:'진짜 콘크리트와 페인트를 찍은 사진을 벽, 바닥, 천장에 입혔어요.'},
 {id:'bump',at:[9.2,10.2,-2.75,-0.02],name:'표면 요철',on:1,note:'긁힌 자국과 거친 면이 빛을 받아 도드라져요. 가까이 가면 잘 보여요.'},
 {id:'dirt',at:[11.0,10.2,0.2,-0.18],name:'얼룩과 먼지',on:1,note:'물 샌 자국, 타이어 자국, 깨진 기둥 모서리, 차 위에 쌓인 먼지예요.'},
 {id:'wet',at:[30,8.0,-1.66,-0.1],name:'바닥 반사',on:1,note:'반들반들한 바닥과 고인 물에 주차장이 비쳐요.'},
 {id:'shine',at:[-1.6,17.2,-1.4,-0.1],name:'금속·유리 반사',on:1,note:'승강기 문, 차, 유리에 방 안이 거울처럼 비쳐요. 승강기 문에서 가장 잘 보여요.'},
 {id:'expo',at:[17.2,24.6,0.62,-0.12],name:'자동 밝기',on:1,note:'카메라처럼 어두운 곳에서는 밝아지고 밝은 곳에서는 어두워져요.'},
 {id:'film',at:[6.5,17,-1.5,-0.03],name:'필름 색감',on:1,note:'밝은 곳이 하얗게 날아가지 않고, 어두운 곳은 자연스럽게 가라앉아요.'},
 {id:'glow',at:[15.3,8.3,1.57,0.1],name:'빛 번짐',on:1,note:'켜진 형광등 둘레가 렌즈에서처럼 번져요.'},
 {id:'haze',at:[4,8.3,1.57,-0.03],name:'공기 먼지',on:1,note:'멀리 있을수록 조금 뿌옇게 보여요.'},
 {id:'grain',at:[17.2,24.6,0.62,-0.12],name:'노이즈',on:1,note:'어두운 곳을 찍은 사진처럼 자잘한 입자가 생겨요.'},
 {id:'vig',at:[34,24.9,1.57,-0.05],name:'가장자리 어둡게',on:1,note:'진짜 렌즈처럼 화면 모서리가 조금 어두워져요.'},
 {id:'aa',at:[20.5,9.4,1.2,0.02],name:'매끈한 윤곽',on:1,note:'계단처럼 깨지는 선을 매끈하게 다듬어요. 배관과 주차선을 보세요.'},
 {id:'hand',at:[15.3,10.4,1.2,-0.05],name:'걸음 흔들림',on:1,note:'발을 디딜 때 툭 내려앉고, 돌아볼 때 시선이 살짝 늦게 따라와요. 걸어 보면 보여요.'},
 {id:'dof',at:[36.0,24.6,1.75,-0.2],name:'초점 흐림',note:'화면 가운데만 또렷하고, 더 가깝거나 먼 곳은 흐려져요.'},
 {id:'mb',at:[15.3,10.4,1.2,-0.05],name:'움직임 잔상',note:'고개를 돌리면 화면이 살짝 끌려요. 둘러보면 보여요.'},
 {id:'lens',at:[30,8.3,-1.57,-0.08],name:'렌즈 휘어짐',note:'넓게 찍는 렌즈처럼 가장자리 직선이 휘어요.'},
 {id:'ca',at:[15.3,10.4,1.2,-0.05],name:'색 어긋남',note:'렌즈 가장자리에서 빨강과 파랑이 살짝 어긋나요.'},
 {id:'sharp',at:[9.2,10.2,-2.75,-0.02],name:'선명하게',note:'폰 사진처럼 윤곽을 또렷하게 살려요.'},
 {id:'phone',at:[17.2,24.6,0.62,-0.12],name:'폰 야간모드',style:1,note:'폰으로 밤에 찍은 것처럼 밝고 또렷하고 색이 진해요.'},
 {id:'body',at:[15.3,10.4,1.2,-0.05],name:'바디캠',style:2,note:'몸에 단 카메라처럼 모서리가 어둡고, 걸을 때 많이 흔들려요.'},
 {id:'tape',at:[34,24.9,1.57,-0.05],name:'옛날 캠코더',style:3,note:'테이프에 녹화한 것처럼 가로줄이 생기고 색이 번져요.'},
];
export const DEFAULT=Object.fromEntries([...FX.filter(f=>f.id!=='all'&&!f.style).map(f=>[f.id,!!f.on]),['style',0]]);
export const load=()=>{ try{ const o=JSON.parse(localStorage.getItem('b4-effects')); if(o) return {...DEFAULT,...Object.fromEntries(Object.entries(o).filter(([k])=>k in DEFAULT))}; }catch(e){} return {...DEFAULT}; };
const save=o=>{ try{ localStorage.setItem('b4-effects',JSON.stringify(o)); }catch(e){} };
// app: { on, compare(id|null), cut(0..1), info() }. a touch switches a filter or an effect on or off at once
export function panel(app){
  const $=i=>document.getElementById(i), box=$('panel'), open=$('fx'), half=$('half'), line=$('split'), knob=$('knob'), B={}, HOW='누르면 바로 켜지고, 다시 누르면 꺼져요.'; let cur=null, cut=.5, two=false;
  const chip=(row,text,f)=>{ const b=document.createElement('button'); b.type='button'; b.textContent=text; b.addEventListener('click',f); $(row).append(b); return b; };
  B.none=chip('styles','필터 없음',()=>touch('none')); for(const f of FX) if(f.id!=='all') B[f.id]=chip(f.style?'styles':'chips',f.name,()=>touch(f.id)); const reset=chip('chips','처음대로',()=>{ Object.assign(app.on,DEFAULT); cur=null; save(app.on); if(two) app.compare('all'); paint('효과를 모두 처음 설정으로 돌렸어요.'); }); reset.className='plain';
  // the other page of the panel: who lives here. a touch calls one of them
  const foe=$('foe'), foes=app.foes, F={}; let page='fx'; if(foes){
    for(const k of foes.kinds) F[k.id]=chip('beasts',k.name,()=>{ const r=foes.ask(k.id); if(r==='narrow') return paint('여기는 좁아요. 조금 걸어가서 다시 눌러 주세요.'); show(false); app.say?.(r==='soon'?'괴물을 불러오는 중이에요. 다 되면 바로 나타나요.':foes.tame()?'구경만 하는 중이라 쫓아오지 않아요.':k.how,5); });
    F.tame=chip('ways','구경만',()=>{ foes.view(!foes.tame()); paint(foes.tame()?'이름을 누르면 눈앞에 서 있기만 해요.':'이제 이름을 누르면 진짜로 쫓아와요!'); }); F.many=chip('ways','떼로 나옴',()=>{ foes.more(!foes.many()); paint(foes.many()?'이제 셋씩 몰려와요. 조심하세요!':'다시 한둘씩 나와요.'); }); F.auto=chip('ways','저절로 나옴',()=>{ foes.set(foes.mode()==='off'?'auto':'off'); paint(foes.mode()==='off'?'이제 돌아다녀도 안 나와요.':'이제 돌아다니다 보면 저절로 나와서 쫓아와요.'); }); }
  const active=f=>f.style?app.on.style===f.style:!!app.on[f.id];
  function paint(say){ const A=page==='fx'; $('styles').hidden=$('chips').hidden=!A; $('beasts').hidden=$('ways').hidden=A; half.hidden=!A; if(foes){ F.auto.setAttribute('aria-pressed',foes.mode()!=='off'); F.many.setAttribute('aria-pressed',foes.many()); F.tame.setAttribute('aria-pressed',foes.tame()); } for(const f of FX) if(B[f.id]){ B[f.id].setAttribute('aria-pressed',active(f)); B[f.id].classList.toggle('pick',two&&cur===f.id); } B.none.setAttribute('aria-pressed',!app.on.style); half.setAttribute('aria-pressed',two); line.hidden=!two||box.hidden; $('note').textContent=say||(A?HOW:(foes.tame()?'이름을 누르면 눈앞에 나타나요. 구경만을 끄면 쫓아와요.':'이름을 누르면 나타나서 쫓아와요.')); document.body.classList.toggle('tape',app.on.style===3); document.body.classList.toggle('body',app.on.style===2); document.body.classList.toggle('cmp',two&&!box.hidden); }
  function touch(id){ const f=FX.find(e=>e.id===id); if(two){ cur=f?id:null; app.compare(cur||'all'); paint(f?`${f.name}: 왼쪽은 끔, 오른쪽은 켬이에요. ${f.note}`:'왼쪽은 효과를 모두 끈 화면, 오른쪽은 지금 화면이에요.'); return; }
    if(!f) app.on.style=0; else if(f.style) app.on.style=app.on.style===f.style?0:f.style; else app.on[id]=!app.on[id]; save(app.on); paint(f?`${f.name} ${active(f)?'켬':'끔'}. ${f.note}`:'필터를 껐어요.'); }
  const move=v=>{ cut=Math.max(.06,Math.min(.94,v)); app.cut(cut); line.style.left=cut*100+'%'; knob.setAttribute('aria-valuenow',Math.round(cut*100)); };
  half.addEventListener('click',()=>{ two=!two; cur=null; move(.5); app.compare(two?'all':null); paint(two?'왼쪽은 효과를 모두 끈 화면이에요. 하나만 비교하려면 위에서 고르세요.':''); });
  const lift=()=>document.documentElement.style.setProperty('--panel',box.hidden?'0px':box.offsetHeight+'px'); if(window.ResizeObserver) new ResizeObserver(lift).observe(box);
  const show=(v,p='fx')=>{ if(v){ if(p!=='fx'&&two){ two=false; app.compare(null); } page=p; } box.hidden=!v; open.hidden=v; foe.hidden=v; if(!v&&two){ two=false; app.compare(null); } paint(); lift(); (v?(page==='fx'?B.none:F.long):page==='fx'?open:foe).focus({preventScroll:true}); };
  open.addEventListener('click',()=>show(true)); foe.addEventListener('click',()=>show(true,'foe')); $('shut').addEventListener('click',()=>show(false)); addEventListener('keydown',e=>{ if(e.code==='Escape'&&!box.hidden) show(false); });
  let id=null; knob.addEventListener('pointerdown',e=>{ id=e.pointerId; knob.setPointerCapture?.(id); e.preventDefault(); }); knob.addEventListener('pointermove',e=>{ if(e.pointerId===id) move(app.at(e).x/app.stage.clientWidth); }); for(const n of ['pointerup','pointercancel']) knob.addEventListener(n,e=>{ if(e.pointerId===id) id=null; }); knob.addEventListener('keydown',e=>{ const d=e.code==='ArrowLeft'?-.04:e.code==='ArrowRight'?.04:0; if(d){ move(cut+d); e.preventDefault(); e.stopPropagation(); } });
  // rows of buttons are pulled along with a finger or the mouse, whichever way the screen lies
  for(const n of ['styles','chips','beasts','ways']){ const r=$(n); let p=null,x0=0,s0=0,far=false,v=0,lx=0,lt=0,run=0; r.addEventListener('pointerdown',e=>{ if(e.button) return; p=e.pointerId; x0=lx=app.at(e).x; s0=r.scrollLeft; far=false; v=0; lt=performance.now(); cancelAnimationFrame(run); });
    addEventListener('pointermove',e=>{ if(e.pointerId!==p) return; const x=app.at(e).x,t=performance.now(); if(!far&&Math.abs(x-x0)>9){ far=true; x0=x; } if(far){ r.scrollLeft=s0-(x-x0); v=v*.6+(lx-x)/Math.max(4,t-lt)*.4; } lx=x; lt=t; });
    const end=e=>{ if(e.pointerId!==p) return; p=null; if(!far||performance.now()-lt>80) return; let t=performance.now(); const go=n=>{ const d=Math.min(40,n-t); t=n; r.scrollLeft+=v*d; v*=Math.exp(-d/220); if(Math.abs(v)>.03) run=requestAnimationFrame(go); }; run=requestAnimationFrame(go); }; addEventListener('pointerup',end); addEventListener('pointercancel',end);
    r.addEventListener('click',e=>{ if(far){ e.stopPropagation(); e.preventDefault(); far=false; } },{capture:true}); }
  setInterval(()=>{ if(!box.hidden) $('rate').textContent=app.info(); const t=new Date(), p=n=>String(n).padStart(2,'0'); $('stamp').textContent=app.on.style?`${t.getFullYear()}.${p(t.getMonth()+1)}.${p(t.getDate())} ${p(t.getHours())}:${p(t.getMinutes())}:${p(t.getSeconds())}`:''; },500);
  paint(); return {show,touch,move};
}
