#!/bin/bash
# chunks.sh PAR [first last] : renders rd/cN.mp4 (41 s = 1230 frames each)
cd /home/claude/v54/code; P=$1; A=${2:-0}; B=${3:-18}
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
seq $A $B | xargs -P $P -I{} bash -c 'a=$(({}*41)); b=$((a+41)); python3 -c "import cv2" ; python3 make54.py $a $b ../rd/t{}.mp4 > /tmp/ch{}.log 2>&1 && mv ../rd/t{}.mp4 ../rd/c{}.mp4 && echo done {} $(date +%T) >> /tmp/chunks.log'
