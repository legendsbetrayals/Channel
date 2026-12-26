# Legends & Betrayals: full workflow and where everything is
Written 22 Dec 2026 for the new project. Items marked (CHECK) were true on 21–22 Dec. Verify them with `device_list_dir` before relying on them.

---

## 1. The people and the split of work
- **Hassan (creator):**
  - approves scripts;
  - records the voiceovers and the face cam;
  - approves finals and uploads ("yes");
  - gives feedback.
- **Claude:** everything else, end to end.
  - topics, research and scripts;
  - splitting and cleaning the recordings, keying the face cam;
  - images, clips, voices, music and SFX;
  - explainers, maps, editing, mixing, rendering and QA;
  - thumbnails, the SEO package, the Short;
  - uploading, scheduling, the calendar and the clean-up.
- Claude never asks Hassan to click, upload or log in. Everything is already signed in on his Mac and Chrome.

---

## 2. How Hassan delivers recordings (important)
- **Voiceover (narration):** one audio file per video, already enhanced by Hassan in Adobe Podcast.
  - Name: `NN VO-enhanced-v2.wav` (e.g. `46 VO-enhanced-v2.wav`).
  - Location: `~/Documents/L&B/Downloads/`.
  - Do not enhance it again.
- **Face cam:** one big iPhone 4K green-screen video that holds the face-cam lines of SEVERAL videos in a row.
  - Current file: `~/Documents/L&B/Downloads/44 to 50 Face-cam.mov` (2.7 GB), covering videos 44–50.
  - Older ones: `35 Face-cam.mov`, `Video 36.MOV`, `Video 37 Part 1.MOV`, `Video 37 Part 2.MOV`.
  - The face-cam audio is NOT enhanced. Claude must enhance it, preferably in Adobe Podcast (Enhance) in the browser.
  - Fallback only if Adobe Podcast is impossible: ffmpeg highpass 80 Hz, afftdn, a gentle compressor and a presence boost. Say so in the report.
  - Split the combined file per video into `Claude Work/NN <Name>/facecam_raw/NN-facecam.mov`, by matching the spoken lines to each video's face-cam tab (ASR). Use a stream copy so no quality is lost.
  - Keep `44 to 50 Face-cam.mov` until videos 44–50 are all finished.
- **Retake habit:** after a mistake Hassan pauses, says "again" and restarts the sentence from its first word. Always keep only the LAST complete take.
- **The clap:** at the start, and sometimes at the end, he claps as a dramatic beat. The clap must stay audible, get a flash/punch effect, and land right after his last word. Never cut his sentence early to get to it.

---

## 3. Mac folders (root: `~/Documents/L&B/`)
- **`Downloads/`**
  - Chrome saves everything here, never in the Mac's main Downloads.
  - It holds the VO files, the combined face cam and temporary downloads (Flow/Artlist images, clips, voice mp3s, Wikipedia photos).
  - Copy what a video needs into its Claude Work folder. After delivery and Hassan's yes, delete that video's temporary downloads.
