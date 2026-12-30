#!/bin/bash
# render in 41 s chunks, three at a time; rend.sh [chunk numbers...] (default all)
cd /home/claude/v46/code; mkdir -p ../rd; N=${@:-0 1 2 3 4 5 6 7 8 9 10}
printf '%s\n' $N | xargs -P ${J:-3} -I{} bash -c 'OMP_NUM_THREADS=1 python3 make46.py $(({}*41)) $(({}*41+41)) ../rd/c{}.tmp.mp4 && mv ../rd/c{}.tmp.mp4 ../rd/c{}.mp4 && echo done {}'
