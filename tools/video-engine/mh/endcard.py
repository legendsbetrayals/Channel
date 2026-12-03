# heroic ending (7s) + end screen (10s); 1920x1080 30fps
import sys, math, numpy as np, cv2, subprocess
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import W, H, FPS, ease, eout, paste, shadowed, vat, cover, grade, letterbox
import ch_tex
HERO, END = 7.0, 10.0
GOLD = (232, 190, 90)
def title_img(t):
    im = Image.new('RGBA', (1600, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((800, 150), 'MATA HARI', font=R.font(190, 900), fill=(*GOLD, 255), anchor='mm')
    d.text((800, 290), '1876  —  1917', font=R.font(60, 700), fill=(235, 235, 235, 255), anchor='mm')
    d.text((800, 370), 'SPY  ·  DANCER  ·  SCAPEGOAT', font=R.font(40, 700), fill=(200, 200, 200, 255), anchor='mm')
    return im
TI = title_img(0)
BG = None
def hero(t, i):
    fr = cover(vat('x_hero_end', 0.2 + t * 0.85), 1.0 + 0.05 * t / HERO, .5, .5)
    fr = grade(fr, i); fr = ch_tex.texture(fr)
    if t > 2.2:
        u = (t - 2.2); al = eout(u / 0.8) * ease((HERO - t) / 0.6)
        sc = 1.15 - 0.15 * eout(u / 1.2)
        g = TI.filter(ImageFilter.GaussianBlur(max(0, int((1 - eout(u / 0.6)) * 10))))
        fr = (fr.astype(np.float32) * (1 - 0.35 * al)).astype(np.uint8)
        fr = paste(fr, shadowed(g, 18, 230), W / 2, H / 2 + 60, al, sc)
    if t < 0.4: fr = (fr * (t / 0.4)).astype(np.uint8)
    return letterbox(fr)
def endscreen(t, i):
    global BG
    if BG is None:
        b = cover(vat('x_hero_end', 4.6), 1.0, .5, .5).astype(np.float32)
        BG = cv2.GaussianBlur(b, (0, 0), 18) * 0.28
    fr = BG.copy()
    # drifting smoke
    rs = np.random.RandomState(5); 
    yy, xx = np.mgrid[0:270, 0:480].astype(np.float32)
    sm = (np.sin(xx / 37 + t * 0.4) + np.sin(yy / 23 - t * 0.3) + np.sin((xx + yy) / 51 + t * 0.2)) / 3
    fr += cv2.resize(np.clip(sm, 0, 1), (W, H))[..., None] * np.array([30, 24, 14])
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    a = eout(t / 0.8)
    boxes = [(88, 366, 712, 720, 'LATEST VIDEO'), (1196, 366, 1820, 720, 'WATCH NEXT')]  # measured YouTube Studio geometry
    for k, (x0, y0, x1, y1, lab) in enumerate(boxes):
        dx = (1 - eout(max(0, t - 0.15 * k) / 0.9)) * (-300 if k == 0 else 300)
        x0 += dx; x1 += dx
        g.rounded_rectangle((x0, y0, x1, y1), 18, outline=(*GOLD, int(200 * a)), width=10)
        d.rounded_rectangle((x0, y0, x1, y1), 18, outline=(*GOLD, int(255 * a)), width=3)
        # light sweep
        sx = x0 + ((t * 420 + k * 300) % (x1 - x0 + 400)) - 200
        d.line([(max(x0, sx), y0), (min(x1, sx + 120), y0)], fill=(255, 240, 200, int(220 * a)), width=4)
        d.text(((x0 + x1) / 2, y0 - 50), lab, font=R.font(46, 900), fill=(255, 255, 255, int(255 * a)), anchor='mm')
        d.line([((x0 + x1) / 2 - 60, y0 - 18), ((x0 + x1) / 2 + 60, y0 - 18)], fill=(*GOLD, int(255 * a)), width=3)
    cx, cy, r = 961, 550, 148  # subscribe circle, measured
    pr = r * (0.9 + 0.1 * eout(t / 0.9)); pulse = 1 + 0.03 * math.sin(t * 3)
    g.ellipse((cx - pr * pulse - 8, cy - pr * pulse - 8, cx + pr * pulse + 8, cy + pr * pulse + 8), outline=(215, 40, 50, int(230 * a)), width=16)
    d.ellipse((cx - pr, cy - pr, cx + pr, cy + pr), outline=(*GOLD, int(255 * a)), width=4)
    d.text((cx, cy + r + 62), 'SUBSCRIBE', font=R.font(56, 900), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    d.text((cx, cy + r + 112), 'LEGENDS & BETRAYALS', font=R.font(30, 700), fill=(*GOLD, int(255 * a)), anchor='mm')
    d.text((cx, 150), 'THE BETRAYAL CONTINUES', font=R.font(64, 900), fill=(255, 255, 255, int(255 * eout(max(0, t - 0.3) / 0.8))), anchor='mm')
    gl = gl.filter(ImageFilter.GaussianBlur(14))
    out = Image.fromarray(fr).convert('RGBA'); out.alpha_composite(gl); out.alpha_composite(ov)
    f = np.asarray(out.convert('RGB'))
    if t < 0.5: f = (f * (t / 0.5)).astype(np.uint8)
    if t > END - 0.6: f = (f * ((END - t) / 0.6)).astype(np.uint8)
    return f
if __name__ == '__main__':
    out = sys.argv[1]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n1 = int(HERO * FPS); n2 = int(END * FPS)
    for i in range(n1): p.stdin.write(hero(i / FPS, i).tobytes())
    for i in range(n2): p.stdin.write(endscreen(i / FPS, i).tobytes())
    p.stdin.close(); p.wait()
