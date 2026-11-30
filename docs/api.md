# Scene API (`kit/engine/shorts.py`)

A scene file is plain Python that Blender runs. Start and end like this:

```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "engine"))
from shorts import *
S = Short("fence")          # the slug; loads out/fence/timings.json
L = S.L                     # L(3) = start of voice line 3, L(3, 1) = its end, L(3, 0.5) = its middle
S.sunny()                   # sky, sun, hard shadows
S.neighborhood()            # the standard set: your yard is x > 0, the neighbor's is x < 0, the line runs along Y at x = 0
...
S.run()                     # always last
```

Units are metres and seconds. Z is up. The ground is z = 0. Colours are hex strings. `S.duration` is the length of the video.

Use `S.neighborhood()` in every Short, so the houses are the same each time. Your house is at (7, 7), the neighbor's at (-9, 8), about 6 x 6 m around (0, 0) is free. `track=False` removes the worn track in the grass. For one more house or tree: `S.house((x, y), width, wall, roof)`, `S.tree((x, y), h)`.

## People
```python
you = Actor(S, "you", body="male"|"female", skin="light"|"dark", hair="SimpleParted", hair_color="#3b2a1e",
            shirt="#2aa6a1", pants="#2f5fb3", shoes="#f1f1f1", sleeves="short"|"long", legs="long"|"short", beard=False)
```
Hair: SimpleParted, Buzzed, BuzzedFemale, Long, Buns. Take the looks from `world.json`.

| Call | What it does |
|---|---|
| `you.at(t, (x, y[, z]), face)` | Be there from t on, with no travel (use at every cut). z puts the person on a crate or a roof. face: 0 looks to -Y, 90 to +X, 180 to +Y, -90 to -X |
| `you.go(t, (x, y[, z]))` | Arrive there at t, travelling from the last `at`/`go`. z lifts the person (jumps, climbs). `ease=True` for arcs |
| `you.play("Walk_Loop", t, speed=1.2)` | Play an action from t until the next `play`. `loop=False` plays once and holds the last pose. `dur=` caps it. `blend=` seconds of crossfade (0.15) |

A walk that ends on a cut: `nb.go(L(5), (x, y))` and then `nb.at(L(5), ...)` is fine, the travel ends one frame before the cut.
There is no climb and no kick action. Climb = `Walk_Loop` with a rising z. Kick = `Sword_Attack`. A person always stands upright: no tilt, and a person cannot ride a prop (key the positions with `go`).

Actions are in place: a walk needs `at` + `go` for the travel (about 1.5 m per second at speed 1.2).
All 43 actions with pictures: `docs/actions-1.jpg`, `docs/actions-2.jpg`. Most used: Idle_Loop, Idle_Talking_Loop, Walk_Loop, Jog_Fwd_Loop, Sprint_Loop, Crouch_Fwd_Loop, Push_Loop, Punch_Jab (knock), Interact, PickUp_Table, Pistol_Aim_Up (arms up, a cheer), Hit_Head, Hit_Chest, Death01 (falls down), Jump_Start / Jump_Loop / Jump_Land, Sitting_Idle_Loop, Fixing_Kneeling, Dance_Loop, Swim_Fwd_Loop, Driving_Loop.

## Props
```python
S.box((sx, sy, sz), (x, y, z), "#c99a5f", rot=(0, 0, 45), bevel=0.02)
S.cyl(radius, height, (x, y, z), "#8a5a33", rot=(90, 0, 0))     # rot (90,0,0) lays it along Y
S.ball(radius, (x, y, z), "#8d8f94", squash=(1.1, 1, 0.6))
S.cone(radius, height, (x, y, z), "#b5553f", verts=4)            # verts=4 is a pyramid
g = S.group([a, b], "name", pivot=(x, y, z))                     # move or turn several parts as one
e = S.empty((x, y, z), "name")                                   # an empty pivot; add parts with S.parent
S.parent(child, parent)                                          # keeps the child where it is
```
Extra keywords: `rough=`, `metal=`, and `verts=` for `cyl` and `cone`. Positions are the centre of the part.
Rotations are XYZ angles in degrees. To spin a leaning part around its own length, use two groups: the inner one spins, the outer one leans.

## Prop animation
| Call | What it does |
|---|---|
| `S.snap_in(o, t, drop=0.35, sfx="pop")` | The part appears at t with a drop and a small overshoot. Stagger a row with `t + i * 0.12`. `dur=` length, `sfx=None` silent, `base=` end position (for a child: in the parent's space) |
| `S.hide_until(o, t)` / `S.hide_from(o, t)` | Invisible before / after t (children too). A later `hide_until` or `snap_in` on the same part wins |
| `S.key(o, t, loc=, rot=, scale=)` | Keyframe. Two calls make a move (a gate: `rot=(0,0,0)` then `rot=(0,0,78)`). `interp="LINEAR"` for a constant speed |
| `S.snap_out(o, t)` | Shrinks away |

## Camera (each call is a cut)
```python
S.frame(t, look=(x, y, z), width=3.0, az=-20, el=5, push=((x, y, z), 2.4), until=L(4), shake=(t0, t1, 0.05))
```
- `width`: metres shown across the frame. The frame is 9:16, so it shows 1.78 x width in height. A person alone: 1.3 to 2.3. Two people: 3 to 4. A build: 4 to 5.
- `az`: where the camera stands. 0 = on the -Y side, -90 = on the -X side, 90 = on the +X side, 180 = on the +Y side.
- `el`: degrees above the horizon. Negative looks up.
- `push`: a slow move to a second look point and width, reached at `until`. Use it on every shot longer than 1.5 s.
- Keep the subject in the middle 80% of the width. Near the edge, perspective can push it out of the frame.

## Sound
`S.sfx("knock", t, gain=0)`, `S.steps(t0, t1, every=0.42)`. Names: `assets/sfx/index.json`
(pop, pop2, knock, tick, step, thud, slam, boing, bounce, whoosh, swish, sting, ouch, fail, cheer, clink, click, creak, push, poof, applause, doorbell, splash, zip, grow, shrink, spin, alarm, switch, ratchet, coin, ding, success, drip, scissors, rumble).

## Layout that works
Put the action on a line. In the fence example the property line runs along Y at x = 0, "your" yard is x > 0, the trouble comes from x < 0.
- Side view of someone crossing the line: `az=-20`.
- Front view of the thing being built on the line: `az=-68`, `el=5`.
- From inside your yard: `az=55` to `80`.

## Limits (plan the story around them)
- People cannot hold or carry a prop. Put the prop next to the person, or let it move by itself.
- No water, rain, smoke or particles. A pond is a flat blue box; a fall into it is a `splash` sound and `hide_from`.
- No lip sync and no face acting.
- The `Pistol_*`, `Sword_*` and `Spell_*` actions are only useful as poses (arms up, arm out). Do not show weapons.
- One sun, daylight only.
