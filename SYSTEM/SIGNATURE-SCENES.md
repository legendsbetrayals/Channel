# Signature scenes (every video from Video 54 on)

Hassan, 30 December 2026, about Video 52 (Spartacus): "you added one best effect in spartacus video when there was people doing down on ladder they made and ladder coming down and changing in to new scenes, this was an awesome effect, now dont take it literally but generalluy, i loved that effect alot, same kind of best creative templates hall be used in every video with new and related creavitity always [...] try to add such kind of effect more than 3 to 4 times in the video one shall be must in start of vdieo to grab attentioon and then coming at proper moments for retention grabbing and best." Start: "yes okay start using it from video 54". Videos 52 and 53 stay as they are.

## What it is
One object or movement FROM THE STORY carries the viewer from scene to scene without a cut. In Video 52 (2:27 to 2:37) the camera leaves the men twisting vines, goes over the cliff edge with the ladder, passes the climbers and lands with the bundle of swords. The viewer never sees a cut and wants to know where it ends.

Why it works: something close to the lens keeps moving (two ropes), every stop shows a new scene, each stop falls on the word that names it, one light and one mist tie the pictures together, and every stop has a real sound (rustle, rope, falling stone, iron, thud).

## The rule
- **At least five per video**, each a different idea. One is the long one of 8 to 15 s (check U04); the others take 3 to 8 s.
- **One in the opening**, inside the first 40 seconds, on the strongest object of the story.
- The others come where viewers leave: before a twist, at a change of place or time, in the middle of a long explanation, just before the biggest betrayal. At least one in every quarter, at least 45 s apart.
- **New and related every time.** The idea comes from this story's own object, place or action. Never a ladder again, and never an idea from an earlier video: `engine/creator/signature_used.json` lists them all. The camera moves below may return; the object, pictures, foreground and sounds may not.
- **At least three sounds of its own**, each heard, each on the frame where the thing happens.
- No words on screen while the object moves, except a place or name that has to be there. Not under the two claps, not inside the silent shots, not under a character's voice.
- It must help the line. If the voice does not follow the object, choose another moment.

## How to plan it (before any picture is made)
1. List the story's ten strongest objects and movements (a letter, a river, a key, blood in water, a falling crown, a running horse).
2. For each: where does it start, what does it pass, where does it land? Keep those whose end is a reveal.
3. Choose five that do not feel alike: different direction, speed and feeling.
4. Write them in the scene plan: name, line, start, stops with their words, landing, what runs past the lens, sounds. Copy the one-line idea into `signature` in `creatorNN.py`.
5. Order the pictures for the move: the same light and lens in each, and a calm edge where two pictures join (rock, dark, smoke, water). A clip may play in the first and the last stop.

Examples to show the idea, not a list to copy: a letter falls through a palace, floor by floor, into the king's hand; a drop of ink sinks through the page and becomes the river the army crosses; a coin rolls from the traitor's table to the prison door; the camera flies into an eye and out into the memory; a crown stays still while four kings' halls change behind it.

## Build
`engine/creator/signature.py` holds three tested camera moves. New moves are welcome; add them there.

| Move | What it does | Good for |
|---|---|---|
| `Travel` | the camera follows something through a world made of several pictures, in any of four directions | ladder, river, road, corridor, fall |
| `Through` | the camera flies into an opening and lands in the next scene, which is seen inside from the start | keyhole, window, seal, eye, wound in a wall |
| `Carry` | one cut-out object stays in view while the worlds change behind it | ring, sword, crown, coin |

- `near=` draws what runs past the lens. Always use it with `Travel`: it gave the ladder its depth.
- The original, with the stops tied to spoken words: `LongShot` in `engine/v52/scenes52.py`.
- Look at one frame per 0.3 s before rendering: no half person in a join, no face behind a rope.

## Check C13 (in `creator_gate.py`, measured on the finished file)
Fails when there are fewer than five, none in the first 40 s, a quarter without one, two closer than 45 s, an idea used before, a cut inside the move, fewer than three own sounds, a sound more than 24 dB under the voice, or an idea that is not written down. Settings in `creatorNN.py`: `video=54`, `signature={'name': 'idea'}`, `fx_stem=`, `voice_stem=`. After delivery add the names to `signature_used.json`.
