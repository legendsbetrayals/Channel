"""Video 45 - Che Guevara. Timeline from seq.json + shot plan. Built on plan44 (engine v2) + CU locked text (cutext) + 4K face key."""
import json, re, sys, os, math, difflib, numpy as np, cv2
sys.path.insert(0, '/home/claude/le2')
from core import *
from maps import MapShot
from elements import BoardShot, StillShot, ClipShot, Reader, room, card_img
from explain import _bg, alive
import cutext as CT
V = '/home/claude/v45/'; ST = V + 'st/up/'; CL = V + 'clips/'; AR = V + 'arch/'
SEQ = {x['id']: x for x in json.load(open(V + 'seq.json'))}
VOW = json.load(open(V + 'vo_raw.json')); FW = json.load(open(V + 'face_raw.json'))
GAP, BEAT = 0.22, 0.6
REVEAL_BEFORE = {'L007', 'L026', 'L036', 'L045', 'L059', 'L062', 'L065', 'L074', 'L075', 'L078'}
CHE = {'L002': 'If my final hour finds me under other skies, my last thought will be of this people, and especially of you.',
       'L016': 'I say farewell to you, to the comrades, to your people, who now are mine.',
       'L028': "The party is already taking up arms against us, and I don't know where it will end.",
       'L054': 'An old woman herding goats... we have little hope she will stick to her promise.'}

def S(k, **kw): return ('S', ST + k + '.jpg', kw)
def C(k, **kw): return ('V', CL + k + '.mp4', kw)
def A(k, **kw): return ('A', AR + k, kw)
# ---------------------------------------------------------------- CU-style explainer shots (locked text system)
class CUShot:
    """dark grid moment with one CU template; fn(fr, t) draws it"""
    def __init__(s, dur, fn, ev, bg=None): s.dur, s.fn, s.ev, s.bg = dur, fn, ev, bg
    def frame(s, t):
        if s.bg is not None:
            fr = s.bg.frame(t).copy(); fr *= 0.35
        else: fr = CT.grid_bg().copy()
        s.fn(fr, t); return alive(fr, t, 0.0)
def big(d, a, kw, label, num, sub, col=CT.WH): return CUShot(d, lambda fr, t: CT.big_number(fr, t, a, kw, label, num, sub, 0.0, col), [(0.0, 'grid_in', 'whoosh_soft'), (0.3, 'number', 'hit'), (0.8, 'sub', 'type_short')])
def quote(d, lines, who, bg=None): return CUShot(d, lambda fr, t: CT.quote_centre(fr, t, lines, who, 0.1), [(0.0, 'quote_in', 'whoosh_soft'), (0.1, 'quote_mark', 'pop'), (0.6, 'quote_words', 'type_short')], bg)
def vs(d, kick, la, ln, lu, ra, rn, ru): return CUShot(d, lambda fr, t: CT.vs_split(fr, t, kick, la, ln, lu, ra, rn, ru, 0.0), [(0.0, 'vs_in', 'whoosh_soft'), (0.4, 'vs_left', 'hit'), (0.9, 'vs_right', 'hit')])
def chap(d, n, a, kw, cur, bg): return CUShot(d, lambda fr, t: CT.chapter_title(fr, t, n, a, kw, NAMES, cur, 0.0), [(0.0, 'chapter', 'whoosh2'), (0.3, 'chapter_hit', 'hit')], bg)
NAMES = ['THE FRIEND', 'THE PARTY', 'THE ARTIST', 'THE FARMER', 'THE LAST NIGHT']

