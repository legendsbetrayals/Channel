"""v4 mix: voice (character lines with room), cinematic music per 7.5a, an SFX on every element and in-scene action (panned)."""
import sys, json, re, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/v43/pilot/maps'); sys.path.insert(0, '/home/claude/v43/pilot')
import m_campaign as C, m_leipzig as LZ, m_extra as X
PI = '/home/claude/v43/pilot/'; B = PI + 'build/'; E = '/home/claude/v43/eng/sfx/'; E4 = PI + 'sfx4/'; M4 = PI + 'music4/'
SR = 48000
V, _ = sf.read(B + 'voice_v4.wav'); V = V.astype(np.float32); N = len(V); DUR = N / SR
T4 = json.load(open(B + 'timeline4.json')); EV = {e['id']: e for e in T4['events']}; VO = T4['voices']
SH = json.load(open(B + 'shots4.json')); FIRST = {}
for s in SH: FIRST.setdefault(s['id'], s)
OLDEV = {e['id']: e for e in json.load(open(B + 'timeline.json'))}; OLDSH = json.load(open(B + 'shots.json'))
LOG = []
_c = {}
def load(name):
    p = (E4 + name) if not name.startswith('/') and __import__('os').path.exists(E4 + name) else (name if name.startswith('/') else E + name)
    if p not in _c:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-ar', str(SR), '-ac', '2', '/tmp/_m.wav']); _c[p] = sf.read('/tmp/_m.wav')[0].astype(np.float32)
    return _c[p]
sfx = np.zeros((N, 2), np.float32)
def add(name, t, g, dur=None, fade=0.25, off=0.0, pan=0.0, why=''):
    if t is None or t >= DUR: return
    a = load(name)[int(off * SR):]
    if dur: a = a[:int(dur * SR)].copy(); fl = min(len(a), int(fade * SR)); a[-fl:] *= np.linspace(1, 0, fl)[:, None]
    if pan: a = a * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
    i = int(max(0, t) * SR); n = min(len(a), N - i)
    if n > 0: sfx[i:i + n] += a[:n] * g; LOG.append((round(t, 2), name, why))
def wt(eid, w, n=0):
    hits = [x['s'] for x in EV[eid].get('words', []) if re.sub(r"[^a-z0-9']", '', x['w'].lower()).startswith(w.lower())]
    return hits[n] if len(hits) > n else None
def smooth(x, sec):
    k = max(1, int(sec * SR / 100)); xs = x[::100]; ker = np.ones(k) / k
    y = np.convolve(xs, ker, mode='same'); return np.interp(np.arange(len(x)), np.arange(len(xs)) * 100, y)

# ---------- character voices get a room (3.9) ----------
rs = np.random.RandomState(4); L_ = int(0.9 * SR); ir = rs.randn(L_).astype(np.float32) * np.exp(-np.arange(L_) / (0.22 * SR)); ir[:int(0.02 * SR)] = 0; ir /= np.abs(ir).sum() / 3
for v in VO:
    i0, i1 = int((v['a0'] - 0.05) * SR), int((v['a1'] + 0.8) * SR); seg = V[i0:i1].copy()
    wet = np.convolve(seg, ir)[:len(seg)]; V[i0:i1] = seg + 0.22 * wet
    add('hit.wav', v['a0'] - 0.05, 0.16, why='voice in'); add('subdrop.wav', v['a0'] - 0.05, 0.18, why='voice in')

