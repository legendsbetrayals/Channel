# Gate report: Video 48

| ID | Rule | Result | Measured |
|---|---|---|---|
| G27 | Master is 2560x1440, 30 fps, same length as the plan | PASS | 2560x1440 30/1 476.27s vs 476.28s, 6.3 Mb/s |
| G13 | No black over 0.75 s and no frozen picture over 0.6 s before the end screen | PASS | black [] frozen [] |
| G12 | Loudness -14 LUFS +-1, true peak under -1 dB | PASS | -14.0 LUFS, -1.8 dBTP |
| R01 | Each line heard in the final file matches the script (letters) | PASS | 69 lines, under 80 %: []; heard twice: [] |
| R03 | No restart, repeated part or spoken "again" | PASS | again [], too long [] |
| R02 | No word is cut: the source is quiet just outside every cut, and no waiting time inside | PASS | speech at an edge []; waiting []; 77 pieces; last words the listener misheard (names): [('L052', 'death', ['death'])] |
| R17 | No line used twice | PASS | 69 lines, 77 pieces, recording played twice: [] |
| R05 | No overlaps; longer pauses only where planned (beats, chapters, trailer) | PASS | overlaps []; pauses [(0.5, 'L007'), (0.75, 'L008'), (9.14, 'TRAILER'), (3.01, 'L014'), (3.31, 'L019'), (3.01, 'L021'), (3.2, 'L031'), (1.75, 'L033'), (3.31, 'L035'), (3.35, 'L039'), (3.31, 'L044'), (3.35, 'L048'), (3.31, 'L053'), (0.41, 'L056'), (0.7, 'L060'), (3.31, 'L063'), (0.41, 'L067')] |
| X09 | Both claps loud, with a flash on the frame | PASS | at [5.68, 443.34]: (peak, flash) [(0.94, 66), (0.94, 61)] |
| G6 | Every on-screen event has its sound | PASS | 525 events, 0 silent; 83 pictures with their own scene sound |
| G25 | Voice 10 dB over music + effects in 95 % of word windows, never under 6 dB | PASS | 97.5 %, 0 of 2847 windows under 6 dB |
| X01 | Effects 10 dB under the voice in 98 % of windows | PASS | 99.9 % |
| P01 | Breathing pauses: title, every chapter and 4 to 6 story moments, each with riser, hit on the frame and loud music (1.5 s; 1.1 s or more over a moving chapter title) | PASS | 5 story pauses, 12 in all; music against the voice: {'TRAILER': 1.7, 'L009_ch': 1.7, 'L015_ch': 1.7, 'L019_ps': 1.6, 'L022_ch': 1.8, 'L032_ch': 1.6, 'L035_ps': 1.7, 'L040_ch': 1.6, 'L044_ps': 1.7, 'L049_ch': 1.6, 'L053_ps': 1.7, 'L063_ps': 1.8} |
| P02 | Every swell climbs before the hit and is back under the voice before the first word | PASS | music in the first second of speech: {'L009_ch': -22.4, 'L015_ch': -22.6, 'L019_ps': -21.8, 'L022_ch': -22.0, 'L032_ch': -22.7, 'L035_ps': -22.8, 'L040_ch': -25.7, 'L044_ps': -25.1, 'L049_ch': -22.1, 'L053_ps': -23.2, 'L063_ps': -22.1}; wrong: [] |
| P03 | Between sentences the music stays level: its gain never moves more than 3 dB in a second, and in the small gaps it is not louder than around them | PASS | largest move 2.4 dB at 130.4 s; 4 gaps, median -0.8 dB against the 2 s around, loudest [(-1.3, 441.2), (-0.2, 40.0), (0.9, 426.3)] |
| P04 | No swell touches the two claps | PASS | claps at [5.7, 443.3], too close: [] |
| G18 | A different track for each chapter and twist, none repeated | PASS | 15 tracks: payday, battleofthebrains, foolmetwice, hidenseek, anewdaybegins, destinedforthis, outofelement, notimeleft, typee, outcast, reactiontime, yousavedme, thehouroftruth, lightfooted, dissemination |
| G3 | Median shot under 3.5 s, pictures under 5.6 s, others under 8 s, except the one unbroken handoff shot | PASS | 172 shots, median 2.53, longest picture (5.099999999999994, 'L019'), longest (8.23333333333332, 'L025') |
| OPEN | First 50 s: a new picture every 2.3 s or faster on average | PASS | 23 shots in 51 s |
| G22 | Explainer, map, document or title graphic (chapter and main title) at least every 20 s | PASS | 61 explainers, longest gap 19.8s at 35.6 |
| CLIP | A moving clip at least every 45 s | PASS | 14 clip shots, longest gap 44.5s at 70.7 |
| G16 | Face-cam share and rhythm (limited by the recorded lines) | PASS | 76s = 16 %, longest gap 64s at 363 |
| G4 | No still, clip or photo used for two lines (trailer flashes are the one callback) | PASS | 86 different pictures, repeated: [] |
| G11 | Something new for eye or ear at least every 5 s | PASS | longest 3.8s at 405.3 |
| G10 | No green pixels around the presenter | PASS | worst (0, 'L069') |
| U01 | Chapter titles ride inside a moving story shot of 2 to 5 s, with riser, hit and at least 0.8 s of loud music | PASS | length {'L009_ch': 3.84, 'L015_ch': 4.64, 'L022_ch': 4.01, 'L032_ch': 4.69, 'L040_ch': 3.9, 'L049_ch': 4.99}; picture change {'L009_ch': 55.3, 'L015_ch': 45.4, 'L022_ch': 33.0, 'L032_ch': 20.5, 'L040_ch': 18.6, 'L049_ch': 22.2} |
| U02 | One big question is asked in the opening, comes back, and is answered in the last quarter | PASS | asked at 41 s, back at [264, 367], answered at 372 s of 476 |
| U03 | The Minox shutter and film negative appear in every chapter, each time with their own sound | PASS | 12 times, per chapter [3, 1, 1, 2, 2, 1, 2] |
| U04 | One secret handoff without a visible cut, 8 to 15 s, with something new at least every 3 s | PASS | 8.23 s at 162.8, longest wait 2.2 s |
| U05 | The danger meter returns in every chapter and never falls | PASS | [(0, 1), (1, 2), (2, 4), (4, 6), (6, 8), (8, 10), (10, 10)] |
| U06 | Near silence for at least a second right before the biggest betrayal, then the hit | PASS | -26.2 dB against the voice before, 7.7 dB on the hit at 219.9 s |

**31 of 31 passed.**
