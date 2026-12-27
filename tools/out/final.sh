P="/home/claude/bl/venv/bin/python -W ignore ramp.py"
$P /tmp/rA.exr 2200 1700 112 0 44 2>&1 | grep done
$P /tmp/rB.exr 1300 1100 44 8 56 2>&1 | grep done
echo ALL
