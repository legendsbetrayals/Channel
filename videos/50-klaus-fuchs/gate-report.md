# Gate report: Video 50

| ID | Rule | Result | Measured |
|---|---|---|---|
| G27 | Master is 2560x1440, 30 fps, same length as the plan | PASS | 2560x1440 30/1 461.03s vs 461.05s, 6.5 Mb/s |
| G13 | No black over 0.75 s and no frozen picture over 0.6 s before the end screen | PASS | black [] frozen [] |
| G12 | Loudness -14 LUFS +-1, true peak under -1 dB | PASS | -14.1 LUFS, -1.6 dBTP |
| R01 | Each line heard in the final file matches the script (letters) | PASS | 63 lines, under 80 %: []; heard twice: [('L061', 'so the word it'), ('L002', 'a steel tower on this first step of kazakhistan august twenty 1949 just before dawn')]; misheard the same way in the raw recording: [('L061', 'so the word it')] |
| R03 | No restart, repeated part or spoken "again" | PASS | again [], too long [] |
| R02 | No word is cut: the source is quiet just outside every cut, and no waiting time inside | PASS | speech at an edge []; waiting []; 67 pieces; last words the listener misheard (names): [('L060', 'comments', ['below']), ('L061', 'verdict', ['it']), ('L007', 'fuchs', ['foods']), ('L009', 'britain', ['bertin']), ('L023', 'children', ['children']), ('L033', 'fuchs', ['foods']), ('L041', 'confessed', ['confessed']), ('L057', 'him', ['him'])] |
| R17 | No line used twice | PASS | 63 lines, 67 pieces, recording played twice: [] |
| R05 | No overlaps; longer pauses only where planned (beats, chapters, trailer) | PASS | overlaps []; pauses [(12.81, 'L008'), (3.31, 'L010'), (3.01, 'L014'), (3.01, 'L020'), (3.31, 'L022'), (3.31, 'L029'), (3.01, 'L030'), (3.31, 'L034'), (3.01, 'L037'), (3.31, 'L041'), (3.25, 'L044'), (0.5, 'L052'), (1.92, 'L056'), (0.65, 'L061')] |
| X09 | Both claps loud, with a flash on the frame | PASS | at [4.64, 429.715]: (peak, flash) [(1.07, 63), (1.02, 65)] |
| G6 | Every on-screen event has its sound | PASS | 603 events, 0 silent; 118 pictures with their own scene sound |
| G25 | Voice 10 dB over music + effects in 95 % of word windows, never under 6 dB | PASS | 97.6 %, 0 of 2715 windows under 6 dB |
| X01 | Effects 10 dB under the voice in 98 % of windows | PASS | 100.0 % |
| P01 | Breathing pauses: title, every chapter and 4 to 6 story moments, each with riser, hit on the frame and loud music (1.5 s; 1.1 s or more over a moving chapter title) | PASS | 5 story pauses, 12 in all; music against the voice: {'TRAILER': 1.8, 'L009_ch': 1.7, 'L010_ps': 1.8, 'L015_ch': 1.8, 'L021_ch': 1.7, 'L022_ps': 1.9, 'L029_ps': 1.8, 'L031_ch': 1.8, 'L034_ps': 1.8, 'L038_ch': 1.8, 'L041_ps': 1.8, 'L045_ch': 1.7} |
| P02 | Every swell climbs before the hit and is back under the voice before the first word | PASS | music in the first second of speech: {'L009_ch': -21.8, 'L010_ps': -22.9, 'L015_ch': -20.6, 'L021_ch': -22.1, 'L022_ps': -23.8, 'L029_ps': -23.0, 'L031_ch': -22.8, 'L034_ps': -23.3, 'L038_ch': -23.2, 'L041_ps': -21.8, 'L045_ch': -26.1}; wrong: [] |
| P03 | Between sentences the music stays level: its gain never moves more than 3 dB in a second, and in the small gaps it is not louder than around them | PASS | largest move 2.0 dB at 240.3 s; 2 gaps, median -0.9 dB against the 2 s around, loudest [(-3.0, 34.0), (1.2, 40.9)] |
| P04 | No swell touches the two claps | PASS | claps at [4.6, 429.7], too close: [] |
| G18 | A different track for each chapter and twist, none repeated | PASS | 15 tracks: ignitionprotocol, launchsequence, turningstones, codeofviolence, digitaltitan, heliosignites, moments, majestica, deadlock, replicants, dox, devilsown, invictus, thelegendbegins, neonblitz |
| G3 | Median shot under 3.5 s, pictures under 5.6 s, others under 8 s, except the one unbroken shot | PASS | 191 shots, median 2.20, longest picture (4.7333333333333485, 'L056'), longest (9.900000000000006, 'L032') |
| OPEN | First 50 s: a new picture every 2.3 s or faster on average | PASS | 24 shots in 51 s |
| G22 | Explainer, map, code-wall reveal or title graphic (chapter and main title) at least every 20 s | PASS | 57 explainers, longest gap 17.2s at 38.9 |
| CLIP | A moving clip at least every 45 s | PASS | 32 clip shots, longest gap 42.7s at 398.9 |
| G16 | Face-cam share and rhythm (limited by the recorded lines) | PASS | 75s = 16 %, longest gap 76s at 193 |
| G4 | No still, clip or photo used for two lines (trailer flashes are the one callback) | PASS | 104 different pictures, repeated: [] |
| G11 | Something new for eye or ear at least every 5 s | PASS | longest 3.1s at 330.8 |
| G10 | No green pixels around the presenter | PASS | worst (0, 'L063') |
| U01 | Chapter titles ride inside a moving story shot of 2 to 5 s, with riser, hit and at least 0.8 s of loud music | PASS | length {'L009_ch': 4.39, 'L015_ch': 4.26, 'L021_ch': 4.61, 'L031_ch': 4.1, 'L038_ch': 4.01, 'L045_ch': 4.92}; picture change {'L009_ch': 60.4, 'L015_ch': 22.6, 'L021_ch': 19.5, 'L031_ch': 30.0, 'L038_ch': 28.6, 'L045_ch': 27.3} |
| U02 | One big question is asked in the opening, comes back, and is answered in the last quarter | PASS | asked at 41 s, back at [48, 381], answered at 380 s of 461 |
| U03 | The wall of code numbers appears in every chapter, each time with its own sound | PASS | 17 times, per chapter [2, 2, 2, 2, 3, 2, 4] |
| U04 | One long move without a visible cut, 8 to 15 s, with something new at least every 3 s | PASS | 9.90 s at 238.5, longest wait 1.7 s |
| U05 | The pressure meter returns in every chapter and never falls | PASS | [(0, 1), (1, 3), (3, 5), (5, 7), (7, 9), (9, 9), (9, 10)] |
| U06 | Near silence for at least a second right before the biggest betrayal, then the hit | PASS | -27.1 dB against the voice before, 6.5 dB on the hit at 403.7 s |

**31 of 31 passed.**
