#!/bin/bash
# renders one patch: rpatch.sh first end -> rd/q_first_end.mp4
cd /home/claude/v49/code; OMP_NUM_THREADS=1 python3 make49.py $(python3 -c "print($1/30+1e-6, $2/30+1e-6)") ../rd/x_$1.mp4 >/dev/null 2>/tmp/rp_$1.log && mv ../rd/x_$1.mp4 ../rd/q_$1_$2.mp4
