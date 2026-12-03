set -e
cd /home/claude/mh/v2
ls ch310/0*.mp4 | sed "s/^/file '/;s/$/'/" > l310.txt
ffmpeg -v error -y -f concat -safe 0 -i l310.txt -i ch310.wav -map 0:v -map 1:a -c:v libx264 -preset fast -crf 17 -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart ch310_full.mp4
for f in ../MataHari_hook_v2.mp4 MataHari_ch1-2_v6b.mp4 ch310_full.mp4 end.mp4; do echo "file '$f'"; done > lall.txt
# normalize each to same params then concat via filter (safe)
ffmpeg -v error -y -i ../MataHari_hook_v2.mp4 -i MataHari_ch1-2_v6b.mp4 -i ch310_full.mp4 -i end.mp4 -filter_complex "[0:v]fps=30,format=yuv420p,setsar=1[v0];[1:v]fps=30,format=yuv420p,setsar=1[v1];[2:v]fps=30,format=yuv420p,setsar=1[v2];[3:v]fps=30,format=yuv420p,setsar=1[v3];[0:a]aresample=48000[a0];[1:a]aresample=48000[a1];[2:a]aresample=48000[a2];[3:a]aresample=48000[a3];[v0][a0][v1][a1][v2][a2][v3][a3]concat=n=4:v=1:a=1[v][a];[v]scale=2560:1440:flags=lanczos[vo]" -map "[vo]" -map "[a]" -c:v libx264 -preset fast -crf 19 -c:a aac -b:a 320k -movflags +faststart "MataHari_FULL_1440p.mp4"
ffprobe -v error -show_entries format=duration,size -of compact MataHari_FULL_1440p.mp4
