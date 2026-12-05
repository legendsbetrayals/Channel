# Legends & Betrayals — Video Edit Standards (PRIORITY, read before ANY video task)

## North star
Ultra premium · ultra professional · ultra elegant · aesthetic · ultra cinematic.
Every frame should feel like a Netflix show / fast-paced Hollywood film. 100% retention — no second where interest drops.

## Face (green screen, iPhone 13 Pro Max 4K60)
- Keep original framing (no punch-in crops that soften). Smooth slow zoom in/out while talking.
- Natural, bright, true colours (skin, shirt). Crisp detail. Never darken/desaturate/recolour body or clothes.
- Clean key (difference key, no spill/edges). Subtle side light + faint rim only.
- Background: dark, relevant, premium set (e.g. animated period office/study for the story). No bokeh dots.
- Face share ~15% of runtime unless told otherwise.

## Scenes
- Artlist (Chrome, Unlimited ON, Kling 2.5 Turbo Pro 1080p) clips from 2K Nano Banana 2 start frames; consistent character via Artlist reference.
- Never put brand names (Netflix etc.) in prompts — describe the look instead. No text/logos in generated images.
- Scene length ≤3 s; explainers may be longer.

## Maps & explainers (animated, character-driven)
- Person token (portrait icon with signature element: e.g. Lincoln top hat/beard) travels routes with glowing trail + whoosh/arrival SFX.
- Armies: unit markers advancing, front lines, sweeping arrows, drums/battle rumble.
- Missiles: arcing missile with smoke trail → flash, shockwave rings, strike marker; launch roar/whistle/boom.
- Jets: formation fly-bys with contrails, strike flashes; ships with wakes; radio waves, border control changes, camera follows action.
- Icons generated once in Artlist, reused; animation in code.

## Text & captions
- 2.39:1 letterbox. Short captions in bottom bar; big titles only over darkened frames. Never cover faces/key objects. No boxes.
- Every cut, caption and title synced to exact word timestamps (word-level transcript of final voice).

## Sound
- Voice: denoise, EQ warmth/presence, de-ess, compression, subtle room, loud (~-12 LUFS master).
- Music bed ducked under voice; risers, impacts, whooshes on cuts/titles/maps.

## Quality / delivery
- Render in 10–15 s chunks at near-lossless, single final encode (high bitrate, ≤400 MB per file for transfer).
- Pinpoint fixes: re-render only affected chunks. Save project (clips, chunks, scripts) to the video's folder on the Mac.
- Raw footage: clean wrong pronunciations, pauses, retakes from word-level transcript.
- Optional deep QA pass (frame grids, caption timing vs transcript, audio levels), fix only affected chunks.

## Thumbnail rule (always)
- Before writing prompts, run a self-questioning pass: What is the single most shocking true moment? What does a viewer understand in 0.5s at phone size? Does the text contradict or extend the title? Is any quote invented or any claim false? Could text be covered by a head? Which past failures apply (green beard, wound reads as an eye, head covering letters, missing props)?
- Always deliver 3 FULL prompts with 3 DIFFERENT stories and 3 DIFFERENT texts, ready for YouTube Test & Compare (A/B/C).

## Edit blueprint v2 (from analysis of 10 finished videos, Dec 2026)
Findings in the old videos:
- dull, grey grade
- shots held 6–8s mid-video, repeated frames, black gaps
- master too loud and squashed (−8 LUFS, LRA ~3)
- static maps and archive cards
- small, inconsistent captions

The new standard:
- PACING: hook (0:00–0:45) cut every 1–2s, cold open on the most shocking moment. Body max 2–3s per shot. A pattern interrupt every 20–30s (map / document / counter / face punch-in). Every shot moves (parallax, push, drift). Never a black gap.
- CAPTIONS:
  - RUNNING captions are always on: 2–4 words, word-synced, fixed position in the bottom bar, heavy white sans, one keyword coloured by emotion. Red = danger, death or betrayal. Gold = power or money. Cyan = secrets or cold. Acid green = poison.
  - BIG statement captions are rare: about 1 every 30–60s, 12–20 per 12 min, 1–2s each with an SFX hit. Styles:
    - video-fill knockout text (footage inside the letters, bright outline, glow, light sweep, readable on phones)
    - or neon on key dramatic words
  - Running captions hide while a big caption shows. On face shots, big words go beside the face, never over it.
