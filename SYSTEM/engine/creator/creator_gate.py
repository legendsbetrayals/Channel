"""Creator gate: every correction Hassan gave on Video 52 (29 Dec 2026) as a measured, must-pass test. Used by the gate script of EVERY video.
   from creator_gate import check; check(rule, final=..., tl=timeline, txt={line: script words}, heard={line: [words heard in the final file]}, raw=fn(line)->16 kHz recording, voice=16 kHz voice stem, cfg=...)
cfg (written new for each video, every name in the script must be sorted into one of the lists, or the gate fails):
   people  {spoken word: name on the card}      each needs an intro card (event person:<name>) or, for a writer who is only quoted, tags=[...]
   tags    {spoken word: why a tag is enough}
   places  {spoken word: [words that count as its caption or map label]}
   other   capitalised words that are neither (sentence starts are found by themselves)
   nocap   {(line, place): reason}              calm {line: reason} for a kill word that is not a killing
   quotes  lines spoken by a character          still_ok = clips checked by eye: no face talking
   quiet   [(first line, last line)] of the big scenes, which carry no labels
   echo    {line+line: reason} a name repeated on purpose by the script          heard_ok {line: what a second listening showed}
   boxes   end screen boxes (x, y, w, h) in 2560x1440
   video   number of the video; from 54 on also: signature = {name: how the object carries the viewer}, fx_stem and voice_stem = paths of the two sound stems"""
import re, subprocess, difflib, numpy as np, cv2
HEAVY = r"\b(kill(?!s? each)\w*|blood\w*|crucif\w*|stab\w*|slaughter\w*|cut down|beaten to death|execut\w*|murder\w*|behead\w*|massacre\w*|hanged|shot dead|died there)\b"
nz = lambda w: re.sub('[^a-z0-9]', '', w.lower().replace("'s", ''))
def pick(F, t):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', F, '-frames:v', '1', '-vf', 'scale=2560:1440', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(1440, 2560, 3)
def doubles(w):
    """'and and', 'at the at the'"""
    return [' '.join(w[i:i + n]) for n in (1, 2, 3) for i in range(len(w) - 2 * n + 1) if w[i:i + n] == w[i + n:i + 2 * n]]
