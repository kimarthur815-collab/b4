// her story, out of the game since 2026-12-30. to have it back: the pictures and ../out/woman.mp3 into m/d/past, woman.json as "woman" into cues.json, 'woman' into WHO,
// this line into PLACES and the function into PLAY in m/past.js, and who==='woman' beside who==='cover' in G.bout in m/play.js
/* PLACES */ // woman:['pair','soak','tel1','tel2','wait','s1','s2','s3','late','past1','past1n','past2','past2n','past3','past3n','let0','let1','let2','shut','far'],
/* PLAY */
    // under his umbrella. the telephone before the arena, from where he said that he would come. the shops close, the others walk past her until she is not to be seen any more, and her letter is full of rain. then the street alone, and a long way off, under the last lamp, somebody
    woman(){ const [dry,wet]=A, w0=L[2]-.5, off=[.22,1.32,2.52,3.62].map(v=>L[2]+v), go=L[3]-.5, read=L[4]-.95, late=L[5]-.85, g={u:-.07,v:.52}, near=ss(L[0]+3.1,L[0]+3.9,t)*(1-ss(L[1]-1,L[1]-.2,t))+ss(L[1]+4.2,L[1]+4.7,t)*(1-ss(w0,w0+.5,t))+ss(read,read+.8,t)*(1-ss(late,late+.9,t));
      reel([['pair',-1,.6,-1,g],['soak',L[0]+3.1,.8],['tel1',L[1]-1,.9,L[1]-1,{u:-.3,v:.6}],['tel2',L[1]+4.2,.5],['wait',w0,.55,w0,g],['s1',off[0],.07,w0,g],['s2',off[1],.07,w0,g],['s3',off[2],.07,w0,g],['late',off[3],.07,w0,g]]);
      if(t>go&&t<read+1){ const pale=.96*ss(L[3]+.2,read-.5,t), o={z:1.096,...g}; ['past1','past2','past3'].forEach((n,i)=>{ const q=ss(0,.45,t-go-i*1.55); pic(n,q,o); pic(n+'n',q*pale,o); }); }
      if(t>read){ const n={u:0,v:.95}, h={z:1+.026*Math.max(0,t-late),u:.12,v:.45}; reel([['let0',read,.9,read,n],['let1',L[4]+1.2,2.2,read,n],['let2',L[4]+3.5,2.4,read,n],['shut',late,1.1,late,h],['far',L[5]+3.4,2.4,late,h]]); }
      foot((.55-.25*ss(read,read+.8,t))*on(0,-.7,.8)*(1-on(5,3.2,.8))); add(); rain(.85*(1-.95*ss(dry,dry+1.6,t)*(1-ss(wet,wet+2,t)))*(1-.45*near)*(1-.5*ss(E-3,E,t)),'206,220,244',1-near); },
