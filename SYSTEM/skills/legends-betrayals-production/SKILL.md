---
name: "legends-betrayals-production"
description: "Use for every Legends & Betrayals video (script, edit, sound, render, delivery): the single master process and hard standards. Replaces legends-engine-start, legends-betrayals-netflix-edit and video-making for this channel."
---

# Legends & Betrayals — Production (master skill)

The one process for every Legends & Betrayals video, from the topic to the finished file. If any older note, skill, file or memory disagrees with this skill, this skill wins. SEO, titles, thumbnails and the upload are in **legends-betrayals-video-package**.

**The goal:** a stranger who clicks always understands what is happening, feels the drama, never finds a moment to leave, and subscribes because the channel looks and sounds like nothing else. Netflix documentary quality (cinematic, emotional, premium) with the clarity and pull of top history YouTubers (LEMMiNO, Johnny Harris, Kings and Generals, Fern, Barely Sociable).

**The four laws:**
1. **Clarity first.** The viewer always knows where we are, who this is and what is happening.
2. **One idea = one scene, and a new picture every 2–4 s** (5.1).
3. **Nothing on screen is silent.**
4. **Restraint is what makes it premium.** Every effect is caused by the words of its line. If a viewer would notice the editing instead of the story, the effect goes.

**When time or rules collide, protect in this order** (drop from the bottom, never the top, and name what was dropped in the report):
1. Facts and honesty.
2. The voice: accurate cuts, word for word.
3. Clarity: where, who, what.
4. Sound on every event.
5. A clean, sharp, richly coloured picture (5.7) and the fixed design system (section 6).
6. Signature elements: the evidence board and Connect-the-Dots finale, the Betrayal Index, character intros, source reveals, the scored music, the green-screen sets.
7. Special moves (orbit, freeze the world, archive-to-recreation, then-and-now, callback wall).

---

## THE RULES GATE: how every rule in this skill is guaranteed (creator's order, 10 Dec 2026: "must, at any cost")
Video 43 broke rules that were already written here (in-scene foley, caption sounds, a silent counter, battle sounds over a palace, one still per long sentence, long maps, a single-word restart, a cheap-looking face-cam) because they were remembered, not tested. From now on a rule only counts if a check proves it.

