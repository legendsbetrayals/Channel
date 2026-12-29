# Changelog

## 2026-12-11 · Reel feedback: voice and lip sync
- Lip sync: the face layer now adds back the key pre-roll (face file starts 0.6 s before the line); was playing 0.6 s late. New gate G26 checks, for every face frame, that the moment seen equals the moment heard (pass within 1 frame).
- Voice over SFX: quieter level windows for sounds landing on words (_sp), tails ducked -12 dB under speech, stacked hits share one level, a voice guard holds SFX and music 12 dB under every word, music -2 dB. New gate G25 voice clarity (voice >= 10 dB over everything in 95% of words, none under 6 dB).

## 2026-12-11 · Engine v5 (lbv5) and scripts 44–48
- Engine: native 2560×1440 graphics (lbv5), face key 5.8b v2 (Hable tone map, glasses band by colour key, halo_kill v2), events.json, SFX level windows + phone layer, one-voice EQ pass, explainer library, vintage portrait cards, gates G10 and G20–G24 (all pass on the internal reel test).
- Scripts 44 Ana Montes, 45 Che Guevara, 46 Richard Sorge, 47 Joan of Arc, 48 Oleg Penkovsky: design plan, independent fact-check ledger and bored-viewer pass each; Voiceover and Face-cam tabs generated from the master with the completeness check.

Every change to a live video, with the views at the time of the change. Check each video again 7 days after a change and add the result.

## 2026-12-11: Production system replaced (video 43 v4 approved as the reference)

- Removed the old procedure: `templates/` (old edit standards, old thumbnail prompt), `tools/video-engine/` (v41 engine and the retired Netflix-edit standard), `tests/`.
- Added `SYSTEM/`: verbatim copies of the live production and video-package skills (rules gate G1–G24, design plan 3.0, attraction rules 3.3a, locked script 3.6a, one-voice pass 4.6, explainer library 5.6a, ultra-HD face-cam 5.8b, vintage portrait cards 6.9a, SFX level windows 7.3a), the run book, the v43 engine and its guide, the feedback ledger, templates.
- Added `videos/43-napoleon-marshals/`: final narration, scene plan, gate report, credits, status.

## 2026-10-25: SEO re-optimization (applied through vidIQ)

| Video | Changed | Views at change | Views after 7 days (1 Nov) |
| --- | --- | --- | --- |
| [Ottoman 19 Brothers](https://www.youtube.com/watch?v=WrXw5kiS9hg) | Tags (removed "game of thrones", "mehmed 2"; added "legends and betrayals"); Watch Next link brackets removed | 13 | |
| [Khamenei](https://www.youtube.com/watch?v=UUILZsQuAf8) | Title, description by creator; tags "donald trump" and "strait of hormuz" removed | 12 | |
| [Trojan Horse](https://www.youtube.com/watch?v=UsHOHv78uho) | Title, description, tags (Odyssey hook) | 8 | |
| [Byzantine Empire](https://www.youtube.com/watch?v=ca2O3b88oSU) | Title, description by creator; playlist placeholder line removed | 3 | |
| [Budapest Memorandum](https://www.youtube.com/watch?v=aoPWaYaSUAA) | Title, description, tags. **Best performer: revert title if views drop.** | 49 | |
| [Operation Ajax](https://www.youtube.com/watch?v=hw3AkfqNrTw) | Title, description, tags; #MI5 corrected to #MI6 | 19 | |
| [Fall of Constantinople](https://www.youtube.com/watch?v=tPMBriEvolY) | Description, tags (title kept) | 12 | |
| [Partition of India](https://www.youtube.com/watch?v=Wt18Fc_tR0k) | Title, description by creator; "?" removed from title | 4 | |
| [Night of the Long Knives](https://www.youtube.com/watch?v=129w1u5Enfg) | Title, description by creator; "?" removed from title | 13 | |
| [Benedict Arnold](https://www.youtube.com/watch?v=KEn08hdDibs) | Title, description by creator | 5 | |
| [Julius Caesar](https://www.youtube.com/watch?v=2gpDyfJ0TMQ) | Title, description by creator | 17 | |
| [Sykes-Picot](https://www.youtube.com/watch?v=KENaF79-V50) | Title, description by creator | 6 | |

Still to do by hand: new movie-poster thumbnails, pinned comments, "Altered or synthetic content: Yes", full playlist links.

## 2026-12-24: Retention upgrades and moving chapter titles

Added `SYSTEM/RETENTION-UPGRADES.md` (approved by Hassan for Video 48 on); linked from the run book and the Video 47 blueprint.

## 2026-12-24: Video 48 (Oleg Penkovsky) finished

First video with the five retention upgrades and the moving chapter titles. Engine in `SYSTEM/engine/v48/`, package in `videos/48-oleg-penkovsky/`. Not uploaded: it goes out with the batch 44 to 50.
