# walls.sh : looks for mistakes in the maze, without pictures. first: bash up.sh; bash reopen.sh 1280 720 1 0 still "http://127.0.0.1:8101/index.html#777"
cd /home/claude/work; F='agent-proxy|rejected|If a host|Allowed|Use the Read'; run(){ echo "== $1: $2"; shift; shift; timeout 500 python3 inpage.py "$@" 2>&1 | grep -v -E "$F" | cut -c1-170; }
run poke 'nothing may come out on the other side of a wall (kinds: empty)' walls/poke.js '{}'
run clash 'what stands on the floor, in walls and in each other. cars before a wide gap (x door), the elevators (cab, liftF, liftX) and wheels over their stops are all right' walls/clash.js '{}' '{"seed":5,"lv":3,"at":[14,10]}' '{"seed":91,"lv":2,"at":[-14,10]}' | grep -v '+ stop'
run air 'what hangs: lamp, cvx (round mirror) and shvan must not meet anything big. pipes may cross' walls/air.js '{}' | grep -E '==|lamp|cvx|shvan|locker'
run fight 'two pieces in the same plane: only the undersides of beams over pillars. max must stay below QM in app.js' walls/fight.js '{}'
run cull 'what a ray meets has to be drawn (all 0)' walls/cull.js '{"hug":1,"seed":9}' '{"hug":1,"seed":10,"lv":3,"at":[20,20]}'
run holes 'rays against the drawn walls. a few near the edges of doors are all right' walls/holes.js '{"corner":1,"tol":0.6,"show":3}' '{"seed":5,"lv":3,"at":[12,9],"corner":2,"tol":0.6,"show":3}'
run leak 'walking, and pushed by somebody: crossed next to 0 (round the end of a wall), inside 0, min above .17' walls/leak.js '{"seeds":[777]}' '{"push":1,"seeds":[31,808],"rs":7}'
