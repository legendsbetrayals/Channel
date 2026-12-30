# Thumbnail method (Hassan, 30 Dec 2026)
His words: "Now these are awesome thumbnails" and "save this kind of rule to give me this kind of best thumbnails ever for all video, save this it is really important".

**The bar:** the Spartacus set (Video 52) and the Anne Boleyn set (Video 53). Copies: `/mnt/project-files/thumbnail-models/` and `L&B/Claude Work/thumbnail-models/`. Open all six before starting. Repeat the method, never the ideas: every video gets new symbols from its own story.

## Step 1: find the idea (most of the work)
1. Look at the best-performing thumbnails on the topic (vidIQ outliers) and at the six models.
2. Finish this sentence for the story: "The viewer sees something that the person in the picture does not." That gap is the click.
3. Write at least six ideas and keep three. Each is ONE symbol of the betrayal that works without words. The approved ones, as patterns to learn from:

| Pattern | Spartacus | Anne Boleyn |
|---|---|---|
| Love hides the threat | | the king smiles and holds her, the sword behind her back |
| Everyone around is guilty | hands with silver, a letter, a dagger and a chain | hands take the crown, point, hold the warrant and the sword |
| The hidden truth | a golden mask lifted off his face | her frightened eye reflected in the blade |
| Left alone | his army walks away behind him | |

4. Throw an idea away if it is a portrait beside an object, needs explaining, or only shows an event.
5. A, B and C each use a different symbol, phrase, layout and jacket. A is the strongest.
6. The picture must be true to the story. A symbolic picture is fine; a false claim is not.

## Step 2: write the phrase
- Two to four words: a secret, a contradiction or "who did it?" ("LOVED HER / TO DEATH", "WHO WANTED / HER DEAD?", "ALREADY / GUILTY", "THE REAL / SPARTACUS", "WHO SOLD / HIM OUT?", "HIS OWN MEN / LEFT HIM").
- The phrase and the picture need each other. Do not repeat the title's words, except a name.

## Step 3: make the scene (Google Flow, Nano Banana 2.1, 16:9, 0 credits)
- Add the character's picture from the video as the reference, so it is the same face as in the video.
- Make two takes of each idea. If the face or the hands are wrong, make more. Download at 2K.
- **Prompt, always in this order:**
  1. "Use the exact same [person] as in the reference image: same face, same [clothes and objects]. New picture: cinematic movie poster key art, photorealistic, one [chilling / very simple, striking] image."
  2. The person: "in the centre of the frame, very large, head and shoulders, face about half of the picture height, looking straight into the lens with wide wet eyes full of quiet dread, one tear, lips slightly parted."
  3. The symbol: who holds what, where, "large and close", "fully visible to the viewer", "not touching anyone".
  4. The light: "warm orange fire glow and flying sparks on the left, cold blue smoke on the right, strong warm rim light, face brightly lit, razor sharp eyes and skin texture, rich deep colours."
  5. Free room: "The top left quarter is only dark smoky background. The right 30 percent of the frame is only dark blurred background with nobody in it."
  6. "Correct hands with five fingers. No blood, no text, no watermark."
- Never write "laughing", "screaming" or "shocked". The full prompts that worked are at the end.

## Step 4: make his portrait (Flow, edit of an approved portrait)
> Edit this photo. Keep the man's face, head, hair, glasses, beard, skin and expression exactly pixel for pixel as in the photo: same face width, same jaw, nothing slimmer or puffier. Change only two things. First, his clothes: a plain [colour] T-shirt under an open worn [jacket], casual. Second, the object in his hand: he now holds up at chest height [small object from the story] between his fingers, natural hand with exactly five fingers. Both shoulders in frame, same tight head and shoulders framing, plain dark background, soft key light on his face, sharp, no text.

The object belongs to the story and to that version (broken pearl necklace, small gold crown, sealed letter). Compare his face with My Face Pics.

## Step 5: build it (`SYSTEM/engine/v53/thumb`: `mattesn.py`, then `mk53n.py`; copy both for the next video)
- 2560x1440 canvas, saved at 1280x720. Scene on the left, glowing torn paper edge, him on the right with nothing of him over the edge.
- Two cards top left: white on red, then black on yellow, Anton, slightly tilted, the yellow one bigger. Text about a fifth of the picture height. No card over a face, a blade or a hand.
- Faces and the symbol are the brightest things. Background darker, but fire and blue still visible (`bg` brightness about 1.45 to 1.9 for dark pictures).
- Cut the people out cleanly. Dark cloth on a dark background (veil, hair, cap) gets a hand-drawn soft edge, as in `HARD` in `mattesn.py`. Zoom to full size and look for jagged lines.
- Tone down shine or make-up that looks artificial.

