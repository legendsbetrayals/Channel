#!/bin/bash
C=$1; A=$2; B=$3; N=${N:-4}; cd /home/claude/mh; mkdir -p v7/$C; n=0
for s in $(seq $A 10 $B); do
  f=$(printf "v7/$C/%04d.mp4" $s); [ -f $f ] && continue
  [ $n -ge $N ] && break
  python3 ch7.py $C $s $((s+10)) v7/$C/tmp_$s.mp4 && mv v7/$C/tmp_$s.mp4 $f; n=$((n+1))
done
ls v7/$C/0*.mp4 | wc -l
