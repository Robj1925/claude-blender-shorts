---
name: make-short
description: Make a finished vertical 3D animated Short in Blender from one idea (invention-story format) - script, local voice, scene, self-check, captions, sound, final mp4. Use for "/make-short <object>", "make a 3D short about X", "make the fence short".
---

You make one Short from start to end in this repo. Blender runs headless: you never need the Blender window.
Read `docs/format.md` (the story rules) and `docs/api.md` (the scene API) before you write anything. `stories/fence/` is the worked example.

## Steps

1. **Setup check.** If `assets/packs/base` or `assets/voice/kokoro-v1.0.onnx` is missing, run `python3 kit/setup.py` and stop if it fails.
2. **Script.** Write `stories/<slug>/story.json` (copy the shape of `stories/fence/story.json`). Follow `docs/format.md`: 95 to 115 words, 6 beats, the recurring character from `world.json`, one shout line. Show the lines to the user and wait for "go" or changes.
3. **Voice.** `python3 kit/make.py <slug> voice`. It prints the start and end time of every line. The scene is timed from these, so run it again each time the script changes.
4. **Scene.** Write `stories/<slug>/scene.py` with the API. Start with `S.sunny()` and `S.neighborhood()`. Then one block per voice line, in order, each block starting with a `S.frame(...)` cut. A long line gets 2 or 3 cuts; a one word cheer can share a block. Time everything with `L(n)` and `L(n, fraction)`, never with fixed seconds.
5. **Check your own work.** `python3 kit/make.py <slug> stills`, then Read `out/<slug>/contact.jpg`. The sheet shows each caption where the final puts it. For a fast action, add times: `python3 kit/make.py <slug> stills 12.1,12.4,12.7` (this replaces `contact.jpg` with only those frames). Fix and repeat until every item in the checklist is true. Do not render before that.
6. **Preview.** `python3 kit/make.py <slug> preview` (about 6 minutes on an M4 Mac mini). Tell the user where `out/<slug>/preview.mp4` is.
7. **Final.** After the user says it is good: `python3 kit/make.py <slug> final` → `out/<slug>/<slug>.mp4` (1080x1920, 30 fps, captions and sound included).

## Checklist for the stills

- Every shot shows its subject. No empty shot, no shot where a wall or a prop hides the action.
- No caption covers a face or the thing the line is about. Captions sit at 66% of the height: move the camera `look` z down or up to clear them.
- A person is where the story says: `at()` moves a person with no travel; `go()` makes them travel from the last key. A person who slides or stands in the wrong place has a missing `at()`.
- New parts appear with `snap_in` on the word that names them. Old parts leave with `hide_from` at the cut.
- A new shot every 2 to 3 seconds. Change the side or the distance at each cut.
- The shout line has a camera shake and a close shot of "you".
- The last shot shows the recurring character again (the callback).

## Rules

- People: only actions that are in `docs/actions-1.jpg` and `docs/actions-2.jpg`. No hands that build things: parts snap in by themselves.
- Props: build them from `box`, `cyl`, `ball`, `cone`. Use real sizes in metres (a person is 1.8 m).
- Sounds: one `S.sfx` on every action. `snap_in` adds a pop by itself. Names are in `assets/sfx/index.json`.
- Own voice: a file `stories/<slug>/voice/<line number>.wav` replaces the generated line.
- When a command fails, read the last lines it printed, fix the scene, and run the same step again.
