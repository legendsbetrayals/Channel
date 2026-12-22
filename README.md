# Legends & Betrayals: Channel Archive and Production System

YouTube: [@LegendsBetrayals](https://www.youtube.com/@LegendsBetrayals): cinematic dark-history documentaries about the betrayals that shaped history.

This repository is the channel's backup brain. It holds:
1. **The production system**: the exact, current instructions for scripting, recording, editing, sound, SEO, thumbnails and uploading (`SYSTEM/`).
2. **The engine code** that built the approved reference video (video 43) (`SYSTEM/engine/v43/`).
3. **Every video's record**: scripts, SEO packages, thumbnails notes, gate reports (`videos/`).

> **Status (22 Dec 2026).** Video 46 "Richard Sorge" v4 is the approved standard since 23 Dec 2026 (production skill, "Approved style: video 46"). Current engine: `SYSTEM/engine/le2/` + `SYSTEM/engine/v46/`. Full workflow, folders and status: `SYSTEM/WORKFLOW-2026-12.md`; handoff: `SYSTEM/HANDOFF-2026-12-22.md`. Video 46 v4 passed the full gate on 22 Dec 2026 (21 of 21, `videos/46-richard-sorge/gate-report.md`), engine in `SYSTEM/engine/v46/`; approved by Hassan 23 Dec 2026. Batch plan: videos 44 to 50 are uploaded and scheduled all at once, when all are completed; none goes up before that.
>
> **Older status (11 Dec 2026).** Video 43 "Napoleon's Marshals" (v4) was approved by the creator as the reference video: look, pace, sound and structure. Every video from now on follows the system below, and is made right the first time in one production day.

---

## The two rulebooks (the only source of truth)

| File | Covers |
|---|---|
| [`SYSTEM/skills/legends-betrayals-production/SKILL.md`](SYSTEM/skills/legends-betrayals-production/SKILL.md) | Everything from topic to finished video file: the rules gate (G1–G24), weekly factory, script design and writing, recording, voice editing, picture, face-cam, devices and explainers, captions, maps, sound, music, render, QA, delivery |
| [`SYSTEM/skills/legends-betrayals-video-package/SKILL.md`](SYSTEM/skills/legends-betrayals-video-package/SKILL.md) | SEO and upload: keyword research, title, description, tags, chapters, playlists, pinned comment, the movie-poster thumbnail system, file names, YouTube Studio settings, re-optimising old videos |

These two files are **word-for-word copies** of the live Claude skills (`legends-betrayals-production` and `legends-betrayals-video-package`). If the live skill and this copy ever differ, the live skill is newer: copy it here the same day.

**Retired (do not use):** `legends-engine-start`, `legends-betrayals-netflix-edit`, `video-making` (for this channel), the old `templates/` and `tools/video-engine/` folders (removed 11 Dec 2026), and the engine code inside `videos/41-*` and `videos/42-*` (kept only as history). Everything they said is either inside the production skill or was replaced by it.

## Start here

- [`SYSTEM/00-START-HERE.md`](SYSTEM/00-START-HERE.md): the run book. One video, step by step, from topic to scheduled upload, with every tool, account route, file location and check.
- [`SYSTEM/ENGINE.md`](SYSTEM/ENGINE.md): the v43 engine: what each script does, the order to run them, inputs and outputs, dependencies.
- [`SYSTEM/feedback-ledger.md`](SYSTEM/feedback-ledger.md): every correction the creator has ever given, with the skill section and gate test that now prevents it. It only grows.
- [`SYSTEM/THUMBNAIL-CHECKS.md`](SYSTEM/THUMBNAIL-CHECKS.md): thumbnail checks.
- [`SYSTEM/templates/`](SYSTEM/templates/): per-video templates (checklist, design plan, status).

## Repository layout

```text
README.md                 This file
changelog.md              Changes to live videos and to the system, with results
VIDEO-ORDER.md            Video numbering and order (call-backs only to lower numbers)
SCRIPTS-43-46.md          Index of scripts 43-46
SYSTEM/
  00-START-HERE.md        Run book: one video end to end
  ENGINE.md               The v43 engine and how to run it
  feedback-ledger.md      Every correction, its skill section and gate
  THUMBNAIL-CHECKS.md     Thumbnail checks
  skills/
    legends-betrayals-production/SKILL.md     Production rulebook (verbatim)
    legends-betrayals-video-package/SKILL.md  SEO + upload rulebook (verbatim)
  engine/v43/             Code that built video 43 v4 (see ENGINE.md)
  templates/              checklist.md, design-plan.md, status.md
videos/
  43-napoleon-marshals/   The reference video: final narration, scene plan, gate report, credits, status
  YYYY-MM-DD-topic/       Published videos: script.md, seo-package.md
  upcoming-topic/         Scripts and packages not yet published
```

## The pipeline at a glance

| Step | Who | Output | Rules |
|---|---|---|---|
| 1. Topic and package concept | Claude | keyword, Western hook, title idea, thumbnail concept, key object | production 2.2, package 1 |
| 2. Research | Claude | sources, hard details, real quotes, real portraits | production 2, 3.10 |
| 3. Design plan | Claude | `design-plan.md`: story type, signature devices, explainer map, density map, face-cam placement, real portraits, palette, music | production 3.0 |
| 4. Script | Claude | master script (scene-locked), Voiceover tab, Face-cam tab; scorecard + bored-viewer pass; fact-check | production 3.1–3.12, 3.3a |
| 5. Picture sheet | Claude | one page: faces, palette, devices, face-cam look, music plan | production 5.3d |
| **Approval 1** | **Creator** | script + picture sheet: "ok" | |
| 6. Recording | **Creator** | voiceover + face-cam lines, one sitting, iPhone 4K60 green screen, Lark mic | production 3.4, 3.6a |
| 7. Voice | Claude | Adobe Enhance (one run), accurate cut, one-voice pass, word-for-word match | production 4 |
| 8. Timed scene plan / events | Claude | `events.json`: every shot, device, caption, action and its sound | production 2, rules gate |
| 9. Assets | Claude | clips and stills (Artlist in the creator's Chrome, free Unlimited), character voices, maps, devices, vintage cards | production 5, 3.9, 6.9a |
| 10. Face-cam | Claude | ultra-HD 4K key, side stage | production 5.8, 5.8a, 5.8b |
| 11. Render + mix | Claude | 2560×1440 master, scored music, SFX in level windows | production 5.7, 7 |
| 12. Gate + reviewer | Claude | `gate-report.md` (G1–G24 all PASS), independent review fixed | production rules gate, 9 |
| 13. Delivery | Claude | `L&B/Finalized Videos/<file name>.mp4` + one-page report | production 10 |
| **Approval 2** | **Creator** | watches the final | |
| 14. Package + upload | Claude | SEO package, 3 thumbnails, subtitles, scheduled upload | package skill |
| 15. Learning loop | Claude | 7-day report | production 9 |

The creator does three things only: approve the script and picture sheet, record, and watch the final.

## Standing rules (short form; full text in the skills)

- Reply in short, plain English. No mid-process reviews: only the script, the picture sheet and the final go to the creator.
- Never ask the creator to upload, log in or click: everything is logged in his Chrome. Never type passwords.
- Artlist: generate only in the creator's browser tab (free Unlimited route); the connector is for reading prices and the balance only. Budget 2,500 credits per video, hard cap 3,000; log every paid generation in `credits.md`.
- Never use the cloned "Hassan voice" for narration or face-cam lines.
- Never save into the Mac's main Downloads (Chrome saves to `L&B/Downloads`). Ask before deleting any of his files. Keep only the latest final. Use nothing from the former editor.
- A video with any gate FAIL is not delivered.

## Packages and history

Each `videos/` folder keeps the SEO package exactly as published. `changelog.md` records every change to a live video with views before and after.
