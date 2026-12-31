#!/bin/bash
# enc.sh N : one chunk rd/cN.mp4 -> enc/cN.mp4, 1440p master quality (same settings for all, so they join without re-encoding)
cd /home/claude/v54; ffmpeg -v error -y -i rd/c$1.mp4 -an -vf scale=2560:1440:flags=lanczos -c:v libx264 -preset medium -crf 18 -maxrate 10M -bufsize 20M -pix_fmt yuv420p -r 30 -video_track_timescale 30000 -threads 4 enc/t$1.mp4 && mv enc/t$1.mp4 enc/c$1.mp4
