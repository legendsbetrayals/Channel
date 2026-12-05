# Video 41: Genghis Khan & Jamukha (production log)

## Source
- Mac: L&B/Claude Work/41 Genghis & Jamukha/Video 41.MOV (4K 60p HEVC, iPhone HDR HLG, green screen, 13:08)
- SDR proxies: work/sdr_NN.mp4 = 40 s pieces (piece i starts at i*40 s), 2560x1440 30p, tone-mapped (scale first, then zscale linear, hable, bt709). Encoder: work/seg.sh, one piece per device_bash call (~136 s each; background jobs die between calls).
- voice: work/voice41.wav (48k mono); words41.json = faster-whisper small (/tmp/wm/small, raw f32 16k input)
- keep41.json = kept ranges (original times), 657.9 s total. Cuts: retakes at 40, 104/109, 127, 180, 209 (silence), 235, 283, 428, 536, 547-561, 643-680, 682-695; end 784.0
- Caption fixes: Taimujin -> TEMÜJIN; market/markets -> MERKIT(S); Carriot(s) -> KEREIT; Togoral/Taughral -> TOGHRUL; Balchut -> DALAN BALZHUT; Gurhan -> GÜR KHAN; Neyman -> NAIMAN; Changi/Jengiz -> GENGHIS; under/won -> ANDA/ONE; sheared -> SHARED; step -> STEPPE; Something -> SOME THINK

## Cast (Artlist Nano Banana sheets, folder "41 Genghis & Jamukha", project Untitled; refs/ on Mac)
t_boy 01a24653-a105 | j_boy 01a24653-a9f0 | t_young 01a24653-b341 | j_adult 01a24653-bce7 | borte 01a24653-d08f | toghrul 01a24653-ddeb | genghis(1205) 01a24655-0e35 | j_captive 01a24655-1955
Credits used so far: 1040

## Status (5 Dec, ~20:00 PKT)
- DONE: proxies, transcript, cuts, cast (8), set plate (ger), score (4 instrumental Lyria cues, 2,400 credits incl. the vocal set redone as instrumental), foley (Epidemic: horses, wind, fire, arrow, war drum, battle), engine adapted (face41 key/grade/relight/set, cam angles, caption fixes, silence-checked gap tightening), config (128 shots, 44 caps, 4 acts, maps), first mix (median 14 dB, bed lowered to -19 for the final), package.md + thumbnails-abc.md.
- BLOCKED: Artlist signed out in Chrome AND the built-in browser, so the 84 clips in clips41.py can't be generated (Unlimited is UI-only).
- Credits used: 3,570 (8 sheets + set 1,170; music 2,400 incl. the redo).
- NEXT: generate clips (attach cast sheets as @img refs) → clips/ → render chunks → remix → QA → deliver to Finalized Videos.