1. **Re-read, never recall.** At the start of every step (script, picture sheet, assets, voice, timeline, captions, sound, face-cam, render, QA) open this file and read that step's sections again. Never work from memory or from a summary of this skill.
2. **One event list drives picture and sound.** `events.json` in the video folder holds every on-screen event: each shot, caption word, counter, map move, pin, card, transition, face-cam angle change and every action inside a clip or still (a hat splashing into water, a door, a horse, a quill). The renderer and the mixer both read only this list, so nothing can appear without its sound and no sound can play without its event. Each sound is tied to its shot ID and may not play outside that shot (no gunfire over a palace).
3. **Look at every shot before the sound pass.** Every clip and still is viewed (frames every 0.5 s) and its visible actions written into `events.json` with their frame times. A shot with movement and no listed action fails.
4. **The gate script.** `gate.py` runs on the final timeline, events, mix and render and tests every numbered rule below. It writes `gate-report.md` (rule, number measured, PASS/FAIL). **A video with any FAIL is not delivered.** No gate report = no delivery. Rules are never marked PASS by hand.
5. **The independent reviewer** (section 9) runs after the gate passes, with this skill, the frames and the report, and judges what code can't: is it boring, is it clear, does it look premium. Its findings are fixed and the gate is re-run.
6. **The creator sees the gate report** with every final, one page, so he can trust it without checking.
7. **The feedback ledger (no correction is ever repeated).** `L&B/Claude Work/feedback-ledger.md` lists every correction the creator has ever given, word for word, with its date, the section of this skill that now covers it, and the gate test that proves it (video 43: the "Jo… Joachim" restart → G1; no splash sound → G6; gunfire over Fontainebleau → G7; boring stills → G3/G4; long maps → G9; cheap face → G10; sad music → G18; quotes in the narrator's voice → G19; plain captions → G8). A new correction is added to the ledger, the skill and `gate.py` **before** any other work continues. The ledger only grows; every item is re-tested on every video.
8. **Gate code is built, not promised.** `gate.py` lives in the Legends Engine folder on the Mac with one function per gate ID. If a gate test is not built yet, that is a FAIL, never a skip: build the test first. BUILD-STATUS.md lists every gate ID as BUILT AND TESTED or NOT BUILT.
9. **Plan locks creativity, build is mechanical.** Every creative decision (devices, side stage, character voices, music plan, finishing layer, face-cam look) is fixed in the scene plan and on the picture sheet before building. The build only executes the plan; `gate.py` compares the render with the plan line by line, so nothing planned can silently drop out.
10. **Proof reel before the full render.** Render the hardest 60–90 s first (the opening 45 s, one face-cam line with its side stage, one map with a counter, one betrayal with its sting and character voice), run the full gate and the reviewer on it, and fix the system, not just the clip. This is internal: the creator never sees it.
11. **The reviewer reads the ledger.** The independent reviewer gets `feedback-ledger.md` and must answer, for every item, "would the creator raise this again?" with a timestamp if yes.
12. **Checklist per video.** `checklist.md` is copied into each video folder from the engine template: every step of section 2 with its exit test. An item is ticked only with evidence (a number, a file, a gate ID). `status.md` points to it; a session resumes from the first unticked item.
13. **When this skill contradicts itself, the newest dated creator's rule wins,** and the older text is fixed in the same session ("one rule, one place", 11).
14. **One day per video (creator's rule, 11 Dec 2026).** Video 43 took a week of rebuilds. From now on every video is right the first time and is produced in one day after recording. The thinking goes into the plan (design plan 3.0, script, picture sheet), never into rebuilds. Video 43 v4 (`Finalized Videos/napoleon-marshals-betrayal-43-pilot.mp4`) is the approved reference for look, pace and sound: it is never re-edited, only learned from. A new rule never reopens a finished video; it applies from the next one.
15. **The 11 Dec 2026 corrections** (face-cam definition and glasses keyed out; SFX too low or too loud and missing between clips and acts; the voice changing; a more attractive script; more explainers; more face-cam; a creative plan per video; vintage cards of real portraits) are in the ledger with their gates: G10, G16, G20–G24. The 11 Dec 2026 test-reel corrections (SFX hiding the voice in places; lips not in sync with the narration) added G25 and G26.

**Gate tests (each must PASS)**
| ID | Test |
|---|---|
| G1 | Voice transcript vs script, word by word: 0 extra, repeated, missing or broken words (catches single-word restarts like "Jo… Joachim") |
| G2 | Every cut and splice in silence; no word clipped |
| G3 | No shot longer than 4.5 s unless it is marked HOLD (an emotional beat, a map following its narration, an explainer still being read); never two HOLDs over 6 s back to back |
| G4 | Scene mix within 5.1a; never two plain stills in a row; every still has movement inside it |
| G5 | Every number, list, relationship, date that matters and quote in the script has its visual device from 5.1a |
| G6 | Every event in `events.json` has a sound within 0.16 s (captions, counters, map moves, cards, transitions, in-scene actions): 0 silent |
| G7 | Every sound plays only inside its own shot; battle, crowd and weather sounds only over shots of that place |
| G8 | Big captions: frequency, spacing and tiers of 6.4a |
| G9 | Maps: each map beat covers only the words about the map (6.7) |
| G10 | Face-cam fidelity (5.8b) on every face-cam frame: face-region sharpness at least 95% of the 4K source scaled to the same size; the protected zone (face, glasses frame and lenses, eyes, ears, hair, hands) 100% opaque, 0 holes; 0 green pixels on edges and inside the lenses; edge flicker under the limit; skin hue and exposure in range; the last lines of the recording checked exactly like the first |
| G11 | No dead window over 6 s for the eye or the ear |
| G12 | Loudness −14 LUFS, true peak −1 dB; voice at least 10 dB over the bed |
| G13 | Freeze, black and duplicate-frame scan: 0 |
| G14 | Every other numbered check in section 9 |
| G15 | Retention engine (3.2c): the first-30-s beats all present; an open loop or curiosity hook at least every 60 s; every planted loop paid off |
| G16 | Face-cam (3.7, 5.8a): the script's FACE lines hold 15–18% of its words, 12–16 lines with no gap over 75 s (checked before recording); the render has 15–18% of runtime on camera; a side-stage device on at least 70% of face-cam lines, each on its spoken word with its sound; nothing covers his face |
| G17 | The finishing layer (5.9): roadmap, betrayal sting, 4–6 match cuts, detail inserts, panned sound, colour script, coming-up flashes, myth-vs-fact, midpoint recap and the hidden clue are all present |
| G19 | Character voices (3.9): every real quote in the script is spoken by that character's AI voice, never by the narrator; the narrator stops at the attribution ("Ney told the king:"); each character keeps one voice; every voice line has its room sound, music dip and quote caption |
| G18 | Music (7.5a), measured in code: energy ≥ 7 in the first 60 s and the last 45 s; no section under 4 outside the emotional islands; at most 2 islands, each ≤ 30 s; a rhythmic pulse under ≥ 70% of the music time; no looped or repeated track except leitmotif callbacks; every cue's peak on its planned hit point |
| G20 | Voice consistency (3.6a, 4.6): 0 cloned or synthetic narration lines; every sentence within ±1 dB of the median loudness and inside the measured tone window (spectral tilt, centroid, noise floor); speaker-embedding similarity of every sentence to the median above the threshold set on video 43; face-cam audio matched to the voiceover |
| G21 | SFX levels (7.3a): every sound measured in code against its category window, 0 outside; every scene change and every act change has its transition sound; every element of every device has its own sound; repeated textures (coins, chains, bells, crowds) never louder than their window |
| G22 | Explainers (5.6a): a device or explainer every 15–20 s, no gap over 25 s; every new name, title, place, institution, number, cause and relationship has one; the design plan (3.0) executed line by line |
| G23 | Script (3.0, 3.3a, 3.5): the design plan exists with its density map; every line scores at least 3 of 5 on the attraction scorecard and the cold open, act openings, act endings and finale at least 4.5; the bored-viewer pass ends with 0 open drop points; the script is LOCKED before recording |
| G24 | Real portraits (6.9a): every main character with a real portrait or photo gets its vintage card with a SOURCE line; 0 wrong-person portraits |
| G25 | Voice clarity (7.3b): on words only (100 ms windows where the voice is within 12 dB of its speaking level; gaps and breaths don't count), the voice is at least 10 dB above music + SFX in at least 95% of word windows, and no word window is under 6 dB |
| G26 | Lip sync (5.8b step 11): for every face-cam frame, the moment of the recording SEEN equals the moment HEARD, worst error at most 1 frame (33 ms), computed exactly from the face file's start time (its key pre-roll included) and the audio alignment |
| G27 | Native master: the video stream is 2560×1440 (5.7), checked with ffprobe on the final file |

---

## THE L&B STANDARD (agreed with the creator 15 Dec 2026, from video 35). Where anything below disagrees, this wins.
1. Mix: story pictures (stills + at least 12 AI video clips from Artlist Unlimited, image-to-video), 25% explainers, 10% face-cam. No picture is used more than twice (once as a clip, once as a still); extra cuts get new stills.
2. Cast sheet first; every character stays the same face in every still (Flow characters referenced by name).
3. A new still on every beat, every 3–4 s. No picture used twice; no same shot at a different angle.
4. Look: painted cinematic realism for story stills; thumbnails stay photoreal.
5. Real 3D depth parallax on every still (depth map), with a different camera move on each beat.
6. A different transition on each beat, each with its own sound.
7. Per-beat effects caused by the line, from the Emotion Effects library (see "Fixed for video 45"): fire, embers, smoke, rain, mist, dust, candle, muzzle flash, a stylised red splash (no gore), and the dramatic set listed there.
8. Comic speech boxes from the speaker's mouth with typing text; jagged box plus shake for a shout.
9. Arrows, circles and name tags on stills where they help.
10. An explainer every 30–40 s: cinematic maps with a character token moving on a glowing route, armies as coloured blocks, borders filling; a connect-the-dots evidence board that returns 3–4 times; creative comparisons (pages vs a man's height, with a dimension line); timelines, family trees, documents with highlights, before/after splits.
11. One 3-colour palette per video, ultra HD.
12. Face-cam always has a side element (portrait of who he talks about + the key phrase typed).
13. SFX on everything, synced; a counter's sound stops exactly when the count stops.
14. Music always on from 0:00, 15–18 dB under the voice, a change per act, short holes before reveals.
15. No burned-in running subtitles: the full text goes to YouTube as captions.srt (CC). On screen: big text moments in the Curiosity Unleashed templates (see "Fixed for video 45"). This replaces 6.3 (caption bar) and the running-caption parts of 6.4/6.4a.
16. Tools: Flow + Nano Banana for stills; Artlist Seedream/GPT Image 2K for hero stills and thumbnails within the credit budget; AI clips from Flow, Artlist (Unlimited) or Grok.
17. Process: script → shot list → all visuals made before the edit → edit → self-QA before sending (contact sheet, music audible from 0 s, cards match their lines, no repeats) → fixes re-render only the changed part.
18. When another of our videos is mentioned, show a channel card with that video's real thumbnail, an arrow and WATCH THIS, exactly on the words.

### Fixed after video 44 (creator feedback 19 Dec 2026). Each is a qa.py test; any FAIL = no delivery.
- **X01 SFX never fight the voice.** Effects bus at 0.24 and ducked 12 dB while he speaks; in under 2% of speech windows may an effect come within 10 dB of the voice.
- **X02 Sustained sounds match their animation.** Counter, typing, data and route sounds start on the first moving frame and stop (40 ms fade) on the last; every such event carries its duration.
- **X03 Stamps sit in empty space.** On notes the stamp goes under the last text line (the card grows to make room); on photos it goes beside the photo. Never on text or a face.
- **X04 One type system everywhere: the Curiosity Unleashed LOCKED style, exactly** (repo legendsbetrayals/Curiosity-Unleashed, `assets/style_guide/STYLE_GUIDE.md` + `engine/text_templates/`; L&B port in `le2/cutext.py`). Replaced on 20 Dec 2026: the gradient/extrude version and Space Grotesk captions are retired.
- **X05 End screen** = last 15 s at YouTube's places (2560×1440: video boxes 840×472 at 176,452 and 1544,452; subscribe circle 300 px centred 1280,688). Nothing else on screen there (no chips, no badges).
- **X06 Variety:** at least 12 AI clips; any picture at most twice. Artlist upload check: confirm the @start thumbnail appears before pressing Generate (an upload can take 15 s; without it Artlist makes a useless text-only clip). Seedance may refuse some pictures (protests); replace them with a new still.
- **X07 Natural voice edits:** 35 ms in / 70 ms out sine fades and a room-tone bed under the whole voice track; no sample jump at any edit point.
- **X08 Captions only over stills and clips,** never over boards, maps, counters, quotes, splits or face-cam elements.
- Gap filler: where nothing new happens for 4 s, a gold scan sweep with a soft tick (keeps P02).
- Render in chunks of about 56 s one at a time (two renders at once run out of memory); re-render only changed segments and splice.
- **X09 Performance sounds survive Enhance.** Adobe Podcast deletes claps, snaps and table hits. Every [CLAP] (and any such sound on camera) is cut from the raw face-cam audio and placed on the exact frame where it happens.

### Retention system v2 (built in video 44 Ana Montes; use in every video)
- **Case-file room world:** a dark investigation room as the home set; the face-cam is keyed into it with a pinned photo of the subject on the wall behind.
- **Character chips:** a round portrait chip (real photo, or a silhouette for living people without a free photo) with name and role, top-left, on each character's first mention; a cracked red ring when that person betrays.
- **Act strip + case badge:** a small act label when each act starts; a "CASE n/N SOLVED" badge that ticks as each question is answered.
- **Hook question on screen** in the first 3 s of the story, and a **question board** after the hook listing the 3–4 questions the video answers; each gets a tick when answered.
- **Neon campaign maps:** real borders, glowing routes, pins and labels, eased camera moves, a hillshade base (6.7 + X13).
- **Evidence board / suspect line-up** returning 3–4 times and filling as the story goes (3.11).
- **Explainer kit:** Big Number counter, numbers wall, Vs split, scale comparison, quote card, rewind (once per video), split screen, countdown to the payoff, typed documents with highlights.
- **Alive rule:** nothing on screen is ever frozen: every graphic breathes (slow drift or zoom) while it holds.
- **Gap filler:** a gold scan sweep with a soft tick wherever nothing new happens for 4 s.
- **Master:** render 1920x1080, master 2560x1440 (Lanczos + light unsharp), loudness −14 LUFS; the QA gate (`qa.py`) runs on the final file and any FAIL blocks delivery.

### Fixed for video 45 (creator, 20 Dec 2026). These win over any older section that differs; each has a test in qa.py.
- **X10 Text = Curiosity Unleashed templates only** (this replaces 6.2 fonts, 6.3 caption bar and 6.4/6.4a styling; frequencies of big text moments in the quick reference still apply):
  - Fonts: Inter Black (big numbers, Vs numbers, bold statements); Instrument Serif (sentences, quotes, labels); Instrument Serif Italic (yellow keyword in Big Number titles, soft sub-lines); Playfair Display Bold Italic yellow #FFD60A (keyword in Story Overlays and quotes, same size as the sentence, thin yellow underline); JetBrains Mono ExtraBold (kicker: date, place, topic; white, wide tracking, red #EB282D underline); JetBrains Mono Medium (small labels, units, counters).
  - Colours: white #F6F7FA, yellow #FFD60A, red #EB282D for underline only, cyan #5AD7FF rare (numbers), grey #828A96. Flat colours with a soft drop shadow; no gradient, no outline, no extrusion.
  - Six templates: Big Number, Story Overlay (thin letterbox, feathered dark panel only around the text), Vs (Split default; Scale Bars, Stacked, Ratio Hero max once, Glass Cards), Quote/Fact (A-E), Label/Callout (leader line, glass pills, HUD, dimension, diagram labels), Chapter Title (letterbox + chapter timeline). Grid background only on full-screen text moments.
  - Motion: words rise from a mask one by one; the keyword lands last and its underline draws itself; every reveal has its sound.
- **X11 Face-cam keyed from the 4K original.** HLG to Rec.709 once (hable tonemap), key at 3840x2160 (guided-filter edges, enclosed holes such as glasses kept opaque, edge despill), then ONE area/Lanczos scale to the render size. Never transcode to 1080 before keying. (`le2/facekey4k.py`.)
- **X12 More explainers:** an explainer, map, counter or text template at least every 20-25 s (in addition to the rhythm row in the quick reference); every place = a map, every number = a Big Number or Vs, every person = a character card.
- **X13 Maps clear and smooth:** real borders and correct places, labels never overlapping, arrows that follow the true route with arrowheads pointing the right way, eased camera moves only (no jumps), a locator inset when the area is small.
- **X14 Emotion Effects library (applied to stills and scenes, each with its own synced sound, each caused by the line):** stylised blood splash on the lens for a killing (a few red drops, 0.5 s, no wounds or bodies); bullet-crack glass; candle snuffed / vignette closes in for a death; shaking hanging lamp (light swings across the frame); paper burn transition; red ink bleed on a page; closing red ring over a scene (encirclement) with an accelerating heartbeat; spy-camera shutter + flash when a suspect is named; typewriter text for telegrams; radio static/glitch for orders; rain, river mist, jungle fog, embers and dust as live layers; slow push-in with music drop before reveals; heartbeat bass under captures and ambushes. Limits: each dramatic effect at most twice per video; violence effects stay stylised and brief (advertiser-friendly, no gore); flash safety and the white-flash limit still apply; no film grain (the 'no grain, ever' rule stands): period scenes use flicker, gate weave and light leaks instead.
- **Living people (and anyone who died after about 1990 with close family alive):** never an AI face or voice; real archival photos with a SOURCE line, or backs, silhouettes, hands, wide shots. Historical people may be recreated from real portraits and declared as altered content (section 0 applies).

## Quick reference: the fixed numbers
If any section below states a different number, this table wins and that section is corrected (see "One rule, one place" in 11).

| What | Fixed value |
|---|---|
| Length | 7–8.5 min, 900–1,100 words; sentences 8–14 words on average, never over 22 |
| Opening | Opening device 0:00–0:03 is the signature CLAP OPEN (below); cold open to 0:22; hook reaction on camera to 0:28; trailer montage 12–15 s with the title as its last beat (2 s at most) |
| Signature clap (creator's choice, 12 Dec 2026) | CLAP OPEN: the first line of every script is a face-cam line, one hook sentence of 8–12 words to the lens that matches the thumbnail and never spoils the twist, ending in [CLAP]; on the clap, a hard cut to the cold open, the real clap layered with a door slam or whip-crack hit, then 0.2 s of silence. CLAP CLOSE: just before the Betrayal Index, the face-cam line "So, the verdict." [CLAP], a cut to black for 0.4 s, then the index stamps in. Both in every video, always the same; no other gimmicks added on top |
| Story | 4 acts; the midpoint twist near 50%; one subscribe line after the twist, never in the first 2 min |
| Ending | Connect-the-Dots finale 20–30 s; Betrayal Index 8–10 s; comment question; tease; end screen 10 s |
| People | At most 5 named people and 5 character intros (4.5 s each, 5 s for a group member) |
| Thread | 3–4 dots; the evidence board appears 3–4 times |
| Face-cam | 15–18% of the runtime, written into the script as 12–16 FACE lines of 4–8 s (checked before recording), at least 25 s apart, ultra-HD fidelity (5.8b); a side-stage device (5.8a) on most lines; at most 4 big special moves; no props |
| Shots | One idea = one scene; a new picture every 2–4 s, 4.5 s at most unless HOLD; long sentences split at phrase breaks into 2–3 scenes; every visual used once (one callback allowed) |
| Scene mix | 28–32% moving clips, ~30% built visual devices and explainers (5.1a, 5.6a), 10–12% living stills, 15–18% face-cam with side stage, real archival where it exists; never two plain stills in a row |
| Rhythm | A visual device or explainer (5.1a, 5.6a) every 15–20 s, never a gap over 25 s; a pattern interrupt every 20–30 s; never 6 s without something new for eye and ear |
| Big captions | About one every 7 s, at least 3 s apart; 8–10 tier-A impacts, at least 25 s apart |
| Sources and archive | 2–4 source reveals; at most one archival moment every 20 s, 2–5 s each |
| Character voices | Every real quote is a live scene in the character's own AI voice; the narrator never reads a quote (3.9) |
| Voice edit | 0.35 s between sentences; 0.12 s at commas; 0.7–1.0 s at a `[BEAT]`; 0.08 s kept before a first word and 0.15 s after a last word |
| Music | On for 70–80% of the runtime; a change every 45–90 s; driving and cinematic, never sad at the start or the end; at most 2 short emotional islands; 1–2 s without music before a big reveal (7.5a) |
| Loudness | −14 LUFS integrated, true peak −1 dB; music about 20 dB under the voice, steady |
| Breathing pauses | Title, every chapter opening and 4–6 story moments: riser, hit on the picture change, 1.5–2.5 s of loud music, smooth fall before the first word (P01–P04) |
| Effects | At most 6 white flashes; letterbox on 2–3 moments; never more than 2 flashes in one second |
| Picture | Render the master natively at 2560×1440, the face-cam scaled once from its 4K source straight to that size (5.8b); upload at least 2560×1440; stills at least 2560×1440 on screen; no grain, ever |
| Colour and type | One 3-colour palette per video; text colours fixed (6.1); six fonts only (6.2) |
| Money | Artlist: target 2,500 credits per video, hard cap 3,000; voices, then thumbnails, then about eight 4K stills; no paid video |
| Week | 5 videos produced; 4 published (Tue, Thu, Sat, Sun, 11 pm–12 am Pakistan time); 1 banked |
| Package | 3 thumbnails (A/B/C); 5–7 chapters; one Short of 30–50 s; tags of 450–500 characters |
| Topics | 4 of 5 about people who died before about 1990; 1 of 5 modern |

---

## Breathing pauses and level music (creator's rule, 23 Dec 2026, video 47 review). Every video from 47 on. Wins over any older line about music or pauses.
His words: "there should be some breathing space, some cinematic pauses for the high music"; the music "should not go loud abruptly"; "It should go loud, hit the riser and then go down, and then the narration starts"; "4, 5 or 6 places between the story as well"; "the clap thing you are doing, that's awesome. Do not disturb that."
- **Where:** the title, every chapter opening, and 4 to 6 moments inside the story that have earned it. Each story pause has its own feeling (victory, pride, shock, betrayal, grief, justice). Choose them in the scene plan and mark them in the script as `[BREATH: feeling]`.
- **Leave alone:** both claps, the first 45 seconds, the fast explainers and the final verdict.
- **Shape of one pause:** last word ends; music rises smoothly for 0.5 to 1.4 s under a riser; one big hit on the exact frame the picture changes; music loud for 1.5 to 2.5 s (title 4 to 5 s); a smooth fall of about 1.1 s; back at its low level before his first word. Story pause 3 to 4 s, chapter opening about 4.6 s, title about 5 s after its trailer; 25 to 35 s in all.
- **Picture:** the strongest shot of that moment, moving, no words on it: slow push-in, light sweep, embers, ash or dust that fit the mood, thin cinema bars, a small camera thump on the hit. Never a picture already used. The title sits on the strongest image, its second line on a second hit.
- **Track placement:** a new cue starts on the hit, placed so that one of its own strong beats lands there.
- **Between sentences the music stays level:** never up in the small gaps, never following single words. One steady bed about 20 dB under the voice.
- **The voice is always clearly on top** ("make it your rule to be proper audible"). Long video: 10 dB over music and effects in 95 % of word windows, never under 6 dB. Short: music 20 dB and effects 16 dB under every word, 12 dB of clearance in 95 % of words.
- **Engine:** `SYSTEM/engine/v47`: `HERO`, `CHX`, `TITLE`, `SWELL` in `plan47.py`; `Hero`, `Chapter`, `Title` in `scenes47.py`; `score()`, `hold()`, `pick()` in `make47.py`; gate tests P01 to P04 in `gate47.py`.

## Approved style: video 46 (Richard Sorge) v4, creator-approved 23 Dec 2026. This is the house standard for every video from 47 on.
His words: "not a single flaw", "visualistic and engaging and ultra retentive". Where this block and the video 45 block below differ, this block wins. Everything else in the video 45 block still stands.
- **Start from the code, not from memory:** copy `SYSTEM/engine/v46` and `SYSTEM/engine/le2` (repo legendsbetrayals/Channel; also `Claude Work/46 Richard Sorge/work/v46-code.tgz` on the Mac). Change only the script data, the scenes and the music plan.
- **Cuts:** word-level listening on the raw takes, only the last full take, cut on the exact first and last word. Every line is heard again in the FINAL file and compared with the script.
- **Face-cam:** keyed from the 4K HLG original with solid glasses. Text sits on his empty side and behind him. If a hand reaches the camera edge, place him on that side of the frame.
- **Opening:** about 28 shots in the first 51 s, clap line first, then map, number, document and character card, then a fast trailer of half-second clips and the title.
- **Rhythm:** median shot about 2.6 s; no picture over 5.6 s except a character-voice quote card; an explainer, map, document or quote card starts at least every 20 s; a moving clip at least every 45 s; something new for eye or ear at least every 5 s.
- **Explainers are built for the line** (race track, spy-ring web, scales, unopened envelopes, radar map, counters, Betrayal Index). Never a title alone on an empty screen; a counter finishes and holds before the cut.
- **Music:** a different energetic licensed track for each chapter and twist (13 in this video), each starting on its strongest stretch, none repeated. Voice at least 10 dB over music and effects in 95 % of word windows.
- **Pictures:** no picture used for two lines. Check season, uniforms, tank models and borders for the exact year. Real public-domain photos carry a REAL PHOTO tag and a SOURCE line. Tags stay off faces.
- **Before delivery, in this order:** view every rendered chunk, run `gate46.py` on the final file, get the independent review, fix everything, and run the gate again until all 21 rules pass.
- **For the next recordings:** 16 or more FACE lines, so no stretch passes 75 s without him on camera (video 46 had 14 lines and one 76 s gap).

## Approved style: video 45 (Che Guevara), creator-approved 21 Dec 2026. Use this for every video.
This is the house style. If any older section below disagrees on these points, this block wins.
- **Text:** Curiosity Unleashed locked style (Inter Black numbers, Instrument Serif sentence, Playfair Bold Italic yellow keyword, JetBrains Mono kicker with red underline, flat colour + soft shadow). No burned-in running captions; the full text goes to YouTube as .srt CC.
- **Face cam:** key the iPhone 4K original (green dominance, guided filter, hole fill, edge despill), then downscale. Slow alternating zoom only. Every text element and its shadow is composited BEHIND the presenter (re-apply his matte on top), never over his face.
- **Face-cam captions:** bigger, two lines (mono label + large yellow Playfair keyword), on the side with the most empty space beside his head (measure the matte), never near the head edge.
- **Cuts (X15):** cut only inside a real pause; keep 0.12 s before the first sound and 0.15 s after the last at a -50 dB threshold (never a percent-of-peak threshold); ~0.4 s between sentences. Before rendering, check automatically that every cut edge, and 50 ms outside it, is silent.
- **Claps:** keep each clap at its true place in the story (right after its line), restored from the raw face audio at full level, with a white flash, punch-in shake and bass hit on the frame.
- **Scenes:** a new scene on every beat (median shot under 3 s, nothing over ~6 s except explainers). No image reused for a second line.
- **Stills = real 2.5D parallax:** cut the characters/objects onto their own layer (rembg isnet), inpaint the background behind them, move the layers at different speeds with a soft contact shadow, and vary the move direction per shot.
- **Cards:** every character card has an image. Real photo for public figures with a free photo; living or recently dead people with no AI face, shown from behind, in silhouette, or by their hands. Never leave a card empty.
- **Emotion effects library** (each effect at most twice, with synced SFX, stylised, no gore, no grain): dark-red edge stain + gunshot for a killing, muzzle flashes + shake, candle snuff to black, radio static, camera-shutter freeze, push-in + music drop, paper burn, closing red ring + heartbeat.
- **Explainers:** maps with country labels, neighbours, correct arrows and eased moves; a suspect line-up board; Big Number / Vs Split / Quote / Chapter CU templates; Betrayal Index; an explainer at least every 20 to 25 s.
- **Render:** chunks of at most 45 to 60 s, one at a time; deliver 1440p (lanczos + unsharp) plus captions.srt; loudness -14 LUFS.

## 0. Standing rules (never break)

**Working with the creator**
- Reply in English, short and plain.
- Give a 3–5 line plan before a long job.
- Report honestly: what changed, the check numbers, what is still not right. Never claim a check you didn't run.
- Don't disturb him for uploads, logins or clicks: everything is logged in his Chrome. Ask only for a real decision, or for a click only he can make (a native Save dialog, a password).
- **Cloud only (creator's rule, 13 Dec 2026):** all heavy work (generation, rendering, encoding, audio cleaning, analysis) runs in Claude's cloud workspace, never on his MacBook (it heats up and slows down). The Mac is used only to stage his source files in and commit finished files back.
- **Graphics first (creator's rule, 13 Dec 2026):** fewer generated scenes, more explainers. Generated scenes are kept to about 12-16 HD, emotional hero moments per video; everything else is accurate, colourful, animated explainers (maps, family trees, battle diagrams, counters, timelines, source cards). Every explainer is fact-checked against the claim ledger before render.

**Money and accounts**
- Never spend paid credits without asking, except inside the standing Artlist budget below.
- **Artlist credit budget (creator's standing approval, 9 Dec 2026): target 2,500 credits per video, hard cap 3,000.**
  - Never exceed the cap and never ask for more. When the budget is used, everything else comes from the free Unlimited route. Unused credits do not carry over to the next video.
  - Get an exact quote before every paid generation (never estimate) and log it in the video folder's `credits.md` (what, model, credits, running total). The delivery report states the total spent.
  - A failed or rejected paid generation still counts. So paid stills use the approved character reference and a careful prompt, and get one paid retry at most.
  - **Spend in this order (creator's choice, 9 Dec 2026):** (1) character voice lines (3.9), about 50 credits; (2) the three thumbnails at 2K, about 500, unless a free route gives the same quality (package skill); (3) with the rest, about eight 4K stills of the faces that matter most: the character-sheet faces, the cold-open face, each act's emotional peak and the betrayal. **No paid video clips:** every video clip comes from the free model plus upscaling.
  - **Prices quoted on 9 Dec 2026** (they change, so re-quote every time): a voice line about 4 credits; an 8 s 1080p clip without audio 800 (Veo 3.1 Lite) to 1,000 (Veo 3.1 Fast), a 4 s one 500; a 4K still 280, a 2K still 160. Too expensive for this budget: any 4K video clip (3,000 and up) and Seedance 2.5 at 1080p (8,000 for 8 s).
  - At the start of each week, check the balance: 5 videos need up to 15,000 credits. If the plan's remaining credits cannot cover the week, say so on Friday with the scripts.
- **Artlist only through the creator's browser, never through the Artlist connector (creator's rule, 9 Dec 2026).** Every Artlist generation (video, images, thumbnails, voice lines) is made in the Artlist tab already open and logged in in his Chrome: free generations in Unlimited mode, paid ones inside the budget above. The connector may be used only to read prices or the balance, never to generate. Downloads land in `L&B/Downloads`.
- The cloned voice "Hassan voice" is never used for narration or face-cam lines (creator's rule, 11 Dec 2026: the voice changing is noticed). Every word of his is his own recording (3.6a).
- Never type passwords.

**Files**
- Never save into the Mac's main Downloads; Chrome downloads land in `L&B/Downloads`.
- Work folder: `L&B/Claude Work/<NN Name>/`. The final goes to `…/Finalized Videos/` with the file name from the video package. Keep only the latest final.
- Ask before deleting any of his files.
- Use nothing from the former editor.

**Originality (YouTube does not pay for "generic or repetitive" content)**
- Five videos a week must never look like one template filled in five times. **Fixed:** the design system (section 6), the signature segments and the quality rules. **Different in every video:** the opening device, the act lengths, the colour palette, the music palette, which explainers and special moves appear, and the last image (3.2a). No two videos in the same week open the same way.
- Every video carries what a content farm cannot: the creator's real voice and face, original research with named sources, real archival, and his own verdict in the payoff.
- A clip or image made for one video is never used in another. Each video folder keeps `assets-used.md`; only the channel's fixed design elements repeat.

**Real people**
- Historical figures: AI recreations built from their real portraits (5.3d).
- **Living people, and anyone who died recently enough to have close family alive (as a guide, after about 1990):** shown through real photos and stills in the archival frames (5.4a). AI scenes show them only from behind, in silhouette, by their hands or in wide shots, never with a photoreal AI face. Never an AI voice imitating them: their quotes are read by the narrator over a quote card or source reveal. Never an invented scene presented as fact.
- Altered or synthetic content is always declared at upload (package skill).

**Flash safety:** never more than 2 full-frame flashes within one second, and flashes peak just below pure white.

---

## 1. Format

| Item | Standard |
|---|---|
| **Length** | 7–8.5 min (900–1,100 words), the creator's choice (9 Dec 2026). Never over 9 min: a story that needs more becomes two videos in one cluster. |
| **Topics** | 4 of every 5 videos are about people who died before about 1990 (famous historical betrayals and the Cold War), so faces, voices and thumbnails can be fully recreated. 1 of 5 is a modern story, told with real photos and stills under the real-people rule (section 0). Every topic has a Western hook (a film, series or game US/UK viewers know). |
| **Audience** | US, UK and English-speaking. US spelling, plain words, no assumed knowledge. |
| **Face-cam** | About **15–18%** of the running time (70–85 s in 8 min), written into the script: 12–16 lines of 4–8 s each, at least 25 s apart (the ending block counts as one appearance), placed on the punchiest moments (3.7), with the side stage (5.8a) working beside him. |
| **Visual choice** | The scene mix of the Quick reference is the target (gate G4). If face-cam falls short of 15–18% because of the recording, the missing share goes to extra creative explainers, never to more clips (creator's choice, 13 Dec 2026). Within that mix, each sentence gets the visual that tells it best: video for motion, parallax for faces and emotion (5.3b), real archival wherever it exists (5.4, 5.4a), an explainer wherever the viewer needs help to understand (5.6). Limits that keep variety: never more than 3 parallax or 4 video lines in a row, and a pattern interrupt every 20–30 s (5.1). |

---

## 2. Workflow: every step and its required output

Do the steps in this order. Never start a step before the previous step's output exists.

**The creator's effort is limited to three things (approved by the creator):**
1. **Approve the script** (one Doc).
2. **Record**, with one habit: after a mistake, pause, say **"again"** clearly, and restart the sentence from its first word.
3. **Approve the picture sheet** (one page): the character reference faces plus a short list of what each scene shows. No audio or video to review.

### 2.1 The weekly factory: 5 videos a week, 4 published, 1 banked (approved by the creator, point 15)
| Day | Claude | Creator |
|---|---|---|
| **Mon → Thu (during renders)** | Next week's 5 topics taken from the backlog (2.2), researched, written and fact-checked (3.10), about one script a day | Nothing |
| **Friday** | Delivers **5 complete master scripts** (voice tab + face-cam tab + recording notes) **and their 5 picture sheets** (character faces + scene list) in one go. Each script opens with a 5-line brief (logline, central question, twist, working title and thumbnail idea, fact-check result). No props are needed for recording (3.8) | Approves scripts and picture sheets |
| **Fri night → Sat** | As soon as a picture sheet is approved, starts generating that video's clips and images, with lengths from the script estimate (see the limits below), so the assets are ready before its production day | Nothing |
| **Saturday** | Pulls each recording as soon as it lands; starts audio enhance and cleaning | Records all 5 voiceovers and all face-cam lines (one file per video, named `NN-voice` / `NN-face`) |
| **Sun → Thu** | **One finished video per day**, in order: assets, render, mix, QA, reviewer, thumbnails A/B/C, package, Short, upload and schedule | Nothing |
| **+7 days** | Learning-loop report per published video (9) | Reads 5 lines |

**Publishing calendar**
- **4 videos published per week**, **Tue, Thu, Sat, Sun at 11 pm–12 am Pakistan time** (1–2 pm US Eastern, 6–7 pm UK), approved 9 Dec 2026. Shorts go out on the same days; when a Short is not tied to a same-day video, prefer Friday evening (US). Re-check after 8 weeks of the channel's own data (YouTube Studio "When your viewers are on YouTube" + 30-day views by upload day) and move a slot only if the data clearly says so.
- Claude **schedules** each finished video (and its Short) directly in YouTube Studio for its slot (creator's standing approval, 9 Dec 2026), always filling the **earliest empty slot**, and keeps scheduling ahead on the calendar as far as finished videos allow.
- **The 5th video each week goes to the bank.** The bank is the emergency reserve: if Claude, the creator or the tools are unavailable, publishing never stops.
  - Banked videos are uploaded **Private** with their full package and thumbnails ready, plus the final file in `L&B/Claude Work/Bank/` (and the package as a text file beside it).
  - Only **evergreen** topics go to the bank (history, no news or anniversaries that expire). Time-sensitive topics are always published first.
  - **A bank video is self-contained,** because nobody knows when it will be published: no named next story and no day in its tease, no call-back to a video that was not public when it was made, and a Betrayal Index score with one comparison to an already-public video but no rank number. The rank is written into its pinned comment and description when it is published.
  - When a week's production falls short, a banked video fills the missing slot automatically (oldest first), and the bank count is reported.
- **The calendar file** `L&B/Claude Work/calendar.md`: every video, its status (script / recorded / produced / scheduled / banked / published), its slot and link. Updated after every step; it is the source of truth.

**Honest limits to manage (report early, never on publish day)**
- **Adobe Podcast free plan: 1 hour of audio a day.** 5 videos of raw voice + face-cam usually exceed 1 hour: enhance in order across Sat/Sun/Mon (each video's audio is ready before its production day). If the creator upgrades to Adobe Podcast Premium, do all on Saturday.
- **Artlist Unlimited: 5 generations at a time.** About 100 visuals per video is ~1.5–2 h; start the next video's generation while the current one renders.
- **Render:** one runner only (8.4), about 2.5–3 h per video with the finishing pass and the upscale (measure it on the pilot). One video per day fits; two do not.
- The Mac must stay on with the Claude desktop app and Chrome open during production days. A daily scheduled task starts each production day automatically.
- If a day slips, the slipped video moves to the next day and the bank covers the slot; tell the creator the same day.
- **Pre-generation is what makes one video a day possible:** assets are generated from the approved script before recording. Length estimate: words ÷ 2.4 = seconds; a sentence estimated at 6 s or more gets the 10 s clip. After the voice is cleaned, any clip shorter than its real sentence plus 1 s is regenerated (5.3a).

### 2.2 Topic backlog and clusters (never choose a topic on the day)
- `L&B/Claude Work/topics.md` holds at least 15 vetted topics ahead. Each has: the primary keyword with real vidIQ volume and competition (US and GB), the Western hook, the betrayal in one line, at least 4 real sources found, how much real archival exists, and evergreen or dated (with the date).
- **Clusters:** topics are planned in groups of 3–5 related stories (Cold War moles, Napoleon's circle, the Tudor court) released over 2–3 weeks and linked by a playlist, end screens and WATCH NEXT. Viewers binge, and search learns what the channel is an authority on.
- Each weekly 5: the 4-and-1 topic mix of section 1, one high-demand anchor keyword, and at least 2 videos from the same cluster.
- Dated topics publish 3–5 days before their date. The bank only gets evergreen topics.
- **Package concept first:** the primary keyword, working title, thumbnail concept, catchphrase and prop are decided before the script (package skill), and the cold open is written to pay them off.

### 2.3 Resume protocol (the work never depends on one chat's memory)
- Each video folder has `status.md`: one line per workflow step (done or not, the output file, the next action), updated after every step.
- Every session, including scheduled ones, starts by reading `calendar.md`, then the current video's `status.md`, and continues from the next undone step without asking the creator what was happening.
- All working state lives in files in the video folder (script IDs, claim ledger, line table, scene plan, cue sheet, asset ledger, QA report), never only in the conversation.
- **Every video folder has the same layout:** `script/` (master, tabs, brief, claims.md), `audio/` (raw, enhanced, clean voice, line table), `refs/` (creator frames, character sheet, palette), `stills/`, `clips/`, `archival/`, `cards/`, `music/`, `render/` (chunks, mix, masters), `package/` (thumbnails, description, tags, chapters, captions.srt, the Short), plus `status.md`, `scene-plan.md`, `cue-sheet.md`, `sources.md`, `assets-used.md`, `credits.md`, `qa-report.md` and `learning-log.md` at the top level.

### 2.4 Build status and the pilot (the engine must catch up with this skill)
- This skill is the target. `L&B/Claude Work/Legends Engine/BUILD-STATUS.md` lists every feature of sections 4–7 as BUILT AND TESTED or NOT BUILT.
- A feature goes into a real video only after it is built and passes on a short test reel. Features are built in the priority order at the top of this skill. Never fake a missing feature with a rough approximation in a published video: leave it out and name it in the report.
- **Pilot first:** one complete video is made under this skill and watched by the creator before the first 5-video week. The 5-a-week pace starts once a full video has gone from recording to scheduled upload within one day.
- **One-time channel assets (built once before the pilot, then changed only if the creator asks):** the six fonts (6.2); the home-set study as a 4K image with depth layers (5.8); the evidence desk, corkboard and Betrayal Index wall; the end board; the title animation; the subscribe element; the sonic logo (three candidates are made, the best is chosen by the rules of 7.5 and heard by the creator in the pilot); the starting Betrayal Index list. Each has its line in BUILD-STATUS.md.

After he says "start", deliver the finished video with **no questions in between**. Every listening and checking job is done by the system in section 4.5 and the reviewer in section 9, never by the creator.

| # | Step | Output that must exist |
|---|---|---|
| 1 | **Topic and package concept** | From the backlog (2.2): topic, the central question, the Western hook, target length, plus the primary keyword, working title, thumbnail concept, catchphrase and prop, decided before the script (package skill). |
| 2 | **Research** | A research sheet: 4+ sources with links, 10–15 hard details (numbers, dates, objects, last words), real quotes word for word, and an archival list (every real photo, portrait, document or newsreel, with its link). |
| 3 | **Script** | First the design plan (3.0), then the scene-locked script in the Doc "L&B - Scripts" (section 3), written with the attraction rules (3.3a) and LOCKED on approval (3.6a): three tabs, Master, Voiceover and Face-cam (3.6). Every line is numbered, with its narration, its one scene and its sound. It passes the script checks and the independent fact-check (3.10). The **picture sheet** (character reference faces, 5.3d, plus a one-line list of what each scene shows and the video's 3-colour palette) is made from the script and approved with it. |
| 4 | **Recording** | The creator records the voice and the face-cam lines; the files are in the video folder. |
| 5 | **Adobe Podcast, first, always** | BOTH the voiceover AND the face-cam audio enhanced in Adobe Podcast, lined up to the originals (section 4.1). |
| 6 | **Arrange and clean** | A line table (script line → take → start/end → status), and one clean voice track that matches the script word for word (section 4). |
| 7 | **Timed scene plan** | The script's shot list, now with real time ranges from the clean voice track: every line split into its scenes (5.1), each with its visual (clip, card, map, archival, 3D, device or face-cam with side stage), its actions and its sounds, plus the music plan (7.5, 7.5a) and every character voice line (3.9). This becomes `events.json`. Pre-generated clips are checked against the real sentence lengths. The picture sheet was already approved with the script (step 3). |
| 8 | **Assets** | Every clip generated (one per scene, enough that nothing is reused), archival gathered, cards and maps built. The reuse check passes. |
| 9 | **Test frames** | Stills of the hook, one of each card, a map, the caption bar, a big caption, face-cam and the end screen, all checked. |
| 10 | **Render and mix** | The full video and the sound-coverage report (0 silent events). |
| 11 | **QA and delivery** | Every check in section 9 passes. The final is in Finalized Videos, and a short report goes to the creator. |
| 12 | **Package, thumbnail and upload** | The full package from **legends-betrayals-video-package**, built by Claude with no input from the creator: SEO, three finished thumbnails A/B/C (character chosen from the script, the creator's face taken from his own face-cam frames, catchphrase, phone test), and the video uploaded and **scheduled for its calendar slot** (Private for the bank), every field filled in and read back (package skill, section 6). |

---

## 3. The script (scene-locked, built for retention)

The script IS the production plan. Every line carries its scenes (one idea = one scene, 5.1), so the edit follows it line by line.

### 3.0 Design the video while writing it (creator's rule, 11 Dec 2026)
The script is never written first and decorated later. Before line one, Claude becomes the director and writes `design-plan.md` for this specific story, then writes the script to it.
1. **What kind of story is it?** War campaign, court intrigue, spy network, family feud, trial, escape. Each has its own visual language: campaigns get maps, counters and marching icons; court intrigue gets a throne ladder, family tree and chessboard; spy stories get a dossier, a network web and a leak timeline; trials get documents, a verdict stamp and a jury split.
2. **The signature devices (3–5), invented for this story,** and one recurring device that returns 3–4 times and grows (the 18-marshal board and the evidence board in video 43).
3. **The explainer map:** every new name, title, place, institution, number, cause and relationship in the story, each with the explainer that will make it obvious (5.6a).
4. **The density map:** one row per 15–20 s of the planned script: what the eye gets (device, map, clip, vintage card, character voice, face-cam with side stage) and what the ear gets. No gap over 25 s without a device or explainer (G22).
5. **Face-cam placement:** 12–16 FACE lines chosen with the story beats (3.7), spread so no gap is over 75 s, each with its side-stage device.
6. **Real portraits:** which characters have a real portrait, painting or photo for a vintage card (6.9a), with links.
7. **The key object, the palette, the music plan and the character voices.**
- The creative pass (5.1a) then refines this plan line by line; it never starts from nothing.
- The design plan goes on the picture sheet, so the creator approves the creativity with the script in one look.

### 3.1 Line format (master script)
```
L012 | Then, in January 1814, Murat signed a secret deal with Austria to save his crown.
    | SCENE: DOC card — "TREATY WITH AUSTRIA · JANUARY 1814", line "to save his crown" highlighted
    | SFX: paper slide, typing, stamp
```
- **Scene types:**
  - `CLIP` (what happens, who, where, the shot size);
  - `ARCHIVAL` (file);
  - `MAP`;
  - `ID`;
  - `QUOTE`;
  - `DOC`;
  - `COUNTER`;
  - `VS`;
  - `WEB`;
  - `TIMELINE`;
  - `3D`;
  - `FACE` (in the face-cam tab).
- Add `[BREATH: feeling]` after the 4 to 6 lines that earn a breathing pause (3 to 4 s of loud music and the strongest picture, no words).
- Add `[BEAT]` where a 0.7–1 s breathing pause is needed (after a reveal, before an act).
- Face-cam lines keep their master ID and their place in the story: `L024 FACE | Two down. A Swedish prince and a King of Naples. And the war wasn't even over yet.`
- Every mark used in a script is listed in 3.12.

### 3.2 Story spine (every video)

| Part | Time | Content |
|---|---|---|
| **Opening device** | 0:00–0:03 | By default the flash-forward: the climax image, no voice (execution, explosion, signature, door), ending on an impact and a white flash. Rotated with the other devices in 3.2a. It is its own take of the moment, never the same clip that appears later. |
| **Cold open** | 0:03–0:22 | The most dramatic moment, in the present tense. 4–6 lines. The thumbnail's moment is on screen here. The last line is **one central question**. |
| **Hook reaction** | 0:22–0:28 | Face-cam: the creator, one line that raises the stakes (3.7), with the story's key object beside him in the scene (3.8). |
| **Trailer montage and title** | 0:28–0:45 | A 12–15 s mini movie trailer, no narration (3.9). The title is its last beat, never a separate sequence: it slams in on the final hit with the channel's fixed sound signature (one 1.5 s sonic logo, chosen once, the same in every video) and holds 2 s at most. |
| **Act 1 — The world and the bond** | about 1:30 | Who these people are, what they wanted, why they trusted each other. Plant the emotional seed. |
| **Act 2 — The cracks** | about 1:30 | Pressure builds, the first betrayals, the stakes rise. |
| **Midpoint twist** | ~50% | The biggest reveal; the story turns. |
| **Act 3 — The betrayal** | about 1:30 | The central betrayal in detail, moment by moment. |
| **Act 4 — The price** | about 1:00 | Who paid, how; the aftermath. |
| **Connect the dots** | 0:20–0:30 | The evidence board completes: every dot lights up in order, and the last dot is new and answers the central question (3.11). |
| **Payoff** | last 0:45 | The answer has just landed as the last dot of the finale (3.11). The Betrayal Index places the betrayer on the all-time board (6.11), and one two-sided comment question asks whether viewers agree. No goodbye and no ending words (3.2b). The next-story tease ("Next…") and Subscribe. |

**Times are guides, not a template.** Act lengths follow the story; never pad or trim an act to hit a number.

### 3.2a Vary the shape (so no two videos feel stamped from one mould)
The spine and the signature segments stay; the surface changes. No two videos in the same week share the same choice:
- **Opening device:** the climax moment; a real quote in the character's voice over a slow close-up of his eyes or hands; one object in close-up with one line (a letter, a vial, a telegram); a quiet scene with a date stamp that suddenly turns; a question asked over a real archival photo.
- **Montage:** the trailer montage suits stories with action to tease. A quiet, intimate story replaces it with one held shot and one line, then the title.
- **Last image:** the key quote returning as an echo; the real photo of the person; the "what became of them" timeline; the object from the cold open.

### 3.2b The first and last 30 seconds (hard checks)
**First 30 s**
- Frame 1 is a moving image with sound: no black, no logo, no fade-in, no greeting.
- The first word is spoken by 0:04. The first sentence has 12 words or fewer and names a person, a place or a stake.
- Nothing in the first 60 s needs prior knowledge.
- The central question is asked by 0:25 and not answered before the finale.
- Write 3 versions of the cold open and score each (specific, visual, high stakes, curiosity, short first line). Use the best; the runner-up opens the Short.

**Last 30 s**
- No ending signals, in words or music, before the end screen: never "in the end", "finally", "to sum up", "that's the story", "thanks for watching". Viewers leave the moment they hear an ending.
- The last narration runs over the end screen, and the creator's final line points by name to the video in the left box (6.8).

**The subscribe moment (one per video)**
- One line of about 3 s right after the midpoint twist has landed, when the viewer has just been rewarded, tied to the story ("If your history books left this out, subscribe: there is a lot more they left out."), with the subscribe element (6.12) and its soft low hit.
- Never in the first 2 minutes, never a second ask before the end screen, never begging.

### 3.2c The retention engine: grab them in the first 30 s, then keep pulling every minute (creator's rule, 10 Dec 2026)
**The first 30 seconds (every one of these, in this order of priority):**
1. **A shock image with sound in frame 1** (the flash-forward), never a slow build.
2. **A mystery shown, not told** by 0:08: one striking visual question on screen, such as the 18-marshal board slamming in, all gold, then all but one flipping red in two seconds, before the voice explains anything.
3. **The creator on camera by 0:22** with a side-stage device (5.8a): the stakes in one line.
4. **A promise of what is coming:** the trailer montage shows 3 moments the viewer will only understand later.
5. **Something new every 2–3 s** in this whole block.

**Then, all the way through:**
- **An open loop at least every 60 s**: a question raised now and answered later ("But one of them would do something worse.") with a small visual marker, such as a sealed envelope or a face in shadow, that returns when it is paid off.
- **A recurring scoreboard** (5.1a) returning once per act, so the viewer tracks the story at a glance.
- **A guess moment, 1–2 per video:** "Who do you think broke first?" with 3 faces on screen for 1.5 s; the answer lands later.
- **Rewind for a clue, once per video:** the picture rewinds a few seconds with a tape sound to show a detail the viewer missed.
- **Zoom into the evidence:** a magnifier on a document, painting or map to reveal a hidden detail.
- **A silence drop before every big reveal:** music cut for 1–2 s, then the hit.
- **A mini cliff-hanger before each act change and before each face-cam re-hook.**
- **Countdown to the payoff:** a small tracker such as "Betrayal 2 of 4" so the viewer knows more is coming.
- Every device obeys law 4: it comes from the words of its line, never added for its own sake.

### 3.3 Writing rules
- **Hook formula:** date and place → stakes → a shocking act → the question. Example: "April 4th, 1814. Paris has fallen… and for the first time in his life, his marshals do not move."
- **One sentence = one idea = one picture.** 8–14 words on average, never over 22. Vary the rhythm: long, long, short punch.
- **Orientation:** every scene change names the place and time ("Three months later, in Belgium…"). Every character arrives with a name and one role in the same sentence. Use names, not "he", when two men are in a scene.
- **Continuous storytelling:** link every line with "but" or "so" logic, never "and then". Each act ends on a turn that pulls into the next.
- **Retention devices** (use all of these):
  - the 3–4 dots of 3.11 are the video's open loops ("Remember that name."), all paid off; no other long loops are stacked on top of them;
  - a re-hook every 60–90 s;
  - dramatic irony ("He didn't know the letter was already on its way");
  - specific details instead of generalities;
  - one emotional arc planted in Act 1 and paid off at the end.
- **Sources:** name 2–3 of them in the narration ("according to his chief of staff…"). Mark contested claims.
- **Ending:** follows the spine (3.2) and the order in 6.8: the finale answers the question, the Betrayal Index gives the verdict, ONE comment question with two sides asks whether viewers agree ("Colder than Marmont, or not?"), then the short next-story tease and the pointer to the video on screen.
- **Never:** filler ("interestingly", "it's important to note"), lists of names, a moral lecture, "in this video", or a hedged hook.
- **Cognitive load limits:** at most 5 named people per video (everyone else by role: "his chief of staff"); at most 2 new names per minute; at most 3 place names per act; time as anchors ("three months later"), with a full date only when the date matters. Words a 13-year-old knows.
- **Stakes ladder:** each act makes clear what can now be lost that could not be lost before.
- **In the room:** 2–3 lines per video put the viewer inside the moment, in the second person and the present tense ("You are Ney. You have ten seconds to decide.").
- **Series memory:** tease and call back only to videos that exist in `calendar.md`; save `sources.md` in the video folder for the description.

### 3.3a Make every line pull (creator's rule, 11 Dec 2026: "so so much attractive")
**Techniques, used on purpose in every script:**
- **A turn every 20–30 s:** a reversal, a new fact that changes the picture, or a sharper question. The viewer's understanding must keep changing.
- **Every paragraph ends on a pull:** a question, a contradiction or dread ("He never asked who had signed it.").
- **Answer the what, delay the why:** show what happened early, hold back why until it hurts most.
- **Human stakes, not abstract ones:** what this man loses tonight: his name, his wife, his life. One line per main character on what he wants and what he fears.
- **Contrast lines:** "He made them princes. They made him a prisoner." At least one per act.
- **Dramatic irony:** the viewer knows what the character doesn't, 2–3 times per video.
- **Rhythm:** long, long, short punch. Builds in threes. A one-word or two-word sentence at the biggest turns.
- **Specific beats general:** the number, the object, the time of night, the sound in the room.
- **Live voices:** every real quote is a scene in the character's voice (3.9).
- **Kill list:** "very", "really", "basically", "interestingly", "it's important to note", empty adjectives ("brutal", "shocking") without a fact, passive voice, two sentences that say the same thing.

**Scorecard (written into the script file):** every line is scored 1–5 on curiosity, emotion, clarity and how visual it is. Any line under 3 is rewritten or cut. The cold open, every act opening, every act ending and the finale must reach 4.5. Write 3 versions of the cold open and of each act opening and keep the best.

**Bored-viewer pass:** a fresh, independent agent reads the script as a tired phone viewer and marks every line where it would swipe away, with the reason. Each mark is fixed and the pass is repeated until it finds none. Before writing, study 2 top-performing videos on similar topics (vidIQ outliers) for their hook, pace and turns; never copy their words.

### 3.4 Face-cam lines
- 12–16 lines (3.7): the hook reaction, re-hooks, side-stage lines and the final question. 1–2 sentences each, spoken to camera.
- **Recording notes for the creator:**
  - the usual green-screen spot and framing (5.8);
  - 1 s of silence before and after each line;
  - re-hooks slightly slower, leaning in;
  - after a mistake: pause, say "again" clearly, then restart the whole sentence from its first word (the marker 4.5 relies on).
- **Recording notes printed at the top of the face-cam tab every video (approved by the creator):**
  - Green screen: light the green evenly with its own light, separate from his face; stand 1.5–2 m in front of it (no shadow on the green, no spill).
  - Face light: one soft key light from one side at about 45°, the other side darker; a small light behind him for a rim.
  - Wardrobe: dark, plain, matte clothes; nothing green, shiny or with logos.
  - Delivery: like telling a friend a secret: a little slower and lower, lean in on re-hooks, a short pause before the punch word.
  - Movement: natural hands, turn the head toward the story side on a reveal. Hands empty: there are no props to hold (3.8).
  - Eye line, marked per line in the tab: `LENS` (direct address) or `AWAY` (remembering, slightly off to the side).
  - Batch day (5 scripts): a 5-minute break and water between scripts, so the last script sounds as fresh as the first; the bank video's script is recorded last.

### 3.5 Script checks (before recording)
- Every line has its scenes (5.1), each with its sound, and every number, quote and relationship has its device (5.1a).
- No two lines in a row share the same scene type, except clips and 3D shots (their limits are in 5.3b).
- An explainer about every 30–45 s.
- Every new place has a MAP or location stamp; every new main character has an ID.
- Every open loop is paid off.
- Facts are checked against sources.
- Read aloud, it fits 7–8.5 min.
- The first-30 and last-30 checks (3.2b) pass, the shape differs from the week's other videos (3.2a), and the fact-check (3.10) shows 0 unconfirmed claims.
- The thread (3.11): the board appears 3–4 times, every dot planted in Acts 1–2 has its payoff, every act's last line causes the next act, and the finale's last dot is new.
- **Face-cam in the script:** FACE lines hold 15–18% of the script's words, 12–16 lines, no gap over 75 s (G16). The recording can only contain what the script asks for, so this is checked here, not in the edit.
- **Explainer density:** the design plan (3.0) gives a device or explainer every 15–20 s (G22).
- **Attraction:** the scorecard and the bored-viewer pass are done (3.3a, G23).
- **Locked:** the approved script is final (3.6a).

---

### 3.6 How the script is built: one master, then split (approved by the creator)
1. **Research sheet first:** real sources numbered `[S1]`, `[S2]`…, with exact quotes and real headlines.
2. **One complete master script:** the whole story as one continuous text, written for the ear. Every sentence gets a permanent ID (`L001`, `L002`…) plus its scene, sound and source marks.
3. **Then the split:** mark which lines the creator says on camera (`FACE`); all others are voiceover (`VO`). See 3.7.
4. **Two tabs are generated automatically from the master, never typed by hand:**
   - **"Voiceover"**: only the VO lines, numbered, in large clean text, one sentence per line. Delivery marks only: **bold** on the stressed word, `…` for a planned pause, "(slower)" or "(lower, darker)" on the 3–4 most dramatic lines. Act headings in small grey. Pronunciation help on the first use of hard names ("Marmont (mar-MON)"). The reminder at the top: "After a mistake: pause, say 'again', restart the sentence." The read-aloud length at the top.
   - **"Face-cam"**: only the FACE lines, each with a one-line delivery note ("lean in, slower", "straight into the lens, calm") and its eye line (3.4).
5. **Completeness check (hard rule):**
   - every master line ID appears **exactly once** across the two tabs;
   - the two tabs put back together in ID order equal the master **word for word**;
   - any missing, duplicated or misplaced line fails the check and the tabs are rebuilt.
   - After recording, the recording is checked against the master too (4.5), so no line can go missing in the edit.

**Writing rules on top of 3.3**
- **Authenticity:** at least 4 real sources (books, archives, major newspapers, official reports, academic papers). Every fact, number, date and quote carries its source mark `[S3]`. Quotes word for word. Disputed facts are said as disputed. No invented dialogue presented as real.
- **Story engine, decided before writing:** the central question; who wants what, what stands in the way, the betrayal, the price; the one feeling the viewer should leave with; the twist most viewers don't know, placed at the midpoint.
- **Curiosity gap every 30–45 s** (a small question answered within the next minute), **one open loop spanning the whole video** (planted in the cold open, paid off at the end), and **a cliff-hanger at the end of every act**.
- **Line craft:** spoken English with contractions, active voice, simple words; present tense in dramatic moments; specific and sensory ("his hands shook as he broke the seal", not "he was afraid"). Every sentence moves the story, raises a question or pays one off, or it is cut.
- **Self-review before the creator sees it:** every line has a source, scene and sound; length fits 7–8.5 min; every loop paid off; a curiosity gap every 30–45 s; no sentence over 22 words; the completeness check passes.

### 3.6a The locked script: one voice, recorded once (creator's rule, 11 Dec 2026)
In video 43 the narration's sound kept changing, because missing lines were patched with the cloned voice and parts were processed differently. So:
- **The script the creator records is final.** Facts checked (3.10), every quote already a `VOICE:` line, names with pronunciation, the face-cam share and the scorecard passed. Nothing in it changes after he records.
- **Never a cloned or synthetic line in his narration or face-cam.** If a sentence is broken in every take: use the best clean part of the takes; or cut the sentence if the story still holds; or bridge the gap with picture and a character voice that is already in the script. Only if the story truly needs it, the line goes on one pickup list, recorded at the next batch day in the same setup, never on the day.
- **Recording notes printed at the top of the voiceover tab:** one sitting per script; the same spot, mic position (about 20 cm, same angle) and gain for the whole script; water between acts, no long break mid-act; read the whole script in order, then the face-cam lines in the same session.

### 3.7 Where the creator's face goes
- About **15–18%** of the video: 12–16 face-cam lines, 4–8 s each, at least 25 s apart and never more than 75 s apart (one in roughly every minute), so YouTube and the viewer always know a real person tells this story. The ending block (Betrayal Index verdict, comment question, tease) counts as one appearance.
- Chosen from the finished master, on the punchiest moments:
  1. the hook reaction right after the cold open's question;
  2. re-hooks before each act's turn ("Remember that name.");
  3. emotional or opinion lines that land better from a person ("Imagine your name becoming the word for betrayal.");
  4. direct address ("Think about that.");
  5. the final question to the viewer and the next-story tease.
- **On camera with the side stage (5.8a):** a line with a number, a list, a name or a quote may be on camera when its device plays beside him ("18 marshals" with 18 medallions fanning out at his side). Lines of pure action, battles and long map movement stay voiceover.

### 3.8 The story's key object (no physical props, no coffee-sip hook)
- No vlog-style prop hooks (sipping coffee or water) at the start: they delay the story and break the cinematic tone. The flash-forward is the opening hook.
- **The creator owns no props and is never asked to get one (his decision, 9 Dec 2026).** He records every face-cam line with empty hands.
- **One key object still links the click to the video.** It is chosen with the package concept: one object from the story (a sealed letter, a pocket watch, a vial, a newspaper).
  - On the thumbnail it is generated in the creator's hand.
  - In the video it is the cold open's hero close-up.
  - In the first face-cam line it sits beside him as a sharp object in the scene (on the desk of the home set, or arriving on the word that names it, with its sound), lit like him. It is never composited into his hand.

### 3.9 Character voices and the trailer montage (approved by the creator)
**Live character quotes**
- **Every real quote in the script becomes a live scene (creator's rule, 10 Dec 2026; missed in video 43):** the creator's voiceover sets it up and **stops at the attribution** ("Ney looked the king in the eye and promised:"), a beat of 0.3–0.5 s, then the character's own voice says the quote ("I will bring him back to Paris in an iron cage."), then the narration continues. The narrator never reads or paraphrases a quote that a character says.
- **Write it that way in the script:** the quote is its own line with a `VOICE:` mark, and the creator's line ends on the attribution, so he never records the quote himself. A quote the creator has already recorded inside his narration is cut out of his track and replaced by the character voice.
- **Only real, recorded quotes**, word for word, with their source mark. If the wording comes from witnesses or memoirs, the voiceover says so.
- **One fixed voice per character** for the whole video and the series, matched to age and personality (Napoleon deep and commanding, Ney rough and blunt). English with at most a light accent, never a caricature.
- **Casting for drama:** rich, deep, cinematic voices with presence (strong bass, clear diction, film-trailer quality), clearly different from the creator's voice and from each other. Generated in the Artlist web tab in his browser (section 0) or another approved route; audition 3 voices per character on the same line and keep the most commanding one; log the chosen voice per character in `voices.md` so the character sounds the same in every video. Delivery is directed per line (whispered threat, shouted order, cold calm), with 2–3 takes generated and the best chosen.
- **Never imitate a living or recently dead person's real voice** (section 0); historical figures only.
- **Sound:** a touch of room echo for the place (hall, tent, battlefield), slightly lower than the creator's voice; music dips under it; a low hit on the quote's key word (a slam or table hit for anger).
- **On screen:** the quote appears as a quote caption (6.4a), synced word by word. The shot follows the emotional image rule (5.3b).
- **No fake lip-sync:** frame the speaking shot so mouth movement doesn't show: close-up from the side, face half in shadow, back of the head as he turns, a slow push on the eyes, or the listener's reaction while the voice plays.
- **Script mark:** `VOICE: NAPOLEON | "The army will obey me." | [S2] | shot: low angle, candle side-light, shouting`.

**The trailer montage (after the cold open, before the title)**
- 12–15 s, like a movie trailer: 3–4 fast scenes (war, plotting, confrontation), 2–3 short character lines, music building, hard silence, one last line, then the title slams in.
- Lines are 2–6 words: real quotes cut down, or battle commands and shouts that need no source ("Fire!", "Vive l'Empereur!", "Hold the line!").
- Example: cavalry charge with "Vive l'Empereur!" → a dark tent, a quill signing and a seal pressed, no words → Napoleon: "The army will obey ME." → silence → Ney at the firing squad: "Soldiers… aim for the heart." → title.

**Other uses**
- **End of an act:** one whispered or spoken character line as the cliff-hanger, 1–2 per video.
- **Payoff:** the key quote returns as an echo over the final shot (reused audio).

**Limits and credits:** every real quote, plus the trailer and act-end lines, usually 10–15 character voice lines per video. The creator approved Artlist (or vidIQ) credits for these lines; report the cost after each video; these lines count inside the Artlist budget (section 0). Disclose AI voices in the upload (altered or synthetic content: Yes).

### 3.10 Independent fact-check (before the creator sees any script)
The creator approves 5 scripts a week and cannot check every fact himself, so the system does.
- **Claim ledger:** every factual sentence (date, number, name, quote, cause) is listed with its source link and the exact supporting passage copied from that source.
- A separate, fresh agent that did not write the script gets the script and the ledger, opens the sources itself, and marks each claim: confirmed, not in the source, or disputed.
- Not in the source: find a real source or cut the line. Disputed: the narration says so ("according to…", "never proven").
- Quotes match the source word for word; a translated quote is called a translation once.
- Wikipedia is a map, never a source: follow its footnotes to the book, archive or paper.
- Trailer and character lines are real quotes cut down, or generic shouts of the period; never invented plot dialogue, even whispered (3.9).
- The script goes to the creator only with 0 unconfirmed claims, and the result is in its 5-line brief.

### 3.11 The thread: one board, planted dots and the Connect-the-Dots finale (approved by the creator)
The story must feel like one chain, where every event causes the next, and the ending must show the whole chain at once.
- **The evidence board:** one relationship board is the video's spine: the web card (6.6) built as pinned portraits and strings on the evidence desk (5.4a). It appears 3–4 times, at the end of an act or right after a turn, for one sentence each. Each visit adds exactly one new link or changes one (a yellow link of trust turning red). It never repeats what the viewer has already seen.
- **Dots:** 3–4 small details planted in Acts 1–2 that look minor (an object, a name, a date, a habit) and matter later. Script marks: `DOT 2: the unsigned letter` where it is planted, `PAYOFF 2` where it returns. A dot is shown clearly for at least 2 s when planted and never explained at that moment.
- **Causal chain:** every act ends on a line that causes the next act ("because of that…", "which is why…"). Reading only the last line of each act must still tell the story.
- **Connect-the-Dots finale (20–30 s, after Act 4):** the board returns and completes. The dots light up in story order, one per phrase, each with a 1 s flash of the scene it came from (that clip's one callback, 5.2) and a rising note, and the links draw between them. **The last dot is new:** a fact the viewer has not been told, and it answers the central question. The finale is the final reveal, never a recap: never "to sum up", "in summary" or "as we saw".
- **Pace of the finale:** one dot every 3–5 s, the music adding one layer per dot, silence before the last dot, and the biggest impact of the ending on it.
- **Across videos:** inside a cluster (2.2), one line and one familiar face on the board link this story to an earlier video ("the same man who recruited Philby").

### 3.12 Every script mark in one place
| Mark | Meaning | Rules in |
|---|---|---|
| `L012` | The line's permanent ID in the master script | 3.6 |
| `VO` / `FACE` | Voiceover line or on-camera line | 3.7 |
| `LENS` / `AWAY` | Eye line of a face-cam line | 3.4 |
| `[BEAT]` | A 0.7–1.0 s pause | 4.3 |
| `[S3]` | Source number of a fact or quote | 3.10 |
| `CLIP:` | A video clip: shot size, subject, one action, place | 5.3 |
| `3D:` `3D×2:` `3D×3:` | Parallax from one, two or three stills, each with its expression | 5.3b |
| `ARCHIVAL:` `PHOTO:` `PIN:` | A real archival image in its frame | 5.4, 5.4a |
| `POSTER:` `TRAILER:` | A film or series poster, or trailer stills | 5.4a |
| `ARCH>REC:` `THEN-NOW:` | A photo into its recreation; an old place into today | 5.4a |
| `SOURCE:` | A source reveal with the real headline and highlight | 6.10 |
| `MAP:` | A map with pins and arrows | 6.7 |
| `ID:` `ID 3/4` `GROUP:` | A character intro; a group member; the group's order | 6.9 |
| `QUOTE:` `DOC:` `COUNTER:` `VS:` `WEB:` `TIMELINE:` | Cards | 6.6 |
| `BOARD:` | An evidence-board visit and the one link it adds | 3.11, 6.12 |
| `DOT 2:` `PAYOFF 2` | A dot planted; the same dot paid off | 3.11 |
| `FINALE:` | The Connect-the-Dots finale: the dots in order and the new last dot | 3.11 |
| `INDEX:` | The Betrayal Index scores, rank and comparison | 6.11 |
| `CAP:` `NUM:` `DATE:` `CAPQUOTE:` `NAME:` | Big captions: punch phrase, rolling number, date, quote fragment, name | 6.4a |
| `VOICE:` | A character's voice line, with its source | 3.9 |
| `SUB` | The subscribe moment | 3.2b |
| `KEY:` | The key object beside the creator | 3.8 |
| `SFX:` | The sounds of the line | 7.2 |

## 4. Voice

### 4.1 Adobe Podcast Enhance: the first step, always
- Enhance BOTH the voiceover AND the face-cam audio before anything else.
- Use podcast.adobe.com/enhance in Chrome. The free plan allows one file at a time and 1 hour a day.
- Upload in parts under 3.8 MB each: cut at silences, MP3 160 kbps mono.
- After each part, capture the enhanced "premixed" MP3 in the page. Join the parts in the page and save them as one file.
- The file lands in `L&B/Downloads`. If Chrome shows a native Save dialog, ask the creator to click Save.
- Re-align each part to its original by cross-correlation: MP3 adds 30–100 ms per part.
- Lay the enhanced face-cam audio back under the face-cam video in sync; keying follows 5.8.
- **One voice, one sound:** match the face-cam voice to the voiceover (EQ match, and loudness within 1 dB), so the switch between the two is never heard.

### 4.2 Arrange against the script
- Transcribe **phrase by phrase** with both models of 4.5 (word timestamps). One long pass merges retakes and hides stumbles.
- Build the line table: script line → the best clean take → start and end → status (clean / retake / missing / out of order).
- Face-cam lines go exactly where the script puts them.
- Missing or broken lines: never generated with a cloned voice (3.6a). Use the best clean parts of the takes, or cut the sentence if the story holds; a line the story truly needs goes on the pickup list for the next batch day.

### 4.3 Clean cut
- Keep only the clean, complete take of each sentence.
- Remove false starts, repeats, "again" retakes, half-words, coughs and long breaths.
- Never clip a first syllable or a last word's tail; leave 0.15 s after a sentence-final word (4.5).
- **Pauses:**
  - 0.35 s between sentences;
  - 0.12 s at commas;
  - 0.7–1.0 s at every `[BEAT]`, after big reveals and before acts.
- Close every other silence of 0.5 s or more, including holes inside a word that whisper stretched.
- Check every cut boundary against the waveform: a cut must never start after a word has begun.
- **Natural speed:** no speed-up.

### 4.4 Verify
Transcribe the final voice track and compare it with the script word by word: zero missing words, repeats or fragments before any picture work.

### 4.5 The accurate-cut system (replaces any listening by the creator)
The creator does not listen to or approve audio. These checks must all pass, repeated until every one is clean, before any picture work.

1. **Two transcription models.** Transcribe the voiceover and the face-cam audio with faster-whisper small and a large model (large-v3 or the best available). Wherever they disagree on a word or its timing, re-transcribe that spot on its own (2 s either side) and decide from the waveform. Never guess.
2. **The script decides which take survives.**
   - Align every word to the script at word level.
   - For each script sentence, find every attempt. Keep **only the last complete attempt** that matches at least 95% of the script's words and runs from the sentence's first word to its last.
   - Remove every earlier attempt, every "again", and the pauses around them. "Again" after a pause always means the previous attempt is thrown away from its first word.
3. **Cuts only in true silence.**
   - Cut at the quietest point between words, never inside a word.
   - Keep 0.08 s before the first word and 0.15 s after the last, with 10 ms fades (no clicks).
   - Re-transcribe 1.5 s either side of **every** cut point: no half-word, clipped first sound or cut-off last sound may remain.
4. **Duplicate hunt.** Flag any 3+ words that appear twice within 10 s, and any sentence that appears twice anywhere. Remove the earlier, failed copy, unless the script repeats it on purpose.
5. **Face-cam picture check.**
   - The face-cam video is always cut at exactly the same points as its audio.
   - At every face-cam cut, compare the frames before and after. A visible jump (head position, mouth mid-word, blink) is flagged, and the cut moves to the nearest cleaner silence.
6. **Nothing starts inside speech.** No graphic (act card, character intro, card, map, cut-away) may start inside a spoken word or a face-cam line; it starts only after the last word has fully ended, plus at least 0.3 s. This prevents cuts like "betray—" into a card and then "—ed" back on the face.
7. **Final match.** The finished voice track (voice and face-cam audio together) is transcribed again with both models and must match the script **word for word**. Report: "N sentences, N retakes removed, 0 duplicates, 0 cut errors, transcript matches the script."

### 4.6 One voice from start to end (creator's rule, 11 Dec 2026)
- **One enhancement:** the whole recording (voiceover and face-cam audio) goes through Adobe Podcast in one run with the same settings; never a mix of enhanced and unenhanced parts, never a part enhanced twice. If the page offers a strength control, set it once on the pilot (natural, not robotic) and log it.
- **Measure every sentence in code:** loudness, spectral tilt, centroid and noise floor. Bring each sentence to the median loudness (±0.5 dB, plain gain, no pumping compression) and apply a gentle matching EQ to any sentence whose tone sits outside the window. One de-esser for all.
- **Face-cam audio** is matched to the voiceover with the same measurements, so the cut between them is never heard.
- **Speaker check:** a speaker embedding of every sentence is compared with the median; a sentence below the threshold is investigated (another mic, a clone, a different day).
- **Room tone** runs continuously under every cut, so silences never change texture.
- Gate G20 must pass before any picture work.

---

## 5. Picture

### 5.1 One idea = one scene (creator's rule, 10 Dec 2026: one image for a long sentence is boring)
- A short sentence (up to ~4 s) is one scene. A longer sentence is split at its phrase breaks (a comma, "and", "but", a new name, place or number) into 2–3 scenes, each showing exactly the words over it, cut on a word boundary in a pause or on a hard consonant, never mid-word.
- A new picture every 2–4 s; at most 4.5 s unless the shot is marked HOLD (an emotional beat, a map following its narration, an explainer still being read).
- Never faster than ~2 s per shot outside the opening device and trailer montage, so the story stays easy to follow. Clip lengths are set in 5.3a; video vs parallax in 5.3b.
  - Every shot moves: a slow push, pull, pan or drift.
- **Fast cutting is allowed only** in the 3 s opening device, the 12–15 s trailer montage (1–1.5 s shots) and the 1 s callback flashes of the Connect-the-Dots finale (3.11).
- **Face-cam:** one line per appearance, 4–8 s; at most one punch-in inside a line, on its key word (5.8).
- **Variety:** a pattern interrupt (map, card, archival, face-cam or 3D) every 20–30 s.
- **No dead window:** never 6 s without something new for the eye (a cut, a caption, an element animating, a clear action in the shot) and something new for the ear (an SFX or a music change). A shot longer than 7 s always carries a big caption or an action inside it.
- **Phone-first framing:** at least half of the story shots are close-ups or medium close-ups on a face; the subject sits in the centre 60% of the frame; wide shots are for establishing a place only.
- **Orientation:**
  - every new place or time opens with an establishing shot and the location stamp;
  - every new main character gets a clear shot and a character intro (6.9; at most 5 per video);
  - the picture shows exactly what the sentence says.
- **Same character, same look** in every shot (costume, face, hair).

### 5.1a The creative pass: make every idea visual (creator's rule, 10 Dec 2026)
After the script is approved and before the picture sheet, go through every line and ask: what is the most visual, classic and easy-to-understand way to show this? Claude invents the ideas; the creator should never have to. Every video gets **3–5 signature visual devices designed for its story** (not just picked from the table), and at least one **recurring device** that returns 3–4 times and grows with the story.

| The line has… | Show it as… | Example (video 43) |
|---|---|---|
| A count of people or things | Exactly that many items on screen | "18 marshals" → 18 medallions slam onto a board, one by one |
| A big quantity, or a loss | Icons that fill, then drain or fade | An army of icons marching into Russia, most fading in the snow on the way back |
| A relationship or an alliance | A web that updates as the story moves | Napoleon at the centre; a line snaps red when a marshal betrays him |
| A change of side | A recurring tracker | The 18-marshal board returns: Murat's piece flips red, Marmont's flips red, Ney's cracks |
| Momentum | A counter that keeps climbing | Elba: 1,000 men, and the number snowballs as regiments switch back to him |
| Time pressure | A countdown, clock or date flip | The Hundred Days ticking from Elba to Waterloo |
| A document or quote | Paper card, the line highlighted as it is spoken; a signature writing itself | The abdication signed on screen |
| A protection removed | An object that leaves and exposes | The Sixth Corps as a shield before Fontainebleau slides away in the night |
| A rise or a fall | A ladder, throne or crown | Bernadotte's medallion climbing from marshal to the Swedish crown; then today's royal house still named Bernadotte (then-and-now) |
| A manipulator | Strings, a chessboard | Talleyrand moving pieces on a board |
| A contrast | Split screen | Ney in 1812 against Ney in 1815 |
| A place or a move | A short map beat (6.7) | — |

**Scene mix per video (gate G4, same as the Quick reference; creator's choice, 13 Dec 2026):** 28–32% moving clips (5.3), about 30% built visual devices and explainers from this section and 5.6a, 10–12% stills that are always alive (layered depth plus movement inside the picture: smoke, fire, flags, snow, candle, cloth; never a zoom alone), 15–18% face-cam with its side stage (5.8a), and real archival wherever it exists. Never two plain stills in a row.

**The picture sheet shows the devices:** each one is listed next to its line ("L004: 18-marshal board"), so the creator approves the creativity on paper before anything is built.

### 5.2 Clip reuse (hard rule)
- Each clip and each scene is used **once**.
- A second use is allowed only for a real callback (the cold-open shot returning, the execution in the payoff), from a different offset, at least 60 s later. **Never a third use.**
- **Count before generating:** one clip per sentence plus the montage, usually 90–120 unique visuals (clips and stills) for 7–8.5 min.
- **Pre-render check:** a list of every clip with its use count.
- **Across videos:** nothing made for one video appears in another (section 0).

### 5.3 AI clips
- **Where:** the Artlist web tab: Gemini Omni Flash, 720p, Unlimited ON (free), up to 5 at a time, with the duration set per 5.3a (8 s or 10 s for story clips). Or Google Flow.
- **Prompt formula:** `[shot size] of [subject doing one specific action], [setting, era], [lighting], [camera move]`, plus the fixed suffix: "Photorealistic cinematic film, Hollywood epic, anamorphic lens, strong contrast, rich vivid colour in the video's palette (5.7), ultra sharp, high detail, clean image. No film grain, no haze, no text, no logos."
- **Choose the shot size by sentence:**
  - wide for places;
  - medium for actions;
  - close-up for emotions and decisions;
  - insert for objects (letters, vials, signatures).
- The action must read in one second.
- **People:** every person is an adult. No gore, wounds or bodies; show the threat, not the act. Living and recently dead people follow the real-people rule in section 0.
- **Period look (through light, palette and wardrobe, never through grain or softness):** before 1900, candle, firelight and daylight; 1900–1945, warm tungsten rooms and smoke; 1945–1990, the rich colour of the era with practical lamps; 1990 to today, clean modern light. Every era stays crisp and high-definition. The era's look goes into every prompt of that video, so all its clips match.
- **Download:** from the generation list (newest first) to `clips/<id>.mp4`. Reject and regenerate any clip with text, warped hands, modern objects or the wrong era.
- **Ultra-clean gate (every clip):** upscale it to the master size with the best AI upscaler that fits the day's render time (chosen on the pilot), then check it: sharpness above the floor, no flicker, no morphing faces or hands, no smeared texture, no noise. A clip that fails is regenerated or replaced by a parallax still. These AI tells are the moments viewers click away.
- **Faces and emotion default to stills** (5.3b): stills are generated at 2K–4K and stay razor sharp; video clips are for real motion.
- **Hero stills, not hero video (creator's choice, 9 Dec 2026):** the budget (section 0) buys about eight 4K stills per video for the faces that matter most. No video clip is paid for. The opening and the betrayal therefore lean on those 4K stills (as parallax) wherever a face carries the moment, with free clips for the motion around them.

### 5.3a Clip length (approved by the creator)
Clips must be long enough to cover their scene (5.1) without looping, freezing or obvious slow-down.

| Clip use | Generate at |
|---|---|
| Story clip, sentence up to 7 s | **8 s** (the default) |
| Story clip, sentence over 7 s | **10 s** (the model maximum), or a multi-image parallax (5.3b) |
| Opening device and trailer montage | 5 s (they are cut fast) |
| Sentence over 9 s | Split the sentence in the script, plan two scenes cut at a subject change (5.1), or use a 3-image parallax; never stretch one clip past 0.8× |

**Planning rule**
- The scene plan lists each sentence's **spoken length** (from the clean voice track) next to its visual.
- Each clip is generated **at least 1 s longer than its sentence**: 0.5 s of handle at the start (to skip the model's first, often stiff, frames) and 0.5 s at the end. Use the clip from 0.5 s, never from 0.0 s.

**Prompt rule: movement that matches the length**
- 8–10 s clips ask for **one slow, continuous camera move**: "slow push-in", "slow dolly forward", "slow lateral track", "slow crane down". Never "fast", "whip" or "handheld shake" in a story clip.
- One action that unfolds over the whole clip ("he slowly reads the letter and lowers it"), not several actions. The subject stays in frame; no scene changes inside a generated clip.

**If a clip comes out too short or unusable**
1. Slow it to **0.8× at most** (optical-flow interpolation). Below 0.8× looks fake: never.
2. Otherwise regenerate at a longer length, or switch the line to parallax.
3. **Never** loop, ping-pong, freeze or reuse a clip to fill a sentence.

**Inside a long shot**, energy comes from the slow camera move, the foley and ambience, and the music, never from extra cuts.

**Generation time:** about 100 visuals per video; video clips 5 at a time on Artlist Unlimited (free), roughly 1.5–2 hours with the images. Run batches continuously, download each finished batch at once, and check every asset (length, no text, no warped hands, right era) before the next batch.

### 5.3b Video clip or 3D parallax: the rule (approved by the creator)
Don't rely on Omni Flash video alone. Every story line is either a **video clip** or a **3D parallax scene** built from high-resolution images. Parallax stills are sharper, keep faces and costumes exact, and tell the story like a painting coming alive: the premium documentary look.

**Which one for which sentence**
| Use a VIDEO CLIP (Omni Flash) | Use 3D PARALLAX (stills) |
|---|---|
| Real motion: battles, marching, cavalry, a crowd moving | Portraits, faces, decisions, reactions |
| Physical actions: a door slamming, a hand signing, a volley | Rooms and places: a palace hall, a war tent, a city at night |
| Weather and nature in motion: snow storm, sea, fire spreading | Tableaux: marshals around a table, a court, a council |
| Anything where the motion IS the story | Objects: a letter, a vial, a crown, a map on a table |
| | Emotional beats, aftermath, anything that should feel heavy |

- **No quotas:** decide line by line in the scene plan which one tells that sentence best (the table above). Never more than 3 parallax lines in a row or 4 video lines in a row.

**Images must be dramatic and emotional (hard rule)**
- Every parallax image shows **strong, clearly visible facial expressions**: fear, rage, grief, shock, betrayal, cold calculation, defiance, despair. Faces are large enough in frame to read the emotion on a phone (close-up or medium close-up for emotional lines).
- The expression must match the sentence: a betrayal line shows the betrayer's cold eyes or the victim's shock, not a neutral face.
- Describe the expression precisely in the prompt: eyes, brow, jaw, mouth, tears, sweat ("eyes wide with disbelief, jaw clenched, a single tear"), plus dramatic lighting that sculpts the face (candle key light, hard side light, deep shadows, rim light).
- Composition is cinematic: low angles for power, high angles for defeat, foreground framing (a shoulder, a candle, a doorway), depth, atmosphere (smoke, dust, embers, rain).
- Reject any image with blank, neutral or "stock photo" faces, posed smiles, warped features, extra fingers or a costume that doesn't match the character's reference. Regenerate it.

**Multi-image parallax (one scene told in steps)**
- A sentence may use **2–3 images** of the **same environment and moment** from different distances, like a film's coverage. Example for "That night, Marmont read the Austrian letter alone in his tent":
  1. a wide shot of the tent at night;
  2. a push to Marmont's face, torn and sweating;
  3. an insert of the letter in his trembling hand.
- The images share the same place, lighting, time of day, costume and face (same character reference image).
- They are joined by a **push-through** (the camera keeps moving forward into the next image), a **match cut** on a shape or light, or a **soft focus-pull dissolve**. Never a hard jump cut.
- It counts as **one scene**: one place, one moment, told in steps.
- Timing: split the sentence's length evenly, at least 2.5 s per image. Under 7.5 s, use 2 images, not 3.

**How each parallax shot is built**
1. **Image:** the highest resolution the route offers, 16:9: at least 2560×1440 on screen after upscaling, and native 4K (3840×2160) for the paid key stills, with the same prompt formula and style suffix as the clips (5.3), so stills and video look like one film. Leave room around the subject for the camera move.
2. **Layers:** 3–4 depth layers (background, midground, character, foreground) with a depth model. Fill the holes behind cut-out layers (inpaint) so no gaps show when the camera moves.
3. **Camera:** one slow move over the whole shot: push-in, drift or orbit, at most about 8% scale change, with a rack focus to the face where it helps.
4. **Life:** drifting particles (dust, smoke, embers, snow, rain), a light flicker for candles or fire, and subtle hair or cloth movement only if it looks natural.
5. **Grade:** the same clean grade and colour palette as the video clips (5.7). No grain.

**Script and scene plan marks:** `CLIP: …` for video, `3D: …` for one image, `3D×2: … | …` or `3D×3: … | … | …` for a sequence, with one description per image, including the expression.

**Sound:** parallax shots get the same ambience and foley as clips (the candle crackle, the wind, the distant army), plus a soft whoosh on each push-through.

**Where stills come from (the 3,000-credit cap decides).** About eight key stills per video are paid 4K (section 0). Every other still comes from a free route at its highest resolution, then passes the same upscale-and-sharpness gate as the clips (5.3). Check on the pilot which route is free for the creator (the Artlist web tab under Unlimited, or Google Flow) and record the tool and its settings in the engine README. The paid eight are also made in the Artlist web tab in his browser (section 0), never through the connector; read their price on the page (160 for 2K, 280 for 4K on 9 Dec 2026) before generating.

### 5.3c Action sound on every clip (frame-exact)
- The scene plan lists every **action** in each clip or parallax shot: "glass hits the wall", "Ney fires", "door slams", "papers put down", "soldiers shouting", "eating", "footsteps".
- After each clip is generated, find the **exact frame** of each action: a sudden-motion spike (frame-difference peak) confirmed by looking at the frames. The sound's peak lands on that frame (the glass shatters the instant it hits).
- Every clip and parallax shot also gets:
  - an ambience bed for its place (fire, wind, battle, crowd, room tone);
  - small life sounds where they fit (cloth, a cup on a table, quill scratching, distant voices);
  - in war scenes, soldiers shouting and distant shots behind.
- Every planned action must have its sound in the cue sheet (7.4), or the render is not allowed to finish.

### 5.3d Character consistency
- **A character sheet comes first:** before any visuals, each main character gets **one reference image** and a written description: face, age, hair, beard, scars, costume, colours. Example: "Ney: 45, red hair, sideburns, blue marshal coat with gold oak leaves."
- The reference images go to the creator on the picture sheet for approval. That is his only visual check.
- **The picture sheet (one page per act at most):** at the top, the working title, the 3-colour palette as swatches, the key object and the face-cam look frame (5.8); then each main character's reference face with name, age, costume and chosen voice (3.9); then the scene list grouped by act, with every visual device (5.1a), side-stage device (5.8a), character voice line (3.9), finishing-layer item (5.9), the board visits, dots, finale and Betrayal Index marked; then the music plan, one line per section (7.5a). He approves it with "ok" or names what to change.
- **Every image of that character** is generated with the reference image attached.
- **Every video clip of that character** starts from an approved image of him (image-to-video), never from text alone.
- **Automatic face check:** frames from every shot of that character are compared with the reference face (face-embedding similarity). Any shot below the match threshold is regenerated.
- Keep a grid of all shots of each character and check it side by side before rendering.

### 5.4 Real archival
- Real portraits, photos, documents, paintings and newsreel wherever they exist. Wikimedia Commons and public-domain government sources first.
- Show them with a slow push or pan and a frame or paper texture, plus the SOURCE line bottom-right, on real archival only.
- Never a portrait of the wrong person. With no real portrait, use a silhouette or an object of theirs.

### 5.4a Google images, posters and archives: one premium archival world (approved by the creator, point 11)
Real images from Google (photos, newspapers, posters, film and series stills, book covers, game art) and any archive are welcome, shown **briefly, only on the narration that names them, inside our own designed world**: commentary + transformation, the fair-use route documentary channels use.

**The evidence desk (signature look)**
- All photos, papers, pins and posters live in one dark, lamp-lit 3D space: a dark wood desk, a single warm lamp, soft dust in the light. The camera glides across it between items, so archival feels like one investigation. The same desk, lamp, paper stock, fonts (6.2) and grade in every video.
- Real 3D paper and light: prints and pages have thickness, a soft curl, a contact shadow and the lamp's falloff; the camera moves with a slight rack focus. Never a flat image with a fake border.
- Its own sound world: desk room tone (lamp hum, faint clock); paper, photos and pins land with real foley on the frame; a soft analogue tape warble under vintage photos.

**Frame types**
| Content | Frame | Look | Sound |
|---|---|---|---|
| Old photos (pre-1970) | **Vintage print** on the desk | The photo itself restored, clean and sharp, in a warm silver or sepia tone; the vintage feel comes only from the white border or album corners, the paper edge and a slight tilt. No added grain or scratches | Photo laid down + soft hit |
| Newspapers, letters, files | **Source reveal** (6.10) | Real paper, highlighter on the real words | Rustle, highlighter, hit |
| Movie / series poster | **Cinema frame** | Poster on a dim cinema wall lit by a moving projector beam with dust, title + year + studio in Cinzel underneath | Projector click + low boom |
| Film or trailer moment | **Trailer strip** | 2–4 STILL frames on a clean 35 mm film strip / cinemascope bars, sharp and steady, with a soft projector light sweep and a slow push. No flicker, no gate weave | Soft reel whirr, hit |
| Game art | **Screen frame** | Dark monitor bezel with a soft screen glow; the image clean and sharp. No scanlines | Soft digital hum + hit |
| Modern photo / news image | **Evidence pin** | Pinned to a dark corkboard with red string, or a polaroid on the desk, date stamp | Pin tap + soft hit |

**Premium techniques**
1. **Restore before use:** upscale, sharpen, de-noise and dust-clean old photos (face restoration only if the face stays true; never invent features). Optional careful colourisation of 1–2 key photos, always labelled "COLOURISED" in the SOURCE line.
2. **The photo comes alive:** the key photo of each act is split into 2–3 depth layers and drifts in 3D (no fake movement of faces).
3. **Spotlight the detail:** when the narration names one person in a group photo or one line in a document, the rest dims and a soft circle or highlighter isolates it, with a slow push-in and a low hit.
4. **Archive → recreation (the signature move):** a real photo holds, then dissolves or match-cuts into the AI cinematic recreation of the same moment and angle. 1–3 per video at key moments; at the ending, the reverse (the scene freezes into the real photo).
5. **Then and now:** for real places, the archival photo wipes into a modern photo of the same spot along a vertical light line, with date labels each side.

**Rules**
- On screen only while the narration talks about it: usually 2–5 s, never more than ~6 s; at most one archival moment every ~20 s; never two different frame types back to back.
- Always framed, graded and moving; never a raw full-screen image.
- **No real trailer or film footage and no film audio** (Content ID risk): stills only, animated by us. Same for TV news clips and other YouTubers' videos. No promotional labels (no "now streaming").
- Prefer official press stills, posters and archive sources (Wikimedia, Library of Congress, National Archives, IWM, newspaper scans); the sharpest version (1080p+); never watermarked stock (Getty, Shutterstock, Alamy).
- Small SOURCE line bottom-right (studio or archive name).
- Never imply a film still is a real historical photo: film/series images always sit in the cinema or trailer frame with title and year.
- Log every image in `sources.md` (link, owner, where used, seconds on screen).
- Script marks: `POSTER: The Odyssey (2026)`, `TRAILER: The Crown | 3 stills`, `PHOTO: vintage | file`, `PIN: file`, `ARCH>REC: file | clip`, `THEN-NOW: file | file`.

### 5.5 Fast 3D parallax: the engine
- Parallax scenes follow 5.3b and run throughout the video, not only for a few big beats.
- Keep real sizes (an adult fills about 85% of a door) and natural perspective.
- The V39/V40 Fast 3D code (cut-out figures, aperture blur, rack focus, cast shadow) is only on the old DELL PC. Use it if the creator puts it in the Legends Engine folder; otherwise build the parallax from stills with a depth model as in 5.3b.

### 5.6 Explainers: held long enough to truly understand
- An explainer covers its whole sentence and holds until its last element is read, plus 1 s. Reading pace: 3 words a second.
- Elements appear **on the word that names them**, building in step with the voice, never all at once.
- Always alive: a slow push or an element animating; never a still screen.

| Explainer | Typical length |
|---|---|
| Character intro | 4.5 s (5 s for a group member) |
| Quote / document | 5–8 s |
| Counter | 3.5–4.5 s |
| Comparison (VS) | 6–9 s |
| Map | No fixed length: exactly as long as the narration is about the map (6.7) |
| Web / timeline | 6–10 s |

### 5.6a Explain more: the explainer library (creator's rule, 11 Dec 2026)
The devices and explainers of video 43 v4 were right; there must be a little more of them, so the story is easier to follow. A device or explainer every 15–20 s (no gap over 25 s), and every new name, title, place, institution, number, cause and relationship gets one, chosen in the design plan (3.0).

| Explainer | Use it when the story says… |
|---|---|
| Who's-who roster | several people matter at once: small portraits in a row, the speaker lit |
| Family tree or rank ladder | family ties, titles, who outranks whom |
| Timeline ribbon | time passes or events pile up: the ribbon slides, the new date lights |
| Cause → effect chain | "because of this, that happened": boxes link one by one |
| Scale comparison | a big number: show it against something familiar (60,000 men = a full football stadium) |
| Mini map inset | a place named in passing: a small map corner with one pin, 2 s |
| Then / now | a consequence that lasts to today |
| Document zoom | a letter, treaty or will: the camera finds the line being spoken |
| Room plan | where people stood in a room or a battle line |
| Power or loyalty meter | someone gains or loses power, money or trust |
| Scoreboard | the running count of the story (betrayal 2 of 4) |
| Split screen | two people, two choices or two moments |
| Mystery card | what is still unknown or disputed ("NEVER PROVEN") |

- Every element appears on its word, with its own sound (7.2), and at most 7 words on screen per element.
- Built in the channel design system (section 6), always moving, never a dead screen.

### 5.7 Grade and impact
- **Ultra-clean, high-definition picture (creator's rule):** crisp, sharp and clear in every shot. No grain of any kind, no haze, no scratches, no VHS or CCTV degradation, no soft-focus or dreamy filter over the frame. A shot that looks raw, soft or noisy is fixed or replaced. Atmosphere inside a scene (candle smoke, dust in a light beam, embers, rain) is wanted for depth; a milky veil, noise or softness over the whole frame is not.
- **Colour that pulls the eye:** rich and vivid on the clean teal-and-amber base grade, with natural skin. Deep clean blacks (never crushed, never grey), bright glowing highlights, saturated colour. Never muddy, washed out, flat or brown all over. The dark-history mood comes from contrast and light, never from a dim picture.
- **A 3-colour palette per video,** taken from its story (imperial red, gold and midnight blue for Napoleon; KGB red, steel grey and cold green for a Cold War spy). It is written in the scene plan and on the picture sheet, and used in every clip and image prompt, in the card backgrounds and in the thumbnail, so the video is recognisable from one frame. The text colours of 6.1 never change.
- **Colour contrast in every shot:** a warm subject against a cool background, or the reverse. The subject is the brightest, most saturated thing in the frame.
- **Phone check (automatic):** every shot is tested at half screen brightness: faces readable, nothing lost in the dark, no shot below the brightness floor set on the pilot.
- **One-film finishing pass (the last step, on everything):** AI clips, parallax stills, keyed face-cam and archival come from different sources and must not look it. Match sharpness first (every clip upscaled and sharpened to the level of the stills; nothing soft beside something sharp), then the same grade, the video's palette and a gentle vignette over the whole frame. No grain is ever added.
- **Master and upload size:** the engine renders at 1920×1080 or higher, Rec.709, at one constant frame rate equal to the AI clips' native rate (measured with ffprobe, never assumed), every source conformed once at ingest. The upload file is that master upscaled with a quality scaler to at least 2560×1440, and to 3840×2160 when time allows, because YouTube gives higher-resolution uploads its better codec and more bitrate, so the video looks cleaner even on a 1080p screen. Confirm on the pilot by uploading the same 30 s both ways, unlisted, and comparing.
- Letterbox only on 2–3 dramatic moments.
- **Camera shake:** 0.5 s decaying, on cannon shots, volleys, explosions and slams.
- **White flash:** on the flash-forward impact, act turns and the biggest reveal; at most 6 per video.
- Speed ramps on action.
- Film burns only at act changes.

---

### 5.8 Face-cam: one green-screen 4K60 angle made cinematic (approved by the creator, point 10)
**The creator's setup (fixed, do not ask him to change it):** iPhone 4K 60 fps, Hollyland Lark A1 mini mic, **green screen behind him**, the same spot, one angle. All variety is created in the edit.
- **Key like a professional (two mattes, never one):**
  - **Core matte:** an AI person matte (Robust Video Matting or BiRefNet) shrunk slightly inside his outline and forced 100% solid, so his eyes, face, teeth and body can never be keyed out.
  - **Edge matte:** a soft chroma key used only in the band around his outline, keeping fine hair detail (no chopped hair).
  - Despill by colour (green limited to the red/blue level), never by desaturating, so skin keeps its colour; light wrap from the set onto his edges; edge blur matched to the background focus.
  - Check every face-cam frame (gate G10): core region 100% opaque, no holes, no green fringe, hair edge not flickering, sharpness at least 90% of the source crop, skin hue on the skin-tone line, face exposure in range. A 100% crop of source vs final for each appearance goes to the reviewer.
- **Backgrounds: he stands inside the story.**
  - Home set (default, neutral lines): one fixed signature background, a dark study with a desk lamp, old maps, books and a candle, warm practicals out of focus. The channel's recognisable look.
  - Story backgrounds (re-hooks, twist reaction, ending): a dark, slightly blurred scene from the current act (palace corridor, battlefield at dusk, war room, map table), the same world the viewer just saw.
  - Always darker and lower in contrast than his face, 85 mm-style depth of field; never busy, bright, or contradicting the line.
  - Make it real, not pasted: match the background's light direction and colour on his face (grade + light wrap on his edges), a red rim on the story side, a soft shadow or vignette behind him, matching sharpness and blur; embers, dust, haze or snow drift in front of and behind him.
  - The background moves slower than him on every push or pull (2.5D parallax), so the camera feels physical.
- **Ingest (premium face quality, creator's rule, 10 Dec 2026: the face must look Hollywood/ultra-HD, never cheap):**
  - Work from the original iPhone 4K60 file only. Detect its colour (HLG / Dolby Vision, BT.2020) with ffprobe and convert to Rec.709 with a proper HDR-to-SDR tone map (libplacebo or zscale + bt.2390, with the measured peak), never a generic Hable curve, which flattens skin and makes it look cheap.
  - Process in 16-bit / float at full 4K, scale down only once at the end with a quality scaler, keep intermediates lossless (ProRes 4444 or PNG), and encode once. No repeated re-encodes, no noise-reduction smear, only gentle sharpening.
  - Grade for natural, warm, healthy skin (skin hue on the skin-tone line, face at 60–70 IRE), deep clean blacks, the face brighter and crisper than the set.
  - The **face-cam look** is made once on the pilot: one 4K keyed frame on the home set is on the picture sheet for approval, then saved as the channel LUT and grade and reused on every video.
  - Conform to the project frame rate with frame-blend off (drop frames, never blend); keep the 60 fps source for slow-motion moments. Lark audio goes through Adobe Enhance (4.1) and is synced to the picture.
- **Three virtual angles cropped from the 4K frame** (never upscale past the 4K source):
  - WIDE: chest-up, the full frame scaled down (default, setup and calm lines);
  - MEDIUM: shoulders-up, ~1.4x crop (most lines);
  - TIGHT: face only, ~2x crop, eyes on the upper third (punch lines, reveals, the viewer question).
  Each face-cam appearance uses a different angle from the last one; within a long line, cut WIDE→TIGHT on the key word (a punch-in), never at random.
- **Movement (always moving, never a dead frame):**
  - slow push-in of 3–5% over the line on serious or tense lines;
  - slow pull-out on a line that widens the story ("and that was only the beginning");
  - a snap zoom of ~15% in 4 frames on a shock word, with a whoosh-hit;
  - subtle handheld drift (tiny, smooth) on urgent lines; locked and still on the most intimate line;
  - a speed ramp to 40–50% slow motion (from the 60 fps source) on a held gesture or look, max once per video.
- **Interactions with the frame:**
  - the key object: in his first line the story's key object from the thumbnail sits beside him in the scene (3.8), sharp and lit like him, with its sound; it is never composited into his hand;
  - a graphic beside him: a photo, document or map card slides in next to his head on the line that names it (screen-side opposite his face, never covering his face), with its SFX;
  - point-and-reveal: when he gestures or looks to one side, the next shot or a card enters from that side (match on action);
  - the frame reacts: a short red flash cut (never a glitch effect) out of face-cam into a shock reveal; a freeze-frame with a desaturated grade and a stamp only once, at the betrayal;
  - a black-and-white grade with letterbox for a quiet confession-style line, once per video;
  - a map, document or portrait appears on a wall or screen behind him on the line that names it;
  - the background changes with the story on a whip or flash (he "travels" from Paris to Moscow), with a sound;
  - on a re-hook, the story's characters (parallax cut-outs) stand dimly behind him, out of focus;
  - at the betrayal, once: the background turns cold or burns away behind him while he stays still (may replace the freeze-frame).
- **Advanced moves:**
  - virtual orbit: on 1–2 key lines the camera slowly orbits him 5–10° (background shifts against him), like a Netflix interview dolly;
  - story-reactive light: candle flicker, fire glow or an explosion flash in the background also plays across his face and rim;
  - presenter on the map: for a map line he stands beside a giant animated map on the wall behind him while arrows and pins move (pins keep their sounds);
  - freeze the world: on one shock line the story behind him freezes and drains to grey while he keeps talking, with a low whoosh-down;
  - callback wall: before the ending question, faces from the story appear dimly behind him one by one as he names them.
- **Restraint (the cap that keeps it classy):** side-stage devices (5.8a) are normal on most lines. The big advanced moves above (orbit, freeze the world, background burn-away, callback wall, B&W confession) stay at most 4 per video, never two in a row, each caused by the words of its line.
- **In and out of face-cam:** enter on a J-cut (his voice starts 0.3–0.5 s before his picture) or a whip from the story shot; leave on a match cut or a push into black. Never a plain dissolve.
- **Rhythm:** as in 1 and 3.7 (4–8 s each, at least 25 s apart, about 15–18% of runtime); always at the hook, each re-hook, the twist reaction and the ending question.
- **Grade:** matched to the video's look, warm skin, the background darker than his face, a red rim in the grade on the side facing the story.
- **Automatic checks (no review by the creator):** the face stays sharp after each crop (sharpness score), the face is never cut off by a crop or covered by a card or caption, eyes sit on the upper third in TIGHT, lip-sync offset under 1 frame after the conform; green pixels at the key edges = 0, no edge flicker, face brighter than the background, light direction matched.

### 5.8b Ultra-HD face-cam: the face must look exactly like the iPhone original (creator's rule, 11 Dec 2026)
In video 43 the face was softer than the iPhone file and the glasses were partly keyed out on the last lines. Causes: the key ran at reduced resolution, intermediates were compressed, the face was scaled twice (4K → 1080 → 1440), the core matte was eroded across the glasses, and the last lines were processed separately after a crash. This pipeline replaces those steps; where it differs from 5.8, this wins.
1. **The true original:** the iPhone file straight from the Mac (no WhatsApp, no "most compatible" export). Check with ffprobe: 3840×2160, 60 fps, HEVC at 40 Mbps or more, its HDR flags. A lower bitrate means a compressed copy: find the original.
2. **Colour:** HLG or Dolby Vision → Rec.709 with libplacebo (bt.2390, the measured peak), in 16-bit, once.
3. **Matte at full 4K:** a high-resolution person matte (BiRefNet-HR, or RVM with its internal size at least 1920 px wide), refined on the edge band at full 4K with a guided filter, and stabilised over time on the edges only (never on the face), so hair doesn't flicker.
4. **The protected zone:** face landmarks every frame (MediaPipe face mesh); the hull of the face, expanded around the eyes, brows, nose bridge, temples and ears so the whole glasses frame and both lenses are inside it, plus the hair mass and any detected hand, is forced to 100% opaque. Green seen through or reflected in the lenses is despilled to neutral, never keyed. The core matte is never eroded by more than 6 px at 4K.
5. **Edges:** colour decontamination (unmix the green from edge pixels), never a blur or a heavy despill that greys the skin.
6. **Lossless in between:** ProRes 4444 XQ or 16-bit PNG/EXR for every intermediate; never an H.264 or crf-compressed intermediate.
7. **Scale once:** from the 4K source straight to the master size (2560×1440 master, 5.7), with a quality scaler (Lanczos or Spline36) and at most a light unsharp. No 1080 step in between.
8. **One run for the whole recording,** same settings, before the lines are cut, so the first and last lines get identical treatment. The job runs alone (no render at the same time) and resumes line by line if it stops; a half-processed recording is never used.
9. **Grade:** the saved channel face look (5.8): warm natural skin, face at 60–70 IRE, the face the brightest, crispest thing in the frame.
10. **Proof before use:** a 100% crop sheet of every face line (first, middle and last frame, beside the same crop of the source) plus G10's numbers; any frame softer than 95% of the source, any hole in the protected zone or any green pixel fails, and the step is redone.
11. **Lip sync, exact (creator's rule, 11 Dec 2026: lips and narration were not in sync in the first test reel).** The face file for each line starts before the line (a pre-roll, so the key settles); its start time is saved beside it (`<line>.json`, `t_start`). The audio alignment gives the reel time where source moment `t4k` is heard; face frame 0 then plays at that time minus the pre-roll (`t4k − t_start`). Never place frame 0 at the line's own start. Gate G26 checks every frame: source moment seen = source moment heard, within 1 frame. Lip-sync is proven by this calculation, not by measuring mouth movement (mouth-tracking measures were tried and are too noisy to trust).
- **Optional camera setting to suggest once (the setup itself never changes):** in the iPhone Camera settings, lock exposure and focus on his face before recording (tap and hold), so brightness and sharpness don't drift between lines.

### 5.8a The side stage: the empty space beside the creator always works (creator's rule, 10 Dec 2026)
In a face-cam shot the creator stands to one side; the empty side is a stage. On most face-cam lines a device appears there **on the exact word that names it, with its own sound**, lit by the same light as the set, layered in depth (some elements behind him, some in front at the edge), never covering his face or eyes. He may glance toward it; the device enters from the side he looks to.

| Device | When the line says… | Example (video 43) |
|---|---|---|
| **Count fan** | a number of people or things | "18 marshals": 18 gold medallions fan out in an arc beside and behind him, one tick each, the last one a hit |
| **Flip** | someone changes side | on "betrayed", one medallion in the arc turns red and drops, with a dark whoosh |
| **Portrait pop** | a name | Murat's character portrait slides in at shoulder height with a name plate and a soft impact |
| **Mini map** | a place or a route | a small floating war-table map beside him; the route draws as he says it |
| **Quote paper** | a real quote | an aged letter drifts in beside him, the key words glowing as he reads them |
| **Ticker** | time or money | a date or counter rolls beside his head ("100 days" counting) |
| **Then / now** | a consequence that lasts | a split frame beside him: Bernadotte in 1810 → today's Swedish royal crest |
| **Evidence wall** | a callback | photos from earlier pin onto the wall behind him and a red string links them |
| **Silhouettes** | a group or an enemy | dim figures of the named people step in behind him, out of focus |
| **Window to the scene** | a vivid moment | a framed window on the set behind him shows the moving scene he describes |
| **Big caption beside him** | a punch phrase | the impact caption on the empty side, half of its last letter tucked behind his shoulder (6.4) |

- One device per line (two only on a long line), each built to the channel design system, sounded and listed in `events.json`.
- At least 70% of face-cam lines carry a side-stage device (gate G16); the rest are the quiet, intimate lines that are stronger with nothing beside him.
- The devices are listed on the picture sheet next to their face-cam lines.

### 5.9 The finishing layer: what makes it feel premium and keeps them watching (creator's rule, 10 Dec 2026)
1. **The roadmap (first 30 s):** the story's betrayals appear as sealed envelopes on the evidence desk (one per betrayal, each with a shadowed face). The viewer knows how much is coming. Each act opens one envelope; a small tracker ("Betrayal 2 of 4") stays in the corner after each opening.
2. **The betrayal sting (channel signature):** every betrayal moment gets the same branded beat: a thin red crack runs across the frame, a 0.3 s desaturation, and the channel's fixed betrayal sound (chosen once, like the sonic logo). Viewers learn to feel it coming, like a series theme.
3. **Match cuts and designed transitions:** 4–6 per video, one at every act change. Shape to shape or action to action: a medallion on the map dissolves into the real face; a wax seal pressed becomes the red sun over the battlefield; Napoleon's hand on the war map cuts to his hand signing the abdication. Everything else is a clean hard cut on the beat, never a dissolve by default.
4. **Detail inserts:** 1–1.5 s macro shots between wider shots: a seal pressed, a quill nib, boots in snow, a trembling hand, a medal pulled off. Shot grammar per scene: wide (where) → medium (who) → close-up or insert (what it means).
5. **Sound with space:** every graphic and map sound is panned to where the element is on screen and moves with it; the next scene's ambience starts 0.5 s before its picture (J-cut); at the betrayal and the execution the sound becomes subjective (world muffled, a heartbeat or a high ring, then sound slams back on the cut).
6. **A colour script:** each act has its own temperature inside the palette (glory in warm gold, defeat in grey, betrayal in cold blue, the ending in a last warm light), so the viewer feels the story change even with the sound off.
7. **Cut rhythm follows the energy curve (7.5):** faster cuts in action and the trailer, slower in grief and reflection; the edit breathes with the music.
8. **Coming-up flashes:** at about 40% and 70% of the runtime, a 3–4 s glimpse of a later moment ("Before the end, one of them will face a firing squad.") to carry viewers over the middle dip.
9. **Myth vs fact, 1–2 per video:** a common belief appears with a MYTH stamp, crosses out, and the truth lands with a FACT stamp and a source (Napoleon "the short dictator": about 1.69 m, average for his time). Viewers love correcting others in the comments.
10. **Midpoint recap (8–10 s):** the scoreboard returns with a one-line "so far" so a viewer who joined late is never lost.
11. **The hidden clue:** one small detail planted on screen early (a face in the background, a letter on a desk) that pays off later; the pinned comment asks who spotted it.
- Every item obeys law 4: caused by the story, never added for its own sake. Each is listed on the picture sheet and checked by gate G17.

## 6. Channel design system (fixed, every video)

### 6.0 Motion language and layout (what makes graphics look expensive)
- **One easing everywhere:** fast in, slow settle (ease-out), 0.2–0.4 s. Nothing moves at a constant speed. No bounce, elastic, spin or wobble.
- Graphics leave faster than they arrive (0.15–0.2 s), and never with a sound.
- Motion blur on any move faster than 4 frames. Text never scales above 125%.
- **Safe margins:** no text or key element within 5% of any edge; everything aligns to the same left margin as the character intro (6.9).
- One accent at a time inside a graphic: it never shows two competing highlights (two yellow words, two red marks). The caption bar's active yellow word does not count.
- Every graphic is drawn at the master size or larger, with crisp edges: never a scaled-up, soft or pixelated element.

### 6.1 Colours
| Name | Hex | Use |
|---|---|---|
| White | #F6F7FA | All base text |
| Yellow | #FFD60A | The one keyword (Playfair Bold Italic), key values, the Big Number bar. (Thumbnails keep #FFE600.) |
| Red | #EB282D | Underlines under mono kickers and dates, betrayal marks, danger. **Never for text.** |
| Cyan | #5AD7FF | Rare: a number inside a sentence |
| Background | #07090D | Full-screen text moments (faint 30 px grid, only there) |
| Grey | #828A96 | SOURCE lines, units, small labels |
(Curiosity Unleashed locked palette, adopted 20 Dec 2026.)

White and yellow on dark have the strongest contrast; readability is what keeps viewers.

### 6.2 Fonts (only these six; Curiosity Unleashed locked set, creator 20 Dec 2026)
| Font | Use |
|---|---|
| **Inter Black** | Big numbers, Vs numbers, bold statements |
| **Instrument Serif Regular** | Story sentences, quotes, labels, character intros, card text |
| **Instrument Serif Italic** | Yellow keyword in Big Number titles; soft sub-lines and attributions |
| **Playfair Display Bold Italic** | The yellow keyword in story overlays and quotes, same size as the sentence, thin yellow underline |
| **JetBrains Mono ExtraBold** | Kickers: dates, places, chapter numbers, names on cards; white, wide tracking, red underline |
| **JetBrains Mono Medium** | Small labels, units, map labels, counters (digits don't jump), SOURCE lines |
All text: flat colour + soft drop shadow, no gradient, outline or extrusion; big text over a scene sits on a local feathered dark panel. Words rise from a mask one by one; the keyword lands last and its underline draws itself. Reference: Curiosity-Unleashed `assets/style_guide/STYLE_GUIDE.md`; L&B code `le2/cutext.py`. Documents and stamps inside a scene may still look like real paper (typed text on the paper itself); all overlay text uses the six fonts above.

**Installing and locking the fonts**
- All six are free OFL fonts from @fontsource (`npm pack @fontsource/inter @fontsource/instrument-serif @fontsource/playfair-display @fontsource/jetbrains-mono`, the `latin-*-normal/italic.woff` files): inter 900, instrument-serif 400 normal + italic, playfair-display 700 italic, jetbrains-mono 800 + 500.
- Save them into the engine zip on the Mac so every future video has them.
- **Hard check before any render:** the engine confirms all six files exist and load, and stops with an error if one is missing. Never let PIL or ffmpeg fall back silently to a default font.
- **No other font** may appear anywhere in a video (cards, maps, the end screen). Retired on 20 Dec 2026: Montserrat, Barlow, Cinzel, Special Elite, Space Grotesk, Bebas, Anton.

### 6.3 Subtitles: closed captions only (creator, 20 Dec 2026; replaces the old running caption bar below)
- No burned-in running subtitles. The full narration is uploaded as `captions.srt` (YouTube CC) so muted viewers can still read it.
- On screen, words appear only as big text moments (6.4) in the locked templates.
- The old bar rules below are kept for reference only and are not used.

#### (retired) Running caption bar
- **Shape:** a solid ink-black bar (88% opacity) across the **full width**, from the left edge to the right edge, at the very bottom, about 8% of the screen height. A 2 px yellow line along its top.
- **End caps:** a clean, slanted red block (#E0242F) at **each** end of the bar: about 3% of the frame width, slanted about 20° (both caps lean the same way), running the bar's full height. No text, logo or emblem in the bar. (The creator chose this over an "L&B" block, a wax seal, a dagger and a live act label, which made the bar too busy.)
- **Text:** **Barlow Condensed SemiBold**, white, centred, **always ONE line**, about 4.5% of the frame height, letter-spacing about +0.5 px. **Every word capitalised** ("Ney Answers: The Army Will Obey Its Generals").
  - 5–7 words per chunk, never more than about 38 characters. Long sentences roll through in several chunks.
  - The word being spoken lights up yellow.
- **When (approved by the creator):** the bar runs through the **whole video**, so muted and phone viewers can always follow the story. It hides **only** when the screen already shows the same words:

| On screen | Caption bar |
|---|---|
| Story shot (video clip or parallax) | **Shows** |
| Face-cam | **Shows** |
| Big caption (any type in 6.4a) | **Hidden** |
| Quote card, document card or source reveal (6.10) | **Hidden** (the screen shows the same words) |
| Archival frames (5.4a), the evidence board, the Connect-the-Dots finale, the Betrayal Index | **Shows** |
| Character intro | **Hidden** |
| End screen | **Hidden** |
| Map, comparison, relationship web, timeline, counter card | **Shows** (the narration adds more than the graphic) |

  - On graphics where the bar stays, everything inside them sits **above the bar**: comparison facts, map labels and pins, timeline dates, web names. Nothing may overlap the bottom 8% of the frame.
  - The bar is on screen about 75–80% of the video.
- Chunks fade in and out over 0.12 s. **No sound** on caption-bar chunks: the bar is a reading aid, not an event, and a tick every 2 s would compete with the voice and weaken the real impacts (approved by the creator). This and the silent exits of graphics (6.0) are the only deliberate exceptions to "nothing on screen is silent".

### 6.4 Big text moments (Curiosity Unleashed templates)
- **Position:** the template's own place: Story Overlay low-centre inside a thin letterbox; Big Number, Quote and Vs centred on the faint grid; labels beside their target. Never over a face or the key subject.
- **Text:** sentence case in Instrument Serif with one yellow Playfair Bold Italic keyword (thin yellow underline); numbers in Inter Black; dates and places as a JetBrains Mono ExtraBold kicker with a red underline. 1–2 lines.
- **Stand-out:** a soft drop shadow on all text plus a feathered, blurred dark panel only around the text (no box, no outline, no extrusion).
- **Always on top:** never behind a person, the face-cam body or any other graphic.
- **Motion:** by type, as in 6.4a (punch phrases build word by word).
- The running bar hides while it shows. Never on top of a card, map, comparison or character intro.
- Spell every name exactly as the script has it.

### 6.4a Big caption types, frequency and the impact build-up (approved by the creator)
Big captions are an **engagement tool used regularly**, styled like a Netflix documentary or a Hollywood trailer: sleek, elegant, cinematic.

**Frequency**
- **About one big text moment every 7 seconds** (roughly 60–70 in a 7.5-minute video), at least 3 s apart (creator's rule, 10 Dec 2026: more impact captions).
- Explainers count: if a card, map, counter card or character intro is on screen, that 7-second slot is already filled.
- **No hard word limit:** as long as the punch needs, but it must fit **2 lines** in the fixed slot (about 8 words at most).

**The five types (each has its own style and sound)**
| Type | Script mark | When | Style | Animation |
|---|---|---|---|---|
| **Punch phrase** (the main one) | `CAP: THEY DID NOT MOVE` | Impact lines, reveals, turns | Story Overlay: Instrument Serif sentence, the key word in yellow Playfair Bold Italic with underline | **Word-by-word impact build-up** (below), words rising from a mask |
| **Rolling number** | `NUM: 60,000 \| MEN` | Any number (men, horses, years, money) | Big Number template: Inter Black digits (white, or yellow for the shock number), unit in JetBrains Mono Medium with wide tracking, yellow bar | Digits roll from 0 to the number in 0.8–1.2 s, landing exactly on the spoken number; the sound stops when the count stops |
| **Date** | `DATE: 7 DECEMBER 1815` | A date that matters to the story | JetBrains Mono ExtraBold kicker, white, wide tracking, red underline | Rises in, then the underline draws itself |
| **Quote fragment** | `CAPQUOTE: "THE ARMY WILL OBEY ITS GENERALS"` | A short real quote | Quote template: yellow Playfair quote mark, Instrument Serif line with the key word in yellow Playfair, mono attribution with red underline | Words rise one by one; attribution last |
| **Name** | `NAME: THE TREATY OF FONTAINEBLEAU` | A name that matters but gets no character intro | JetBrains Mono ExtraBold kicker + Instrument Serif description (Label template) | Rises in, underline draws |

**Never** a big caption with the name of a character who already had a character intro (6.9), at any point in the video. The full-screen **counter card** (6.6) is kept only for 1–2 huge statistics per video; everyday numbers use the rolling number caption.

**The impact build-up (punch phrases)**
The words appear one by one, each exactly on its spoken word, and the **last (key) word lands hardest**:
| Word | Visual | Sound |
|---|---|---|
| Lead words ("THEY", "DID", "NOT") | Each appears at 100% scale with a quick 105%→100% settle; white | A short, tight **tick-hit** (dry, low-mid, about 0.15 s), each one slightly louder than the last |
| Key word ("MOVE") | Slams in from 125% to 100% in 0.12 s, yellow, with a tiny 2-frame camera shake and a brief light flare on the letters | A **big cinematic impact**: a deep boom hit with sub-drop and a short reverb tail (about 1.5 s); for betrayal or death words, add a metallic scrape or dark whoosh into it |
- Under the lead words, a short **tension riser** (0.5–1 s) builds into the key word and stops dead on it.
- One key word per caption. If the phrase is a single word, it gets the full key-word treatment.
- The caption then holds until the phrase is spoken plus 0.5 s, and fades out over 0.2 s (no sound on exit).

**Variety:** never the same caption type three times in a row; mix punch phrases, numbers, dates and quotes.

**Impact tiers (so 40 captions never feel like 40 explosions)**
| Tier | How many | Treatment |
|---|---|---|
| **A, the big ones** | 8–10 per video: the hook, each act turn, the twist, the betrayal, the last dot of the finale | The full build-up: riser, boom with sub-drop, 2-frame shake, flare |
| **B, standard** | Most punch phrases | Tick-hits and a shorter, medium hit on the key word; no shake, no flare |
| **C, light** | Numbers, dates, names, and anything in a quiet or grieving passage | Its own type sound (6.4b) at a low level; in grief, a soft low note instead of a hit |
- The tier follows the music energy map (7.5): a tier-A impact never lands in a section rated under 6.
- Never two tier-A captions within 25 s.

### 6.4b Caption SFX palette: what is allowed and what is banned
Decided up front so weak or cheap sounds never get in. All from the engine's sound library or Epidemic Sound, cinematic trailer quality only.

**Allowed**
| Use | Sound character | Epidemic search terms |
|---|---|---|
| Lead-word tick-hits | Short, dry, tight cinematic hits, low-mid, no long tail | "cinematic tick hit", "trailer short hit", "tight impact" |
| Key-word impact | Deep trailer boom with sub-drop and reverb tail | "trailer boom", "cinematic impact sub drop", "epic hit" |
| Betrayal and death accent | Metallic scrape, dark whoosh or bass drop layered on the impact | "dark impact metal", "horror hit", "bass drop dark" |
| Tension riser | Short reversed swell or tension riser, 0.5–1 s | "trailer riser short", "reverse swell", "tension riser" |
| Rolling number | Mechanical counter or slot ticking, then a boom on landing | "counter ticking", "mechanical counter", plus a trailer boom |
| Date typing | Old typewriter keys plus a bell or carriage click | "vintage typewriter", "typewriter bell" |
| Quote / name | Soft air whoosh plus a low cinematic hit | "soft whoosh cinematic", "low hit" |

**Banned (never use)**
- Cartoon or comedy sounds: boings, pops with pitch bends, slide whistles, "ding" notification sounds.
- Game or UI sounds: coins, power-ups, 8-bit, phone clicks, keyboard clicks for captions (typing sounds are only for dates and documents).
- Cheap EDM or meme hits: vine boom, airhorns, record scratches, "bruh".
- Thin or tinny whooshes, any sound with audible clipping or a cut-off tail.
- The same identical impact sample on every caption: rotate 3–4 variants of each sound so it never feels repetitive.

**Levels:** lead-word ticks about 8 dB under the voice; the key-word impact about 2 dB under the voice when he is speaking, full in a pause; the riser about 12 dB under the voice.

### 6.5 Fixed positions
| Element | Position | Style |
|---|---|---|
| Location and date stamp | Top-left | Special Elite, white, "PARIS · 4 APRIL 1814", a red underline drawing in, typing sound |
| Character intro | On the side away from the character's face | Section 6.9 (not a small lower third) |
| SOURCE line | Bottom-right, small | Steel grey, on real archival only |
| Big caption | Lower centre | Section 6.4 |
| Caption bar | Full-width bottom | Section 6.3 |

### 6.6 Cards
- **Cards without faces** (quote, document, counter, timeline, location) sit over blurred, darkened, slowly moving footage of the current scene.
- **Cards with faces** (comparison, web with portraits) use a **still** background (a blurred dark still or a dark paper texture); moving footage behind faces makes them seem to float.

| Card | Look | Animation and sound |
|---|---|---|
| **Quote** | Playfair Italic, white; the key word yellow; the source in small Montserrat, grey | Typed line by line with the voice; typing, then a hit on the highlight |
| **Document** | Aged paper, Special Elite text, a yellow highlighter | Paper slide, typing, highlighter swipe, stamp |
| **Counter** | A huge Montserrat Black number in yellow, the label in white | Rolls up with a ticking counter, then a boom and a hit |
| **Comparison (VS)** | Split screen on a still background, a red divider, portraits on top, names (Cinzel) and facts at the **bottom** | Halves slam in; rows pop one by one with the voice; slam, then pops |
| **Web** | Portraits on a still background, yellow links that turn red and snap when someone betrays | Nodes pop and links draw, in step with the voice |
| **Timeline** | A yellow line with red dots and Special Elite dates | Dots pop left to right with the voice |

### 6.7 Maps: the living campaign map (creator's standard, 10 Dec 2026)
Every line about armies moving, a route, a battle, or where places sit relative to each other is a map, never a clip or still. In each video the maps are **one map that returns and grows**: the same base, camera style and markers every time, building toward the finale.

**Base and camera**
- Dark satellite/relief base (July Blue Marble, no snow), thin borders, countries tinted softly by side.
- A slow fly-in from wide to close; the camera follows the moving medallion slightly. Consecutive map lines are one continuous camera move, not separate cuts.
- **Map length follows the narration (creator's rule, 10 Dec 2026):** no fixed cap, but a map is on screen only while the words are about movement, places or battles. The moment the narration turns to people, feelings or consequences, cut to the scene, and return to the map when the geography returns. Never park 12–15 s on one map while the story has moved on.
- A map line may open on its story still for about 1.5 s and pull up into the map.
- A date ticker top-left rolls forward as time passes (1812 → 1813 → 1814).

**Character medallions (who is moving)**
- Each main character on the map is a round medallion: their approved character-sheet face in a thin rim, a small name plate under it (Montserrat SemiBold, capitals).
- Rim colours come from the video's palette: the main figure's side (for example gold), the enemy (cold blue), betrayal (red).
- The medallion glides along the route with a soft trail. Defeat dims the rim; exile shrinks the medallion to a dot; a comeback brightens it again.
- **Betrayal on the map:** the betrayer's medallion slides across to the enemy side and its rim turns red, on the exact word, in the same beat as the evidence-board string turning red. By the end the main figure's medallion is visibly left alone.
- Living people (section 0): a name plate or silhouette medallion, never a photoreal AI face.

**Armies**
- Columns of small regiment markers flowing along the arrow, in the side's colour, like a war-room table. Never cartoon soldiers.
- **Numbers on a map are always a rolling counter (creator's rule, 10 Dec 2026):** on the spoken number (or the word that implies it), the map and every medallion dim to about half; a huge Montserrat Black yellow number rolls up from zero in the centre (about 1 s, ticking sound), with its qualifier above ("ABOUT") and its unit below ("MEN"); it holds a beat, then shrinks and flies to the army or person it belongs to and becomes that column's small tag (whoosh, then pop on landing); the map returns to full brightness. The tag then travels with the column. Losses show by thinning the column on the return.

**Battles**
- At the exact battle spot: a few quick muzzle flashes, a slow smoke plume drifting across the map, a faint shockwave ring, with real distant cannon and musket sound on the beat.
- Restrained and real-looking: no cartoon explosions. These flashes do not count toward the white-flash cap and never fill the frame.
- The decisive battle gets the largest version, then the smoke clears to show the losing side broken.

**Betrayal scars and the finale**
- Each betrayal leaves a soft red pulse at its location, so the map slowly fills with red scars.
- In the Connect-the-Dots finale (3.11) the camera may pull all the way out and the scars connect: the map becomes part of the ending.

**Labels and pins**
- At most 3 pins per shot, each dropping on the word that names it, labels in Montserrat SemiBold on small ink tags; labels never overlap and stay above the caption bar.
- Every arrow, medallion move, pin, label and battle has its own sound (7.6).

### 6.9 Character intro (replaces the ID card)
A cinematic introduction, as in Netflix documentaries, never a small TV-news lower third.

**When**
- Only the **first appearance** of each main character. At most 5 per video, so each one feels like an event.
- The script marks it on the line where the character first appears: `ID: MICHEL NEY · Marshal of France · 1769–1815 · hook: "The bravest of the brave"`. For a group member, add the number: `ID 3/4 · NAPOLEON'S MARSHALS · MICHEL NEY · …`.
- The clip under it must be a clear shot of that person (face visible, alone or clearly the subject). Never introduce a name over a crowd, a battle or another person.

**The moment**
- The intro always sits on a sharp 4K portrait still of the character (5.3b), in full rich colour, with a gentle push-in (about 4% over the hold) and soft parallax. No slow-motion of a video clip and no colour drain (creator's choice, 9 Dec 2026).
- The side of the frame opposite the character's face darkens with a soft horizontal fade: about 88% dark at the edge, fading to 0 at about 58% of the width. No box.
- **Side:** detect the face; the text goes on the side with more empty space and never covers the face. This is the only element allowed to switch sides.

**Text (top to bottom, left-aligned on the dark side, starting about 7% from the edge, vertically centred)**
1. **Top line:**
   - single character: the hook phrase in Montserrat SemiBold, yellow #FFE600, capitals, letter-spaced ("THE BRAVEST OF THE BRAVE"), about 2.5% of the frame height;
   - group member: the counter instead, in Special Elite, yellow: **"03 / 04 · NAPOLEON'S MARSHALS"**. Two-digit numbers, a slash, the total, a dot, the group name.
2. **Name:** Cinzel Bold, white, capitals, very large: about 11% of the frame height per line, on 1–2 lines (first name over surname).
3. **Red line:** 2–3 px, #E0242F, about 7% of the frame width, drawn in left to right.
4. **Role line:** Montserrat SemiBold, white, about 3% of the frame height: role · years ("Marshal of France · 1769–1815").
5. **Group member only:** the hook phrase moves here, under the role line, in yellow italics, smaller.

**Roster strip (group members only)**
- Top-right corner, during each group intro: a row of small round portraits (real portraits if they exist, otherwise silhouettes), one per member, in the group's order.
- Members already introduced: lit, full colour. The current member: a 2 px yellow ring. Members still to come: dark grey.
- The strip fades in with the intro and out with it.

**Animation and timing**
- 0.0 s: the cut to the portrait and the darkening of the text side begin (0.3 s ease).
- 0.2 s: the top line types in.
- 0.4 s: the name rises 20 px and fades in (0.25 s). The deep hit lands here.
- 0.7 s: the red line draws (0.3 s).
- 0.9 s: the role line types in.
- Hold until 4.5 s in total (5 s for a group member), then everything fades (0.3 s) and the story continues on the next line.

**Sound:** a whoosh at 0.0 s, a deep hit plus a sub-drop at the name, typing on the top and role lines, a soft counter tick on the counter.

**Other text:** the caption bar and big captions hide during the intro.

**Groups (3 or more people of the same kind: the marshals, the Cambridge Five, the conspirators)**
- The script defines the group and its order once, at the top of the script: `GROUP: NAPOLEON'S MARSHALS = 1 Bernadotte, 2 Murat, 3 Ney, 4 Marmont`.
- Members are introduced in that order, with the counter and the roster strip.
- The **web** card later uses the same order and portraits; the links turn red and snap as each betrays.
- The **"what became of them" timeline** at the end uses the same numbers and order, so the set opens and closes the same way.
- Never number single characters or people from different groups.

**Checks:** names spelled exactly as in the script, the counter matches the group list, the face is never covered, no more than 5 intros, each on a clear shot of that person.

### 6.9a Vintage portrait card: the real face (creator's rule, 11 Dec 2026)
When a real portrait, painting or photo of a character exists, the viewer meets the real person too.
- **Find it in research (step 2):** Wikimedia Commons, museums, national archives. The identity is confirmed by two sources (museum label, catalogue or encyclopedia); never a portrait of the wrong person or a lookalike. Living or recently dead people follow the real-people rule (section 0).
- **The card:** a cabinet card or carte de visite on the evidence desk (5.4a): cream card with a thin gold edge and soft corners, the portrait restored, clean and sharp (vintage feel from the card, never from degrading the image), the name in Cinzel, years and role in Montserrat, and a small line "Portrait by [artist], [year]" or "Photograph, [year]". SOURCE line bottom-right.
- **Motion and sound:** the card drops onto the desk with photo-paper foley and a soft low hit, a slow push, a lamp glint across it; 2–3 s.
- **Where:** right after a main character's AI intro (6.9), "the real Michel Ney" (once per character); in the side stage beside the creator when he names that person; in the Connect-the-Dots finale and the "what became of them" moment, where the real faces line up.
- Colourised only if labelled "COLOURISED". Gate G24.

### 6.8 End screen (every video, 15 s; layout and size as in X05)
- **The ending, in order (creator's choice: both videos named, kept short):**
  1. the Betrayal Index verdict (6.11);
  2. the comment question, about 4 s;
  3. the tease: on the word "Next…", the upcoming story's real portrait slides in with NEXT STORY and its name (Cinzel), in one line of 10 words or fewer;
  4. the pointer: as the end board comes up, the creator's last line names the watchable video in the left box ("…and while you wait, the story of Kim Philby is on your screen now.").
- **The end board, 10 s from "Subscribe":**
  - dark footage;
  - LEGENDS & BETRAYALS (Cinzel) at the top;
  - a **video box on the left** (next video);
  - a **Subscribe circle in the centre** (red ring);
  - a **video box on the right** (best for viewer);
  - one line at the bottom: "New Betrayals Every Week".
- The video boxes are sized and placed to match YouTube's end-screen elements.
- **Links that work on day one:** the left box links to a video that is already public (the closest story in the same cluster), and the creator's last line points to it by name. The right box is YouTube's "Best for viewer". When the teased next story goes public, the back-link pass (package skill) points this end screen to it.
- The tease names the story and, once its calendar slot is locked, its day ("Thursday"), so viewers know when to come back. A bank video names no story and no day: its tease is general ("More betrayals are coming this week"), because nobody knows when it will be published.
- The story's last line runs into the board: no goodbye and no music ending before it (3.2b).
- The caption bar and big captions are hidden. Sounds: whoosh, hit, boom and ping.

---

### 6.10 Source reveal (approved by the creator)
Used whenever the narration cites a newspaper, report, research paper, declassified file, book or letter, **2–4 times per video**.
- **Background:** the current scene, blurred and darkened, still moving slowly.
- **Entrance,** realistic: a newspaper unfolds; a report slides in and tilts toward the camera in 3D; a book page turns; a letter is laid down. Real-paper look: soft shadow, slight curl, the paper's own fine texture (never film grain).
- **Look by type:**
  - newspaper: aged newsprint, masthead, date, headline, columns;
  - research paper: clean journal layout, title, authors, abstract;
  - government or intelligence report: typed page, "TOP SECRET" / "CLASSIFIED" stamps, redaction bars;
  - book: a page with a chapter heading;
  - letter: handwriting or typewriter text.
- **Text:** the headline and highlighted passage are **the real wording from the source**. The rest of the page is soft and out of focus, so it looks like a full article without inventing readable text. If a public original scan exists, use it.
- **The highlight:** as the key phrase is spoken, a yellow highlighter sweeps across exactly those words; the camera pushes in toward them and the rest of the page dims slightly.
- **Source line** at the bottom: "THE TIMES · 4 APRIL 1814" (Special Elite, grey).
- **Sound:** paper unfold or slide, a soft rustle, the highlighter stroke, then a low cinematic hit as the highlight completes.
- **Caption bar:** hidden during it (the page shows the words).
- **Script mark:** `SOURCE: newspaper | The Times | 4 April 1814 | headline: "…" | highlight: "…"`.
- **Honesty rule:** never invent an article and present it as real; the headline and highlighted words must exist in the source.
- **Length:** until the highlighted passage is read, plus 1 s (usually 5–7 s).

### 6.11 The Betrayal Index (signature closing segment, approved by the creator)
The segment viewers come back for: every story's betrayer is ranked on the channel's all-time board. It also ties the channel's videos to each other.
- **When:** 8–10 s, right after the Connect-the-Dots finale (3.11) and before the comment question.
- **The wall:** a dark wall of numbered portraits (real portraits or character-sheet faces), names in Cinzel, rank numbers in yellow Montserrat Black. The new entry slams into its rank and the others slide down one place.
- **The score:** three marks out of 10, shown as three short bars: how deep the trust was, how much was destroyed, how cold the act was. They are judged from the facts in the script, written in the script, and kept consistent with earlier videos in `L&B/Claude Work/betrayal-index.md` (the full board, updated after every video).
- **The line:** the creator gives the rank and one comparison with an earlier video ("colder than Marmont, but he never had to look his victim in the eye"), on camera beside the wall (5.8) or in voiceover. It is said as his verdict, never as fact, and the comment question asks whether viewers agree.
- **Living people** go on the board only when the betrayal is established by a court or an official finding, and the source is named.
- **Sound:** a wall whoosh, a tick per sliding portrait, a heavy slam and a low boom on the new entry.
- **Ranking rule:** the total of the three marks (out of 30) decides the rank. A tie goes to the colder act, then to the newer video. One entry per video: the central betrayer named in the story engine (3.6).
- **The wall shows** the top 5 and the new entry's two neighbours, never the whole list.
- **Starting the board (creator's choice, 9 Dec 2026):** before the pilot, score the betrayer of every published video from its script and write the list in `betrayal-index.md`. The creator approves that list once. After that, every new video adds one entry.
- **Script mark:** `INDEX: trust 9 · loss 7 · cold 8 = 24 → #3 | compare: Marmont (#5)`.

### 6.12 Small fixed elements (exact specs)
| Element | Look | Motion and timing | Sound |
|---|---|---|---|
| **Title** | The story's short name, 2–4 words (not the SEO title), Cinzel Bold, white with one key word yellow, centred, about 14% of the frame height, over the last montage frame darkened 60%. Under it, in Special Elite, grey: place · year | Slams from 115% to 100% in 0.15 s on the montage's final hit; holds 2 s at most; hard cut to Act 1's establishing shot | The montage's final impact plus the channel's sonic logo |
| **Location stamp** | Top-left, Special Elite, white capitals: PLACE · DATE, with a red underline | Types in over 0.6 s on the first frame of the new place; the underline draws in 0.3 s; 3 s on screen in total; fades in 0.2 s | Typing, soft riser |
| **SOURCE line** | Bottom-right, above the caption bar, Montserrat SemiBold, steel grey, about 1.8% of the frame height: SOURCE: NAME | Fades in and out with its image | None: it is a label, not an event |
| **Subscribe element** | Lower right, above the caption bar: a red pill (#E0242F) with SUBSCRIBE in white Montserrat SemiBold and the channel's round avatar on its left, about 4% of the frame height | Slides in from the right in 0.3 s on the word "subscribe"; one pulse (100% → 106% → 100%); holds 2.5 s; leaves in 0.2 s | A soft low hit with a short rising tone |
| **Evidence board** | A dark corkboard on the evidence desk, lit by the desk lamp. At most 6 pinned portraits (white-bordered prints, names in Cinzel on paper tags), the central figure in the middle and larger. Strings: yellow for trust, red for betrayal, grey dashed for suspicion | Each visit: a slow push toward the part that changes; the new portrait pins in, or the string draws, in 0.5 s on the word that names it | A pin tap or pop per portrait, a draw sound per string |
| **Dot** | A small numbered paper tag (Special Elite, 1–4) pinned beside the object or name it marks. Unlit dots are grey; lit dots are yellow with a soft glow | In the finale each dot lights on its phrase, with a 1 s flash of its scene in a white-bordered print beside it | A rising note per dot |
| **Key object beside the creator** | The story's object (3.8) as a sharp cut-out with a contact shadow, on the desk of the home set or at chest height beside him, lit from the same side as his key light | Already there when he appears, or slides in over 0.3 s on the word that names it; a slow 2% drift | Its own foley (paper, metal, glass) |

## 7. Sound design (every slot, none missed)

The SFX approach of video 43's final version was approved as perfect: keep it.

### 7.1 Layers
1. **Voice:** Adobe-enhanced, always on top.
2. **Music:** Epidemic Sound, scored to the picture as in 7.5 (palette, motifs, energy map, silence before reveals).
3. **Ambience bed** under every clip, by scene: palace fire and clock, wind and snow, battle, rain, crowd, sea.
4. **Foley** on every action in a clip: horses, cannon, volleys, swords, shouting, cheering, glass, doors, paper, quill, drums, footsteps.
5. **Graphic SFX** on every visual event (7.2).
6. **Air:** a faint continuous room tone under the whole video, so cuts between sources and deliberate silences never fall to dead digital silence.
7. **Smooth joins:** ambience beds cross-fade over 0.3–0.5 s or pre-lap the next scene; a bed starts or stops hard only on a deliberate shock cut.

### 7.2 Event → sound
| Event | Sound (lands on the frame) |
|---|---|
| Scene change | Swish or whoosh |
| Face-cam angle change | Soft swish |
| Big caption | Per 6.4a/6.4b: tick-hits on lead words, a riser, then a big cinematic impact on the key word; rolling numbers tick then boom; dates type then bell; quotes and names a soft whoosh plus low hit |
| Caption bar chunk | **No sound** (deliberate exception, 6.3) |
| Typed text | Typing for its whole length |
| Counter | Ticking counter, then a boom and a hit |
| Character intro | Whoosh, deep hit plus sub-drop on the name, typing on the lines, counter tick for group members |
| Quote | Typing per line, hit on the highlight |
| Document | Paper slide, typing, highlighter, stamp |
| Comparison | Slam and hit, then a pop per row |
| Web / timeline | Pop per node, whoosh per link |
| Map | Whoosh in, travel drone, a ping and pop per pin, typing per label; soft marching rumble under moving columns; a glide whoosh per medallion move; a low sting when a betrayer's rim turns red; distant cannon and musket fire under battle flashes |
| Location stamp | Typing, plus a soft riser |
| Flash / shake | Boom or impact |
| End screen | Whoosh, hit on the name, boom and ping on Subscribe |
| Evidence board / Connect the Dots | A pop per portrait, a draw sound per link, a rising note per dot, silence, then the impact on the last dot |
| Betrayal Index | Wall whoosh, a tick per sliding portrait, a heavy slam and a low boom on the new entry |
| Subscribe moment | A soft low hit with a short rising tone (never a UI click) |
| Act change | A riser into a deep impact and a whoosh on the cut; the new act's ambience starts 0.5 s before its picture |
| Clip to clip inside a scene | A soft swish, or the next shot's ambience pre-lapped; never a silent jump |
| Every element of a device (each coin, string, stamp, label, arrow, medallion flip) | Its own sound, panned to where it is on screen |
| Vintage portrait card | Photo-paper drop, soft slide, low hit |

### 7.3 Levels
- Music about 20 dB under the voice at one steady level. It rises only in the planned breathing pauses, never in the small gaps between words or sentences.
- **7.3a SFX level windows (creator's rule, 11 Dec 2026: some SFX too low, background textures like coins too loud), measured for every sound in code after the mix (gate G21), as the sound's short-term peak against the voice's average speech peak:**

| Category | Window |
|---|---|
| Impacts: big-caption hits, stamps, slams, act-change hits | −2 to −4 dB |
| In-scene foley: door, splash, gavel, hooves, volley | −5 to −8 dB |
| Device element sounds: pops, ticks, swishes, paper, typing | −6 to −9 dB |
| Transitions: scene-change swish, act-change whoosh | −8 to −11 dB, never quieter than −12 (they must be heard on a phone) |
| Beds and repeated textures: crowd, coins, bells, wind, rain | −16 to −20 dB under speech, −10 to −12 in gaps; a repeated texture never more than 3 hits in a row |

- The same measurement runs on a phone-band copy (200 Hz–8 kHz); a sound below its window is raised, above it lowered, then G21 runs again.
- **Over speech, quieter windows (creator's rule, 11 Dec 2026: SFX hid the voice in places).** A sound counts as over speech when words are spoken within 0.7 s after it starts. Then its window is: impacts −9 to −11 dB, foley −12 to −15, device elements −13 to −16, transitions −14 to −17. The windows above are for gaps between sentences only. Hits landing on the same frame (within 0.12 s) share one level: each extra one drops 6 dB.
- **Tails duck under the voice:** after a sound's first 0.12 s (its hit), its tail drops 12 dB while the voice speaks, so a long braam, riser or whoosh never rolls on over the next sentence.
- **7.3b Voice guard (creator's rule, 11 Dec 2026), applied last, to the whole SFX bus and to the music separately:** while a word is spoken, the bus is held at least 12 dB under the voice (40 ms RMS, 20 ms look-ahead, instant attack, 150 ms release). Between words and sentences it is untouched, so hits keep their punch in the gaps. Music sits 2 dB lower against the voice than in video 43 v4.
- The voice is at least 10 dB above everything in at least 95% of words, and never under 6 dB (gate G25, measured on words only).
- Final: −14 LUFS integrated, true peak −1 dB.
- **Phone check, automatic (most viewers listen on a phone speaker):**
  - folded to mono, the voice level changes by less than 1.5 dB and nothing important disappears;
  - on a copy band-limited to 200 Hz–8 kHz, every word is still at least 8 dB above the bed and every impact is still heard, so impacts need mid-range body and a click, not only sub-bass;
  - voice chain: high-pass at 80 Hz, gentle de-ess, and no line more than 2 dB louder or quieter than the average.

### 7.4 Coverage audit (before delivery)
List every scene change, angle change, big caption word, card element, pin, character intro, stamp, end-screen beat and every planned clip action (5.3c); caption-bar chunks are excluded on purpose. Each needs a sound within 0.16 s. The list is `events.json` (the rules gate), including every action seen inside every clip and still and every rolling counter. Each sound must belong to the shot it plays over (gate G7). Fill every gap and report "N events, N filled, 0 silent".

### 7.5 Music: scored like a film (approved by the creator, point 9)
Music is scored to the picture, never laid on as wall-to-wall stock tracks. Source: Epidemic Sound (stems + its length-edit tool) so every track fits its scene exactly.
1. **Instrument palette per video:** one palette fitting the story (e.g. Russian choir + low strings for Rasputin; military snare + brass for Napoleon). Every track in the video comes from that palette, so the score feels made for the story.
2. **Leitmotifs:** each main character gets a short signature (a cello phrase for the hero, a cold piano figure for the betrayer). The betrayer's motif plays softly under his early, innocent-looking appearances; at the betrayal the two motifs clash. The hero's motif returns softly under the end screen.
3. **Energy map first:** before the edit, write an intensity curve (1–10) for every minute in the scene plan: cold open and trailer 7–9, setup never below 5 (curious and tense, not sad), steady climb, 10 at the betrayal, a short emotional island, then the ending rises to 8–9 (7.5a). Choose tracks to fit the curve; no two neighbouring sections sit at the same level.
4. **Cut to picture:** the track tempo matches the editing pace; every reveal, card, big-caption impact and act change lands exactly on a beat or downbeat (check in code against the beat grid).
5. **Silence as a weapon:** music covers about 70–80% of the runtime, not all of it. Before every big reveal the music drops out for 1–2 s, leaving a low drone or nothing, while the voice finishes its lead-in; voice and music are silent together for under 1 s (the `[BEAT]`), then the hit.
6. **Reset every 60–90 s:** each re-hook gets a musical shift (new layer, key change, drop or sting) to fight mid-video drop-off.
7. **Pre-lap and buttons:** the next act's music starts 1–2 s before the cut. Sections never fade out; they end on a button (final hit) or a hard cut.
8. **Sound design = score:** hits, booms, whooshes, risers and ticking are chosen in the music's key and tempo so SFX and music read as one score.
9. **Voice on top:** music keeps one steady low level under the story and swells only in the planned breathing pauses; verify with the levels in 7.3 (no listening by the creator).
10. **Ending:** the finale adds one layer per dot, drops to silence before the last dot and hits on it (3.11); a held low note sits under the Betrayal Index; then the hero's motif enters softly under the comment question and carries through the tease and the end screen. No final chord and no fade before the board (3.2b).
### 7.5a Cinematic, dramatic, never draggy (creator's rule, 10 Dec 2026)
Video 43's music was too sad at the start and the end; only the marching section held attention, because it had a driving pulse. So:
- **The default mood is momentum:** tension, intrigue, power, danger, urgency. Sadness is a spice, not the base.
- **A pulse under almost everything:** at least 70% of the music time has a rhythmic engine: string ostinato, war drums and snare, low staccato brass, a ticking clock, a pulsing synth bass under orchestra (the hybrid trailer sound of Hans Zimmer, The Crown, Chernobyl, LEMMiNO).
- **The start grabs:** the first 60 s sit at energy 7–9: a braam or sub hit on frame 1, a tension ostinato under the cold open, a building trailer cue with drums and a hard stop before the title slam. Never a slow sad piano at the start.
- **The ending rises, it doesn't mourn:** the finale and the Betrayal Index use an epic, defiant or haunting build (energy 8–9) that peaks on the last dot; the hero's motif returns over the end screen with strength, not grief, so viewers leave on a high and click the next video.
- **Emotional islands:** at most 2 per video (a death, a farewell), each at most 30 s, then the pulse comes back on the next sentence with a hit.
- **Match the scene:** marches and campaigns get war drums and brass (the march in video 43 is the model); plotting gets low strings and a ticking pulse; betrayal gets dark braams, dissonant strings and a sub-drop; escape and comeback get a rising, galloping rhythm; trials and executions get a solo snare and held tension, not weeping strings.
- **Choosing tracks:** search Epidemic Sound by mood and genre (epic, suspense, action, dramatic, trailer, hybrid orchestral), 90–140 BPM, and reject tracks tagged sad, melancholic or sentimental except for an island. Measure every candidate in code (loudness curve, onset density, tempo) and log its energy score in the cue sheet; a track that measures under the section's planned energy is replaced.
- **Cut, don't loop:** each cue is edited to its exact length with Epidemic's length editor and stems, with its climax placed on the planned hit point. Never loop a track, never crossfade two full mixes as a lazy join, and never reuse a track except a leitmotif callback.
- **Keep the dynamics:** never level-flatten the music; builds must actually build. It is ducked only under the voice (7.3).
- **Cinematic sweeteners on top of the score:** braams on reveals, risers into hits, reversed swells into cuts, choir swells at the betrayal, timpani or taiko on act turns, all in the cue's key and tempo.
- **More cues, shorter:** 8–12 cues in an 8-minute video, each 40–90 s, every change landing on a cut, a reveal or an act turn.
- The music plan (one line per section: mood, energy, instruments) is listed on the picture sheet.

Output in the scene plan: palette, motif list, the energy curve, and each track with its in/out time, hit points and pre-laps. QA: report music coverage %, number of resets, and hits on beat.

---

## 7.9 THE TEMPLATE: Video 45 (Che Guevara) style, approved by the creator 21 Dec 2026
Every new video copies video 45 v6 (engine `/home/claude/le2` + `/home/claude/v45/plan45.py`, `make45.py`, `ann45.py`). If anything earlier in this skill conflicts, this section wins. The only addition is 7.9.6.
1. **Music and voice:** the same scored music approach as v45. Real-person character lines (e.g. Che's voice) play over a music bed that rises under them; music ducks under narration.
2. **Parallax v2 (`le2/parallax.py`):** a rigid solid cut-out of the character over a **clean background plate**. Never warp landscapes, hands or faces.
   - Plates are made in the creator's main Flow (Browser 1, Nano Banana 2.1, 0 credits) with this prompt: "Edit the reference image: remove every person completely and show the empty background behind them, naturally continued. Keep the exact same scene, framing, camera angle, lighting, colours and every other detail identical. Photorealistic, no text."
   - Match the plates to their stills, ECC-align them, colour-match them, and blend them only inside the dilated subject area (`v45/installpl.py`).
   - Reject any plate that Flow reframed; that scene keeps the solid cut-out.
   - Use a different camera move on each scene (dolly in/out, truck left/right, crane up/down, rack focus, diagonal push), and a dolly zoom only on dramatic beats. No rotation.
3. **On-image graphics (`le2/annot.py`, spec per video in `annNN.py`):** 1–2 marks per image, on the 30–50 lines where a mark makes the meaning clearer. Each lands on its exact spoken word, follows the parallax plate, and has its own sound (pen scratch for circles, a pop for glows, a whoosh for arrows, a stamp thud, a paper rip).
   - **Colour-coded glow + name tag:** red for the hero's side, cyan for the opposing side/army, orange for a split-off group, yellow for informers/witnesses. Keep the colours the same all video.
   - **Hand-drawn circle + label** on the key person or object.
   - **Arrows** for who points, moves or reports.
   - **Dotted paths** for marches and wanderings.
   - **Evidence stamps** on clue beats.
   - **Focus:** the rest of the frame goes grey.
   - **Paper tear** when something splits or falls apart.
   - **Counters** for numbers.
   - Coordinates are 0–1 of the still. Check every mark on a test frame before rendering (the subject's real position, not a guess from a thumbnail). If the cut-out mask is unreliable (dark silhouettes, figures that touch), use a circle instead of a glow.
4. **Kept from v45:**
   - face key and cuts (pause-based, ASR-verified);
   - text behind the presenter;
   - 2-line face-cam captions on the emptier side;
   - hook text with no overlaps;
   - clap with FX;
   - character chips;
   - CU text styles;
   - emotion effects (blood edge, muzzle, snuff, static, shutter, push, burn);
   - maps, boards, end board.
5. **Delivery:**
   - render in 42 s chunks;
   - 1440p encode in 3 parts;
   - −14 LUFS;
   - Finalized Videos.
6. **NEW from video 46:** add AI video clips at regular intervals, about one every 30–45 s, on the moments where motion tells the story better than a still: action, crowds, travel, weather, gunfire, vehicles, a reveal. Everything else stays parallax stills with on-image graphics.
   - Clips are 4–5 s each, from the free/Flow routes first, or credits within the approved budget.
   - Clips get the same grade and the same marks where useful.
   - Real living people never get an AI face.

## 7.9 THE TEMPLATE: Video 45 (Che Guevara) style, approved by the creator 21 Dec 2026
Every new video copies video 45 v6 (engine `/home/claude/le2` + `/home/claude/v45/plan45.py`, `make45.py`, `ann45.py`). If anything earlier in this skill conflicts, this section wins. The only additions are 7.9.6 and 7.9.7.
1. **Music and voice:** the same scored music approach as v45. Real-person character lines (e.g. Che's voice) play over a music bed that rises under them; music ducks under narration.
2. **Parallax v2 (`le2/parallax.py`):** a rigid solid cut-out of the character over a **clean background plate**. Never warp landscapes, hands or faces.
   - Plates are made in the creator's main Flow (Browser 1, Nano Banana 2.1, 0 credits) with this prompt: "Edit the reference image: remove every person completely and show the empty background behind them, naturally continued. Keep the exact same scene, framing, camera angle, lighting, colours and every other detail identical. Photorealistic, no text."
   - Match the plates to their stills, ECC-align them, colour-match them, and blend them only inside the dilated subject area (`v45/installpl.py`).
   - Reject any plate that Flow reframed; that scene keeps the solid cut-out.
   - Use a different camera move on each scene (dolly in/out, truck left/right, crane up/down, rack focus, diagonal push), and a dolly zoom only on dramatic beats. No rotation.
3. **On-image graphics (`le2/annot.py`, spec per video in `annNN.py`):** 1–2 marks per image, on the 30–50 lines where a mark makes the meaning clearer. Each lands on its exact spoken word, follows the parallax plate, and has its own sound (pen scratch for circles, a pop for glows, a whoosh for arrows, a stamp thud, a paper rip).
   - **Colour-coded glow + name tag:** red for the hero's side, cyan for the opposing side/army, orange for a split-off group, yellow for informers/witnesses. Keep the colours the same all video.
   - **Hand-drawn circle + label** on the key person or object.
   - **Arrows** for who points, moves or reports.
   - **Dotted paths** for marches and wanderings.
   - **Evidence stamps** on clue beats.
   - **Focus:** the rest of the frame goes grey.
   - **Paper tear** when something splits or falls apart.
   - **Counters** for numbers.
   - Coordinates are 0–1 of the still. Check every mark on a test frame before rendering (the subject's real position, not a guess from a thumbnail). If the cut-out mask is unreliable (dark silhouettes, figures that touch), use a circle instead of a glow.
4. **Kept from v45:**
   - face key and cuts (pause-based, ASR-verified);
   - text behind the presenter;
   - 2-line face-cam captions on the emptier side;
   - hook text with no overlaps;
   - clap with FX;
   - character chips;
   - CU text styles;
   - emotion effects (blood edge, muzzle, snuff, static, shutter, push, burn);
   - maps, boards, end board.
5. **Delivery:**
   - render in 42 s chunks;
   - 1440p encode in 3 parts;
   - −14 LUFS;
   - Finalized Videos.
6. **NEW from video 46, AI clips:** add AI video clips at regular intervals, about one every 30–45 s, on the moments where motion tells the story better than a still: action, crowds, travel, weather, gunfire, vehicles, a reveal. Everything else stays parallax stills with on-image graphics.
   - Clips are 4–5 s each, from the free/Flow routes first, or credits within the approved budget.
   - Clips get the same grade and the same marks where useful.
   - Real living people never get an AI face.
7. **NEW from video 46, more explainers and maps, Curiosity Unleashed quality** (CU repo `skill/SKILL.md` 11m + 11o.6–9; reuse `curiosity-unleashed/engine/cu04/ex4.py`, `tl.py`; copy the code into `le2`, never edit the CU repo):
   - **Density:**
     - an animated explainer, map or infographic every 20–30 s (about 35–40% of the runtime);
     - every event gets a map (where) and a timeline/date (when);
     - every number gets an infographic (counter, scale bar, vs-comparison);
     - every cause-and-effect gets a step-by-step 1→2→3 diagram with arrows.
   - **Ultra HD:** drawn at 2560×1440 master, crisp vector shapes with depth (soft shadows, light gradients, rim light), bold colours on a dark navy base, no soft or low-res assets.
   - **Movement:** explainers may stay 6–20 s, but something new appears or moves every 1.5–2 s on the spoken word (draw-on line, scale-pop, counter, arrow, camera push), each with its SFX. Never a static graphic over 3 s.
   - **Maps (CU ex4):**
     - Natural Earth data, true scale;
     - zoom world → country → region → site;
     - country, neighbour and city labels, rivers, a locator inset and a correct scale bar;
     - routes and areas drawing on, pin-drops, front lines and army arrows that move.
   - **Accuracy:** every shape, place, number and date is checked against the sources before rendering.

## 7.9 THE TEMPLATE: Video 45 (Che Guevara) style, approved by the creator 21 Dec 2026
Every new video copies video 45 v6 (engine `/home/claude/le2` + `/home/claude/v45/plan45.py`, `make45.py`, `ann45.py`). If anything earlier in this skill conflicts, this section wins. The only additions are 7.9.6 and 7.9.7.
1. **Music and voice:** the same scored music approach as v45. Real-person character lines play over a music bed that rises under them; music ducks under narration.
2. **Parallax v2 (`le2/parallax.py`):** a rigid solid cut-out of the character over a **clean background plate**. Never warp landscapes, hands or faces.
   - Plates come from the creator's main Flow (Browser 1, Nano Banana 2.1, 0 credits) with this prompt: "Edit the reference image: remove every person completely and show the empty background behind them, naturally continued. Keep the exact same scene, framing, camera angle, lighting, colours and every other detail identical. Photorealistic, no text."
   - Match the plates to their stills, then ECC-align, colour-match and blend them only inside the dilated subject area (`v45/installpl.py`).
   - Reject any plate that Flow reframed.
   - Use a different camera move on each scene (dolly in/out, truck left/right, crane up/down, rack focus, diagonal push); a dolly zoom only on dramatic beats; no rotation.
3. **On-image graphics (`le2/annot.py`; one `annNN.py` spec per video):** 1–2 marks per image, on the 30–50 lines where a mark makes the meaning clearer. Each mark lands on its exact spoken word, follows the parallax plate, and has its own sound.
   - **Mark types:** colour-coded glow + name tag (red = hero's side, cyan = opposing side or army, orange = split-off group, yellow = informers or witnesses; colours stay the same through the whole video); hand-drawn circle + label; arrows; dotted paths; evidence stamps; focus (the rest goes grey); paper tear when something splits; counters.
   - **Unreliable mask:** on dark silhouettes or figures that touch, use a circle, not a glow.
4. **Kept from v45:** face key and pause-based cuts; text behind the presenter; 2-line face-cam captions on the emptier side; clap FX; character chips; CU text styles; emotion effects; maps; boards; end board.
5. **Delivery:** render in 42 s chunks; encode 1440p in 3 parts; loudness −14 LUFS; deliver to Finalized Videos.
6. **NEW from video 46: AI clips.** One every 30–45 s, 4–5 s long, on motion moments (action, crowds, travel, weather, gunfire, vehicles, reveals). Use free or Flow routes first; never an AI face for a living person.
7. **NEW from video 46: more Curiosity Unleashed-quality explainers and maps.** Follow CU skill 11m + 11o.6–9 and copy `curiosity-unleashed/engine/cu04/ex4.py` and `tl.py` into `le2`; never edit the CU repo.
   - **Frequency:** an explainer, map or infographic every 20–30 s (35–40% of the runtime).
   - **What gets one:** every event gets a map and a date; every number gets an infographic; every cause gets a 1→2→3 diagram.
   - **Look:** 2560×1440 master, crisp, with depth, bold colours on navy.
   - **Motion:** something new every 1.5–2 s on the spoken word, each with its SFX; never a static graphic over 3 s.
   - **Maps:** true scale; world → country → site; neighbour and city labels, rivers, locator inset, correct scale bar; moving routes and arrows.
   - **Accuracy:** checked against the sources.

## 8. Engine and render

**Point 16 (approved by the creator):** engine internals (file names, code values, restore steps) move into `README.md` inside the engine zip, written during the next engine upgrade. Once it exists, this section shrinks to: where the zips are, "read the README first", and the render rules in 8.4. Until then, the notes below apply.

### 8.1 Restore
- Stage `legends-engine-v43-code.zip` (code, maps, fonts, face detector) and `legends-engine-v43-sound.zip` (SFX, music) from `L&B/Claude Work/Legends Engine/`.
- Run `unzip -o <zip> -d /`, which restores /home/claude/….
- Copy `mkcfg43.py` to `mkcfgNN.py`.

### 8.2 Changes required from the v43 code
The v43 code still has the old too-fast values. Before the first render of the next video, change:
- **Voice timing:** `speed` 1.0; sentence gap 0.35; comma gap 0.12; `split_silence` minrun 0.5; `[BEAT]` gaps.
- **Shot timing:**
  - the shot list built from the scene plan's scenes (5.1: one idea = one scene, long sentences split at phrase breaks);
  - explainer lengths from 5.6.
- **Backgrounds:** `gbg` (footage behind cards) off for VS, ID and web cards.
- **Running captions:** rebuild as the full-width one-line Title Case bar (6.3).
- **Big captions:**
  - one fixed lower-centre slot with the four layers (6.4);
  - remove `depth_mask` and the free-spot jumping.
- **New elements:** the character intro (6.9), location stamp and SOURCE line in the fixed positions (6.5); colours and fonts from 6.1–6.2.
- **End screen:** two video boxes with Subscribe in the centre, 10 s (6.8).
- **Reuse limit:** the clip reuse rule (5.2).
- **Save:** after the first video with these changes, update both zips in the Legends Engine folder.

### 8.3 Key files
| File | Role |
|---|---|
| `mkcfgNN.py` | The video config: voice ranges, shot list, captions, cards, maps, music, gaps, the end screen |
| `ch7.py` | Frame renderer: keep and cut logic, captions, cards, shake and flash, the end screen |
| `body.py` | Maps (label collision), face-cam camera, name fixes |
| `g7.py` | Card designs |
| `render.py` | The running caption bar |
| `chmix9_v2.py` | The sound mix, foley tables, coverage audit |
| `runseg.sh` | Renders 15 s chunks with `.ok` markers |

### 8.4 Render rules
- **One render runner only;** two are killed by the memory limit.
- Poll in waits under 5 min. About 4–5 min per 15 s chunk.
- The mix runs only after every renderer has stopped.
- Encode: x264 at high quality (crf 17–18, slow preset), AAC 256k or higher, faststart, at the upload size in 5.7. Picture quality is never lowered to fit a size limit: if the upload file is larger than the transfer limit to the Mac, send it in parts and join them on the Mac, or send the 1080p master and run the final upscale encode on the Mac.

---

## 9. QA (all must pass before sending)

### 9.0b Added after video 46 (creator, 22 Dec 2026). Run with the 9.0 gate if it is saved.
- **R17 No dead pauses inside a line.** Split every line at internal silences (38 dB below the line's peak): face-cam pauses of 0.32 s or more, narration pauses of 0.45 s or more. Jump-cut them, leaving about 0.1 s each side, with alternating face zoom. A clap or gesture lands straight after the last word, never after a wait. Measure on the timeline: the only gaps longer than 0.35 s are the planned reveal beats and the chapter cards.
- **R18 Highlights cover the whole person.** A glow uses the solid parallax cut-out (rembg mask merged with the fg alpha, closed and filled). It selects whole people by centroid inside the box and never clips them with a rectangle. Check each glow on a test frame: no half-bodies, no straight edges.
- **P01 Breathing pauses are there:** title, every chapter opening and 4 to 6 story moments, each with a riser, a hit on the exact frame of the picture change, and at least 1.5 s of loud music.
- **P02 The swell is professional:** the music climbs before the hit, plays at about the level of the voice, and is back at its low level before his first word.
- **P03 No music jumps between sentences:** outside the pauses the music gain never moves more than 3 dB within one second.
- **P04 Claps untouched:** no swell within 2 s of either clap.
- **R19 Mac space.** After delivery, delete this video's temporary downloads and split files from the Mac (with delete permission). Keep the original recordings, the finals and anything still needed by unfinished videos.

### 9.0 REVISION-MISTAKE GATE (creator, 21 Dec 2026): run automatically, fix, re-run, only then deliver
These are the mistakes the creator had to send back again and again on videos 43–45. Each one is checked by code or by looking at real frames, never from memory.

**The loop:** render → run every check → fix every FAIL → re-render only the affected chunks → run every check again. Deliver only when all PASS, with `qa-report.md` (results + fix log). The creator should never have to report any of these again. A new mistake he reports is added here as a new check the same day.

**Cuts and words**
- **R01 No clipped or extra words.** Run ASR on every cut piece on its own (padded with silence, not the concatenated audio). The first and last word must match the script line. No word of the previous or next line may leak in. A retake after "again" must start on the final clean take. Report: N lines, 0 mismatches.
- **R02 No missing sentences.** Every script line ID is in the timeline, and every character voice line is present. Full transcript vs script gives 0 missing lines.
- **R03 Retakes and slates removed:** no "again", no slate words ("forty six", "video"), no false starts.
- **R04 Clap:** the real clap is audible at full gain with its flash/punch FX on clap lines, and not muted anywhere.

**Text, captions and overlap**
- **R05 Nothing overlaps.** Check every frame where two or more text elements are live: no hook text, caption, chip, tag, stamp or label overlaps another (bounding boxes), and the same spot is used one after the other, never at the same time.
- **R06 Face clean:** face-cam text and its shadow go behind the presenter's matte. No caption covers his face. No key flicker next to captions; move the caption or use 2 lines.
- **R07 Captions big enough:** face-cam captions are 2 lines (mono 54 + Playfair 78), on the side with less matte; tags are ≥ 44 px mono.
- **R08 Character cards filled:** every chip or suspect card has an image (real photo, crop or silhouette); none are empty.

**Picture**
- **R09 No warping:** parallax only with rigid cut-outs over clean plates; no landscape or hand distortion. Check with a frame difference on 2 frames per parallax shot.
- **R10 Varied movement:** no two consecutive parallax shots use the same move.
- **R11 A scene on every beat:** every story line has at least one shot of its own; no still or clip is used twice (one deliberate callback allowed, with its reason).
- **R12 Marks on target:** for every annotation, a test frame shows the glow, circle or arrow on the right person or object (checked visually, because thumbnail guesses were wrong on v45). Otherwise use a circle at measured coordinates.
- **R13 No black, frozen or blank frames;** the end screen is in YouTube's layout.

**Sound and output**
- **R14 Sound on every element:** every mark, caption, card, pin and transition has its SFX, and the SFX sits ≥ 10 dB under the voice.
- **R15 Output:** 2560×1440, −14 LUFS ±1, true peak ≤ −1 dB, duration = timeline; delivered to Finalized Videos, keeping only the latest file.
- **R16 Rules from 7.9 are present:** the AI-clip interval (≤ 45 s apart) and the explainer interval (≤ 30 s apart) are measured on the timeline and reported.

**Independent reviewer (always):** after the render, a separate, fresh AI agent that did not build the video reviews it independently. It gets the frames (a contact sheet every 2 s plus every cut), both transcripts, the script, the cue sheet and this skill, and reports every rule it sees broken. Fix everything it finds and re-check before the creator sees anything.

1. **Words:** transcript vs script, with no missing words, repeats or fragments. Every name spelled right on screen.
2. **One idea = one scene (5.1):** long sentences split at phrase breaks, cuts on word boundaries in pauses; fast cuts only in the opening device and the montage.
3. **Clarity:**
   - every new place has an establishing shot and the stamp;
   - every new main character has a character intro (at most 5);
   - every explainer is held until it has been read.
   - Watch it once as a first-time viewer: at every moment, where are we, who is this, what is happening?
4. **Clip reuse report:** every clip used once; callbacks twice at most, with a reason.
5. **Design:**
   - the caption bar is one line, full width, Title Case, on through the video, hidden only under big captions, quote and document cards, source reveals, character intros and the end screen; nothing overlaps it;
   - big captions sit in the fixed slot, readable and never covered;
   - cards with faces have still backgrounds;
   - no overlapping map labels;
   - the end screen is present.
6. **Sound:** coverage audit at 0 silent; −14 LUFS; report the share of speaking time with the voice less than 10 dB above the bed.
7. **Picture:** a freeze scan, a contact sheet every 20 s, and spot frames of each element type.
8. **Facts:** dates, numbers and quotes match the claim ledger (3.10).
9. **Ultra-clean picture:** every shot passes the sharpness floor and the phone-brightness check; no grain, noise, haze, flicker or AI warping anywhere; the palette and colour contrast hold in every shot (5.7); the upload file is 1440p or 4K.
10. **Stay-or-leave pass:** go through the final cut in 5 s blocks. Each block must give a reason to stay: a new image, new information, an open question or an emotion. A block with none is tightened or cut. Report "N blocks, 0 empty".
11. **Retention scan (automatic):** the first-30 and last-30 checks (3.2b); no dead window over 6 s and phone-first framing (5.1); caption tiers follow the energy map (6.4a); the special-move cap holds (5.8); flash safety (section 0).
12. **The thread:** the board appears 3–4 times, every planted dot is paid off, the finale's last dot is new, and the Betrayal Index entry matches `betrayal-index.md` (3.11, 6.11).
13. **Originality:** the opening device, last image, colour palette and music palette differ from the week's other videos (3.2a); no asset from another video.
14. **Left out:** any NOT BUILT feature that was skipped (2.4) is named in the delivery report.

**Learning loop (point 14, approved by the creator): 7 days after every upload**
1. Pull from vidIQ / YouTube Analytics (real numbers only, never estimates):
   - CTR and the Test & Compare winner → the thumbnail log (package skill);
   - the audience-retention graph: every drop over ~3%, with its timestamp and cause (face-cam, card, archival, music section, story part), plus average view duration and % viewed;
   - traffic sources and the search terms that actually brought viewers;
   - comments: questions, arguments, requested topics;
   - the launch-day Short's views and how many viewers it sent to the video.
2. Save it as `learning-log.md` in the video folder and append a line to the channel log.
3. Send the creator a 5-line report: what worked, what failed, what changes in the next video.
4. The next video applies those changes. A cause or win that repeats across 2–3 videos becomes a rule in this skill or the package skill (proposed as a skill update).
5. Comment topics and search terms with demand go into the topic list for future videos.

## 10. Delivery
- Send the 1080p master to the chat (SendUserFile) for viewing, and save both the 1080p master and the upload master (5.7) to `Finalized Videos/`, replacing the old files. If a file is too large to send to the chat, say where it is on the Mac instead.
- Report in 5–8 lines: what changed, the QA numbers from every check (retakes removed, cut errors, duplicates, silent events, character match, reviewer findings), and anything still not right, with timestamps. The creator simply watches the video as a viewer would.
- Then run **legends-betrayals-video-package** in full, without asking the creator anything: title, description, tags, chapters matched to the final edit, the three finished thumbnails (its section 4.0), accurate English subtitles (an .srt built from the verified word timings, never auto-captions), and the upload scheduled for its calendar slot (Private for the bank) with the thumbnail and Test & Compare set.
- **Subtitles file:** `captions.srt` from the verified word timings: 1–2 lines, at most 42 characters a line, 1–6 s each, breaks at phrase ends, names spelled as in the script, no sound descriptions.
- **The creator's viewing window:** every video is finished at least a day before its slot. He gets the file and the report the day it is done. A change he asks for before the slot is made at once, the corrected file is uploaded as a new video with the same package and slot, and the old upload is removed only with his OK.
- **Chapters (point 12):** never as cards or title screens inside the video (they break retention); acts change through the location stamp, music and establishing shot. Chapters exist only as 5–7 description timestamps from the final edit, keyword-rich and spoiler-free, the first one covering the whole hook (rules in the package skill).
- **Launch-day Short (point 13):** one 30–50 s vertical cut of the most shocking moment, ending on the open question, built and uploaded with the package.
- **The thumbnail promise (point 8):** the thumbnail's moment, character and prop appear within the first 30 seconds of the video, and the same key object sits beside the creator in his first face-cam line (3.8). Plan this at the script step, so the video and thumbnail are designed together.

## 11. Revisions
- Change only what was asked.
- Sound-only: re-mix (about 5 min).
- Picture: re-render only the affected 15 s chunks.
- Before an unrequested rebuild of 2 hours or more, say so first.
- Every fix the creator asks for becomes a rule in this skill.
- **One rule, one place:** after any rule change, search this skill and the package skill for the old value and update every place that states it; other sections point to the rule instead of repeating it.

## 12. Known failures (never repeat)
- Pauses and retakes left in face-cam lines → 4.5 accurate-cut system.
- A graphic starting mid-word ("betray—" into a card, "—ed" back on the face) → 4.5 rule 6.
- Missing action sounds in clips (glass, rifle, door) → 5.3c frame-exact foley.
- Characters' faces changing between shots → 5.3d character sheet and face check.
- A word lost because a cut started after the word began ("in Paris") → check every boundary against the waveform.
- Voice not enhanced in Adobe first → 4.1 is step one.
- Small subtitles over cards and maps → the bar hides under all of them.
- Captions on faces, or jumping between corners → one fixed big-caption slot with a halo, always on top.
- Two-line running captions covering the picture → a one-line full-width bar.
- Map labels stacked on each other → label collision.
- Cards on plain black for up to 16 s, then cards cut too short at 4.2 s → explainers at their optimal length, over footage, always animating.
- Comparison portraits floating on moving footage → still backgrounds on cards with faces.
- Cuts every 1.6 s and a 5% voice speed-up made the story impossible to follow → scenes of 2–4 s split at phrase breaks (5.1), natural speed.
- The same clips again and again → one use per clip.
- Card, counter and typing SFX silent → the coverage audit.
- No end screen → 6.8.
- Video 43: rules written in this skill but not followed (in-scene foley missing, caption and counter sounds missing, gunfire over Fontainebleau, one still per long sentence, all stills, long maps, a single-word restart left in, plain captions) → the rules gate, `events.json` and `gate.py`.
- Video 43: face-cam looked cheap, hair and an eye keyed out → 5.8 premium ingest and two-matte key.
- Two renderers, or the mix running alongside a render → killed for lack of memory.
- Video 43: real quotes (Ney's "iron cage" promise, Napoleon's words) read by the narrator instead of the characters' own voices → 3.9 and gate G19.
- Video 43 v4: face softer than the iPhone original and the glasses keyed out on the last lines (low-resolution key, compressed intermediates, double scaling, a crash between lines) → 5.8b and G10.
- Video 43 v4: only 7.7% face-cam because the script had only 10 FACE lines → face-cam share checked in the script (3.5, G16).
- Video 43 v4: some SFX too quiet, coin and crowd textures too loud, silent joins between clips and acts → 7.2 rows and 7.3a windows, G21.
- Video 43: the narration's sound changed because lines were patched with the cloned voice → 3.6a, 4.6, G20.
- Video 43: a week of rebuilds → plan first (3.0), one day per video (rules gate 14).
- Engine v5 test reel (11 Dec 2026): SFX hid the voice in places (hits at −2 to −4 dB landing on words, a braam tail rolling into the next sentence, two booms on one word) → over-speech windows, tail ducking, stacked-hit rule, voice guard (7.3b), music −2 dB, G25.
- Engine v5 test reel (11 Dec 2026): lips 0.6 s behind the narration because the face file's key pre-roll was dropped when placing it → 5.8b step 11, G26.
- Video 43: music too sad at the start and the end, six tracks looped and crossfaded, levels flattened so nothing built → 7.5a and gate G18.