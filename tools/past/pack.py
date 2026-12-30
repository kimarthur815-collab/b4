# pack.py /path/to/b4 : the finished stories into the game: m/d/past/*.mp3, cues.json, and the letters that are needed for the words
import sys,json,os,re,subprocess; sys.path.insert(0,'/home/claude/cut'); R=sys.argv[1]; D=R+'/m/d/past/'; os.makedirs(D,exist_ok=True); C={}; tot=0
for w in ('crawler','cover','boxer','guard','long'): # not the wet woman's (woman/)
    f=f'/home/claude/cut/out/{w}'
    if not os.path.exists(f+'.wav'): print('missing',w); continue
    C[w]=json.load(open(f+'.json')); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f+'.wav','-ar','44100','-b:a','96k','-map_metadata','-1',D+w+'.mp3'],check=True); n=os.path.getsize(D+w+'.mp3'); tot+=n; print(w,C[w]['len'],'s',n//1024,'KB')
json.dump(C,open(D+'cues.json','w'),ensure_ascii=False,separators=(',',':')); K=''.join(sorted(set(re.sub(r'\s','',''.join(q[2] for c in C.values() for q in c['say']))))); F='/home/claude/film/src/fontsource-song-myung-5.3.2/package/files/song-myung-korean-400-normal.woff2'
subprocess.check_call(['pyftsubset',F,'--text='+K,'--flavor=woff2',f'--output-file={R}/m/ui/pastk.woff2','--layout-features=*']); print(len(K),'letters',os.path.getsize(R+'/m/ui/pastk.woff2')//1024,'KB, all',tot//1024,'KB')
