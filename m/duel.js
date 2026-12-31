// one game against the man under the sheet, without any pictures: who fights, what everybody can do, who is strong against whom, and what he thinks up.
// a turn goes in as two choices and comes out as a list of things that happen, one after the other. deal.js shows them
export const WHO={
  guard:{name:'경비원',hp:66,quick:5,moves:['club','light','old','home']},
  long:{name:'긴 사람',hp:64,quick:3,moves:['sweep','stoop','behind','still']},
  crawler:{name:'기는 것',hp:54,quick:9,moves:['pounce','bite','shriek','pound']},
  woman:{name:'젖은 여자',hp:61,quick:4,moves:['hair','wail','rain','letter']},
  boxer:{name:'복서',hp:66,quick:7,moves:['jab','hook','count','upper']},
  me:{name:'나',hp:68,quick:6,moves:['torch','kick','breath','blindly']},
  man:{name:'도박꾼',hp:80,quick:6,moves:['cards','coin','neck','stake','sleeve']}};
export const GHOSTS=['guard','long','crawler','woman','boxer'];
// everybody down here beats two of the others and loses to two. the reasons are the same as in the maze
export const BEATS={
  guard:{long:'긴 사람은 불빛을 받으면 굳어 버린다.',boxer:'그날 이기고 있던 건 경비원이다.'},
  long:{crawler:'눈 없는 상대 앞에서는 마음껏 움직인다.',woman:'기다리던 사람이라서 여자는 못 피한다.'},
  crawler:{guard:'눈이 없으니 손전등이 안 통한다.',boxer:'벨트 아래라서 복서가 못 때린다.'},
  woman:{crawler:'귀가 밝아서 울음소리가 너무 아프다.',guard:'물에 젖어서 손전등이 꺼졌다.'},
  boxer:{long:'가만히 서 있는 동안 열까지 세었다.',woman:'서서 울기만 하니까 열까지 세었다.'}};
export const match=(a,b)=>BEATS[a]?.[b]?1.45:BEATS[b]?.[a]?.72:1;
// p: how hard, a: how often it lands, n: how many times, first: before everybody else, one: only once in a game
export const MOVE={
  club:{n:'곤봉',d:'세게 내리친다',p:26,a:.95}, light:{n:'눈에 비추기',d:'자주 빗나가게 한다',p:10,a:1,eyes:1}, old:{n:'옛날 주먹',d:'아주 셈, 가끔 빗나감',p:36,a:.75}, home:{n:'딸 목소리',d:'기운을 많이 되찾는다',p:0,a:1,self:1,one:1},
  sweep:{n:'긴 팔',d:'세게 후려친다',p:26,a:.95}, stoop:{n:'내려다보기',d:'겁줘서 공격 약하게',p:10,a:1}, behind:{n:'등 뒤로',d:'피하고, 다음에 세게',p:0,a:1,self:1,first:1}, still:{n:'무궁화 꽃',d:'한 번 못 움직인다',p:12,a:1,rest:1},
  pounce:{n:'달려들기',d:'먼저 덮친다',p:24,a:.95}, bite:{n:'물어뜯기',d:'때린 만큼 회복',p:17,a:.95}, shriek:{n:'비명',d:'상대가 더 아파한다',p:9,a:1}, pound:{n:'벽 두드리기',d:'다섯 번 두드린다',p:8,a:.92,k:5},
  hair:{n:'머리카락',d:'목을 감아 계속 아픔',p:13,a:.95}, wail:{n:'울음소리',d:'귀가 찢어진다',p:25,a:.95}, rain:{n:'빗물',d:'젖어서 더 아파한다',p:10,a:1}, letter:{n:'러브레터',d:'반해서 자기를 때린다',p:0,a:.9,rest:1},
  jab:{n:'잽',d:'먼저 두 번 친다',p:12,a:.95,k:2,first:1}, hook:{n:'훅',d:'아주 셈, 가끔 빗나감',p:35,a:.78}, count:{n:'열까지 세기',d:'다음 주먹이 세진다',p:0,a:1,self:1}, upper:{n:'어퍼컷',d:'제일 셈, 한 번 쉰다',p:54,a:.9},
  torch:{n:'손전등',d:'손전등으로 때린다',p:20,a:.95}, kick:{n:'발차기',d:'셈, 가끔 빗나감',p:30,a:.75}, breath:{n:'숨 참기',d:'덜 아프고 조금 회복',p:0,a:1,self:1,first:1}, blindly:{n:'눈 감고 돌진',d:'아주 셈, 반은 빗나감',p:52,a:.5},
  cards:{n:'카드 날리기',d:'',p:9,a:.9,k:'dice'}, coin:{n:'동전 던지기',d:'',p:42,a:.5}, neck:{n:'깨물기',d:'',p:24,a:.95}, stake:{n:'판돈 올리기',d:'',p:0,a:1,self:1}, sleeve:{n:'소매 속 카드',d:'',p:0,a:1,self:1,one:1}};
