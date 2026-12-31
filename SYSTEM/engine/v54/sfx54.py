"""sounds that are not in the bank, made from physics-like synthesis and the bank's own recordings"""
import numpy as np, soundfile as sf
SR = 48000; D = '/home/claude/v41/eng/sfx/'; r = np.random.RandomState(52)
def bp(n, a, b): f = np.fft.rfftfreq(n, 1 / SR); return np.fft.irfft(np.fft.rfft(r.randn(n)) * np.exp(-np.maximum(0, np.log2(np.maximum(f, 1) / b)) ** 2 * 6 - np.maximum(0, np.log2(a / np.maximum(f, 1))) ** 2 * 6), n)
def clink(f0, dec, d=.9, bright=1.):
    n = int(d * SR); t = np.arange(n) / SR; y = sum(a * np.sin(2 * np.pi * f0 * q * (1 + r.uniform(-.01, .01)) * t + r.uniform(0, 6)) * np.exp(-t / (dec / (1 + k * .5))) for k, (q, a) in enumerate(((1, 1), (2.32, .8), (2.76, .6 * bright), (4.1, .6 * bright), (5.43, .4 * bright), (8.2, .25 * bright)))); return y + bp(n, 1500, 7000) / 3 * np.exp(-t / .006) + .8 * np.sin(2 * np.pi * 150 * t) * np.exp(-t / .03)
def lay(d, hits): y = np.zeros(int(d * SR)); [y.__setitem__(slice(int(t * SR), int(t * SR) + len(a)), y[int(t * SR):int(t * SR) + len(a)] + a[:len(y[int(t * SR):int(t * SR) + len(a)])] * g) for t, a, g in hits]; return y
def room(y, d=.5, g=.22): n = int(d * SR); ir = bp(n, 200, 5000) * np.exp(-np.arange(n) / SR / (d / 5)); ir /= np.sqrt((ir ** 2).sum()); m = len(y) + n; return y + g * np.fft.irfft(np.fft.rfft(y, m) * np.fft.rfft(ir, m), m)[:len(y)]
def save(n, y): f = int(.02 * SR); y = y.copy(); y[-f:] *= np.linspace(1, 0, f); y = y / np.abs(y).max() * .9; sf.write(D + n + '.wav', np.stack([y, np.roll(y, 14) * .97], 1), SR)
def get(n): a, s = sf.read(D + n + '.wav', always_2d=True); a = a.mean(1); a = np.interp(np.arange(int(len(a) * SR / s)) * s / SR, np.arange(len(a)), a) if s != SR else a; return a / np.abs(a).max()
save('chain', room(lay(1.5, [(0.02 + .075 * i + r.uniform(-.02, .02), clink(r.uniform(620, 1150), r.uniform(.04, .1), .5), r.uniform(.3, .8)) for i in range(11)] + [(.86, clink(480, .16), 1.3)])))
save('link', room(lay(1.2, [(.0, clink(520, .22), 1.2), (.028, clink(760, .12), .8), (.11, clink(930, .07), .35)]), .8, .3))
save('chain_low', room(lay(1.1, [(0.02 + .13 * i + r.uniform(-.03, .03), clink(r.uniform(560, 900), .06, .5, .5), r.uniform(.3, .7)) for i in range(6)])))
save('anvil', room(lay(2., [(0, clink(1050, .45, 1.4), 1.), (.62, clink(1035, .4, 1.3), .7), (1.24, clink(1058, .4, .75), .9)]), .7, .3))
n = int(1.0 * SR); t = np.arange(n) / SR; save('snort', bp(n, 180, 2600) * np.exp(-((t - .28) / .2) ** 2) * (1 + .8 * np.sin(2 * np.pi * 23 * t) * (t > .2)))
cr = lambda f, d: (lambda t: ((np.cumsum(f + 25 * np.sin(2 * np.pi * 1.7 * t) + 8 * r.randn(len(t)).cumsum() / 200) / SR % 1) - .5) * np.sin(np.pi * t / d) ** 2)(np.arange(int(d * SR)) / SR)
def lp(y, a, b): f = np.fft.rfftfreq(len(y), 1 / SR); return np.fft.irfft(np.fft.rfft(y) * ((f > a) & (f < b)), len(y))
sp = get('splash'); save('oars', lay(3., [(0, lp(cr(70, .6), 200, 2200), .5), (.45, lp(sp, 150, 4000), .7), (1.5, lp(cr(64, .6), 200, 2200), .5), (1.95, lp(sp, 150, 3500), .6)]))
save('rope', lp(cr(48, 1.1), 250, 3000)); q = lambda: bp(int(.3 * SR), 300, 5200) * np.sin(np.pi * np.arange(int(.3 * SR)) / (.3 * SR)) ** .6
save('dig', lay(1.6, [(0, q(), .5), (.42, get('steps')[:int(.4 * SR)], .9), (.8, q(), .45), (1.2, get('steps')[int(.6 * SR):int(1. * SR)], .9)]))
c = get('f_clash'); save('swordring', room(lay(1.6, [(0, bp(int(.35 * SR), 2500, 9000) * np.linspace(0, 1, int(.35 * SR)) ** 1.5, .25), (.3, clink(2100, .3, 1.2, .6), .7)]), .6, .25))
# an ancient battle: shouting, steel, shields and horses only (the bank's f_battle comes from the musket age)
L_ = 14.; y = lay(L_, [(0, np.tile(lp(get('walla'), 120, 3500), 1)[int(4 * SR):int(18 * SR)], .5)] + [(t, get('f_warcry')[int(r.uniform(0, 3) * SR):][:int(4 * SR)] * np.hanning(int(4 * SR)), r.uniform(.25, .45)) for t in np.arange(0, 11, 2.4)] + [(r.uniform(0, 13), get('f_clash') * r.uniform(.5, 1), r.uniform(.25, .6)) for _ in range(20)] + [(r.uniform(0, 13), clink(r.uniform(1500, 2600), .12, .5), r.uniform(.1, .25)) for _ in range(26)] + [(r.uniform(0, 13), lp(get('hit'), 60, 900)[:int(.5 * SR)], r.uniform(.2, .45)) for _ in range(18)] + [(5.2, get('f_neigh'), .3), (11., get('f_neigh'), .25)])
save('sw_battle', room(y, .6, .2))