class Ring:
    """closing red ring on a still: 650 soldiers tighten around 17 men (heartbeat sfx)"""
    def __init__(s, base, dur, label): s.b, s.dur, s.label = base, dur, label; s.ev = base.ev + [(0.2, 'ring', 'riser'), (dur * 0.5, 'heartbeat', 'heartbeat'), (dur * 0.85, 'ring_hit', 'hit')]
    def frame(s, t):
        fr = s.b.frame(t) * 0.7; u = eout(min(1, t / (s.dur * 0.85))); r = int(620 - 430 * u); cx, cy = W // 2, H // 2 + 20
        for k in range(3): cv2.circle(fr, (cx, cy), r + k * 6, (40, 40, 235), 3 - k, cv2.LINE_AA)
        for i in range(36):
            a = i / 36 * 2 * math.pi + t * 0.2; cv2.circle(fr, (int(cx + r * math.cos(a)), int(cy + r * math.sin(a))), 6, (50, 50, 240), -1, cv2.LINE_AA)
        for i in range(17):
            a = i / 17 * 2 * math.pi; cv2.circle(fr, (int(cx + 70 * math.cos(a)), int(cy + 50 * math.sin(a))), 7, (60, 214, 255), -1, cv2.LINE_AA)
        CT.kicker(fr, s.label, W / 2, 900, t, 0.3); return fr

# ---------------------------------------------------------------- 4K-keyed face (fg premultiplied + alpha), slow alternating zoom
_fbg = {}
def face_bg(t):
    if 'b' not in _fbg:
        z = 0.62; cx, cy = 2300, 1150; Am = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
        b = cv2.warpAffine(room(), Am, (W + 120, H + 60), borderMode=cv2.BORDER_REFLECT)
        che = cv2.imread(AR + 'mena.jpg'); spr = card_img('photo', 300, 380, che, 'CASE 45', tag='Che Guevara')
        al = spr[..., 3:4] / 255; x0, y0 = 1420, 180; h_, w_ = spr.shape[:2]; b[y0:y0 + h_, x0:x0 + w_] = b[y0:y0 + h_, x0:x0 + w_] * (1 - al) + spr[..., :3] * al
        spr2 = card_img('doc', 280, 200, None, 'BOLIVIA 1967', lines=['5 SUSPECTS']); al = spr2[..., 3:4] / 255; x0, y0 = 160, 260; h_, w_ = spr2.shape[:2]
        b[y0:y0 + h_, x0:x0 + w_] = b[y0:y0 + h_, x0:x0 + w_] * (1 - al) + spr2[..., :3] * al
        _fbg['b'] = cv2.GaussianBlur(b, (0, 0), 6) * 0.8
    b = _fbg['b']; ox = int(60 + 50 * math.sin(t * 0.25)); oy = int(30 + 20 * math.cos(t * 0.2)); return b[oy:oy + H, ox:ox + W]
class Face4K:
    def __init__(s, src_t, dur, words, flip=0):
        s.ss, s.dur, s.words, s.flip = src_t, dur, words, flip; s.r = s.ra = None; s.n = 0
        s.ev = [(0.0, 'face_in', 'whoosh_cut')]
    def frame(s, t):
        if s.r is None: s.r = Reader(V + 'face_fg.mp4', s.ss); s.ra = Reader(V + 'face_al.mp4', s.ss)
        want = int(t * FPS) + 1
        while s.n < want: s.r.next(); s.ra.next(); s.n += 1
        fg = s.r.last; al = s.ra.last[..., :1] / 255.0
        u = t / max(s.dur, 0.1); z = (1.0 + 0.06 * u) if s.flip == 0 else (1.08 - 0.06 * u)   # slow alternating zoom only (CU 11d)
        out = fg + face_bg(t) * (1 - al)
        Am = cv2.getRotationMatrix2D((W / 2, H * 0.42), 0, z); return cv2.warpAffine(out, Am, (W, H), borderMode=cv2.BORDER_REPLICATE)
    def close(s):
        for r in (s.r, s.ra):
            if r: r.close()

