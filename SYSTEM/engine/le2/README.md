# le2 engine (Video 44–46 era), current engine for the Video 45 template

Restored on 22 Dec 2026 after the cloud workspace was reset.

| File | State |
|---|---|
| core.py, elements.py, explain.py, maps.py, render.py, qa.py, t_map.py | From the 19 Dec backup (le2). Check against what plan45/make45 import; add missing helpers if a call fails. |
| cutext.py | CU-locked text styles (Inter Black, Instrument Serif, Playfair yellow keyword, JetBrains Mono). |
| facekey4k.py | 4K green-screen keyer: `python3 facekey4k.py <src.mov> <out_prefix> <t0> <t1>` → `<out>_fg.mp4` + `<out>_al.mp4`. Run in foreground chunks of ~20 s; two in parallel max (memory). |
| parallax_v1.py | OLD warping version. Do NOT use as is. Rewrite as v2 (spec below). |
| annot.py | On-image marks (whole-body glow, ring, arrow, path, stamp, focus, tear, counter). Rebuilt 22 Dec with the v46 fixes. |
| ../v45/plan45.py, make45.py | The approved Video 45 timeline + maker. Copy to planNN/makeNN for each new video. |

## Parallax v2 spec (rewrite this as parallax.py)
- `build(still)`: rembg isnet mask, threshold >110, keep blobs >0.6% of the frame, MORPH_CLOSE 25, fill contours → solid rigid cut-out.
  - Coverage outside 0.03–0.30 → no subject (plane scene, haze drift only).
  - Cache `.px2/<name>_fg.png` (BGRA) and `_bg.jpg`. The bg is an NS inpaint of a 23 px band, or a CLEAN PLATE from Flow: ECC-align, colour-match on the outside area, blend only in the dilated subject band.
- `Parallax(still, dur, k, dramatic=False)`: moves cycle by k: dolly_in, truck_right, crane_up, dolly_out, rack_focus, truck_left, crane_down, push_diag. DOLLY_ZOOM only if dramatic.
  - Zoom ≥ 1.07, no rotation, BORDER_REPLICATE.
  - The subject uses the same transform plus a tiny extra scale about its base anchor.
  - Rack focus blurs the bg up to sigma 3.1.
  - Store `self.Mb` (the bg 2x3 matrix) each frame for annot.py.
