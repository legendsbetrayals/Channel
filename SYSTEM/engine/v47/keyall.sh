#!/bin/bash
# keys every used face span from the 4K original: line, audio time in, out. LAG = measured camera audio lag (both claps)
cd /home/claude/v47
k(){ s=$(python3 -c "print(max(0,$2-${LAG:-0}))"); e=$(python3 -c "print($3-${LAG:-0}+0.14)"); [ -f face/$1.done ] || { python3 code/facekey4k.py src/fc_a.mov face/$1 $s $e >/dev/null && touch face/$1.done; }; }
export -f k; export LAG
xargs -P ${P:-3} -L1 bash -c 'k "$@"' _ <<'L'
L081 84.485 91.48
L001 3.345 8.50
L068 62.11 68.575
L051 48.61 54.645
L024 21.55 27.545
L029 29.535 35.43
L019 15.035 20.105
L077 70.17 75.21
L050 43.115 47.59
L058 55.93 60.1
L009 9.725 13.87
L040 37.35 41.365
L080 80.005 83.865
L078 75.885 78.20
L
