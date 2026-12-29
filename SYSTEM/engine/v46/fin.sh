#!/bin/bash
# final 1440p master: splices the patched stretches, upscales in 3 parallel parts, joins, adds the mix. fin.sh out.mp4
set -e; cd /home/claude/v46/rd; Q="-c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p"
python3 ../code/splice46.py  # patches: q_<firstframe>_<endframe>.mp4, whole-video frame numbers, inside one 1230-frame chunk
part() { local vf="scale=2560:1440:flags=lanczos,unsharp=5:5:0.45:5:5:0"; [ $1 = 1 ] && vf="trim=start_frame=9,setpts=PTS-STARTPTS,$vf"; rm -f l$1.txt; for c in $2; do echo "file '$PWD/c$c.mp4'" >> l$1.txt; done; ffmpeg -v error -y -f concat -safe 0 -i l$1.txt -an -vf "$vf" -c:v libx264 -threads ${TH:-2} -preset fast -crf 19 -maxrate 6.4M -bufsize 12.8M -profile:v high -pix_fmt yuv420p -g 60 -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 f$1.mp4; }
P=${PARTS:-1 2 3}  # PARTS="3" re-encodes only that part when only its chunks changed
case $P in *1*) part 1 "0 1 2 3" & ;; esac; case $P in *2*) part 2 "4 5 6 7" & ;; esac; case $P in *3*) part 3 "8 9 10" & ;; esac; wait
printf "file '%s'\n" $PWD/f1.mp4 $PWD/f2.mp4 $PWD/f3.mp4 > lf.txt
ffmpeg -v error -y -f concat -safe 0 -i lf.txt -ss 0.3 -i ../au/v46_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart -shortest "$1"; python3 ../code/shift46.py; ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv=p=0 "$1"; ls -la "$1"
