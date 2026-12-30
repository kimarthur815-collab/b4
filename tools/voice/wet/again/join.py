# the fifteen lines put together from the chosen phrases, dressed as in the game, and checked again
import sys,os,json; sys.path.insert(0,'/home/claude/b4/tools/voice/wet/again'); from swap import *
PICK={5:['05_0_4','05_1_1'],9:['09_0_5','09_1_6'],14:['14_0_5','14_1_1'],15:['15_0_4','15_1_1'],18:['18_0_4','18_1_3'],19:['19_0_1','19_1_2'],21:['21_0_3','21_1_4'],22:['22_0_1','22_1_6'],24:['24_0_3','24_1_4'],29:['29_0_5','29_1_2'],31:['31_w_3'],35:['35_w_6'],36:['36_0_2','36_1_6'],38:['38_w_5'],40:['40_w_4']}
D='/home/claude/again/part/'; O='/home/claude/again/new15/'; os.makedirs(O,exist_ok=True); E_=lambda x:(lambda e:np.sqrt((e[e>e.max()*.1]**2).mean()))(np.sqrt((x[:len(x)//240*240].reshape(-1,240)**2).mean(1))); out={}
for k,N in PICK.items():
    gap=.36 if k in (22,36) else .45; o=[]
    for i,n in enumerate(N):
        x=trim(load(D+n+'.wav')); x=x*(.1/E_(x)); f=int(.012*R); x[:f]*=np.linspace(0,1,f); f=int(.06*R); x[-f:]*=np.linspace(1,0,f)**1.5; o+=([np.zeros(int(gap*R),'f4')] if i else [])+[x]
    y,l=dress(close(np.concatenate(o),.46)); b=enc(y); out[K[k]]=dict(b=b,lead=l,k=k); open(f'{O}{k:02d}.mp3','wb').write(base64.b64decode(b)); open(f'{O}{k:02d}_now.mp3','wb').write(base64.b64decode(V[K[k]])); print(k,K[k],round(len(y)/R,2),'lead',l)
json.dump(out,open('/home/claude/again/new15.json','w'),ensure_ascii=False); json.dump({str(k):v for k,v in PICK.items()},open('/home/claude/again/pick15.json','w'))
