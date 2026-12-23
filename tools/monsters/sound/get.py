import json,subprocess,os,sys
J=json.load(open('cc0.json')); ids=sys.argv[1].split(',')
for i in ids:
    if i not in J: print('not CC0',i); continue
    f=f'raw/{i}.wav'
    if not os.path.exists(f): r=subprocess.run(['curl','-sL','-m','60','-o',f,'-w','%{http_code}',f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{J[i]['set']}/{i}.wav"],capture_output=True,text=True).stdout
    d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip(); print(i,d,J[i]['title'][:50],'|',(J[i]['desc'] or '')[:110].replace('\n',' '),'|',J[i]['lab'] if isinstance(J[i]['lab'],str) else ','.join(J[i]['lab'])[:80])
