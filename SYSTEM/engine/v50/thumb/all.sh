python3 body50.py 2>&1 | grep -v WARN
for n in MA MB MC; do cp in/${n}_b.png in/${n}_a.png; done
for k in ${1:-A B C}; do python3 mk50.py $k & done; wait
python3 -c "
import cv2,numpy as np
cv2.imwrite('/tmp/t.jpg',np.vstack([cv2.imread(k+'50.jpg') for k in 'ABC']))"