# ---------- in-scene action / ambience from the scene plan ----------
KEY = [('wind', 'f_wind.wav', 'amb', 0.10), ('drum', 'f_drum.wav', 'amb', 0.07), ('footstep', 'steps.wav', 'one', 0.30), ('boot', 'steps.wav', 'one', 0.30),
       ('door', 'door.wav', 'one', 0.25), ('crowd', 'walla.wav', 'amb', 0.10), ('murmur', 'walla.wav', 'amb', 0.08), ('court', 'walla.wav', 'amb', 0.07),
       ('cheer', 'cheer.wav', 'amb', 0.22), ('bells', 'bells.wav', 'amb', 0.12), ('organ', 'bells.wav', 'amb', 0.08), ('choir', 'bells.wav', 'amb', 0.06),
       ('coin', 'coins.wav', 'one', 0.35), ('hooves', 'gallop.wav', 'one', 0.16), ('horse', 'gallop.wav', 'one', 0.15), ('cannon', 'cannon.wav', 'one', 0.35),
       ('battle', 'f_battle.wav', 'amb', 0.12), ('volley', 'f_volley.wav', 'one', 0.16), ('musket', 'f_volley.wav', 'one', 0.12), ('ice', 'ice.wav', 'one', 0.30),
       ('splash', 'splash.wav', 'one', 0.40), ('glass', 'glass.wav', 'one', 0.25), ('clink', 'glass.wav', 'one', 0.25), ('heartbeat', 'heart.wav', 'amb', 0.30),
       ('quill', 'quill.wav', 'amb', 0.22), ('paper', 'f_paper.wav', 'one', 0.35), ('stamp', 'f_stamp.wav', 'one', 0.40), ('sea', 'waves.wav', 'amb', 0.16),
       ('waves', 'waves.wav', 'amb', 0.16), ('gavel', 'gavel.wav', 'one', 0.45), ('cage', 'cage.wav', 'one', 0.35), ('clang', 'cage.wav', 'one', 0.35),
       ('chess', 'chess.wav', 'one', 0.35), ('fire', 'f_fire.wav', 'amb', 0.10), ('candle', 'f_fire.wav', 'amb', 0.06), ('flame', 'f_fire.wav', 'amb', 0.06),
       ('whisper', 'walla.wav', 'amb', 0.05), ('tavern', 'walla.wav', 'amb', 0.08), ('inn ', 'walla.wav', 'amb', 0.07), ('clock', 'click.wav', 'tick', 0.12),
       ('tick', 'click.wav', 'tick', 0.12), ('flag', 'flag.wav', 'amb', 0.14), ('crows', 'crows.wav', 'amb', 0.12), ('march', 'f_drum.wav', 'amb', 0.08),
       ('shout', 'f_warcry.wav', 'one', 0.16), ('slam', 'f_slam.wav', 'one', 0.35), ('hammer', 'f_clash.wav', 'one', 0.12), ('breath', 'heart.wav', 'amb', 0.18),
       ('leather', 'f_paper.wav', 'one', 0.20), ('camp', 'f_fire.wav', 'amb', 0.08), ('sick', 'heart.wav', 'amb', 0.15), ('wagons', 'f_horses.wav', 'amb', 0.06)]
BATTLE_OK = {'OPEN', 'TRAILER', 'L025', 'L028', 'L030', 'L035', 'L074', 'L075', 'L076', 'L077', 'L078', 'L083', 'L084'}
def scene_sounds(s):
    txt = (s['sfx'] + ' ' + s['note']).lower(); v0, v1 = s['v0'], s['v1']; L = v1 - v0; used = set()
    for k, f, kind, g in KEY:
        if k not in txt or f in used: continue
        if f in ('f_battle.wav', 'f_volley.wav', 'cannon.wav') and s['id'] not in BATTLE_OK: continue  # no gunfire at the palace (ledger)
        used.add(f)
        if kind == 'amb': add(f, v0, g, dur=L + 0.3, fade=min(0.6, L / 3), why=f'{s["id"]} {k}')
        elif kind == 'tick':
            for q in range(int(L)): add(f, v0 + 0.3 + q, g, why=f'{s["id"]} tick')
        else: add(f, v0 + min(0.35, L / 4), g, why=f'{s["id"]} {k}')
    return used
for j, s in enumerate(SH):
    if s['typ'] in ('C', 'S') or (s['typ'] == 'V'):
        u = scene_sounds(s)
        if not u and s['typ'] in ('C', 'S'): add('swish.wav', s['v0'] - 0.05, 0.08, why=f'{s["id"]} cut')  # every cut has at least a whisper of movement
    if s.get('trailer'): add('whoosh1.wav', s['v0'] - 0.12, 0.3, why='trailer cut'); add('hit.wav', s['v0'], 0.22, why='trailer cut')

