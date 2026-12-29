# Gate report: Video 46 v4

| ID | Rule | Result | Measured |
|---|---|---|---|
| G27 | Master is 2560x1440, 30 fps, same length as the plan | PASS | 2560x1440 30/1 450.70s vs 450.82s, 6.2 Mb/s |
| G13 | No black over 0.75 s and no frozen picture over 0.6 s before the end screen | PASS | black [] frozen [] |
| G12 | Loudness -14 LUFS +-1, true peak under -1 dB | PASS | -14.1 LUFS, -1.5 dBTP |
| R01 | Each line heard in the final file matches the script (letters) | PASS | 77 lines, under 80 %: [] |
| R03 | No restart, repeated part or spoken "again" | PASS | again [], too long [] |
| R02 | No word is cut: the source is quiet just outside every cut, and no waiting time inside | PASS | speech at an edge []; waiting []; 91 pieces; last words the listener misheard (names): [('L005', 'them', ['up']), ('L034', 'right', ['right']), ('L052', 'people', ['yeah']), ('L057', 'sorge', ['search']), ('L060', 'file', ['fight']), ('L061', 'existed', ['ok'])] |
| R17 | No line used twice | PASS | 77 lines, 91 pieces |
| R05 | No overlaps; longer pauses only where planned (beats, chapters, trailer) | PASS | overlaps []; pauses [(0.46, 'L005'), (9.01, 'L008'), (2.41, 'L021'), (2.41, 'L032'), (0.61, 'L033'), (2.41, 'L046'), (2.41, 'L055'), (0.56, 'L063'), (0.5, 'L064'), (0.75, 'L070'), (0.41, 'L073'), (0.55, 'L077')] |
| X09 | Both claps loud, with a flash on the frame | PASS | at [5.140000000000001, 417.118]: (peak, flash) [(1.06, 57), (1.09, 44)] |
| G6 | Every on-screen event has its sound | PASS | 514 events, 0 silent; 67 pictures with their own scene sound |
| G25 | Voice 10 dB over music + effects in 95 % of word windows, never under 6 dB | PASS | 98.8 %, 0 of 2825 windows under 6 dB |
| X01 | Effects 10 dB under the voice in 98 % of windows | PASS | 100.0 % |
| G18 | A different track for each chapter and twist, none repeated | PASS | 13 tracks: trailer, laststand, belowline, momentum, m3, barrage, cello, victory, m1, estim, m4, m2, nomanleft |
| G3 | Median shot under 3.5 s, pictures under 5.6 s, others under 8 s | PASS | 148 shots, median 2.63, longest picture (4.833333333333314, 'L022'), longest (7.966666666666669, 'L031') |
| OPEN | First 50 s: a new picture every 2.3 s or faster on average | PASS | 28 shots in 51 s |
| G22 | Explainer, map or document at least every 20 s | PASS | 56 explainers, longest gap 19.1s at 33.8 |
| CLIP | A moving clip at least every 45 s | PASS | 26 clip shots, longest gap 44.9s at 185.1 |
| G16 | Face-cam share and rhythm (limited by the 14 recorded lines) | PASS | 70s = 16 %, longest gap 76s at 179 |
| G4 | No still, clip or photo used for two lines (trailer flashes are the one callback) | PASS | 66 different pictures, repeated: [] |
| G11 | Something new for eye or ear at least every 5 s | PASS | longest 4.4s at 128.1 |
| G10 | No green pixels around the presenter | PASS | worst (0, 'L080') |

**21 of 21 passed.**
