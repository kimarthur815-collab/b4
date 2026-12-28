#!/bin/bash
# every line of the six, one voice after the other. what is done is kept
cd /home/claude/tts; export MALLOC_ARENA_MAX=1 MALLOC_TRIM_THRESHOLD_=65536 OMP_NUM_THREADS=2
T(){ python3 -c "import json;print(json.load(open('/home/claude/cut/refs.json'))['$1'])"; }
for w in ${@:-guard crawler long boxer cover woman}; do for i in $(seq 40); do venv/bin/python clone.py /home/claude/cut/ref_$w.wav "$(T $w)" /home/claude/cut/j_$w.json /home/claude/cut/say >> /home/claude/cut/say.log 2>&1 && { echo "DONE $w" >> /home/claude/cut/say.log; break; }; echo "again $w $i $(date +%T)" >> /home/claude/cut/say.log; sleep 2; done; done; echo ALL >> /home/claude/cut/say.log
