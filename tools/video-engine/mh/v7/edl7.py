"""Shot table -> v7 chapter configs (ch12_v7.json, ch310_v7.json)."""
import json, re, sys
sys.path.insert(0, '/home/claude/channel/videos/42-mata-hari')
ns = {}; exec(open('/home/claude/channel/videos/42-mata-hari/shot_table.py').read().split('\nfor ')[0].split('\nprint')[0], ns)
T = ns['T']
NEW = {6:'a6_bailiffs',8:'L8_parlour',10:'a10_macleod',17:'a17_cradle',20:'a20_glass',21:'L21_bedside',25:'L25_jeanne',
 35:'a35_stage',48:'a48_money',54:'a54_dossier',55:'a55_surveil',57:'L57_maslov',65:'a65_generals',67:'L67_ladoux',
 73:'L73_ladoux_report',74:'L74_kalle_tel',75:'a75_radio',77:'a77_codebreak',78:'L78_kalle_smirk',82:'a82_arrest',
 85:'a85_mutiny',86:'a86_ministers',88:'L88_doors',94:'L94_mornet_old',97:'a97_jury',101:'L101_letter',109:'a109_hall',
 110:'a110_ladoux',112:'L112_ladoux_gate',113:'a113_jeanne',114:'L114_ship',115:'a115_archive',116:'a116_historians',
 119:'L119_statue',128:'a128_napoleon',129:'L129_napoleon',5:'v_hatshop',7:'w_funeral'}
ARCH = {'1900':'arch/Margaretha_Geertruida_MacLeod-Zelle_in_the_Dutch_East_Indies_-_1900.jpg','1905':'arch/Mata_Hari_(1905).jpg',
 'GUIMET':'arch/Mata_Hari_dancing_in_the_Musée_Guimet_(1905)_-_1.jpg','1915':'arch/Mata-Hari_1915.jpg','EXEC':'arch/The_Execution_of_Mata_Hari.jpg'}
old = {c: json.load(open(f'/home/claude/mh/{c}.json')) for c in ('ch12', 'ch310')}
def nearest(cfg, t, kinds, tol=4.0):
    c = [s for s in cfg['shots'] if s[1] in kinds and abs(s[0] - t) <= tol]
    return min(c, key=lambda s: abs(s[0] - t)) if c else None
def gspec(desc, md):
    d = desc
    if 'CHAPTER' in d:
        m = re.search(r"CHAPTER (\w+) card '([^']+)'", d) or re.search(r"CHAPTER (\w+)", d)
        title = m.group(2) if m and m.lastindex >= 2 else ''
        return {'g': 'chapter', 'num': m.group(1), 'title': title}
    if 'FREEZE' in d:
        m = re.search(r"'([^']+)'", d); return {'g': 'freeze', 'text': m.group(1) if m else 'GEORGES LADOUX · FRENCH COUNTER-INTELLIGENCE'}
    if 'Split' in d or 'split' in d: return {'g': 'split', 'desc': d}
    if 'COUNTER' in d: return {'g': 'counter', 'desc': d}
    if 'EVIDENCE' in d: return {'g': 'evidence', 'desc': d}
    if 'MYTH' in d: return {'g': 'myth', 'desc': d}
    if 'Quote' in d: return {'g': 'quote', 'desc': d}
    if 'HERO' in d: m = re.search(r"'([^']+)'", d); return {'g': 'hero', 'text': m.group(1)}
    return {'g': 'card', 'desc': d}
out = {}
for c in ('ch12', 'ch310'):
    cfg = old[c]; a0, a1 = cfg['ranges'][0][0] - 1, cfg['ranges'][-1][1] + 1
    shots = []
    for i, (ts, line, k, desc, who) in enumerate(T):
        t = float(ts); md = i + 1
        if not (a0 <= t <= a1): continue
        bg = re.findall(r'\b([xwv]_[a-z0-9_]+)', desc)
        if md in NEW: s = [t, 'v', NEW[md], 0.2, 1.0, 1.0, 1.08]
        elif k == 'X' and bg: s = [t, 'v', bg[0], 0.3, 1.0, 1.0, 1.08]
        elif k in 'MF':
            s = nearest(cfg, t, ('map',) if k == 'M' else ('face',)) or [t, 'face'] if k == 'F' else nearest(cfg, t, ('map',), 8)
            s = list(s); s[0] = t
        elif k == 'R':
            key = '1900' if 'c.1900' in desc else 'GUIMET' if 'Guimet' in desc else 'EXEC' if 'execution' in desc else '1915' if '1915' in desc else None
            if key: s = [t, 'arc', ARCH[key], {'1900':'MARGARETHA ZELLE · c.1900 · REAL PHOTO','GUIMET':'MUSÉE GUIMET · 1905 · REAL PHOTO','EXEC':'VINCENNES · 15 OCT 1917 · PRESS PHOTO','1915':'MATA HARI · 1915 · REAL PHOTO'}[key], 'x_dawn']
            elif md == 83 or 'arrest' in desc: s = [t, 'v', 'a82_arrest', 1.5, 1.0, 1.0, 1.08]
            else: s = [t, 'g', {'g': 'doc', 'desc': desc}]
        elif k in 'NP':
            fb = 'x_war1914' if '1914' in desc else 'x_trenches' if 'trench' in desc else 'x_eiffel' if 'Eiffel' in desc else None
            s = [t, 'v', fb, 0.3, 1.0, 1.0, 1.08] if fb else [t, 'g', {'g': 'doc', 'desc': desc}]
        elif k == 'G':
            g = gspec(desc, md); g['bg'] = bg[0] if bg else None; s = [t, 'g', g]
        else: s = [t, 'v', bg[0] if bg else 'x_dawn', 0.3, 1.0, 1.0, 1.08]
        s.append(md); shots.append(s)
    # hook/pre-range shots of old cfg before first table time are kept
    first = min(x[0] for x in shots)
    pre = [s for s in cfg['shots'] if s[0] < first]
    out[c] = pre + shots
    print(c, len(pre), 'pre +', len(shots))
json.dump(out, open('/home/claude/mh/v7/shots_v7.json', 'w'), indent=0, ensure_ascii=False)
