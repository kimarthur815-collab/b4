cd /home/claude/work; bash reopen.sh 800 450 1 0 still
i=0; for w in "long:1.5::r" "woman:2.6:chase:l" "crawler:3.0:rush:r" "cover:2.0::l"; do IFS=: read who d mode k <<< "$w"; echo "window.__m={who:'$who',d:$d$( [ -n "$mode" ] && echo ",mode:'$mode'" )}" > /tmp/o.js; python3 run.py js /tmp/o.js; python3 mz.py out/f$i.jpg 480 7 "12:F.press('$k');;14:;;30:;;24:;;60:;;1:if(b.out){ b.out.t=b.out.sec; };;40:;;24:;;24:;;60:;;1:;;1:;;1:;;1:" 2>&1 | grep -v "^\[.*True" ; i=$((i+1)); done; tail -3 open.log
python3 -c "
import cv2,numpy as np
cv2.imwrite('out/four.jpg',np.vstack([cv2.imread(f'out/f{i}.jpg')[:270*2] for i in range(4)]),[1,84])"