# heavy moments: wet splash on the lens, blade through air, a blow
t = np.arange(int(1.1 * SR)) / SR; wet = lp(get('splash'), 250, 3800)[:len(t)]; wet = np.r_[wet, np.zeros(len(t) - len(wet))]
save('splat', room(lay(1.1, [(0, bp(int(.16 * SR), 300, 3200) * np.exp(-np.arange(int(.16 * SR)) / SR / .035), 1.0), (0, np.sin(2 * np.pi * 78 * t * (1 - .25 * t)) * np.exp(-t / .09), .9), (.03, wet * np.exp(-t / .30), .8)] + [(.12 + .07 * i + r.uniform(0, .05), bp(int(.05 * SR), 700, 3600) * np.exp(-np.arange(int(.05 * SR)) / SR / .012), r.uniform(.12, .3)) for i in range(9)]), .4, .15))
n = int(.30 * SR); w = np.arange(n) / n; save('slash', room(lay(1., [(0, bp(n, 1800, 8000) * np.sin(np.pi * w) ** 2, .45), (.09, clink(2500, .22, .8, .7), .55), (.10, bp(int(.12 * SR), 400, 2600) * np.exp(-np.arange(int(.12 * SR)) / SR / .03), .5)]), .5, .2))
save('blowhit', room(lay(.9, [(0, np.sin(2 * np.pi * 62 * t * (1 - .2 * t)) * np.exp(-t / .14), 1.), (0, lp(get('hit'), 40, 1500)[:int(.6 * SR)], .7), (0, bp(int(.06 * SR), 200, 1500) * np.exp(-np.arange(int(.06 * SR)) / SR / .015), .5)]), .5, .2))
# video 53: pearls, lute, candle, rain
def pluck(f, d=2.2, br=.5):
    n = int(d * SR); p = int(SR / f); b = r.uniform(-1, 1, p); b = np.convolve(np.r_[b, b], np.ones(3) / 3, 'same')[:p]; y = np.zeros(n)
    for i in range(0, n, p): y[i:i + p] = b[:len(y[i:i + p])]; b = .996 * ((1 - br * .5) * b + br * .5 * np.roll(b, 1))
    return y * np.exp(-np.arange(n) / SR / .9)
