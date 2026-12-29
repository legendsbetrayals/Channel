# Engine of Video 47, Joan of Arc (from the Video 46 v4 engine)

Built on `../le2`. Paths assume `/home/claude/le2` and `/home/claude/v47`.

| File | What it does |
|---|---|
| `cuts47.py` | Finds the last full take of every script line, trims to the first and last word, jump-cuts pauses, re-hears every piece |
| `words47.py` | Word times of every line (`words.json`); scenes and effects land on these |
| `keyall.sh` + `../le2/facekey4k.py` | Keys the face-cam from the 4K original |
| `up47.py`, `up_arch.py` | Sharpens stills to 2560x1440 and enlarges small archival scans |
| `px2.py` | Parallax v2: rigid cut-out over a background filled only under the subject (no warping, no smears). `PLANE` lists crowd pictures that only get a camera move |
| `map47.py` | 1429 map engine: borders, campaign arrows, unit blocks, trains, pins, tilt camera |
| `ex47.py` | Explainer kit: photo cards, real document camera, cards, stamps, big text |
| `plan47.py` + `scenes47.py` | Timeline and the scene list: every line split on its own words |
| `make47.py` | Overlays, sound (music per chapter, scene sounds, effects, mix) and render |
| `gate47.py` | QA gate measured on the final file |

Order: cuts47, words47, keyall.sh, up47, up_arch, `px2.py k m`, `make47.py --audio au/v47_mix.wav`, `rend.sh`, encode, `gate47.py final.mp4`.

`thumb/`: thumbnail A/B/C. `prep.py` (sharpen the portrait), `key.py` (cut-out), `fix.py` (coat outline), `comp.py` (Joan and the king), then `run.py A|B|C` with `PYTHONPATH=lib` and `FACES` set to the story faces. Pictures of the creator are never stored in this public repo.

`short47.py`: the 45 s launch Short, cut from the long video's own voice and pictures.

Version 2 (approved 23 Dec 2026, breathing pauses): `asm47.py` renders only the new shots and takes the rest from the first cut, `fin2.sh` makes the 1440p master, `patch47.py` re-encodes small stretches, `gate301.py` closed the gate in one still. Recipe and numbers: `../../BLUEPRINT-VIDEO-47.md`; every shot and event with its time: `reference/timeline.json`.