## Step 6: judge it honestly before he sees it
1. All checks in `THUMBNAIL-CHECKS.md`.
2. At 168x94 pixels: the words, the face and the symbol are clear in one second.
3. Beside the six models at that size. If one looks weaker, make that idea again. Two sets of Video 53 failed here before the third was right.
4. Ask: "Would a stranger ask a question on seeing this?" If not, go back to step 1.
5. Full size: hands, eyes, jewellery, cut-out edges, spelling. Under 2 MB.
6. Show him all three with one recommendation.

After publishing, write the click rate and the Test & Compare winner here, so the method follows real numbers.

## Full prompts that worked (Video 53)
**A, love hides the threat**
> Use the exact same woman as in the reference image: same face, same Tudor French hood with pearls, black velvet gown, pearl necklace. The king is Henry VIII as in the reference: heavy broad face, short red-gold beard, black feathered jewelled cap, rich red and gold doublet. New picture: cinematic movie poster key art, photorealistic, one chilling moment. The young queen in the centre of the frame, very large, head and shoulders, her face about half of the picture height, facing the camera, looking straight into the lens with wide wet eyes full of quiet dread, one tear, lips slightly parted: she already knows. The king stands close behind her on the left, large, his cheek beside her hood, looking at her with a tender loving smile, one ringed hand resting gently on her shoulder. In his other raised hand, on the far left, behind her back where she cannot see it but fully visible to the viewer, he holds a long polished steel sword upright, catching bright golden light, not touching anyone. Background: dark stone Tudor hall, big warm fire and flying sparks, cold blue smoke on the right. Strong warm rim light, both faces brightly lit, razor sharp eyes and skin texture, rich deep colours. The top left corner is only dark smoky background. The right 30 percent of the frame is only dark blurred background with nobody in it. Correct hands with five fingers. No blood, no text, no watermark.

**B, everyone around is guilty**
> Use the exact same woman as in the reference image: same face, same Tudor French hood with pearls, black velvet gown, pearl necklace with a gold letter B. New picture: cinematic movie poster key art, photorealistic. The young queen in the centre of the frame, very large, head and shoulders, her face about half of the picture height, facing the camera and looking straight into the lens with intense wet eyes, one tear on her cheek, strong and afraid at the same time. Around her, large and close, the hands and arms of four different men reach in from the edges, their faces hidden in darkness: from above, a rich red and gold king's sleeve with jewelled rings lifts a golden crown off her head; from the lower left a black sleeve holds a rolled parchment with a red wax seal; from the left another hand points an accusing finger at her; from the lower right a leather gloved hand holds a long polished steel sword upright, not touching her. Dark navy blue shadows behind, warm orange fire glow and flying sparks. Strong warm rim light, her face brightly lit, razor sharp eyes and skin texture, rich deep colours. The top left quarter is only dark background. The right 30 percent of the frame is only dark blurred background with nobody in it. Correct hands with five fingers. No blood, no text, no watermark.

**C, the hidden truth**
> Use the exact same woman as in the reference image: same face, same Tudor French hood with pearls, black velvet gown, pearl necklace. New picture: cinematic movie poster key art, photorealistic, one very simple striking image. An enormous polished steel sword blade, wide and flat like a mirror, stands vertically in the close foreground just left of the centre, running from the bottom to the top of the frame, held upright by a black leather gloved hand at the very bottom. The young queen is right behind the blade, her face huge, more than half of the picture height, centred: the blade covers a narrow strip beside her face, and her frightened eye is reflected sharp and clear in the shining steel. She stares straight into the lens with wide wet eyes, a tear on her cheek, frozen with dread. The blade edge glows with bright golden fire light. Behind her a burning orange fire glow and flying sparks on the left, cold blue darkness on the right. Strong rim light, face brightly lit, razor sharp eyes, skin texture and steel, rich deep colours. The top left quarter is only dark smoky background. The right 30 percent of the frame is only dark blurred background with nobody in it. The sword does not touch her. Correct hand with five fingers. No blood, no text, no letters on the blade, no watermark.
