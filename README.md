# Claude Blender Shorts

Make vertical 3D animated Shorts with Claude Code and Blender from one idea. You type an object. Claude writes the story, makes the voice, builds and animates the scene in Blender, checks its own frames, adds captions and sound, and gives you a finished 1080x1920 mp4.

- Free: Blender, CC0 characters and animations, a local voice. No API keys and no AI video model.
- Blender runs in the background. You do not need to know Blender.
- The format is the invention story: "How you invented the <object>", 30 to 40 seconds.

![Demo](docs/preview.gif)

![Contact sheet of the demo](docs/contact-sheet.jpg)

## You need

- [Claude Code](https://claude.com/claude-code)
- [Blender](https://www.blender.org/download/) 4.2 or newer (tested on 5.3)
- Python 3.10 or newer, and ffmpeg (`brew install ffmpeg`, Linux: `sudo apt install ffmpeg`)

## Install

```bash
git clone https://github.com/Robj1925/claude-blender-shorts.git && cd claude-blender-shorts
python3 kit/setup.py
```

Setup makes a `.venv`, then downloads the free character pack, the animation pack and the voice model (about 520 MB). If a download fails, it prints the page to get the file from by hand.

Test it without Claude:

```bash
python3 kit/make.py fence preview      # out/fence/preview.mp4
```

## Use it in Claude Code

Open Claude Code in this folder. The two skills load by themselves.

```
/short-ideas
/make-short the ladder
```

`/make-short` does these steps and stops for you twice (script, preview):

| Step | Command it runs | Result |
|---|---|---|
| Script | writes `stories/<slug>/story.json` | 95 to 115 words, 6 beats |
| Voice | `kit/make.py <slug> voice` | `voice.wav` and the time of every line |
| Scene | writes `stories/<slug>/scene.py` | people, props, cameras, sounds |
| Self-check | `kit/make.py <slug> stills` | `contact.jpg`, which Claude reads and fixes |
| Preview | `kit/make.py <slug> preview` | half size mp4 |
| Final | `kit/make.py <slug> final` | `out/<slug>/<slug>.mp4` |

Render time for the 33 second demo on a Mac mini M4: preview about 6 minutes, final about 10 minutes.

## Realistic mode (new)

`/make-explainer the zipper` makes a realistic Short: "what happens inside the <object>". It uses Cycles, light from a real studio HDRI, scanned CC0 textures from Poly Haven (downloaded on first use, no account) and machined metal with depth of field. The example is `stories/lock/` (`python3 kit/make.py lock stills`, then `final`).

A check still takes about 1.5 seconds. The full 35 second render takes about 3 hours on a Mac mini M4. Format: `docs/explainer-format.md`. API: `docs/real-api.md`.

## Make it yours

- `world.json`: who the recurring troublemaker is, how "you" and they look, which voice.
- Your own voice: record a line and save it as `stories/<slug>/voice/<line number>.wav`. It replaces the generated line.
- Story rules: `docs/format.md`. Scene API: `docs/api.md`. All 43 actions with pictures: `docs/actions-1.jpg`, `docs/actions-2.jpg`.

## Limits

- The free pack has 43 actions. There is no lip sync and faces do not act.
- Props are built from boxes, cylinders, balls and cones. The look is clean and simple, not realistic.
- Claude must check the stills. A first draft often has a person in the wrong place or an empty shot.

## Credits

Realistic mode: HDRIs and textures by [Poly Haven](https://polyhaven.com) (CC0). Characters and animations by [Quaternius](https://quaternius.com) (CC0). Sounds from SFX Kit by Wyzowl (CC0). Font: Montserrat (OFL). Voice: Kokoro. Details in `CREDITS.md`. Code: MIT.
