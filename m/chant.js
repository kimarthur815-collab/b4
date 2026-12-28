// his voice. one line, said twice by the same hoarse man: once as one says it to a child, and once in a hurry. here it is bent until every syllable begins in the moment the game wants it
export const SR=24000, OUT=48000; const N=720, HOP=N/2, NEAR=190, QUICK=.165, WIN=Float32Array.from({length:N},(_,i)=>.5-.5*Math.cos(Math.PI*2*(i+.5)/N));
// what stands before the vowel, the vowel, and what comes after it. too much time: the vowel is held. too little: the vowel gives way first, the consonants only as far as they must
const fit=(p,L)=>{ const l=p[0]+p[1]+p[2]; if(L>=l) return [p[0],p[1]+L-l,p[2]]; const w=[.6,1,1.3], k=(l-L)/(p[0]*w[0]+p[1]*w[1]+p[2]*w[2]), q=p.map((v,i)=>v*Math.max(.14,1-k*w[i])), s=L/(q[0]+q[1]+q[2]); return q.map(v=>v*s); };
// X: both takes. J: where in them each syllable is. at, len: when it has to begin, and how long it may last. after that he is silent until the next one
export function bend(X,J,at,len,from=0){
  const P=[], t0=at[from]; for(let n=from;n<10;n++){ const K=len[n]<QUICK?J.fast:J.slow, [u,v]=K.v[n], s=K.s[n], e=K.e[n], L=len[n]+(n===9?.10:0), f=fit([u-s,v-u,e-v],L); let a=at[n]-t0, x=s; for(const [d,y] of [[f[0],u],[f[1],v],[f[2],e]]){ P.push({a,b:a+d,x,y,K}); a+=d; x=y; } }
  const O=new Float32Array(Math.ceil((P.at(-1).b+.05)*SR)); let i=0, q=-1, K=null, end=-1;
  for(let k=0;k*HOP<O.length+HOP;k++){ const t=k*HOP/SR; while(i<P.length&&P[i].b<=t) i++; const p=P[i]; if(!p||p.a>t){ q=-1; continue; }
    let s=Math.round((p.x+(t-p.a)*(p.y-p.x)/(p.b-p.a))*SR)-HOP; if(q>=0&&K===p.K) s=join(X,s,q); else if(end>=0) s=Math.max(0,s);
    const o=k*HOP-HOP; for(let j=o<0?-o:0;j<N&&o+j<O.length;j++) O[o+j]+=(X[s+j]||0)*WIN[j]; q=s+HOP; K=p.K; end=s; }
  return O; }
// the same, wound forward like a tape: up says how much faster it runs in every syllable, was how fast it ran before. it needs a moment to get up to speed, and all of it becomes higher with it
export function wind(X,J,at,len,from,up,was=1){
  const DT=1/500, T=at[9]+len[9]+.16-at[from], R=new Float32Array(Math.ceil(T/DT)+3); let r=was, n=from; for(let i=1;i<R.length;i++){ const t=at[from]+i*DT; while(n<9&&t>=at[n+1]) n++; r+=(up[n]-r)*(1-Math.exp(-DT/.040)); R[i]=R[i-1]+r*DT; }
  const go=t=>{ const q=Math.max(0,Math.min(R.length-2,t/DT)), i=Math.floor(q); return R[i]+(R[i+1]-R[i])*(q-i); }, a=at.map(v=>go(v-at[from])), l=len.map((v,i)=>i<from?v:go(at[i]+v-at[from])-a[i]), B=bend(X,J,a,l,from), O=new Float32Array(Math.ceil(T*OUT));
  for(let i=0;i<O.length;i++){ const p=go(i/OUT)*SR, k=Math.floor(p), f=p-k, y=B[k-1]||0, b=B[k]||0, c=B[k+1]||0, d=B[k+2]||0; O[i]=b+.5*f*(c-y+f*(2*y-5*b+4*c-d+f*(3*(b-c)+d-y))); } return O; }
// the place near s where the sound goes on most like it would have gone on by itself, at q
function join(X,s,q){ if(Math.abs(s-q)<=NEAR&&q>=0) { if(Math.abs(s-q)<24) return q; } let best=-1e9, at=s; const from=Math.max(0,s-NEAR), to=Math.min(X.length-N,s+NEAR), score=(i,d)=>{ let c=0, e=1e-6; for(let j=0;j<N;j+=d){ const a=X[i+j]; c+=a*X[q+j]; e+=a*a; } return c/Math.sqrt(e); }; if(q+N>=X.length) return s; for(let i=from;i<=to;i+=4){ const c=score(i,4); if(c>best){ best=c; at=i; } } best=-1e9; const m=at; for(let i=Math.max(from,m-3);i<=Math.min(to,m+3);i++){ const c=score(i,2); if(c>best){ best=c; at=i; } } return at; }
export function chant(snd){ const V={ready:false}; let X=null, J=null, busy=null;
  // a short click stands at the beginning of the file: not every browser begins to count at the same place
  V.load=()=>busy||(busy=(async()=>{ const j=await (await fetch(new URL('d/chant.json',import.meta.url))).json(), b=await snd.unfold(j.a); if(!b){ busy=null; return; } const d=b.getChannelData(0), r=b.sampleRate/SR, n=Math.floor(d.length/r), x=new Float32Array(n); for(let i=0;i<n;i++){ const p=i*r, k=Math.floor(p), f=p-k; x[i]=d[k]*(1-f)+(d[k+1]||0)*f; } let c=0, top=0; for(let i=0;i<SR*.16;i++) if(Math.abs(x[i])>top){ top=Math.abs(x[i]); c=i; } const off=c/SR-j.mark, move=v=>Array.isArray(v)?v.map(move):v+off; J={slow:{s:move(j.slow.s),e:move(j.slow.e),v:move(j.slow.v)},fast:{s:move(j.fast.s),e:move(j.fast.e),v:move(j.fast.v)}}; X=x; V.off=off; V.ready=true; /* what he says when at last somebody stands behind him */ if(j.b){ const w=await snd.unfold(j.b); if(w) V.word=[w.getChannelData(0),w.sampleRate]; } })().catch(e=>{ busy=null; console.warn('his voice',e); }));
  V.bend=(at,len,from,up,was)=>up?.some((v,i)=>i>=from&&v>1)?[wind(X,J,at,len,from,up,was),OUT]:[bend(X,J,at,len,from),SR]; V.raw=()=>[X,J]; return V; }
