"""Upscale the 1376x768 Flow stills to 2560x1440 with realesr-general-x4v3 (kept 65% AI detail, 35% Lanczos so skin stays natural)."""
import sys, glob, os, time, cv2, numpy as np, torch, torch.nn as nn
torch.set_num_threads(int(os.environ.get('T', 2)))
class Net(nn.Module):
    def __init__(s):
        super().__init__(); b = [nn.Conv2d(3, 64, 3, 1, 1), nn.PReLU(64)]
        for _ in range(32): b += [nn.Conv2d(64, 64, 3, 1, 1), nn.PReLU(64)]
        s.body = nn.Sequential(*b, nn.Conv2d(64, 48, 3, 1, 1)); s.up = nn.PixelShuffle(4)
    def forward(s, x): return s.up(s.body(x)) + nn.functional.interpolate(x, scale_factor=4, mode='nearest')
def trim(im):
    """cut thin black bars some Flow stills carry, then crop back to 16:9"""
    h, w = im.shape[:2]; c, r = im.max(2).max(0) > 26, im.max(2).max(1) > 26; x0, x1, y0, y1 = c.argmax(), w - c[::-1].argmax(), r.argmax(), h - r[::-1].argmax()
    if (x0, y0, x1, y1) == (0, 0, w, h) or x1 - x0 < .85 * w or y1 - y0 < .85 * h: return im
    x0, y0, x1, y1 = x0 + 3 * (x0 > 0), y0 + 3 * (y0 > 0), x1 - 3 * (x1 < w), y1 - 3 * (y1 < h); s = min((x1 - x0) / w, (y1 - y0) / h); cw, ch = int(w * s), int(h * s); x, y = x0 + (x1 - x0 - cw) // 2, y0 + (y1 - y0 - ch) // 2; print('trim', w - cw, h - ch, flush=True); return cv2.resize(im[y:y + ch, x:x + cw], (w, h), interpolation=cv2.INTER_LANCZOS4)
n = Net(); d = torch.load('/home/claude/models/x4v3.pth', map_location='cpu'); n.load_state_dict(d.get('params', d)); n.eval()
k, m = int(sys.argv[1]), int(sys.argv[2])
for f in sorted(glob.glob('/home/claude/v46/st/raw/*.webp'))[k::m]:
    o = f'/home/claude/v46/st/up/{os.path.basename(f)[:3]}.jpg'
    if os.path.exists(o): continue
    t = time.time(); im = trim(cv2.imread(f)); a = np.zeros((2880, int(im.shape[1] * 3.75) // 2 * 2, 3), np.uint8)
    with torch.inference_mode():
        x = torch.from_numpy(im[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255; y = n(x)[0].clamp(0, 1).permute(1, 2, 0).numpy()[..., ::-1]
    w = round(im.shape[1] * 1440 / im.shape[0]); y = cv2.resize((y * 255).round().astype(np.uint8), (w, 1440), interpolation=cv2.INTER_AREA)
    l = cv2.resize(im, (w, 1440), interpolation=cv2.INTER_LANCZOS4); z = cv2.addWeighted(y, .65, l, .35, 0); c = (w - 2560) // 2
    cv2.imwrite(o + '.tmp.jpg', z[:, c:c + 2560], [1, 94]); os.rename(o + '.tmp.jpg', o); print(o, round(time.time() - t, 1), flush=True)
