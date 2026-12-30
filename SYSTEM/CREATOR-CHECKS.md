# Creator checks: must pass before Hassan sees any video

Made from Hassan's corrections of Video 52 on 29 December 2026. In his words: "save all of these in your QA checks so that you dont make mistakes in next videos at all, it shall pass through QA strict checks first then comes to me".

They run inside the gate script of every video (`SYSTEM/engine/creator/creator_gate.py`, called from `gateNN.py`; settings for each video in `creatorNN.py`, example `SYSTEM/engine/v52/creator52.py`). They measure the FINISHED file. One FAIL means the video is not sent, not even as a watch copy.

| ID | Check | His words | How it is measured |
|---|---|---|---|
| C01 | Clean voice, no film effect | "remove the film effect from my voice because i am not clearly audible in it for some words" | The voice in the mix must follow the waveform of his raw take in every line (0.80 or more). Pitch change, warmth or echo breaks the match. |
| C02 | No word or place said twice in a row | "you have captured and added my mistake as well"; "at 11:35 i used capua word twice" | Every line is heard again in the finished file. Doubled words are searched inside each line and across two neighbouring lines. |
| C03 | Word by word against the script | "the cuts were not fully correct"; "check the cuts properly" | Every extra, lost or changed word is listed. Each one is repaired, or listened to and explained in writing. |
| C04 | Intro card for every character, story-tellers included | "add intro cards of characters like crixus"; "plutarch shall be introduced as well" | Every name in the script must be sorted. A card with a picture comes within 6 seconds of the first mention. |
| C05 | Caption for every area and country | "add captions for area and country names" | Every spoken place has a place caption or map label on screen. |
| C06 | Heavy moments hit | "screen get lighter red and splash of blood with SFX for killing and effects like these for heavy moments" | Every line with a killing, execution or crucifixion has a red screen, blood splash or slash, each with its sound. Stylised, no gore, at most 2 flashes a second. |
| C07 | No talking mouth under a character voice | "dont use the talking character video instead use a cinematic image very visually heavy no mouth movement, it doesnt sync and looks cheap" | Only stills, or clips checked by eye with no talking face, under a quote. |
| C08 | End screen boxes empty | "dont use thumbnail images in end screen cards, those shall be empty because you have to select those on youtube" | The picture inside both boxes is measured in the last seconds. |
| C09 | Captions all the way through | "add more captions" | Never more than 15 seconds without words on screen; only the labelled-free big scenes may go longer. |
| C10 | Blood splash is heard | Hassan, 30 Dec 2026: "the blood splashing coming on screen for killing screen is perfect but it should also be coming with blood splashing SFX" | Each splash plays a real recording, lands just after the word, and measures within 6 dB of the voice (E01 in `gate53.py`). A sound in the event list is not enough: its level is measured. |
| C11 | Creative full-screen effects on other big events | "you can use this kind of shots for other events as well not killing & blood but can be more events that can use more creative effects like this as well" | At least 5 different ones per video, each made for its own line, each with its own audible sound (E02). Built in `fx53.py`: tear (next picture behind the rip), mud on the lens, frost, burning frame, breaking glass, gold burst. Each at most twice; invent new ones that fit the next story. From Video 54 on, EVERY big moment has one (Hassan, 30 Dec 2026: "new creative effects at all big moments with proper SFX must"): list the big moments in the scene plan and write the effect and its sound beside each. |
| C12 | No broken pixels in moving clips | "it looked th epixel were so much broken, cant you use 1080p unlimited model if any for heavy shots" | Look at every clip at full size before it goes in: armour, crowds, faces and hands. Seedance 1.0 Pro Fast is not used for heavy movement: crowds, horses, fights and fast action go to Kling 2.5 Turbo Pro, 1080p, Unlimited. Sharpen lightly once, never three times. Master at crf 18 with a 10 Mbit/s cap. |
| C13 | Signature scenes, from Video 54 on | "when there was people doing down on ladder they made and ladder coming down and changing in to new scenes, this was an awesome effect"; "more than 3 to 4 times in the video one shall be must in start of vdieo" | At least five scenes where the story's own object carries the viewer into the next scene without a cut: one in the first 40 s, one in every quarter, each a new idea, each with its own sounds. Plan and code: [`SIGNATURE-SCENES.md`](SIGNATURE-SCENES.md). |
| TH | A thumbnail with a reason to click | "the thumbnail doesnt give a reason to click on it, can thumbnail phrase be more better as The Real Spartacus" | The phrase promises a secret or asks who did it. A stranger must want the answer. The picture shows that secret (a mask lifted, hands with the bribe). Checked at 168 pixels. |

**Replaced rules:** the "Voice 2: Film" sound and the "AI clip under character quotes" are no longer used.

**Voice settings now:** `cinevoice.py` mode `clean` (light clarity and levelling only), music 13 dB down under speech.

**Wrong word in a recording:** first look for a clean take of the right word in his own recordings and use that. Tell him what was done.
