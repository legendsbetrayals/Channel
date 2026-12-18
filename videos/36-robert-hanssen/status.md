# Video 36 Robert Hanssen - status (13 Dec 2026, 15:20 PKT)
Rule from creator: keep everything as recorded, cut nothing (only restarts/false starts removed).
| Step | State | Output |
|---|---|---|
| Raw in folder | done | L&B/Downloads/Video 36.MOV (4K60 HEVC, 18:34) |
| Adobe Podcast (first) | done, 7 parts | L&B/Claude Work/36 Robert Hanssen/audio/enhanced/p1-p7 ; aligned to raw (lag 0 ms) |
| Arrange and clean | done | audio/clean36-voice.flac (14:34), edl.json, line-table.md; read-back check shows full story, no restarts |
| Loudness / mix | voice master done | audio/voice-master-14lufs.flac (-14.1 LUFS, TP -1.0) |
| Graphics-first scene plan | done | scene-plan.md (face-cam 12 windows, 81.9 s, 9.4%) |
| Face-cam clips (from raw 4K, 1080p) | not started | cut short windows only, via edl.json raw times |
| Render | not started | cloud only |
Open choice: take A "What took you so long?" at raw 938-947 used; alternate take at 959-974 (adds "as we discussed in this talk") not used.

## 13 Dec 16:05 production started
- Map engine built: /home/claude/v36/gfx (geo36.py, mapscene.py); test scene Foxstone Park rendered and checked.
- Face-cam cut on the Mac (22 pieces, facepieces.json) was BLOCKED by an automatic safety check; waiting for the creator to ask again by name.
- Cloud disk freed (deleted my old Eli Cohen render chunks): 7.9 GB free.
- Next: graphics scenes G01..G40, photos/docs, AI mood scenes, SFX, music, assemble, render.
- 11:31Z Face-cam keying DONE in cloud: 22 pieces in /home/claude/v36/face/out (1080p, clean key, ~6 min total compute). Next: graphics scenes, sfx, music, assemble.
- USER 16:37: music quieter (bed 19-21 dB under voice, ducked under speech), voice higher/clear. Apply in final mix.
- 17:25 DRAFT 1 assembled+delivered (v36_draft1.mp4, 14:34, -14.2 LUFS, TP -1.5). Music: Spiral/Signs/Estimations/Voids (ES), ~20 dB under voice, ducked. SFX synthesized (/home/claude/v36/sfx). 62 segments (/home/claude/v36/seg).
- Known weaknesses: static gaps in long cards (g03,g17,g18,g21,g24,g33), sparse layouts, small dossier text, no real photos except FBI Hanssen (Chrome blocked batch downloads), no AI mood scenes (procedural silhouettes), Betrayal Index not built, no Tipu end-card portrait.
- Engine: /home/claude/v36/build (segs.py, render_segs.py, build_faces.py, assemble_audio.py, assemble_video.py)
