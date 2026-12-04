#!/bin/bash
# assemble a chapter: concat 10 s chunks + chmix8 audio
set -e; cd /home/claude/mh/v7; C=$1
ls $C/0*.mp4 | sed "s#^#file '/home/claude/mh/v7/#;s#\$#'#" > l8_$C.txt
ffmpeg -v error -y -f concat -safe 0 -i l8_$C.txt -i $C.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest ${C}_v8.mp4
echo $C $(ffprobe -v error -show_entries format=duration -of csv=p=0 ${C}_v8.mp4)
