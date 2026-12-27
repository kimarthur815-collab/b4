# spots.sh DIR [n] : the same places on every floor, as pictures
D=$1; N=${2:-9}; A=(); for lv in 0 1 2 3; do for((k=0;k<N;k++)); do A+=("l${lv}_$k:{\"lv\":$lv,\"k\":$k}"); done; done; python3 pic.py $D live/spot.js "${A[@]}" > $D.txt 2>&1; echo DONE >> $D.txt
