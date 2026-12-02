# The realistic explainer format

A 30 to 40 second vertical Short: "What happens inside the <object>". A real everyday object, cut open, shown working. Calm narrator. No people.

## Five beats
1. **The promise, with the object from outside.** "This is what happens inside your door lock, every time you use your key."
2. **The one part that wants to move.** Name it in plain words (a cylinder, not a plug).
3. **What stops it.** Parts come in one by one, each with a sound.
4. **The trick.** The exact thing that lets it work. Mark it on screen (a glowing line).
5. **The failure.** The same thing with one detail wrong. End on a short dry line.

## Script rules
- 95 to 115 words. One sentence per line in `story.json`. Add `"mode": "real"`.
- Plain words. No part names that a viewer does not know.
- Every line must be a thing the camera can show. If a line has no picture, cut it.
- Check every fact against a source before you build. A wrong mechanism is worse than no video.

## Picture rules
- Real sizes in centimetres. Real materials: `R.metal(...)` for metal, `R.pbr(...)` for scanned wood, walls and floors.
- One cutaway: remove the half of the object on the camera side with `R.cut`.
- Macro camera: 85 mm lens, f/5.6 to f/8, a slow push on every shot.
- The subject sits in the upper half. The captions are at 66% of the height.
- Parts move from real rules (a pin rides the key), not from hand-set keyframes.

## Topic check
An object everybody owns. A hidden mechanism with 3 to 6 moving parts. Parts made of simple shapes: cylinders, boxes, plates, springs.
Good: lock, zipper, ballpoint pen, stapler, light switch, tap, lighter, tape measure. Bad: anything with liquid, cloth, fur or a face.
