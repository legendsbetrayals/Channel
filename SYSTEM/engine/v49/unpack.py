"""Unpack a Flow picture bundle into st/raw and draw contact sheets."""
import json, base64, sys, cv2, numpy as np
V = '/home/claude/v49/'; j = json.load(open(sys.argv[1])); T = []
for k, v in j.items():
    im = cv2.imdecode(np.frombuffer(base64.b64decode(v.split(',')[1]), np.uint8), 1); cv2.imwrite(V + f'st/raw/{k}.jpg', im, [1, 97]); s = cv2.resize(im, (480, 268), interpolation=3); cv2.putText(s, k, (6, 22), 0, .7, (0, 0, 0), 4); cv2.putText(s, k, (6, 22), 0, .7, (0, 255, 255), 2); T.append(s)
while len(T) % 4: T.append(np.zeros_like(T[0]))
R = [np.hstack(T[i:i + 4]) for i in range(0, len(T), 4)]
for i in range(0, len(R), 6): cv2.imwrite(f'/tmp/sheet{i // 6}.jpg', np.vstack(R[i:i + 6]))
print(len(j), im.shape, (len(R) + 5) // 6)
