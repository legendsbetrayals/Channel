# Batch recordings: cut, key and store a whole week of videos (built 28 Dec 2026 for videos 51 to 60)

One long face-cam recording for many videos plus the voiceovers go in; one `recordings/` folder per video comes out. Work in a scratch folder with `src/` (camera files), `a/` (48 kHz mono WAVs), `asr/`, `code/facekey4k.py`, `cuts.json`.

| Step | Script | What it does |
|---|---|---|
| 1 | `asr.py` | Word times with two speech models (parakeet and zipformer, sherpa-onnx releases on GitHub) |
| 2 | `match.py`, `align.py`, `build.py`, `mk.py` | Match every script line to its **last full take** by the words, never by the video number he says; cut on the waveform; writes `cuts.json` |
| 3 | `clapfix.py` | Exact clap time (biggest jump over the 100 ms before it; a clap can sit inside the last 0.2 s of a line) |
| 4 | `verify.py`, `vrep.py` | Every cut piece heard again alone and compared with the script |
| 5 | `keyall.py`, `facekey4k.py` | 4K key, 4 clips at a time, about 4 frames a second on 4 cores; resumes from `.done` files |
| 6 | `qc.py`, `peek.py` | Every keyed frame measured (holes, green, flicker, frame count) and contact sheets |
| 7 | `export.py`, `jcheck.py` | Voice per line, joined voice, raw face sound in sync, `lines.md`, joined face cam to watch |
| 8 | `adparts.py`, `clean.py` | All face lines in two files for Adobe Podcast, then cut back per line with the claps from the camera sound |
| 9 | `ship.sh`, `watch.sh` | Copy to the project files and compare every stream; `watch.sh` does 6 to 9 for each video as its key finishes |

## Lessons
- `mk.py` and `match.py` hold the paths and the hand-checked exceptions for videos 51 to 60. Change them for the next batch.
- The project files add a small label to media files, so whole-file checksums differ. Compare the streams (`shipcmp.sh`).
- `facekey4k.py` here is the newest keyer: same picture as the video 50 one plus `solid()` (screen light on the shoulder and the shiny side arm of the glasses stay solid) and about twice as fast (works only around him, pixel loops in numba).
- **Adobe Podcast:** an MP3 upload comes back as MP3 at 64 kbps, a WAV as WAV. The files pasted from Finder can be turned into WAV inside the page before the upload. The free hour per day is shared with the voiceovers. The result lined up at 0 ms.

## Edge pass (run before export)
`edgefix.py` checks every voice piece a second time in 5 ms steps. The first cutter can start a soft first sound ("s", "h", "f") up to 0.1 s late, and two lines can follow each other so closely that the next word leaks into the end. It writes `cuts2.json` with `edges` = [start, end, quiet seconds after the end]; `export.py` needs them and fades only inside that quiet. After export, transcribe the joined file again and run `jcheck.py`. `export.py` rewrites `lines.md`, so add any "Missing" note again.

## A missing line, made with the cloned voice
Only when Hassan asks for that exact line (first: Video 54 L060, 28 Dec 2026); the rule "never a cloned line" stays for everything else. Use the voice "Hassan 2" in the Artlist browser tab (2 credits a take), make a few takes, pick by speaker similarity (real 1.4 s pieces score 0.56 to 0.75) and pitch, then `fit_generated.py` matches tone and level to the neighbouring lines. Mark the line `generated` in `cuts.json` and in `lines.md`.

## Leak test (required before any cut is handed over, since 29 Dec 2026)
A transcript that matches the script proves nothing about a bad join. In Video 52 L058 the script line ended in the word "again"; the cutter joined half of the real word to the spoken "again" marker, and the text still matched. Run all of these:
1. `piece_asr.py pk|zf 0|1` then `piece_compare.py`: every piece transcribed alone by two recognisers. Look at every word both hear differently, also words that sound alike ("loose" / "lost").
2. `leak.py`: an edge that lies inside sound, and pieces under 0.75 s.
3. `marks.py`: every spoken "again" in the raw recording that lies inside a kept piece or right after one.
4. `joins.py`: words doubled at a join or inside a line, and words the script itself repeats across two lines (those stay; tell the editor).
5. `alt.py`: other takes of a line with a wrong word.

## Adobe Podcast
Upload WAV, not MP3: an MP3 comes back as a 64 kbps MP3, a WAV comes back as a 48 kHz WAV with 0 ms delay. After `clean.py`, run `cleancheck.py`: it transcribes raw and cleaned sound and shows any word Adobe changed.
