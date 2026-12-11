# Video 43 pilot (rebuild under the updated skill) — status
Source material (no re-recording, creator's instruction 9 Dec 2026): vo.wav (9:05 narration), face43.mp4 (face-cam), th.wav / arr.wav (cloned-voice lines and arrangement), 94 clips in eng/clips, engine v43 in /home/claude/v43/eng.
| Step | State | Output | Next action |
|---|---|---|---|
| 1 Audit material | done | this file | - |
| 2 Adapted master script (change sheet) | approved by creator; fact-check done (claims.md) | script-changes.md | fact-check new lines, then L-ID master |
| 3 Picture sheet (palette, faces, scene list) | not started | - | after script ok |
| 4 Engine upgrade + BUILD-STATUS.md | not started | - | fonts, caption bar, big captions first |
| 5 Assets (4K stills, free clips, board, wall) | not started | - | - |
| 6 Render, mix, QA, reviewer | not started | - | - |
| 3a Character sheet | done (free, Nano Banana 2 2K Unlimited in browser) | stills/char_*.png, refs/char/*_ref.jpg | picture sheet |
| 4b New voice lines tightened + EQ-matched | done | audio/new/tight/eq_*.wav | mix |
| 6 Arrange/clean: 5 restarts cut (L016,L023,L046,L064,L087) via word-timed ASR | done | audio/arr_clean.wav, sentences_clean.json | timeline |
| 3b Scene stills (38) | done (free, browser, Nano Banana 2 2K) | stills/scene/*.png | picture sheet |
| 3c Picture sheet | sent for approval | https://claude.ai/artifact/L7q7uBLeWG7MpH8q6VWqio | wait for creator OK; meanwhile character voice lines + engine |
| 8a Living campaign map engine | built, Leipzig test reel sent | maps/livemap.py, maps/m_leipzig.py, maps/test_leipzig.mp4 | tune (Napoleon dim, smoke), then 7 more map lines; regenerate Bernadotte ref (actor likeness) |
| 6b VOICE SOURCE FIX | done | audio/voice48_clean.wav (48 kHz from _work/arr2), words48_clean.json, sentences48.json | arr.wav/arr_clean.wav are 16 kHz ASR copies: NEVER use for the mix. 4 restarts cut (L016,L046,L064,L087); L023 already clean in arr2 |
| 8a fixes | done | Napoleon greys out after loss; denser drifting smoke; test_leipzig.mp4 v2 | Bernadotte ref: 2 new browser candidates still look actor-like; keep trying |
| 3d Bernadotte face replaced (actor likeness) | done | stills/char_bernadotte.png (952c13fe), scene/s_bernadotte_crown.png (62024e03), maps/med/bernadotte.png | - |
| 8b All 9 living maps rendered | done | maps/out/av_*.mp4, maps/map_reel.mp4; picture sheet v2 published | next: character voice lines, engine (caption bar, intros, board, finale, Index, green screen), full render |
| 9 FINAL RENDER v1 (pilot) | delivered 10 Dec 2026 | L&B/Claude Work/43 Napolean/Finalized Videos/napoleon-marshals-betrayal-43-pilot.mp4 (2560x1440, 11:04, -14 LUFS, sha fe74c402720720f7) | creator review; old final napoleon-marshals-betrayal-43.mp4 still in folder (ask before deleting) |

## REBUILD v4 (10 Dec 2026, under the updated skill)
- v3 (voice fixes) rendered, NOT delivered: superseded by the rebuild.
- feedback-ledger.md written to L&B/Claude Work.
- Next: gate.py (G1–G19) + checklist.md → re-cut voice to pull quotes out for character voices → face-cam ingest/key test frame → creative pass + scene plan → picture sheet to creator.
- 10 Dec 18:28: face-cam two-matte key + HDR ingest proven on a 4K frame (facecam/keyer2.py, look.py). Scene plan v4 (plan_v4.py, 196 scenes). Quotes verified for voicing (6). Picture sheet v4 published (artifact 68e54f6c) — WAITING FOR APPROVAL.
- After approval: gate.py; generate 23 new + 17 image-to-video in Artlist Chrome; voice auditions; build.

## v4 build progress (10 Dec 19:45)
- voice_v4.wav built (678.6 s): narrator quotes cut, V1-V6 inserted, ASR checked; "martyr" line removed (unverified); L084 cut after "blindfold" so legend part goes; tmap4.json + timeline4.json.
- clips copied to pilot/v4assets/v_*.mp4 (26); new stills to stills/scene/n_*.jpg (22).
- old renders cleared with creator's OK (5.6 GB free).
- face: L073/L085/L099/L100 still processing (proc_face pid 440).
- 10 Dec ~21:00: shots4 (215 scenes), caps4, mix4 (new Epidemic music + 18 SFX), gate.py G1-G19 built; render4 running in 9 chunks (r4/). Gate fails only G16 (face-cam share, recording-limited).
- 10 Dec 22:50: FINAL v4 done: build/final_v4_1440.mp4 (2560x1440, 678.3 s, -14.0 LUFS, TP -1.5, md5 210635135bc9d0a35672a1509792e9be). Gate: all pass except G2 (deliberate 'the' cut in L083, crossfaded), G13 (title card hold, by design), G16 (face-cam 7.7%, recording-limited), G17 partial.
- Transfer to Mac: 3 parts uploaded (file uuids 2cb876ad / 54bcb409 / c67af8f0); commit to _work/transfer failed: Mac went offline. Next: commit parts, cat into Finalized Videos/napoleon-marshals-betrayal-43-pilot.mp4, check md5.
- 11 Dec 08:45: delivered to Finalized Videos/napoleon-marshals-betrayal-43-pilot.mp4 (md5 verified). Approved by the creator as the reference video; never to be re-edited.
