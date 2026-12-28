# 24 fps clips played one frame to one frame at 30 fps, 1.5 % crop, light sharpen
cd /home/claude/v51; f(){ ffmpeg -nostdin -v error -y -i "$1" -an -vf "crop=iw*.97:ih*.97,setpts=N/30/TB,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,unsharp=5:5:0.5:5:5:0" -r 30 -c:v libx264 -crf 14 -preset veryfast -threads 2 -pix_fmt yuv420p clips/$2.mp4; }
for x in cl/*.mp4; do f $x $(basename $x .mp4); done; for x in bank/*.mp4; do f $x b_$(basename $x .mp4); done
