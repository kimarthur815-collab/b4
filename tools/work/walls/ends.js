()=>{ const M=window.__game.app.M,H=M.H, out={L:0,end:0,T:0,X:0,straight:0,list:[]}; // what kinds of wall ends there are at places without a pillar
 for(let i=-14;i<=14;i++) for(let j=-14;j<=14;j++){ if((i&1)===0&&(j&1)===0) continue; const at=(e,far)=>far?!(e[2]>8&&e[1]>=H)&&(e[2]===0||e[1]<H||e[2]<2.9):!(e[2]>8&&e[0]<=0)&&(e[2]===0||e[0]>0||e[2]<2.9);
  // the four pieces that touch the point: east, west (line z), south, north (line x). does solid wall reach the point on the floor?
  const E=M.side(1,i,j),W=M.side(1,i-1,j),S=M.side(0,i,j),N=M.side(0,i,j-1); const hit=(e,end)=>e[2]===0?1:end?(e[1]<H-.001?1:0):(e[0]>.001?1:0); const e=hit(E,0),w=hit(W,1),s=hit(S,0),n=hit(N,1),k=e+w+s+n; if(!k) continue; const kind=k===1?'end':k===2?((e&&w)||(s&&n)?'straight':'L'):k===3?'T':'X'; out[kind]++; if(kind==='end'||kind==='L') out.list.push([kind,i,j,e,w,s,n,M.zone(i,j)]); }
 out.list=out.list.sort((a,b)=>Math.hypot(a[1],a[2])-Math.hypot(b[1],b[2])).slice(0,24); return out; }
