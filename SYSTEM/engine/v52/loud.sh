#!/bin/bash
ffmpeg -nostats -hide_banner -i "$1" -vn -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E " I:|Peak:"
