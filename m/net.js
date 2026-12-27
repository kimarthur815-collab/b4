// a phone loses its network for a moment now and then, under the ground more than anywhere else. what has not arrived is asked for again, a few times, before anybody hears of it.
// otherwise one lost file would mean a maze without sound, or with nobody in it, until the page is opened anew
const get=window.fetch.bind(window), GAP=[.5,1.5,4,9,16], nap=s=>new Promise(r=>setTimeout(r,s*1000));
// so many seconds. without any network at all: until there is one again
const pause=s=>navigator.onLine===false?Promise.race([nap(45),new Promise(r=>addEventListener('online',()=>setTimeout(r,500),{once:true}))]):nap(s);
// f is tried until it works. what is not there at all (e.gone) is not asked for twice
export const again=async f=>{ for(let n=0;;n++) try{ return await f(); }catch(e){ if(e?.gone||n>=GAP.length) throw e; await pause(GAP[n]); } };
// once: as the browser does it, piece by piece. whoever reads like that has to begin again himself
export const once=async u=>{ const r=await get(u); if(!r.ok){ const e=new Error(String(u).split('/').pop()+' '+r.status); e.gone=r.status<500&&r.status!==408&&r.status!==429; throw e; } return r; };
// everybody else gets it whole, so that a line that breaks in the middle counts as well
window.fetch=(u,o)=>o?get(u,o):again(async()=>{ const r=await get(u); if(r.status>=500||r.status===408||r.status===429) throw new Error(String(u).split('/').pop()+' '+r.status); return new Response(await r.arrayBuffer(),{status:r.status,headers:r.headers}); });
