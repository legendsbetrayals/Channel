#!/bin/bash
# keys every used face span from the 4K original: line, file, audio time in, out, file offset. 0.03 s = measured camera audio lag (both claps)
cd /home/claude/v46
k(){ s=$(python3 -c "print(max(0,$3-$5-0.03))"); e=$(python3 -c "print($4-$5+0.10)"); [ -s face/$1_al.mp4 ] && [ -f face/$1.done ] || { python3 code/facekey4k.py src/fc_$2.mov face/$1 $s $e >/dev/null && touch face/$1.done; }; }
export -f k
xargs -P ${P:-3} -L1 bash -c 'k "$@"' _ <<'L'
L001 a 3.10 9.40 0
L008 a 18.10 24.75 0
L016 a 25.78 31.80 0
L021 a 34.58 38.10 0
L032 a 39.48 43.20 0
L046 a 50.33 55.40 0
L049 a 56.58 62.10 0
L053 a 63.91 67.90 0
L053b b 67.90 70.20 66
L062 b 88.43 93.60 66
L066 b 95.17 98.30 66
L075 b 104.5 111.9 66
L077 b 112.85 115.30 66
L079 b 122.45 126.95 66
L080 b 129.0 134.85 66
L
