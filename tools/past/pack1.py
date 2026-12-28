# pack1.py /path/to/b4 who… : only these stories into the game, the others stay as they are there
import sys,json,os,re,subprocess,shutil; R=sys.argv[1]; D=R+'/m/d/past/'; C=json.load(open(D+'cues.json'))
for w in sys.argv[2:]:
    f=f'/home/claude/cut/out/{w}'; C[w]=json.load(open(f+'.json')); (subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f+'.wav','-ar','44100','-b:a','96k','-map_metadata','-1',D+w+'.mp3'],check=True) if os.path.exists(f+'.wav') else shutil.copy(f+'.mp3',D+w+'.mp3')); print(w,C[w]['len'],'s',os.path.getsize(D+w+'.mp3')//1024,'KB')
json.dump(C,open(D+'cues.json','w'),ensure_ascii=False,separators=(',',':')); K=''.join(sorted(set(re.sub(r'\s','',''.join(q[2] for c in C.values() for q in c['say']))))); F='/home/claude/film/src/fontsource-song-myung-5.3.2/package/files/song-myung-korean-400-normal.woff2'
subprocess.check_call(['pyftsubset',F,'--text='+K,'--flavor=woff2',f'--output-file={R}/m/ui/pastk.woff2','--layout-features=*']); print(len(K),'letters',os.path.getsize(R+'/m/ui/pastk.woff2')//1024,'KB')
