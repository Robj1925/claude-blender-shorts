"""How you invented the ladder.  python3 kit/make.py ladder stills | preview"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "engine"))
from shorts import *

S = Short("ladder")
L = S.L
S.sunny(sky="#8fd0ff", sun_deg=(52, 0, -35))

# ---- set: your house wall is the plane x = 2 (it runs along Y). The ladder leans in the plane y = 0. ----
# ---- The neighbor's yard is x < -1.5. Side view: az near -15. Front view of the wall: az near -65. ----
WALL, ROOF = 2.0, 3.05
S.box((80, 80, 0.2), (0, 0, -0.1), "#69c264")
S.box((40, 80, 0.02), (-21.5, 0, 0.0), "#5fb85b")                   # the neighbor's lawn, a shade darker
S.box((6.0, 6.0, 2.8), (5.0, 0.5, 1.4), "#f4e6c8")                  # your house
S.box((6.3, 6.6, 0.25), (5.15, 0.5, 2.925), "#b5553f")              # the flat edge of the roof
S.cone(3.54, 1.6, (5.5, 0.5, 3.85), "#a84b37", rot=(0, 0, 45))
for y in (-1.9, 2.4):
    S.box((0.08, 1.2, 1.0), (1.98, y, 1.65), "#bfe6ff")
S.box((0.95, 0.08, 1.95), (3.4, -2.52, 0.97), "#7a4a2b")
S.box((5.0, 4.2, 3.0), (-10.0, 8.0, 1.5), "#dfe7f0")                # the neighbor's house
r = S.cone(4.0, 1.7, (-10.0, 8.0, 3.85), "#56617a", rot=(0, 0, 45)); r.scale = (1.0, 0.82, 1.0)
S.box((0.95, 0.08, 1.95), (-11.3, 5.88, 0.97), "#7a4a2b")
for x, y, h in [(-5.5, 7, 3.2), (-14, 3, 3.5), (0.5, 11, 3.0), (-3.0, 12, 3.4), (-7, 13, 3.3)]:
    S.cyl(0.16, h * 0.5, (x, y, h * 0.25), "#7a5233", verts=10)
    S.ball(h * 0.33, (x, y, h * 0.72), "#3f9a4b", squash=(1, 1, 1.15))
for x, y in [(1.5, 3.2), (-7.6, 5.6)]:
    S.ball(0.45, (x, y, 0.3), "#3f9a4b", squash=(1.3, 1, 0.8))
for x, y, z, r in [(-6, 26, 10, 2.2), (6, 30, 13, 2.8), (14, 24, 9, 1.8), (-16, 28, 12, 2.4), (-30, 4, 11, 2.5)]:
    S.ball(r, (x, y, z), "#ffffff", squash=(1.8, 1.4, 0.55), rough=1.0)

FOOT = 0.9                                                          # x of the ladder foot
REACH = math.hypot(WALL - FOOT, ROOF)                               # foot to the roof edge, along the ladder
TH = math.degrees(math.asin((WALL - FOOT) / REACH))                 # the lean, from vertical


def on(s, foot=FOOT, th=TH, off=0.2):
    """Where a person stands at s metres up the ladder."""
    a = math.radians(th)
    return (foot + s * math.sin(a) - off, 0.0, s * math.cos(a))


def fly(o, t0, t1, p0, p1, up):
    """A thrown thing: p0 at t0 to p1 at t1 on an arc that is `up` metres high."""
    for i in range(9):
        u = i / 8
        p = [p0[k] + (p1[k] - p0[k]) * u for k in range(3)]
        p[2] += up * 4 * u * (1 - u)
        S.key(o, t0 + (t1 - t0) * u, loc=p, interp="LINEAR")


you = Actor(S, "you", "male", "light", "SimpleParted", "#3b2a1e", shirt="#2aa6a1", pants="#2f5fb3", shoes="#f1f1f1")
nb = Actor(S, "neighbor", "male", "light", "Buzzed", "#5a4632", shirt="#d9483b", pants="#565c68", sleeves="long", beard=True)
ball = S.ball(0.22, (0, 0, 0.22), "#f2f2f2")
stripe = S.cyl(0.224, 0.14, (0, 0, 0.22), "#e23b3b", rot=(70, 0, 20))
S.parent(stripe, ball)
ONROOF = (2.45, 0.0, ROOF + 0.22)
KICK = (-1.75, 0.0, 0.22)                                           # the ball at the neighbor's feet
AWAY = (-13.0, 7.0)                                                 # where the neighbor waits, out of the shots

# ---- 1  Your neighbor keeps kicking his ball onto your roof, and he never comes to get it. ----
kick = L(1, 0.27)
S.frame(0, (-0.6, 0, 1.3), 6.4, az=-13, el=3, push=((-0.4, 0, 1.5), 5.8), until=L(1, 0.5))
nb.at(0, (-3.2, 0), 90).play("Walk_Loop", 0, speed=1.2)
nb.go(kick - 0.1, (-2.2, 0))
nb.play("Sword_Attack", kick - 0.25, loop=False, speed=1.3)
you.at(0, (0.3, -1.3), 20).play("Idle_Loop", 0)
S.key(ball, 0, loc=KICK)
fly(ball, kick, kick + 0.95, KICK, ONROOF, 3.2)
S.steps(0, kick - 0.1)
S.sfx("thud", kick); S.sfx("whoosh", kick + 0.05); S.sfx("bounce", kick + 0.95)
t = L(1, 0.52)
S.frame(t, (-3.1, 0, 1.0), 2.8, az=-40, el=4)
nb.at(t, (-2.4, 0), -90).play("Walk_Loop", t, speed=1.2)
nb.go(L(2) - 0.04, (-5.1, 0))
S.steps(t, L(1, 0.78))
t = L(1, 0.78)
S.frame(t, (1.6, -0.2, 1.9), 3.2, az=-38, el=8, push=((1.7, -0.1, 2.1), 2.9), until=L(2))
you.at(t, (0.9, -0.5), 90).play("Idle_Loop", t)

# ---- 2  So you stack some crates.   3  Clever. ----
t = L(2)
S.frame(t, (1.5, 0.2, 0.9), 3.6, az=-62, el=6, push=((1.5, 0.2, 1.0), 3.2), until=L(3))
nb.at(t, AWAY, 90).play("Idle_Loop", t)
you.at(t, (0.7, 1.0), 20)
crates = []
for i in range(3):
    z = 0.3 + i * 0.6
    c = S.box((0.6, 0.6, 0.6), (1.6, 0, z), "#d2a363", bevel=0.02)
    bands = [S.box((0.63, 0.63, 0.07), (1.6, 0, z + dz), "#a97c48") for dz in (-0.2, 0.2)]
    g = S.group([c] + bands, f"crate{i}", pivot=(1.6, 0, z))
    S.snap_in(g, L(2, 0.42) + i * 0.2, drop=0.6, sfx="knock")
    crates.append(g)
t = L(3)
S.frame(t, (1.5, 0, 2.5), 3.0, az=-24, el=-3)
you.at(t, (1.6, 0, 1.8), -40).play("Pistol_Aim_Up", t, blend=0.1)
S.sfx("cheer", t)

# ---- 4  But your neighbor walks right through them. ----
t = L(4)
hit = t + 1.0
S.frame(t, (1.5, -0.3, 1.0), 4.4, az=-68, el=5)
you.at(t, (1.6, 0, 1.8), -40).play("Idle_Loop", t)
nb.at(t, (1.6, -2.0), 180).play("Walk_Loop", t, speed=1.25)
nb.go(L(5) - 0.04, (1.6, -2.0 + 1.55 * (L(5) - t)))
S.steps(t, L(5))
for i, (c, to, rot) in enumerate(zip(crates, [(0.9, 1.5, 0.3), (0.3, 0.9, 0.3), (0.2, -0.2, 0.3)], [(90, 0, 40), (0, 90, 70), (90, 90, 20)])):
    z = 0.3 + i * 0.6
    S.key(c, hit, loc=(1.6, 0, z), rot=(0, 0, 0))
    S.key(c, hit + 0.25, loc=((1.6 + to[0]) / 2, to[1] * 0.6, z + 0.5), rot=[a * 0.6 for a in rot], interp="LINEAR")
    S.key(c, hit + 0.5, loc=to, rot=rot, interp="LINEAR")
you.go(hit, (1.6, 0, 1.8))
you.play("Death01", hit, loop=False, speed=1.6, blend=0.05)
you.go(hit + 0.5, (0.5, -1.0, 0.0))
S.sfx("slam", hit); S.sfx("ouch", hit + 0.1); S.sfx("thud", hit + 0.5)

# ---- the pole with sticks (lines 5 to 9). Built upright, then leaned: spin turns it around its own length ----
WOOD, WOOD2 = "#c99a5f", "#a97c48"
pole = S.cyl(0.05, 3.9, (FOOT, 0, 1.95), WOOD2, verts=12)
sticks = [S.cyl(0.03, 0.55, (FOOT, 0, 0.45 + i * 0.33), WOOD, rot=(90, 0, 0), verts=8) for i in range(8)]
spinA = S.group([pole] + sticks, "spinA", pivot=(FOOT, 0, 0))
leanA = S.group([spinA], "leanA", pivot=(FOOT, 0, 0))
S.key(leanA, 0, rot=(0, TH, 0))

# ---- 5  So you lean a long pole against the wall. ----
t = L(5)
S.frame(t, (1.2, 0, 1.8), 4.3, az=-12, el=3, push=((1.3, 0, 1.9), 3.8), until=L(6))
for c in crates:
    S.hide_from(c, t)
nb.at(t, AWAY, 90).play("Idle_Loop", t)
you.at(t, (-0.1, -0.5), 90).play("Idle_Loop", t)
S.snap_in(pole, L(5, 0.42), drop=0.6, base=(0, 0, 1.95), sfx="knock")

# ---- 6  But you just slide back down. ----
t = L(6)
S.frame(t, (1.2, 0, 1.15), 3.4, az=-34, el=4)
you.at(t, on(2.2, off=0.12), 90).play("Jump_Loop", t)
you.go(t + 0.25, on(2.2, off=0.12))
you.go(L(6, 0.75), on(0.0, off=0.12))
you.play("Crouch_Idle_Loop", L(6, 0.75), blend=0.08)
S.sfx("zip", t + 0.25); S.sfx("thud", L(6, 0.75))

# ---- 7  So you tie short sticks across it, for your feet.   8  Genius. ----
t = L(7)
S.frame(t, (1.4, 0, 1.6), 3.5, az=-64, el=5, push=((1.4, 0, 1.7), 3.1), until=L(8))
you.at(t, (0.2, -1.0), 60).play("Idle_Loop", t)
for i, st in enumerate(sticks):
    S.snap_in(st, L(7, 0.28) + i * 0.13, drop=0.3, base=(0, 0, 0.45 + i * 0.33), sfx="tick")
t = L(8)
S.frame(t, (1.3, 0, 1.9), 3.3, az=-18, el=0)
you.at(t, on(0.45), 90).play("Walk_Loop", t, speed=1.5)
you.go(L(9) - 0.04, on(1.6))
S.sfx("cheer", t)
S.steps(t, L(9), every=0.3)

# ---- 9  EXCEPT THE WHOLE THING SPINS AROUND AND THROWS YOU OFF!  (the crash out) ----
t, e = L(9), L(10)
spin, off = t + 0.45, t + 0.85
S.frame(t, (0.5, 0, 1.8), 4.3, az=-24, el=-5, shake=(spin, t + 1.5, 0.05))
you.at(t, on(1.6), 90).play("Walk_Loop", t, speed=1.5)
you.go(spin, on(1.75))
S.key(spinA, spin, rot=(0, 0, 0))
S.key(spinA, spin + 1.0, rot=(0, 0, 900), interp="LINEAR")
you.go(off, on(1.75, off=0.0), face=270)
you.play("Jump_Loop", off - 0.1, blend=0.08)
you.go(off + 0.5, (-0.9, -0.5, 0.0), face=270)
you.play("Death01", off + 0.4, loop=False, speed=1.6, blend=0.08)
S.sfx("sting", t); S.sfx("spin", spin); S.sfx("whoosh", off); S.sfx("thud", off + 0.5)
c = off + 0.75
S.frame(c, (-0.6, -0.9, 1.55), 1.5, az=-25, el=0, push=((-0.6, -0.9, 1.6), 0.95), until=e, shake=(c, e, 0.012))
you.at(c, (-0.6, -0.9), -30).play("Hit_Head", c, loop=False, dur=0.33).play("Idle_Talking_Loop", c + 0.36, speed=1.7)

# ---- the real ladder (line 10 on) ----
HALF = 0.24
rails = [S.cyl(0.05, 3.9, (FOOT, y, 1.95), WOOD2, verts=12) for y in (-HALF, HALF)]
rungs = [S.cyl(0.03, 2 * HALF + 0.12, (FOOT, 0, 0.45 + i * 0.33), WOOD, rot=(90, 0, 0), verts=8) for i in range(8)]
spinB = S.group(rails + rungs, "spinB", pivot=(FOOT, 0, 0))
leanB = S.group([spinB], "leanB", pivot=(FOOT, 0, 0))
S.key(leanB, 0, loc=(FOOT, 0, 0), rot=(0, TH, 0))

# ---- 10  So you add a second pole, and now it can't spin. ----
t = L(10)
S.frame(t, (1.4, 0, 1.6), 3.4, az=-66, el=5, push=((1.4, 0, 1.7), 3.0), until=L(11))
S.hide_from(leanA, t)
for o in [rails[1]] + rungs:                                        # not hide_until(leanB): that would show rails[0] early
    S.hide_until(o, t)
S.snap_in(rails[0], L(10, 0.28), drop=0.6, base=(0, -HALF, 1.95), sfx="knock")
you.at(t, (0.2, -1.1), 60).play("Idle_Loop", t)
you.at(L(10, 0.62), (0.45, 0), 90).play("Push_Loop", L(10, 0.62))
S.sfx("push", L(10, 0.66))

# ---- 11  Much better. ----
t = L(11)
S.frame(t, (1.3, 0, 2.0), 3.4, az=-16, el=0)
you.at(t, on(0.6), 90).play("Walk_Loop", t, speed=1.5)
you.go(L(12) - 0.04, on(1.9))
S.sfx("cheer", t)
S.steps(t, L(12), every=0.3)

# ---- 12  Except the bottom slides away on the grass. ----
t = L(12)
s0, s1 = L(12, 0.3), L(12, 0.3) + 0.7
S.frame(t, (0.5, 0, 1.6), 5.0, az=-28, el=3, shake=(s1, s1 + 0.4, 0.04))
you.at(t, on(1.9), 90).play("Walk_Loop", t, speed=1.5)
you.go(s0, on(2.0))
you.play("Jump_Loop", s0 + 0.1)
for i in range(7):
    u = i / 6
    fx = FOOT - 2.0 * u * u
    th = math.degrees(math.asin(min((WALL - fx) / REACH, 0.999)))
    S.key(leanB, s0 + (s1 - s0) * u, loc=(fx, 0, 0), rot=(0, th, 0), interp="LINEAR")
    you.go(s0 + (s1 - s0) * u, on(2.0, foot=fx, th=th))
END_F, END_TH = fx, th
you.play("Death01", s0 + 0.4, loop=False, speed=1.8, blend=0.08)
you.go(s1 + 0.3, (0.2, -0.7, 0.0))
S.sfx("zip", s0); S.sfx("slam", s1); S.sfx("ouch", s1 + 0.1); S.sfx("fail", s1 + 0.3)

# ---- 13  So you put rubber feet on it, and hook the top to the roof. ----
t = L(13)
S.key(leanB, t - 1 / 30, loc=(END_F, 0, 0), rot=(0, END_TH, 0), interp="CONSTANT")
S.key(leanB, t, loc=(FOOT, 0, 0), rot=(0, TH, 0))
S.frame(t, (0.95, 0, 0.3), 1.5, az=-52, el=14, push=((0.95, 0, 0.3), 1.25), until=L(13, 0.5))
you.at(t, (0.2, 2.4), 0).play("Idle_Loop", t)
for i, y in enumerate((-HALF, HALF)):
    f = S.box((0.24, 0.15, 0.09), (FOOT - 0.01, y, 0.045), "#26272b", bevel=0.02, rough=0.9)
    S.snap_in(f, L(13, 0.22) + i * 0.18, drop=0.25, sfx="thud")
t = L(13, 0.5)
S.frame(t, (1.9, 0, 2.95), 1.9, az=-42, el=16, push=((1.95, 0, 3.0), 1.6), until=L(14))
for i, y in enumerate((-HALF, HALF)):
    h = [S.box((0.42, 0.07, 0.05), (2.14, y, ROOF + 0.03), "#30323a", metal=0.7, rough=0.35),
         S.box((0.05, 0.07, 0.30), (1.955, y, ROOF - 0.1), "#30323a", metal=0.7, rough=0.35)]
    g = S.group(h, f"hook{i}", pivot=(2.1, y, ROOF))
    S.snap_in(g, L(13, 0.68) + i * 0.18, drop=0.3, sfx="clink")

# ---- 14  Now you get the ball every time. ----
t = L(14)
got, toss = L(14, 0.55), L(14, 0.92)
S.frame(t, (1.2, 0, 2.5), 3.5, az=-30, el=1)
you.at(t, on(1.2), 90).play("Walk_Loop", t, speed=1.5)
you.go(got - 0.1, on(2.0))
you.play("Pistol_Aim_Up", got - 0.1, blend=0.1)
hand = (on(2.0)[0] + 0.05, 0.0, on(2.0)[2] + 2.3)
S.key(ball, got - 0.2, loc=ONROOF)
S.key(ball, got + 0.08, loc=hand)
S.key(ball, toss, loc=hand)
S.steps(t, got - 0.1, every=0.3)
S.sfx("success", got); S.sfx("whoosh", toss)

# ---- 15  And your neighbor kicks it right back up.  (the callback) ----
t = L(15)
kick = L(15, 0.42)
fly(ball, toss, t + 0.25, hand, KICK, 0.8)
S.frame(t, (-1.9, 0, 1.1), 3.0, az=-30, el=3)
nb.at(t, (-2.2, 0), 90).play("Idle_Loop", t)
nb.play("Sword_Attack", kick - 0.25, loop=False, speed=1.3)
S.sfx("bounce", t + 0.25); S.sfx("thud", kick); S.sfx("whoosh", kick + 0.05)
land = kick + 0.95
fly(ball, kick, land, KICK, ONROOF, 3.2)
c = kick + 0.3
S.frame(c, (-0.6, 0, 1.3), 6.4, az=-13, el=3, push=((-0.6, 0, 1.4), 5.8), until=S.duration)
you.at(c, on(2.0), 90).play("Idle_Loop", c)
you.play("Hit_Head", land + 0.1, loop=False, dur=0.4).play("Idle_Loop", land + 0.5)
nb.play("Walk_Loop", land, speed=0.6)
nb.at(land, (-2.2, 0), -90)
nb.go(S.duration, (-2.9, 0))
S.sfx("bounce", land); S.steps(land, S.duration, every=0.8)

S.run()
