# letters that the game says but the small font does not hold. the drawn scene has typefaces of its own: tools/novel/pack.py
import re,glob,json
R='/home/claude/b4-no-exit/'; css=open(R+'m/ui.css',encoding='utf8').read()
m=re.search(r"g500a\.woff2[^}]*unicode-range:([^;}]*)",css); have=set()
for r in m.group(1).split(','):
    a=r.strip()[2:].split('-'); have|=set(range(int(a[0],16),int(a[-1],16)+1))
txt=''.join(open(f,encoding='utf8').read() for f in glob.glob(R+'m/*.js')+[R+'index.html'] if not f.endswith(('novel.js','deal.js','duel.js','hud.js'))); used=set(re.findall('[가-힣ㄱ-ㅣ]',txt)); print('missing:',''.join(sorted(c for c in used if ord(c) not in have)) or '-')
