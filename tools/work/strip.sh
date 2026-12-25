# strip.sh name first_step step count "{do...}" : several pictures, one after the other
rm -f out/z_*.png; N=$1; shift; bash bs.sh "$4" z_00; for i in $(seq 1 $(($3-1))); do bash bs.sh "{n:$2}" z_$(printf %02d $i) ; done; python3 join.py ${W:-480} ${C:-4} $(ls out | grep '^z_' | sed 's/.png//'); cp out/bs.jpg out/$N.jpg
