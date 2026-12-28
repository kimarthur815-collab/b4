# get.py id… : the better one of the two samples freesound lets everybody listen to, and what is written on its page about who made it and what one may do with it
import sys,re,subprocess,json,os,html
J=json.load(open('meta.json')) if os.path.exists('meta.json') else {}
for i in sys.argv[1:]:
    if i in J and os.path.exists(f'{i}.mp3'): continue
    s=subprocess.run(['curl','-s','-L','-m','40','-A','Mozilla/5.0',f'https://freesound.org/s/{i}/'],capture_output=True).stdout.decode('utf8','ignore'); m=re.search(r'data-mp3="([^"]+)"',s); t=re.search(r'<title>(.*?)</title>',s,re.S); lic=re.search(r'creativecommons\.org/(licenses/[a-z\-]+/[\d.]+|publicdomain/zero/1\.0)',s); u=re.search(r'data-username="([^"]+)"',s)
    if not m: print(i,'?',len(s)); continue
    subprocess.run(['curl','-s','-m','60','-A','Mozilla/5.0','-o',f'{i}.mp3',m[1].replace('-lq','-hq')]); J[i]=dict(title=html.unescape(t[1]).replace('Freesound - ','').strip() if t else '',user=u[1] if u else '',lic=lic[1] if lic else '?'); print(i,J[i],os.path.getsize(f'{i}.mp3')//1024,'KB',flush=True); json.dump(J,open('meta.json','w'),ensure_ascii=False,indent=0)
