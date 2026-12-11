# The v43 engine (built the approved reference video, 43 v4)

Code in `SYSTEM/engine/v43/`. Python 3, NumPy, OpenCV, Pillow, soundfile, ffmpeg; ONNX Runtime for the face matte; sherpa-onnx for word-timed transcription (`voice/zt.py`). Paths inside the scripts point to the cloud workspace (`/home/claude/v43/...`); change the constants at the top of each file for a new video folder.

**Assets the code expects (not in git; they live in the Mac zips `legends-engine-v43-code.zip` and `legends-engine-v43-sound.zip` in `L&B/Claude Work/`):** the six channel fonts (`/home/claude/fonts/lb/`), the SFX library (`eng/sfx/`), the home-set background `set43.png`, the RVM matte model (`rvm_mobilenetv3_fp32.onnx`), the map geodata (`countries-50m.json`, relief rasters), and per-video clips, stills, music and voices. After video 43, add the new SFX (`sfx4/`) to the sound zip.

> The engine is the tool; the skills are the law. Upgrades required by the 11 Dec 2026 rules are listed at the bottom and must be built (and the gate tests with them) before the next video.

## Run order

| # | Script | Does | Inputs → outputs |
|---|---|---|---|
| 1 | `voice/cut48.py`, `voice/realign.py`, `voice/tighten.py`, `voice/qa_words.py`, `voice/rebuild48.py` | Accurate cut (4.5): word-timed ASR, keep the last complete take, tighten pauses, rebuild the clean voice | enhanced voice → `voice_final.wav`, word timings |
| 2 | `voice/eqmatch.py` | Matches the tone of separate recordings | → matched lines |
| 3 | `build/timeline.py` | Line events with word times | script + words → `timeline.json` |
| 4 | `build/voice4.py` | Cuts the narrator's quotes at silent points (`snap`) and inserts the character voices with their beats; can drop words (e.g. "in the Paris" → "in Paris") | `voice_final.wav` + `voices/V*.mp3` → `voice_v4.wav`, `tmap4.json` (old→new time map), `timeline4.json` |
| 5 | `build/fixwords.py` | Character-voice word times; spelling fixes for transcription errors (Murat, Joachim, Talleyrand, Essonne…) | `timeline4.json` (in place) |
| 6 | `plan_v4.py` | The scene plan: per line, the scenes (type, asset, note, SFX), music sections, voices | (data) |
| 7 | `build/shots4.py` | Scene list: splits each line's words across its planned scenes, asset overrides, character-voice scenes, auto-split of any non-HOLD shot over 4.5 s (second half a punch-in or an alternate shot) | plan + `timeline4.json` → `shots4.json` |
| 8 | `build/caps4.py` | Big captions with tiers, only on clip/still/map shots, ≥4 s apart, tier A ≥30 s apart | → `caps4.json` |
| 9 | `facecam/proc_face.py` (+ `keyer2.py`, `look.py`) | Face-cam: HDR tone map, two-matte key, despill, edge clean, grade, per line fg + alpha | iPhone 4K file + `face4k_map.json` → `out/<line>_fg.mp4`, `_a.mp4`, `.json` |
| 10 | `maps/livemap.py`, `m_campaign.py`, `m_leipzig.py`, `m_extra.py`, `mixmaps.py` | The living campaign maps (pins, armies, medallions, battles, counters, finale) | → `maps/out/map_*.mp4` |
| 11 | `build/render4.py` (imports `build/render.py`) | Frame compositor: clips, living stills, maps, devices (boards, counters, envelopes, scales, typewriter…), character-voice scenes, face-cam with side stage, stamps, name tags, intros, coming-up flashes, big captions, caption bar, colour script | `python3 render4.py <f0> <f1> out.mp4` (or `<frame> 0 out.png png` for a test frame) |
| 12 | `build/mix4.py` | Voice (character lines with room), music cues with ducking and silence drops, every SFX tied to its scene, device, caption and map event; loudness | → `mix4_final.wav`, `sfx4_log.json`, `music4_profile.json` |
| 13 | `build/gate.py` | Gate tests G1–G19 → `gate-report.md` | `gate.py final.mp4` |
| — | `mksheet_v4.py`, `sheet_tpl.html` | The picture sheet page | → artifact page |

