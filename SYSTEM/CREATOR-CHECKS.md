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
| TH | A thumbnail with a reason to click | "the thumbnail doesnt give a reason to click on it, can thumbnail phrase be more better as The Real Spartacus" | The phrase promises a secret or asks who did it. A stranger must want the answer. The picture shows that secret (a mask lifted, hands with the bribe). Checked at 168 pixels. |

**Replaced rules:** the "Voice 2: Film" sound and the "AI clip under character quotes" are no longer used.

**Voice settings now:** `cinevoice.py` mode `clean` (light clarity and levelling only), music 13 dB down under speech.

**Wrong word in a recording:** first look for a clean take of the right word in his own recordings and use that. Tell him what was done.
