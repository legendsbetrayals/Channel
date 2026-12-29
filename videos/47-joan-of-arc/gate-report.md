# Gate report: Video 47

| ID | Rule | Result | Measured |
|---|---|---|---|
| G27 | Master is 2560x1440, 30 fps, same length as the plan | PASS | 2560x1440 30/1 482.73s vs 482.75s, 6.3 Mb/s |
| G13 | No black over 0.75 s and no frozen picture over 0.6 s before the end screen | PASS | black [] frozen [] |
| G12 | Loudness -14 LUFS +-1, true peak under -1 dB | PASS | -13.8 LUFS, -1.9 dBTP |
| R01 | Each line heard in the final file matches the script (letters) | PASS | 79 lines, under 80 %: []; heard twice: [('L026', 'on july seventeen 1429 charles the seventh became king of france')] |
| R03 | No restart, repeated part or spoken "again" | PASS | again [], too long [] |
| R02 | No word is cut: the source is quiet just outside every cut, and no waiting time inside | PASS | speech at an edge []; waiting []; 93 pieces; last words the listener misheard (names): [('L015', 'loire', ['lawyer']), ('L022', 'orlans', ['orleans']), ('L067', 'seine', ['cn']), ('L072', 'verdict', ['wording']), ('L075', 'void', ['white'])] |
| R17 | No line used twice | PASS | 79 lines, 93 pieces |
| R05 | No overlaps; longer pauses only where planned (beats, chapters, trailer) | PASS | overlaps []; pauses [(0.36, 'L004'), (0.66, 'L009'), (9.57, 'TRAILER'), (4.71, 'L019'), (3.28, 'L021'), (3.61, 'L026'), (4.71, 'L029'), (3.21, 'L036'), (0.45, 'L043'), (0.46, 'L045'), (3.15, 'L046'), (4.71, 'L051'), (5.2, 'L063'), (0.46, 'L065'), (4.01, 'L067'), (0.51, 'L068'), (3.41, 'L075'), (0.45, 'L078')] |
| X09 | Both claps loud, with a flash on the frame | PASS | at [4.565, 445.355]: (peak, flash) [(1.03, 50), (0.97, 50)] |
| G6 | Every on-screen event has its sound | PASS | 519 events, 0 silent; 106 pictures with their own scene sound |
| G25 | Voice 10 dB over music + effects in 95 % of word windows, never under 6 dB | PASS | 98.2 %, 1 of 2798 windows under 6 dB |
| X01 | Effects 10 dB under the voice in 98 % of windows | PASS | 99.9 % |
| P01 | Breathing pauses: title, every chapter and 4 to 6 story moments, each with riser, hit on the frame and 1.5 s of loud music | PASS | 6 story pauses, 12 in all; music against the voice: {'TRAILER': 1.5, 'L010_ch': 1.5, 'L020_ch': 1.6, 'L021_ps': 1.6, 'L026_ps': 1.7, 'L030_ch': 1.6, 'L036_ps': 1.7, 'L046_ps': 1.8, 'L052_ch': 1.6, 'L064_ch': 1.6, 'L067_ps': 1.6, 'L075_ps': 1.7} |
| P02 | Every swell climbs before the hit and is back under the voice before the first word | PASS | music in the first second of speech: {'L010_ch': -24.0, 'L020_ch': -23.1, 'L021_ps': -21.7, 'L026_ps': -23.6, 'L030_ch': -24.1, 'L036_ps': -27.2, 'L046_ps': -22.6, 'L052_ch': -21.9, 'L064_ch': -21.6, 'L067_ps': -23.1, 'L075_ps': -22.8}; wrong: [] |
| P03 | Between sentences the music stays level: its gain never moves more than 3 dB in a second, and in the small gaps it is not louder than around them | PASS | largest move 2.5 dB at 248.0 s; 9 gaps, median +0.5 dB against the 2 s around, loudest [(0.8, 385.0), (1.0, 218.0), (2.4, 248.8)] |
| P04 | No swell touches the two claps | PASS | claps at [4.6, 445.4], too close: [] |
| G18 | A different track for each chapter and twist, none repeated | PASS | 15 tracks: destiny, mortus, mapsedge, iamback, eternal, dynasty, exile, phantom, tyrants, rightstuff, dagger, vertical, impenetrable, frontier, alphasquad |
| G3 | Median shot under 3.5 s, pictures under 5.6 s, others under 8 s | PASS | 172 shots, median 2.48, longest picture (5.133333333333326, 'L034'), longest (7.53333333333336, 'L062') |
| OPEN | First 50 s: a new picture every 2.3 s or faster on average | PASS | 25 shots in 51 s |
| G22 | Explainer, map or document at least every 20 s | PASS | 53 explainers, longest gap 19.0s at 134.4 |
| CLIP | A moving clip at least every 45 s | PASS | 34 clip shots, longest gap 35.8s at 228.9 |
| G16 | Face-cam share and rhythm (limited by the 14 recorded lines) | PASS | 71s = 15 %, longest gap 68s at 44 |
| G4 | No still, clip or photo used for two lines (trailer flashes are the one callback) | PASS | 92 different pictures, repeated: [] |
| G11 | Something new for eye or ear at least every 5 s | PASS | longest 4.5s at 201.6 |
| G10 | No green pixels around the presenter | PASS | worst (0, 'L081') |

**25 of 25 passed.**
