cd /home/claude/mh
for r in "$@"; do set -- $r; [ -f bparts/b_$1.mp4 ] || python3 body.py $1 $2 bparts/b_$1.tmp.mp4 && mv bparts/b_$1.tmp.mp4 bparts/b_$1.mp4; done
