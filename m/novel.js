// another kind of game altogether: whoever is caught by the wet woman comes to himself in a street, and she stands there, drawn, and talks. what he answers counts. she knows a place where it does not rain, and goes ahead.
// how she and the street were made: tools/novel, her voice: tools/voice. everything here runs without the maze as well
const V=new URL(import.meta.url).search, rand=(a,b)=>a+Math.random()*(b-a), clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
// ---------- what is said. who: her or me (nobody: what one sees). her: how she looks. v: what an answer is worth to her, below nothing it is a wrong one
const SCENE={
  // caught for the first time: where is this?
  begin:[
    {who:'me',say:'……으.'},
    {who:'me',say:'머리야… 여기 어디지?'},
    {wake:true},
    {who:'me',say:'…밖이잖아? 분명히 주차장에서 붙잡혔는데.'},
    {say:'비가 쏟아진다. 가게마다 불은 켜져 있는데, 지나가는 사람이 하나도 없다.'},
    {who:'me',say:'복싱 경기장 앞이네. …나 여기, 와 본 적 있나?'},
    {say:'저쪽에 누가 있다. 우산도 없이 가만히 서 있다.',her:'away',enter:true},
    {who:'me',say:'다행이다. 사람이다.'},
    {say:'눈이 마주쳤다.',her:'notice'},
    {glimpse:true},
    {who:'me',say:'……어? 방금, 주차장에서 본 얼굴이…'}],
  again:[
    {who:'me',say:'……또 여기야?'},
    {wake:true},
    {say:'비 오는 거리. 저쪽에 그 사람이 그대로 서 있다.',her:'away',enter:true},
    {say:'눈이 마주쳤다.',her:'notice'}],
  talk:[
    {who:'her',say:'…저기요.',her:'calm'},
    {who:'her',say:'아까부터 저 보고 계셨죠?',her:'calm',ask:[
      {t:'네, 계속 봤어요.',v:.14,then:[{who:'her',say:'…솔직하시네요.',her:'shy'},{who:'her',say:'싫지 않아요. 오늘 하루 종일 아무도 안 봐 줬거든요.',her:'smile'}]},
      {t:'비를 다 맞고 계셔서요.',v:.05,then:[{who:'her',say:'아, 저요?',her:'notice'},{who:'her',say:'괜찮아요. 이제 하나도 안 추워요.',her:'smile'}]},
      {t:'아뇨, 안 봤는데요.',v:-.17,then:[{who:'her',say:'…그래요.',her:'hurt'},{who:'her',say:'다들 그렇게 말하고 지나가요.',her:'smile'}]}]},
    {who:'her',say:'비가 안 그치네요.',her:'away'},
    {who:'her',say:'우산 없으시죠? 저랑 똑같네요.',her:'smile',ask:[
      {t:'우산 사 올게요. 잠깐만요.',v:-.17,then:[{who:'her',say:'…가신다고요?',her:'hurt'},{who:'her',say:'금방 온다는 말, 많이 들었어요.',her:'smile'}]},
      {t:'그칠 때까지 같이 있을게요.',v:.14,then:[{who:'her',say:'…정말요?',her:'notice'},{who:'her',say:'그런 말 해 준 사람, 처음이에요.',her:'shy'}]},
      {t:'여기서 뭐 하세요?',v:.05,then:[{who:'her',say:'사람을 기다려요. 금방 온다고 했거든요.',her:'calm'},{who:'her',say:'…이제 얼굴이 기억이 안 나요. 이상하죠?',her:'away'}]}]},
    // a place where it does not rain. she walks ahead, and on every floor fewer lamps are on
    {who:'her',say:'비 안 맞는 데 알아요.',her:'calm'},
    {who:'her',say:'가실래요? 바로 저기예요.',her:'smile'},
    {who:'me',say:'…지하주차장?'},
    {down:1},
    {say:'싫은데, 발이 먼저 따라간다.'},
    {down:2},
    {say:'모퉁이 거울에 나 혼자만 비친다.'},
    {down:3},
    {who:'her',say:'돌아가셔도 돼요. 다들 여기쯤에서 돌아갔거든요.'},
    {down:4},
    {who:'her',say:'다 왔어요. 여기는 비 안 와요.',her:'calm'},
    {who:'her',say:'제가 기다린 사람, 여기서 일했어요.',her:'away'},
    {who:'her',say:'키가 아주 컸거든요. 저랑 말할 땐 허리를 이만큼 숙였는데.',her:'smile'},
    {who:'her',say:'우산을 늘 제 쪽으로 기울여서, 그 사람은 맨날 한쪽 어깨만 젖었어요.',her:'smile'},
    {who:'her',say:'그날부터 여기 계속 서 있었는데, 아무도 저를 안 봤어요.',her:'calm'},
    {who:'her',say:'봐 준 건 그쪽이 처음이에요.',her:'shy'},
    {who:'her',say:'저, 하나만 물어볼게요. 지금 제 얼굴, 이상해요?',her:'calm',ask:[
      {t:'조금 젖었어요.',v:.05,then:[{who:'her',say:'조금요?',her:'notice'},{who:'her',say:'많이 젖었는데. 착하시네요.',her:'smile'}]},
      {t:'(눈을 피한다)',v:-.17,then:[{who:'her',say:'…왜 안 봐요?',her:'hurt'},{who:'her',say:'저 여기 있잖아요.',her:'smile'}]},
      {t:'아뇨, 예뻐요.',v:.14,then:[{who:'her',say:'……',her:'shy'},{who:'her',say:'큰일 났네요. 저 그런 말 잘 믿는데.',her:'happy'}]}]},
    // the last lamp, and then her real face. whoever turns away now does not get away
    {dark:true},
    {say:'마지막 불이 꺼졌다.'},
    {who:'her',say:'…그럼, 이 얼굴도 봐 줄 수 있어요?',real:true,dare:true,ask:[
      {t:'(눈을 감는다)',v:-.17,then:[{who:'her',say:'……그럴 줄 알았어요.'}]},
      {t:'네. 보고 있어요.',v:.14,then:[{who:'her',say:'……안 피하네.'}]},
      {t:'어쩌다 이렇게 됐어요?',v:.05,then:[{who:'her',say:'……비를 너무 오래 맞았어요.'}]}]},
    {light:true},
    {who:'her',say:'처음이에요. 끝까지 봐 준 사람.',her:'happy'}],
  // what one thinks when she has changed, and when she is herself again
  see:['','…눈이 왜 저래? 빗물인가.','…잠깐. 저거, 사람 맞아?'], back:'…멀쩡하네. 잘못 봤나.',
  // how it ends: nothing is missing in her heart any more / she likes you, and gives you what she wrote for somebody else / she gives it to you, but not gladly, and lets you go / she does not
  wed:[
    {who:'her',say:'끝까지 봐 줘서, 고마워요.',her:'smile'},
    {who:'her',say:'저랑… 결혼해 줄래요?',her:'shy',hush:true}],
  good:[
    {who:'her',say:'이거, 받아 주세요.',her:'shy'},
    {say:'축축한 편지다. 세 통이나 된다.',gift:true},
    {who:'her',say:'무서운 게 오면, 한 통씩 내밀어 보세요.',her:'smile'},
    {who:'her',say:'여기 있는 사람들, 편지 같은 거 받아 본 적 없거든요.',her:'away'},
    {who:'her',say:'…저 이제, 그만 기다릴래요.',her:'happy',hush:true}],
  odd:[
    {say:'뭘 주려다 말고 뒤로 감춘다. …편지?',her:'away'},
    {who:'me',say:'…그거, 저 주는 거예요?'},
    {who:'her',say:'이거, 받아 주세요.',her:'shy'},
    {say:'축축한 편지다. 세 통이나 된다.',gift:true},
    {who:'her',say:'무서운 게 오면, 한 통씩 내밀어 보세요.',her:'smile'},
    {who:'her',say:'…이제 가 보셔도 돼요.',her:'away'},
    {who:'her',say:'얼굴, 외웠으니까.',her:'smile'},
    {flash:true},{say:'물 떨어지는 소리가 뚝 그쳤다.',hush:true}],
  lost:[{who:'her',say:'봐 달라고 했잖아요.',her:'hurt',hush:true},{lunge:true}]};
