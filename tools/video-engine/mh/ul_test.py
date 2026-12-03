import design as D, numpy as np, subprocess
from PIL import Image, ImageDraw, ImageFilter
W, H = 1920, 1080
base = D.frame('x_war1914', 1.0); D.vignette(base, 0.5)
scr = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scr)
for k in range(40): sd.ellipse((-200 - k * 6, 230 - k * 3, 1150 + k * 2, 640 + k * 3), fill=(0, 0, 0, 8))
base.alpha_composite(scr.filter(ImageFilter.GaussianBlur(40)))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '/mnt/user-data/outputs/caption_underline_test.mp4'], stdin=subprocess.PIPE)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
for i in range(90):
    t = i / 30; im = base.copy()
    a1 = ease(t / 0.35); a2 = ease((t - 0.25) / 0.45); ul = ease((t - 0.15) / 0.45)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    l1 = lay.copy(); D.shadow_text(l1, (560, 398 + (1 - a1) * 12), 'AUGUST 1914', D.F('Inter.ttf', 36, 800), (255, 214, 140, 255), track=16, sh=8)
    l1.putalpha(l1.split()[3].point(lambda v: int(v * a1))); im.alpha_composite(l1)
    d = ImageDraw.Draw(im); x0, x1 = 362, 760
    if ul > 0: d.line((x0, 426, x0 + (x1 - x0) * ul, 426), fill=(206, 34, 40, 255), width=4)
    l2 = lay.copy(); D.shadow_text(l2, (560, 485 + (1 - a2) * 18), 'WORLD WAR ONE', D.F('Playfair.ttf', 100, 700), (255, 255, 255, 255), track=6, sh=26)
    l2.putalpha(l2.split()[3].point(lambda v: int(v * a2))); im.alpha_composite(l2)
    D.letterbox(im); p.stdin.write(np.asarray(im.convert('RGB')).tobytes())
p.stdin.close(); p.wait()