# ---------- specific in-shot actions (the ledger: every on-screen action has its sound) ----------
S = {(s['id'], s['j']): s for s in SH}
def v0(i, j=0): return S[(i, j)]['v0']
add('splash.wav', v0('TRAILER', 2) + 0.9, 0.5, why='hat into the water'); add('ice.wav', v0('L028', 2) + 0.5, 0.3, why='river crossing')
add('splash.wav', v0('L028', 2) + 1.2, 0.35, why='wading'); add('coins.wav', v0('L022', 1) + 0.2, 0.45, why='coins falling'); add('coins.wav', v0('L022', 1) + 1.1, 0.3)
add('f_slam.wav', v0('L003') + 0.6, 0.4, why='fist on map'); add('glass.wav', v0('L009') + 0.5, 0.3, why='vial'); add('heart.wav', v0('L009'), 0.25, dur=3.2, why='vial heartbeat')
add('gavel.wav', v0('L082') + 0.5, 0.5, why='gavel'); add('gavel.wav', v0('L082') + 0.95, 0.4); add('steps.wav', v0('L083') + 0.1, 0.35, dur=2.8, why='escort')
add('f_volley.wav', VO[4]['a1'] - 0.03, 0.75, why='volley cuts Ney off'); add('boom2.wav', VO[4]['a1'], 0.5)
add('cheer.wav', VO[3]['a1'] - 0.2, 0.4, dur=3.0, fade=1.2, why='troops cheer the proclamation'); add('cheer.wav', v0('L070', 2), 0.3, dur=1.8, why='cockades')
add('chess.wav', v0('L037', 1) + 0.8, 0.4, why='Talleyrand move'); add('cannon.wav', v0('L035', 1) + 0.2, 0.45, why='cannon insert'); add('cannon.wav', v0('L035', 1) + 1.4, 0.3)
add('gallop.wav', v0('L045') + 0.1, 0.3, why='envoys ride'); add('gallop.wav', v0('L073', 1), 0.3, why='riding side by side'); add('gallop.wav', v0('L036', 1), 0.18, why='Cossacks')
add('waves.wav', v0('L064', 1), 0.18, dur=3.2, why='ship'); add('waves.wav', v0('L080'), 0.2, dur=1.6, why='sea'); add('bells.wav', v0('L087'), 0.18, dur=6.0, fade=1.5, why='Stockholm')
add('quill.wav', v0('L057'), 0.3, dur=2.6, why='signing'); add('quill.wav', v0('L089'), 0.25, dur=3.2, why='writing in exile'); add('f_paper.wav', v0('L033') + 0.3, 0.4, why='letter crumple')
add('door.wav', v0('L061') + 0.1, 0.25, why='door'); add('steps.wav', v0('L005', 1), 0.35, dur=3.0, why='Ney steps forward'); add('f_horses.wav', v0('L052', 1), 0.12, dur=3.6, why='night march')

