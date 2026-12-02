# claude-blender-shorts

Makes vertical 3D animated Shorts with Blender (headless) from one idea. Skills: `/short-ideas`, `/make-short` (cartoon invention story), `/make-explainer` (realistic object explainer, Cycles).

- Story rules: `docs/format.md`. Scene API: `docs/api.md`. Example: `stories/fence/`.
- Steps: `python3 kit/make.py <slug> voice | stills | preview | final`. First run: `python3 kit/setup.py`.
- Always check `out/<slug>/contact.jpg` after `stills` and before a render.
- Do not edit `kit/engine/shorts.py` for one story. Put story code in `stories/<slug>/scene.py`.
- `assets/packs`, `assets/voice`, `out` and `.venv` are downloaded or generated. They are not in git.
- Realistic mode: `docs/explainer-format.md`, `docs/real-api.md`, example `stories/lock/`. Sizes are in centimetres. `assets/polyhaven` is downloaded.
