#!/bin/bash
# bal1.sh hard n "kinds" : the same for one difficulty
cd /home/claude/work; bash reopen.sh 640 360 1 0 still > /dev/null; echo "window.__bot={who:['guard','long'],hard:$1,n:$2,kinds:[$3]}" > /tmp/o.js; python3 run.py js /tmp/o.js > /dev/null; python3 run.py js bots.js | python3 -c "
import sys,json
t=sys.stdin.read()
try:
    for r in json.loads(t): print(r['who'],r['kind'],r['win'],'T',r['T'],'hp',r['hp'],'dodge',r['dodged'],'block',r['blocked'])
except Exception as e: print(t[:2000])
"