- **`Claude Work/`**
  - **`NN <Name>/`**, one folder per video, for example `46 Richard Sorge`, `47 Joan of Arc`, `48 Oleg Penkovsky`, `49 Catherine the Great`, `50 Klaus Fuchs`:
    - `script/`: `script-master.md` (full scene-locked script), `tab-voiceover.md` (VO lines only), `tab-facecam.md` (face lines only), `claims.md` (fact-check ledger).
    - `audio/`: `NN-voiceover.mp3` (a copy of the narration).
    - `facecam_raw/`: `NN-facecam.mov` (this video's face cam, split from the combined file). Video 50's folder was empty on 22 Dec (CHECK).
    - `credits.md`: every paid Artlist spend.
    - From now on, ALSO keep here: `stills/`, `plates/`, `clips/`, `archival/`, `voices/`, `music/`, `render/`, plus `plan.py` / `make.py` / `ann.py`. The cloud workspace can be wiped (it was on 22 Dec).
  - `Legends Engine/`: the engine zips, the skills backup and the README.
  - `Final Thumbnails/`, `Thumbnail Template/`: the thumbnail work.
  - `calendar.md`: every video, its status, slot and link. This is the source of truth for the schedule.
  - `topics.md`: the topic backlog.
  - `voices.md`: the character-voice assignments (one voice per character, never reused for a different person).
  - `feedback-ledger.md`: everything Hassan has asked for. Add his new feedback here.
  - `BUILD-STATUS.md`: which engine features are built and tested.
- **`Finalized Videos/`**: final mp4s with the package file names. Keep only the latest version of each video.
- **`Thumbnails for Meta/`**, **`Final Thumbnails/`**: thumbnail exports.
- An external drive, `/Volumes/Hassan Use/L&B Not Uploaded`, is sometimes connected for older material.
- The Mac is nearly full (about 14 GB free on 22 Dec). Delete temporary files after each video, but only with delete permission, and never the originals before the video is published.

---

## 4. Scripts: format and where they live
- **Master copy:** the Google Doc "L&B - Scripts" (Google Docs connector). Per-video copies are in `Claude Work/NN/script/`.
- **Format:** every line has an ID (`L001`, `L002`, …) and a source:
  - **VO lines:** narration, read in Hassan's VO file.
  - **Face-cam lines:** read to camera in the face-cam file.
  - **[VOICE] lines:** real quotes spoken in an AI character voice (Eleven v3 on Artlist), only for people who died long ago, never living people.
  - Each line also has its scene note and its sound note.
- **Structure:** cold open → trailer → title → chapters (4–5, each with a chapter card) → midpoint twist → Connect-the-Dots finale → Betrayal Index → one comment question → next-video tease → end board.
- **Supporting files:**
  - `VIDEO-ORDER.md`: the video order, used for callbacks and teases (in `outputs/lb-project`).
  - Narration text files `VIDEO_44_narration.txt` … `VIDEO_50_narration.txt` are in the old chat's attachments. The scripts for 44–50 are already written and recorded.

---

## 5. Production pipeline, step by step

### 5.1 Audio and cuts (the most important step)
1. Stage the VO and this video's face cam into the workspace.
   - Files over 400 MB must first be split on the Mac with a stream copy.
   - Note the exact offset of each piece: video and audio streams may start at slightly different times, so measure the offset and correct for it.
2. Enhance the face-cam audio (Adobe Podcast).
3. Transcribe the VO and the face audio with word timestamps (offline ASR: sherpa-onnx zipformer en; reinstall if missing).
4. Align the script lines to the ASR words (difflib).
5. Cut each line on its EXACT first and last spoken word, with about 0.1 s of air.
   - After "again", start at the final take.
   - Never keep silent face time, waiting, or breathing in before speaking.
   - Jump-cut dead pauses inside a line (face ≥ 0.32 s, VO ≥ 0.45 s).
6. **QA:** transcribe every cut piece on its own (padded with silence).
   - Its first and last words must match the script.
   - Every line appears exactly once.
   - No half take followed by a full take.
   - Fix and re-check until it passes.

### 5.2 Face cam
1. Key at full iPhone 4K quality: green-screen key → alpha + foreground.
2. Key only the spans that are used, in chunks run in the foreground, one per call. Background jobs die between turns, and two parallel jobs can run out of memory.
3. Check frames: clean edges and hair, no flicker.
4. In the edit: a hard cut on the last word, a slow alternating zoom, text behind the presenter's matte, 2-line captions on the emptier side.

### 5.3 Images and clips
- **Stills:** Flow, browser 1, project "Dec 16 - 09:19", Nano Banana 2.1 at 16:9 (0 credits).
  - One still per beat, no repeats.
  - Prompt suffix: "Cinematic photorealistic film still, 16:9 widescreen, dramatic low-key lighting, rich colour, sharp detail, no text, no watermark."
  - Never "@" in a prompt.
  - Flow blocks some prompts (for example "German officers"). Reword them neutrally.
  - **Download:** fetch each tile's image src in JS and save it as a blob named like `v46_C01.jpg`. Chrome may block several downloads at once from one site; Flow allows it.
- **Clean plates for parallax:** use the tile menu "Add to prompt", then the plate prompt (see the project instructions). Then align the plate, colour-match it and blend it only around the subject.
- **AI clips:** one every 30–45 s, 4–5 s each.
  - Flow Frames / Animate: Veo 3.1 Lite 720p 8 s, 10 credits; 50 credits a day. Download each with the tile menu: Download → 720p.
  - Artlist Video (toolkit.artlist.io, browser 1): Seedance 1.0 Pro Fast 1080p 5 s. Paid costs 1,000 credits; Unlimited is free but takes about 20 min each, up to 5 at a time.
  - Upload the start frame through the hidden file input (`file_upload`), turn Unlimited on, and download from the tile's download icon.
- **Archival photos:** Wikipedia's API in a tab (Commons may be blocked).
  - Several downloads from Wikipedia are blocked. Carry the data URLs in `window.name` to a Flow tab, then download from there.
  - Use only public-domain or CC images, and add a "SOURCE:" label on screen.
- **Character voices:** Artlist Voiceover, Eleven v3, English, with emotion tags. About 4 credits per line.
  - Download the mp3, then trim the silence and pad it (0.12 s in front, 0.15 s after).
  - Record the voice used in `voices.md`.

### 5.4 Explainers, graphics, music and SFX
- **Explainers:** at least one every 20–30 s (35–40% of the runtime):
  - maps (true scale, world → country → site, labels, inset, scale bar, moving routes and arrows);
  - evidence boards (real photos plus documents with stamps and red strings);
  - big counters for numbers, vs-splits, timelines, cause → effect diagrams, quote cards.
  - Something new moves every 1.5–2 s. Never a static graphic for more than 3 s.
- **On-image marks:**
  - glow on the WHOLE body with a name tag (red = the hero's side, cyan = the opponent, orange = a split-off group, yellow = allies, witnesses, objects);
  - circles, arrows, dotted paths, stamps, focus, paper tear, counters.
  - Each mark lands on its spoken word, has its own sound, and is checked on a test frame.
- **First 30–60 s:** the most creative part. Very fast cuts (1–2 s), AI clips, flashes, hits, big type and a fast trailer montage.
- **Music:** Epidemic Sound MCP. Energetic, driving and cinematic; a new track at every chapter and twist; never sleepy. One steady level about 20 dB under the voice; it rises only in the planned breathing pauses (title, chapters, 4 to 6 story moments; production skill, "Breathing pauses and level music"), never in the gaps between sentences.
- **SFX:** Epidemic Sound, plus the engine's SFX folder (from `legends-engine-v43-sound.zip`). Every element has a sound.

### 5.5 Render and delivery
1. Render 42 s chunks, one per call.
2. Concatenate, then encode 1440p in 3 parts (`-t 165`; `-ss 165 -t 165`; `-ss 330`; libx264 fast, crf 19, maxrate 6.4M, lanczos + unsharp).
3. Mux the audio (−14 LUFS, true peak ≤ −1 dB).
4. Run the full QA gate (project instructions). Fix every FAIL yourself.
5. Send the file in the chat, then copy it to `Finalized Videos/` with the package file name (device_commit_files with force; retry once if the Mac is offline).

---

## 6. Engine: where the code is
- **Core (le2):** `outputs/legends-engine-v2-2.tgz`, which contains core, elements, explain, maps, render, qa and t_map.
- **Newer files** were attached in the old chat; ask Hassan to attach them to the project if they are missing:
  - `cutext.py` (the CU text styles);
  - `facekey4k.py` (the 4K keyer);
  - `parallax.py` (v1; rewrite it as v2);
  - `plan45.py` and `make45.py`: the Video 45 template timeline and maker, to copy for each new video.
- **Assets:** `outputs/legends-engine-v43-code.zip` (fonts, relief maps) and `outputs/legends-engine-v43-sound.zip` (SFX). Map data comes from Natural Earth, reinstalled as needed.
- **Rewrite if missing:**
  - `annot.py`: glows from the solid cut-out (whole body, chosen by centroid), circles, arrows, paths, stamps, focus, tear, counters;
  - parallax v2;
  - `planNN.py` / `makeNN.py` / `annNN.py` for each video.
- Save the engine and every video's code to `Claude Work/Legends Engine/` and `Claude Work/NN/` on the Mac as well.

---

## 7. Thumbnails, SEO, upload and schedule
- **Thumbnails:** 3 versions (A/B/C) in the "Gunpowder" movie-poster style.
  - Story LEFT 65%; Hassan RIGHT 35%, holding a prop from the story that lights his face. His face photos are in `Final Thumbnails` / `Thumbnail Template` (CHECK).
  - A torn-paper edge between the two sides.
  - A catchphrase in two lines (white, then yellow #FFE600, ultra-wide heavy sans), with a link object running from the title into the scene.
  - Score them with vidIQ (90+). Export 1280×720 JPG under 2 MB to `Final Thumbnails/`.
- **SEO package:** follow the `legends-betrayals-video-package` skill.
  - vidIQ keywords for the US and GB.
  - A title starting with the keyword, scoring 95+.
  - The description template, with sources and playlists.
  - Tags of 450–500 characters, a pinned comment, chapters from the final edit, an .srt, file names and a 30–50 s Short.
  - Save the package in the "L&B - Scripts" Doc and in the GitHub repo `legendsbetrayals/Channel` under `videos/`.
- **Upload:** YouTube Studio in Chrome.
  - Verify the channel is Legends & Betrayals.
  - Category Education; Documentary; not made for kids; altered/synthetic content: Yes; English subtitles; end screen; playlists.
  - Never publish without Hassan's yes.
- **Schedule:** Tue, Thu, Sat and Sun at 11 pm–12 am Pakistan time, in the earliest empty slot. Update `calendar.md`.

---

## 8. Where things stand (22 Dec 2026)
- **44 Ana Montes:** final made; package and upload pending (CHECK calendar.md).
- **45 Che Guevara:** final approved and in Finalized Videos. It is the style template. Thumbnails, package and upload are pending.
- **46 Richard Sorge:** v3 is in Finalized Videos but must be redone as v4:
  - cuts on exact words, no silent face, last take only (the clap sentence at the start is cut early, and the "Stalin… business" line plays twice at the end);
  - 4K key checked;
  - energetic music;
  - many more explainers;
  - a fast, premium first 60 s.
  - Assets: face `Claude Work/46 Richard Sorge/facecam_raw/46-facecam.mov` (464 MB, split it before staging); VO `Downloads/46 VO-enhanced-v2.wav`; script `Claude Work/46 Richard Sorge/script/`.
  - Stills C01–C47, 22 plates and 5 Flow clips are in the Flow project (browser 1). 6 Artlist clips and 3 voice lines (Stalin: Boss; Sorge: Frederick Surrey; Moscow: Gravity) are in the Artlist library.
  - The Wikipedia archival photos need fetching again.
  - Credits: about 3,400 of 4,000 used.
- **47 Joan of Arc:** finished 23 Dec 2026, gate 21 of 21, waiting for Hassan's approval. Not uploaded (batch 44 to 50).
  - Mac: `Finalized Videos/joan-of-arc-why-the-king-never-saved-her.mp4`, the `-short.mp4` and `joan-of-arc-captions.srt`; thumbnails A/B/C in `Final Thumbnails`; working files in `Claude Work/47 Joan of Arc`.
  - Engine `SYSTEM/engine/v47/` (built on v46); package, credits, sources and gate report in `videos/47-joan-of-arc/`.
- **48 Oleg Penkovsky:** finished 24 Dec 2026, waiting for Hassan's approval. Not uploaded (batch 44 to 50).
  - Mac: `Finalized Videos/oleg-penkovsky-soviet-spy-who-helped-stop-a-nuclear-war.mp4`, `oleg-penkovsky-short.mp4` and `oleg-penkovsky-captions.srt`; thumbnails A/B/C in `Final Thumbnails`; working files in `Claude Work/48 Oleg Penkovsky`.
  - Engine `SYSTEM/engine/v48/` (built on v47); package, credits, sources and gate report in `videos/48-oleg-penkovsky/`.
- **49 Catherine the Great, 50 Klaus Fuchs:**
  - scripts written, VO recorded (in Downloads);
  - face cam inside `44 to 50 Face-cam.mov`;
  - folders exist in Claude Work;
  - not yet produced.
- **Mac space:** about 14 GB free. Old raw files that could free about 8 GB are `Video 36.MOV` and `Video 37 Part 1/2.MOV`. Delete them only if videos 36 and 37 are published and Hassan says yes.

---

## 9. Lessons learned
- Run QA yourself before Hassan sees anything. He should never have to report the same mistake twice.
- Cut by words (ASR), not by silence alone.
- Glow masks must cover the whole person.
- Never reuse a still. Check every annotation's position on a real frame.
- Keep everything on the Mac too. The cloud workspace can be reset.
- Background jobs die between turns: keep each run inside one call and check memory before running jobs in parallel.
