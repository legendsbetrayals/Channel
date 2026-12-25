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
- V46 Short, Hassan 23 Dec 2026: "my voice was slower, and the music and effects were way louder, so that I was not listened properly in the short video ... make it your rule to be proper audible."
  - Cause: the Short had its own mix without ducking and without a check; the voice was only about 4 dB over the bed. Remixed: median 23 dB, lowest 11.5 dB.
  - **Voice first (rule SV1, Hassan, 23 Dec 2026; every Short and every long video):** he must be easy to hear on a phone speaker. In a Short the voice is at least 15 dB over music and effects in 95 % of the word windows and never under 10 dB; in a long video at least 10 dB in 95 %. Measure it twice, on the full sound and on 300 to 6,000 Hz (what a phone plays). Music and effects dip under every word, all lines sit at one level, and a phone-band transcript of the final file must match the script. The final mix must PASS (`short46.py` prints SV1) before anything is sent.
- V46 version 2, Hassan 23 Dec 2026: "now you also inplement that version 2 tyoe music and gap effdcts breathing space music and streamlining music and voice over in video 46 as well."
  - Done with the sound engine of video 47 v2: 12 pauses (title, 5 chapter openings, 6 moments: dread L028, victory L043, shock L051, betrayal L062, grief L065, justice L075), each on a new picture or on the chapter's own opening picture; one steady bed about 20 dB under the voice. Both claps, the first 45 s and the verdict are untouched. 34 s longer.
  - A finished video can get pauses without a new render: `asm46.py` keeps the approved frames and renders only the new pieces.
  - A drum hit of a track can fall on a soft word: `LEAN` in `make46.py` lets the music lean back there, slowly. The check then counts the lean too (P03).
  - The pauses stretch the gaps between moving clips and explainers: check both rhythm rules again on the new timeline.
- V46 version 2 approved by Hassan (23 Dec 2026): "Yes now this is perfect". It replaced the first version on the Mac, under the same file name; use the captions, description and package in `videos/46-richard-sorge/v2/` for the upload.
- Chrome tab groups, Hassan 25 Dec 2026: "i noticed you open many groups of yours in my chrome please close that group where your work is finished just close that group always. and rememeber that always do like this."
  - Rule for every thread: when its browser work is finished, it closes every tab it opened, in the same turn (closing the last tab removes the group). Do it before the thread ends or pauses: a later session may not be able to see or close an old group. Never close his own tabs or another thread's group.
