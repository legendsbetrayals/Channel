#!/bin/bash
# rebuilds the sound, puts it under the finished picture and runs the gate
cd /home/claude/v51/code; F=/home/claude/v51/10-spies-who-betrayed-their-countries.mp4
(J=2 bash rend.sh 4 5 >> ../rend.log 2>&1; PARTS="4 5" TH=2 bash fin.sh - >> ../fin.log 2>&1) &
python3 make51.py --audio ../au/v51_mix.wav > ../au.log 2>&1 || exit 1; wait
ffmpeg -nostdin -v error -y -f concat -safe 0 -i ../rd/lf.txt -i ../au/v51_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -cutoff 18000 -movflags +faststart -shortest $F
python3 gate51.py $F > ../gate.log 2>&1; echo END >> ../gate.log
