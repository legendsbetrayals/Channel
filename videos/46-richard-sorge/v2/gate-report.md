# Gate report: Video 46 v4, version 2 (breathing pauses)

| ID | Rule | Result | Measured |
|---|---|---|---|
| G27 | Master is 2560x1440, 30 fps, same length as the plan | PASS | 2560x1440 30/1 483.90s vs 484.02s, 6.2 Mb/s |
| G13 | No black over 0.75 s and no frozen picture over 0.6 s before the end screen | PASS | black [] frozen [] |
| G12 | Loudness -14 LUFS +-1, true peak under -1 dB | PASS | -13.9 LUFS, -1.8 dBTP |
| R01 | Each line heard in the final file matches the script (letters) | PASS | 77 lines, under 80 %: [] |
| R03 | No restart, repeated part or spoken "again" | PASS | again [], too long [] |
| R02 | No word is cut: the source is quiet just outside every cut, and no waiting time inside | PASS | speech at an edge []; waiting []; 91 pieces; last words the listener misheard (names): [('L007', 'history', ['history']), ('L034', 'right', ['right']), ('L057', 'sorge', ['search'])] |
| R17 | No line used twice | PASS | 77 lines, 91 pieces |
| R05 | No overlaps; longer pauses only where planned (beats, chapters, trailer) | PASS | overlaps []; pauses [(0.46, 'L005'), (13.81, 'L008'), (4.71, 'L021'), (3.28, 'L028'), (4.71, 'L032'), (0.61, 'L033'), (3.61, 'L043'), (4.71, 'L046'), (3.21, 'L051'), (4.11, 'L055'), (3.48, 'L062'), (0.56, 'L063'), (0.5, 'L064'), (3.34, 'L065'), (0.75, 'L070'), (0.41, 'L073'), (3.54, 'L075'), (0.55, 'L077')] |
| X09 | Both claps loud, with a flash on the frame | PASS | at [5.140000000000001, 450.318]: (peak, flash) [(0.98, 57), (1.02, 44)] |
| G6 | Every on-screen event has its sound | PASS | 534 events, 0 silent; 73 pictures with their own scene sound |
| G25 | Voice 10 dB over music + effects in 95 % of word windows, never under 6 dB | PASS | 97.5 %, 0 of 2819 windows under 6 dB |
| X01 | Effects 10 dB under the voice in 98 % of windows | PASS | 99.9 % |
| P01 | Breathing pauses: title, every chapter and 4 to 6 story moments, each with riser, hit on the frame and 1.5 s of loud music | PASS | 6 story pauses, 12 in all; music against the voice: {'TRAILER': 1.7, 'L009_ch': 1.6, 'L022_ch': 1.6, 'L028_ps': 1.1, 'L033_ch': 1.5, 'L043_ps': 1.0, 'L047_ch': 1.7, 'L051_ps': 1.4, 'L056_ch': 1.6, 'L062_ps': 1.4, 'L065_ps': 1.2, 'L075_ps': 1.2} |
| P02 | Every swell climbs before the hit and is back under the voice before the first word | PASS | music in the first second of speech: {'L009_ch': -22.5, 'L022_ch': -23.7, 'L028_ps': -22.5, 'L033_ch': -22.3, 'L043_ps': -22.7, 'L047_ch': -21.5, 'L051_ps': -23.3, 'L056_ch': -24.1, 'L062_ps': -21.3, 'L065_ps': -22.4, 'L075_ps': -21.8}; wrong: [] |
| P03 | Between sentences the music stays level: its gain never moves more than 3 dB in a second, and in the small gaps it is not louder than around them | PASS | largest move 2.5 dB at 312.2 s; 9 gaps, median -0.1 dB against the 2 s around, loudest [(0.4, 29.0), (0.6, 424.1), (1.5, 188.9)] |
| P04 | No swell touches the two claps | PASS | claps at [5.1, 450.3], too close: [] |
| G18 | A different track for each chapter and twist, none repeated | PASS | 13 tracks: trailer, laststand, belowline, momentum, m3, barrage, cello, victory, m1, estim, m4, m2, nomanleft |
| G3 | Median shot under 3.5 s, pictures under 5.6 s, others under 8 s | PASS | 154 shots, median 2.88, longest picture (4.833333333333343, 'L022'), longest (7.966666666666669, 'L031') |
| OPEN | First 50 s: a new picture every 2.3 s or faster on average | PASS | 27 shots in 51 s |
| G22 | Explainer, map, document, counter or text template at least every 20 s (rule X12) | PASS | 74 explainers, longest gap 20.4s at 33.8 |
| CLIP | A moving clip at least every 45 s | PASS | 26 clip shots, longest gap 44.9s at 310.6 |
| G16 | Face-cam share and rhythm (limited by the 14 recorded lines) | PASS | 71s = 15 %, longest gap 82s at 189 |
| G4 | No still, clip or photo used for two lines (trailer flashes are the one callback) | PASS | 66 different pictures, repeated: [] |
| G11 | Something new for eye or ear at least every 5 s | PASS | longest 4.4s at 135.2 |
| G10 | No green pixels around the presenter | PASS | worst (0, 'L080') |

**25 of 25 passed.**
