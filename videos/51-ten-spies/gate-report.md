# Gate report: Video 51

| ID | Rule | Result | Measured |
|---|---|---|---|
| G27 | Master is 2560x1440, 30 fps, same length as the plan | PASS | 2560x1440 30/1 894.93s vs 894.93s, 6.5 Mb/s |
| G13 | No black over 0.75 s and no frozen picture over 0.6 s before the end screen | PASS | black [] frozen [] |
| G12 | Loudness -14 LUFS +-1, true peak under -1 dB | PASS | -13.4 LUFS, -1.9 dBTP |
| R01 | Each line heard in the final file matches the script (letters) | PASS | 114 lines, under 80 %: []; heard twice: []; misheard the same way in the raw recording: [] |
| R03 | No restart, repeated part or spoken "again" | PASS | again [], too long [] |
| R02 | No word is cut: each line starts and ends quiet and is played whole | FAIL | speech at an edge []; waiting [('V09', 0.46, 0.2), ('L036', 0.18, 0.56), ('L047', 0.18, 0.6), ('L051', 0.48, 0.5), ('L058', 0.48, 0.5), ('L074', 0.18, 0.52), ('L083', 0.08, 0.52), ('L090', 0.16, 0.52), ('L102', 0.24, 0.54), ('L103', 0.16, 0.7)]; not whole []; last words the listener misheard (names): [('L014', 'embassy', ['imbeci']), ('L019', 'sorge', ['serge']), ('L023', 'mi6', ['six']), ('L027', 'head', ['head']), ('L064', 'away', ['whip']), ('L069', 'spies', ['no']), ('L073', 'him', ['him'])] |
| R17 | No line used twice, none missing, script order kept | PASS | 114 lines |
| R05 | No overlaps; longer pauses only where planned (beats, chapters, trailer) | PASS | overlaps []; pauses [(10.45, 'L004'), (2.85, 'L005'), (3.05, 'V10'), (0.45, 'L019'), (0.55, 'L020'), (3.05, 'V09'), (3.81, 'L025'), (0.6, 'V08'), (2.85, 'L028'), (0.45, 'L036'), (0.6, 'L037'), (3.05, 'V07'), (0.85, 'L044'), (0.55, 'L045'), (3.49, 'L050'), (2.85, 'L051'), (3.05, 'V05'), (3.71, 'L063'), (3.05, 'V04'), (3.81, 'L072'), (3.05, 'V03'), (4.1, 'V02'), (2.85, 'L082'), (4.0, 'L086'), (1.0, 'L087'), (5.8, 'L095'), (4.1, 'L096'), (0.55, 'L098'), (0.85, 'L099'), (0.5, 'L100'), (0.54, 'L103')] |
| X09 | Both claps loud, with a flash on the frame | PASS | at [4.458, 852.806]: (peak, flash) [(1.07, 55), (1.05, 71)] |
| G6 | Every on-screen event has its sound | PASS | 921 events, 0 silent; 174 pictures with their own scene sound |
| G25 | Voice 10 dB over music + effects in 95 % of word windows, never under 6 dB | PASS | 98.5 %, 2 of 5625 windows under 6 dB |
| X01 | Effects 10 dB under the voice in 98 % of windows | PASS | 100.0 % |
| P01 | Breathing pauses: title, every chapter and 4 to 6 story moments, each with riser, hit on the frame and loud music (1.5 s; 1.1 s or more over a moving chapter title) | PASS | 6 story pauses, 17 in all; music against the voice: {'TRAILER': 1.4, '#L006': 1.2, '#L013': 1.4, '#L021': 1.4, '%watch': 1.4, '#L029': 1.4, '#L038': 1.3, '%snap': 1.3, '#L052': 1.4, '#L059': 1.4, '%search': 1.4, '#L067': 1.3, '%plane': 1.4, '#L075': 1.3, '#L083': 1.2, '%snow': 1.4, '%ames': 1.4} |
| P02 | Every swell climbs before the hit and is back under the voice before the first word | PASS | music in the first second of speech: {'TRAILER': -22.2, '#L006': -22.4, '#L013': -23.5, '#L021': -24.5, '%watch': -23.7, '#L029': -23.7, '#L038': -25.1, '%snap': -21.9, '#L052': -22.5, '#L059': -20.2, '%search': -25.7, '#L067': -20.9, '%plane': -20.9, '#L075': -23.9, '#L083': -22.4, '%snow': -23.0, '%ames': -22.4}; wrong: [] |
| P03 | Between sentences the music stays level: its gain never moves more than 3 dB in a second, and in the small gaps it is not louder than around them | PASS | largest move 2.6 dB at 132.6 s; 7 gaps, median +0.6 dB against the 2 s around, loudest [(1.5, 156.2), (1.8, 396.7), (2.1, 879.8)] |
| P04 | No swell touches the two claps | PASS | claps at [4.5, 852.8], too close: [] |
| G18 | A different track for each chapter and twist, none repeated | PASS | 23 tracks: Reaction Time, Legends Awaken, Hide n' Seek, The Logic of Tyrants, No Time Left, The Ticking Heart, Type E, Shadow of Mortus, March to Ruin, Last March Of Heroes, It's Not a Game, Vertical Limit, Fool Me Twice, Phantom Blackout, Dissemination, Arc of Destiny, Alpha Squad, Weapon of Choice, The Hour of Truth, There Are No Heroes, Ira, A Poisoned Dagger, The Game Begins |
| G3 | Median shot under 3.5 s, pictures under 5.6 s (a spoken character quote may hold 6 s), others under 8 s, except the one unbroken shot | PASS | 288 shots, median 2.83, longest picture (8.133333333333326, 'V04'), longest (12.666666666666686, 'L048') |
| OPEN | First 50 s: a new picture every 2.3 s or faster on average | PASS | 27 shots in 51 s, title included |
| G22 | Explainer, map, quote card or title graphic at least every 20 s (the one big slow scene is the planned exception) | FAIL | 81 explainers, longest gap 23.8s at 654.7 |
| CLIP | A moving clip at least every 45 s | PASS | 72 clip shots, longest gap 41.1s at 472.3 |
| G16 | Face-cam share and rhythm (limited by the recorded lines) | FAIL | 99s = 11 %, longest gap 77s at 305 |
| G4 | No still, clip or photo used for two lines (trailer flashes and the empty chair are the planned callbacks; a second framing inside the same line counts once) | PASS | 186 different pictures, repeated: [] |
| G11 | Something new for eye or ear at least every 5 s | FAIL | longest 5.2s at 550.8 |
| G10 | No green pixels around the presenter | PASS | worst (0, 'L103') |
| U01 | Chapter titles ride inside a moving story shot of 2 to 6 s, with riser, hit and at least 0.8 s of loud music | PASS | length {'#L006': 3.63, '#L013': 5.33, '#L021': 5.6, '#L029': 4.6, '#L038': 4.03, '#L052': 3.63, '#L059': 4.2, '#L067': 4.1, '#L075': 4.17, '#L083': 3.67}; picture change {'#L006': 64.6, '#L013': 63.9, '#L021': 62.6, '#L029': 55.9, '#L038': 65.6, '#L052': 57.6, '#L059': 60.9, '#L067': 68.0, '#L075': 69.8, '#L083': 63.2} |
| U02 | One big question is asked in the opening, comes back, and is answered in the last quarter | PASS | asked at 17 s, back at 239 s and 405 s, answered at 750 s of 895 |
| U03 | The steel drawer or the red thread appears in every chapter, each time with its own sound | PASS | 21 times, per chapter [1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 4] |
| U04 | One long move without a visible cut, 8 to 15 s, with something new at least every 3 s | PASS | 12.67 s at 397.0, longest wait 2.1 s |
| U05 | The damage meter returns in every chapter and never falls | PASS | [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10)] |
| U06 | Near silence for more than a second right before his name, then the hit | PASS | -15.1 dB against the voice in the silent shot (music -120 dB), 6.7 dB on the hit at 817.1 s |
| T01 | Two silent slow shots of 3.5 to 6 s, and the music is gone just before the five hardest lines | PASS | silent shots {'~two': 3.8, '~glass': 5.7}; music {'L020': -120.0, 'L037': -87.1, 'L045': -120.0, 'L088': -120.0, 'L099': -120.0} |
| T02 | Washington says his words in full, labelled AI VOICE | PASS | heard 1.00 |
| T03 | The big scene (the two men in one room): 25 to 45 s, 8 to 12 shots, no explainer inside | PASS | 30.3 s, shots [1.7, 1.3, 3.6, 3.6, 1.5, 2.7, 3.0, 2.9, 2.8, 3.6, 3.6] |

**30 of 34 passed.**