// what I can do for the one who fights for me, each of it once
export const HELP={shine:{n:'손전등 비추기',d:'상대가 자주 빗나간다'}, cheer:{n:'응원하기',d:'다음 공격이 세진다'}, feed:{n:'건전지 먹이기',d:'기운을 많이 되찾는다'}};
// 은/는, 이/가, 을/를, 으로/로
export const jo=(w,p)=>{ const [a,b]=p.split('/'), c=w.charCodeAt(w.length-1)-0xAC00, t=c>=0&&c<11172?c%28:0; return w+(p==='으로/로'?t&&t!==8?a:b:t?a:b); };

// at: which of the three values, for easy, as it is and hard
export function duel({hard=1,at=L=>L[hard],beaten={},rnd=Math.random}={}){
  const g={turn:0,stake:0,sides:{a:{team:[],on:0,help:{shine:1,cheer:1,feed:1}},b:{team:[],on:0}},over:null}, rand=(a,b)=>a+rnd()*(b-a), OTHER={a:'b',b:'a'};
  // a: my side, b: his
  const make=(who,side)=>{ const W=WHO[who], hp=Math.round(W.hp*(who==='man'?at([.72,.88,1.02]):side==='b'?at([.82,.94,1.04]):1)); return {who,name:W.name,hp,max:hp,side,free:side==='b'||!GHOSTS.includes(who)||!!beaten[who],used:{},next:1,weak:0,blind:0,wet:0,hurt:0,frozen:0,charm:0,dodge:0,guard:0,count:0,tired:0,last:''}; };
  g.add=(side,who)=>{ const f=make(who,side); g.sides[side].team.push(f); return f; };
  g.now=side=>g.sides[side].team[g.sides[side].on]; g.left=side=>g.sides[side].team.filter(f=>f.hp>0).length;
  // which of his moves he may choose just now. the last one only does something for somebody who has beaten him before
  g.can=(f,k)=>{ const i=WHO[f.who].moves.indexOf(k), m=MOVE[k]; if(i===3&&!f.free) return 'locked'; if(m.one&&f.used[k]) return 'used'; if(m.rest&&f.last===k) return 'rest'; return ''; };
  g.moves=f=>WHO[f.who].moves.filter(k=>!g.can(f,k));
  const state=out=>out.push({k:'state',...Object.fromEntries(['a','b'].map(s=>{ const f=g.now(s); return [s,{blind:f.blind,weak:f.weak,wet:f.wet,how:f.how,hurt:f.hurt,frozen:f.frozen,charm:f.charm,tired:f.tired,up:f.next>1.05}]; }))});
  // ---------- one of them does something
  function act(side,c,out){ const f=g.now(side), e=g.now(OTHER[side]), S=g.sides[side]; if(f.hp<=0) return;
    const say=(t,o)=>out.push({k:'say',t,...o}), hurt=(who,d,o={})=>{ who.hp=Math.max(0,who.hp-d); out.push({k:'hit',side:who.side,d,hp:who.hp,...o}); if(who.hp<=0){ out.push({k:'fall',side:who.side}); } };
    if(c.swap!==undefined){ out.push({k:'back',side}); S.on=c.swap; const n=g.now(side); n.last=''; out.push({k:'out',side,who:n.who}); return; }
    if(c.help){ S.help[c.help]=0; out.push({k:'help',how:c.help,side}); if(c.help==='shine'){ if(e.who==='crawler') say('눈이 없어서 아무렇지도 않다…',{no:1}); else { e.blind=3; say(`${jo(e.name,'은/는')} 눈이 부시다!`); } } else if(c.help==='cheer'){ f.next*=1.7; say(`${jo(f.name,'은/는')} 신이 났다!`); } else { const n=Math.min(28,f.max-f.hp); f.hp+=n; out.push({k:'heal',side,d:n,hp:f.hp}); say(`${jo(f.name,'이/가')} 찌릿찌릿 기운을 차렸다!`); } return; }
    // he cannot
    if(f.frozen){ f.frozen=0; out.push({k:'stuck',side,why:'frozen'}); say(`${jo(f.name,'은/는')} 굳어서 움직일 수가 없다!`); return; }
    if(f.tired){ f.tired=0; out.push({k:'stuck',side,why:'tired'}); say(`${jo(f.name,'은/는')} 숨을 고르고 있다…`); return; }
    if(f.charm){ f.charm=0; out.push({k:'move',side,m:'self'}); say(`${jo(f.name,'은/는')} 반해서 자기를 때렸다!`); hurt(f,Math.round(rand(18,23)),{own:1}); return; }
    const k=c.move, m=MOVE[k]; f.used[k]=1; f.last=k; say(`${f.name}의 ${m.n}!`,{now:1}); out.push({k:'move',side,m:k});
    if(m.self){
      if(k==='home'){ const n=Math.min(30,f.max-f.hp); f.hp+=n; out.push({k:'heal',side,d:n,hp:f.hp}); say('“아빠” 하는 소리에 기운을 차렸다!'); }
      else if(k==='behind'){ f.dodge=1; f.next*=1.65; say('어둠 속으로 사라졌다…'); }
      else if(k==='count'){ f.count=Math.min(3,f.count+1); f.next*=1.75; say(['','하나, 둘, 셋…','넷, 다섯, 여섯…','일곱, 여덟, 아홉…!'][f.count]); }
      else if(k==='breath'){ f.guard=1; const n=Math.min(9,f.max-f.hp); f.hp+=n; out.push({k:'heal',side,d:n,hp:f.hp}); say('숨을 꾹 참았다.'); }
      else if(k==='stake'){ g.stake=3; say('이제 서로 훨씬 아프다!'); }
      else if(k==='sleeve'){ const n=Math.min(22,f.max-f.hp); f.hp+=n; out.push({k:'heal',side,d:n,hp:f.hp}); say('소매에서 카드가 나왔다. 속임수다!'); }
      return; }
    if(k==='letter'){ if(rnd()<m.a&&!e.dodge){ e.charm=1; say(`${jo(e.name,'은/는')} 얼굴이 빨개졌다…`); } else { out.push({k:'miss',side}); say('편지를 안 받았다…'); } return; }
    // it lands or it does not
    const hits=m.k==='dice'?1+Math.floor(rnd()*5):m.k||1, aim=m.a*(f.blind&&f.who!=='crawler'?.62:1), mu=match(f.who,e.who); let n=0, sum=0, crit=0;
    if(e.dodge){ out.push({k:'miss',side,gone:1}); say(`${jo(e.name,'은/는')} 거기 없었다!`); f.next=1; f.count=0; return; }
    if(k==='light'&&e.who==='crawler'){ say('눈이 없어서 아무렇지도 않다…',{no:1}); return; }
    for(let i=0;i<hits;i++){ if((i===0||hits===1)?rnd()>aim:rnd()>Math.max(aim,.8)) { if(i===0) break; continue; } const c2=rnd()<.06, d=Math.max(1,Math.round(m.p*mu*f.next*(f.weak?.62:1)*(e.wet?1.35:1)*(e.guard?.38:1)*(g.stake?1.45:1)*(c2?1.5:1)*(side==='b'?at([.62,.74,.88]):1)*rand(1.04,1.24))); n++; sum+=d; crit||=c2; hurt(e,d,{strong:mu>1,weak:mu<1,crit:c2,i,of:hits,m:k}); if(e.hp<=0) break; }
    f.next=1; f.count=0;
    if(!n){ out.push({k:'miss',side}); if(k==='coin'){ say('동전이 뒷면이다!'); hurt(f,Math.round(rand(13,17)),{own:1}); } else say('빗나갔다!'); if(k==='upper') f.tired=1; return; }
    if(crit) say('급소에 맞았다!'); if(mu>1) say('제대로 통했다!',{why:BEATS[f.who][e.who],a:f.who,b:e.who}); else if(mu<1) say('별로 안 통한다…',{why:BEATS[e.who][f.who],a:e.who,b:f.who}); if(hits>1&&n>1) say(`${n}번 맞았다!`);
    if(k==='upper') f.tired=1;
    if(k==='bite'){ const h=Math.min(Math.round(sum*.8),f.max-f.hp); if(h>0&&f.hp>0){ f.hp+=h; out.push({k:'heal',side,d:h,hp:f.hp}); } }
    if(e.hp<=0) return;
    if(k==='light'){ e.blind=3; say(`${jo(e.name,'은/는')} 눈이 부시다!`); }
    else if(k==='stoop'){ e.weak=3; say(`${jo(e.name,'은/는')} 겁을 먹었다!`); }
    else if(k==='shriek'||k==='rain'){ e.wet=3; e.how=k; say(k==='rain'?`${jo(e.name,'이/가')} 흠뻑 젖었다!`:`${jo(e.name,'은/는')} 귀가 먹먹하다!`); }
    else if(k==='still'){ e.frozen=1; say(`${jo(e.name,'이/가')} 굳어 버렸다!`); }
    else if(k==='hair'){ e.hurt=2; say(`${jo(e.name,'은/는')} 목이 감겼다!`); } }
  // ---------- a whole turn: a and b are what the two have chosen
  g.play=(a,b)=>{ const out=[], C={a,b}, f=g.now('a'), e=g.now('b'), rank=(s,c)=>(c.swap!==undefined?200:c.help?150:MOVE[c.move].first?50:0)+WHO[g.now(s).who].quick*(g.now(s).blind?.8:1)+rnd()*2; g.turn++; const first=rank('a',a)>=rank('b',b)?'a':'b';
    for(const s of [first,OTHER[first]]){ if(g.now(s).hp<=0||g.now(OTHER[s]).hp<=0) continue; act(s,C[s],out); state(out); }
    for(const s of ['a','b']){ const q=g.now(s), o=g.now(OTHER[s]); if(q.hp>0&&q.hurt>0&&o.hp>0){ q.hurt--; const d=Math.round(rand(8,10)*(q.guard?.4:1)); q.hp=Math.max(0,q.hp-d); out.push({k:'say',t:`${jo(q.name,'은/는')} 목이 조인다…`},{k:'hit',side:s,d,hp:q.hp,slow:1}); if(q.hp<=0) out.push({k:'fall',side:s}); } if(q.weak) q.weak--; if(q.blind) q.blind--; if(q.wet) q.wet--; q.dodge=q.guard=0; }
    state(out); if(g.stake) g.stake--; if(!g.left('a')) g.over='b'; else if(!g.left('b')) g.over='a'; return out; };
  // somebody has to take the place of the one who has fallen
  g.next=(side,i)=>{ const S=g.sides[side]; S.on=i??S.team.findIndex(f=>f.hp>0); const f=g.now(side); return [{k:'out',side,who:f.who}]; };
  // ---------- how good a move is, all in all: what it will probably do, and what it is worth besides
  const worth=(f,e,k)=>{ const m=MOVE[k], hits=m.k==='dice'?3:m.k||1, d=m.p*hits*Math.min(1,m.a)*(f.blind?.7:1)*match(f.who,e.who)*f.next*(f.weak?.62:1)*(e.wet?1.35:1); let v=Math.min(d,e.hp*1.05); if(d>=e.hp) v+=22; const low=f.hp/f.max;
    if(k==='home'||k==='sleeve') v=low<.45?46:low<.7?16:0; else if(k==='light') v+=e.blind||e.who==='crawler'?-9:11; else if(k==='stoop') v+=e.weak?0:13; else if(k==='shriek'||k==='rain') v+=e.wet?0:e.hp>45?15:2; else if(k==='still') v+=20; else if(k==='behind') v=e.hp>40?24:12; else if(k==='letter') v=30; else if(k==='hair') v+=e.hurt?3:18; else if(k==='count') v=f.count>1?6:e.hp>50&&low>.4?29:8; else if(k==='breath') v=low<.35?18:8; else if(k==='upper') v-=14; else if(k==='stake') v=g.stake?0:f.hp>e.hp?22:9; else if(k==='coin') v-=5; else if(k==='bite') v+=low<.8?9:0; return v; };
  g.think=(side='b',wit)=>{ const f=g.now(side), e=g.now(OTHER[side]), w=wit??at([.45,.75,.95]), L=g.moves(f).map(k=>[k,worth(f,e,k)*rand(1-.55*(1-w),1+.55*(1-w))]).sort((a,b)=>b[1]-a[1]); if(rnd()>w&&L.length>1) return {move:L[Math.floor(rnd()*L.length)][0]}; return {move:L[0][0]}; };
  // which ghost he takes: one who beats mine, or at least one whom mine does not beat
  g.pick=(free,mine,wit)=>{ const w=wit??at([.35,.7,.95]), v=k=>mine.reduce((s,q)=>s+(match(k,q)-1)*(1)+(1-match(q,k))*.8,0)+rand(0,1.6*(1-w)); return [...free].sort((a,b)=>v(b)-v(a))[0]; };
  return g; }
