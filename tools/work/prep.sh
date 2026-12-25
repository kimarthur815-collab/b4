# opens the fight and lets him stand still
bash reopen.sh ${1:-1280} ${2:-720} ${3:-1} ${4:-0} still; python3 run.py js bx.js; bash bs.sh "{n:300,draw:0,do:[[210,'XB.meek=1;XB.foe.k={...XB.foe.k,near:1.0}']]}"
