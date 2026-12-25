"""Fill the package template with the final chapter times, the tag count and the true picture credits.  Usage: pkg50.py out.md"""
import json, sys
R = '/root/repo/Channel/videos/50-klaus-fuchs/package.md'
T = ['klaus fuchs', 'klaus fuchs spy', 'klaus fuchs oppenheimer', 'who was klaus fuchs', 'manhattan project', 'oppenheimer', 'atomic bomb', 'los alamos', 'trinity test', 'atomic spy', 'harry gold', 'soviet atomic bomb', 'venona project', 'cold war documentary', 'cold war', 'rosenberg', 'richard feynman', 'rudolf peierls', 'david greenglass', 'atomic secrets', 'mi5', 'stalin', 'history documentary', 'dark history', 'how was klaus fuchs caught', 'plutonium bomb', 'soviet courier', 'santa fe', 'betrayal']
C = [(0, 'Klaus Fuchs and the Secret Proof'), ('L009_ch', 'The Refugee'), ('L015_ch', 'The Courier in Banbury'), ('L021_ch', 'Los Alamos: The Secret City'), ('L031_ch', 'Venona: Proof Nobody Could Use'), ('L038_ch', "Klaus Fuchs and MI5's Friendly Chats"), ('L045_ch', 'The Chain Reaction of Names')]
seg = {s['lid']: s['t0'] for s in reversed(json.load(open('/home/claude/v50/timeline.json'))['segs'])}
ch = []
for k, n in C:
    t = int(seg[k]) if k else 0; ch.append('%02d:%02d - %s' % (t // 60, t % 60, n))
n = sum(len(t) + (2 if ' ' in t else 0) for t in T) + len(T) - 1; assert 440 <= n <= 500, n
s = open(R).read()
s = s.replace('@@CHAPTERS@@', '\n'.join(ch)).replace('@@TAGS@@', ', '.join(T)).replace('@@N@@', str(n))
s = s.replace('@@PICTURES@@', '''Archive Photos & Film: Los Alamos National Laboratory; US National Archives; US Department of Energy; National Security Agency; US Navy; US Army; The National Archives (UK); Charles Levy; Roger Higgins
Photos: GFHund (Rudolf Peierls), CC BY 3.0; RexxS (Birmingham University), CC BY-SA 3.0; STFC (Harwell), CC BY-SA 2.0; The wub (Old Bailey), CC BY-SA 4.0; Bundesarchiv 183-51829-0004 (Rossendorf), CC BY-SA 3.0 DE, all via Wikimedia Commons (https://creativecommons.org/licenses/)''')
s = s.replace('@@NEXT@@', 'The Cambridge Five: the friends who sold out British intelligence\nhttps://www.youtube.com/watch?v=qpPqP0a3r_M')
s = s.replace('@@VISUALS@@', 'Visuals: Powered by AI (Google Flow: Nano Banana; Kling and Seedance via Artlist)')
s = s.replace('@@THUMBS@@', '''A "HE LENT HIS CAR / HE STOLE THE BOMB": the real photo of Fuchs over the desert road and the car. You hold a car key.
B "HE GAVE STALIN / THE BOMB": the real photo of Fuchs in front of the explosion. You hold handcuffs.
C "KIND FRIEND / STALIN'S SPY": his real Los Alamos badge photo in front of the open safe. You hold a sealed envelope.
Character: Klaus Fuchs, only from real photos, because this is a modern person (no AI face).
Your side: a new portrait for each version, on the torn-paper card.
Use A first. Add B and C to Test & Compare when the video is public.''')
low = s.lower().split('## 6.')[1].split('## 7.')[0]; print(n, 'not in description:', [t for t in T if t not in low]); assert '@@' not in s, s[s.index('@@') - 20:][:60]
if len(sys.argv) > 1: open(sys.argv[1], 'w').write(s)
print('\n'.join(ch))
