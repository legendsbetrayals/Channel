#!/bin/bash
# version 2 master: 3 parts encoded at once by asm46.py (unchanged frames from rd_v1, new pieces from rd), joined, mix added. fin2.sh out.mp4
set -e; cd /home/claude/v46/rd; printf '%s\n' 0 1 2 | xargs -P 3 -I{} python3 ../code/asm46.py enc {} 3 g{}.mp4
for c in 0 1 2; do echo "file '$PWD/g$c.mp4'"; done > lg.txt
ffmpeg -v error -y -f concat -safe 0 -i lg.txt -ss 0.3 -i ../au/v46_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -cutoff 18000 -movflags +faststart -shortest "$1"; python3 ../code/shift46.py; ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv=p=0 "$1"; ls -la "$1"
