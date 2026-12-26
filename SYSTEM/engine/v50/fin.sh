#!/bin/bash
# final 1440p master: splices the patched stretches, upscales chunk by chunk (3 at once), joins, adds the mix.
# fin.sh out.mp4 (all chunks) | PARTS="1 7" fin.sh out.mp4 (re-encodes only those chunks) | PARTS="0 2" fin.sh - (encodes, no join)
set -e; cd /home/claude/v50/rd; ALL="0 1 2 3 4 5 6 7 8 9 10 11 12"
python3 ../code/splice50.py  # patches: q_<firstframe>_<endframe>.mp4, whole-video frame numbers, inside one 1230-frame chunk
printf '%s\n' ${PARTS:-$ALL} | xargs -P 3 -I{} ffmpeg -nostdin -v error -y -i c{}.mp4 -an -vf "scale=2560:1440:flags=lanczos,unsharp=5:5:0.45:5:5:0" -c:v libx264 -threads ${TH:-2} -preset fast -crf 19 -maxrate 6.4M -bufsize 12.8M -profile:v high -pix_fmt yuv420p -g 60 -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 f{}.mp4
[ "$1" = - ] && exit 0
for c in $ALL; do echo "file '$PWD/f$c.mp4'"; done > lf.txt
ffmpeg -v error -y -f concat -safe 0 -i lf.txt -i ../au/v50_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -cutoff 18000 -movflags +faststart -shortest "$1"; ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv=p=0 "$1"; ls -la "$1"
