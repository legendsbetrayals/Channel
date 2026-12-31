#!/bin/bash
# join2.sh OUT : enc/c0..18 (from enc.sh) + au/mix.wav -> master, no second encode of the picture
O=$(realpath -m "$1"); cd /home/claude/v54; T=$(python3 -c "import json;print(json.load(open('timeline.json'))['total'])")
for i in $(seq 0 18); do echo "file '/home/claude/v54/enc/c$i.mp4'"; done > enc/l.txt
ffmpeg -v error -y -f concat -safe 0 -i enc/l.txt -i au/mix.wav -map 0:v -map 1:a -t $T -c:v copy -c:a aac -b:a 320k -movflags +faststart "$O"; ffprobe -v error -count_packets -show_entries stream=codec_type,duration,nb_read_packets -of csv=p=0 "$O"
