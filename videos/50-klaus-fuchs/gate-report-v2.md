# Gate report: Video 50

| ID | Rule | Result | Measured |
|---|---|---|---|
| G27 | Master is 2560x1440, 30 fps, same length as the plan | PASS | 2560x1440 30/1 493.90s vs 493.91s, 6.5 Mb/s |
| G13 | No black over 0.75 s and no frozen picture over 0.6 s before the end screen | PASS | black [] frozen [] |
| G12 | Loudness -14 LUFS +-1, true peak under -1 dB | PASS | -14.2 LUFS, -1.5 dBTP |
| R01 | Each line heard in the final file matches the script (letters) | PASS | 70 lines, under 80 %: []; heard twice: [('L002', 'a steel tower on the step of kazakhistan august twenty nine nine forty nine just before dawn'), ('L002 without music', 'a steel tower on the skin first tap of kazakhstan august twenty 1949 just before dawn'), ('L061', 'so the word it'), ('L061 without music', 'so the word it')]; misheard the same way in the raw recording: [('L061', 'so the word it')] |
| R03 | No restart, repeated part or spoken "again" | PASS | again [], too long [] |
| R02 | No word is cut: the source is quiet just outside every cut, and no waiting time inside | PASS | speech at an edge []; waiting []; 76 pieces; last words the listener misheard (names): [('L057', 'him', ['him']), ('L060', 'comments', ['below']), ('L061', 'verdict', ['it'])] |
| R17 | No line used twice | PASS | 70 lines, 76 pieces, recording played twice: [] |
| R05 | No overlaps; longer pauses only where planned (beats, chapters, trailer) | PASS | overlaps []; pauses [(1.41, 'L007'), (12.81, 'L008'), (3.31, 'L010'), (3.01, 'L014'), (3.01, 'L020'), (3.31, 'L022'), (1.41, 'L026'), (3.31, 'L029'), (3.01, 'L030'), (1.11, 'L033'), (3.31, 'L034'), (3.01, 'L037'), (4.51, 'L041'), (6.31, 'L041.3'), (4.31, 'L041.6'), (0.9, 'L043'), (1.41, 'L044'), (3.25, 'L044.5'), (1.41, 'L052'), (0.5, 'L052.5'), (1.92, 'L056'), (0.46, 'L058'), (0.66, 'L058.3'), (0.65, 'L061')] |
| X09 | Both claps loud, with a flash on the frame | PASS | at [4.64, 462.577]: (peak, flash) [(1.07, 65), (1.02, 62)] |
| G6 | Every on-screen event has its sound | PASS | 614 events, 0 silent; 125 pictures with their own scene sound |
| G25 | Voice 10 dB over music + effects in 95 % of word windows, never under 6 dB | PASS | 97.6 %, 0 of 2897 windows under 6 dB |
| X01 | Effects 10 dB under the voice in 98 % of windows | PASS | 99.9 % |
| P01 | Breathing pauses: title, every chapter and 4 to 6 story moments, each with riser, hit on the frame and loud music (1.5 s; 1.1 s or more over a moving chapter title) | PASS | 5 story pauses, 12 in all; music against the voice: {'TRAILER': 1.7, 'L009_ch': 1.6, 'L010_ps': 1.6, 'L015_ch': 1.6, 'L021_ch': 1.7, 'L022_ps': 1.7, 'L029_ps': 1.7, 'L031_ch': 1.7, 'L034_ps': 1.6, 'L038_ch': 1.6, 'L041.6_ps': 1.7, 'L045_ch': 1.7} |
| P02 | Every swell climbs before the hit and is back under the voice before the first word | PASS | music in the first second of speech: {'L009_ch': -21.8, 'L010_ps': -22.9, 'L015_ch': -21.6, 'L021_ch': -22.2, 'L022_ps': -22.2, 'L029_ps': -23.0, 'L031_ch': -23.1, 'L034_ps': -23.5, 'L038_ch': -23.2, 'L041.6_ps': -21.9, 'L045_ch': -26.2}; wrong: [] |
| P03 | Between sentences the music stays level: its gain never moves more than 3 dB in a second, and in the small gaps it is not louder than around them | PASS | largest move 2.0 dB at 243.0 s; 5 gaps, median +1.1 dB against the 2 s around, loudest [(1.1, 446.5), (1.2, 339.1), (1.4, 42.2)] |
| P04 | No swell touches the two claps | PASS | claps at [4.6, 462.6], too close: [] |
| G18 | A different track for each chapter and twist, none repeated | PASS | 15 tracks: ignitionprotocol, launchsequence, turningstones, codeofviolence, digitaltitan, heliosignites, moments, majestica, deadlock, replicants, dox, devilsown, invictus, thelegendbegins, neonblitz |
| G3 | Median shot under 3.5 s, pictures under 5.6 s (a spoken character quote may hold 6 s), others under 8 s, except the one unbroken shot | PASS | 196 shots, median 2.30, longest picture (5.899999999999977, 'L058.3'), longest (10.900000000000006, 'L032') |
| OPEN | First 50 s: a new picture every 2.3 s or faster on average | PASS | 22 shots in 51 s, 1.3 s of it is the pause before his name |
| G22 | Explainer, map, quote card or title graphic at least every 20 s (the slow confession scene the creator asked for is the one planned exception) | PASS | 58 explainers, longest gap 16.7s at 90.4 |
| CLIP | A moving clip at least every 45 s | PASS | 35 clip shots, longest gap 43.9s at 267.4 |
| G16 | Face-cam share and rhythm (limited by the recorded lines) | PASS | 78s = 16 %, longest gap 77s at 195 |
| G4 | No still, clip or photo used for two lines (trailer flashes are the one callback; a second framing inside the same line counts once) | PASS | 108 different pictures, repeated: [] |
| G11 | Something new for eye or ear at least every 5 s | PASS | longest 4.3s at 299.1 |
| G10 | No green pixels around the presenter | PASS | worst (10, 'L042') |
| U01 | Chapter titles ride inside a moving story shot of 2 to 5 s, with riser, hit and at least 0.8 s of loud music | PASS | length {'L009_ch': 4.38, 'L015_ch': 4.25, 'L021_ch': 4.6, 'L031_ch': 4.09, 'L038_ch': 4.0, 'L045_ch': 4.94}; picture change {'L009_ch': 60.7, 'L015_ch': 22.7, 'L021_ch': 18.8, 'L031_ch': 30.5, 'L038_ch': 29.2, 'L045_ch': 27.9} |
| U02 | One big question is asked in the opening, comes back, and is answered in the last quarter | PASS | asked at 43 s, back at [49, 408], answered at 416 s of 494 |
| U03 | The wall of code numbers appears in every chapter, each time with its own sound | PASS | 16 times, per chapter [2, 2, 2, 2, 3, 1, 4] |
| U04 | One long move without a visible cut, 8 to 15 s, with something new at least every 3 s | PASS | 10.90 s at 241.2, longest wait 1.7 s |
| U05 | The pressure meter returns in every chapter and never falls | PASS | [(0, 1), (1, 3), (3, 5), (5, 7), (7, 9), (9, 9), (9, 10)] |
| U06 | Near silence for at least a second right before the biggest betrayal, then the hit | PASS | -27.2 dB against the voice before, 6.4 dB on the hit at 432.4 s |
| T01 | A pause of at least 0.9 s before every twist, with the music gone just before the words | PASS | pause {'L007.5': 1.41, 'L026.5': 1.41, 'L034': 1.11, 'L041.3': 4.51, 'L041.6': 6.31, 'L044.5': 1.41, 'L052.5': 1.41}; music {'L007.5': -120.0, 'L026.5': -120.0, 'L041.3': -120.0, 'L041.6': -120.0, 'L044.5': -120.0, 'L052.5': -120.0} |
| T02 | The characters say their sourced words in full, labelled AI VOICE with the source | PASS | heard {'L043.5': 1.0, 'L058.3': 1.0} |
| T03 | The confession scene: 25 to 45 s, 8 to 11 shots, no explainer inside | PASS | 26.6 s, shots [4.3, 3.2, 2.7, 2.0, 3.5, 3.0, 4.1, 3.8] |

**34 of 34 passed.**