# ---------------------------------------------------------------- maps
MAPS = {
 'mexico': dict(keys=[(0, -92, 21, 30, 0, 0), (1, -96, 20.5, 18, 15, 0)], hl=[dict(iso='MEX', color=CYAN, t=0.1), dict(iso='CUB', color=RED, t=0.3)],
                pins=[dict(name='Mexico City', ll=(-99.13, 19.43), t=0.35, color=CYAN), dict(name='Havana', ll=(-82.38, 23.13), t=0.5, color=RED)],
                routes=[dict(t=0.6, pts=[(-97.4, 21.0), (-77.7, 19.9)], color=YEL, arc=-40, d=1.6)],
                labels=[dict(text='Mexico City · 1955', ll=(-99.13, 19.43), t=0.4), dict(text='Cuba', ll=(-79.5, 21.8), t=0.55, off=(30, -60))], title='Mexico → Cuba · 1956'),
 'congo': dict(keys=[(0, -40, 5, 120, 0, 0), (1, 10, -2, 70, 20, 0)], hl=[dict(iso='CUB', color=RED, t=0.1), dict(iso='COD', color=YEL, t=0.45)],
               routes=[dict(t=0.25, pts=[(-82.38, 23.13), (29.2, -4.3)], color=YEL, arc=-120, d=1.8)],
               labels=[dict(text='Havana', ll=(-82.38, 23.13), t=0.15), dict(text='Congo · 1965', ll=(27, -3), t=0.6)], title='The secret war'),
 'bolivia': dict(keys=[(0, -62, -18, 40, 0, 0), (1, -64.5, -17.5, 14, 25, 0)], hl=[dict(iso='BOL', color=RED, t=0.1), dict(iso='PER', color=CYAN, t=0.35, fill=0.25), dict(iso='BRA', color=CYAN, t=0.4, fill=0.25),
                 dict(iso='PRY', color=CYAN, t=0.45, fill=0.25), dict(iso='ARG', color=CYAN, t=0.5, fill=0.25), dict(iso='CHL', color=CYAN, t=0.55, fill=0.25)],
                 pins=[dict(name='Ñancahuazú camp', ll=(-63.6, -19.6), t=0.7, color=YEL)],
                 labels=[dict(text='Peru', ll=(-74, -10), t=0.38, line=False), dict(text='Brazil', ll=(-55, -12), t=0.42, line=False), dict(text='Paraguay', ll=(-58.5, -22.5), t=0.48, line=False),
                         dict(text='Argentina', ll=(-64, -28), t=0.52, line=False), dict(text='Chile', ll=(-70.5, -23), t=0.57, line=False), dict(text='Che\'s camp · Nov 1966', ll=(-63.6, -19.6), t=0.75)],
                 title='Bolivia · 5 neighbours'),
 'split': dict(keys=[(0, -64, -19, 6, 20, 0), (1, -64, -19.2, 4, 30, 0)], hl=[dict(iso='BOL', color=RED, t=0.0, fill=0.25)],
               pins=[dict(name='Che', ll=(-64.3, -18.9), t=0.2, color=YEL), dict(name='Rear guard', ll=(-63.5, -19.6), t=0.35, color=CYAN)],
               routes=[dict(t=0.45, pts=[(-64.3, -18.9), (-64.9, -18.6), (-64.6, -19.3)], color=YEL, d=2.0), dict(t=0.5, pts=[(-63.5, -19.6), (-63.9, -19.1), (-63.4, -19.0)], color=CYAN, d=2.0)],
               labels=[dict(text='Che · main group', ll=(-64.3, -18.9), t=0.25), dict(text='Rear guard · 10', ll=(-63.5, -19.6), t=0.4, off=(40, 40))], title='April 1967 · no radio'),
 'riogrande': dict(keys=[(0, -63.8, -18.9, 3, 20, 0), (1, -63.95, -18.95, 1.2, 35, 0)], hl=[dict(iso='BOL', color=RED, t=0.0, fill=0.2)],
                   pins=[dict(name='Vado del Yeso', ll=(-63.95, -18.95), t=0.3, color=RED)], labels=[dict(text='Río Grande · Vado del Yeso · 31 Aug', ll=(-63.95, -18.95), t=0.35)],
                   icons=[dict(kind='x', ll=(-63.95, -18.95), t=0.7, size=20, sfx='gunshot')], title='The ford'),
 'higuera': dict(keys=[(0, -64.2, -18.6, 2.4, 20, 0), (1, -64.2, -18.79, 0.8, 35, 0)], hl=[dict(iso='BOL', color=RED, t=0.0, fill=0.2)],
                 pins=[dict(name='Quebrada del Yuro', ll=(-64.16, -18.80), t=0.25, color=RED), dict(name='La Higuera', ll=(-64.20, -18.78), t=0.45, color=YEL), dict(name='Vallegrande', ll=(-64.10, -18.49), t=0.6, color=CYAN)],
                 routes=[dict(t=0.5, pts=[(-64.16, -18.80), (-64.20, -18.78)], color=WHITE, d=1.0)],
                 labels=[dict(text='Yuro ravine · 8 Oct', ll=(-64.16, -18.80), t=0.3, off=(40, 50)), dict(text='La Higuera', ll=(-64.20, -18.78), t=0.5, off=(-300, -40)), dict(text='Vallegrande', ll=(-64.10, -18.49), t=0.65)],
                 title='The last 24 hours'),
}
# ---------------------------------------------------------------- boards
def sil():
    im = np.zeros((600, 480, 3), np.uint8) + np.array([56, 48, 40], np.uint8)
    cv2.ellipse(im, (240, 200), (95, 115), 0, 0, 360, (18, 16, 14), -1); cv2.ellipse(im, (240, 560), (210, 200), 0, 180, 360, (18, 16, 14), -1); return im
