# rgs.sh "{...}" name
echo "window.__o=$1; 0" > /tmp/o.js; python3 run.py js /tmp/o.js >/dev/null; python3 run.py js rg.js out/$2.png 2>&1 | tail -3