// ---------- her looks. f: she stands upright, t: her head to one side, d: the same without a light in the street, b: from behind. then the face, how her lips rest (c closed, h a little, o open), and whether she blinks
const LOOK={calm:['f','','c',1],notice:['t','wide','o',1],shy:['t','shy','h',1],smile:['t','smile','c',1],happy:['t','happy','o',0],hurt:['t','hurt','h',1],away:['t','shut','c',0],walk:['b','','',0]};
const GLOOM={notice:'wide',hurt:'hurt',away:'hurt'}, FACES={f:[''],b:[],t:['shy','smile','happy','wide','hurt','shut'],d:['','hurt','wide']}, BITES=8; // once she is offended she smiles at everything else
const BLINK=[[1,.045],[2,.085],[1,.055],[0,0]]; // lids down and up again, and how long each
const PLACE=['bg','r1','r2','r3','car'], FULL=.97, FOND=.9; // the street and the four floors below it; how full her heart has to be
const HEART='M50 90C16 62 5 43 8 26 12 8 34 4 50 23 66 4 88 8 92 26 95 43 84 62 50 90Z';
export function novel(app={}){
  let skip=false; const U={on:false,ready:false,been:0}, at=f=>app.files?.[f]||new URL('d/novel/'+f+V,import.meta.url).href, wait=s=>new Promise(r=>setTimeout(r,s*(skip?120:1000))), READ=new Set(), buzz=p=>{ try{ navigator.vibrate?.(p); }catch(e){} };
  // bad: how far she is from what she was, three is all the way. how far a wrong answer takes her, one that is neither, and how far a good one brings her back: from a step below easy, by half steps, to hard
  const COST=[[1,0,-3],[1,0,-2],[1,0,-1],[2,0,-2],[2,0,-1],[2,1,-2],[2,1,-1]], cost=()=>COST[Math.round(app.tough('woman')*2)+2];
  let el=null, $=null, love=.45, bad=0, at_=0, auto=false, go=null, left=null, gone=false, face='away', lid=0, winks=-1, blinkAt=2, says=false, lipAt=0, wet=0, dry=false, ink=0, inkTo=0, air=null, log=[], pics={}, map={};
  function build(){ el=document.createElement('section'); el.id='novel'; el.setAttribute('aria-label','비주얼노벨'); el.dataset.bad=el.dataset.at=0; const img=(n,c='')=>`<img alt="" class="${c}" data-n="${n}" draggable="false">`, her=p=>`<div class="pose ${p}">${img(p)}${FACES[p].map(k=>{ const n=k?p+'_'+k:p; return `<div data-k="${n}">${k?img(n):''}${['c','h','o','y','z'].filter(q=>map.p[n+'_'+q]).map(q=>img(n+'_'+q,'q')).join('')}</div>`; }).join('')}</div>`;
    el.innerHTML=`<div class="far">${img('bg')}${img('off')}${PLACE.slice(1).map(n=>img(n)).join('')}<i></i></div><div class="gloom"></div><canvas class="rain"></canvas><div class="her"><div>${['f','t','d','b'].map(her).join('')}</div></div><div class="cg">${img('cg')}${img('cut')}</div><div class="edge"></div><canvas class="rain near"></canvas><div class="night"></div><div class="gift">${img('letter')}</div><div class="lids"><i></i></div>
<div class="love" role="img" aria-label="호감도"><svg viewBox="-6 -4 112 104"><defs><clipPath id="nh"><path d="${HEART}"/></clipPath><linearGradient id="nw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9ecec"/><stop offset=".45" stop-color="#5fa9bd"/><stop offset="1" stop-color="#27566f"/></linearGradient><linearGradient id="nk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a4350"/><stop offset=".4" stop-color="#211c28"/><stop offset="1" stop-color="#0b090e"/></linearGradient></defs><path class="in" d="${HEART}"/><g clip-path="url(#nh)"><g class="lv"><path class="w2" d="M-120 4q15-7 30 0t30 0 30 0 30 0 30 0 30 0 30 0 30 0V120H-120Z"/><path class="w1" d="M-120 6q15 7 30 0t30 0 30 0 30 0 30 0 30 0 30 0 30 0V120H-120Z" fill="url(#nw)"/><path class="w1 k" d="M-120 6q15 7 30 0t30 0 30 0 30 0 30 0 30 0 30 0 30 0V120H-120Z" fill="url(#nk)"/></g></g><path class="ed" d="${HEART}"/><path class="hl" d="M20 24C21 17 28 14 34 17"/></svg><i></i><span>호감도</span></div>
<div class="pick"></div><div class="box"><div class="pane"></div><canvas></canvas><b class="who"></b><p class="say" aria-live="polite"></p><i class="more"></i><nav><button type="button" data-k="auto">자동</button><button type="button" data-k="log">지난 대사</button>${U.been?'<button type="button" data-k="skip">넘기기</button>':''}</nav></div><div class="log"></div><div class="real">${img('ghost')}${img('stand')}${Array.from({length:BITES},(_,i)=>img('bite'+i)).join('')}</div><div class="dark"></div><button type="button" class="out">나가기</button>`;
    $=s=>el.querySelector(s); (document.getElementById('stage')||document.body).append(el);
    el.addEventListener('click',()=>{ air?.sleep(false); if($('.log').classList.contains('on')) return $('.log').classList.remove('on'); go?.(true); });
    const tap=(s,f)=>$(s).addEventListener('click',e=>{ e.stopPropagation(); f(e.currentTarget); }); tap('.out',()=>U.leave()); tap('[data-k=auto]',b=>{ auto=!auto; b.setAttribute('aria-pressed',auto); if(auto) go?.(false,true); }); if(U.been) tap('[data-k=skip]',()=>{ hurry(!skip); if(skip) go?.(true); }); tap('[data-k=log]',()=>{ const L=$('.log'); L.innerHTML=''; for(const [w,t] of log){ const p=document.createElement('p'); if(w){ const b=document.createElement('b'); b.textContent=w; p.append(b); } p.append(t); L.append(p); } L.classList.add('on'); L.scrollTop=1e6; }); }
  const dress=()=>document.getElementById('novelcss')||app.files?0:new Promise(r=>{ const l=document.createElement('link'); l.id='novelcss'; l.rel='stylesheet'; l.href=new URL('novel.css'+V,import.meta.url).href; l.onload=l.onerror=r; document.head.append(l); });
  // the pictures, all of them there before the eyes open. until then it is dark anyway
  const plan=async()=>{ map=app.files?.['her.json']?JSON.parse(app.files['her.json']):await (await fetch(at('her.json'))).json(); };
  async function load(){ await Promise.all([...el.querySelectorAll('img')].map(async i=>{ const n=i.dataset.n, r=map.p[n], J=map[n[0]]; i.src=at(n+'.webp'); if(r) i.style.cssText=`left:${r[0]/J.w*100}%;top:${r[1]/J.h*100}%;width:${r[2]/J.w*100}%;height:${r[3]/J.h*100}%`; pics[n]=i; await i.decode(); })); look('away'); level(); }
  const letters=()=>Promise.all([document.fonts?.load?.('700 30px Novel','가'),document.fonts?.load?.('400 20px NovelS','가')]).catch(()=>{});
  // fetched while one still walks about, so that nobody has to wait once he is caught
  U.load=async()=>{ if(U.ready) return; await plan(); const L=[...new Set([...Object.keys(map.p).map(n=>n+'.webp'),'bg.webp','off.webp',...PLACE.slice(1).map(n=>n+'.webp'),'cg.webp','cut.webp','ghost.webp','stand.webp','letter.webp',...Array.from({length:BITES},(_,i)=>`bite${i}.webp`),'scream.mp3','voice.json','batang.woff2','dodum.woff2'])]; await dress(); for(let i=0;i<L.length;i+=4) await Promise.all(L.slice(i,i+4).map(f=>fetch(at(f)).then(r=>r.blob()))); U.ready=true; };
  // ---------- how she looks. the new one appears over the old one, and only then the old one goes
  let now='', lips='', mouth='';
  const lay=(n,q)=>{ for(const k of ['c','h','o','y','z']) if(pics[n+'_'+k]) pics[n+'_'+k].style.opacity=k===q[0]||k===q[1]?1:0; };
  function look(k){ face=k; const L=LOOK[k], b=k==='walk'?0:bad, p=b?'d':L[0], f=b?GLOOM[k]||'':L[1]; now=f?p+'_'+f:p; lips=b?'':L[2]; mouth=''; lid=0; winks=-1; blinkAt=rand(1.2,3); for(const e of el.querySelectorAll('.pose')){ const on=e.classList.contains(p), was=e.classList.contains('on'); if(on){ e.classList.toggle('snap',!was); for(const q of e.querySelectorAll('div')) q.classList.toggle('on',q.dataset.k===now); void e.offsetWidth; e.classList.remove('snap'); } e.classList.toggle('on',on); } eyes(); el.classList.remove('nod'); if(k==='notice'&&!bad){ void el.offsetWidth; el.classList.add('nod'); } }
  const eyes=()=>lay(now,[mouth,['','y','z'][lid]]), speak=m=>{ mouth=m===lips?'':m; eyes(); };
  // she becomes worse, or better. the lights in the street go with it
  async function turn(k){ if(k===bad) return; const worse=k>bad; if(worse){ air?.hush(.9); await wait(.40); alive(); el.classList.add('flick'); buzz([30,50,30]); await wait(.25); } el.classList.add(worse?'snap':'slow'); bad=k; el.dataset.bad=k; inkTo=[0,.45,.85,1][k]; if(worse) wet=Math.min(90,wet+14); air?.mood(k); look(face); await wait(1.4); alive(); el.classList.remove('flick','snap','slow'); }
  // ---------- rain: thin lines, all leaning the same way; rings where it meets the road; and what drips from the roof over your head
  function rain(cv,near){ const c=cv.getContext('2d'), n=near?40:330, D=Array.from({length:n},()=>({x:Math.random(),y:Math.random(),z:Math.random()})), O=[], E=near?[.07,.31,.72,.93].map(x=>({x,y:-1,v:0,t:rand(0,2)})):[]; let w=0,h=0,fall=1;
    return dt=>{ const k=Math.min(1.25,devicePixelRatio||1), W=Math.round(cv.clientWidth*k), H=Math.round(cv.clientHeight*k); if(W!==w||H!==h){ w=cv.width=W; h=cv.height=H; } if(!w) return; c.clearRect(0,0,w,h); const u=h/1080; /* there is a ceiling where she is taking you */ fall+=((dry||at_?0:bad?.8:1)-fall)*Math.min(1,dt*(at_?9:1.4)); if(fall<.02) return;
      for(const q of near?[[0,1]]:[[0,.4],[.4,.75],[.75,1]]){ c.beginPath(); for(let i=0;i<D.length*fall;i++){ const d=D[i]; if(d.z<q[0]||d.z>=q[1]) continue; const l=(near?150+110*d.z:38+62*d.z)*u, x=d.x*(w+90*u)-20*u, y=d.y*(h+l*2)-l; c.moveTo(x,y); c.lineTo(x-l*.075,y+l); d.y+=dt*(near?2.7+.7*d.z:1.35+.75*d.z); if(d.y>1){ d.y-=1; d.x=Math.random(); } } c.strokeStyle=near?'rgba(214,228,246,.17)':`rgba(198,214,238,${.15+.17*q[1]})`; c.lineWidth=(near?2.3:.75+1.0*q[1])*u; c.stroke(); }
      if(near){ for(const e of E){ if(e.y<0){ if((e.t-=dt)<0){ e.y=0; e.v=.1; e.t=rand(.5,2.4); } continue; } e.v+=dt*3.1; e.y+=e.v*dt; const x=e.x*w, y=e.y*h, l=(5+e.v*34)*u; c.fillStyle=`rgba(226,238,250,${.62/(1+e.v*.9)})`; c.beginPath(); c.ellipse(x,y,2.4*u,l,0,0,7); c.fill(); if(e.y>1.05) e.y=-1; } }
      else { while(O.length<30*fall) O.push({x:Math.random(),y:rand(.70,1),t:rand(0,.4)}); for(let i=O.length;i--;){ const o=O[i]; o.t+=dt; const q=o.t/.42; if(q>1){ O.splice(i,1); continue; } const r=(3+15*q)*(.35+(o.y-.68)*2.4)*u; c.strokeStyle=`rgba(214,226,244,${.34*(1-q)})`; c.lineWidth=1.1*u; c.beginPath(); c.ellipse(o.x*w,o.y*h,r,r*.30,0,0,7); c.stroke(); } } }; }
  // ---------- drops on the window in which the words stand. each of them holds the whole street, upside down, until they turn black
  function glass(cv){ const c=cv.getContext('2d'), D=[]; let w=0,h=0,pour=0; const add=(x,y,r,v=0)=>D.push({x,y,r,v,s:Math.random()*9,tr:0});
    const f=dt=>{ const k=Math.min(1.5,devicePixelRatio||1), W=Math.round(cv.clientWidth*k), H=Math.round(cv.clientHeight*k); if(W!==w||H!==h){ w=cv.width=W; h=cv.height=H; } if(!w) return; const u=h/200, bg=pics[bad>1&&!at_?'off':bad>1&&at_>3?'cg':PLACE[at_]]; ink+=(inkTo-ink)*Math.min(1,dt*1.1); c.clearRect(0,0,w,h); if(D.length<wet&&Math.random()<dt*(8+wet*.2)) add(rand(.01,.99)*w,rand(.02,.94)*h,(1.5+8.6*Math.pow(Math.random(),2.2))*u); if(f.pour>0&&(pour-=dt)<0){ pour=.09; f.pour-=.09; add(rand(.02,.98)*w,-4*u,rand(5.5,10)*u,rand(40,110)*u); }
      for(let i=D.length;i--;){ const d=D[i]; if(d.v>0){ d.v=Math.min(d.v+dt*46*u,150*u)*(Math.random()<.02?.35:1); d.y+=d.v*dt; d.x+=Math.sin(d.y/(17*u)+d.s)*9*u*dt; if((d.tr+=d.v*dt)>rand(9,26)*u){ d.tr=0; if(D.length<170) add(d.x+rand(-1,1)*u,d.y-d.r,rand(.9,2.1)*u); d.r*=.985; } if(d.y>h+d.r*2){ D.splice(i,1); continue; } } else { d.r+=dt*.05*u*Math.random(); if(d.r>8.2*u&&Math.random()<dt*.35) d.v=8*u; if(D.length>wet+30&&Math.random()<dt*.4){ D.splice(i,1); continue; } }
        const r=d.r, a=r*(d.v>0?.80:.92), b=r*(d.v>0?1.22:1.04); if(r>2.2*u&&bg){ c.save(); c.beginPath(); c.ellipse(d.x,d.y,a,b,0,0,7); c.clip(); c.translate(d.x,d.y); c.scale(1,-1); c.globalAlpha=.9*(1-.7*ink); c.drawImage(bg,-r*2.1+(d.x/w-.5)*-r*1.4,-r*1.25,r*4.2,r*2.5); c.restore(); }
        if(ink>.02){ c.fillStyle=`rgba(7,6,10,${.88*ink})`; c.beginPath(); c.ellipse(d.x,d.y,a,b,0,0,7); c.fill(); } c.fillStyle='rgba(9,14,26,.42)'; c.beginPath(); c.ellipse(d.x,d.y,a,b,0,Math.PI,Math.PI*2); c.ellipse(d.x,d.y-b*.02,a*.93,b*.62,0,Math.PI*2,Math.PI,true); c.fill(); c.fillStyle=`rgba(226,240,252,${.50-.26*ink})`; c.beginPath(); c.ellipse(d.x,d.y,a,b,0,.35,Math.PI-.35); c.ellipse(d.x,d.y-b*.10,a*.92,b*.94,0,Math.PI-.45,.45,true); c.fill(); c.fillStyle='rgba(255,255,255,.92)'; c.beginPath(); c.ellipse(d.x-a*.34,d.y-b*.42,Math.max(.5,a*.17),Math.max(.5,b*.13),-.5,0,7); c.fill(); } }; f.pour=0; return f; }
  // ---------- what one hears: the rain on the street, single drops on the roof, and, where she is taking you, the hum of the lamps
  function weather(){ let ac; try{ ac=new (window.AudioContext||window.webkitAudioContext)(); }catch(e){ return null; } const out=ac.createGain(), n=ac.sampleRate*5, B=ac.createBuffer(2,n,ac.sampleRate); out.gain.value=0; out.connect(ac.destination); for(let q=0;q<2;q++){ const d=B.getChannelData(q); let a=0,b=0,e=0; for(let i=0;i<n;i++){ const w=Math.random()*2-1; a=.997*a+.030*w; b=.963*b+.090*w; e=.57*e+.38*w; d[i]=(a+b+e+w*.10)*.42; } }
    const lay=(rate,type,f,q,v)=>{ const s=ac.createBufferSource(), F=ac.createBiquadFilter(), g=ac.createGain(); s.buffer=B; s.loop=true; s.playbackRate.value=rate; F.type=type; F.frequency.value=f; F.Q.value=q; g.gain.value=v; s.connect(F).connect(g).connect(out); s.start(0,Math.random()*4); return g; }; const hiss=lay(1,'highpass',900,.4,0), low=lay(.55,'lowpass',520,.5,.26);
    const hum=ac.createGain(), O=ac.createOscillator(), HF=ac.createBiquadFilter(), re=new Float32Array(26), im=new Float32Array(26); for(let k=1;k<26;k++) im[k]=(k%2?.6:1)/Math.pow(k,.62)*(.6+.4*Math.sin(k*2.3)); O.setPeriodicWave(ac.createPeriodicWave(re,im)); O.frequency.value=120; HF.type='bandpass'; HF.frequency.value=980; HF.Q.value=.45; hum.gain.value=0; O.connect(HF).connect(hum).connect(out); O.start();
    // under the ground everything has an echo
    const room=ac.createConvolver(), hall=ac.createGain(); { const l=Math.round(ac.sampleRate*1.5), I=ac.createBuffer(2,l,ac.sampleRate); for(let q=0;q<2;q++){ const d=I.getChannelData(q); let a=0; for(let i=0;i<l;i++){ a=.55*a+.45*(Math.random()*2-1); d[i]=a*Math.pow(1-i/l,2.6)*(i<ac.sampleRate*.011?0:1); } } room.buffer=I; hall.gain.value=0; hall.connect(room).connect(out); }
    let some=0, cry=null; (async()=>{ try{ const s=app.files?.['scream.mp3'], b=s?Uint8Array.from(atob(s.split(',')[1]),c=>c.charCodeAt(0)).buffer:await (await fetch(at('scream.mp3'))).arrayBuffer(); cry=await ac.decodeAudioData(b); }catch(e){} })();
    const drop=(f,q,v,l)=>{ const s=ac.createBufferSource(), F=ac.createBiquadFilter(), g=ac.createGain(), p=ac.createStereoPanner?.(), t=ac.currentTime; s.buffer=B; F.type='bandpass'; F.frequency.value=f; F.Q.value=q; g.gain.setValueAtTime(v,t); g.gain.exponentialRampToValueAtTime(.0006,t+l); s.connect(F).connect(g); g.connect(hall); if(p){ p.pan.value=rand(-.8,.8); g.connect(p).connect(out); } else g.connect(out); s.start(t,Math.random()*4.5,l+.02); };
    const loud=()=>app.snd&&app.snd.on===false?0:.5, T=setInterval(()=>{ if(ac.state!=='running') return; if(Math.random()<.75*some) drop(rand(1700,5200),2.4,.5*Math.pow(Math.random(),2.6),rand(.012,.03)); if(Math.random()<.055*some) drop(rand(620,1100),7,rand(.5,1.1),.05); },62); out.gain.setTargetAtTime(loud(),ac.currentTime,.9); ac.resume?.(); const to=(g,v,s=.7)=>g.gain.setTargetAtTime(v,ac.currentTime,s);
    let place=0, far=0; const set=()=>{ const P=[[.34,.55,0,1,0],[.11,.48,.018,.45,.55],[.05,.42,.013,.6,.7],[.016,.36,.004,.7,.8],[0,.28,.030,.5,.7]][place], k=far; to(hiss,P[0]*[1,.5,.15,0][k]); to(low,P[1]*[1,.9,.62,.4][k]); to(hum,Math.max(P[2],[0,.012,.034,.045][k])*.8); some=P[3]*[1,.6,.3,.1][k]; to(hall,P[4],.1); };
    const puff=(type,f,q,v,l,d=0,p=0)=>{ const s=ac.createBufferSource(), F=ac.createBiquadFilter(), g=ac.createGain(), t=ac.currentTime+d; s.buffer=B; F.type=type; F.frequency.value=f; F.Q.value=q; g.gain.setValueAtTime(.0005,t); g.gain.exponentialRampToValueAtTime(v,t+.006); g.gain.exponentialRampToValueAtTime(.0005,t+l); s.connect(F).connect(g); g.connect(hall); const P=ac.createStereoPanner?.(); if(P){ P.pan.value=p; g.connect(P).connect(out); } else g.connect(out); s.start(t,Math.random()*4.5,l+.05); };
    // she has a voice. mine is only a mumble, no words in it: the middles of syllables, one after the other
    const VO={}; let M=null, now=[], LEAD={}; /* how long she draws breath before she speaks */ (async()=>{ const dec=s=>ac.decodeAudioData(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer); try{ const j=await (await fetch(app.files?.['mumble.json']||new URL('d/mumble.json'+V,import.meta.url).href)).json(), b=await dec(j.a), d=b.getChannelData(0); let o=0; while(o<d.length&&Math.abs(d[o])<.02) o++; M={b,n:j.n,s:j.s,o:Math.max(0,o/b.sampleRate-.004),l:-1}; const L=await (await fetch(at('voice.json'))).json(); LEAD=L['~']||{}; delete L['~']; for(const k in L) VO[k]=await dec(L[k]); }catch(e){} })();
    const play=(b,rate,v,o={})=>{ const s=ac.createBufferSource(), g=ac.createGain(); s.buffer=b; s.playbackRate.value=rate; g.gain.value=v; if(o.low){ const F=ac.createBiquadFilter(); F.type='lowpass'; F.frequency.value=o.low; s.connect(F).connect(g); } else s.connect(g); g.connect(ac.destination); g.connect(hall); s.start(ac.currentTime+(o.at||0),o.from||0,o.long||undefined); return [s,g]; }, hold=()=>{ for(const [s,g] of now){ g.gain.setTargetAtTime(0,ac.currentTime,.03); try{ s.stop(ac.currentTime+.2); }catch(e){} } now=[]; };
    return {hold,mumble:(q=1)=>{ const l=loud()*2; if(!M||!l) return; let k; do k=Math.floor(Math.random()*M.n); while(k===M.l); M.l=k; const r=q*rand(.93,1.08); play(M.b,r,.40*l*rand(.8,1),{from:M.o+k*M.s,long:M.s*.96}); },
      // k: how far she is from what she was. her voice goes down with it, and somebody else speaks along
      talk:(t,k=0)=>{ hold(); const b=VO[t], l=loud()*2; if(!b||!l) return 0; const r=[1,.96,.87,.80][k]??1; now.push(play(b,r,1.05*l)); if(k>1){ now.push(play(b,r*.52,.75*l,{low:850})); now.push(play(b,r*1.02,.35*l,{at:.05})); } return b.duration/r; }, lead:t=>LEAD[t]||0,
      mood:k=>{ far=k; set(); },place:n=>{ place=n; set(); },
      // a bare wet foot on concrete; a lamp that goes out, one that comes on
      step:(v,p)=>{ puff('bandpass',rand(330,460),.9,1.5*v,.085,0,p); puff('highpass',1700,.5,.30*v,.12,.018,p); if(Math.random()<.5) puff('bandpass',rand(900,1500),3,.35*v,.05,rand(.10,.17),p); },lamp:on=>{ puff('highpass',on?2600:1900,.7,.55,.03); puff('lowpass',130,.8,on?.9:1.6,.16); if(on) for(let i=0;i<4;i++) puff('bandpass',2900,4,.22,.03,.05+i*rand(.05,.09)); },
      hush:s=>{ const t=ac.currentTime; out.gain.cancelScheduledValues(t); out.gain.setValueAtTime(0,t); out.gain.setTargetAtTime(loud(),t+s,.25); },
      cry:()=>{ const t=ac.currentTime, l=loud()*2; if(!l) return; out.gain.cancelScheduledValues(t); out.gain.setValueAtTime(loud(),t); for(const [r,v,d] of [[1.1,1.0,0],[.82,.7,.05]]) if(cry){ const s=ac.createBufferSource(), g=ac.createGain(); s.buffer=cry; s.playbackRate.value=r; g.gain.value=v*l; s.connect(g).connect(ac.destination); s.start(t+d); } const s=ac.createBufferSource(), F=ac.createBiquadFilter(), g=ac.createGain(); s.buffer=B; F.type='lowpass'; F.frequency.setValueAtTime(900,t); F.frequency.exponentialRampToValueAtTime(70,t+1.0); g.gain.setValueAtTime(2.2*l,t); g.gain.exponentialRampToValueAtTime(.001,t+1.3); s.connect(F).connect(g).connect(ac.destination); s.start(t,0,1.4); },
      sleep:v=>v?ac.suspend():ac.resume(),stop:()=>{ clearInterval(T); to(out,0,.25); setTimeout(()=>ac.close().catch(()=>{}),1200); }}; }
  // ---------- one line after the other
  const alive=()=>{ if(gone) throw 'left'; };
  // resolves when somebody taps; with auto, by itself after a while
  const next=s=>new Promise((ok,no)=>{ if(skip) return setTimeout(ok,60); left=no; let t=0; const f=(tap,on)=>{ if(on){ clearTimeout(t); t=setTimeout(()=>f(true),s*1000); return; } clearTimeout(t); go=left=null; ok(); }; go=f; if(auto) t=setTimeout(()=>f(true),s*1000); });
  const hurry=v=>{ skip=v; $('[data-k=skip]')?.setAttribute('aria-pressed',v); };
  async function tell(q){ if(!READ.has(q.say)){ hurry(false); READ.add(q.say); } const p=$('.say'), T=[...q.say], W=$('.who'), name=q.who==='her'?'???':q.who==='me'?'나':''; W.classList.toggle('on',!!name); if(name) W.textContent=name; el.classList.toggle('hers',q.who==='her'); el.classList.toggle('mine',q.who==='me'); $('.more').classList.remove('on'); p.innerHTML=''; p.classList.remove('runs'); const S=T.map(t=>{ const s=document.createElement('span'); s.textContent=t; p.append(s); return s; }); log.push([name,q.say]); if(q.who==='her') wet=Math.min(70,wet+6);
    const mine=q.who==='me', first=T.findIndex(t=>/[가-힣]/.test(t)), long=t=>t==='…'?.30:t==='.'||t==='?'||t==='!'?.24:t===','?.20:t===' '?.03:mine?.054:.052, up=/\?[.…]*$/.test(q.say); let n=0, pace=1, until_=0; air?.hold(); /* the words come as she speaks them */
    says=q.who==='her'&&!bad&&at_!==3; let all=skip; go=()=>{ all=true; }; for(let i=0;i<S.length&&!all;i++){ alive(); S[i].className='on'; const t=T[i]; if(q.who==='her'&&i===first&&!skip){ const d=air?.talk(q.say,q.real?2:bad)||0; if(d){ until_=performance.now()+d*1000; const l=air.lead(q.say); if(l){ S[i].className=''; await wait(l); alive(); S[i].className='on'; } pace=clamp((d-l-.10)/T.slice(first,-1).reduce((a,t)=>a+long(t),.001),.6,2.6); } } if(mine&&/[가-힣0-9]/.test(t)&&n++%2===0) air?.mumble(up&&i>T.length-5?1.16:1); await wait(long(t)*pace); } for(const s of S) s.className='on'; if(says) speak(lips); says=false; alive(); go=null; if(q.runs){ p.classList.add('runs'); S.forEach(s=>s.style.animationDelay=rand(.8,2.6)+'s'); } $('.more').classList.add('on'); if(q.ask){ await wait(.35); return; } await next(Math.max(1.0+T.length*.05,(until_-performance.now())/1000+.5)); alive(); }
  function level(){ $('.lv').style.transform=`translateY(${(92-clamp(love,.04,1)*(love>=FULL?98:80)).toFixed(1)}px)`; $('.love').classList.toggle('full',love>=FULL); }
  function ask(L){ hurry(false); return new Promise((ok,no)=>{ left=no; const P=$('.pick'); P.innerHTML=''; el.classList.add('asks'); $('.love').classList.add('on'); const pick=i=>{ if(!P.classList.contains('on')) return; P.classList.remove('on'); [...P.children].forEach((b,k)=>b.classList.toggle('it',k===i)); keys=null; left=null; setTimeout(()=>{ el.classList.remove('asks'); P.innerHTML=''; ok(L[i]); },620); }; let k=-1; const mark=n=>{ k=(n+L.length)%L.length; P.children[k].focus({preventScroll:true}); };
      L.forEach((a,i)=>{ const b=document.createElement('button'); b.type='button'; b.style.setProperty('--i',i); b.innerHTML='<span></span>'; b.firstChild.textContent=a.t; b.addEventListener('click',e=>{ e.stopPropagation(); pick(i); }); P.append(b); }); keys=c=>{ if(/^(Digit|Numpad)[1-9]$/.test(c)&&+c.slice(-1)<=L.length) pick(+c.slice(-1)-1); else if(c==='ArrowDown'||c==='KeyS') mark(k+1); else if(c==='ArrowUp'||c==='KeyW') mark(k<0?L.length-1:k-1); else if((c==='Enter'||c==='Space'||c==='KeyE')&&k>=0) pick(k); }; requestAnimationFrame(()=>P.classList.add('on')); }); }
  async function likes(v){ log.push(['나',v.t]); const h=$('.love'); h.classList.remove('up','down'); void h.offsetWidth; h.classList.add(v.v>0?'up':'down'); await wait(v.v>0?.45:.1); love=clamp(love+v.v,0,1); level(); if(love>.8) app.vow?.().catch(()=>{}); await wait(.7); alive(); }
  // what comes of an answer. after a wrong one she is hurt first, and then no longer quite herself
  async function answer(S,a,q){ await likes(a); if(q.dare){ await one(S,a.then[0]); if(a.v>0) return; for(const l of S.lost) await one(S,l); throw 'lost'; } const worse=a.v<0, was=bad, k=clamp(bad+cost()[worse?0:a.v>.1?2:1],0,3); if(k===3){ await one(S,a.then[0]); for(const q of S.lost) await one(S,q); throw 'lost'; } if(!worse) await turn(k); for(let i=0;i<a.then.length;i++){ if(worse&&i===1) await turn(k); await one(S,a.then[i]); } if(worse) await one(S,{who:'me',say:S.see[k]}); else if(was&&!k) await one(S,{who:'me',say:S.back}); }
  // for as long as it takes to blink it is not her, and not this street
  const cut=v=>{ const D=$('.dark'); D.style.transition='none'; D.style.opacity=v; }, only=n=>{ for(const i of el.querySelectorAll('.real img')) i.style.opacity=i.dataset.n===n?1:0; $('.real').classList.toggle('on',!!n); };
  async function flash(){ await wait(.55); alive(); air?.hush(.62); cut(1); buzz([20,60,50]); await wait(.10); only('ghost'); cut(0); await wait(.17); cut(1); only(''); el.classList.add('snap'); look('calm'); wet=95; drops.pour=4.2; await wait(.13); cut(0); el.classList.remove('snap'); await wait(.45); alive(); }
  // the first time one's eyes meet: for a moment she stands down there, as one has met her, far enough away to be seen from head to foot
  async function glimpse(){ await wait(.3); alive(); air?.hush(.5); cut(1); buzz([20,50,40]); await wait(.07); only('stand'); cut(0); await wait(.22); cut(1); only(''); await wait(.10); cut(0); await wait(.5); alive(); }
  // a drawing cannot hold her any longer
  async function lunge(){ await wait(.25); alive(); el.classList.add('cut'); el.classList.remove('talks'); $('.love').classList.remove('on'); cut(1); bad=3; el.dataset.bad=3; await wait(.12); air?.cry(); buzz([60,30,200,30,300]); el.classList.add('near'); for(const [a,b] of [[.13,.05],[.11,.04],[.26,.05]]){ cut(0); await wait(a); cut(1); await wait(b); } $('.real').classList.add('shake'); only('bite0'); cut(0); for(let i=0;i<BITES;i++){ only('bite'+i); await wait([.075,.07,.07,.07,.075,.08,.09,.34][i]); } cut(1); air?.hush(9); await wait(.7); }
  // ---------- down there. she turns round and goes ahead into the entrance; then one floor after the other, and on each of them a lamp less, and the window wetter
  let feet=0, foot=0; const speak_=async()=>{ $('.say').innerHTML=''; $('.who').classList.remove('on'); $('.more').classList.remove('on'); el.classList.add('talks'); await wait(.3); alive(); }, treads=v=>{ clearInterval(feet); if(v) feet=setInterval(()=>{ if(!document.hidden&&!skip) air?.step(v,(foot^=1)?.14:-.14); },580); };
  async function down_(n){ el.classList.remove('talks'); await wait(.25); alive(); if(n===1){ el.classList.remove('nod'); look('walk'); el.classList.add('turns'); await wait(.55); alive(); treads(.55); el.classList.add('leaves'); await wait(1.75); alive(); } else { treads(0); air?.lamp(false); el.classList.add('flick'); buzz([20,50,20]); await wait(.42); alive(); }
    cut(1); await wait(.10); if(n<3){ await app.shard?.show('woman',n-1); alive(); } el.classList.add('snap'); el.classList.remove('turns','leaves','flick'); at_=n; el.dataset.at=n; look('walk'); air?.place(n); wet=Math.max(wet,[0,30,46,62,80][n]); drops.pour=[0,.8,1.6,2.6,3.4][n]; inkTo=Math.max(inkTo,[0,.08,.18,.34,.22][n]); await wait(n===4?.75:.42); alive(); if(n<4) treads([0,1,.9,.8][n]); $('.dark').style.transition='opacity .5s'; $('.dark').style.opacity=0; await wait(.35); el.classList.remove('snap'); if(n===4) await wait(.65); alive(); await speak_(); }
  // the last lamp goes out, and nothing is left but the words
  async function dark(){ el.classList.remove('talks'); await wait(.5); alive(); air?.lamp(false); el.classList.add('flick'); buzz([30,60,40]); await wait(.45); el.classList.add('blind'); el.classList.remove('flick'); air?.hush(.7); await wait(.9); alive(); await speak_(); }
  // she as she is
  async function real(){ el.classList.remove('talks'); await wait(.35); alive(); bad=2; el.dataset.bad=2; look('calm'); air?.mood(2); buzz([20,60,50]); for(const [a,b] of [[.07,.10],[.05,.22]]){ el.classList.remove('blind'); air?.lamp(true); await wait(a); el.classList.add('blind'); await wait(b); } el.classList.remove('blind'); wet=95; drops.pour=2; inkTo=.6; await wait(.8); alive(); await speak_(); }
  // the lamps come on again, and it is her
  async function light(){ el.classList.remove('talks'); await wait(.3); alive(); el.classList.add('blind','snap'); air?.lamp(false); bad=0; el.dataset.bad=0; look('shy'); inkTo=.05; air?.mood(0); await wait(.8); alive(); for(const [a,b] of [[.05,.12],[.09,.16]]){ air?.lamp(true); el.classList.remove('blind'); await wait(a); el.classList.add('blind'); await wait(b); } air?.lamp(true); el.classList.remove('blind'); await wait(.1); el.classList.remove('snap'); await wait(.7); alive(); await speak_(); }
  // the eyes open, close again, open
  async function wake(){ el.classList.remove('talks'); await Promise.all([seen,wait(.5)]); alive(); air?.mood(0); el.classList.add('wakes'); await wait(3.0); alive(); $('.lids').remove(); el.classList.remove('wakes','sleeps'); el.classList.add('talks'); await wait(.45); alive(); }
  async function one(S,q){ alive(); if(q.wake) return wake(); if(q.flash) return flash(); if(q.glimpse) return glimpse(); if(q.lunge) return lunge(); if(q.down) return down_(q.down); if(q.dark) return dark(); if(q.light) return light(); if(q.real) await real(); el.classList.toggle('gives',!!q.gift); if(q.enter){ el.classList.add('there'); await wait(.75); } if(q.her) look(q.her); if(q.hush){ dry=true; air?.hush(99); } if(q.say) await tell(q); if(q.ask){ const a=await ask(q.ask); alive(); await answer(S,a,q); } }
  // the maze that it was called from: silent, and nothing in it hears a key
  let was=false; const under=v=>{ const g=app.G; if(!g) return; document.body.classList.toggle('reading',v); app.phone?.wait?.(v); app.snd.away(v); if(v){ was=g.read; g.read=true; app.release(); app.freeMouse(); } else { g.read=was; app.catchMouse(); } };
  let keys=null, drops=null, raf=0, seen=null; const down=e=>{ if(!U.on||e.metaKey||e.ctrlKey) return; e.stopImmediatePropagation(); if(e.code==='Tab') return; e.preventDefault(); if(e.repeat) return; if(e.code==='Escape') return U.leave(); if(keys) return keys(e.code); if(['Space','Enter','KeyE','ArrowRight','ArrowDown'].includes(e.code)) go?.(true); }, hid=()=>air?.sleep(document.hidden);
  U.leave=()=>{ if(gone) return; gone=true; go=null; left?.('left'); };
  // plays it from the first line to the last: 'wed' (her heart is full: that is the end of the game), 'won' (whoever else gets to the end gets her letters, however much she likes him), 'lost', or 'left' if somebody did not want to hear the end
  U.play=async(S=SCENE)=>{ if(U.on) return 'left'; U.on=true; gone=false; auto=skip=false; love=.45; bad=at_=0; wet=0; dry=false; ink=inkTo=0; log=[]; keys=go=left=null; let how='left'; under(true); await Promise.all([dress(),plan()]); build(); addEventListener('keydown',down,{capture:true}); document.addEventListener('visibilitychange',hid);
    try{ seen=load(); seen.catch(()=>{}); await letters(); alive(); const far=rain($('.rain'),false), near=rain($('.rain.near'),true); drops=glass($('.box canvas')); let last=0; const f=ts=>{ raf=requestAnimationFrame(f); const t=ts/1000, dt=Math.min(.05,t-last||.016); last=t; if(document.hidden) return; far(dt); near(dt); drops(dt); if(!bad&&LOOK[face][3]&&el.classList.contains('there')&&(blinkAt-=dt)<0){ const [l,t]=BLINK[++winks]; lid=l; eyes(); blinkAt=t; if(winks===3){ winks=-1; blinkAt=Math.random()<.16?.12:rand(2.4,5.6); } } if(says&&(lipAt-=dt)<0){ lipAt=rand(.09,.15); speak('chohoh'.replace(mouth||lips,'')[Math.floor(Math.random()*5)]); } }; raf=requestAnimationFrame(f);
      air=weather(); el.classList.add('open','sleeps'); await wait(1.1); alive(); el.classList.add('talks'); await wait(.5); const first=!U.been++; for(const q of first?S.begin:S.again) await one(S,q); for(const q of S.talk) await one(S,q); const end=love>=FULL?'wed':love>=FOND?'good':'odd'; for(const q of S[end]) await one(S,q); how=end==='wed'?end:'won'; }catch(e){ if(e==='lost') how='lost'; else if(e!=='left') console.error(e); }
    treads(0); skip=false; el.classList.add('shut'); air?.stop(); air=null; await wait(how==='won'||how==='wed'?1.5:.5); cancelAnimationFrame(raf); removeEventListener('keydown',down,{capture:true}); document.removeEventListener('visibilitychange',hid); under(false); el.remove(); el=null; pics={}; U.on=false; return how; };
  // as one of the games that begin when one is caught
  U.bout=()=>U.play().then(async h=>{ if(h==='wed') try{ const W=await app.vow(); return await W.play(); }catch(e){ console.error(e); /* then at least her letters */ return true; } return h==='left'?'quit':h==='won'; }); U.end=()=>{};
  U.state=()=>({love:+love.toFixed(2),bad,at:at_,wet,face,line:$?.('.say')?.textContent}); return U; }
