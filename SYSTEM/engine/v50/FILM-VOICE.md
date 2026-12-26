# Film voice and face-cam audio (approved 26 Dec 2026, "Voice 2, Film")

Use this on every long video and Short, in this order:

1. **Adobe Podcast on both voices.** The voiceover and the face-cam audio each go through Adobe Podcast Enhance. Claude does this itself.
2. **Match the face cam to the voiceover** (`voice50.py`): line the enhanced file up with the camera recording (lip sync), then match tone and level.
3. **Film effect on the finished voice track** (`cinevoice.py`, mode `film`). `make50.py` uses it by default (`CINE=film`).
4. **Claps stay raw.** Adobe removes them, so they come from the camera recording and skip the film effect (`keep=`).

| Setting | Value |
|---|---|
| Pitch | 0.970, formants shifted with it |
| Low cut | 48 Hz |
| Bass | +2.5 dB at 120 Hz |
| Mud | -2 dB at 320 Hz |
| Presence | +1.5 dB at 3400 Hz |
| Air | +1.5 dB above 9500 Hz |
| De-esser | 0.3 |
| Tube warmth | 0.22 |
| Parallel compression | 0.30 |
| Room, 0.45 s | -25 dB |
| Long tail, 1.9 s | -33 dB |

Run: `python3 cinevoice.py in.wav out.wav film`

## Uploading to Adobe Podcast without the creator
Chrome's tools cannot pick a file from disk, so:
1. In Finder on the Mac, copy the audio file (Cmd+C).
2. On the Enhance page, add a paste listener that puts the pasted file into the input `#enhance-file-upload` through a DataTransfer and fires `change`.
3. Click the page and press Cmd+V, wait for the result, press Download (it lands in `L&B/Downloads`), and move it to the video's `facecam_raw` folder.
4. Release screen control and close the Chrome tab.

Adobe also removes breaths, so the gate allows waits of .44/.47 s between lines.
