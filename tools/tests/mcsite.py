# the phone path again, with the monsters: stand-in pictures this computer can read, everything else as online
import etcpak,cv2,numpy as np,json,base64,shutil,os,sys,time
D='/tmp/bsite4/m/'; S='site/'; B='/home/claude/work/mon/bk/'; t=time.time()
def bc7(i):
    h,w=i.shape[:2]; H,W=(h+3)//4*4,(w+3)//4*4; q=np.zeros((H,W,4),'u1'); q[:h,:w]=i; q[h:]=q[h-1:h]; q[:,w:]=q[:,w-1:w]; return etcpak.compress_bc7(np.ascontiguousarray(q).tobytes(),W,H,None)
def rgba(i): i=i if i.ndim==3 else cv2.cvtColor(i,cv2.COLOR_GRAY2BGR); a=i[...,3] if i.shape[2]==4 else np.full(i.shape[:2],255,'u1'); return np.dstack([i[...,2],i[...,1],i[...,0],a])
for f in os.listdir(S):
    if f.endswith('.js'): shutil.copy(S+f,D+f)
s=open(S+'index.html').read(); open('/tmp/bsite4/index.html','w').write(s.replace('src="./app.js"','src="./m/app.js"').replace('src="app.js"','src="./m/app.js"'))
for f in ('cloth.json','voices.json'): shutil.copy(S+'d/'+f,D+'d/'+f)
J=json.load(open(S+'d/mon.json')); J['tex']['b']=4; json.dump(J,open(D+'d/mon.json','w'))
if len(sys.argv)>1 or not os.path.exists(D+'x/m1.json'):
    O={}
    for i,m in enumerate(['long','crawler','guard','woman']):
        for p in (0,1):
            for k,c in (('mon','c'),('mon2','n')):
                q=rgba(cv2.imread(f'{B}{m}_{p}_{c}.png',-1)); L=[]
                while True:
                    L.append(bc7(q))
                    if q.shape[0]==1 and q.shape[1]==1: break
                    q=cv2.resize(q,(max(1,q.shape[1]//2),max(1,q.shape[0]//2)),interpolation=cv2.INTER_AREA)
                O[f'{k}/{2*i+p}']=base64.b64encode(b''.join(L)).decode()
    json.dump(O,open(D+'x/m1.json','w'))
print(round(time.time()-t),'s',round(os.path.getsize(D+'x/m1.json')/1e6,1),'MB', 'm/app.js' in open('/tmp/bsite4/index.html').read())
