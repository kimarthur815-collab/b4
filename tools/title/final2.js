(async()=>{ const g=window.__game,{app}=g,gl=app.gl,H=4.05,c={x:9.0,z:3.9,yaw:-1.0,pitch:.02,fov:43}; g.load(3.3,3.3);
 const T={seed:5,fx:{grain:false,vig:false},paint:[.016,.018,.017],g:2.4,w0:.24,w1:.74,mask:'http://127.0.0.1:8202/shots/mask.png',at:{k:'w',o:1,i:1,j:0,s:1,u:1.90,y:2.0,w:1.55}, force:[[1,0,1,[0,H,9]]], led:{num:0,arrow:6}, lamps:[{i:1,j:0,dz:1.5,lit:2}], cam:{x:6,z:4}};
 await window.__build(T);
 // no numbers on the pillar beside the door
 for(let b=-1;b<=0;b++) for(let a=-1;a<=0;a++){ const C=app.cellAt(a,b); C.items=C.items.filter(t=>!(/^lab/.test(t.k)&&Math.abs(t.x)<.6&&Math.abs(t.z)<.7)); }
 // an arrow that points down
 { const j=await (await fetch('m/d/prints3.json')).json(), u=Uint8Array.from(atob(j.sheet),q=>q.charCodeAt(0)), m=await createImageBitmap(new Blob([u],{type:'image/webp'})), k=document.createElement('canvas'); k.width=64; k.height=40; const q=k.getContext('2d'); q.translate(0,40); q.scale(1,-1); q.drawImage(m,752+68,372+44,64,40,0,0,64,40); gl.activeTexture(gl.TEXTURE0+app.UNIT.tPl); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false); gl.texSubImage2D(gl.TEXTURE_2D,0,752+68,884+44,gl.RGBA,gl.UNSIGNED_BYTE,k); gl.generateMipmap(gl.TEXTURE_2D); }
 window.__shots={}; const v=document.getElementById('view'), png=()=>v.toDataURL('image/png'), out=[];
 window.__shot({...c,expo:2.1,flick:1},24); __shots.on=png();
 window.__shot({...c,expo:9,flick:0},24); __shots.off=png();
 window.__shot({...c,expo:9,flick:0,man:[1.5,1.3,1.2]},24); __shots.man=png();
 const cut=()=>{ const k=document.createElement('canvas'); k.width=120; k.height=80; k.getContext('2d').drawImage(v,1020,508,120,80,0,0,120,80); return k.toDataURL('image/png'); };
 for(const [n,num,ar] of [['l0',4,5],['l1',3,5],['l2',2,5],['l3',1,5],['l4',0,6]]){ window.__led({num,arrow:ar}); window.__shot({...c,expo:3.2,flick:0},12); __shots[n]=cut(); }
 out.push(gl.getError()); return out; })()