SIL = sil(); CHEim = cv2.imread(AR + 'che61.jpg'); FIDim = cv2.imread(AR + 'fidel61.jpg'); MENA = cv2.imread(AR + 'mena.jpg')
def item(id, kind, x, y, w, h, t=0.0, **k): return dict(id=id, kind=kind, x=x, y=y, w=w, h=h, t=t, **k)
SUS = [('fidel', FIDim, 'THE FRIEND', 'Fidel Castro'), ('party', SIL, 'THE PARTY', 'Mario Monje'), ('artist', SIL, 'THE ARTIST', 'Ciro Bustos'), ('farmer', SIL, 'THE FARMER', 'Río Grande'), ('pena', SIL, 'THE LAST NIGHT', 'Pedro Peña')]
def lineup(hl=None, stamp=None):
    its = [item(k, 'photo', 1300 + i * 420, 1150, 360, 450, 0.08 * i, img=im, title=ti, tag=tg, rot=(-2 + i) % 3 - 1,
                **(dict(stamp=stamp, stamp_t=0.5) if (stamp and k == hl) else {})) for i, (k, im, ti, tg) in enumerate(SUS)]
    keys = [(0, 2140, 1150, 0.5), (1, 2140, 1150, 0.56)] if hl is None else [(0, 2140, 1150, 0.5), (1, 1300 + [s[0] for s in SUS].index(hl) * 420, 1150, 0.95)]
    return dict(items=its, keys=keys)
