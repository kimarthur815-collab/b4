# rebuilds the small fonts from what the game says now, and writes their ranges into the style sheet
cd /home/claude/work && python3 subset.py | tail -3 && cp ui/g500a.woff2 ui/g700a.woff2 /home/claude/b4-no-exit/m/ui/ && python3 - <<'P'
import json,re
r=json.load(open('/home/claude/work/ui/ranges.json'))['a']; p='/home/claude/b4-no-exit/m/ui.css'; s=open(p,encoding='utf8').read()
s,n=re.subn(r"(g(?:500|700)a\.woff2\"?'?\) format\(\"woff2\"\);unicode-range:)[^;}]*",lambda m:m.group(1)+r,s); print('ranges written',n); open(p,'w',encoding='utf8').write(s)
P
python3 /home/claude/work/letters.py
