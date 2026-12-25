# runs.sh "hards" "seeds" extra-json: the runner over several mazes, two at a time
for h in $1; do for s in $2; do echo "$h $s"; done; done | xargs -P 2 -L 1 bash -c 'SEED=$1 ROOT=/home/claude/b4-no-exit timeout 260 python3 sim/sim.py sim/runner.js "{\"hard\":$0,\"seed\":$1'"$3"'}" 2>&1 | grep -v "^ms\|^---" | head -4'
