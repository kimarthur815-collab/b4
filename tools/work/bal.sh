#!/bin/bash
# bal.sh : robots fight both of them at the three difficulties, results in out/bal.txt
cd /home/claude/work; bash reopen.sh 640 360 1 0 still > /dev/null; : > out/bal.txt
for h in 1 0 2; do echo "window.__bot={who:['guard','long'],hard:$h,n:6,kinds:['idle','mash','heavy','careful']}" > /tmp/o.js; python3 run.py js /tmp/o.js > /dev/null; echo "== hard $h" >> out/bal.txt; python3 run.py js bots.js | python3 -c "
import sys,json
t=sys.stdin.read()
try:
    for r in json.loads(t): print(r['who'],r['kind'],r['win'],'T',r['T'],'hp',r['hp'],'dodge',r['dodged'],'block',r['blocked'])
except Exception as e: print(t[:2000])
" >> out/bal.txt; done; echo done >> out/bal.txt