bead = lambda f=2900, g=.05: clink(f, g, .35, .4)
save('pearl', room(lay(1.3, [(0, bead(2700, .06), 1.), (.21, bead(2850), .6), (.36, bead(2760), .4), (.46, bead(2920), .28), (.53, bead(2800), .2), (.58, bead(2850), .13)]), .7, .25))
save('pearl_snap', room(lay(1.5, [(0, bp(int(.05 * SR), 1500, 7000) * np.exp(-np.arange(int(.05 * SR)) / SR / .010), .8), (0, pluck(392, .5), .5), (.16, bead(2600, .07), 1.), (.38, bead(2750), .65), (.53, bead(2820), .42), (.64, bead(2700), .28), (.72, bead(2900), .18)]), .8, .3))
save('lute', room(lay(2.6, [(0, pluck(196), .8), (.10, pluck(293.7), .7), (.20, pluck(392), .7), (.55, pluck(349.2), .6), (.9, pluck(293.7), .7)]), .8, .25))
save('lute_snap', room(lay(1.6, [(0, bp(int(.06 * SR), 900, 6500) * np.exp(-np.arange(int(.06 * SR)) / SR / .012), 1.), (0, pluck(147, 1.4, .3), .8), (.02, pluck(233, 1.2, .3), .5), (.05, pluck(311, 1., .3), .4)]), .7, .3))
n = int(1.6 * SR); u = np.arange(n) / SR; save('fizz', bp(n, 1800, 9000) * np.minimum(1, u / .01) * np.exp(-u / .38) + .35 * bp(n, 200, 900) * np.exp(-u / .12))
n = int(2.2 * SR); u = np.arange(n) / SR; save('rain_hit', (bp(n, 900, 7000) + .5 * bp(n, 200, 900)) * np.minimum(1, u / .5) * np.exp(-np.maximum(0, u - 1.2) / .5))

# hero effects (Hassan, 30 Dec 2026): real recordings (Epidemic Sound), loud enough to be heard over everything
def rec(p): a, s = sf.read(p, always_2d=True); a = a.mean(1); return np.interp(np.arange(int(len(a) * SR / s)) * s / SR, np.arange(len(a)), a)
import os
_DL = '/home/claude/v54/sfxdl/'
if os.path.exists(_DL + 'splash1.wav'):
    c_ = lambda a, b, y, fo=.08: (lambda z: z * np.r_[np.ones(len(z) - int(fo * SR)), np.linspace(1, 0, int(fo * SR))])(y[int(a * SR):int(b * SR)].copy()); nz = lambda y: y / np.abs(y).max()
    s1, s2, rp = nz(rec(_DL + 'splash1.wav')), nz(rec(_DL + 'splash2.wav')), nz(rec(_DL + 'rip.wav')); thud = lambda f, d: (lambda t: np.sin(2 * np.pi * f * t * (1 - .25 * t)) * np.exp(-t / d))(np.arange(int(.6 * SR)) / SR)
    o2 = int(np.argmax(np.abs(s2) > .15)); s2 = s2[max(0, o2 - 200):]
    save('blood', lay(2.2, [(0, c_(0, .9, s2), 1.), (.02, c_(3.50, 4.3, s1), .8), (.10, c_(1.1, 2.6, s1, .4), .75), (0, thud(70, .10), .5)]))
    save('mud', lay(1.6, [(0, lp(c_(0, .9, s2), 30, 2600), 1.), (.04, lp(get('splash'), 80, 3000), .8), (0, thud(55, .16), .9)]))
    save('inkspl', lay(1.9, [(0, c_(3.50, 4.3, s1), .9), (.05, lp(get('splash'), 150, 6000), .7), (.25, c_(1.5, 2.6, s1, .5), .45)]))
    save('riphero', lay(1.6, [(0, c_(1.95, 3.35, rp, .15), 1.), (0, c_(.25, .5, rp), .8), (1.15, thud(60, .12), .7)]))
    f_ = nz(get('f_fire')); n = int(1.9 * SR); w = np.arange(n) / n; save('burnhero', lay(1.9, [(0, nz(bp(n, 120, 1400) * np.minimum(1, w / .12) * np.exp(-w * 2.6)), 1.), (0, c_(1.05, 2.9, f_, .5), .8), (.0, thud(48, .3), .5)]))
    save('freeze', lay(2., [(0, c_(.05, 1.6, nz(get('ice')), .6), .9), (.15, clink(3100, .5, 1.4), .25), (.5, clink(3900, .4, 1.2), .18)]))
    save('shatter', lay(2., [(0, nz(get('f_glass')), 1.), (.03, c_(0, 1.2, nz(get('glass')), .4), .8), (.12, clink(2700, .3), .3), (.3, clink(3600, .25), .22), (.46, clink(3150, .2), .15), (0, thud(65, .12), .5)]))
    save('goldhero', room(lay(2.4, [(.0 + .055 * i, clink(f, .55, 1.6), .5 - .02 * i) for i, f in enumerate((1047, 1319, 1568, 2093, 2637, 3136))] + [(0, thud(82, .35), .7)]), .9, .35))

