# Gate report: Video 49

| ID | Rule | Result | Measured |
|---|---|---|---|
| G27 | Master is 2560x1440, 30 fps, same length as the plan | PASS | 2560x1440 30/1 446.83s vs 446.86s, 6.5 Mb/s |
| G13 | No black over 0.75 s and no frozen picture over 0.6 s before the end screen | PASS | black [] frozen [] |
| G12 | Loudness -14 LUFS +-1, true peak under -1 dB | PASS | -14.2 LUFS, -1.9 dBTP |
| R01 | Each line heard in the final file matches the script (letters) | PASS | 64 lines, under 80 %: []; heard twice: [('L047', 'in 1774 his order open cossacks handed him over in january seventy seventy five he was executed in moscow')] |
| R03 | No restart, repeated part or spoken "again" | PASS | again [], too long [] |
| R02 | No word is cut: the source is quiet just outside every cut, and no waiting time inside | PASS | speech at an edge []; waiting []; 76 pieces; last words the listener misheard (names): [('L043', 'him', ['followed']), ('L049', '1796', ['six']), ('L059', 'crown', ['crumb'])] |
| R17 | No line used twice | PASS | 64 lines, 76 pieces, recording played twice: [] |
| R05 | No overlaps; longer pauses only where planned (beats, chapters, trailer) | PASS | overlaps []; pauses [(0.5, 'L006'), (12.9, 'L007'), (3.01, 'L014'), (3.31, 'L018'), (3.01, 'L024'), (3.31, 'L029'), (3.01, 'L032'), (1.95, 'L035'), (3.31, 'L037'), (3.01, 'L040'), (3.31, 'L045'), (3.25, 'L048'), (3.31, 'L052'), (0.41, 'L053'), (3.31, 'L059'), (0.65, 'L062')] |
| X09 | Both claps loud, with a flash on the frame | PASS | at [4.565, 416.035]: (peak, flash) [(0.91, 51), (0.93, 57)] |
| G6 | Every on-screen event has its sound | PASS | 511 events, 0 silent; 101 pictures with their own scene sound |
| G25 | Voice 10 dB over music + effects in 95 % of word windows, never under 6 dB | PASS | 97.8 %, 1 of 2643 windows under 6 dB |
| X01 | Effects 10 dB under the voice in 98 % of windows | PASS | 99.8 % |
| P01 | Breathing pauses: title, every chapter and 4 to 6 story moments, each with riser, hit on the frame and loud music (1.5 s; 1.1 s or more over a moving chapter title) | PASS | 6 story pauses, 13 in all; music against the voice: {'TRAILER': 1.6, 'L008_ch': 1.5, 'L015_ch': 1.4, 'L018_ps': 1.6, 'L025_ch': 1.4, 'L029_ps': 1.5, 'L033_ch': 1.5, 'L037_ps': 1.6, 'L041_ch': 1.5, 'L045_ps': 1.5, 'L049_ch': 1.5, 'L052_ps': 1.5, 'L059_ps': 1.5} |
| P02 | Every swell climbs before the hit and is back under the voice before the first word | PASS | music in the first second of speech: {'L008_ch': -22.2, 'L015_ch': -21.5, 'L018_ps': -27.1, 'L025_ch': -22.6, 'L029_ps': -23.5, 'L033_ch': -22.3, 'L037_ps': -22.9, 'L041_ch': -21.3, 'L045_ps': -22.8, 'L049_ch': -24.1, 'L052_ps': -25.5, 'L059_ps': -22.1}; wrong: [] |
| P03 | Between sentences the music stays level: its gain never moves more than 3 dB in a second, and in the small gaps it is not louder than around them | PASS | largest move 2.3 dB at 408.2 s; 3 gaps, median +0.0 dB against the 2 s around, loudest [(-4.7, 370.1), (-0.0, 414.2), (1.5, 29.0)] |
| P04 | No swell touches the two claps | PASS | claps at [4.6, 416.0], too close: [] |
| G18 | A different track for each chapter and twist, none repeated | PASS | 15 tracks: gamebegins, vivaldi, firstborn, imber, noheroes, weaponofchoice, lastmarch, valleykings, notagame, lastdisaster, marchruin, ira, legendsawaken, tickingheart, dragonking |
| G3 | Median shot under 3.5 s, pictures under 5.6 s, others under 8 s, except the one unbroken shot | PASS | 169 shots, median 2.27, longest picture (4.400000000000006, 'L027'), longest (10.533333333333331, 'L033') |
| OPEN | First 50 s: a new picture every 2.3 s or faster on average | PASS | 29 shots in 51 s |
| G22 | Explainer, map, document or title graphic (chapter and main title) at least every 20 s | PASS | 49 explainers, longest gap 19.3s at 127.6 |
| CLIP | A moving clip at least every 45 s | PASS | 18 clip shots, longest gap 43.7s at 305.9 |
| G16 | Face-cam share and rhythm (limited by the recorded lines) | PASS | 77s = 17 %, longest gap 60s at 213 |
| G4 | No still, clip or photo used for two lines (trailer flashes are the one callback) | PASS | 85 different pictures, repeated: [] |
| G11 | Something new for eye or ear at least every 5 s | PASS | longest 4.0s at 370.5 |
| G10 | No green pixels around the presenter | PASS | worst (0, 'L064') |
| U01 | Chapter titles ride inside a moving story shot of 2 to 5 s, with riser, hit and at least 0.8 s of loud music | PASS | length {'L008_ch': 4.83, 'L015_ch': 4.93, 'L025_ch': 4.52, 'L033_ch': 3.97, 'L041_ch': 4.6, 'L049_ch': 4.21}; picture change {'L008_ch': 73.9, 'L015_ch': 20.1, 'L025_ch': 20.2, 'L033_ch': 19.7, 'L041_ch': 27.7, 'L049_ch': 24.3} |
| U02 | One big question is asked in the opening, comes back, and is answered in the last quarter | PASS | asked at 29 s, back at [33, 261, 276, 367], answered at 417 s of 447 |
| U03 | The cracking wax seal appears in every chapter, each time with its own sound | PASS | 11 times, per chapter [2, 1, 1, 2, 2, 1, 2] |
| U04 | One long move without a visible cut, 8 to 15 s, with something new at least every 3 s | PASS | 10.53 s at 224.4, longest wait 2.1 s |
| U05 | The suspicion meter returns in every chapter and never falls | PASS | [(0, 1), (1, 3), (3, 5), (5, 7), (7, 9), (9, 9), (9, 10)] |
| U06 | Near silence for at least a second right before the biggest betrayal, then the hit | PASS | -24.5 dB against the voice before, 8.1 dB on the hit at 239.1 s |

**31 of 31 passed.**