def check(rule, final, tl, txt, heard, raw, voice, cfg, SR=16000):
    EV, LN, S, T = tl['events'], tl['lines'], tl['segs'], tl['total']; order = sorted((l for l in txt if l in LN), key=lambda l: LN[l][0]); own = [l for l in order if l not in cfg['quotes']]
    say = {l: [nz(w) for w in txt[l].split() if nz(w)] for l in order}; ear = {l: [nz(w) for w in heard[l] if nz(w)] for l in order}
    # C01 the voice is his recording, not an effect: the voice in the mix still follows the waveform of the raw take (pitch change, drive or room destroy that)
    sc = {}
    for l in own:
        a = raw(l).astype(np.float64); p = [x for x in tl['speech'] if x['id'] == l and not x.get('clap')]; x = max(p, key=lambda q: q['e'] - q['s']); i = int(x['t'] * SR); b = voice[max(0, i - 800):i + int((x['e'] - x['s']) * SR) + 800].astype(np.float64); a = a[int(x['s'] * SR):int(x['e'] * SR)]; c = []
        for k in range(0, len(a) - 1600, 1600):
            u = a[k:k + 1600]
            if u.std() < a.std() * .5: continue
            v = b[k:k + 1600 + 1600]
            if len(v) < 3200: continue
            q = np.correlate(v, u, 'valid'); e = np.sqrt(np.convolve(v ** 2, np.ones(1600), 'valid') * (u ** 2).sum()) + 1e-9; c.append(float((q / e).max()))
        if c: sc[l] = round(float(np.median(c)), 2)
    lo = {l: v for l, v in sc.items() if v < .80}; rule('C01', 'Clean voice: his own recording, no film effect, pitch change or echo', tl.get('voice_mode') == 'clean' and not lo, f'mode {tl.get("voice_mode")}; match with the raw recording: median {np.median(list(sc.values())):.2f}, lowest {min(sc.values())}; under 0.80: {lo}')
    # C02 no word said twice, inside a line or across two lines
    d = [(l, x) for l in order for x in doubles(ear[l]) if x not in doubles(say[l])]
    for a, b in zip(order, order[1:]):
        if a in cfg['quotes'] or b in cfg['quotes']: continue
        A, B = ear[a], ear[b]
        for n in (1, 2, 3):
            if len(A) >= n and A[-n:] == B[:n]: d.append((a + '+' + b, ' '.join(B[:n])))
        big = {nz(w) for w in txt[a].split()[-3:] if w[0].isupper()} & {nz(w) for w in txt[b].split()[:7] if w[0].isupper()} & (set(map(nz, cfg['places'])))
        d += [(a + '+' + b, w) for w in big if a + '+' + b not in cfg.get('echo', {})]
    rule('C02', 'No word or place said twice in a row, inside a line or across two lines', not d, f'{len(order)} lines heard in the final file; doubled: {d}; meant that way: {cfg.get("echo", {})}')
    # C03 word by word: nothing extra, nothing missing (small mishearings are listed, not hidden)
    ex = []
    for l in order:
        s, h = say[l], ear[l]
        for t, a, b, c_, e in difflib.SequenceMatcher(None, s, h, False).get_opcodes():
            x, z = ''.join(s[a:b]), ''.join(h[c_:e])
            if t == 'insert' and len(z) > 2 or t == 'delete' and len(x) > 3 or t == 'replace' and difflib.SequenceMatcher(None, x, z).ratio() < .34: ex.append((l, ' '.join(s[a:b]), ' '.join(h[c_:e])))
    # a word heard only in the finished mix is music, not voice: the clean voice track alone is listened to again and has to be perfect
    mix = {}
    if any(x[0] not in cfg.get('heard_ok', {}) for x in ex):
        import zt
        for l in {x[0] for x in ex} - set(cfg.get('heard_ok', {})):
            t0, t1 = LN[l]; q = voice[max(0, int((t0 - .15) * SR)):int((t1 + .12) * SR)]; z = np.zeros(6400, np.float32); h = [nz(w) for _, w in zt.words(np.r_[z, q / (np.abs(q).max() + 1e-6) * .6, z].astype(np.float32), off=-.4) if nz(w)]
            if len(h) <= len(say[l]) + 1 and not any(t == 'insert' and len(''.join(h[c_:e])) > 2 or t == 'delete' and len(''.join(say[l][a:b])) > 3 or t == 'replace' and difflib.SequenceMatcher(None, ''.join(say[l][a:b]), ''.join(h[c_:e])).ratio() < .34 for t, a, b, c_, e in difflib.SequenceMatcher(None, say[l], h, False).get_opcodes()): mix[l] = 'heard in the music only; the voice alone has no extra and no lost word'
    un = [x for x in ex if x[0] not in cfg.get('heard_ok', {}) and x[0] not in mix]; rule('C03', 'Word by word against the script: no extra word, no lost word', not un, f'open: {un}; listened to and explained: {dict(cfg.get("heard_ok", {}), **mix)}')
    # C04 / C05 names: every capitalised word of the script is a person, a place, or listed as neither
    know = {nz(w) for k in ('people', 'tags', 'places') for n in cfg[k] for w in n.split()} | {nz(w) for w in cfg['other']}; odd = []; first = {}
    for l in order:
        W = re.findall(r"[A-Za-z'-]+|[.?!:,]", txt[l])
        for i, w in enumerate(W):
            if w[0].isupper() and w != 'I' and i and W[i - 1] not in '.?!:' and nz(w) not in know: odd.append((l, w))
        for n in list(cfg['people']) + list(cfg['tags']) + list(cfg['places']):
            if re.search(r'\b' + re.escape(n) + r'\b', txt[l]): first.setdefault(n, []).append(l)
    P = [(e['kind'][7:].lower(), e['t']) for e in EV if e['kind'].startswith('person:')]; miss = []
    for n, card in cfg['people'].items():
        t = [q for k, q in P if card.lower() in k]; f = [LN[l][0] + (LN[l][1] - LN[l][0]) * txt[l].index(n) / len(txt[l]) for l in first.get(n, []) if LN[l][0] > cfg.get('hook', 55)]
        if not t: miss.append((n, 'no intro card'))
        elif f and min(t) > f[0] + 6: miss.append((n, f'card at {min(t):.0f}s, first named at {f[0]:.0f}s'))
    rule('C04', 'Intro card with a picture for every character at the first mention, story-tellers included', not miss and not odd, f'cards: {[(k, round(q)) for k, q in P]}; a tag is enough for {cfg["tags"]}; missing {miss}; names nobody sorted: {odd}')
    C = [(e['kind'].split(':', 1)[1].lower(), e['t']) for e in EV if e['kind'].split(':')[0] in ('place', 'label', 'pin', 'region', 'chapter_text', 'mark', 'tag') and ':' in e['kind']]; gone = []
    for n, k in cfg['places'].items():
        for l in first.get(n, []):
            if (l, n) in cfg['nocap'] or l in cfg['quotes']: continue
            if not any(any(q in c for q in k) and LN[l][0] - 60 < t < LN[l][1] + 3 for c, t in C): gone.append((l, n))
    rule('C05', 'Every place and country named has its caption or map label on screen', not gone, f'{sum(e["kind"].startswith("place:") for e in EV)} place captions; without one: {gone}; decided: {cfg["nocap"]}')
    # C06 heavy moments
    fx = [(e['kind'], e['t'], e.get('sfx')) for e in EV if e['kind'].startswith('fx:')]; dry = []
    for l in order:
        if re.search(HEAVY, txt[l], re.I) and l not in cfg['calm'] and not {'fx:red', 'fx:blood', 'fx:slash'} & {k for k, t, _ in fx if LN[l][0] - .5 <= t <= LN[l][1] + .5}: dry.append(l)
    kinds = {k for k, _, _ in fx}; rule('C06', 'Killing and other heavy moments hit: red screen, blood splash or slash, each with its sound', not dry and {'fx:red', 'fx:blood'} <= kinds and all(s for _, _, s in fx), f'{len(fx)} effects ({", ".join(sorted(kinds))}), silent {sum(not s for _, _, s in fx)}; heavy lines without one: {dry}; decided: {cfg["calm"]}')
    # C07 no talking face under a character voice
    q = [(s['lid'], s['n'], s['kind']) for s in S if s['lid'] in cfg['quotes'] and s['t0'] < T - 15]; tk = [x for x in q if x[2] not in ('Still', 'Arch', 'Doc') and x[1] not in cfg['still_ok']]
    rule('C07', 'Under a character voice: a cinematic picture, never a talking mouth', not tk and len(q) > 0, f'shots {q}; may show a talking face: {tk}')
    # C08 empty end screen boxes
    f = pick(final, T - 5); dv = [round(float(cv2.cvtColor(f[y + h // 8:y + h - h // 8, x + w // 12:x + w - w // 12], cv2.COLOR_BGR2GRAY).astype(float).std()), 1) for x, y, w, h in cfg['boxes']]
    rule('C08', 'End screen boxes are empty (the videos are chosen on YouTube)', max(dv) < 14, f'detail inside the boxes {dv} (a thumbnail measures 40 or more)')
    # C09 captions all the way
    ct = sorted([0.] + [e['t'] for e in EV if e['kind'].split(':')[0] in ('text', 'keyword', 'place', 'person', 'label', 'face_caption', 'tag', 'kicker', 'map_kicker', 'chapter_text', 'counter', 'person_chip', 'said', 'fact', 'text_in', 'title', 'mark')] + [T - 15]); g = max((b - a, a) for a, b in zip(ct, ct[1:]))
    rule('C09', 'Words on screen all the way through: never more than 15 s without a caption, name or label (a big scene up to 32 s)', g[0] <= 32 and sum(b - a > 15 and not any(LN[u][0] - 4 < b and a < LN[v][1] for u, v in cfg.get('quiet', [])) for a, b in zip(ct, ct[1:])) <= 2, f'{len(ct)} caption moments, longest wait {g[0]:.1f}s at {g[1]:.0f}s; waits over 15 s: {[(round(a), round(b - a)) for a, b in zip(ct, ct[1:]) if b - a > 15]}')
    # C13 signature scenes (Hassan, 30 Dec 2026, from Video 54 on): see SYSTEM/SIGNATURE-SCENES.md
    if cfg.get('video', 0) >= 54: signature(rule, final, tl, cfg)
    else: print('C13 signature scenes: from Video 54 on (cfg video =', cfg.get('video'), ')')
def jumps(final, t0, d, skip=()):
    """how far one frame is from the next inside a move: a cut stands out, a camera move does not. returns the largest jump against the typical one, and its size"""
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0 + .12:.3f}', '-i', final, '-t', f'{d - .24:.3f}', '-vf', 'scale=96:54,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout; f = np.frombuffer(p, np.uint8).reshape(-1, 54, 96).astype(np.float32); q = np.abs(np.diff(f, axis=0)).mean((1, 2)); near = np.array([np.median(np.delete(q[max(0, i - 5):i + 6], min(i, 5))) for i in range(len(q))]); k = q / (near + 1.)      # a cut is one frame that differs from the frames right around it; a fast smooth move is not
    for x in skip: k[[i for i in range(len(k)) if x - .07 <= t0 + .12 + (i + 1) / 30 <= x + .5]] = 0      # the first half second of a full-screen effect (splash, shake) is no cut
    i = int(np.argmax(k)); return float(k[i]), float(q[i])
def signature(rule, final, tl, cfg, need=5):
    import json, os, soundfile as sf
    book = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'signature_used.json'); used = {k: v for k, v in json.load(open(book)).items() if v != cfg['video']}
    EV, S, END = tl['events'], tl['segs'], tl['total'] - 15; bad, got = [], []; a, sr = sf.read(cfg['fx_stem']); v, _ = sf.read(cfg['voice_stem']); rms = lambda x: float(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)); V = rms(v[np.abs(v).max(1) > .02]); w = sr // 10
    for e in sorted((e for e in EV if e['kind'].startswith('sig:')), key=lambda e: e['t']):
        n = e['kind'][4:]; s = min((s for s in S if s['t0'] - .05 <= e['t'] < s['t0'] + s['dur']), key=lambda s: abs(s['t0'] - e['t'])); t0, d = s['t0'], s['dur']; q = [x for x in EV if t0 - .05 <= x['t'] < t0 + d and x['kind'].startswith(('sig:', 'sigev:'))]
        lev = [max(rms(a[int(x['t'] * sr) + j * w:int(x['t'] * sr) + (j + 1) * w]) for j in range(6)) - V for x in q]; j, size = jumps(final, t0, d, [x['t'] for x in EV if x['kind'].startswith(('fx:', 'hero:')) and t0 - .1 < x['t'] < t0 + d]); why = []
        if not 3 <= d <= 15: why.append(f'{d:.1f} s long, 3 to 15 allowed')
        if len({x['sfx'] for x in q}) < 3: why.append('fewer than three different sounds of its own')
        if min(lev) < -24: why.append(f'a sound nobody hears ({min(lev):.0f} dB against the voice)')
        if j > 4 and size > 6: why.append(f'a cut inside (jump {j:.1f})')
        if not cfg.get('signature', {}).get(n): why.append('its idea is not written down')
        if n in used: why.append(f'already used in Video {used[n]}')
        got.append((n, round(t0), round(d, 1), round(min(lev)), round(j, 1))); bad += [(n, x) for x in why]
    names, t = [g[0] for g in got], [g[1] for g in got]; miss = []
    if len(names) < need: miss.append(f'{len(names)} scenes, {need} needed')
    if len(set(names)) < len(names): miss.append('one is used twice')
    if not t or t[0] > 40: miss.append('none in the opening (first 40 s)')
    if any(b - c < 45 for c, b in zip(t, t[1:])): miss.append('two closer than 45 s')
    if [k for k in range(4) if not any(END * k / 4 <= x < END * (k + 1) / 4 for x in t)]: miss.append('a quarter of the video has none')
    rule('C13', 'Signature scenes: at least five, one in the opening, one in every quarter, each new for this video, without a cut and with its own sounds', not bad and not miss, f'(name, second, length, quietest sound, largest jump): {got}; missing: {miss}; wrong: {bad}')
