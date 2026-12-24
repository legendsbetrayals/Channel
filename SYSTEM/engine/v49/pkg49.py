"""Fill the package template with the final chapter times, the tag count and the true picture credits.  Usage: pkg49.py out.md"""
import json, sys
R = '/home/claude/Channel/videos/49-catherine-the-great/package.md'
T = ['catherine the great', 'did catherine the great kill her husband', 'who was catherine the great', 'how did peter iii die', 'catherine ii', 'peter iii of russia', 'russian history', 'russian empire', 'romanov', 'house of romanov', '1762 coup', 'pugachev rebellion', 'paul i', 'grigory orlov', 'alexei orlov', 'the great', 'elle fanning', 'nicholas hoult', 'the great hulu', 'winter palace', '18th century', 'royal family', 'history documentary', 'dark history', 'russian tsar', 'royal betrayal']
C = [(0, 'Catherine the Great and the Dead Emperor'), ('L008_ch', 'The Wrong Marriage'), ('L015_ch', 'Peter III: The Emperor Nobody Wanted'), ('L025_ch', 'The 1762 Coup: One Morning'), ('L033_ch', 'The Missing Letter from Ropsha'), ('L041_ch', 'The Pugachev Rebellion: A Dead Man Returns'), ('L049_ch', "Paul I: Catherine the Great's Son Remembers")]
seg = {s['lid']: s['t0'] for s in reversed(json.load(open('/home/claude/v49/timeline.json'))['segs'])}
ch = []
for k, n in C:
    t = int(seg[k]) if k else 0; ch.append('%02d:%02d - %s' % (t // 60, t % 60, n))
n = sum(len(t) + (2 if ' ' in t else 0) for t in T) + len(T) - 1; assert 440 <= n <= 500, n
s = open(R).read()
s = s.replace('@@CHAPTERS@@', '\n'.join(ch)).replace('@@TAGS@@', ', '.join(T)).replace('@@N@@', str(n))
s = s.replace('@@PICTURES@@', 'Historic Portraits: Wikimedia Commons (public domain)\nPhotos: shakko (Rostopchin bust), CC BY-SA 4.0; Deror avi (Peter and Paul Cathedral), CC BY-SA 3.0; A. A. Otsup (Ropsha Palace), CC BY-SA 4.0, all via Wikimedia Commons (https://creativecommons.org/licenses/)')
s = s.replace('@@VISUALS@@', 'Visuals: Powered by AI (Google Flow: Nano Banana; Seedance via Artlist)')
s = s.replace('@@THUMBS@@', '''A "HE LOST A CROWN / THEN HIS LIFE": Peter III alone on the palace floor, in tears, right after he gave up the throne. Victim's emotion.
B "WHO SEALED / HIS FATE?": Catherine looks straight at you and holds the sealed letter. Mystery.
C "8 DAYS / TO LIVE": Peter at the table with the Orlov guards all around him. Dread.
Character: Peter III, because the video is about his death; Catherine carries B because the title question is about her.
Your side: a new portrait made for this video, on the torn-paper card.
Use A first. Add B and C to Test & Compare when the video is public.''')
low = s.lower().split('## 6.')[1].split('## 7.')[0]; print(n, 'not in description:', [t for t in T if t not in low]); assert '@@' not in s
if len(sys.argv) > 1: open(sys.argv[1], 'w').write(s)
print('\n'.join(ch))