BOARDS = {
 'lineup': lineup(), 'l_fidel': lineup('fidel'), 'l_party': lineup('party'), 'l_artist': lineup('artist'), 'l_farmer': lineup('farmer'), 'l_pena': lineup('pena', 'TOLD THE ARMY'),
 'che': dict(items=[item('che', 'photo', 2100, 1150, 520, 640, 0.0, img=CHEim, title='SOURCE: KORDA 1961', tag='Ernesto "Che" Guevara', rot=-2)], keys=[(0, 2100, 1150, 0.95), (1, 2100, 1150, 1.12)]),
 'mena': dict(items=[item('m', 'photo', 2000, 1150, 560, 420, 0.0, img=MENA, title='SOURCE: PASSPORT 1966', tag='"Adolfo Mena González"', rot=-2),
                     item('d', 'doc', 2700, 1150, 480, 340, 0.35, title='DISGUISE', lines=['Bald, clean-shaven', 'Uruguayan businessman', 'Nov 1966'], rot=3)], keys=[(0, 2200, 1150, 0.9), (1, 2350, 1150, 1.0)]),
 'banknote': dict(items=[item('n', 'photo', 2100, 1150, 760, 430, 0.0, img=cv2.imread(ST + 'C43.jpg'), title='BANCO NACIONAL DE CUBA', tag='signed: "Che"', rot=-1)], keys=[(0, 2100, 1150, 0.9), (1, 2100, 1150, 1.08)]),
 'monje': dict(items=[item('mo', 'photo', 1700, 1150, 420, 520, 0.0, img=SIL, title='MARIO MONJE', tag='Bolivian Communist Party', rot=-2),
                      item('c', 'doc', 2550, 1150, 560, 380, 0.3, title='HIS CONDITION', lines=['"I lead the war."', 'Only inside Bolivia'], stamp='NO', stamp_t=0.75, rot=2)],
               strings=[dict(a='c', b='mo', t=0.4, red=True)], keys=[(0, 2120, 1150, 0.8), (1, 2120, 1150, 0.9)]),
 'army': dict(items=[item('a', 'doc', 2100, 1150, 760, 440, 0.0, title='GUERRILLA STRENGTH · 1967', lines=['Cubans · Bolivians · foreigners', 'Never more than 50 men'], rot=-1)], keys=[(0, 2100, 1150, 0.95), (1, 2100, 1150, 1.1)]),
 'bustos': dict(items=[item('b', 'photo', 1800, 1150, 420, 520, 0.0, img=SIL, title='CIRO BUSTOS', tag='Argentine painter', rot=-2),
                       item('sk', 'photo', 2600, 1150, 520, 400, 0.35, img=cv2.imread(ST + 'C18.jpg'), title='SKETCHES · 1967', rot=3)], strings=[dict(a='sk', b='b', t=0.5, red=True)], keys=[(0, 2150, 1150, 0.85), (1, 2200, 1150, 0.95)]),
 'report': dict(items=[item('r', 'doc', 2100, 1150, 820, 460, 0.0, title='MEMO TO PRESIDENT JOHNSON', lines=['W. W. Rostow · 1967', 'Bolivia: August was', '"a vintage month"'], rot=-1)], keys=[(0, 2100, 1150, 0.95), (1, 2100, 1150, 1.1)]),
 'diary': dict(items=[item('d', 'doc', 2100, 1150, 800, 480, 0.0, title="CHE'S DIARY · 7 OCT 1967", lines=['An old woman herding goats.', 'Paid 50 pesos.', '"little hope she will keep her word"'], rot=-1)], keys=[(0, 2100, 1150, 0.95), (1, 2100, 1150, 1.12)]),
 'radio': dict(items=[item('r', 'doc', 2100, 1150, 760, 420, 0.0, title='RADIO · HIGH COMMAND · 9 OCT', lines=['Code: "Hello Papa"', 'Order: execute'], stamp='KILL HIM', stamp_t=0.55, rot=1)], keys=[(0, 2100, 1150, 0.95), (1, 2100, 1150, 1.12)]),
 'index': dict(items=[item('p', 'doc', 1400, 1150, 520, 560, 0.0, title='THE PARTY', lines=['TRUST 7', 'DAMAGE 8', 'COLDNESS 4', '= 19 / 30'], rot=-1),
                      item('m', 'doc', 2100, 1150, 480, 500, 0.3, title='MARMONT', lines=['25 / 30'], rot=1), item('a', 'doc', 2750, 1150, 480, 500, 0.45, title='ANA MONTES', lines=['26 / 30'], rot=-2)],
               keys=[(0, 2100, 1150, 0.62), (1, 2050, 1150, 0.7)]),
}
# ---------------------------------------------------------------- shot plan (line -> shots)
P = {
 'L002': [('CHE', 'L002', 'C01')],
 'L003': [S('C02', z0=1.0, z1=1.12), ('STORY', ('9 OCTOBER 1967', 'A one-room ', 'schoolhouse.', ''), 'C02')],
 'L004': [C('V_march'), S('C03', focus=(0.5, 0.4))],
 'L005': [('B', 'che')],
 'L006': [C('V_ravine'), S('C30')],
 'L007': [S('C04', z0=1.0, z1=1.15)],
 'L009': [('M', 'mexico'), S('C05')],
 'L010': [C('V_yacht')],
 'L011': [C('V_havana59')],
 'L012': [('B', 'banknote')],
 'L013': [S('C07', z0=1.0, z1=1.12)],
 'L014': [S('C08')],
 'L015': [S('C09'), S('C10')],
 'L016': [('CHE', 'L016', 'C10')],
 'L017': [('CNT', 'posts · rank · citizenship')],
 'L018': [C('V_congo'), ('M', 'congo')],
 'L019': [S('C08', z0=1.2, z1=1.32, focus=(0.4, 0.5))],
 'L021': [('B', 'mena'), S('C12')],
 'L022': [('M', 'bolivia')],
 'L023': [S('C41')],
 'L024': [S('C13'), ('B', 'monje')],
 'L025': [S('C13', z0=1.2, z1=1.32, focus=(0.6, 0.5))],
 'L026': [('QN', ['Che said', 'no.'])],
 'L027': [S('C13', z0=1.0, z1=1.08, focus=(0.3, 0.5))],
 'L028': [('CHE', 'L028', 'C14')],
 'L030': [('B', 'army'), S('C15')],
 'L031': [('B', 'bustos')],
 'L032': [S('C45')],
 'L033': [S('C16')],
 'L034': [S('C17')],
 'L035': [S('C18')],
 'L036': [('QT', ['"The man who', 'betrayed Che."'], 'the left, for 40 years')],
 'L037': [S('C17', z0=1.2, z1=1.3, focus=(0.6, 0.5))],
 'L038': [S('C18', z0=1.25, z1=1.35, focus=(0.4, 0.5))],
 'L040': [('M', 'split'), S('C19')],
 'L041': [S('C20')],
 'L042': [S('C21'), ('B', 'l_farmer')],
 'L043': [S('C22')],
 'L044': [('M', 'riogrande'), C('V_ambush')],
 'L045': [('BIG', ('Out of ', 'ten', 'SURVIVORS', 1, None))],
 'L046': [S('C24')],
 'L047': [S('C25'), ('B', 'report')],
 'L050': [('RING', 'C26', '650 RANGERS · TRAINED BY GREEN BERETS')],
 'L052': [S('C27')],
 'L053': [S('C28')],
 'L054': [('CHE', 'L054', 'C29')],
 'L055': [('B', 'diary')],
 'L057': [('M', 'higuera'), C('V_ravine', start=2.0)],
 'L058': [S('C31')],
 'L059': [S('C44'), ('QT', ['"I am worth more to you', 'alive than dead."'], 'as reported by Bolivian soldiers')],
 'L060': [S('C32')],
 'L061': [S('C33')],
 'L062': [S('C34'), ('B', 'radio')],
 'L063': [S('C35')],
 'L064': [S('C35', z0=1.2, z1=1.3, focus=(0.5, 0.4))],
 'L065': [S('C36', z0=1.0, z1=1.18)],
 'L066': [S('C37')],
 'L068': [('B', 'lineup')],
 'L069': [('B', 'l_fidel')],
 'L070': [('B', 'l_party')],
 'L071': [('B', 'l_artist')],
 'L072': [('B', 'l_farmer')],
 'L073': [S('C29', z0=1.1, z1=1.2)],
 'L074': [S('C27', z0=1.2, z1=1.3)],
 'L075': [S('C38'), S('C39'), ('B', 'l_pena')],
 'L078': [('B', 'index')],
}
CHAPTERS = {'L009': (1, 'The ', 'friend.', 0, 'C05'), 'L021': (2, 'The ', 'party.', 1, 'C12'), 'L030': (3, 'The ', 'artist.', 2, 'C15'), 'L040': (4, 'The ', 'farmer.', 3, 'C19'), 'L050': (5, 'The ', 'last night.', 4, 'C26')}
VS_AFTER = {'L051': 1}  # after face line L051 show 650 vs 17 split
# key words for Story Overlay on stills/clips (sentence fragment + yellow keyword)
STORY = {'L006': ('7 OCTOBER 1967', 'Trapped in a ', 'ravine.'), 'L011': ('JANUARY 1959', 'They ruled ', 'Cuba.'), 'L013': ('1965', 'Che simply ', 'disappeared.'),
         'L018': ('1965', 'A secret war in the ', 'Congo.'), 'L032': ('APRIL 1967', 'Messengers to the ', 'outside world.'), 'L033': ('20 APRIL 1967', 'Caught ', 'both.'),
         'L034': ('1967', 'CIA advisers ', 'in the room.'), 'L041': ('1967', 'Peasants reported ', 'strangers.'), 'L046': ('1969', 'They came back ', 'for the farmer.'),
         'L052': ('7 OCTOBER 1967', 'An old woman ', 'herding goats.'), 'L053': ('7 OCTOBER 1967', 'Fifty pesos ', 'for silence.'), 'L061': ('9 OCTOBER 1967', 'A CIA officer ', 'flew in.'),
         'L063': ('9 OCTOBER 1967', 'A sergeant ', 'was chosen.'), 'L065': ('9 OCTOBER 1967', 'Che was ', 'thirty-nine.'), 'L066': ('VALLEGRANDE', 'Shown to ', 'the press.'),
         'L073': ('7 OCTOBER 1967', 'He feared ', 'the old woman.'), 'L060': ('8 OCTOBER 1967', 'To the ', 'schoolhouse.')}
