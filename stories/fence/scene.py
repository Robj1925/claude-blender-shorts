"""How you invented the fence.  blender -b -P stories/fence/scene.py -- stills | render"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "engine"))
from shorts import *

S = Short("fence")
L = S.L
S.sunny(sky="#8fd0ff", sun_deg=(52, 0, -35))

S.neighborhood()                                                   # the standard set: your yard x > 0, the line at x = 0

Y0, Y1, LANE = -3.0, 4.0, 0.5                                       # fence run; the lane he walks
HOME = (2.3, -1.0)

you = Actor(S, "you", "male", "light", "SimpleParted", "#3b2a1e", shirt="#2aa6a1", pants="#2f5fb3", shoes="#f1f1f1")
nb = Actor(S, "neighbor", "male", "light", "Buzzed", "#5a4632", shirt="#d9483b", pants="#565c68", sleeves="long", beard=True)

# ---- 1  Your neighbor keeps cutting through your yard, and he never says hi. ----
you.at(0, HOME, -60).play("Idle_Loop", 0)
nb.at(0, (-2.7, LANE), 90).play("Walk_Loop", 0, speed=1.25)
nb.go(L(2), (3.2, LANE))
S.frame(0, (-1.6, LANE, 0.95), 3.0, az=-24, el=4, push=((1.2, LANE, 0.95), 3.0), until=L(1, 0.55))
S.frame(L(1, 0.55), (2.3, -1.0, 1.42), 1.5, az=-25, el=2)
you.play("Idle_Talking_Loop", L(1, 0.5))
S.steps(0.0, L(2))

# ---- 2  So you put down a line of rocks.   3  Clever. ----
S.frame(L(2), (0, LANE, 0.45), 3.7, az=-74, el=9, push=((0, LANE, 0.45), 3.3), until=L(3))
nb.at(L(2), (-3.5, 3.4), 90).play("Idle_Loop", L(2))
you.play("Idle_Loop", L(2))
rocks = []
for i in range(7):
    y = -1.1 + i * 0.53
    r = S.ball(0.17 + 0.03 * (i % 3), (0.03 * (i % 2), y, 0.09), "#8d8f94", squash=(1.15, 1.0, 0.62), rough=0.95)
    S.snap_in(r, L(2, 0.35) + i * 0.12, drop=0.6)
    rocks.append(r)
S.frame(L(3), (2.3, -1.0, 1.5), 2.3, az=-18, el=0)
you.play("Pistol_Aim_Up", L(3), blend=0.1).play("Idle_Loop", L(3) + 0.55)
S.sfx("cheer", L(3))

# ---- 4  But he steps right over them. ----
S.frame(L(4), (0.0, LANE, 0.5), 2.6, az=-28, el=4)
nb.at(L(4), (-1.5, LANE), 90).play("Walk_Loop", L(4), speed=1.15)
nb.go(L(5), (1.7, LANE))
S.steps(L(4), L(5))

# ---- 5  So you tie a rope between two sticks. ----
t = L(5)
S.frame(t, (0, LANE, 0.85), 4.1, az=-72, el=5, push=((0, LANE, 0.85), 3.7), until=L(6))
for r in rocks:
    S.hide_from(r, t)
nb.at(t, (-3.5, 3.4), 90).play("Idle_Loop", t)
sticks = [S.cyl(0.055, 1.3, (0, y, 0.65), "#8a5a33", verts=10) for y in (-1.3, 2.3)]
for i, st in enumerate(sticks):
    S.snap_in(st, L(5, 0.22) + i * 0.2)
rope = S.cyl(0.055, 3.6, (0, 0.5, 1.1), "#d9a441", rot=(90, 0, 0), verts=8)
S.hide_until(rope, L(5, 0.6))
S.key(rope, L(5, 0.6), scale=(1, 1, 0.02)); S.key(rope, L(5, 0.9), scale=(1, 1, 1))
S.sfx("whoosh", L(5, 0.6))

# ---- 6  But he just ducks under it. ----
S.frame(L(6), (0.0, LANE, 0.75), 2.9, az=-25, el=3)
nb.at(L(6), (-1.4, LANE), 90).play("Crouch_Fwd_Loop", L(6), speed=1.4)
nb.go(L(7), (1.5, LANE))
S.steps(L(6), L(7), every=0.5)

# ---- 7  So you nail up boards, taller than he is.   8  Genius. ----
t = L(7)
S.frame(t, (0, LANE, 1.3), 4.0, az=-68, el=4, push=((0, LANE, 1.35), 3.6), until=L(8))
for o in sticks + [rope]:
    S.hide_from(o, t)
nb.at(t, (-1.3, -0.4), 90).play("Idle_Loop", t)
WOOD, WOOD2 = "#c99a5f", "#a97c48"
posts = [S.box((0.13, 0.13, 2.35), (0, Y0 + i * (Y1 - Y0) / 4, 1.17), WOOD2) for i in range(5)]
for i, p in enumerate(posts):
    S.snap_in(p, L(7, 0.15) + i * 0.07, sfx="pop" if i % 2 == 0 else None)
boards = [S.box((0.05, (Y1 - Y0) + 0.12, 0.25), (-0.09, (Y0 + Y1) / 2, 0.32 + i * 0.37), WOOD) for i in range(6)]
for i, b in enumerate(boards):
    S.snap_in(b, L(7, 0.42) + i * 0.13, drop=0.25, sfx="knock")
S.frame(L(8), (2.3, -1.0, 1.5), 2.3, az=-18, el=0)
you.play("Pistol_Aim_Up", L(8), blend=0.1).play("Idle_Loop", L(8) + 0.6)
S.sfx("cheer", L(8))

# ---- 9  EXCEPT HE JUMPS RIGHT OVER THE WHOLE THING!  (the crash out) ----
t, e = L(9), L(10)
S.frame(t, (0.0, LANE, 1.75), 4.6, az=-24, el=-6, shake=(t + 0.5, t + 1.4, 0.05))
nb.at(t, (-1.7, LANE), 90).play("Jump_Start", t, loop=False, dur=0.42).play("Jump_Loop", t + 0.42).play("Jump_Land", t + 1.32, loop=False)
nb.go(t + 0.40, (-1.6, LANE, 0.0))
nb.go(t + 0.86, (0.0, LANE, 2.25), ease=True)
nb.go(t + 1.32, (1.6, LANE, 0.0), ease=True)
nb.play("Walk_Loop", t + 1.9, speed=1.2)
nb.go(t + 1.9, (1.6, LANE, 0.0)); nb.go(e + 0.5, (4.4, LANE, 0.0))
S.sfx("boing", t + 0.40); S.sfx("thud", t + 1.32); S.sfx("sting", t)
S.frame(t + 1.42, (2.3, -1.0, 1.55), 1.5, az=-25, el=0, push=((2.3, -1.0, 1.6), 0.95), until=e, shake=(t + 1.42, e, 0.012))
you.play("Hit_Head", t + 1.42, loop=False, dur=0.33).play("Idle_Talking_Loop", t + 1.78, speed=1.7)

# ---- 10  So you stand the boards up, and cut every top into a point. ----
t = L(10)
S.frame(t, (0, LANE - 0.7, 1.0), 3.6, az=-66, el=4, push=((0, LANE + 0.7, 1.0), 3.2), until=L(11))
for o in posts + boards:
    S.hide_from(o, t)
nb.at(t, (-1.4, 0.0), 90).play("Idle_Loop", t)
you.play("Idle_Loop", t)
GATE0, GATE1 = 0.0, 1.0
WHITE, RAIL = "#fbf8ee", "#ece6d6"
gate = S.empty((0, GATE1, 0), "gate")                               # the piece that will swing later
n = int((Y1 - Y0) / 0.175)
for i in range(n + 1):
    y = Y0 + i * (Y1 - Y0) / n
    b = S.box((0.035, 0.145, 1.45), (0, y, 0.78), WHITE)
    tip = S.cone(0.1025, 0.19, (0, y, 1.60), WHITE, rot=(0, 0, 45), verts=4)
    tip.scale = (0.25, 1.0, 1.0)
    g = S.group([b, tip], f"picket{i}", pivot=(0, y, 0))
    base = (0, y, 0)
    if GATE0 + 0.02 <= y <= GATE1 - 0.02:
        S.parent(g, gate)
        base = (0, y - GATE1, 0)
    S.snap_in(g, L(10, 0.10) + i * (L(10, 0.88) - L(10, 0.10)) / n, drop=0.7, base=base, sfx="tick" if i % 3 == 0 else None)
for z in (0.45, 1.15):
    for a, b2 in ((Y0, GATE0), (GATE1, Y1)):
        r = S.box((0.05, b2 - a, 0.09), (0.045, (a + b2) / 2, z), RAIL)
        S.hide_until(r, L(10, 0.10))
    r = S.box((0.05, GATE1 - GATE0 - 0.04, 0.09), (0.045, (GATE0 + GATE1) / 2, z), RAIL)
    S.parent(r, gate)
    S.hide_until(r, L(10, 0.10))
for y in (Y0, Y1):                                                  # side runs: the yard is really closed
    for i in range(1, 70):
        x = i * 0.175
        b = S.box((0.145, 0.035, 1.45), (x, y, 0.78), WHITE)
        tip = S.cone(0.1025, 0.19, (x, y, 1.60), WHITE, rot=(0, 0, 45), verts=4)
        tip.scale = (1.0, 0.25, 1.0)
        S.hide_until(b, L(10, 0.5)); S.hide_until(tip, L(10, 0.5))

# ---- 11  Much better.  (he tries the jump again and sits on the points) ----
t = L(11)
S.frame(t, (-0.6, LANE, 1.15), 3.3, az=-20, el=1, shake=(t + 0.72, t + 1.15, 0.035))
nb.at(t, (-2.0, LANE), 90).play("Jump_Start", t, loop=False, dur=0.36).play("Jump_Loop", t + 0.36)
nb.go(t + 0.34, (-1.8, LANE, 0.0))
nb.go(t + 0.72, (-0.22, LANE, 0.55))
nb.play("Hit_Chest", t + 0.72, loop=False, blend=0.05)
nb.go(t + 1.15, (-0.22, LANE, 0.55))                               # stuck on the points for a moment
nb.play("Death01", t + 1.15, loop=False, blend=0.1, speed=1.5)
nb.go(t + 1.45, (-1.1, LANE, 0.0))
S.sfx("boing", t + 0.34); S.sfx("ouch", t + 0.72); S.sfx("fail", t + 0.8); S.sfx("thud", t + 1.5); S.sfx("cheer", t)

# ---- 12  Except now you are stuck inside too. ----
t = L(12)
S.frame(t, (0.5, LANE, 1.0), 2.8, az=55, el=8)
you.at(t, (0.66, LANE), -90).play("Push_Loop", t)
S.sfx("push", t + 0.2)

# ---- 13  So you hang one piece on hinges, and add a latch. ----
t = L(13)
S.frame(t, (0, LANE, 0.9), 2.1, az=-82, el=2, push=((0, LANE, 0.9), 1.8), until=L(14))
you.at(t, (1.5, LANE), -90).play("Idle_Loop", t)
nb.at(t, (-4.5, -3.0), 90).play("Idle_Loop", t)
METAL = dict(metal=0.7, rough=0.35)
hinges = [S.box((0.04, 0.26, 0.11), (-0.035, GATE1, z), "#30323a", **METAL) for z in (0.45, 1.15)]
for i, h in enumerate(hinges):
    S.snap_in(h, L(13, 0.38) + i * 0.16, drop=0.0, sfx="clink")
S.key(gate, L(13, 0.52), rot=(0, 0, 0))
S.key(gate, L(13, 0.52) + 0.45, rot=(0, 0, 78))
S.key(gate, L(13, 0.80), rot=(0, 0, 78))
S.key(gate, L(13, 0.80) + 0.3, rot=(0, 0, 0))
latch = S.box((0.04, 0.30, 0.07), (-0.035, GATE0 - 0.02, 0.95), "#30323a", **METAL)
S.snap_in(latch, L(13, 0.80) + 0.3, drop=0.0, sfx="click")
S.sfx("creak", L(13, 0.52)); S.sfx("creak", L(13, 0.80))

# ---- 14  Now your neighbor has to knock.   15  And you still don't say hi. ----
t = L(14)
S.frame(t, (-0.35, LANE, 1.2), 2.1, az=-42, el=1)
nb.at(t, (-0.72, LANE), 90).play("Punch_Jab", t, speed=1.3)
you.at(t, (2.2, LANE), 90).play("Sitting_Idle_Loop", t)
chair = [S.box((0.5, 0.5, 0.07), (2.05, LANE, 0.44), "#e0b070"), S.box((0.07, 0.5, 0.55), (1.80, LANE, 0.74), "#e0b070")]
chair += [S.box((0.06, 0.06, 0.44), (2.05 + dx, LANE + dy, 0.22), "#b98a52") for dx in (-0.2, 0.2) for dy in (-0.2, 0.2)]
for c in chair:
    S.hide_until(c, t)
for k in range(3):
    S.sfx("knock", t + 0.25 + k * 0.40)
t = L(15)
S.frame(t, (1.3, LANE, 1.1), 2.5, az=74, el=3, push=((1.5, LANE, 1.1), 2.0), until=S.duration)
for k in range(4):
    S.sfx("knock", t + 0.2 + k * 0.40)

S.run()
