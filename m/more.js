// things that are built here instead of being loaded: lockers, the boxes with emergency torches, papers. metres, y up, the front looks along +z
const S=1024; // the sheet of prints: number plates above, everything else below
export const PRINT={ebox:[0,512,96,64],lock:[96,512,96,64]};
const ruv=([x,y,w,h])=>[(x+.6)/S,(y+.6)/S,(x+w-.6)/S,(y+h-.6)/S];
// corner: place, picture, normal, how open it is, colour, own light, shine, gloss, kind, picture layer
const make=(name,build,o={})=>{ const v=[],i=[];
  const quad=(a,b,c,d,n,col,q={})=>{ const k=v.length,t=q.uv||[0,0,0,0], U=[[t[0],t[3]],[t[2],t[3]],[t[2],t[1]],[t[0],t[1]]]; [a,b,c,d].forEach((p,j)=>{ const ao=q.ao?(typeof q.ao==='function'?q.ao(p):q.ao):1; v.push([...p,...U[j],...n,ao,...col,q.em||0,q.sp??.05,q.gl??.4,q.k??5,q.ly??255]); }); i.push(k,k+1,k+2,k,k+2,k+3); };
  // a box, cut into pieces from bottom to top so that light and shade can change along it
  const box=(c,s,col,q={})=>{ const [x,y,z]=c,[w,h,d]=s,n=q.n||1,X=[x-w/2,x+w/2],Y=[y-h/2,y+h/2],Z=[z-d/2,z+d/2],skip=q.skip||''; for(let k=0;k<n;k++){ const a=Y[0]+h*k/n,b=Y[0]+h*(k+1)/n; if(!skip.includes('f')) quad([X[0],a,Z[1]],[X[1],a,Z[1]],[X[1],b,Z[1]],[X[0],b,Z[1]],[0,0,1],col,q); if(!skip.includes('b')) quad([X[1],a,Z[0]],[X[0],a,Z[0]],[X[0],b,Z[0]],[X[1],b,Z[0]],[0,0,-1],col,q); quad([X[1],a,Z[1]],[X[1],a,Z[0]],[X[1],b,Z[0]],[X[1],b,Z[1]],[1,0,0],col,q); quad([X[0],a,Z[0]],[X[0],a,Z[1]],[X[0],b,Z[1]],[X[0],b,Z[0]],[-1,0,0],col,q); }
    quad([X[0],Y[1],Z[1]],[X[1],Y[1],Z[1]],[X[1],Y[1],Z[0]],[X[0],Y[1],Z[0]],[0,1,0],col,q); quad([X[0],Y[0],Z[0]],[X[1],Y[0],Z[0]],[X[1],Y[0],Z[1]],[X[0],Y[0],Z[1]],[0,-1,0],col,q); };
  // a standing round thing: radius at several heights
  const turned=(x,z,R,col,q={})=>{ const N=q.sides||12; for(let k=0;k<R.length-1;k++){ const [r0,y0]=R[k],[r1,y1]=R[k+1]; for(let j=0;j<N;j++){ const a=j/N*6.28319,b=(j+1)/N*6.28319,P=(r,y,t)=>[x+Math.sin(t)*r,y,z+Math.cos(t)*r],s=(r0-r1)/Math.max(1e-6,Math.hypot(r0-r1,y1-y0)),c=Math.sqrt(1-s*s),kk=v.length; for(const [r,y,t] of [[r0,y0,a],[r0,y0,b],[r1,y1,b],[r1,y1,a]]) v.push([...P(r,y,t),0,0,Math.sin(t)*c,s,Math.cos(t)*c,1,...col,q.em||0,q.sp??.05,q.gl??.5,q.k??0,255]); i.push(kk,kk+1,kk+2,kk,kk+2,kk+3); } } };
  build({quad,box,turned}); const lo=[0,1,2].map(a=>Math.min(...v.map(p=>p[a]))),hi=[0,1,2].map(a=>Math.max(...v.map(p=>p[a]))); return {name,v,i,lo,sp:hi.map((h,a)=>Math.max(h-lo[a],1e-4)),foot:o.foot}; };
export function more(){ const L=[], A=(...a)=>L.push(make(...a));
  // a steel locker for brooms, tall enough for one person
  A('locker',({box,quad})=>{ const G=[.150,.178,.165], D=[.128,.152,.142], dark=[.004,.004,.004], ao=p=>.62+.38*Math.min(1,p[1]/.5); box([0,.955,0],[.66,1.83,.50],G,{n:6,ao,skip:'f'}); for(const x of [-.05,.05].map(v=>v*5.6)) box([x,.02,0],[.05,.04,.44],[.02,.02,.02],{k:0});
    const z=.25; quad([-.33,.04,z],[.33,.04,z],[.33,1.87,z],[-.33,1.87,z],[0,0,1],G,{ao:.7}); box([0,.955,z+.008],[.60,1.74,.016],D,{n:6,ao}); box([.235,.955,z+.028],[.020,.16,.024],[.40,.40,.38],{k:3,sp:.45,gl:.55}); box([.235,1.06,z+.022],[.030,.030,.012],[.30,.30,.28],{k:3,sp:.4,gl:.5});
    for(const y of [1.47,1.51,1.55,1.59,1.63,.30,.34,.38]){ quad([-.17,y-.009,z+.0168],[.17,y-.009,z+.0168],[.17,y+.007,z+.0168],[-.17,y+.007,z+.0168],[0,0,1],dark,{k:0,sp:0,gl:0}); quad([-.17,y+.007,z+.0168],[.17,y+.007,z+.0168],[.17,y+.017,z+.026],[-.17,y+.017,z+.026],[0,.6,.8],D.map(c=>c*1.15),{ao:.9}); }
    quad([-.085,1.262,z+.0172],[.085,1.262,z+.0172],[.085,1.375,z+.0172],[-.085,1.375,z+.0172],[0,0,1],[.62,.62,.60],{uv:ruv(PRINT.lock),k:8,sp:.03,gl:.3}); },{foot:'util'});
  // the holder for an emergency torch, as every building has them. empty and full
  const holder=full=>({box,quad,turned})=>{ box([0,0,.008],[.13,.34,.016],[.56,.56,.53],{k:0,sp:.05,gl:.45}); quad([-.060,.075,.0165],[.060,.075,.0165],[.060,.155,.0165],[-.060,.155,.0165],[0,0,1],[.85,.85,.85],{uv:ruv(PRINT.ebox),k:8,sp:.04,gl:.4}); box([0,-.145,.040],[.085,.018,.064],[.50,.50,.48],{k:0}); box([0,-.02,.030],[.075,.020,.028],[.50,.50,.48],{k:0}); quad([.040,.040,.0168],[.048,.040,.0168],[.048,.048,.0168],[.040,.048,.0168],[0,0,1],[.012,.085,.030],{k:0,em:255});
    if(full){ turned(0,.047,[[.0,-.136],[.031,-.136],[.031,-.100],[.0215,-.078],[.0215,.045],[.018,.056],[0,.056]],[.42,.022,.014],{sp:.05,gl:.62}); turned(0,.047,[[.0325,-.122],[.0325,-.112]],[.03,.03,.03],{}); turned(0,.047,[[.0222,-.045],[.0222,.018]],[.02,.02,.02],{gl:.3}); } };
  A('ebox',holder(true)); A('ebox0',holder(false)); return L; }
