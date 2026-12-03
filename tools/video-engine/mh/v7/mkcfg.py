import json
W = sorted(json.load(open('words2.json')))
def ws(t):  # first word start at/after t-0.4
    return min((w[0] for w in W if w[0] >= t - 0.4), key=lambda x: abs(x - t)) - 0.12
def we(t):  # word end nearest t
    return min(W, key=lambda w: abs(w[1] - t))[1] + 0.06
SH = json.load(open('v7/shots_v7.json'))
CHS = [(111.5, 'I', 'THE DUTCH GIRL', 'LEEUWARDEN · 1876'), (174.6, 'II', 'JAVA', 'DUTCH EAST INDIES · 1897'),
       (244.7, 'III', 'THE DANCE', 'PARIS · 1905'), (304.0, 'IV', 'WAR', 'BERLIN · 1914'), (334.3, 'V', 'AGENT H-21', 'THE HAGUE · 1916'),
       (375.2, 'VI', 'THE TRAP', 'PARIS · 1916'), (427.2, 'VII', 'MADRID', 'SPAIN · 1916'), (484.9, 'VIII', 'THE TRIAL', 'PARIS · 1917'),
       (651.1, 'IX', 'DAWN AT VINCENNES', '15 OCTOBER 1917'), (718.0, 'X', 'THE SECRET FILES', 'PARIS · 2017')]
BEATS = [(128.7, 1.2), (132.16, 1.0), (190.8, 1.5), (201.42, 0.8), (224.5, 0.9), (470.4, 0.9), (482.98, 1.3), (628.66, 1.4),
         (630.7, 1.3), (696.36, 0.9), (731.56, 0.7), (779.32, 0.6)]
out = {}
for c, rng in (('ch12', [[111.1, 141.85], [148.6, 201.85], [206.4, 224.75]]),
               ('ch310', [[244.6, 265.3], [284.2, 322.4], [334.2, 494.1], [499.3, 523.3], [540.4, 564.2], [620.4, 636.7], [645.5, 731.9], [741.3, 779.7], [785.8, 826.9]])):
    old = json.load(open(f'{c}.json'))
    shots = [s for s in SH[c] if s[0] >= rng[0][0] - 0.01]
    shots[0][0] = rng[0][0]
    # remove consecutive duplicate starts (keep graphic first then content)
    sh2 = []
    for s in shots:
        if sh2 and abs(sh2[-1][0] - s[0]) < 0.05:
            if sh2[-1][1] == 'g' and sh2[-1][2].get('g') == 'chapter': sh2[-1] = s; continue
            s[0] += 1.6
        sh2.append(s)
    gaps = []
    for t, n, ti, sub in CHS:
        if rng[0][0] - 1 <= t <= rng[-1][1]:
            g = rng[0][0] if t < rng[0][0] + 1 else ws(t)
            gaps.append([round(g, 3), 2.4, f'ch:{n}|{ti}|{sub}'])
    for t, d in BEATS:
        if rng[0][0] <= t <= rng[-1][1]: gaps.append([round(we(t), 3), d, 'beat'])
    # captions: drop those inside graphic shots or map shots that already label the place
    gwin = [(s[0], sh2[k + 1][0] if k + 1 < len(sh2) else 9e9) for k, s in enumerate(sh2) if s[1] in ('g', 'map')]
    caps = [cp for cp in old['caps'] if not any(a - 0.2 <= cp[0] < b for a, b in gwin) and cp[0] >= rng[0][0]]
    print(c, 'caps', len(old['caps']), '->', len(caps))
    mus = {'ch12': [[0, 'lyria_theme', 0], [126.6, 'c_dread', 40], [174.5, 'c_dread', 0], [183.0, 'lyria_grief', 0], [206.3, 'c_rise', 47]],
           'ch310': [[0, 'lyria_theme', 28], [304.0, 'c_rise', 0], [334.2, 'c_dread', 0], [375.0, 'm_dread', 20], [427.1, 'c_dread', 95],
                     [484.8, 'm_dread', 60], [540.4, 'lyria_trial', 0], [629.0, 'lyria_grief', 18], [651.0, 'lyria_finale', 0],
                     [717.8, 'lyria_theme', 0], [803.9, 'c_rise', 47]]}[c]
    sil = [s for s in old.get('silence', []) if s[0] >= rng[0][0]] + ([[628.7, 1.6], [483.0, 1.3], [676.0, 1.4]] if c == 'ch310' else [[190.85, 1.5]])
    out[c] = {'ranges': rng, 'shots': sh2, 'gaps': sorted(gaps), 'caps': caps, 'music': mus, 'silence': sil, 'stamps': []}
json.dump(out, open('v7/cfg7.json', 'w'), indent=0, ensure_ascii=False)
for c in out: print(c, [g[:2] + [g[2][:12]] for g in out[c]['gaps']])