# ---------- devices ----------
for s in SH:
    if s['typ'] != 'D': continue
    a = s['asset']; t = s['v0']; L = s['v1'] - t
    if a.startswith('board') and a != 'board flip':
        n = int(a.split()[-1]); px = [-0.5, 0.5, -0.5, 0.5][n - 1]
        add('whoosh1.wav', t - 0.1, 0.25, why='board'); [add('swish.wav', t + 0.1 + 0.12 * k, 0.08, why='string') for k in range(4)]
        add('glitch.wav', t + 0.9, 0.25, pan=px, why='string turns red'); add('braam.wav', t + 0.9, 0.3, dur=1.8, fade=0.8, why='betrayal sting'); add('f_stamp.wav', t + 1.05, 0.45, pan=px, why='BETRAYED')
        add('click.wav', t + 0.9, 0.3, pan=0.8, why='tracker')
        if n == 4: add('f_stamp.wav', t + 1.6, 0.4, pan=px, why='TWICE')
    elif a in ('web', 'family web', 'web pulse', 'board flip'):
        add('whoosh1.wav', t - 0.1, 0.22, why=a); [add('swish.wav', t + 0.1 + 0.12 * k, 0.08) for k in range(4 if a != 'web pulse' else 1)]
        if a == 'web': add('braam.wav', wt('L024', 'problem'), 0.22, dur=1.6, fade=0.8, why='strings tremble')
        if a == 'family web': add('glitch.wav', t + 0.4, 0.15, pan=0.5, why='fray')
        if a == 'web pulse': add('riser.wav', t + 0.2, 0.1, dur=1.2, why='warm glow'); add('pop.wav', t + 0.6, 0.3, pan=0.4, why='OLDEST FRIEND')
        if a == 'board flip': add('swish.wav', t + 0.6, 0.3, why='flip white'); add('bells.wav', t + 0.6, 0.12, dur=2.4, fade=1.0, why='royalist')
    elif a in ('marshal board', 'mystery board'):
        span = min(1.6, L - 0.8)
        for k in range(18): add('coins.wav' if k % 3 == 0 else 'click.wav', t + 0.15 + k * span / 18, 0.12 if k % 3 else 0.18, dur=0.4, pan=-0.6 + 1.2 * (k % 6) / 5, why='coin lands')
        add('boom1.wav', t + 0.15 + span, 0.4, why='18')
    elif a == 'loyalty meter':
        for k in range(18): add('click.wav', t + k * 0.04, 0.08, pan=-0.8 + 1.6 * k / 17)
        add('hit.wav', t + 0.1, 0.2, why='title')
    elif a == 'countdown':
        k3 = L / 3.2
        for q in range(3): add('f_paper.wav', t + q * k3, 0.3, dur=0.5, why='calendar page'); add('click.wav', t + q * k3, 0.25)
        add('f_stamp.wav', t + 2 * k3 + 0.2, 0.5, why='ABDICATION')
    elif a == 'roadmap':
        for k in range(4): add('f_paper.wav', t + 0.1 + 0.35 * k, 0.3, dur=0.5, pan=-0.6 + 0.4 * k, why='envelope slides')
        add('hit.wav', t + 1.6, 0.25, why='four betrayals')
    elif a == 'open loop':
        add('braam.wav', t + 0.1, 0.3, dur=2.2, fade=1.0, pan=0.5, why='red envelope'); add('heart.wav', t + 0.2, 0.3, dur=L, why='open loop')
    elif a == 'crown climb': add('riser.wav', t + 0.1, 0.2, dur=0.9, why='climb'); add('boom1.wav', t + 1.0, 0.4, why='KING')
    elif a == 'title stack':
        for k in range(4): add('f_stamp.wav', t + 0.25 + 0.38 * k, 0.4, pan=-0.6 + 0.4 * k, why='title stamp')
    elif a == 'icon drain': add('f_wind.wav', t, 0.2, dur=L, why='snow'); add('subdrop.wav', t + 0.3, 0.3, why='drain')
    elif a == 'reminder': add('whoosh2.wav', t, 0.3, why='flash back'); add('pop.wav', t + 1.4, 0.3, why='crown'); add('hit.wav', t + 2.4, 0.25)
    elif a == 'condition card': add('hit.wav', t, 0.15)
    elif a == 'shield': add('cage.wav', t + 0.2, 0.3, why='shield lands'); add('pop.wav', t + 0.5, 0.2)
    elif a == 'scales': add('door.wav', t + 0.8, 0.2, dur=1.2, why='scale creak'); add('coins.wav', t + 1.2, 0.35, pan=0.5, why='pan tips')
    elif a == 'subscribe': add('pop.wav', wt('N1', 'subscribe') - 0.1, 0.35, why='pill'); add('click.wav', wt('N1', 'subscribe') + 0.6, 0.4, why='click')
    elif a == 'source reveal': add('f_paper.wav', t + 0.15, 0.4, why='doc'); add('type.wav', t + 0.7, 0.18, dur=2.8, fade=0.4); add('f_marker.wav', t + 1.6, 0.3, why='highlight')
    elif a == 'word': add('type.wav', t, 0.3, dur=1.2, why='typewriter'); add('type.wav', t + 1.3, 0.3, dur=0.4); add('ping.wav', t + 1.75, 0.3, why='bell'); add('boom1.wav', t + 2.0, 0.45, why='TO BETRAY')
    elif a == 'myth/fact': add('f_stamp.wav', t + 0.35, 0.6, why='TRAITOR'); add('subdrop.wav', t + 0.35, 0.3)
    elif a == 'elba': add('whoosh1.wav', t, 0.22); add('ping.wav', t + 0.8, 0.25, why='Elba pin'); add('waves.wav', t, 0.12, dur=L)
    elif a == 'distance': add('f_drum.wav', t, 0.12, dur=L, why='closing march'); add('hit.wav', t + 0.4, 0.25, why='DAYS AWAY')
    elif a == 'count':
        for k in range(5): add('f_neigh.wav' if k == 0 else 'hit.wav', t + 0.2 + 0.42 * k, 0.25 if k else 0.2, dur=0.6, pan=-0.6 + 0.3 * k, why='horse falls'); add('subdrop.wav', t + 0.2 + 0.42 * k, 0.15)
    elif a == 'map dot': add('whoosh1.wav', t, 0.25); add('ping.wav', t + 0.3, 0.3, why='St Helena'); add('waves.wav', t, 0.12, dur=L)
    elif a == 'stamp': add('f_stamp.wav', t + 0.3, 0.5, pan=-0.3, why='RICH'); add('f_stamp.wav', t + 0.9, 0.55, pan=0.3, why='DESPISED')
    elif a == 'quote card': add('type.wav', t, 0.15, dur=0.8); add('hit.wav', t + 0.1, 0.25)
    elif a == 'willdoc': add('f_paper.wav', t + 0.15, 0.4, why='will'); add('type.wav', t + 0.7, 0.16, dur=3.0, fade=0.4); add('f_marker.wav', wt('N4', 'treason'), 0.3)
    elif a == 'list':
        for k in range(4): add('click.wav', t + 0.1 * k, 0.2)
        add('f_marker.wav', wt('N4', "ney's"), 0.35, why='strike through'); add('hit.wav', wt('N4', "ney's"), 0.3)

