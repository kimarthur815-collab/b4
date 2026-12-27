#!/bin/bash
# runall.sh log : the usual sims, one after the other
export ROOT=${ROOT:-/home/claude/b4}; L=$1; : > $L
run(){ echo "== $1 $2" >> $L; timeout 900 python3 sim/sim.py sim/$1.js "$2" 2>&1 | grep -v -E 'agent-proxy|rejected|If a host|Allowed|Use the Read' | cut -c1-700 >> $L; }
run all '{"seed":3,"rs":5}'; run all '{"seed":44,"rs":2}'; run ring '{}'; run others '{}'; run statues '{}'; run sheet '{}'; run roof '{}'; run order '{"min":8}'; run tool '{}'; run ride '{}'; run lamps '{"hard":1}'; run look '{"n":2}'; run grabnan '{"n":300}'; run stuck '{}'; run ways '{}'; run nooks '{"n":500}'
echo DONE >> $L
