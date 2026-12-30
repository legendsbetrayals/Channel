# Engine of Video 48, Oleg Penkovsky (from the Video 47 engine)

Built on `../le2`. Paths assume `/home/claude/le2` and `/home/claude/v48`. Same files and order as `../v47/README.md`; only the new parts are listed here.

| File | What is new |
|---|---|
| `scenes48.py`, `plan48.py` | Moving chapter titles with a danger meter, photo-negative (`Neg`) reveals with a shutter, `LongShot` (one unbroken handoff), near silence before the betrayal |
| `make48.py` | `--audio` also writes which shots are real clips; the betrayal hit is stronger than the others |
| `gate48.py` | Adds U01 to U06, one test for each retention upgrade |
| `clippatch.py` | Renders only the shots whose moving clip has just arrived: `clippatch.py name1 name2`, then `splice48.py` |
| `fin.sh` | Splices patches, upscales 3 chunks at a time, joins, adds the mix |
| `short48.py` | Launch Short |
| `thumb/mk48.py` | Thumbnails A, B, C. `bodyfix.py` closes see-through cloth when the jacket and the wall have the same colour |

The living still stands in for every clip until the clip file exists, so the video can be rendered and checked early and the clips slotted in later.
Pictures of the creator (`thumb/in/`) are never stored in this public repo.

## Notes from the last round
- `repatch.py <picture> <line> <line:shot> ...` renders again only the shots that show a picture or belong to a line; then `splice48.py`, then `PARTS="..." fin.sh out.mp4`.
- `clippatch.py <clip>` does the same for a moving clip that arrived late.
- Artlist tab: a card can stay at "99 %" after its clip is done, and uploads then fail. Reload the tab after about 30 minutes.

## Real film and small patches
- `film48.sh` cuts the public-domain films in `film/` into ready clips (`film_*.mp4`, own frame on a dark blur). `Film(...)` in `plan48.py` puts them on screen with the REAL FILM tag and SOURCE line.
- `repatch.py L065:3` renders one shot again (line id, shot number from 0; `-n` only lists frames); then `splice48.py`, the audio (`make48.py --audio`), and `PARTS="10" fin.sh out.mp4` for the changed chunks (chunk = first frame // 1230).
- The film shots use a projector sound (`projector.wav`, made in code: 20 soft clicks a second with a fade) in the engine's `sfx/` folder.
