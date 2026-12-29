#!/bin/bash
# rebuilds the sound, puts it under the finished picture and runs the gate
cd /home/claude/v53/code; F=/home/claude/v53/anne-boleyn.mp4
python3 make53.py --audio ../au/v53_mix.wav > ../au.log 2>&1 || exit 1
ffmpeg -nostdin -v error -y -f concat -safe 0 -i ../rd/lf.txt -i ../au/v53_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -cutoff 18000 -movflags +faststart -shortest $F
python3 gate53.py $F > ../gate.log 2>&1; echo END >> ../gate.log
