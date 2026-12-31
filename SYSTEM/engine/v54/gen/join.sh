#!/bin/bash
# join.sh OUT : rd/c0..18 + au/mix.wav -> 1440p master, exactly the plan's length
O=$(realpath -m "$1"); cd /home/claude/v54; T=$(python3 -c "import json;print(json.load(open('timeline.json')).get('total') or max(s['t0']+s['dur'] for s in json.load(open('timeline.json'))['segs']))")
for i in $(seq 0 18); do echo "file '/home/claude/v54/rd/c$i.mp4'"; done > rd/l.txt
ffmpeg -v error -y -f concat -safe 0 -i rd/l.txt -i au/mix.wav -map 0:v -map 1:a -t $T -vf scale=2560:1440:flags=lanczos -c:v libx264 -preset ${P:-medium} -crf 18 -maxrate 10M -bufsize 20M -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart "$O"; ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 "$O"
