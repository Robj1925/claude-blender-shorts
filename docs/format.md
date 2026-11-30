# The invention-story format

A 30 to 40 second vertical Short: "How you invented the <object>". The viewer is the inventor ("you"). The narrator is calm.

## Six beats
1. **Awkward problem.** One person keeps causing it (the recurring character in `world.json`). The first line is about that person, not about the object.
2. **Caveman fix.** The simplest thing that could work.
3. **The fix breaks.** The same person beats it.
4. **Upgrade.** Beats 3 and 4 repeat 2 or 3 times. Each upgrade is a real design step of the real object.
5. **Crash out.** Once, the calm narrator loses it. Mark that line `"shout": true`.
6. **The real invention, and the callback.** The last line goes back to the first line.

## Script rules
- 95 to 115 words (the voice step prints the count; "can't" is one word). One sentence per line in `story.json`.
- A fix starts with "So". A problem starts with "But" or "Except".
- After a fix that works, a one word cheer on its own line: "Clever." "Genius." "Much better." Mark it `"cheer": true`.
- Second person, present tense. No names: "your neighbor", "your roommate".
- A line that needs time for a visual joke gets `"gap": 0.3` to `1.0` (seconds of silence after it).

## Picture rules
- Simple 3D people. Faces do not act. Bodies and props tell the joke.
- Bright sun, hard shadows, flat clean colours.
- Parts snap into place by themselves. Nobody builds with their hands.
- A cut every 2 to 3 seconds. A sound on every action. Captions of 1 to 3 words.
- The same people, the same houses, in every Short. That is why `world.json` holds the looks.

## Topic check
Everyday object. One picture shows it. 4 or 5 real design steps, each one fixing a problem that is easy to see.
