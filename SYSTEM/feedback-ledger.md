# Feedback ledger — every correction from the creator, re-tested on every video
| Date | Video | Creator's correction | Skill section | Gate |
|---|---|---|---|---|
| 10 Dec 2026 | 43 | Chipmunk voice (16 kHz file played at 48 kHz) | 4.3 | G1/G12 |
| 10 Dec 2026 | 43 | "Jo… Joachim" restart and pause left in | 4.5 | G1 |
| 10 Dec 2026 | 43 | Abrupt / inappropriate cuts | 4.5, 5.1 | G2 |
| 10 Dec 2026 | 43 | Numbers on maps must roll as counters, then attach to the army | 6.7 | G6/G9 |
| 10 Dec 2026 | 43 | Running captions not in approved format; plain, boring | 6.3, 6.4a | G8 |
| 10 Dec 2026 | 43 | No sound on in-scene actions (soldier's hat splashing in water) | 5.3c, rules gate 2–3 | G6 |
| 10 Dec 2026 | 43 | Many captions and the counter had no sound | 7.4 | G6 |
| 10 Dec 2026 | 43 | Gunfire sounds over Fontainebleau / palace scenes | rules gate 2 | G7 |
| 10 Dec 2026 | 43 | One image for a long sentence; all stills; boring | 5.1, 5.1a | G3/G4 |
| 10 Dec 2026 | 43 | Maps too long; must follow the narration only | 6.7 | G9 |
| 10 Dec 2026 | 43 | Not creative: e.g. "18 marshals" should show 18 blocks | 5.1a | G5 |
| 10 Dec 2026 | 43 | Face-cam cheap quality; hair and an eye keyed out | 5.8 | G10 |
| 10 Dec 2026 | 43 | More big impact captions | 6.4a | G8 |
| 10 Dec 2026 | 43 | Empty space beside face-cam must work (side stage); more face-cam | 5.8a | G16 |
| 10 Dec 2026 | 43 | Retention all the time, especially the start | 3.2c, 5.9 | G15/G17 |
| 10 Dec 2026 | 43 | Music too sad at start and end; only the march worked | 7.5a | G18 |
| 10 Dec 2026 | 43 | Real quotes must be in the character's own AI voice, narrator stops | 3.9 | G19 |
| 10 Dec 2026 | 43 | Corrections keep coming back; must be guaranteed | rules gate 1–13 | all |

## 11 Dec 2026 (after video 43 v4 was approved as "the perfect video"; v4 is not to be edited again)
| # | Correction (creator's words, summarised) | Skill section | Gate |
|---|---|---|---|
| 19 | Face video lower definition than the iPhone original; must look rich, neat, ultra-HD | 5.8b | G10 |
| 20 | Glasses cut on the last face-cam lines; green not fully removed | 5.8b (protected zone, one run) | G10 |
| 21 | Some SFX too low; background textures (coins etc.) too loud | 7.3a | G21 |
| 22 | SFX missing between clips, acts and on engaging elements | 7.2 rows | G21 |
| 23 | Voice quality kept changing; never voice-clone; script must be final before recording | 3.6a, 4.6 | G20 |
| 24 | Script must be much more engaging and attractive | 3.3a | G23 |
| 25 | A little more explainers and engaging elements | 5.6a | G22 |
| 26 | Face-cam a little more often (real, authentic channel) | 3.5, 3.7 | G16 |
| 27 | Plan the explainers creatively per video while writing the script | 3.0 | G23 |
| 28 | Real photos/portraits of characters as vintage cards | 6.9a | G24 |
| 29 | One day per video, right the first time | Rules gate 14 | all |

## Videos 44–46 (Dec 2026)
- V45 approved as the house template (21 Dec): music under the character voices, parallax v2 with clean plates, a varied camera move per scene, whole-body colour glows, circles, stamps and tears on images. → skill 7.9.
- From V46: AI clips every 30–45 s; explainers/maps at Curiosity Unleashed quality, at least one every 20–30 s. → skill 7.9.6–7.
- V46 feedback (22 Dec):
  - Cuts must be on the exact first and last spoken word, with no silent or "getting ready" face time and only the last full take (a half take plus a repeat appeared). The clap sentence was cut early. → gate R01, R03, R17.
  - Glows covered half a body. → R18.
  - Music was boring: use energetic, driving tracks that change at every chapter and twist.
  - More explainers and infographics, so the story is shown, not only told.
  - The first 30–60 s must be very fast and creative, with a premium feel.
- V46 v4 fixes (22 Dec, built and checked in `engine/v46`):
  - Cuts come from word-level listening (`words46.py`, `cuts46.py`); each line is re-heard in the FINAL file by `gate46.py` (R01, R03, R17). The [CLAP] stays inside its own line.
  - Presenter keyed from the 4K HLG original (`facekey4k.py`); glasses stay solid, no green left (G10).
  - Music: 14 licensed tracks, one per chapter or twist, never repeated; each starts on its strongest stretch (G18). The last mix guard compares the voice with the loudest bed in the neighbouring 100 ms too, so no word sinks under a music swell (G25).
  - A stamp never sits on a name, a caption or a source line: beside or under the card (X03).
  - An explainer never opens with only a title: the first card, photo or empty slot is there from the first frame.
  - A map label for a city outside the frame is hidden until the city is inside the frame.
  - Check whose soldiers are in a still before using it (one "Siberia" still showed Japanese troops).
  - Clean plates: inpaint only a thin rim under the cut-out, and use a real clean plate for large figures (no smears).
  - Thumbnail: the red place/date stamp is redrawn at full brightness after the grade.
- V46 v4 independent review (22 Dec, all fixed before delivery):
  - A hand that reaches the camera edge must also reach the video edge: place the presenter on that side, or the arm looks cut off (L046).
  - The keyer's hole fill must treat the picture edges as open, or a hand at the edge turns the background between arm and body solid (`facekey4k.py`).
  - Pictures check for history: season (no snow in May or June), tank and uniform models of the right year, borders of the right year for every map frame, and use real public-domain footage when a generated clip has the wrong model.
  - A counter must finish counting and hold before the cut: start at once, roll 0.35 s.
  - Tags and captions never sit on a face or a cap; put them in the emptiest corner.
  - Stills where an object touches or hides the person (lamp, hands with small objects) move the camera only, no depth layers (`PLANE` list in `px2.py`).
  - The spoken claim and the caption say the same thing ("may have saved", not "saved").
  - A SOURCE line on a bright photo gets a dark strip behind it.
  - A picture never stays longer than 5 s, and no 45 s stretch passes without a moving clip (gate CLIP).
  - The project file store adds a small content-credentials box to every MP4, so checksums differ from the render; compare the streams (`ffmpeg -c copy -f md5 -`), not the file.
- V46 v4 approved by Hassan (23 Dec 2026): "not a single flaw", "visualistic and engaging and ultra retentive"; he wants every future video like this. It is now the house standard (production skill, "Approved style: video 46"). Do not change its look, pace or sound without his ask.
- V47 Joan of Arc, independent review (23 Dec 2026, all fixed before delivery):
  - Look at every clip and still at full size for things that did not exist yet: a wristwatch on an armourer, a Victorian top hat in a court crowd. Crop, repaint or remake.
  - A person's fixed marks (an eyepatch, a scar) stay on the same side in every picture; mirror the still when needed.
  - A map drawn for one year is not reused for the next: after the 1429 march the Champagne and Oise towns are French (`pocket` in `map47.py`).
  - The big text of an explainer lands at least 2 s before its cut, never on the last word.
  - SOURCE lines are size 24 on a dark strip in every scene type, documents included. Photo cards on graphics carry one too.
  - Do not name an event on an old miniature unless the source page names it ("A French coronation, manuscript").
  - A caption matches what the picture shows ("On guard day and night" over guards outside a door).
  - When a vertical painting is re-cropped for text, check that the main person is still in the frame.
  - A finished Artlist clip can carry the wrong start picture: compare each clip with its still before it goes in.
  - Encode the final AAC with an 18 kHz cutoff: it removes the overshoots that broke the true-peak limit.
- Creator's rule, 23 Dec 2026 (about the V46 Short): his voice was too quiet and the music and effects "way louder"; "make it your rule to be proper audible". In every Short and long video the voice is clearly on top. V47 build (`short47.py`): voice evened out and lifted at 3 kHz, music 20 dB and effects 16 dB under every spoken word; the script stops if fewer than 95 % of words have 12 dB of clearance. Measured on the V47 Short: median about 20 dB.
- V47 second review (23 Dec): men in clips by a cathedral wore modern caps; watch every clip at full size for hats, watches and glasses before it goes in. A Short names its subject in big type in the first 2 seconds.
- Creator's rule, 23 Dec 2026 (V47 thumbnails): "So I will watch video in some time, but the thumbnail, can it be more better? What do you think? The characters have no expressions and the background is so black, like boring black. Should there be some interesting dark something in it that make it more interesting and give me a biggest click-through rate? And don't try different color, like two AB versions with only changing the font color. Make it different caption and different style of image as well." From now on: A, B and C each have a different caption, picture, layout and portrait of him, never only a different font colour. Every face in the picture shows a strong emotion (crying, screaming, greedy grin, shock). The background is a rich dark scene (fire, torches, storm, gothic hall, gold), never plain black. This replaces "A yellow, B orange" (v7 item 7).
- Hassan, 23 Dec 2026 (V47 thumbnails): likes A ("HE SAID NOTHING") as the main one and the text of C (white on a red bar). He describes his own style as: paper tone, him at one side with a good expression, the story with expression and drama over about 75 % of the picture, the text on top, between the characters and the background. Built for comparison as `D()` in SYSTEM/engine/v47/thumb/mk.py; his choice is still open.
- Hassan, 23 Dec 2026 (V47 thumbnail A): "What about we do it in 2 bars, like one with red and one with some yellow and black font on it, something like this." Built as `D2` in mk.py: line 1 white on red, the punch word black on yellow, both behind the characters' heads. Waiting for his final yes.
- Hassan, 23 Dec 2026 (V47 two-bar thumbnail): "this looks really awesome, but if you can push the nothing a little below and behind the crown and the face of the head of king, and make it big a little, and also the red card ... a little big behind the head and between the head and the background layer." Done in `D2`: bigger, taller bars; the yellow bar passes behind the crown and under the torn paper, the red bar behind Joan's head, with a dark contact shadow. Waiting for his final yes.
- Hassan, 23 Dec 2026 (V47 thumbnail): "make my face, like my body, a little big, so that it covers the till the top of the thumbnail ... the nothing card also tucks behind me ... behind my head ... and the he said become more bigger or to the most optimal place". Done as `Ef()` in mk.py: he reaches the top edge, the yellow bar runs behind his head to the right edge, his head may stand in front of the torn paper (this replaces "nothing of him crosses the divider" for this style), his shoulder stays behind it. The last letter must stay readable. Waiting for his final yes.
- Hassan, 23 Dec 2026 (V47 thumbnail, correction): "you have put the yellow tape more also to the back of my hat too. So you have made this mistake in it. And also my head is coming out from the paper tone, I guess. It should not." Fixed in `Ef()`. The rule stays: text bars end under the torn paper and never appear on his side; his head, hair, body and glow never cross the paper. He is still big, up to the top edge. This cancels the exception in the line above. Waiting for his final yes.
- Hassan, 23 Dec 2026 (V47 thumbnail, his pick): "I guess the first one you made was looked more cleaner. The first one with both red and yellow cards." The first two-card version is the main thumbnail (`D2` in mk.py). House style from now on: story about 75 % on the left with strong emotion; two tilted cards on top, first words white on red, punch word bigger in black on yellow; every letter fully readable, a head may touch the edge of a card but not cover letters of the punch word; torn paper; Hassan on the right, fully inside the paper; clear space between cards, heads and paper. A, B and C keep this style and change caption, picture, portrait.
- Hassan, 23 Dec 2026 (V47 video review): "I like your style a lot ... It is the best style ever." His one correction: "I think there should be some breathing space, some cinematic pauses for the high music. Now what is here is that the music is low, and between a millisecond stop as well, the music rises, then it automatically goes down when I started talking. So it is like not giving that cinematic look ... especially introduction of the title of the video in start, and then in chapters there should be breathing space for the music to go loud, and it should not go loud abruptly like professionally. It should go loud, hit the riser and then go down, and then the narration starts ... But the clap thing you are doing, that's awesome. Do not disturb that." Then: "not only the 2 places, there should be like 4, 5 or 6 places between the story as well". He wants it in the skill, the repo and the QA check.
  - Built in V47 v2: 12 pauses (title, 5 chapters, 6 story moments), one steady music bed, no rise between sentences. Rulebook: "Breathing pauses and level music". Gate: P01 to P04 in `gate47.py`.
  - The live production skill is about 200 KB, too big for a save card (48 KB limit), so the rule was offered to him as a small companion skill, `legends-betrayals-house-standard`, which also carries the video 46 standard and the voice rule.
  - Independent review of the pauses (23 Dec 2026, fixed): the shade behind chapter words grows in softly, never pops on as a dark box; a light sweep never tints the black bars and never wraps round the frame; the picture of a pause must agree with the line before it (the gate is closed, `gate301.py`); tails of older effects and scene background sound stay calm when he stops talking (`calm()`, `approach()` in `make47.py`).
  - Small fixes to a finished master: `patch47.py` re-encodes only the changed stretches (about 90 s instead of 15 min).
- V47 v2 approved by Hassan (23 Dec 2026): "Yes, now that's the video I wanted. It's perfect. It's perfect in all aspects now. So in future I want you to do exactly the same kind of videos." It is now the house standard; the full recipe with measured numbers is `SYSTEM/BLUEPRINT-VIDEO-47.md`. Do not change its look, pace or sound without his ask. At his request the recipe (not pictures, music or branding) was also written up for his channel Khyber Mind.
- Creator's rule, 24 Dec 2026 (Video 48 on): he asked for more creativity, "maximum retention and premiumness", and whether chapter cards cost continuity. He approved five upgrades and moving chapter titles: "Okay apply all these recommendations and also update it in the skill and repo as well". Rulebook: `SYSTEM/RETENTION-UPGRADES.md`. Gate: U01 to U06.
- V48 independent picture review (24 Dec 2026, 23 notes, all fixed). Lessons for every video:
  - Grey "no photo" silhouettes look unfinished: show the person from behind, cut from one of our own reconstructions, with a small RECONSTRUCTION label (`BACK` in `plan48.py`).
  - Tags never cover a face in a real photo: a tag that starts with "_" goes bottom left.
  - Labels must say only what is proven: "one of the most watched", "his champions say", "KGB: arrested" when only the KGB record gives the date.
  - The picture must agree with the line AND the month: a watcher beside the pram contradicted "they miss this one"; snow contradicted Cuba.
  - Read every AI picture for modern things at full size: news captions on old televisions, colour ID badges, poles on a car roof, wrong rank badges, invented parts of famous buildings. Fix with a Flow edit of the same picture ("keep everything the same, change only ...").
  - The last frame of a face take can have an empty cut-out: hold the frame before it (`Face.frame`).
  - Captions include the character's quote in the trailer.
  - Long-running Artlist tab: its cards can stay at "99 %" after the clip is done and uploads start to fail. Reload the tab after about 30 minutes (`tools` note in `SYSTEM/engine/v48/README.md`).
  - When Artlist is busy (5 jobs at a time, shared with other work), real public-domain film of the time is a good moving clip: U.S. government films and Universal Newsreels on Wikimedia Commons. Show it in its own 4:3 frame on a dark blur of itself, with a REAL FILM tag and a SOURCE line (`Film` in `plan48.py`, prepared by `film48.sh`). Never the same stretch twice.
- Creator, 24 Dec 2026 (thumbnails of videos 47 and 48): his own face looked "too much grainy and too much bright" on a laptop. Cause: `mk.py` brightened his portrait by 13 % and sharpened it twice (after resizing and again on export). Fix, for every thumbnail from now on: `natural()` and `soft=True` in `SYSTEM/engine/v48/thumb/mk.py`: no sharpening on him, only a small lift, highlights rolled off. Check his face at 200 % beside the original portrait, not only at phone size.
- Creator, 24 Dec 2026, on the natural face: "Yes, now that looks perfect. And if you can add more some depth or a cinematic effect on it, that would be more better. And do all other thumbnails according to this." Built in `SYSTEM/engine/v48/thumb/cine.py` (`F(..., soft=True, cine=True)`): far background out of focus and darker with haze around the characters, thin rim light, lights out of focus behind him, his body falling into shadow, a shadow from the torn paper, film colour. Only a quarter of the colour touches him, so his skin stays as approved. Use `bg=(3.5,1.0)` when something in the background tells the story (the missiles in C).
- Creator, 29 Dec 2026 (Video 52, first watch copy), all corrections word for word, each now a must-pass check in `SYSTEM/CREATOR-CHECKS.md` (code `SYSTEM/engine/creator/creator_gate.py`):
  - "first of all remove the fikm effect from my voice because i am not clearly audible in it for some words" -> C01. The film voice is retired.
  - "add more captions specifically add intri cards of characters like crixus and add captions for area and country names"; "also plutarch shall be introduced as well so that people can understand and connect easily" -> C04, C05, C09.
  - "there are least visual effects on screen like i told you for example screen get lighter red and splash of vlood with SFX for killing and effects like these for heavy moments" -> C06 (`fx52.py`).
  - "at 7:30 to 7:34 you have captured and added my mistake as well"; "so the cuts were not fully correct"; "check the cuts properly" -> C02, C03.
  - "i should have said spartacus lose again" -> wrong word replaced by his own recorded word.
  - "during character voice talking dont use the talking character video instead use a cinematic image very viually heavy no mouth movement, it doesnt sync and looks cheap" -> C07.
  - "at 11:35 i used capua word twice" -> C02 across two lines.
  - "dont use thumbnail images in end screen cards, those shall be empty because you have to select those on youtube" -> C08.
  - "the thumbnail doesnt give a reason to click on it, can thumbail phrase be more better as 'The Real Spartacus" -> TH, and check 12 in `THUMBNAIL-CHECKS.md`.
  - "save all of these in your QA checks so that you dont make mistakes in next videos at all, it shall pass through QA strict checks first then comes to me" -> no copy goes to him before the gate shows 0 FAIL.
  - "one adjustment in my face in thumbnail, isnt my attire look too formal ??" -> TH, check 13 in `THUMBNAIL-CHECKS.md` (casual clothes). Fixed version: "now thats awesome".
- Hassan, 30 Dec 2026 (Video 53, first final): "the video was really good, just a few suggestions" ->
  - "which ai video model you used ?? it looked th epixel were so much broken, cant you use 1080p unlimited model if any for heavy shots ??" -> C12.
  - "the blood splashing coming on screen for killing screen is perfect but it should also be coming with blood splashing SFX. and you have used this as literally, you can use this kind of shots for other events as well not killing & blood but can be more events that can use more creative effects like this as well." -> C10, C11.
  - "the thumbnail is not convincing that much" -> check 14 in `THUMBNAIL-CHECKS.md`.
- Hassan, 30 Dec 2026, for all future videos (start: "yes okay start using it from video 54") ->
  - "new creative effects at all big moments with proper SFX must" -> C11.
  - "you added one best effect in spartacus video when there was people doing down on ladder they made and ladder coming down and changing in to new scenes, this was an awesome effect, now dont take it literally but generalluy [...] more than 3 to 4 times in the video one shall be must in start of vdieo" -> C13, `SIGNATURE-SCENES.md`.
- Hassan, 30 Dec 2026 (Video 53, version 2): "yes now this video is perfect and it is good to go, just 2 things" ->
  - "can you do thumbnail any more better ?? i want you to pay extra attention from now on to thumbnail bcz it is very important" -> check 15 in `THUMBNAIL-CHECKS.md`.
  - "save this rule with you to always use good quality clips or enhance them as you did there" -> C12.
