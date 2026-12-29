#!/bin/bash
# render in 41 s chunks, four at a time; rend.sh [chunk numbers...] (default all 24)
cd /home/claude/v53/code; mkdir -p ../rd; N=${@:-$(seq 0 23)}
printf '%s\n' $N | xargs -P ${J:-4} -I{} bash -c 'OMP_NUM_THREADS=1 python3 make53.py $(({}*41)) $(({}*41+41)) ../rd/c{}.tmp.mp4 > ../rd/c{}.log 2>&1 && mv ../rd/c{}.tmp.mp4 ../rd/c{}.mp4 && echo done {} $(date +%T)'
