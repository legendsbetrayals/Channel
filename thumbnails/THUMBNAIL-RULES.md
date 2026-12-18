# Thumbnail v7 rules (approved 18 Dec 2026, model: 47 Ronin)

1. New Flow portrait of the creator for every video, from `L&B/My Face Pics` only (Nano Banana, 9:16, 2K upscale). Different outfit colour, expression, lighting and prop each time. Heroic, real expression. Never a raw screenshot.
2. Story characters are the same as in the video: use frames from the published video as Flow references.
3. Creator sits fully between the divider and the right edge. Nothing crosses the divider. No empty gap beside him: head against the divider, shoulder fills below. Hand and prop never cut.
4. Underline under the impact word, tucked behind the characters. Colour AND shape change from video to video (brush stroke, double line, swoosh, scribble, torn tape, etc.; red-orange, yellow, crimson, white, teal...), always eye-catching and contrasting with the impact text.
5. Hooks: spotlight on the key face (no ring), curved arrow from a large question sticker, cool story side vs warm creator side, background darkened ~50%.
6. Stamp: solid red box, bold white text, white edge, drop shadow, full brightness, never on a face.
7. A (yellow) and B (orange) shown to the creator, then uploaded as an A/B test (Thumbnail only). Scheduled videos: set A, add B after publish. Also save each video's A and B (2560x1440 + 1280x720) in `L&B/Thumbnails for Meta/<video>/` for Facebook/Instagram uploads.

Scripts: `scripts/tt.py` (template) then `scripts/rebuild.py <config.json>` (placement, underline, hooks). Example configs: 47ronin_A/B.json.
