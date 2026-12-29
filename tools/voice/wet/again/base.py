# what the other files here share. work is done in WORK, nothing is written into the game before swap.py
import json,os,re,base64,subprocess,sys,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../../..'); WORK=os.environ.get('WORK','/home/claude/again'); GAME=os.environ.get('GAME',ROOT+'/m/d/novel/voice.json')
sys.path.insert(0,HERE); from feat import *
J=json.load(open(HERE+'/lines.json')); LINES={int(k):v for k,v in J['lines'].items()}; p=lambda s:re.sub('[^가-힣]','',s); os.makedirs(WORK+'/say',exist_ok=True)
V=json.load(open(GAME)); LEAD=V.pop('~'); K=list(V)+[t for t in J['more'] if t not in V] # her lines in the order of the game, then those that are not in it yet
def game(k):
    f=f'{WORK}/game_{k:02d}.mp3'; open(f,'wb').write(base64.b64decode(V[K[k]])); return load(f)
def save(f,x): subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(R),'-ac','1','-i','-','-c:a','pcm_s16le',f],input=np.asarray(x,'f4').tobytes(),check=True)
def gaps(x,least=.12): # the silences inside, in seconds
    x=np.asarray(x); h=120; e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1)); e=np.convolve(e,np.ones(5)/5,'same'); q=e<.045*np.percentile(e,99); L=[]; a=None
    for i,v in enumerate(list(q)+[False]):
        if v and a is None: a=i
        if not v and a is not None:
            if a>0 and i<len(q) and (i-a)*h/R>=least: L.append((a*h/R,i*h/R))
            a=None
    return L
def close(x,most=.42): # no silence inside longer than this: she hesitates, but does not stop
    o=[]; at=0; f=int(.008*R)
    for a,b in gaps(x,most+.06):
        a,b=int(a*R),int(b*R); h=int(most*R/2); u,v=x[at:a+h].copy(),b-h; u[-f:]*=np.linspace(1,0,f); u[-f:]+=x[v-f:v]*np.linspace(0,1,f); o.append(u); at=v
    return np.concatenate(o+[x[at:]])
def ways(k): # all the ways a line is written down for her, with a number that never changes: 'also' came later, for the lines that had no good take yet
    q=LINES[k]; return list(enumerate(q['say']+q['with']))+[(5+i,t) for i,t in enumerate(q.get('also',[]))]+[(8+i,t) for i,t in enumerate(q.get('drawn',[]))] # drawn: one sound written longer, so that a short word is not hurried
