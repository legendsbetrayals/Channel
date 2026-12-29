# two.sh name... : copy, check and stack strips
a=(); for n in "$@"; do a+=("$n=lb52_$n.mp4"); done
python3 chk.py ${V:-52-spartacus} "${a[@]}" && python3 -c "
import sys
from PIL import Image
a=[Image.open(f'cf/{n}.jpg') for n in sys.argv[1:]]
o=Image.new('RGB',(1920,726*len(a)))
for i,x in enumerate(a):o.paste(x,(0,726*i))
o.save('cf/_b.jpg')" "$@"
