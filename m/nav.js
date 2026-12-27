// where feet can go: a fine net over the maze, nine by nine places in every cell, and how far each of them is from a goal
export function nav(app){
  const {M}=app, H=M.H, K=9, G=H/K, R=13, W=(2*R+1)*K, RAD=.27, FAR=65535, N={G,FAR};
  // which places of a cell are blocked by walls, pillars, cars and boxes
  function net(a,b){ const C=app.peek(a,b); if(!C) return null; const v=app.maps||0; if(C.net&&C.nv===v) return C.net; const n=new Uint8Array(K*K),x0=a*H,z0=b*H,L=[]; let all=true; for(let q=-1;q<=1;q++) for(let p=-1;p<=1;p++){ const D=app.peek(a+p,b+q); if(!D){ all=false; continue; } for(const r of D.rects) if(r[2]>x0-RAD&&r[0]<x0+H+RAD&&r[3]>z0-RAD&&r[1]<z0+H+RAD) L.push(r); }
    for(let j=0;j<K;j++) for(let i=0;i<K;i++){ const x=x0+(i+.5)*G,z=z0+(j+.5)*G; for(const r of L) if(x>r[0]-RAD&&x<r[2]+RAD&&z>r[1]-RAD&&z<r[3]+RAD){ n[j*K+i]=1; break; } } if(all){ C.net=n; C.nv=v; } return n; }
  N.make=()=>({D:new Uint16Array(W*W).fill(FAR),B:new Uint8Array(W*W),i0:0,j0:0,ok:false});
  const node=(F,x,z)=>{ const i=Math.floor(x/G)-F.i0,j=Math.floor(z/G)-F.j0; return i<0||j<0||i>=W||j>=W?-1:j*W+i; }, X=(F,n)=>(F.i0+n%W+.5)*G, Z=(F,n)=>(F.j0+Math.floor(n/W)+.5)*G;
  // the nearest free place, if there is one on this side of the wall
  const open=(F,x,z,r=4)=>{ const n=node(F,x,z); if(n<0) return -1; if(!F.B[n]) return n; const i=n%W,j=(n-i)/W; let best=-1,bd=9e9,any=-1,ad=9e9; for(let b=-r;b<=r;b++) for(let a=-r;a<=r;a++){ const p=i+a,q=j+b,m=q*W+p; if(p<0||q<0||p>=W||q>=W||F.B[m]) continue; const d=a*a+b*b; if(d<ad){ ad=d; any=m; } if(d<bd&&(d<3||M.sees([x,1,z],[X(F,m),1,Z(F,m)],4))){ bd=d; best=m; } } return best<0?any:best; };
  // the same for one who wants to get to the goal: a nook between parked cars, too narrow for the net, still counts as part of the room it opens to
  const join=(F,x,z)=>{ const n=node(F,x,z); if(n<0) return -1; if(!F.B[n]&&F.D[n]!==FAR) return n; const o=open(F,x,z); if(o>=0&&F.D[o]!==FAR) return o; const i=n%W,j=(n-i)/W; let best=-1,bd=9e9; for(let b=-4;b<=4;b++) for(let a=-4;a<=4;a++){ const p=i+a,q=j+b,m=q*W+p; if(p<0||q<0||p>=W||q>=W||F.B[m]||F.D[m]===FAR) continue; const d=a*a+b*b; if(d<bd&&M.sees([x,1,z],[X(F,m),1,Z(F,m)],4)){ bd=d; best=m; } } return best; };
  const RING=Array.from({length:16},()=>[]);
  // the way to a goal from everywhere around it
  N.fill=(F,x,z,max=900)=>{ const ci=Math.floor(x/H),cj=Math.floor(z/H); F.i0=(ci-R)*K; F.j0=(cj-R)*K; const {D,B}=F; for(let b=0;b<=2*R;b++) for(let a=0;a<=2*R;a++){ const n=net(ci-R+a,cj-R+b); for(let q=0;q<K;q++){ const o=(b*K+q)*W+a*K; if(n) for(let p=0;p<K;p++) B[o+p]=n[q*K+p]; else B.fill(1,o,o+K); } } for(let k=0;k<W;k++) B[k]=B[(W-1)*W+k]=B[k*W]=B[k*W+W-1]=1;
    let s=open(F,x,z); if(s<0) s=open(F,x,z,10); /* squeezed in between two cars: they come as near as they can */ F.ok=s>=0; if(s<0){ D.fill(FAR); return F; } if(flood(F,s,max)<60){ /* shut in between cars: the same */ const L=[]; for(let k=0;k<W*W;k++) if(D[k]!==FAR){ L.push(k); B[k]=1; } s=open(F,x,z,10); if(s>=0) flood(F,s,max); for(const k of L) B[k]=0; } return F; };
  function flood(F,s,max){ const {D,B}=F; let all=0; D.fill(FAR); for(const r of RING) r.length=0; D[s]=0; RING[0].push(s); let left=1; for(let c=0;c<max&&left>0;c++){ const L=RING[c&15]; while(L.length){ const n=L.pop(); left--; if(D[n]!==c) continue; all++; const a=!B[n-1],b=!B[n+1],u=!B[n-W],d=!B[n+W]; const near=a&&b&&u&&d?0:4, go=(m,w)=>{ const v=c+w+near; if(D[m]>v){ D[m]=v; RING[v&15].push(m); left++; } }; if(a) go(n-1,5); if(b) go(n+1,5); if(u) go(n-W,5); if(d) go(n+W,5); if(a&&u&&!B[n-W-1]) go(n-W-1,7); if(b&&u&&!B[n-W+1]) go(n-W+1,7); if(a&&d&&!B[n+W-1]) go(n+W-1,7); if(b&&d&&!B[n+W+1]) go(n+W+1,7); } } return all; }
  // metres to the goal along the way; Infinity if there is none
  N.dist=(F,x,z)=>{ const n=join(F,x,z); return n<0?Infinity:F.D[n]/5*G; };
  N.free=(F,x,z)=>{ const n=node(F,x,z); return n>=0&&!F.B[n]; };
  // the same distance, but of this very place, not of the nearest one that can be reached
  N.here=(F,x,z)=>{ const n=node(F,x,z); return n<0||F.B[n]||F.D[n]===FAR?Infinity:F.D[n]/5*G; };
  N.near=(F,x,z)=>{ const n=open(F,x,z); return n<0?null:[X(F,n),Z(F,n)]; };
  N.clear=(F,x0,z0,x1,z1)=>{ const d=Math.hypot(x1-x0,z1-z0),n=Math.ceil(d/.14); for(let k=0;k<=n;k++){ const m=node(F,x0+(x1-x0)*k/n,z0+(z1-z0)*k/n); if(m<0||F.B[m]) return false; } return true; };
  // the same with room for shoulders; what is close to the start does not count
  N.wide=(F,x0,z0,x1,z1)=>{ const d=Math.hypot(x1-x0,z1-z0),n=Math.ceil(d/.18),B=F.B; for(let k=0;k<=n;k++){ const m=node(F,x0+(x1-x0)*k/n,z0+(z1-z0)*k/n); if(m<0||B[m]) return false; if(d*k/n>.4&&(B[m-1]||B[m+1]||B[m-W]||B[m+W])) return false; } return true; };
  // the places on the way from here to the goal, at most so many
  N.way=(F,x,z,steps=16)=>{ let n=join(F,x,z); const L=[]; if(n<0) return L; if(n!==node(F,x,z)) L.push([X(F,n),Z(F,n)]); for(let k=0;k<steps&&F.D[n]>0;k++){ let b=n,v=F.D[n]; for(const m of [n-1,n+1,n-W,n+W,n-W-1,n-W+1,n+W-1,n+W+1]) if(F.D[m]<v&&!(m===n-W-1&&(F.B[n-1]||F.B[n-W]))&&!(m===n-W+1&&(F.B[n+1]||F.B[n-W]))&&!(m===n+W-1&&(F.B[n-1]||F.B[n+W]))&&!(m===n+W+1&&(F.B[n+1]||F.B[n+W]))){ v=F.D[m]; b=m; } if(b===n) break; n=b; L.push([X(F,n),Z(F,n)]); } return L; };
  // the furthest of them that can be walked to in a straight line
  N.next=(F,x,z,steps=16)=>{ const L=N.way(F,x,z,steps); if(!L.length) return null; let p=L[0]; for(let k=L.length-1;k>0;k--) if(k>2?N.wide(F,x,z,L[k][0],L[k][1]):N.clear(F,x,z,L[k][0],L[k][1])){ p=L[k]; break; } return p; };
  // some place between so many and so many metres from the goal that fits a wish: wish gives a number, the smaller the better, or null
  N.pick=(F,lo,hi,wish,tries=260)=>{ let best=null,bs=1e9; const r=Math.min(W>>1,Math.ceil(hi/G)); for(let k=0;k<tries;k++){ const i=(W>>1)+Math.round((Math.random()*2-1)*r),j=(W>>1)+Math.round((Math.random()*2-1)*r); if(i<1||j<1||i>=W-1||j>=W-1) continue; const n=j*W+i; if(F.B[n]||F.D[n]===FAR) continue; const d=F.D[n]/5*G; if(d<lo||d>hi) continue; const x=X(F,n),z=Z(F,n),s=wish(x,z,d); if(s===null||s===undefined) continue; if(s<bs){ bs=s; best=[x,z,d]; } } return best; };
  return N; }
