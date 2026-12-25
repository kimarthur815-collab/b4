cd /home/claude/work; echo "window.__P=$2; null" > /tmp/P.js; python3 run.py js /tmp/P.js; rm -f shots/$1_*.jpg; python3 run.py js jam.js && python3 pics.py $1 >/dev/null; python3 sheet2.py "$1" "$2"
