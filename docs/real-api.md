# Realistic mode API (`kit/engine/real.py`)

Cycles render, real studio light, scanned CC0 textures from Poly Haven (downloaded on first use), machined metal, depth of field.
**All sizes and positions are in centimetres.** The worked example is `stories/lock/`.

```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "engine"))
from real import *
R = Real("lock", samples=28)       # loads out/lock/timings.json
L = R.L                            # L(3) = start of voice line 3, L(3, 0.5) = its middle
R.studio("studio_small_08", strength=0.42, rot=40)   # light from a real studio HDRI, dark backdrop
...
R.run()                            # always last
```

## Materials
| Call | Result |
|---|---|
| `R.metal("brass")` | machined metal: brass, steel, nickel, dark, or a hex colour. `rough=`, `lines="x"|"y"|"z"` (direction of the fine tool marks), `name=` |
| `R.pbr("wood_table_worn", scale=1.4)` | a scanned surface from polyhaven.com/textures (use the asset id from the page address) |
| `R.plain("#0a0a0a", rough=0.6)` | flat colour |
| `R.glow("#39ff88", 14)` | a light-up mark (shear line, error mark) |

## Parts
| Call | Result |
|---|---|
| `R.cyl(r, h, pos, mat, axis="x")` | cylinder along x, y or z. `r2=` makes a cone |
| `R.box((sx, sy, sz), pos, mat)` | box |
| `R.plate([(x, z), ...], thick, pos, mat)` | a flat part from an outline (a key) |
| `R.spring(r, wire, turns, length, pos, mat)` | coil spring that hangs from pos; squeeze it with `scale=(1, 1, k)` |
| `R.cut(obj, cutters, face=mat)` | remove shapes from a part (holes, the cutaway). `face` = material of the new faces |
| `R.join([a, b])` | make one solid from several |
| `R.empty(pos)` | a pivot. `child.parent = pivot` |

## Animation
`R.key(o, t, loc=, rot=, scale=, interp="LINEAR")`. For parts that follow a rule (pins on a key), compute the position for every frame in a loop and key it. Visibility: key `hide_render` (see `vis()` in the example; compare frames, not seconds).

## Camera and light
```python
R.frame(t, look, width, az=0, el=5, lens=85, push=(look2, width2[, az2, el2]), until=t2, fstop=5.6, focus=None)
R.area(pos, look, size=14, power=0.5, color="#fff1dc")      # a softbox, power in watts (small scenes need under 1 W)
```
`width` = centimetres across the frame. az 0 = camera on the -Y side, 90 = on the +X side. Each call is a cut.

## Sound
`R.sfx(name, t, gain)`, names in `assets/sfx/index.json`.

## Speed (Mac mini M4)
A check still at one third size: about 1.5 s. A full 1080x1920 frame at 28 samples: about 10 s. A 35 s Short is about 1,050 frames.
Grey blockout pass of the same animation (for a before and after): `REAL_CLAY=1 blender -b -P stories/<slug>/scene.py -- render 50`.
