#!/bin/bash
# keys every used face span from the 4K original (spans come from cuts.json + the clap piece)
cd /home/claude/v50
python3 - <<'E' > face/list.txt
import json
c=json.load(open('cuts.json'))
for l,x in c.items():
    if x['src']=='face': print(l,round(max(0,x['pieces'][0][0]-.10),3),round(x['pieces'][-1][1]+.25,3))
print('CLAP1',8.00,8.60); print('CLAP2',92.35,93.10)
E
k(){ [ -f face/$1.done ] || { python3 code/facekey4k.py src/face.mov face/$1 $2 $3 >/dev/null 2>face/$1.log && touch face/$1.done; }; }
export -f k
xargs -P ${P:-3} -L1 bash -c 'k "$@"' _ < face/list.txt