# index / VS / end (old engine's element sounds)
t5 = FIRST['N5']['v0']; add('whoosh1.wav', t5, 0.3, why='index'); add('f_slam.wav', wt('N5', 'marmont'), 0.4, why='Marmont slams in')
add('counter.wav', wt('N5', '25'), 0.3, dur=0.9, why='score'); add('hit.wav', wt('N5', '25') + 0.9, 0.3)
for w in ('deep', 'total', 'secret'): add('pop.wav', wt('N5', w), 0.25, why='criterion bar')
add('slide.wav', wt('N5', 'ney') - 0.2, 0.25, why='Ney row'); add('hit.wav', wt('N5', 'far'), 0.3, why='FAR LOWER')
add('f_slam.wav', FIRST['L095']['v0'], 0.45, why='VS'); add('pop.wav', wt('L096', 'handed'), 0.3); add('pop.wav', wt('L097', 'switched'), 0.3); add('ping.wav', wt('L098', 'comments'), 0.25)
add('whoosh1.wav', FIRST['L102']['v0'], 0.25); add('hit.wav', wt('L103', 'ana'), 0.35, why='ANA MONTES'); add('whoosh1.wav', FIRST['L105']['v0'], 0.3); add('ping.wav', wt('L105', 'subscribe'), 0.35); add('pop.wav', wt('L105', 'subscribe') + 0.05, 0.25)
# quote lines: a soft accent as each new quote line lands (no dead air inside long character lines)
for v in VO:
    ws = v['words']
    for k in range(1, len(ws)):
        if k % 5 == 0: add('swish.wav', ws[k]['s'] - 0.05, 0.06, why='quote line')
# ---------- side stage (5.8a) ----------
def F(i, j=0): return S[(i, j)]
ts = wt('L019', 'strangers')
for k in range(4): add('pop.wav', ts - 0.3 + 0.14 * k, 0.3, pan=-0.6, why='portrait pops')
t1 = wt('L020', 'one')
for k in range(4): add('swish.wav', t1 + 0.35 * k, 0.25, pan=-0.6, why='medallion flips red')
add('whoosh2.wav', wt('L020', 'walked'), 0.3, pan=-0.7, why='walk away')
for k in range(18): add('click.wav', F('L034')['v0'] + 0.03 * k, 0.08, pan=-0.6)
add('hit.wav', wt('L034', 'two'), 0.35, pan=-0.5, why='TWO DOWN'); add('glitch.wav', wt('L034', 'two') + 0.3, 0.2, pan=-0.5)
add('whoosh1.wav', F('L050')['v0'], 0.25, pan=-0.6, why='name plate'); add('click.wav', wt('L050', '48'), 0.3, pan=-0.6, why='48 HOURS'); add('f_paper.wav', F('L050', 1)['v0'], 0.35, pan=-0.6, why='dictionary')
add('hit.wav', wt('L050', 'traitor'), 0.4, pan=-0.5, why='TRAITOR'); add('subdrop.wav', wt('L050', 'traitor'), 0.3)
add('cage.wav', F('L072')['v0'] + 0.1, 0.35, pan=-0.6, why='cage'); add('door.wav', F('L072')['v0'] + 0.4, 0.2, dur=1.4, pan=-0.6, why='cage door swings')
add('f_drum.wav', F('L073')['v0'], 0.12, dur=2.2, pan=-0.5, why='side by side'); add('pop.wav', F('L073')['v0'] + 0.8, 0.25, pan=-0.5)
add('pop.wav', F('L085')['v0'], 0.25, pan=-0.5); add('f_stamp.wav', F('L085', 1)['v0'] + 0.1, 0.4, pan=-0.5, why='ACCORDING TO LEGEND')
add('pop.wav', F('L099')['v0'], 0.3, pan=-0.6, why='pinned comment'); add('ping.wav', F('L099')['v0'] + 0.1, 0.2, pan=-0.6)
add('subdrop.wav', F('L059')['v0'], 0.2, why='confession')

