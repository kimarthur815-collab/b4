#!/bin/bash
# more.sh voice job… : further takes, once sayall.sh is through
cd /home/claude/tts; export MALLOC_ARENA_MAX=1 MALLOC_TRIM_THRESHOLD_=65536 OMP_NUM_THREADS=2
while pgrep -f sayall.sh >/dev/null; do sleep 2; done
while [ $# -gt 0 ]; do w=$1; j=$2; shift 2; T=$(python3 -c "import json;print(json.load(open('/home/claude/cut/refs.json'))['$w'])"); for i in $(seq 40); do venv/bin/python clone.py /home/claude/cut/ref_$w.wav "$T" /home/claude/cut/$j.json /home/claude/cut/say >> /home/claude/cut/say.log 2>&1 && { echo "DONE $j" >> /home/claude/cut/say.log; break; }; echo "again $j $i $(date +%T)" >> /home/claude/cut/say.log; sleep 2; done; done; echo MORE >> /home/claude/cut/say.log