CHARS = [('che', 'Che', 'revolutionary', 'L005', CHEim), ('fidel', 'Fidel', 'the friend', 'L009', FIDim), ('monje', 'Monje', 'the party', 'L024', None),
         ('bustos', 'Bustos', 'the artist', 'L031', None), ('pena', 'Peña', 'the farmer', 'L075', None)]
# ---------------------------------------------------------------- emotion effects (each at most twice)
EFX = {'L046': 'blood', 'L065': 'snuff', 'L063': 'blood', 'L044': 'muzzle', 'L058': 'muzzle', 'L062': 'static', 'L047': 'type', 'L059': 'shutter', 'L075': 'shutter',
       'L007': 'push', 'L045': 'push', 'L014': 'burn', 'L055': 'ink'}

def norm(w): return re.sub(r"[^a-z0-9]", '', w.lower())

def build():
    order = sorted(SEQ, key=lambda k: int(k[1:])) + [k for k in CHE if k not in SEQ]
    order = sorted(set(order), key=lambda k: int(k[1:]))
    t = 0.0; speech = []; lines = {}; segs = []
    for lid in order:
        if lid in CHAPTERS: lines[lid + '_ch'] = (t, t + 2.6); t += 2.6
        if lid in SEQ:
            x = SEQ[lid]; d = x['e'] - x['s']
            if lid in REVEAL_BEFORE: t += BEAT - GAP
            lines[lid] = (t, t + d); speech.append(dict(id=lid, src=x['src'], s=x['s'], e=x['e'], t=t)); t += d + GAP
        else:  # Che voice line
            p = V + 'che/%s.wav' % lid; d = (sf_dur(p) if os.path.exists(p) else 4.5)
            lines[lid] = (t, t + d); speech.append(dict(id=lid, src='che', path=p, s=0, e=d, t=t)); t += d + GAP
        if lid in VS_AFTER: lines[lid + '_vs'] = (t, t + 3.6); t += 3.6
    total = t + 15.0
    for lid in order:
        if lid + '_ch' in lines:
            a, b = lines[lid + '_ch']; n, A_, K, cur, im = CHAPTERS[lid]
            segs.append(dict(t0=a, dur=b - a, shot=chap(b - a, n, A_, K, cur, StillShot(ST + im + '.jpg', b - a, z0=1.1, z1=1.18)), lid=lid + '_ch'))
        t0, t1 = lines[lid]; nxt = min([v[0] for v in lines.values() if v[0] > t0 + 0.01] + [total - 15]); span = nxt - t0
        if lid in SEQ and SEQ[lid]['src'] == 'face':
            x = SEQ[lid]; k = sum(1 for s in segs if s.get('face'))
            segs.append(dict(t0=t0, dur=span, shot=Face4K(x['s'], span, [], k % 2), face=True, lid=lid)); continue
        specs = P.get(lid, [S('C02')]); wt = [1.6 if s_[0] in ('M', 'B', 'RING') else 1.0 for s_ in specs]; ds = [span * w_ / sum(wt) for w_ in wt]
        for i, sp in enumerate(specs):
            segs.append(dict(t0=t0 + sum(ds[:i]), dur=ds[i], shot=make(sp, ds[i]), lid=lid))
        if lid + '_vs' in lines:
            a, b = lines[lid + '_vs']; segs.append(dict(t0=a, dur=b - a, shot=vs(b - a, 'THE ODDS · OCTOBER 1967', 'Rangers', 650, 'men', 'Che', 17, 'men'), lid=lid + '_vs'))
    for lid in order:
        if lid + '_vs' in lines and lid in SEQ and SEQ[lid]['src'] == 'face':
            a, b = lines[lid + '_vs']
            if not any(s['lid'] == lid + '_vs' for s in segs): segs.append(dict(t0=a, dur=b - a, shot=vs(b - a, 'THE ODDS · OCTOBER 1967', 'Rangers', 650, 'men', 'Che', 17, 'men'), lid=lid + '_vs'))
    from plan44 import EndBoard
    segs.append(dict(t0=total - 15, dur=15, shot=EndBoard(15), lid='END'))
    segs.sort(key=lambda s: s['t0'])
    for a, b in zip(segs, segs[1:]): a['dur'] = b['t0'] - a['t0']
    for s in segs:
        if hasattr(s['shot'], 'dur'): s['shot'].dur = s['dur']
    return segs, speech, lines, total