# ---------- overlays: stamps, names, hedges, intros, OPEN, title ----------
sys.argv = ['x']; import render4 as R4
for key, o in R4.OVL.items():
    s = S.get(key)
    if not s: continue
    if 'stamp' in o: add('type.wav', s['v0'] + 0.25, 0.22, dur=0.85, why='stamp types'); add('ping.wav', s['v0'] + 1.0, 0.08)
    if 'name_tag' in o: add('slide.wav', s['v0'] + 0.4, 0.25, why='name tag'); add('type.wav', s['v0'] + 0.7, 0.12, dur=0.5)
    if 'hedge' in o: add('click.wav', s['v0'] + 0.3, 0.22, why='hedge tag')
for key, c in R4.INTRO.items():
    if c: s = S[key]; add('whoosh1.wav', s['v0'] + 0.3, 0.3, why='intro'); add('subdrop.wav', s['v0'] + 0.55, 0.35); add('hit.wav', s['v0'] + 0.58, 0.25); add('type.wav', s['v0'] + 1.1, 0.12, dur=0.5)
add('f_wind.wav', 0, 0.25, dur=3.3, fade=0.6); add('f_drum.wav', 0.3, 0.18, dur=2.4, fade=0.3); add('f_volley.wav', 2.72, 0.55, why='open volley'); add('boom1.wav', 2.75, 0.45)
tt = S[('TRAILER', 4)]['v0']; add('riser.wav', tt - 1.6, 0.22, dur=1.5, fade=0.1); add('boom2.wav', tt, 0.55, why='title'); add('subdrop.wav', tt, 0.4)

for t0, a, txt in R4.COMING: add('whoosh2.wav', t0 - 0.05, 0.25, pan=0.6, why='coming up'); add('glitch.wav', t0, 0.15, pan=0.6); add('swish.wav', t0 + 1.95, 0.15, pan=0.6)
# ---------- big captions ----------
DARK = ('betray', 'die', 'kill', 'poison', 'condemned', 'late', 'shot', 'despised', 'squad', 'survived')
BV = 0
for c in json.load(open(B + 'caps4.json')):
    t0 = c['t'][0]
    if c['type'] == 'CAP':
        for i, tw in enumerate(c['t'][:-1]): add('hit.wav', tw - 0.01, 0.10 + 0.02 * i, dur=0.16, fade=0.06)
        tk = c['t'][-1]; BV += 1
        if c['tier'] == 'A': add('riser.wav', tk - 0.8, 0.12, dur=0.8, fade=0.03); add('boom2.wav' if BV % 2 else 'boom1.wav', tk - 0.01, 0.55, why='tier A'); add('subdrop.wav', tk, 0.45)
        elif c['tier'] == 'B': add('boom1.wav' if BV % 2 else 'boom2.wav', tk - 0.01, 0.26, why='cap ' + c['text'])
        else: add('subdrop.wav', tk, 0.18)
        if any(k in c['text'].lower() for k in DARK): add('braam.wav', tk, 0.14, dur=1.6, fade=0.7)
    elif c['type'] == 'NUM': add('counter.wav', t0 - 0.85, 0.28, dur=0.95, fade=0.1, why='counter'); add('boom1.wav', t0 + 0.1, 0.28)
    else: add('swish.wav', t0 - 0.1, 0.22, why='name cap'); add('subdrop.wav', t0 + 0.05, 0.2)

