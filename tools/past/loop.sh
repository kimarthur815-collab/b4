#!/bin/bash
# loop.sh script args… : again until it has run through (the kernel stops it when memory runs out; what is done is kept)
cd /home/claude/tts; export MALLOC_ARENA_MAX=1 MALLOC_TRIM_THRESHOLD_=65536 OMP_NUM_THREADS=2; L=$1; shift
for i in $(seq 60); do venv/bin/python "$@" >> $L 2>&1 && { echo ALL >> $L; break; }; echo "again $i $(date +%T)" >> $L; sleep 2; done
