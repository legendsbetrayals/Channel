# Gate report: Video 47 (Joan of Arc), final master, 23 Dec 2026

21 of 21 pass. Checked on the 1440p file itself.

| ID | Rule | Result | Measured |
|---|---|---|---|
| G27 | Master is 2560x1440, 30 fps, same length as the plan | PASS | 2560x1440 30/1 449.07s vs 449.08s, 6.3 Mb/s |
| G13 | No black over 0.75 s and no frozen picture over 0.6 s before the end screen | PASS | black [] frozen [] |
| G12 | Loudness -14 LUFS +-1, true peak under -1 dB | PASS | -14.2 LUFS, -1.8 dBTP |
| R01 | Each line heard in the final file matches the script (letters) | PASS | 79 lines, under 80 %: []; heard twice: [('L078', 'so the verdict'), ('L026', 'on july 17th fifteen 1429 charles the seventh became king of france'), ('L046', 'he she never paid'), ('L069', 'so who betrayed joanne of ark')] |
| R03 | No restart, repeated part or spoken "again" | PASS | again [], too long [] |
| R02 | No word is cut: the source is quiet just outside every cut, and no waiting time inside | PASS | speech at an edge []; waiting []; 93 pieces; last words the listener misheard (names): [('L015', 'loire', ['lawyer']), ('L067', 'seine', ['cn']), ('L072', 'verdict', ['word']), ('L075', 'void', ['white'])] |
| R17 | No line used twice | PASS | 79 lines, 93 pieces |
| R05 | No overlaps; longer pauses only where planned (beats, chapters, trailer) | PASS | overlaps []; pauses [(0.36, 'L004'), (0.66, 'L009'), (4.77, 'TRAILER'), (2.41, 'L019'), (2.41, 'L029'), (0.45, 'L043'), (0.46, 'L045'), (0.45, 'L046'), (2.41, 'L051'), (2.9, 'L063'), (0.46, 'L065'), (0.51, 'L068'), (0.45, 'L078')] |
| X09 | Both claps loud, with a flash on the frame | PASS | at [4.565, 411.689]: (peak, flash) [(1.03, 50), (0.99, 50)] |
| G6 | Every on-screen event has its sound | PASS | 499 events, 0 silent; 100 pictures with their own scene sound |
| G25 | Voice 10 dB over music + effects in 95 % of word windows, never under 6 dB | PASS | 99.0 %, 0 of 2802 windows under 6 dB |
| X01 | Effects 10 dB under the voice in 98 % of windows | PASS | 100.0 % |
| G18 | A different track for each chapter and twist, none repeated | PASS | 15 tracks: destiny, mortus, mapsedge, iamback, eternal, dynasty, exile, phantom, tyrants, rightstuff, dagger, vertical, impenetrable, frontier, alphasquad |
| G3 | Median shot under 3.5 s, pictures under 5.6 s, others under 8 s | PASS | 166 shots, median 2.37, longest picture (5.133333333333326, 'L034'), longest (7.533333333333303, 'L062') |
| OPEN | First 50 s: a new picture every 2.3 s or faster on average | PASS | 25 shots in 51 s |
| G22 | Explainer, map or document at least every 20 s | PASS | 48 explainers, longest gap 19.0s at 98.6 |
| CLIP | A moving clip at least every 45 s | PASS | 34 clip shots, longest gap 33.1s at 209.8 |
| G16 | Face-cam share and rhythm (limited by the 14 recorded lines) | PASS | 71s = 16 %, longest gap 63s at 44 |
| G4 | No still, clip or photo used for two lines (trailer flashes are the one callback) | PASS | 92 different pictures, repeated: [] |
| G11 | Something new for eye or ear at least every 5 s | PASS | longest 4.5s at 185.5 |
| G10 | No green pixels around the presenter | PASS | worst (0, 'L081') |

## Launch Short

Voice over music and effects on spoken words: median 20.6 dB, 95 % of words above 15.3 dB, lowest 12.6 dB. Loudness -12.8 LUFS, true peak -2.5 dB.
