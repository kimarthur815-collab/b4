# find.py "words" [max seconds] [n] : what freesound has under CC0 for these words, the best rated first
import re,sys,html,subprocess,urllib.parse as U,json
def find(q,mx=30,n=14):
    u='https://freesound.org/search/?q='+U.quote_plus(q)+'&f='+U.quote_plus(f'license:"Creative Commons 0" duration:[0.4 TO {mx}]')+'&s='+U.quote_plus('Downloads (most first)'); s=subprocess.run(['curl','-s','-m','40','-A','Mozilla/5.0',u],capture_output=True).stdout.decode('utf8','ignore'); L=[]
    for b in s.split('class="bw-player"')[1:]:
        g=lambda k:(re.search(r'data-'+k+r'="([^"]*)"',b) or [0,''])[1]; d=re.search(r'data-duration="([\d.]+)"',b); m=re.search(r'data-num-downloads="?(\d+)|(\d[\d,]*)\s*downloads',b); L.append((g('sound-id'),round(float(d[1]),1) if d else 0,g('username'),html.unescape(g('title')),g('mp3').replace('-lq','-hq')))
    return L[:n]
if __name__=='__main__':
    q=sys.argv[1]; L=find(q,sys.argv[2] if len(sys.argv)>2 else 30,int(sys.argv[3]) if len(sys.argv)>3 else 14); print('##',q); [print(f'{a:>7} {d:>6} {u:<18} {t[:70]}') for a,d,u,t,m in L]
