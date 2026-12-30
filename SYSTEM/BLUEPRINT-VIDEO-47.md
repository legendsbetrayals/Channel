# Blueprint: how Video 47 (Joan of Arc, version 2) was made

Hassan, 23 Dec 2026: "that's the video I wanted. It's perfect in all aspects now. So in future I want you to do exactly the same kind of videos." This is the reference for every later video, and for other channels that copy the style. All numbers are measured on the approved file (8:03) or read from its code.

**From Video 48, `RETENTION-UPGRADES.md` adds five upgrades and replaces the separate chapter cards with short moving chapter titles.**

## 1. Order of work
1. Listen to the raw recording at word level. Take the last full take of each script line.
2. Cut every line on its waveform, not on the transcript's times. Hear every cut piece again and compare it with the script.
3. Get the time of every word. Every picture, text, map move and sound lands on a word.
4. Write the shot list (`plan47.py`, `scenes47.py`): each line split into its own shots, each shot built for what that line says.
5. Make all pictures and clips, view each at full size, then build.
6. Build the sound from the same event list as the picture.
7. View a contact sheet of the render, run the gate on the final file, get an independent review, fix, run the gate again.

## 2. Cuts and voice (`cuts47.py`)
- Speech edge: 38 dB under the line's own peak. Air kept: 0.05 s before the first word, 0.10 s after the last.
- Pauses inside a line over 0.45 s (voiceover) or 0.32 s (camera) are cut down to 0.09 s of air on each side.
- Between pieces and lines: usually about 0.1 s, up to about 0.35 to 0.45 s at a beat. Longer only in the planned breathing pauses.
- Every sentence at the same loudness; the camera voice is matched in tone to the voiceover.

## 3. Rhythm and shot mix (173 shots in 483 s)
| Type | Shots | Share of time | Typical length |
|---|---|---|---|
| Stills with real layers moving | 58 | 29 % | 2.3 s |
| Moving clips | 34 | 14 % | 1.8 s |
| Explainers | 38 | 25 % | 3.0 s |
| Face on camera, with something beside him | 15 | 12 % | 4.1 s |
| Maps and documents | 7 | 4 % | 2.4 to 3 s |
| Real archive pictures with a source line | 8 | 4 % | 2.2 s |
| Breathing pauses, title, chapter openings | 12 | 10 % | 2.8 to 4.9 s |
| End screen | 1 | 3 % | 15 s |
- Median shot 2.5 s; no picture over 5.6 s; first 51 s has 25 shots.
- An explainer, map, document or title at least every 20 s; a moving clip at least every 45 s; something new for eye or ear at least every 5 s.
- 92 different pictures, none used for two lines. Trailer flashes are the only callback.

## 4. Sound
- 519 on-screen events, about one per second, every one with its own sound; 106 pictures also have their own scene sound (wind, crowd, bells, waves).
- 15 different licensed tracks, a new one at each chapter and twist, each starting on its strongest stretch.
- Music bed about 20 dB under the voice, one level; background sounds also stay calm between sentences.
- Swells only in 12 planned pauses: riser and music climb 0.5 to 1.4 s, hit on the picture change, loud (about the level of the voice) 1.5 to 2.5 s, fall about 1.1 s, back down before the first word.
- Voice 10 dB over everything else in 95 % of word windows, never under 6 dB apart from single windows. -14 LUFS, true peak under -1 dB.

## 5. Look
- Text: big Inter numbers, Instrument Serif sentence, yellow Playfair italic keyword, JetBrains Mono label with a red underline. Flat colour, soft shadow. No running captions.
- Face keyed from the 4K original; text behind him on his empty side, never over his face.
- Stills: subject cut out rigid, moved over a cleaned background. No depth warping, no smears.
- Pause pictures: strongest shot of the moment, no words, slow push-in, soft light sweep, embers, ash or dust, thin black bars, small camera thump on the hit.

## 6. Files
`SYSTEM/engine/v47/` (README there gives the order), `SYSTEM/engine/le2/`, `SYSTEM/engine/v47/reference/timeline.json` (every shot, event, line and swell of the approved cut with its time), `SYSTEM/feedback-ledger.md`. Not in the repo: AI models, fonts, sound files, his recordings and photos.