- GRADE: rich, high-contrast teal and amber, deep blacks, saturated highlights. The face stays natural and true-coloured.
- MAPS: dark satellite-relief base, glowing neon country borders (cyan ally, red enemy) with a pulse, a 3D camera tilt and fly-throughs, light-trail routes with character tokens and whooshes, glowing army fronts, missiles, jets, ships.
- ARCHIVE: real public-domain photos, newspapers and documents (Wikimedia Commons, Library of Congress, national archives) as paper cards with an animated highlighter sweep and marker SFX, a red circle being drawn, zoom to the key line, 3D tilt. Real photo match-cuts to the AI recreation.
- COUNTERS: numbers roll up with a mechanical tick SFX, land with a bass impact, a flash and a small shake.
- FACE: original framing, smooth push-ins on emotional lines, a +15% snap punch-in on reveals, a dark, premium, story-matched set, sharpening only.
- SOUND: a trailer-style score that changes per chapter, risers into reveals, sub-drops and braams on titles, whooshes on transitions, scene foley, music ducked under the voice. Master about −12 LUFS with real dynamics (not −8).
- STRUCTURE: cold open, title stinger, open loops before chapters, animated chapter cards with SFX.

## Folder workflow (Mac: ~/Documents/L&B)
1. AI tools (Artlist, Flow, Adobe) download into `L&B/Downloads` (Chrome's download location).
2. Claude moves the files into `L&B/Claude Work/<NN Title>/` (e.g. `42 Mata Hari`), sorted into scenes/, images/, audio/.
3. Claude edits inside that video folder.
4. The final render goes to `L&B/Finalized Videos/`.
Never use the Mac's main ~/Downloads.

## AI generation budget
- Bulk (about 90% of the shots): Artlist UNLIMITED models only, through the browser (never the Artlist MCP). Kling 2.5 Turbo Pro 1080p for video, Nano Banana 2 2K for images. Check the Unlimited toggle on every generation.
- Hero shots only: Google Flow (Veo), 1000 credits/month. Spend about 250 per video, saved for the cold open, the biggest reveals and the climax. Check the credit cost in Flow before each generation. Use Fast mode for most and Quality only for 1–2 key shots.
- Real archive photos and documents come from public-domain sources, not AI.

## Defaults confirmed (Dec 2026)
- Face on camera 15–20%: hook, chapter turns, key opinions. The rest is cinematic scenes.
- Sensitive subjects (dancers etc.): elegant and fully covered, ad-safe.
- Review checkpoint: deliver the finished first 60–90s hook for approval, then build the rest.
- Always transcribe the actual recording for word-level sync, even when the script matches the repo.

## Production recipe v3, as used on the approved Mata Hari hook (Dec 2026)
Pipeline:
1. Extract audio from the MOV, then Adobe Enhance (user drags the file in, 50%). Transcribe with faster-whisper word timestamps.
2. Find retakes by energy plus a re-transcribe of suspicious gaps. Keep the best take. Never clip word ends: check the energy until it is below -45 dB.
3. Assets:
   - Character reference: Nano Banana 2 / Seedream 5.5 in Artlist, saved as a Reference (@name).
   - Scenes with characters: Nano Banana 2 + @ref, then animated with Kling 2.5 Turbo Pro 1080p unlimited (4 parallel, reselect the model every time).
   - Non-character stills: Flow Nano Banana 2.1 (0 credits, parallel), downloaded via JS fetch.
   - Hero shots: Flow Veo 3.1 Fast (20 cr), downloaded as 1080p.
   - Real archive: Wikimedia Commons public domain (rate-limited: sleep between calls).
4. Face: green-screen key, subject shifted to centre, dark set background with drift. Big words are drawn BETWEEN the background and the body layer, left and right of the body, with edge letters tucked behind him. Each word pops on its spoken time.
5. Overlays:
   - typewriter date card with a click per character
   - location tag
   - archive photo card with tilt, shadow and label
   - number pop-ups (12, 41) and a counter (50,000) with an SFX trimmed to the count duration
   - neon/glow big words
   - video-fill title
   - gunshot flash and shake on the exact word
6. Running captions: 2-4 words, bottom bar, keyword colours. The WHOLE chunk is hidden if it overlaps any big caption, counter or title window (no duplication).
7. SFX: every SFX trimmed with a fade so nothing bleeds past its scene. Whooshes 0.75 s, booms ≤1.2 s, braams ≤1.6 s except the title.
8. Images: never repeat the same image or clip close together. Reuse only if unavoidable, and far apart with a different crop.
9. Use maps (neon borders, routes, tokens) and cards (documents, highlighter, photos) for storytelling in every chapter.

Workflow rules:
- Render PER CHAPTER into separate parts (parts/chNN.mp4) plus one audio mix. A fix re-renders only the affected chapter (a few minutes), then a quick concat. Never re-render the whole video for a small fix.
- Ask for all permissions ONCE at the start, then work unattended.

## Body rules learned from the Mata Hari v1 failure (Dec 2026), MANDATORY
- The body must match the hook quality. No body built mostly from stills.
- Mostly VIDEO CLIPS (Kling 2.5 Turbo Pro unlimited; image-to-video for character shots, text-to-video for the rest). Stills only for real archive photos. Max shot length about 2.5 s.
- NEVER fake new shots by re-cropping the same image.
- Big captions on EVERY name, place, date, number and quote, plus the key impact words, each with its own SFX.
- Big caption timing: ease in about 0.3 s, HOLD at least 1.2 s after the last word is spoken, ease out about 0.4 s. Never snap closed. Minimum on-screen time 1.8 s.
- Maps or explainer cards about every 30–40 s. Eased camera moves, accurate routes, pre-rendered frames (no stutter).
- QA BEFORE delivery:
  - re-transcribe the final cut and compare it to the script to catch leftover mistakes and broken joins
  - check every cut seam audio for clipped words
  - frame-step through chapter seams
  - check for frozen or duplicate frames (ffmpeg freezedetect / mpdecimate)
- Deliver chapter by chapter for approval.

### Big-caption placement rule (learned Mata Hari ch1-2 v3 → v4)
- Never cut text with a per-frame person mask: the AI cut-out jitters every frame, so moving hands and hair make letters flicker and get clipped.
- Place each big caption fully in the clear space beside the subject (find the subject once per caption; leave 80 px of gap; scale down to fit, minimum 45%). Text never covers the face or subject and is never covered by it.
- Keep a 60 px safe margin from the frame edges, so no letter is cut off.

### v5 standards (Mata Hari ch1-2, user-directed)
- MAPS: real terrain base from the Natural Earth NE1_HR_LC_SR_W raster (github nvkelso/natural-earth-raster), graded cinematic: deep teal ocean, rich brown and green land, shaded mountains, vignette, 3D tilt and haze. Neon glowing borders and fill on the key countries, a glowing light-trail route, pins. Never flat colour maps.
- MAP SOUND: a long cinematic whoosh for the whole length of the route, a ping on each pin, and a data whoosh as the map enters.
- BIG CAPTIONS: as many as possible (37 in 101 s). The animation is chosen by content, and each has its own sound:
  - names → shutter flash + camera shutter
  - dates and numbers → slam zoom + shake + whoosh-to-impact
  - red emotional words → punch + red flash + cinematic hit
  - places / cyan words → RGB glitch + glitch sound
  - long phrases → typewriter + typing sound
  - everything else → whip slide + swish
  - every exit gets a soft slide.
- SFX are normalized and placed peak-to-frame, loud: −2 to −5 dB under the voice, never −17.

### Premium polish standards (user-approved 2026-12-02; apply to EVERY video)
1. CAPTION TIERS. Every name, place and date is still captioned.
   - HERO (6–8 per chapter: deaths, twists, key dates): big, full animation, impact + sub-drop, frame darkened.
   - STANDARD (names, places, dates): about 70% size, quicker, lighter SFX (click, shutter, swish), soft local shadow only, no frame darkening.
   - MINOR (small impact words): a coloured keyword in the running caption, not a big caption.
   - Target: big-caption screen time 35–45%, never above 50%.
2. Darken the frame ONLY for HERO captions.
3. At least 1.5 s of clean picture between big captions; emotional shots get room to breathe.
4. Sound by tier: hero = impact + sub-drop, loud; standard = click, shutter or swish at a moderate level.
5. SILENCE BEATS: before the biggest reveals (deaths, betrayals) dip the music to silence for about 1 s, then hit.
6. VARIED PACING: tension beats get cuts every 1.5–2.5 s; emotional faces hold 4–5 s. Never a uniform rhythm.
7. CAMERA: every clip gets a slow push-in or parallax drift; faces get a slow push.
8. FILM TEXTURE: subtle grain, halation on highlights, anamorphic streak flares on practical lights (candles, lamps, sun).
9. AMBIENT SOUND under the voice for every scene (rain, sea and ship horn, jungle insects, clocks, crowds, trains), at a low level.
10. MUSIC ARC: the score follows the story emotion (tender → dread → grief → rise), changing per section with crossfades, never one flat track.
11. MAPS: the first map flies in from space (globe → region), with cloud wisps; night city lights for night scenes.
12. MONEY SHOT: 1 per chapter. Use Artlist unlimited models first (browser). Paid Artlist tokens are allowed only if needed, capped at 3–4K tokens per video. Do NOT use Google Flow credits for this.
- MUSIC TONE (user rule): never happy, bright or uplifting tracks. Always a dark cinematic score: dark orchestral, mysterious, suspense pulses, mournful post-classical, dark epic hybrid for the builds. Check the mood tags before picking (dark, mysterious, suspense, mournful, epic); reject any tagged hopeful, happy or inspirational.

### Overnight pipeline lessons (Mata Hari full build)
- Artlist unlimited (Gemini Omni): max 6 parallel; a "reasonable use" pause after about 45–50 clips that lasts a few hours. Prompts that mention her age, police arrests, firing squads or bodies get rejected. If a reference-based prompt fails, retry with "an elegant dark-haired woman…" and no reference.
- Get finished clips via the Artlist list_generations fileUrl and curl (free, no Mac round-trip). Map clips to prompts by submission order.
- Render with sup.py (auto-renders every chunk whose clips exist). QA = whisper transcript of each chapter plus freezedetect.
- Validate archive photos with cv2.imread before use (several Wikimedia downloads were HTML pages).
- End screen: hollow gold 640×360 video slots left and right, a 442 px subscribe circle in the centre (YouTube 615×345 / 294 at 1280 scale), "THE BETRAYAL CONTINUES", 10 s.
- Check free disk on the Mac before committing large exports (~3 GB needed for the 1440p final).

## QA FAILURES FROM MATA HARI v6 → PERMANENT RULES (user feedback 2026-12-03)
### Root causes (never repeat)
- Transcript-only QA hides stumbles. Every edit point must be checked by ear and by waveform: 1.5 s either side of each cut, never cut within 150 ms of a word, keep a natural breath between sentences. Whisper segment timing hides retakes inside a line (e.g. "March 13, [wrong take + silence] 1905"): look for gaps over 1 s between words inside a segment.
- A character reference left attached in Artlist puts her in every clip. Attach a reference ONLY when that character is in the shot, and check every clip against the narration line before use.
- Contact sheets only catch technical faults. Story QA needs a shot table: narration line → on-screen content → pass/fail (wrong character, AI artefacts such as a door opening through a person, duplicates, historical accuracy).
### Audio / pacing
- Fix every retake and clipped word (e.g. "wife", "suspected / Mata Hari", "most historians").
- Emotional pauses of 0.8–1.5 s after big beats (bankruptcy, a death, a verdict, an execution), each with its own cinematic moment and SFX. Do not rush; clarity over speed.
### Characters
- A reference for every recurring character (protagonist, spouse, children, officers, judges, and the next video's lead, e.g. Napoleon), reused across videos.
- Clip uniqueness: each clip used once except deliberate callbacks. No duplicated images.
### Chapters / music
- Chapter transition about 2.5 s: music tail-out, riser, dip to black, chapter card + impact, short pause, new score fades in. No abrupt music or chapter starts.
### Maps
- Slow and readable: 6–8 s per move, holds on key frames, routes drawn at a readable pace. Use period-correct borders (e.g. 1914) for historical eras.
### Captions
- Big captions are timed from word timestamps: in 0.1 s before the word, hold at least 1.5 s after it. No big caption when a map pin or card already shows the same text (no duplicates).
- Running captions are ALWAYS on while the narrator speaks. They hide only while a big caption is on screen. When it ends, they resume at the start of the next phrase, never mid-sentence.
- Phrase chunking by natural pauses and punctuation. Keep-together list: names, places, dates, numbers with units, titles (e.g. "World War One", "Mata Hari", "Dutch East Indies", "20,000 francs", "Captain Georges Ladoux"). Never split these across lines, in running or big captions.
- Automatic QA: zero moments over 0.3 s of narration with no caption; zero running captions starting mid-phrase.
### Visual storytelling
- Biography cards for key people (photo, name, role, dates). Parallax 3D on archive photos. Explainer graphics: timeline, "web of betrayal" relationship map, money trail, document/telegram cards.
### Quality
- Preferred pipeline: high-res key frame (Nano Banana + references) → animate with Kling 2.5 Turbo Pro 1080p (unlimited). Export 1440p. 4K only via a dedicated upscaler (e.g. Topaz).
- End screen: match YouTube Studio's actual element positions (measure a real Studio template), not blog numbers.
### Process (mandatory)
- Plan → user approval → produce → full audit (edit points, shot table, captions, loudness, freezes, watch-through) → fix → final QA report → deliver. Show one sample chapter for approval before mass production.

## RETENTION TOOLKIT (apply ALL editing-level devices in every video)
Editing-level (always):
- Pre-chapter cliffhanger: hook line + stinger into each chapter card. Hook payoff/callback at the climax (return to the hook image).
- Stakes freeze-frames at emotional peaks (red outline + label/counter).
- Character freeze-frame intros for every key person: freeze + desaturate + NAME · ROLE · one-line hook stamp.
- Evidence board through-line: corkboard with photos + red string, revisited as new people join; full web at the end.
- Split-screen comparisons: real photo vs recreation, "what she said / what was true", two sides at once (e.g. working for France AND Germany).
- MYTH ✕ / FACT ✓ stamps with SFX on legends and misconceptions.
- Animated counters for money, deaths, dates (roll-up + tick + impact).
- Pattern interrupt every 20–30 s: change of visual type (map → document → face → freeze → clip).
- Real documents: public-domain newspapers/documents (Gallica, Chronicling America…) as aged pages with push-in, highlighter sweep, red circle, translation, source tag. Reconstructions only as clearly labelled stylised cards, never fake "real" scans.
- Public-domain historical film (archive.org, Commons, LoC, NARA): rights logged per clip in a credits file, graded and framed as archive.
- Signature Legends & Betrayals sound logo on every chapter card + outro.
- Heartbeat/ticking bed under rising tension, cut to silence at the reveal.
- Quote voice treatment (old-radio/gramophone filter) on quoted lines.
- Mid-video viewer question on screen at ~60%.
- Chapter progress indicator ("CHAPTER 6 OF 10" + thin timeline) on chapter cards; YouTube chapters in the description.
- Visual next-video tease before the end screen.
Script-level (Claude writes these into all NEW scripts): open loops (3–4 per video, before drop-off points) and retention lines every 30–45 s ("But here's what no one knew…").

## LOOK & FEEL (non-negotiable)
Clean, elegant, cinematic: Netflix / Hollywood documentary style, very emotional. Refined typography (no clutter), restrained colour, elegant motion, generous negative space. Small and big captions both elegant and consistent. Cards, maps, documents and freeze-frames share one premium design system. Emotion first: pauses, music arc, silence beats, close-ups.

### Text placement & legibility (user feedback 2026-12-03)
- Text NEVER covers a face. Detect faces/people per shot (person mask) and place titles in the clearest region. For split screens, labels go in the lower third over a soft gradient.
- Legibility: when the background is light or busy, add a soft local scrim (blurred dark radial gradient) behind the text block; white/ivory titles with a strong soft shadow; gold reserved for small labels on dark areas. Date labels get an animated thin red underline (~4 px, deep red 206,34,40) that wipes in left→right over 0.45 s, exactly the width of the text, with a soft swish. Small labels/dates over bright areas: heavier weight (800), warm light-gold (255,214,140), wider tracking, double shadow, inside the scrim.
### Parallax = layer3d.py (PROFESSIONAL, replaces parallax3.py)
- For every still with people: generate the still in Flow (Nano Banana) → in Flow's editor ask "Remove the [person] … keep everything else exactly identical" → download both at 2K (free upscale).
- Subject matte = person mask ∪ difference matte (original vs clean plate), so held objects (a hat, a letter, a glass) stay with the subject.
- The matte must be SOLID: binarize, close gaps, flood-fill every interior hole, keep large components, feather only the outer edge (~1.6 px). Dark objects over dark backgrounds otherwise turn see-through.
- QA per layered shot: inspect a crop of first/middle/last frames around the subject and any held object; no see-through patches, no ghost edges.
- Far plane = clean plate, slightly soft (depth of field), slow drift + 3D yaw. Near plane = the subject as a RIGID card, so bodies never distort. Optional floating dust in front. Moves: 'orbit' (arc + push) or 'dolly' (straight push).
- Stills prompts must say "no text, no signage, no lettering" (Flow added shop-window lettering).
### (old) parallax3.py — depth warp, only for empty scenes with no people
- Depth map (MiDaS) split into NEAR/FAR with a soft edge (no cut-outs, no inpainting: those leave ghosts like a floating hat). The far plane moves as one unit (≈1%), the near plane counter-moves (≈2.6%), plus a slow dolly-in (1.10→1.18) and a slight 3D perspective orbit (yaw ≈3.5%). Never warp the background per pixel (swirl).
### End screen (measured from YouTube Studio, 1920×1080)
- Left video box: x 88–712, y 366–720 (624×354). Subscribe circle: centre (961, 550), Ø 296. Right video box: x 1196–1820, y 366–720.

## ARTLIST REFERENCE UPLOADS (fixed 2026-12-03)
- Browser file uploads to Artlist fail (S3 PUT blocked from the extension) → NEVER ask the user to upload.
- Route: commit ref image to public repo `assets/refs/<video#>/` → Artlist MCP `upload_image` with the raw.githubusercontent URL (free, not a generation) → in the video prompt bar: **+ → Image → My Library → My Uploads** → select → "Add 1 Image" → reference it as `@img1, same face`.
- Existing characters (@matahari, @macleod) stay the face source for anyone already on screen in reused clips; new sheets only for characters without one.
- Rejection triggers seen: "arrest/military police", sick child + character ref. Reword (kepis, sealed paper) or switch the row to a layered Flow still.

## CHARACTER CONSISTENCY AUDIT (added 2026-12-03, Mata Hari #42)
- Before reusing ANY old clip, frame-grab every clip showing a named character and compare against the locked reference. v6 reuse audit found 5 mismatches (Ladoux x2, Kalle x2, Mornet wrong age/role) → regenerated with refs.
- Characters already established by an Artlist @character (e.g. @matahari, @macleod) must ALWAYS be generated in Artlist with that character — never via a Flow sheet (different face).
- Verify the character chip is attached before clicking Generate (zoom on prompt bar). A "text-to-video" result in list_generations = reference was NOT attached → reject.
- Artlist image models have NO unlimited mode → stills go to Flow (free) using the same sheets as Artlist uploads (identical faces).
- Flow clean plates: + ingredients → pick still → "Edit this exact image: remove the person … keep everything else identical". Pair plates to originals automatically by min median abs diff (<7 = match).
- Flow bulk 2K download script (dl2k) skips index 0 → download newest tile manually.

## AUDIO HIERARCHY (user rule, 2026-12-04) — VOICE IS KING
- Voice always clearly on top. Music bed ≤ -20 dB under voice while speaking; rises only in pauses/cards.
- SFX while voice is speaking: snap to nearest voice pause (≥0.25 s) within ±0.6 s; if none, play ≥10 dB under voice.
- SFX that land in a voice pause: LOUD and full (cinematic) — impacts, glass shatter, volley at full weight; music ducks briefly under them.
- Never place impact SFX ON the spoken impact word ("Die"): it goes in the pause right after (or before) the word.
- Single loudness pass at the end (no double loudnorm). Auto QA: per-word voice-to-bed ratio ≥ 10 dB.
- Every on-screen action with a sound (glass, door, gunshots, typewriter, telegraph, applause, ship horn, rain) gets foley at the exact frame.
- Every card / highlight / stamp / counter reveal gets a matched soft SFX.

## STRUCTURE & FACE CAM (user rule, 2026-12-04)
- Max 4–5 acts per video (no 10 micro-chapters). One continuous score per act; crossfade 3–4 s on phrase; only deliberate hard stops.
- Face-cam segments are never cut, punched-in, frozen, or covered by cards; chapter pauses never fall inside face-cam.
- Big captions: 3 fixed size tiers, consistent across video; wrap long lines instead of shrinking.
- QA gate after every step (not only at the end).

## CLIP INGEST QA (added v8)
- Run cropdetect on every generated clip at ingest. Any side (pillarbox) bar > 8 px: crop it out at the original aspect ratio, then scale back up (keep the original in clips/orig/). Top/bottom bars under ~90 px at 720p are hidden by the 2.39 letterbox.
- Voice-ratio QA is measured on speech samples only (the pause SFX are meant to be loud). Gate: every window ≥ 10 dB, median ≥ 18 dB.
- Captions: no single-word fragments; a lonely word joins the neighbouring phrase.
- Maps: dark cinematic grade, comet route the camera follows, pulsing pins, gold label plates with leader lines, faint clouds, vignette.

## FACE CAM v8 (user request 4 Dec 2026)
- Two-camera documentary feel: angle changes between wide (z 1.0), medium (1.08–1.2) and close (1.42–1.5, framed higher on the face), ONLY at sentence pauses (gap ≥ 0.15 s, at least 2.2 s apart). Never cut mid-word.
- Inside each angle there's a slow 7% push-in or pull-out (alternating direction). No sudden punch-zooms.
- Over-picture captions on face cam get a soft dark gradient band plus a 3 px black stroke (a white shirt made white text unreadable).
- Transcription ghosts: drop a repeated word with confidence < 0.15 (e.g. "France. France.").

## FINAL QA SCAN (qa8.py)
- Sample every 3rd frame: corruption (Laplacian > 2500 + saturation > 90 + hue jitter > 25), black frames, frozen > 2 s. Check every flag visually; intended fades and dips are OK.
- The hook is remixed with the same voice-first limiters as the chapters (min ≥ 10 dB, median ≥ 18 dB), and the master is at -14 LUFS.

## AUDIO v9 FIX (user feedback 5 Dec 2026): supersedes the v8 bed/snap rules
- Music is ONE steady bed (-17 dB vs voice RMS). It doesn't rise in pauses and has no fast limiters on music. Its only moves are slow ones: a 1 s leveller where the score is loud, act cards (-7) and beats (-15) with 1–2 s ramps. Fast ducking makes it sound like a scratched CD.
- SFX are NEVER moved: each one is locked to the exact frame its text or visual appears (text and SFX in sync). SFX are 3 dB quieter than v8. SFX limiter smoothing ≥ 0.12 s.
- Add soft coverage: maps (whoosh + travel + ping) and picture cuts that fall in a pause (soft swish -17).
- Face cam: no angle change unless ≥ 1.2 s of speech follows it, so there's never a new angle on a silent face at the end.
- Revisions: fix only what changed (remix audio, re-render only the affected chunk, splice at a keyframe with a frame-exact check). Never rebuild the whole video.

## CAPTION SFX SYNC (5 Dec 2026, v10)
- An impact's PEAK sits on the frame the caption LANDS, not on its start time. Landing offsets: hit +0.18 s, slam +0.14, whip +0.22, shutter +0.05; glitch and type start at t0.
- EVERY caption gets a sound: hero → hit + subdrop; hit → hit + light subdrop; slam → swish + boom; shutter → shutter; whip → whoosh; glitch → glitch; type → typing. Date tags → type + pop; stamps → whoosh.
- Caption SFX under speech are still audible (quiet = -9 dB before the limiter, which keeps them ≥ 10 dB under the voice).
- QA gate: script check that every caption has an SFX peak within 60 ms of its landing frame.
- Audio-only revisions: send only the new soundtrack and remux on the Mac (no 1.7 GB re-transfer).
