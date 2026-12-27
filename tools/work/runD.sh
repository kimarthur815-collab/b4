#!/bin/bash
# runD.sh ROOT log : after the hands: throwing, giving, showing, levers, the handle of the shutter
export ROOT=$1; L=$2; : > $L; F='agent-proxy|rejected|If a host|Allowed|Use the Read|accounts.google|Don.t test'
run(){ echo "== $1 $2 $(date +%H:%M:%S)" >> $L; nice -n 12 timeout 1500 python3 sim/sim.py sim/$1.js "$2" 2>&1 | grep -v -E "$F" | cut -c1-900 >> $L; }
run tool '{}'; run all '{"seed":9,"rs":5}'; run push '{"lv":[0,1,2,3],"n":14}'; run ride '{}'; run others '{}'; run sheet '{}'; run order '{"min":6}'
for lv in 0 2 3; do echo "== trips $lv $(date +%H:%M:%S)" >> $L; nice -n 12 bash trips.sh $lv 33 444 >> $L 2>&1; done
echo "== fuzz $(date +%H:%M:%S)" >> $L; nice -n 12 timeout 1500 python3 fuzz/fuzz.py '{"rs":3,"sec":420,"touch":1}' '{"rs":4,"sec":420,"lv":2}' 2>&1 | grep -v -E "$F" | cut -c1-900 >> $L
echo "== webkit $(date +%H:%M:%S)" >> $L; mkdir -p /tmp/lay; nice -n 12 timeout 1500 python3 wk2.py 844 390 1 wkD walk,catch:boxer,catch:guard,novel,game:woman 2>&1 | grep -v -E "$F" | cut -c1-900 >> $L
echo DONE >> $L
