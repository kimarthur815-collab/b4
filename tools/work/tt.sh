# tt.sh name cols shots...   (T.js must exist)
n=$1; c=$2; shift 2; python3 run.py js scene.js && python3 run.py js $n.js && python3 run.py js tw.js && python3 pics.py $n >/dev/null && python3 sheet.py $n $c "$@"
