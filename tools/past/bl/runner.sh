#!/bin/bash
# runner.sh : takes one line after the other out of jobs.txt ("file picture:lamps"), each in its real size
cd /home/claude/cut/bl; export PAST_OUT=/home/claude/cut/bl/big/; while pgrep -f "w=1126" > /dev/null; do sleep 1; done
while true; do j=$(head -1 jobs.txt 2>/dev/null); if [ -z "$j" ]; then sleep 2; continue; fi; sed -i 1d jobs.txt; set -- $j; for q in 1 2; do /home/claude/bl/venv/bin/python $1.py $2 w=1126 h=512 spp=${3:-24} > last.log 2>&1; c=$?; echo "code $c $j $(TZ=Asia/Seoul date +%T)" >> full.log; [ $c = 0 ] && break; sleep 3; done; grep " s$" last.log | grep -v CUEW >> full.log; done
