import sys,re,json,numpy as np,soundfile as sf; sys.path.insert(0,'/home/claude/tts/st'); import hear as H
REF={'crawler':(101,'이 건물, 내가 지은 거예요. 한 층, 한 층. 다 지으면 우리 막내 손 잡고, 맨 먼저 들어오기로 했는데.'),'cover':(111,'빚쟁이들 피해서 차 덮개 밑에 숨었지. 라디오 하나 끼고. 불빛이 오는 게 보였어.'),'boxer':(121,'글러브 하나로 버텼어. 링이 제일 밝아서, 거기가 좋았거든. 제일 큰 경기였는데…'),'guard':(131,'노란 비옷을 사 줬더니, 해 나는 날에도 입고 다녔어. 오늘만 이기면 바다 보러 가자고.'),'long':(141,'키 커서 좋은 건 딱 하나였어. 우산을 높이 들 수 있는 거. 그날도 금방 간다고 했어.')}
p=lambda s:re.sub('[^가-힣]','',s)
for w,(s,t) in REF.items():
    x,r=sf.read(f'des/{w}_{s}.wav',dtype='f4'); h=int(.02*r); e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); q=e<.045*e.max(); L=[]; a=None
    for i,v in enumerate(list(q)+[False]):
        if v and a is None: a=i
        if not v and a is not None:
            if (i-a)*h/r>.22: L.append((a,i))
            a=None
    best=None
    for a,b in L:
        if a*h/r<4: continue
        y=p(H.hear(np.concatenate([x[:a*h+int(.08*r)],np.zeros(int(.3*r),'f4')]),r)); d=abs(len(y)-len(p(t)))+(0 if y[-2:]==p(t)[-2:] else 3)
        if best is None or d<best[0]: best=(d,a,y)
    a=best[1]; o=[]; pos=0
    for u,v in L: # no pause longer than half a second
        if u>=a: break
        n=(v-u)*h; k=min(n,int(.42*r)); o.append(x[pos:u*h+k//2]); pos=v*h-(k-k//2)
    o.append(x[pos:a*h+int(.10*r)]); y=np.concatenate(o); y=y/np.abs(y).max()*.8; sf.write(f'ref_{w}.wav',y,r); print(w,best[0],best[2],'|',round(a*h/r,2),'->',round(len(y)/r,2),'s')
json.dump({w:t for w,(s,t) in REF.items()},open('refs.json','w'),ensure_ascii=False)