Rendering video 43: 20,349 frames at 30 fps in 9 chunks of 2,400 frames, two workers in parallel, about 45 minutes; then `ffmpeg -f concat` of the chunks, mux with the mix, scale to 2560×1440 (lanczos), x264 crf 17, AAC 320k, faststart.

## lbv5: the 11 Dec 2026 upgrade (built and tested on the internal reel)
Code in `SYSTEM/engine/lbv5/` (graphics, sound, gates) and `SYSTEM/engine/facecam/` (face 5.8b). The v43 code above stays as the reference for maps and the older device set until each piece is ported.

| Upgrade | Where | Status |
|---|---|---|
| Native 2560×1440 master: layout written in logical 1920×1080, drawn at physical size (no final upscale) | `lbv5/core.py` (`Canvas`, `LFont`, `S`) | BUILT AND TESTED (G24) |
| Face 5.8b: HLG → linear, Hable tone map (same maths as ffmpeg `tonemap=hable`), RVM at 1920 internal, YuNet face zone (face forced opaque only inside the person; glasses band decided by the colour key), local-screen chroma edge, guided filter, temporal edge EMA, linear-light unmix, lens despill, multi-scale edge decontamination `halo_kill` v2, one resize 4K → 1760×1440, lossless FFV1 RGBA | `facecam/keyer3.py`, `facecam/proc_face3.py` | BUILT AND TESTED (G10: sharpness 0.998 / 1.052 vs source, 0 green px in the face) |
| `events.json`: one list drives picture and sound (every element has an `*_events(spec)` twin) | `lbv5/elements.py`, `lbv5/reel5.py` | BUILT AND TESTED |
| 7.3a SFX level windows, phone-band presence layer, texture repeat limit | `lbv5/audio.py` (`prep`, `place_sfx`, `measure_windows`) | BUILT AND TESTED (G21: 48/48 inside) |
| 4.6 one-voice pass: voiced-only 1/3-octave EQ match per sentence + level, speaker fingerprint on sentences ≥ 4 s | `lbv5/audio.py` (`one_voice`, `one_voice_check`) | BUILT AND TESTED (G20: 14/14) |
| 5.6a explainer library: roster, ladder, timeline, cause chain, scale compare, meter, split screen, mystery card, inset map, doc card, all with a dimmed stage | `lbv5/elements.py` | BUILT AND TESTED (frame sheet) |
| 6.9a vintage portrait card + face-crop of real portraits (YuNet) | `lbv5/elements.py`, `lbv5/core.py` (`face_crop`) | BUILT AND TESTED |
| Gates G10, G20–G24 | `lbv5/gate5.py` | BUILT AND TESTED |

**Run order for a new video (lbv5):** `facecam/proc_face3.py <map> <4K source> <out> 1440 <lines>` (≈ 4.8 s a frame on 2 cores; start it first and let it run in the background) → plan the scenes and element specs in a `reelN.py`-style plan (`plan()` writes `events.json`) → `audio_build()` (one-voice pass, SFX in windows, music, loudness) → `video()` (frames at 2560×1440) → mux → `gate5.py <dir> <script dir>`.

**Speed note:** the face key is the slow step (about 1.5–2 hours for 12–16 face lines). It starts as soon as the recording lands, before anything else.

**Source note:** the iPhone file `IMG_4822.mov` is HEVC 4K60 HLG at 27 Mbps. If the phone is set to record at a higher bitrate (ProRes or "Most Compatible" off with 4K60 at high efficiency), the face gets even more fine detail.
