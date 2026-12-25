# reopen.sh W H dpr touch mode [url]
rm -f /tmp/run.alive; sleep 1.2; for p in $(pgrep -f "run.py open"); do kill $p; done; sleep .3; rm -f open.log; (setsid nohup python3 run.py open "$@" > open.log 2>&1 &); for i in $(seq 90); do sleep 1; grep -q ready open.log 2>/dev/null && break; done; cat open.log
