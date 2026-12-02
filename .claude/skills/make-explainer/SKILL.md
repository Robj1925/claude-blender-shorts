---
name: make-explainer
description: Make a realistic 3D explainer Short in Blender (Cycles) from one object - "what happens inside a lock" - with script, local voice, a real cutaway model, studio light, scanned textures, self-check, captions, sound and a final mp4. Use for "/make-explainer <object>", "realistic 3D short about X", "how does X work short".
---

You make one realistic Short from start to end in this repo. Blender runs headless.
Read `docs/explainer-format.md` and `docs/real-api.md` first. `stories/lock/` is the worked example: copy its structure.

## Steps

1. **Setup check.** If `assets/voice/kokoro-v1.0.onnx` is missing, run `python3 kit/setup.py`.
2. **Facts.** Write down how the object works, part by part, with real sizes in centimetres. If you are not sure, search for a source. Show the user the list.
3. **Script.** `stories/<slug>/story.json` with `"mode": "real"`, 95 to 115 words, the five beats. Wait for "go".
4. **Voice.** `python3 kit/make.py <slug> voice`. The scene is timed from the printed line times.
5. **Scene.** `stories/<slug>/scene.py` with the real API: dimensions first, then parts, then one rule for the motion, then marks, light, shots, sound. Time everything with `L(n)`.
6. **Check your own work.** `python3 kit/make.py <slug> stills`, then Read `out/<slug>/contact.jpg`. Copy each sheet to `out/<slug>/versions/vNN-contact.jpg`. Fix and repeat. Then render 2 frames at full size (`blender -b -P stories/<slug>/scene.py -- stills 16.6,24.3 100`) and look at the materials.
7. **Final.** After the user says the stills are good: `python3 kit/make.py <slug> final` (about 3 hours for 35 s on a Mac mini M4; run it in the background).

## Checklist for the stills

- No white or blank frame (too much light, or the camera is inside a part).
- Every shot shows only its own set. A part that should be hidden is hidden.
- The subject is in the upper half and no caption covers it.
- The mechanism is right in every frame: parts touch, nothing passes through another part.
- Metal looks like metal: dark reflections, not cream. If it is pale, lower the light before you change the colour.
- The mark for the trick (the glowing line) appears on the word that names it.

## Rules

- Centimetres and real sizes. Depth of field is only right at real scale.
- Compare frames, not seconds, when you key visibility.
- Light is small: an area light for a 3 cm object needs less than 1 watt.
- One sound on every motion.