def sf_dur(p):
    import soundfile as sf; i = sf.info(p); return i.frames / i.samplerate

def make(sp, d):
    k = sp[0]
    if k == 'S': return StillShot(sp[1], d, **sp[2])
    if k == 'V':
        st_ = sp[2].get('start', 0.3); return ClipShot(sp[1], d, st_, max(0.8, min(1.0, (7.5 - st_) / max(d, 0.1))), 1.02)
    if k == 'B':
        b = dict(BOARDS[sp[1]]); its = [dict(i, t=i['t'] * d) for i in b['items']]
        for i in its:
            if i.get('stamp_t') is not None: i['stamp_t'] = i['stamp_t'] * d
        sts = [dict(s_, t=s_['t'] * d) for s_ in b.get('strings', [])]
        return BoardShot(d, its, [(k_[0] * d, k_[1], k_[2], k_[3] * 0.92) for k_ in b['keys']], sts)
    if k == 'M':
        m = dict(MAPS[sp[1]]); sc = lambda L: [dict(i, t=min(i['t'], 0.85) * d * 0.78) for i in L]
        return MapShot(d, [(k_[0] * d * 0.85, *k_[1:]) for k_ in m['keys']], hl=sc(m.get('hl', [])), pins=sc(m.get('pins', [])), routes=sc(m.get('routes', [])),
                       labels=sc(m.get('labels', [])), icons=sc(m.get('icons', [])), title=m.get('title'))
    if k == 'CHE':
        bg = StillShot(ST + sp[2] + '.jpg', d, z0=1.05, z1=1.2); txt = CHE[sp[1]]; w = txt.split(); h = (len(w) + 1) // 2
        return quote(d, [' '.join(w[:h]), ' '.join(w[h:])], 'CHE GUEVARA' + (' · FAREWELL LETTER 1965' if sp[1] in ('L002', 'L016') else ' · DIARY 1967'), bg)
    if k == 'QT': return quote(d, sp[1], sp[2].upper())
    if k == 'QN': return quote(d, sp[1], 'MARIO MONJE · 31 DECEMBER 1966')
    if k == 'BIG': a, kw, lab, num, sub = sp[1]; return big(d, a, kw, lab, num, sub, CT.WH)
    if k == 'CNT': return big(d, 'He gave up ', 'everything.', 'CUBA · 1965', 3, [('posts · rank · ', 'serif', CT.WH), ('citizenship', 'key', CT.Y)])
    if k == 'RING': return Ring(StillShot(ST + sp[1] + '.jpg', d, z0=1.0, z1=1.1), d, sp[2])
    if k == 'STORY':
        bg = StillShot(ST + sp[2] + '.jpg', d, z0=1.1, z1=1.2); date, a, kw, rest = sp[1]
        return CUShot(d, lambda fr, t: CT.story_overlay(fr, t, date, a, kw, rest, 0.1), [(0.1, 'story', 'type_short')], bg) if False else _Story(bg, d, date, a, kw)
    raise ValueError(k)
class _Story:
    def __init__(s, bg, d, date, a, kw): s.bg, s.dur, s.args = bg, d, (date, a, kw); s.ev = bg.ev + [(0.15, 'story_text', 'type_short')]
    def frame(s, t): fr = s.bg.frame(t).copy(); CT.story_overlay(fr, t, s.args[0], s.args[1], s.args[2], '', 0.15); return fr
