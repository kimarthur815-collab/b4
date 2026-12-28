#!/bin/bash
# until every line has been said: the kernel stops it now and then when memory runs out, what is done is kept
cd /home/claude/tts; export MALLOC_ARENA_MAX=1 MALLOC_TRIM_THRESHOLD_=65536 OMP_NUM_THREADS=2
for i in $(seq 40); do venv/bin/python clone.py wet/ref_s.wav "저기요… 아까부터, 저 보고 계셨죠? 싫지 않아요. 오늘 하루 종일, 아무도 안 봐 줬거든요." ${1:-wet/lines.json} wet/say >> wet/say.log 2>&1 && { echo ALL >> wet/say.log; break; }; echo "again $i $(date +%T)" >> wet/say.log; sleep 2; done
