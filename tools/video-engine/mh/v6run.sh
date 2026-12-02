cd /home/claude/mh
for s in $@; do o=v2/ch12/$(printf %04d $s).mp4; [ -f $o ] && continue; python3 ch.py ch12 $s $((s+10)) v2/ch12/tmp_$s.mp4 && mv v2/ch12/tmp_$s.mp4 $o; done
