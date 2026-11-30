---
name: short-ideas
description: Suggest invention-story ideas for a 3D Short (the "How you invented X" format). Use for "/short-ideas", "give me ideas for a short", or before /make-short when the user has no topic.
---

Give 5 numbered ideas. Read `docs/format.md` and the limits at the end of `docs/api.md` first. Each idea must pass the 3 checks:

1. An everyday object that everyone knows.
2. One picture shows it (no hidden mechanism, no electronics you cannot see).
3. It has 4 or 5 design steps, counting the first caveman fix and the final object. Each step fixes a problem that is easy to see, and each step is a real part of the real object (a hinge, a latch, a brace). Do not invent history: the steps must be true to how the object works, not to dates.

Also check that every step can be built from boxes, cylinders, balls and cones (see `docs/api.md`), and that the people only need actions from `docs/actions-1.jpg` and `docs/actions-2.jpg`.
Do not repeat a slug that is already in `stories/`.

For each idea write 4 lines:
- **Object** and its design steps with arrows (rocks → rope → rail fence → picket fence → gate).
- **Opener:** the first line. It is about the recurring character (read `world.json`), not about the object. Any bad habit of that character is fine, if it stays clean.
- **Gag:** how each fix fails.
- **Risk:** the hardest thing to show.

End with: "Pick one and type /make-short <number or object>."
