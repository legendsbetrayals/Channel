"""Video 54, Attila: overlays + sound + render. make54.py t0 t1 out.mp4 | --audio out.wav | --plan"""
import sys, json, math, subprocess, os, numpy as np, cv2, soundfile as sf
sys.path[:0] = ['/home/claude/le2', '/home/claude/v54/code']
import plan54 as P
from plan54 import W, H, FPS, ramp, eout, ease, CT, V
import render as RN
from render import Overlay, render, all_events, sfx, place, SR
from scipy.ndimage import uniform_filter1d
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, ch)
segs, speech, lines, total = P.build(); ov = []
RN.SFXMAP.update({'flip': ('f_telegraph', .55), 'projector': ('counter', .22), 'slam': ('slam', .5), 'gallop': ('f_horses', .5), 'cheer': ('cheer', .5), 'hush': ('f_wind', .055), 'steps_run': ('steps', .7), 'volley': ('f_volley', .5), 'coins': ('coins', .5), 'chess': ('chess', .5), 'data': ('data', .3), 'thud': ('slam', .45), 'heartbeat': ('heart', .28), 'gunshot': ('boom2', .5), 'whoosh2': ('whoosh2', .35), 'marker': ('f_marker', .45), 'glow': ('data', .3), 'steps': ('steps', .5), 'jet': ('whoosh1', .5), 'stamp': ('f_stamp', .6), 'paper_pin': ('f_paper', .5), 'string': ('slide', .35), 'door': ('f_door', .6), 'cage': ('cage', .5), 'paper': ('f_paper', .5), 'drawer_in': ('f_slam', .55), 'drawer_out': ('slide', .45), 'drawer_soft': ('cage', .22), 'click_off': ('click', .7), 'glass_soft': ('glass', .10), 'drum': ('f_drum', .6), 'steps_soft': ('steps', .25)})
RN.SFXMAP.update({'splat': ('splat', .62), 'slash': ('slash', .5), 'blowhit': ('blowhit', .5), 'subdrop': ('subdrop', .5)}); RN.SFXMAP.update({'chain_in': ('chain', .5), 'link_snap': ('link', .6), 'chain_soft': ('chain_low', .3), 'rustle': ('f_paper', .35), 'rope': ('rope', .4), 'pebble': ('click', .5), 'oars': ('oars', .5), 'sticks': ('chess', .5), 'blow': ('f_wind', .35), 'dig': ('dig', .5), 'gate': ('f_door', .55), 'hammer': ('anvil', .4), 'horn': ('f_horn', .4), 'march': ('steps', .55), 'knife': ('swordring', .45), 'sword': ('swordring', .5), 'cart': ('door', .4), 'horse': ('snort', .5), 'splash': ('splash', .5), 'shield_hit': ('slam', .45), 'wood_thud': ('hit', .4), 'fire_on': ('f_fire', .45), 'f_clash': ('f_clash', .45), 'f_horn': ('f_horn', .4), 'f_warcry': ('f_warcry', .45), 'f_neigh': ('f_neigh', .45), 'f_slam': ('f_slam', .5), 'f_wind': ('f_wind', .35), 'bell': ('bells', .3), 'walla': ('walla', .35), 'waves': ('waves', .4), 'flag': ('flag', .4), 'quill': ('quill', .4)})
RN.SFXMAP.update({'crow': ('crows', .4), 'fizz': ('fizz', .4), 'lute': ('lute', .42), 'lute_snap': ('lute_snap', .5), 'pearl': ('pearl', .5), 'pearl_snap': ('pearl_snap', .55), 'rain_on': ('rain_hit', .3), 'slide': ('slide', .45), 'swordring': ('swordring', .45)})
HERO = {'blood': .95, 'mud': 1.3, 'inkspl': .85, 'riphero': 1.4, 'burnhero': .85, 'freeze': .8, 'shatter': .9, 'goldhero': .75}      # sound of a full-screen effect: about as loud as his voice in a gap, 9 dB under it while he speaks
HERO.update({'splinter': 1.0, 'arrowstorm': .9, 'stonehit': .95, 'winewash': 1.0, 'liquid': .8, 'bowsnap': 1.0})
RN.SFXMAP.update({k: (k, v) for k, v in HERO.items()})
RN.SFXMAP.update({'birds': ('birds', .35), 'cloth': ('cloth', .5), 'cup': ('cup', .55), 'door_creak': ('door_creak', .4), 'drip': ('drip', .45), 'goldhum': ('goldhum', .3), 'knock': ('knock', .5), 'pour': ('pour', .42), 'roar': ('roar', .4), 'scrape': ('scrape', .35)})
S = {}
for s in segs: S.setdefault(s['lid'], []).append(s)
at = lambda l, w, n=1: lines[l][0] + P.T_(l, 0)(w, n)
def clap_t(l): return lines[l][0] + P.CLAP[l]
# ---- signature claps: flash on the clap frame, punch-in shake, then a hard cut (L001) or black (L061)
def clap(l, end):
    c = clap_t(l)
    def fn(t, fr):
        u = t - c
        if 0 <= u < .10: fr[:] = fr * (.35 + 6 * u) + 225 * (.65 - 6 * u)
        if 0 <= u < .30: z = 1.10 + .05 * math.exp(-u * 10); dx, dy = 16 * math.exp(-u * 12) * math.sin(u * 95), 12 * math.exp(-u * 12) * math.cos(u * 80); fr[:] = cv2.warpAffine(fr, np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H * .4 * (1 - z) + dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        if u > end: fr[:] = 0
    ov.append(Overlay(c - .02, c + 1.6 if l == 'L090' else c + .5, fn, [(c, 'clap', 'boom'), (c + .01, 'clap_door', 'door')], 'clap'))
clap('L001', 9); clap('L090', .54)
OUT = {'L001': lines['L002'][0], 'L090': lines['L091'][0]}
for o in ov: o.t1 = min(o.t1, OUT['L001'] if o.t0 < 20 else OUT['L090'])
# ---- transitions: every cut lands on a beat, act changes get a flash of light and a riser
def leak(t0, col=(70, 125, 255)):
    yy, xx = np.mgrid[:H // 8, :W // 8].astype(np.float32)
    def fn(t, fr): u = (t - t0 + .12) / .34; q = math.sin(math.pi * min(1, max(0, u))); g = np.exp(-((xx / (W / 8) - .2 - .37 * u) ** 2 * 3 + (yy / (H / 8) - .3) ** 2 * 2)); lit = (cv2.resize(fr, (32, H), interpolation=cv2.INTER_AREA).mean((1, 2)) > 1.5)[:, None, None]; fr += cv2.resize(g, (W, H))[..., None] * np.array(col, np.float32) * q * .75 * lit  # the black bars stay black
    ov.append(Overlay(t0 - .12, t0 + .22, fn, [], 'leak'))
for l in P.CH: leak(lines['#' + l][0] + P.LEAD, (60, 110, 230))
# ---- breathing pauses: one riser per swell, laid so that its peak lands on the hit (file, second of the peak inside the file)
RISE = {'swell': ('c_rswell', 3.44), 'epic': ('c_repic', 6.88), 'susp': ('c_rsusp', 3.24)}
RISER = {a: ('epic', 'susp', 'swell')[i % 3] for i, (a, *_) in enumerate(P.SWELL)}
for a, t0, h, *_ in P.SWELL: ov.append(Overlay(0, 0, lambda t, f: None, [(max(t0 - .9, h - 2.4), 'cine_rise:' + RISER[a], 'cine')], 'rise'))
def whip(t0, sgn=1):
    """fast directional blur over the two frames each side of a cut"""
    def fn(t, fr): k = int(150 * (1 - abs(t - t0) / .10)); fr[:] = cv2.blur(fr, (k * 2 + 1, 1)) if k > 4 else fr
    ov.append(Overlay(t0 - .067, t0 + .1, fn, [(t0 - .05, 'whip', 'whoosh_cut')], 'whip'))
nxt_face = lambda b: segs[segs.index(b) + 1].get('face') or segs[segs.index(b) + 1]['dur'] < 1.2      # keeps the whip rhythm of the approved cut
QUIET = 'L003 L004 L008 L012 L014 L039 L043 L045 L048 L056 L063 L067 L080 L082'.split()
k = 0
for a, b in zip(segs, segs[1:]):
    if a['lid'][0] in '#%~VT' or b['lid'][0] in '#%~VTE' or a.get('face') or b.get('face') or b['dur'] < 1.2 or a['dur'] < 1.: continue
    if 'L040' <= b['lid'] <= 'L046' or b['lid'] in QUIET or a['lid'] in QUIET: continue      # the big scene, the voices and the signature scenes are cut without tricks
    k += 1
    if k % 5 == 2: whip(b['t0'])
# ---- emotion effects (each caused by its line, at most twice)
def embers(t0, t1, n=70):
    """slow orange sparks and warm light from below, for the market square lines"""
    r = np.random.RandomState(8); P_ = r.rand(n, 4)
    def fn(t, fr):
        a = min(1, (t - t0) / .4, (t1 - t) / .3); g = np.zeros((H // 2, W // 2, 3), np.uint8)
        for x, y, v, q in P_: yy = (y - (t - t0) * (.10 + .16 * v)) % 1.1; xx = (x + .02 * math.sin(t * (1 + 2 * q) + q * 9)) % 1; cv2.circle(g, (int(xx * W / 2), int(yy * H / 2)), 1 + int(2 * q), (30, int(90 + 90 * q), 255), -1, cv2.LINE_AA)
        fr += cv2.resize(cv2.addWeighted(g, 1, cv2.GaussianBlur(g, (0, 0), 3), 1.2, 0), (W, H)).astype(np.float32) * (.75 * max(0, a))
    ov.append(Overlay(t0, t1, fn, [], 'embers'))
def redring(t0, t1):
    yy, xx = np.mgrid[:H // 8, :W // 8].astype(np.float32); d = np.sqrt(((xx * 8 - W / 2) / (W * .62)) ** 2 + ((yy * 8 - H / 2) / (H * .72)) ** 2)
    def fn(t, fr): p = .5 + .5 * math.sin((t - t0) * 7.5); m = cv2.resize(np.clip((d - .62 + .06 * p) * 1.9, 0, 1), (W, H))[..., None] * eout(ramp(t, t0, .4)) * .8; fr[:] = fr * (1 - m) + np.array([18, 10, 120], np.float32) * m
    ov.append(Overlay(t0, t1, fn, [(t0 + .84 * i, 'heartbeat', 'heartbeat') for i in range(int((t1 - t0) / .84))], 'ring'))
def shutter(t0):
    def fn(t, fr):
        u = t - t0
        if u < .24: b = int(H / 2 * (1 - abs(u - .12) / .12)); fr[:b] = 0; fr[H - b:] = 0
    ov.append(Overlay(t0, t0 + .24, fn, [(t0, 'shutter', 'shutter')], 'shutter'))
def still_beat(l):
    """the pause before a twist: the picture sinks into the dark while a low heartbeat (or the clock in the room) is all that is left"""
    b = P.BEAT[l] - P.PRE.get(l, 0); t1 = lines[l][0] - P.PRE.get(l, 0); t0 = t1 - b; yy, xx = np.mgrid[:H // 8, :W // 8].astype(np.float32); d = np.clip(np.hypot((xx * 8 - W / 2) / W, (yy * 8 - H / 2) / H) * 1.9 - .35, 0, 1)
    def fn(t, fr): m = 1 - (.30 + .55 * cv2.resize(d, (W, H))[..., None]) * ease(ramp(t, t0, b * .8)); fr *= m
    ov.append(Overlay(t0, t1, fn, [(t0 + .18, 'heart', 'heartbeat')] + ([(t0 + .95, 'heart', 'heartbeat')] if b > 1.2 else []), 'pause'))
# ---- heavy moments (Hassan, 29 Dec 2026: "screen get lighter red and splash of blood with SFX for killing and effects like these for heavy moments")
import fx54 as FXS
def fx(*a): ov.append(Overlay(max(0, a[2]), a[3], a[0], a[1], 'fx'))
end_ = lambda l: lines[l][1]
_VS = {}
def we(l, w, n=1):
    """the moment a word has really ended in his recording (first 70 ms of quiet after it): a splash lands there, so the word and the splash are both heard"""
    x = next(q for q in speech if q['id'] == l and not q.get('clap')); a = _VS.get(l)
    if a is None: a = _VS[l] = np.abs(load(P.apath(l))[:, 0])
    t = P.T_(l, 0)(w, n); h = int(.01 * SR); e = uniform_filter1d(a[:len(a) // h * h].reshape(-1, h).max(1), 3); th = np.percentile(e, 95) * .10
    nx = min([q[0] for q in P.WT[l] if q[0] > t + .1] + [x['e']]); lo, hi = int((t + .22) * 100), min(len(e), int((nx + .35) * 100)); q = e[lo:hi] < th; best, run, end = 0, 0, hi
    for i, v in enumerate(np.r_[q, False]):                    # the longest quiet stretch between this word and the next one
        if v: run += 1
        else:
            if run > best: best, end = run, lo + i - run
            run = 0
    return lines[l][0] + min(end / 100, x['e']) + .015
def HE(l, w, *f, off=0., n=1, e=None):
    t = we(l, w, n) + off; e = e or max(q['t0'] + q['dur'] for q in S[l]) + .9
    for g in f: a = g(t); fx(a[0], a[1], a[2], min(a[3], e))
def HV(l, w, *f, off=0., n=1):
    t = at(l, w, n) + off
    e = max(q['t0'] + q['dur'] for q in S[l])                                  # an effect ends with the pictures of its own line
    for g in f: a = g(t); fx(a[0], a[1], a[2], min(a[3], e))
rd = lambda k=.62, d=1.1: (lambda t: FXS.red(t, d, k)); bd = lambda s, b=1., h=1.15: (lambda t: FXS.blood(t, s, b, h)); sl = lambda sg=1: (lambda t: FXS.slash(t, sg)); sh = lambda k=22: (lambda t: FXS.shake(t, k)); dr = lambda l, e=0.: (lambda t: FXS.dread(t, end_(l) + e)); dn = lambda l: (lambda t: FXS.drain(t, end_(l)))
seg = lambda l, n: next(q for q in S[l] if getattr(q['shot'], 'n', '') == n)
s0 = lambda l, n: seg(l, n)['t0']; s1 = lambda l, n: seg(l, n)['t0'] + seg(l, n)['dur']
# --- the big moments, each with an effect made for its own line
fx(*FXS.splinters(s0('L001', 'door_burst') - .02, .74)); [setattr(ov[-1], 't1', OUT['L001'])]                      # the clap breaks the door
HE('L004', 'blood', rd(.55, 1.2), bd(3, 1.), sh(18))
_p = seg('L010', ''); _m = _p['shot']; fx(*FXS.tear(_p['t0'] - .50, _p['t0'], lambda u: _m.frame(0.)))                # he tore through the Balkans: the picture is torn, the map is behind it
fx(*FXS.burn(s0('L010', 'city_burn') + .15, s1('L010', 'city_burn')))
HV('L018', 'kill', rd(.5, .9), sl(1))
HV('L025', 'kill', rd(.55, 1.0), sl(-1), sh(18))
HV('L034', 'knew', rd(.4, .8), sh(24))
HV('L040', 'tip', lambda t: FXS.gold(t, 1.8, (.5, .62)))                                                              # the gold runs out over the rug
_a = lines['L043'][0]; fx(*FXS.red(_a - .06, 1.0, .5)); fx(*FXS.shake(_a - .06, 22)); fx(*FXS.burn(s0('L043', 'b_eyes') + .1, s1('L043', 'b_eyes')))      # his anger after the silence
HV('L044', 'dies', rd(.65, 1.2), sh(18)); fx(*FXS.dread(at('L044', 'dies'), s1('L044', 'b_shadows')))
fx(*FXS.crack(at('L049', 'slave') + .30, end_('L049'), c=(.78, .60), keep=[(.44, .10), (.60, .10), (.62, .34), (.655, .70), (.70, 1.), (.20, 1.), (.24, .72), (.29, .42), (.42, .32)]))      # slave: the marble world of the emperor cracks
fx(*FXS.arrows(s0('L056', 'shieldwall') + .15, 2.3))
fx(*FXS.frost(at('L058', 'stopped') + .05, at('L058', 'All') + .02, (.51, .22, .12, .27))); HV('L058', 'All', sh(26))                        # the gold is frozen
HE('L064', 'dead', lambda t: FXS.lens(t, (38, 10, 88), 14, 1.25, .9, 'winewash', .55), rd(.45, 1.1))                   # wine over the lens
_v = seg('L067', 'veil_knife'); _w = _v['shot']; fx(*FXS.tear(_v['t0'] - .50, _v['t0'], lambda u: _w.frame(0.), 11))      # the veil is ripped away
HV('L067', 'stabbed', rd(.7, 1.3), sl(1), sh(26)); HE('L067', 'stabbed', bd(8, 1.1))
HV('L069', 'cut', rd(.4, .8), sl(-1))
fx(*FXS.shatter(at('L073', 'broken') + .16, .22, .60, 9)); fx(lambda t, f: None, [(at('L073', 'broken') + .10, 'hero:bow', 'bowsnap')], at('L073', 'broken') + .05, at('L073', 'broken') + .2)
fx(*FXS.liquid(at('L075', 'drowned') - .55, max(end_('L075'), s1('L075', 'drip'))))                                   # he drowned in it: the frame fills
HE('L082', 'killed', rd(.65, 1.2), bd(5, 1.05), sh(24)); HE('L082', 'nobody', lambda t: FXS.lens(t, (30, 44, 62), 12, 1.1, .8, 'mud', .5))      # then earth over the lens
HV('L083', 'apart', sh(26))
HV('L087', 'crown', lambda t: FXS.gold(t), sh(16))
HV('L091', 'coldest', rd(.3, .8)); fx(*FXS.frost(at('L091', 'coldest'), s1('L091', 'chrys_end'), (.545, .27, .15, .30, 'chip')))
embers(s0('L080', 'dirge_fire'), s1('L080', 'dirge_fire')); embers(s0('L083', 'empire_dust'), s1('L083', 'empire_dust')); embers(at('L093', 'burns') - .2, s1('L093', 'tease_boudica')); HV('L093', 'burns', rd(.45, .9))
still_beat('L046')
HV('L006', 'killed', rd(.45, .9), sh(14)); HV('L019', 'murder', rd(.45, .9), sh(16)); HV('L026', 'murder', rd(.5, 1.0), sl(1)); HV('L030', 'murderers', rd(.3, .8)); HV('L035', 'kill', rd(.35, .8))
HV('L056', 'bloodiest', rd(.55, 1.1), sh(20)); HE('L056', 'bloodiest', bd(17, .9)); HV('L068', 'blood', rd(.35, .9)); HE('L075', 'nosebleeds', rd(.3, .8)); HV('L078', 'murder', rd(.35, .8)); HV('L081', 'murder', rd(.35, .8))
# scene sounds: every moving clip and living still has the sound of its place (name, gain, clip length)
SCN = {'hall_snow': ('f_wind', 0.32), 'guards_wait': ('f_wind', 0.32), 'tent_wait': ('f_wind', 0.32), 'grass_grave': ('f_wind', 0.32), 'riders_grass': ('f_wind', 0.32), 'field_after': ('f_wind', 0.32), 'marcian_shadow': ('f_wind', 0.32), 'door_night': ('f_wind', 0.32), 'hero_night': ('f_wind', 0.32), 'bride_alone': ('f_wind', 0.32), 'boy_shadow': ('f_wind', 0.32), 'trap_grass': ('f_wind', 0.32), 'market_shut': ('f_wind', 0.32), 'const_night': ('f_wind', 0.32), 'empire_dust': ('f_wind', 0.32), 'hunger_camp': ('f_wind', 0.32), 'sig_door_gap': ('f_wind', 0.32), 'veil_bride': ('f_wind', 0.32), 'veil_close': ('f_wind', 0.32), 'hand_edge': ('f_wind', 0.32), 'bed_alone': ('f_wind', 0.32), 'hero_grief': ('f_wind', 0.32), 'silk_tent': ('f_wind', 0.32), 'map_break': ('f_wind', 0.32), 'title_throne': ('f_wind', 0.32), 'priscus_door': ('f_wind', 0.32), 'tease_boudica': ('f_wind', 0.32), 'diggers': ('dig', 0.3), 'whisper_men': ('f_wind', 0.32), 'hero_two': ('f_wind', 0.32), 't_cavalry': ('gallop', 0.22), 'horde_ride': ('gallop', 0.22), 'riders_gather': ('gallop', 0.22), 'interp_leave': ('gallop', 0.22), 'sig_bag_road': ('gallop', 0.22), 'ch_riders': ('gallop', 0.22), 'priscus_ride': ('gallop', 0.22), 'pope_meets': ('gallop', 0.22), 'envoys_bags': ('gallop', 0.22), 'ch_funeral': ('gallop', 0.22), 'shieldwall': ('sw_battle', 0.24), 'sons_fight': ('sw_battle', 0.24), 'sig_ring_war': ('sw_battle', 0.24), 'city_burn': ('f_fire', 0.3), 'burnt_village': ('f_fire', 0.3), 'camp_fires': ('f_fire', 0.3), 'feast_floor': ('f_fire', 0.3), 'dirge_face': ('f_fire', 0.3), 'dirge_fire': ('f_fire', 0.3), 'oracle': ('f_fire', 0.3), 'b_flap': ('f_fire', 0.3), 'b_knot': ('f_fire', 0.3), 'b_spill': ('f_fire', 0.3), 'b_shadow': ('f_fire', 0.3), 'b_coin': ('f_fire', 0.3), 'b_throat': ('f_fire', 0.3), 'b_son': ('f_fire', 0.3), 'b_rise': ('f_fire', 0.3), 'b_eyes': ('f_fire', 0.3), 'b_fist': ('f_fire', 0.3), 'b_shadows': ('f_fire', 0.3), 'b_knees': ('f_fire', 0.3), 'b_hand': ('f_fire', 0.3), 'page_lamp': ('f_fire', 0.3), 'chron_desk': ('f_fire', 0.3), 'chrys_lean': ('f_fire', 0.3), 'two_cups': ('f_fire', 0.3), 'chrys_cold': ('f_fire', 0.3), 'knife_bread': ('f_fire', 0.3), 'dinner_three': ('f_fire', 0.3), 'erased_page': ('f_fire', 0.3), 'marcian_sleep': ('f_fire', 0.3), 'ch_tent': ('f_fire', 0.3), 'edeco_kneel': ('f_fire', 0.3), 'attila_close': ('f_fire', 0.3), 'attila_seat': ('f_fire', 0.3), 'attila_count': ('f_fire', 0.3), 'attila_ring': ('f_fire', 0.3), 'tablet_hand': ('f_fire', 0.3), 'door_guard': ('f_fire', 0.3), 'priscus_table': ('walla', 0.26), 'jester': ('walla', 0.26), 'son_head': ('walla', 0.26), 'cup_macro': ('walla', 0.26), 'knife_plate': ('walla', 0.26), 'jewel_monster': ('walla', 0.26), 'attila_plain': ('walla', 0.26), 'sig_feast_table': ('walla', 0.26), 'city_gate': ('walla', 0.26), 'edeco_stare': ('walla', 0.26), 'gold_ceiling': ('walla', 0.26), 'jewel_hand': ('walla', 0.26), 'emperor_face': ('walla', 0.26), 'emperor_rings': ('walla', 0.26), 'emperor_listen': ('walla', 0.26), 'emperor_kneel': ('walla', 0.26), 'throne_bag': ('walla', 0.26), 'bag_neck': ('walla', 0.26), 'attila_rage': ('walla', 0.26), 'interp_fear': ('walla', 0.26), 'ildico_look': ('walla', 0.26), 'cup_fill': ('walla', 0.26), 'ch_wedding': ('walla', 0.26), 'feast_wild': ('walla', 0.26), 'boy_throne': ('walla', 0.26), 'odoacer_take': ('walla', 0.26), 'honoria_push': ('walla', 0.26), 'stake_birds': ('birds', 0.22), 'gold_heap': ('coins', 0.25), 'purses': ('coins', 0.25), 't_gold': ('coins', 0.25), 'boy_runs': ('steps', 0.25), 'guards_far': ('steps', 0.25), 'door_men': ('steps', 0.25)}
def synth(kind, d):
    """tank / train / motorbike / clock made from noise and pulses (no licensed recording of these on disk)"""
    n = int(d * SR); r = np.random.RandomState(5); t = np.arange(n) / SR; w = r.randn(n); bp = lambda f0, f1: np.fft.irfft(np.fft.rfft(w) * ((np.fft.rfftfreq(n, 1 / SR) > f0) & (np.fft.rfftfreq(n, 1 / SR) < f1)), n)
    if kind == 'rain': y = bp(900, 7000) * (1 + .25 * np.sin(2 * np.pi * .23 * t)) + bp(200, 900) * .5; return y / np.abs(y).max()
    if kind == 'clock':                                                              # an old wall clock: tick, tock, one a second, with the wooden case behind it
        y = np.zeros(n); q = lambda f0, f1, b: bp(f0, f1)[:2600] * np.exp(-np.arange(2600) / 130) + .5 * np.sin(2 * np.pi * b * np.arange(2600) / SR) * np.exp(-np.arange(2600) / 520) * .4; T_ = [q(1700, 5200, 310), q(1200, 3900, 245)]
        for j, i in enumerate(range(int(.15 * SR), n, SR)): a = T_[j % 2]; a = a / np.abs(a).max(); y[i:i + 2600] += a[:len(y[i:i + 2600])]
        return y / (np.abs(y).max() + 1e-9)
    if kind == 'tick': y = np.zeros(n); q = bp(1800, 5200)[:900] * np.exp(-np.arange(900) / 160); [y.__setitem__(slice(i, i + 900), q[:len(y[i:i + 900])]) for i in range(0, n, SR // 2)]; return y / (np.abs(y).max() + 1e-9)
    if kind == 'engine': y = np.sin(2 * np.pi * 41 * t + 2 * np.sin(2 * np.pi * 3 * t)) * .6 + bp(40, 420) * (1 + .7 * np.sign(np.sin(2 * np.pi * 14 * t))) * .8 + bp(900, 2600) * (np.sin(2 * np.pi * 9 * t) > .6) * .35
    elif kind == 'gallop_moto': f = 58 + 38 * np.minimum(1, t / 1.2); p = np.cumsum(f) / SR; y = ((p % 1) < .3) * bp(60, 1800) * 1.6 + np.sin(2 * np.pi * p) * .5
    else: e = sum(np.exp(-(((t % .78) - o) / .018) ** 2) for o in (.05, .17, .44, .56)); y = bp(70, 900) * (.25 + 1.8 * e) + bp(2000, 5000) * .10
    return y / np.abs(y).max()
def scene_sound(s):
    sh = s['shot']; n = getattr(sh, 'n', None); return SCN.get(n) if isinstance(n, str) else None
MD = V + 'mus/'
G_ = lambda n: MD + n + '.mp3'
MUSIC = [(0., G_('rivals'), 1.), ('TRAILER', G_('goliath'), 1.), ('#L007', G_('gates'), 1.), (lines['L012'][0], G_('reveal'), 1.), ('#L019', G_('core'), 1.), ('%shock', G_('army'), 1.), (lines['L029'][0], G_('leave'), 1.), ('#L032', G_('throb'), 1.), ('%betray', G_('barrier'), 1.), (lines['L039'][0], G_('machia'), 1.), (lines['L046'][0], G_('ragnarok'), 1.), ('#L053', G_('shooter'), 1.), ('%war', G_('impact'), 1.), ('#L061', G_('hourglass'), 1.), ('#L066', G_('origin'), 1.), (lines['L070'][0], G_('narrow'), 1.), (lines['L074'][0], G_('gods'), 1.), ('#L079', G_('proud'), 1.), ('%grief', G_('dice'), 1.), ('%crown', G_('legions'), 1.), (lines['L091'][0], G_('eternity'), 1.)]
HOLES = [('~wait', .3, P.SIL['~wait'] - .3), ('~silence', .1, lines['L043'][0] - lines['~silence'][0] - .06), ('~door', .4, P.SIL['~door'] + .1), ('L090', -.3, 0.), ('L091', -.3, 0.)]      # near silence
def pick(a, need, hits):
    """where to start a track of which `need` seconds are used: a strong onset must land on every hit (seconds from the start), the rest should be strong too"""
    e = np.sqrt((a[:len(a) // 4800 * 4800] ** 2).mean(1).reshape(-1, 4800).mean(1)); n = int(need * 10)
    if len(e) <= n + 5: return 0.
    m = np.convolve(e, np.ones(n) / n, 'valid'); q = m / m.max()
    for h in hits:
        k = int(round(h * 10)); f = lambda i: e[i + k:i + k + 22].mean() + .8 * max(0., e[i + k:i + k + 3].mean() - (e[max(0, i + k - 6):i + k].mean() if i + k else 0)); v = np.array([f(i) for i in range(len(m))]); q = q + 1.2 * v / v.max()
    i = int(np.argmax(q)); w = a[int(max(0, i / 10 + (hits[0] if hits else 0) - .15) * SR):int((i / 10 + (hits[0] if hits else 0) + .15) * SR)]; r = np.sqrt((w[:len(w) // 480 * 480] ** 2).mean(1).reshape(-1, 480).mean(1)); return max(0., i / 10 + (int(np.argmax(np.diff(r))) + 1) / 100 - min(.15, i / 10 + (hits[0] if hits else 0)))
def shelf(a, ref):
    """match the long-term tone of a to ref (1/2-octave, +-7 dB), so face and voiceover sound like one microphone"""
    def sp(x): x = x.mean(1); k = 8192; w = np.hanning(k); f = [np.abs(np.fft.rfft(x[i:i + k] * w)) ** 2 for i in range(0, len(x) - k, k // 2)]; e = np.array([q.sum() for q in f]); return np.mean([q for q, v in zip(f, e) if v > np.percentile(e, 40)], 0)
    A, B = sp(a), sp(ref); fr = np.fft.rfftfreq(8192, 1 / SR); c = 70 * 2 ** (np.arange(0, 16.5) / 2); g = [10 * np.log10(B[(fr > q / 1.25) & (fr < q * 1.25)].mean() / A[(fr > q / 1.25) & (fr < q * 1.25)].mean()) for q in c]; g = np.array(g); g -= g[4:11].mean(); g = np.clip(np.convolve(np.pad(g, 1, 'edge'), [.25, .5, .25], 'valid'), -7, 7); print('face EQ dB', dict(zip(c.astype(int).tolist(), g.round(1).tolist())))
    n = len(a); F = np.fft.rfftfreq(n, 1 / SR); G = 10 ** (np.interp(np.log2(np.maximum(F, 20)), np.log2(c), g) / 20) * (1 / (1 + (75 / np.maximum(F, 1)) ** 6)) ** .5; return np.fft.irfft(np.fft.rfft(a, axis=0) * G[:, None], n, axis=0).astype(np.float32)
from scipy.ndimage import uniform_filter1d
_uf = lambda a, k: np.maximum(uniform_filter1d(np.asarray(a, np.float64), k, mode='constant'), 0)      # same moving average as np.convolve, much faster on a long track
def comp(a, th=-20, ratio=2.2):
    e = np.sqrt(_uf((a ** 2).mean(1), 960) + 1e-10); g = np.minimum(0, (th - 20 * np.log10(e)) * (1 - 1 / ratio)); return a * (10 ** (_uf(g, 960) / 20))[:, None].astype(np.float32)
from scipy.ndimage import uniform_filter1d
def smooth(x, sec): k = max(3, int(sec * SR / 2)); return uniform_filter1d(uniform_filter1d(np.asarray(x, np.float64), k), k).astype(np.float32)      # triangle window of `sec` seconds
CINE = os.environ.get('CINE', 'clean')                                       # his own voice: clean = no pitch change, no room, only clarity (Hassan, 29 Dec 2026: the film sound hid words) | film | trailer | ''
BED, PEAK = -22.5, 1.5                                                      # dB against the speaking level: under the story / in a swell
def hold(n):
    """1 while he tells the story, short gaps between sentences included; 0 only inside the planned swells and long gaps"""
    m = np.ones(n, np.float32)
    for _, a, h, b, e in P.SWELL: m[int(a * SR):int(e * SR)] = 0
    return smooth(m, .5)
def calm(g):
    """a gain that goes down in time and comes back slowly: lowest value within .6 s, then smoothed"""
    h = 2400; k = np.minimum.reduceat(g, np.arange(0, len(g), h)); k = np.minimum.reduce([np.roll(k, q) for q in range(-12, 13)]); return np.interp(np.arange(len(g)) / h - .5, np.arange(len(k)), uniform_filter1d(uniform_filter1d(k, 9), 9)).astype(np.float32)
def approach(n):
    """tails of older effects do not jump up when he stops talking before a swell: they open with it, up to the hit"""
    g = np.ones(n, np.float32)
    for _, _, h, *_ in P.SWELL:
        e = max([x['t'] + x['e'] - x['s'] for x in speech if x['t'] < h] + [0.])
        if .2 < h - e < 3: i, j = int((e - .03) * SR), int(h * SR); u = np.linspace(0, 1, j - i, dtype=np.float32); g[i:j] = 10 ** (-22 * (1 - u) / 20)
    return g[:, None]
def score(mus, R0, n):
    """steady bed (slow leveller, 8 s) and professional swells: slow rise, hit, loud, slow fall that ends before the first word"""
    hop = 480; m = n // hop; e = (mus[:m * hop] ** 2).mean(1).reshape(-1, hop).mean(1); w = np.hanning(801); slow = np.sqrt(np.convolve(e, w / w.sum(), 'same') / np.convolve(np.ones(m), w / w.sum(), 'same')); ref = np.median(slow[slow > 1e-4])
    bed = np.clip(R0 * 10 ** (BED / 20) / np.maximum(slow, 1e-5), R0 * 10 ** (BED / 20) / ref * .45, R0 * 10 ** (BED / 20) / ref * 1.8); G = uniform_filter1d(20 * np.log10(bed), 250); t = np.arange(m) * hop / SR; S_ = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1)); W_ = np.zeros(m); X_ = np.full(m, -99.)
    for i, (nm, a, h, b, f) in enumerate(P.SWELL):
        q = (t >= h) & (t < b); top = 20 * np.log10(R0 * 10 ** (PEAK / 20) / np.sqrt(e[q].mean() + 1e-12)); pre = (t >= h - .8) & (t < h); top0 = min(20 * np.log10(R0 * 10 ** ((PEAK - 3) / 20) / np.sqrt(e[pre].mean() + 1e-9)), top + 6)
        w = np.where(t < h, S_((t - a) / (h - a)) if nm != 'L009_ch' else (t > a) * 1., np.where(t < b, 1, 1 - S_((t - b) / max(f - b, .01)) if f > b else (t < f) * 1.)); g = np.where(t < h, top0, top); z = (t >= a) & (t < f); G[z] = G[z] * (1 - w[z]) + g[z] * w[z]; W_[z] = w[z]
    k = 7; G = np.convolve(np.pad(G, 3, 'edge'), np.ones(k) / k, 'valid'); g = np.interp(np.arange(n) / SR, t, G); return mus * (10 ** (g / 20)).astype(np.float32)[:, None], g.astype(np.float32)
def audio(out):
    n = int((total + .2) * SR); voice, fxb, amb, mus, chars = [np.zeros((n, 2), np.float32) for _ in range(5)]; rms = lambda a: float(np.sqrt((a ** 2).mean()) + 1e-9)
    FL = [l for l in P.ORDER if l in P.FC]; VL = [l for l in P.ORDER if l[0] in 'LV' and l not in P.FC and l not in P.VOICE]; src = {l: load(P.apath(l)) for l in FL + VL + list(P.VOICE)}; vo = np.concatenate([src[l] for l in VL]); fa = np.concatenate([src[l] if l not in P.CLAP else src[l] * (np.arange(len(src[l])) < (P.CLAP[l] - .05) * SR)[:, None] for l in FL]).astype(np.float32); fa = comp(shelf(fa, vo)); i = 0; clapsrc = {l: load(V + f'face-audio-raw/{l}.wav') for l in P.CLAP}
    for l in FL: src[l] = fa[i:i + len(src[l])]; i += len(src[l])
    R0 = rms(vo[np.abs(vo).max(1) > .02])
    HD = {l: load(V + f'voice_head/{l}.wav') for l in json.load(open(V + 'voice_head/heads.json'))}      # soft first sounds, played in the quiet just before the line
    for x in speech:
        l, cl = x['id'], x.get('clap'); ch = l in P.VOICE
        if cl: c = P.CLAP[l]; a = clapsrc[l][int((c - .05) * SR):int((c + .42) * SR)].copy(); a *= .75 / np.abs(a).max()      # his real clap; the second one is far from the microphone, so the first one's sound stands in
        else: a = src[l][int(x['s'] * SR):int(x['e'] * SR)].copy(); q = np.abs(a).max(1); act = a[q > q.max() * .06]; a *= float(np.clip(R0 / rms(act) * .97, .2, 8))
        g0 = 1. if cl else float(np.clip(R0 / rms(act) * .97, .2, 8)); hd = HD.get(l) if not cl and x['s'] == 0 else None
        if hd is not None: hd = hd * g0; hn = len(hd) - 1440; hd[:576] *= np.linspace(0, 1, 576)[:, None]; place(voice, hd, x['t'] - hn / SR, 1.)
        fi, fo = int(.012 * SR), int(.05 * SR); a[:fi] *= np.linspace(0, 1, fi)[:, None]; a[-fo:] *= np.linspace(1, 0, fo)[:, None]; place(chars if ch else voice, a, x['t'], 1.)
    if CINE: import cinevoice; voice = cinevoice.cine(voice, CINE, [(clap_t(l) - .10, clap_t(l) + .70) for l in ('L001', 'L090')]).astype(np.float32)
    voice += chars
    ev = all_events(segs, ov); miss = sorted({e['sfx'] for e in ev if e['sfx'] not in RN.SFXMAP and e['sfx'] != 'cine'}); assert not miss, miss
    cine = np.zeros((n, 2), np.float32); hero = np.zeros((n, 2), np.float32); sigb = np.zeros((n, 2), np.float32); LV = {'c_hheavy': .25, 'c_hdeep': .22, 'c_hrev': .21, 'braam': .17, 'boom1': .16}
    for e in ev:
        if e['sfx'] == 'cine':
            kind, names = e['kind'].split(':')
            for x in names.split():
                if kind == 'cine_rise':
                    nm, pk = RISE[x]; h = next(q[2] for q in P.SWELL if q[2] > e['t']); d = h - max(0, e['t']); a = sfx(nm)[int((pk - d) * SR):int((pk + .12) * SR)].copy(); f = int(d * .7 * SR); a[:f] *= (np.linspace(0, 1, f)[:, None] ** 1.6).astype(np.float32); f = int(.12 * SR); a[-f:] *= np.linspace(1, 0, f)[:, None]; place(cine, a / (np.abs(a).max() + 1e-6), h - d, .14)
                else: a = sfx(x); o = np.argmax(np.abs(a).max(1) > .35); o = max(0, o - int(.01 * SR)); a = a[o:o + int(5 * SR)].copy(); a[:240] *= np.linspace(0, 1, 240)[:, None]; place(cine, a / (np.abs(a).max() + 1e-6), e['t'], LV[x])
            continue
        nm, g = RN.SFXMAP[e['sfx']]
        if nm in HERO: a = sfx(nm).copy(); place(hero, a / (float(uniform_filter1d((a ** 2).mean(1), int(.08 * SR)).max()) ** .5 + 1e-6) * R0 * 1.5 * g, e['t'], 1.); continue
        if e['kind'].startswith(('sig:', 'sigev:')): a = RN.sfx_cut(nm, e.get('dur')); place(sigb, a / (float(uniform_filter1d((a[:int(.7 * SR)] ** 2).mean(1), int(.08 * SR)).max()) ** .5 + 1e-6) * R0 * .55, max(0, e['t']), 1.); continue      # the sounds of a signature scene are always heard: 12 dB under the voice
        a = RN.sfx_cut(nm, e.get('dur')); place(fxb, a / (rms(a[:int(.25 * SR)]) * 9 + .35), max(0, e['t']), g)
    nsc = 0
    for s in segs:
        q = scene_sound(s)
        if not q: continue
        nm, g = q; d = s['dur'] + .12; a = synth(nm, d) if nm in ('tick', 'clock', 'rain', 'engine', 'train', 'gallop_moto') else None
        if a is None: a = sfx(nm); one = nm in ('cannon', 'f_volley', 'f_stamp', 'f_neigh', 'f_arrow', 'coins', 'flag', 'f_paper', 'f_door', 'snort', 'cage', 'chess', 'slide', 'braam', 'heart', 'bells'); a = (a if one else np.tile(a, (int(np.ceil(d * SR / len(a))), 1)))[:int(d * SR)].copy()
        else: a = np.repeat(a[:, None], 2, 1).astype(np.float32)
        a = a / (rms(a) * 6 + .15); f = min(len(a) // 3, int(.18 * SR)); a[:f // 3] *= np.linspace(0, 1, f // 3)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]; place(amb, a, s['t0'], g); nsc += 1
    HIT = {a: h for a, _, h, *_ in P.SWELL}; cues = [(t if isinstance(t, float) else HIT.get(t, lines[t][0]) if t != 'TRAILER' else lines[t][0], p, g) for t, p, g in MUSIC]; hits = sorted(HIT.values())
    for i, (t0, p, g) in enumerate(cues):
        last = i + 1 == len(cues); t1 = total if last else cues[i + 1][0]; on, off = any(abs(t0 - h) < .02 for h in hits), any(abs(t1 - h) < .02 for h in hits); fo = 2.5 if last else .10 if off else .5; pre = 0. if on or i == 0 else .25
        a = load(p); need = t1 - t0 + pre + (0 if off or last else .25); s0 = pick(a, need, [h - t0 + pre for h in hits if t0 - .02 < h < t1 - .1]); a = a[int(s0 * SR):int((s0 + need) * SR)].copy(); assert len(a) > need * SR - 200, (p, len(a) / SR, need)
        _h = SR // 20; _e = np.sqrt((a[:len(a) // _h * _h] ** 2).mean(1).reshape(-1, _h).mean(1)); _f, _s = uniform_filter1d(_e, 5), uniform_filter1d(_e, 80); _g = np.minimum(1, _s * 1.12 / (_f + 1e-6)); _tt = t0 - pre + np.arange(len(_g)) / 20; _g[np.any([(_tt > h - 2) & (_tt < h + 3) for h in hits], 0)] = 1; _g = uniform_filter1d(_g, 5); a = a * np.interp(np.arange(len(a)) / _h, np.arange(len(_g)) + .5, _g)[:, None].astype(np.float32)      # a loud bar inside a track is leaned back, so a gap between two lines never jumps up
        a *= .16 / rms(a); fi, fo = int((.012 if on or i == 0 else .35) * SR), int(fo * SR); a[:fi] *= np.linspace(0, 1, fi)[:, None]; a[-fo:] *= np.linspace(1, 0, fo)[:, None]; place(mus, a, t0 - pre, g); print('music', round(t0, 1), round(t1 - t0, 1), os.path.basename(p), 'from', round(s0, 1))
    env = np.ones(n, np.float32)
    for l, a, b in HOLES: env[int((lines[l][0] + a) * SR):int((lines[l][0] + b) * SR)] = 0
    for l in ('L001', 'L090'): c = clap_t(l); env[int((c - .04) * SR):int(OUT[l] * SR)] = 0
    hole = smooth(env, .22); mus *= hole[:, None]
    sp = np.zeros(n, np.float32)
    for x in speech:
        if not x.get('clap'): sp[max(0, int((x['t'] - .05) * SR)):int((x['t'] + x['e'] - x['s'] + .02) * SR)] = 1
    sp = uniform_filter1d(sp, int(.16 * SR)); db = lambda a: (10 ** (a / 20)).astype(np.float32)[:, None]
    # the music has ONE steady level under the story and rises only in the planned swells; effects stay >= 11 dB under every spoken word
    hop = 2400; lv = lambda a: np.sqrt((a[:n // hop * hop] ** 2).mean(1).reshape(-1, hop).mean(1)); Lv = lv(voice); Lw = _uf(np.maximum(Lv, R0 * .25), 7); mus, mg = score(mus, R0, n); 
   
    held = hold(n); am = amb * .36 * db(-7 * held); fx = fxb * .5 * db(-7 * sp); Lf, Lm = lv(fx + am), lv(mus)
    T = np.arange(n) / hop - .5; gf = np.where(np.interp(T, np.arange(len(Lv)), np.ones(len(Lv))) > 0, np.interp(T, np.arange(len(Lv)), np.minimum(1, Lw * 10 ** (-19 / 20) / (Lf + 1e-6))), 1); g1 = 1 - sp * (1 - gf); fx *= g1[:, None].astype(np.float32); am *= calm(g1)[:, None]  # background sound of a scene: one calm level, it never jumps up in a small gap
    spw = smooth(sp, .5); cine *= (10 ** (-17 * spw / 20)).astype(np.float32)[:, None]; fx += cine
    Lb, Lv = lv(fx + am + mus), lv(voice); ref = np.percentile(Lv[sp[hop // 2::hop][:len(Lv)] > .6], 85); nd = np.where(Lv > ref * 10 ** (-17 / 20), np.minimum(1, Lv * 10 ** (-13 / 20) / (np.maximum.reduce([np.roll(Lb, q) for q in (-1, 0, 1)]) + 1e-6)), 1); nd = np.minimum.reduce([np.roll(nd, q) for q in (-2, -1, 0, 1, 2)]); gl = np.interp(T, np.arange(len(nd)), nd)[:, None].astype(np.float32); fx *= gl; fx *= approach(n); am *= calm(gl[:, 0])[:, None]; fx += am; q = np.maximum(.75, nd); q = uniform_filter1d(uniform_filter1d(np.minimum.reduce([np.roll(q, k) for k in range(-6, 7)]), 13), 13); mus *= np.interp(T, np.arange(len(q)), q)[:, None].astype(np.float32)   # effects are held under every word; the music may only lean back 2.5 dB, slowly, so it never pumps
    MG_ = np.full(len(Lv), 10 ** (-9.5 / 20)); [MG_.__setitem__(slice(int(e['t'] * 20) - 1, int(e['t'] * 20) + (18 if e['sfx'] == 'arrowstorm' else 9)), 10 ** ((1.5 if e['sfx'] == 'arrowstorm' else -3 if e['sfx'] == 'mud' or False else .5 if (e['sfx'] == 'blood' and lines['L056'][0] < e['t'] < lines['L067'][1]) else -5.) / 20)) for e in ev if e['sfx'] in ('mud', 'riphero', 'arrowstorm', 'freeze', 'burnhero', 'splat', 'blood')]      # the hit itself may come a little closer to the voice
    Lh = lv(hero); Lhm = np.maximum.reduce([np.roll(Lh, q) for q in (-1, 0, 1)]); gh = np.where(Lv > ref * 10 ** (-17 / 20), np.minimum(1, Lv * MG_ / (Lhm + 1e-6)), 1); gh = np.minimum.reduce([np.roll(gh, q) for q in (-1, 0, 1)]); hero *= np.interp(T, np.arange(len(gh)), gh)[:, None].astype(np.float32); fx += hero; Lh = lv(sigb); Lh = np.maximum.reduce([np.roll(Lh, q) for q in (-1, 0, 1)]); gh = np.where(Lv > ref * 10 ** (-17 / 20), np.minimum(1, Lv * 10 ** (-13 / 20) / (Lh + 1e-6)), 1); gh = np.minimum.reduce([np.roll(gh, q) for q in (-1, 0, 1)]); fx += sigb * np.interp(T, np.arange(len(gh)), gh)[:, None].astype(np.float32); sf.write(V + 'au/stem_hero.wav', hero, SR, subtype='PCM_24')
    Lx = lv(fx + 0); Lm2 = lv(mus); Lx = np.maximum(Lx, uniform_filter1d(Lx, 3)); room = np.sqrt(np.maximum((np.minimum(Lv, uniform_filter1d(Lv, 3)) * 10 ** (-7 / 20)) ** 2 - Lm2 ** 2, (Lv * .2) ** 2)); gz = np.where(np.maximum.reduce([Lv, np.roll(Lv, 1), np.roll(Lv, -1)]) > ref * 10 ** (-15 / 20), np.minimum(1, room / (Lx + 1e-6)), 1); gz = np.minimum.reduce([gz, np.roll(gz, -1), np.roll(gz, 1)]); fx *= np.interp(T, np.arange(len(gz)), gz)[:, None].astype(np.float32)      # last safety: no hit ever comes closer than 7 dB to a spoken word
    mix = voice + fx + mus; w = V + 'au/'; sf.write(w + 'stem_voice.wav', voice, SR, subtype='PCM_24'); sf.write(w + 'stem_amb.wav', am, SR, subtype='PCM_24'); sf.write(w + 'stem_fx.wav', fx, SR, subtype='PCM_24'); sf.write(w + 'mix_raw.wav', mix, SR, subtype='FLOAT'); np.savez_compressed(w + 'levels.npz', v=Lv, f=lv(fx), m=lv(mus), sp=sp[::hop], mg=mg[::hop], hole=hole[::hop], c=lv(cine), a=lv(am))
    o = subprocess.run(['ffmpeg', '-i', w + 'mix_raw.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(o[o.rfind('I:') + 2:].split()[0]); g = -13.1 - I
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w + 'mix_raw.wav', '-af', f'volume={g}dB,aresample=192000,alimiter=limit=0.74:level=false:attack=1.5:release=60,aresample=48000', '-c:a', 'pcm_s24le', out])
    json.dump(dict(events=ev, speech=speech, lines=lines, total=total, voice_mode=CINE, scenes_with_sound=nsc, swells=[list(map(lambda v: v if isinstance(v, str) else float(v), x)) for x in P.SWELL], segs=[dict(t0=s['t0'], dur=s['dur'], kind=type(s['shot']).__name__, n=str(getattr(s['shot'], 'n', '')), lid=s['lid'], clip=has_clip(s['shot']), face=bool(s.get('face'))) for s in segs]), open(V + 'timeline.json', 'w'), default=str)
    print('events', len(ev), 'scene sounds', nsc, 'raw I', I)
def has_clip(x):
    """True when the picture of this shot is a real moving clip (clips/<name>.mp4), not a living still"""
    return type(x).__name__ not in ('Ex', 'Face', 'Map50', 'End') and (type(x).__name__ == 'Clip' or type(getattr(x, 'sh', None)).__name__ == 'Clip')
if __name__ == '__main__':
    if '--audio' in sys.argv: audio(sys.argv[2])
    elif '--plan' in sys.argv: print(total, len(segs), len(all_events(segs, ov)))
    elif "--none" in sys.argv: pass
    else: a, b, out = float(sys.argv[1]), min(float(sys.argv[2]), total), sys.argv[3]; render(segs, ov, out, a, b)
