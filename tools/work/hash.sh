# gives every module a new address, so that nobody plays with half of the old game
cd /home/claude/b4-no-exit; H=$(cat m/*.js m/ui.css m/novel.css m/d/novel/* m/d/palm.json m/d/how.json index.html | md5sum | cut -c1-8); O=$(grep -o "app.js?v=[0-9a-f]*" index.html | head -1 | cut -d= -f2); sed -i "s/v=$O/v=$H/g" index.html; echo "$O -> $H"; grep -o "v=[0-9a-f]\{8\}" index.html | sort | uniq -c
