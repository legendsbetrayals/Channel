#!/bin/bash
# repic.sh <chunks>: re-renders the picture of these chunks, joins, runs the gate (sound stays)
cd /home/claude/v52/code; F=/home/claude/v52/10-spies-who-betrayed-their-countries.mp4
J=2 bash rend.sh $@ >> ../rend.log 2>&1; PARTS="$*" TH=2 bash fin.sh - >> ../fin.log 2>&1
ffmpeg -nostdin -v error -y -f concat -safe 0 -i ../rd/lf.txt -i ../au/v52_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -cutoff 18000 -movflags +faststart -shortest $F
python3 gate52.py $F > ../gate.log 2>&1; echo END >> ../gate.log
