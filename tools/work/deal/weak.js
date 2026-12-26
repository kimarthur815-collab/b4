setInterval(()=>{ const D=U.debug(), g=D.g; if(!g||!U.on||g.turn<1) return; for(const f of g.sides[window.__lose?'a':'b'].team) if(f.hp>0) f.hp=Math.min(f.hp,12); },50);
