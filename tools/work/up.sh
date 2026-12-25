# starts the test server and the test browser if they are not there
curl -s -o /dev/null http://127.0.0.1:8101/index.html || (setsid nohup python3 /home/claude/work/srv.py /home/claude/b4-no-exit 8101 > /home/claude/work/srv.log 2>&1 &)
curl -s -o /dev/null http://127.0.0.1:9333/json/version || (setsid nohup /usr/bin/google-chrome --headless=new --no-sandbox --remote-debugging-port=9333 --user-data-dir=/tmp/chr9333 --use-angle=swiftshader --use-gl=angle --enable-unsafe-swiftshader --ignore-gpu-blocklist --autoplay-policy=no-user-gesture-required about:blank > /home/claude/work/chrome.log 2>&1 &)
for i in 1 2 3 4 5 6 7 8; do sleep 1; curl -s -o /dev/null http://127.0.0.1:9333/json/version && curl -s -o /dev/null http://127.0.0.1:8101/index.html && break; done; echo up
