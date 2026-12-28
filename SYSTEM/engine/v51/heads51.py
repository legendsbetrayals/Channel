"""Corrected narration edges: soft first sounds restored in the quiet lead-in, bled or breathy ends faded. Line lengths and the timeline never change."""
import json, shutil, sys, numpy as np, soundfile as sf
exec(open('/home/claude/v51/code/al.py').read().split("if __name__")[0]); SRC = '/tmp/voice_before/'; H = {}
st = lambda p: sf.read(p, dtype='float32', always_2d=True)[0]
def shift(l, pos):      # sample in new = sample in old + return value
    o, n = rd(SRC + l + '.wav'), rd(f'/tmp/nv/{l}.wav'); k, c, g = lag(n, o[pos:pos + 38400], pos); assert c > .999 and abs(g - 1) < .01, (l, c, g); return k - pos
for l in 'L011 L015 L022 L023 L046 V06 L055 V05 L064 L066 L091'.split():
    d = shift(l, 14400); assert d > 0; n = st(f'/tmp/nv/{l}.wav'); o = st(SRC + l + '.wav'); m = 1200      # 25 ms of the line's own first samples, where the old fade-in was, come from the new file too
    h = n[:d + m]; w = o.copy(); w[:m] = 0; r = np.linspace(0, 1, 240)[:, None]; w[m:m + 240] *= r; h = np.concatenate([h, n[d + m:d + m + 240] * (1 - r)])
    H[l] = d / 48000; sf.write(f'{V}voice_head/{l}.wav', np.repeat(h, 2, 1) if h.shape[1] < o.shape[1] else h, 48000, subtype='FLOAT'); sf.write(f'{V}voice/{l}.wav', w, 48000, subtype='PCM_16')
for l in ('L008', 'L060', 'L101'):      # start of the second piece
    a = A[l]['pieces']; o = st(SRC + l + '.wav'); n = st(f'/tmp/nv/{l}.wav'); j = int((a[0][1] - a[0][0] + .25) * 48000); d = shift(l, j + 9600); z = np.abs(o).max(1); q = j
    while z[q - 480:q].max() > 0: q -= 1      # end of the digital silence between the pieces
    p = q
    while p > 0 and z[p - 480:p].max() == 0: p -= 480
    seg = n[p + d:q + 4800 + d].copy(); zz = np.abs(n[p + d:q + d]).max(1); s = np.flatnonzero(zz == 0); seg[:s[0] if len(s) else 0] = 0; o[p:q + 4800] = seg; sf.write(f'{V}voice/{l}.wav', o, 48000, subtype='PCM_16'); print(l, 'silence %.3f-%.3f filled' % (p / 48000, q / 48000))
for l in ('V07', 'L039'):      # sound after the corrected end
    o = st(SRC + l + '.wav'); e = len(st(f'/tmp/nv/{l}.wav')) - shift(l, 14400); f = 1920; o[e - f:e] *= np.linspace(1, 0, f)[:, None]; print(l, 'cut tail', (len(o) - e) / 48000, 'level', round(db(o[e:]) - np.percentile(env(o.mean(1)), 90)) if len(o) > e else ''); o[e:] = 0; sf.write(f'{V}voice/{l}.wav', o, 48000, subtype='PCM_16')
json.dump(H, open(V + 'voice_head/heads.json', 'w')); print(H)
