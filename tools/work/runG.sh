#!/bin/bash
# runG.sh ROOT log : after the work on speed: ways, chases, hiding, rides, everything mixed, and other browsers
export ROOT=$1; L=$2; : > $L; F='agent-proxy|rejected|If a host|Allowed|Use the Read|accounts.google|Don.t test'
run(){ echo "== $1 $2 $(date +%H:%M:%S)" >> $L; nice -n 5 timeout 1500 python3 sim/sim.py sim/$1.js "$2" 2>&1 | grep -v -E "$F" | cut -c1-900 >> $L; }
run navs '{}'; run all '{"seed":9,"rs":5}'; run all '{"seed":3,"rs":8}'; run push '{"lv":[0,1,2,3],"n":14}'; run ride '{}'; run roof '{}'; run follow '{}'; run nooks '{}'; run sheet '{}'; run others '{}'; run order '{"min":6}'; run look '{}'
for lv in 0 1 2 3; do echo "== trips $lv $(date +%H:%M:%S)" >> $L; nice -n 5 bash trips.sh $lv 21 777 >> $L 2>&1; done
echo "== webkit $(date +%H:%M:%S)" >> $L; mkdir -p /tmp/lay; nice -n 5 timeout 1500 python3 wk2.py 844 390 1 wkG walk,catch:woman,catch:long,novel 2>&1 | grep -v -E "$F" | cut -c1-900 >> $L
echo "== fuzz $(date +%H:%M:%S)" >> $L; nice -n 5 timeout 1500 python3 fuzz/fuzz.py '{"rs":11,"sec":420,"touch":1}' '{"rs":12,"sec":420,"lv":1}' 2>&1 | grep -v -E "$F" | cut -c1-900 >> $L
echo DONE >> $L