# ---------- maps: same events as the map reel, gated to the map's own scenes ----------
MAPW = [(s['v0'], s['v1']) for s in SH if s['typ'] == 'M' or s['asset'] in ('finale', 'shield', 'elba')]
_add = add
def gated(name, t, g, **k):
    if t is not None and any(a - 0.3 <= t < b for a, b in MAPW): _add(name, t, g, **k)
def map_sfx(sc, t0):
    for (lo, la, lab, ton, col) in sc.pins:
        if ton >= 0: gated('ping.wav', t0 + ton, 0.26); gated('pop.wav', t0 + ton + 0.1, 0.18)
    if sc.date and sc.date[1] >= 0: gated('type.wav', t0 + sc.date[1], 0.2, dur=0.7)
    gated('whoosh1.wav', t0 + 0.05, 0.22); gated('travel.wav', t0 + 0.3, 0.08, dur=min(3, sc.dur - 0.3))
    for A in sc.armies:
        if A.get('roll') is not None:
            r = t0 + A['roll']; gated('counter.wav', r, 0.3, dur=1.0, fade=0.15); gated('hit.wav', r + 0.95, 0.28); gated('swish.wav', r + 1.45, 0.22); gated('pop.wav', r + 2.0, 0.25)
        if A['t0'] >= 0 and A['n'] > 0: gated('f_drum.wav' if A['col'] != C.BLUE else 'f_horses.wav', t0 + A['t0'], 0.08, dur=max(0.5, A['t1'] - A['t0']), fade=0.6)
        if A['n'] == 0 and A['t0'] >= 0: gated('swish.wav', t0 + A['t0'], 0.12)
    for Md in sc.meds:
        if Md['t_in'] > 0: gated('swish.wav', t0 + Md['t_in'], 0.18)
        for i, (tk, c) in enumerate(Md['rim']):
            if i and c == C.RED: gated('braam.wav', t0 + tk, 0.16, dur=1.8, fade=0.8)
    for Bt in sc.battles:
        gated('f_battle.wav', t0 + Bt['t0'], 0.18, dur=Bt['t1'] - Bt['t0'] + 0.8, fade=0.6); gated('boom1.wav', t0 + Bt['t0'] + 0.05, 0.26); gated('f_volley.wav', t0 + Bt['t0'] + 0.4, 0.14)
    for lo, la, ton in sc.scars:
        if ton > 0: gated('subdrop.wav', t0 + ton, 0.2)
MAPS = dict(C.SCENES); MAPS['L030'] = LZ.scene; MAPS['L035'] = X.campaign1814
for s in OLDSH:
    if s['kind'] == 'MAP' and s['id'] in FIRST:
        shift = FIRST[s['id']]['v0'] - OLDEV[s['id']]['v0']; map_sfx(MAPS[s['id']](), s['w0'] - 0.5 + shift)
fT = json.load(open(B + 'finaleT.json')); map_sfx(X.finale(fT), FIRST['L090']['v0'])

# every cut carries movement: a soft swish where nothing else marks it
st = np.array(sorted(x[0] for x in LOG))
for s_ in SH:
    if s_['v0'] > 0.5 and (len(st) == 0 or np.min(np.abs(st - s_['v0'])) > 0.4):
        add('hit.wav' if s_.get('punch') or s_['typ'] == 'F' else 'swish.wav', s_['v0'] - 0.02, 0.07, why='cut ' + s_['id'])
# ---------- music (7.5a): energy high in the first 60 s and the last 45 s, pulse under most of it ----------
def T(i, j=0): return S[(i, j)]['v0']
cues = [(0.0, 'laststand', 55), (T('TRAILER') - 0.2, 'trailer', 100), (T('L012'), 'victory', 40), (T('L025'), '/home/claude/v43/eng/mus/m4.mp3', 40),
        (T('L034'), 'estim', 60), (T('L048'), 'nomanleft', 40), (T('L055'), 'estim', 150), (T('L060'), 'cello', 20), (T('L063') + 0.9, 'momentum', 60),
        (T('L079'), 'nomanleft', 0), (T('L086'), 'estim', 100), (T('L090'), 'belowline', 105), (T('N5'), 'victory', 120), (FIRST['L101']['v0'] + 5.0, 'laststand', 125)]
