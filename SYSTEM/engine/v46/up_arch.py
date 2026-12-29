"""x4v3 upscale of the small archival scans -> arch/up/<name>.jpg (3x, 60 % AI detail)."""
import sys, os, cv2, numpy as np, torch
sys.argv = ['x', '0', '1000000']; src = open('/home/claude/v46/code/up46.py').read().split("k, m = int")[0]; exec(src); NET = n
A = '/home/claude/v46/arch/'; os.makedirs(A + 'up', exist_ok=True)
for n in 'telegram sorge40 presspass ozaki ott ozaki2 clausen stalin42 stalin37 sorge_r hospital moscow ski'.split():
    o = A + f'up/{n}.jpg'
    if os.path.exists(o): continue
    im = cv2.imread(A + n + '.jpg')
    if max(im.shape[:2]) > 1000: im = cv2.resize(im, None, fx=1000 / max(im.shape[:2]), fy=1000 / max(im.shape[:2]), interpolation=3)
    with torch.inference_mode(): y = NET(torch.from_numpy(im[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255)[0].clamp(0, 1).permute(1, 2, 0).numpy()[..., ::-1]
    d = (im.shape[1] * 3, im.shape[0] * 3); y = cv2.resize((y * 255).round().astype(np.uint8), d, interpolation=cv2.INTER_AREA); cv2.imwrite(o, cv2.addWeighted(y, .6, cv2.resize(im, d, interpolation=cv2.INTER_LANCZOS4), .4, 0), [1, 94]); print(n, flush=True)
