# Engine of Video 46 (v4, 22 Dec 2026)

Built on `../le2`. Paths assume `/home/claude/le2` and `/home/claude/v46`.

| File | What it does |
|---|---|
| `cuts46.py` | Finds the last full take of every script line, trims to the first and last word, jump-cuts pauses, re-hears every piece |
| `words46.py` | Word times of every line (`words.json`); scenes and effects land on these |
| `keyall.sh` + `../le2/facekey4k.py` | Keys the face-cam from the 4K original |
| `up46.py`, `up_arch.py` | Sharpens stills to 2560x1440 and enlarges small archival scans |
| `px2.py` | Parallax v2: rigid cut-out over a background filled only under the subject (no warping, no smears). `PLANE` lists crowd pictures that only get a camera move |
| `map46.py` | 1941 map engine: borders, campaign arrows, unit blocks, trains, pins, tilt camera |
| `ex46.py` | Explainer kit: photo cards, real document camera, cards, stamps, big text |
| `plan46.py` + `scenes46.py` | Timeline and the scene list: every line split on its own words |
| `make46.py` | Overlays, sound (music per chapter, scene sounds, effects, mix) and render |
| `gate46.py` | QA gate measured on the final file |

Order: cuts46, words46, keyall.sh, up46, up_arch, `px2.py k m`, `make46.py --audio au/v46_mix.wav`, `rend.sh`, encode, `gate46.py final.mp4`.