music = np.zeros((N, 2), np.float32); XF = 1.6
for i, (t0, nm, off) in enumerate(cues):
    t1 = cues[i + 1][0] if i + 1 < len(cues) else DUR
    a = load(nm if nm.startswith('/') else M4 + nm + '.mp3'); seg = a[int(off * SR):]
    Ls = int((t1 - t0 + XF) * SR)
    if len(seg) < Ls: print('WARNING cue too short, extending', nm, (len(seg) / SR), (Ls / SR)); seg = np.concatenate([seg, a[int(max(0, off - (Ls - len(seg)) / SR - 5) * SR):][:Ls - len(seg)]])
    seg = seg[:Ls]; env = np.ones(len(seg)); f = int(XF * SR)
    if i: env[:f] = np.sin(np.linspace(0, np.pi / 2, f)) ** 2
    env[-f:] = np.cos(np.linspace(0, np.pi / 2, f)) ** 2
    i0 = int(t0 * SR); n = min(len(seg), N - i0); music[i0:i0 + n] += seg[:n] * env[:n, None]
menv = np.sqrt(smooth((music ** 2).mean(1), 3.0)) + 1e-6
music *= np.clip(np.median(menv) / menv, 0.45, 2.2)[:, None]   # keep each track's own dynamics, tame jumps between cues
venv = np.sqrt(smooth(V ** 2, 0.35))
speech = (venv > np.percentile(venv, 60) * 0.25).astype(np.float32); speech = np.clip(smooth(speech, 0.5) * 1.6, 0, 1)
vr = np.sqrt(np.mean(V[np.abs(V) > 1e-4] ** 2)); mr = np.sqrt(np.mean(music ** 2))
bed = (vr / mr) * (10 ** (-16 / 20) * speech + 10 ** (-6 / 20) * (1 - speech))
gate = np.ones(N, np.float32)
def drop(t0, t1, depth=0.0): gate[int(max(0, t0) * SR):int(min(DUR, t1) * SR)] = depth
drop(T('TRAILER', 4) - 0.35, T('TRAILER', 4))                    # silence before the title
drop(T('L052') - 1.2, T('L052') + 0.1)                           # before the night march
drop(wt('L054', 'too') - 0.6, wt('L054', 'too') + 0.05)          # "too late"
drop(T('L063') - 0.5, T('L063') + 1.0)                           # "He survived."
drop(T('L059'), S[('L059', 1)]['v1'], 0.3)                       # confession
drop(VO[4]['a1'] - 0.02, VO[4]['a1'] + 2.0, 0.0)                 # the volley: silence after
drop(T('N4') - 0.7, T('N4') + 0.2)                               # last dot lands on silence
gate = smooth(smooth(gate, 0.25), 0.25)
raw_e = [float(np.sqrt((music[i:i + SR * 5] ** 2).mean())) for i in range(0, N - SR * 5, SR * 5)]
json.dump(dict(rms5=raw_e, gate_min=[float(gate[i:i + SR * 5].min()) for i in range(0, N - SR * 5, SR * 5)], cues=[(c[0], c[1], c[2]) for c in cues]), open(B + 'music4_profile.json', 'w'))
music *= (bed * gate)[:, None]
voice = np.stack([V, V], 1)
mix = voice + music + sfx * (vr / 0.16)
sf.write(B + 'mix4_pre.wav', mix / max(1.0, np.abs(mix).max() / 0.98), SR, subtype='PCM_24')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', B + 'mix4_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.6:LRA=11', '-ar', '48000', B + 'mix4_final.wav'])
sf.write(B + 'music4_bed.wav', music, SR, subtype='PCM_16')
json.dump(LOG, open(B + 'sfx4_log.json', 'w'))
q = []
for i in range(0, N - SR * 10, SR * 10):
    m_ = speech[i:i + SR * 10] > 0.8
    if m_.sum() < SR: continue
    rv = np.sqrt((voice[i:i + SR * 10][m_] ** 2).mean()); rb = np.sqrt(((music + sfx * (vr / 0.16))[i:i + SR * 10][m_] ** 2).mean()) + 1e-9
    q.append(20 * np.log10(rv / rb))
print('sfx events', len(LOG), '| voice over bed dB: min %.1f median %.1f' % (min(q), np.median(q)))
