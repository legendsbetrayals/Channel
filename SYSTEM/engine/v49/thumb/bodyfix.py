"""Closes the see-through jacket and the phone earpiece in the three portrait mattes (grey cloth on a grey wall)."""
import cv2, numpy as np
P = {'MA': [[(0,502),(75,489),(110,457),(148,432),(200,470),(330,480),(386,432),(420,460),(455,484),(490,484),(512,492),(512,920),(0,920)]],
     'MB': [[(0,547),(100,502),(150,489),(200,520),(330,520),(393,489),(430,507),(512,532),(512,920),(0,920)]],
     'MC': [[(0,592),(16,584),(60,700),(160,640),(160,470),(250,520),(395,410),(412,397),(440,422),(480,492),(500,532),(512,547),(512,920),(0,920)], [(49,330),(60,319),(90,312),(124,312),(129,410),(97,414),(90,440),(46,440),(43,365)]]}
for n, ps in P.items():
    a = cv2.imread(f'in/{n}_a.png', 0); im = cv2.imread(f'in/{n}.png'); m = np.zeros_like(a)
    for p in ps: cv2.fillPoly(m, [np.int32(p) * 2], 255)
    if n == 'MC': a[:640, :150] = np.minimum(a[:640, :150], cv2.dilate(m, np.ones((5, 5)))[:640, :150])
    a = np.maximum(a, cv2.GaussianBlur(m, (0, 0), 1.6)); cv2.imwrite(f'in/{n}_a.png', a); w = a[..., None] / 255.; cv2.imwrite(f'in/{n}_k.jpg', im * w + np.array([255, 0, 255]) * (1 - w))
