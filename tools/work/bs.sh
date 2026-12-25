# bs.sh "{n:..,do:[[frame,'code']]}" picture
echo "window.__s=$1; 0" > /tmp/s.js; python3 run.py js /tmp/s.js > /dev/null; if [ -n "$2" ]; then python3 run.py js bs.js out/$2.png 2>&1 | tail -4; else python3 run.py js bs.js 2>&1 | tail -4; fi