# video 54, Attila: real recordings (Epidemic Sound) and small synthesis
if os.path.exists(_DL + 'splinter.wav'):
    g_ = lambda k: nz(rec(_DL + k + '.wav')); cu = lambda y, a, b, fo=.06: c_(a, min(b, len(y) / SR - .01), y, fo); fi_ = lambda y, f=.01: y * np.minimum(1, np.arange(len(y)) / (f * SR))
    y = g_('cloth'); save('cloth', cu(y, 0, 1.25, .2)); y = g_('door_creak'); save('door_creak', cu(y, 2.7, 5.4, .3)); y = g_('knock'); save('knock', cu(y, 0, 2.0, .15)); y = g_('pour'); save('pour', fi_(cu(y, 2.2, 5.0, .3), .1))
    y = g_('splinter'); sp_ = [cu(y, a, a + .75, .1) for a in (0., .98, 2.24, 3.98)]; pk_ = lambda z: z / np.abs(z).max(); save('splinter', lay(1.7, [(0, pk_(sp_[0]), 1.), (.02, pk_(sp_[1]), .9), (.05, pk_(sp_[2]), .7), (.22, pk_(sp_[3]), .4), (.45, pk_(cu(y, 6.0, 6.8, .3)), .25), (0, thud(58, .16), .9), (0, nz(get('door'))[:int(.6 * SR)], .5)]))
    save('bowsnap', lay(1.4, [(0, pk_(sp_[0]), 1.), (.01, nz(get('lute_snap')), .6), (0, thud(90, .05), .5)]))
    y = g_('arrows'); ah = [pk_(cu(y, a - .40, a + .40, .1)) for a in (.80, 2.80, 4.60, 6.70, 8.60)]; save('arrowstorm', lay(2.6, [(r.uniform(0, 1.25), ah[i % 5] * r.uniform(.5, 1.), 1.) for i in range(16)] + [(0., ah[0], 1.), (.1, nz(get('whoosh2')), .3)]))
    y = g_('stonecrack'); save('stonehit', lay(2.0, [(0, pk_(cu(y, 0, .9, .2)), 1.), (.10, pk_(cu(y, 1.95, 2.9, .2)), .6), (.45, pk_(cu(y, 5.2, 6.0, .3)), .35), (0, thud(52, .2), .8)]))
    s2_ = nz(get('splash')); save('winewash', lay(2.2, [(0, lp(c_(0, .9, s2), 60, 4500), 1.), (.05, lp(s2_, 60, 2500), .8), (.5, cu(g_('pour'), 3.6, 5.0, .4), .5), (0, thud(60, .2), .5)]))
    n = int(2.6 * SR); u = np.arange(n) / SR; save('liquid', nz(lp(bp(n, 60, 700) * (.5 + .5 * np.sin(2 * np.pi * 3.1 * u + 2 * np.sin(2 * np.pi * .7 * u))) + .5 * bp(n, 300, 1600) * (np.sin(2 * np.pi * 7.3 * u + 3 * np.sin(5 * u)) > .55), 40, 1800)) * np.minimum(1, u / .15) * np.minimum(1, (2.6 - u) / .5) + .35 * np.r_[cu(g_('pour'), 2.4, 4.9, .3), np.zeros(n)][:n])
    save('drip', room(lay(1.3, [(0, (lambda q: np.sin(2 * np.pi * (900 * q + 2600 * q * q)) * np.exp(-q / .035))(np.arange(int(.25 * SR)) / SR), 1.), (.72, (lambda q: np.sin(2 * np.pi * (760 * q + 2300 * q * q)) * np.exp(-q / .03))(np.arange(int(.25 * SR)) / SR), .6)]), .9, .5))
    save('cup', room(lay(.9, [(0, bp(int(.05 * SR), 500, 2600) * np.exp(-np.arange(int(.05 * SR)) / SR / .012), .8), (0, clink(310, .05, .4, .3), .9), (.13, clink(290, .04, .4, .3), .35)]), .5, .25))
    n = int(2.4 * SR); u = np.arange(n) / SR; save('goldhum', sum(a * np.sin(2 * np.pi * f * u + 2 * np.sin(2 * np.pi * .8 * u)) for f, a in ((262, .6), (393, .5), (524, .4), (786, .25), (1048, .15))) * np.sin(np.pi * u / 2.4) ** 1.2)
    n = int(1.2 * SR); u = np.arange(n) / SR; save('scrape', bp(n, 500, 3600) * np.sin(np.pi * u / 1.2) ** .7 * (.6 + .4 * np.sin(2 * np.pi * 37 * u) * np.sin(2 * np.pi * 5 * u)))
    w_ = nz(get('f_warcry')); save('roar', lay(3., [(0, lp(w_, 90, 3200)[:int(3 * SR)] * np.minimum(1, np.arange(min(len(w_), int(3 * SR))) / (.2 * SR)), 1.), (0, nz(get('cheer'))[:int(3 * SR)], .5)]))
    save('birds', nz(get('crows'))[:int(2.6 * SR)].copy())
