"""What happens inside your lock. Realistic mode (Cycles). Sizes in cm. The key goes in along +X, the pins stand along +Z.
The cutaway removes the half of the lock on the camera side (y < 0)."""
import sys, os, math, time
T00 = time.time()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "engine"))
from real import *

R = Real("lock", samples=28)
L = R.L
R.studio("studio_small_08", strength=0.42, rot=40)
END = R.duration

# ---------------- dimensions ----------------
PR, HR, LEN = 0.65, 1.0, 3.0          # plug radius, housing radius, length
XS = [0.6 + 0.45 * i for i in range(5)]
REST, SH, TOP = -0.05, 0.65, 2.05     # pin rest height (no key), shear line, top of the pin chambers
CUTS = [0.24, 0.04, 0.16, 0.00, 0.10]            # the right key: height of each cut
WRONG = [0.24, 0.04, 0.30, 0.00, 0.10]           # the wrong key: cut 3 is too high
KP = [SH - c for c in CUTS]                      # key pin lengths, so the right key puts every gap on the shear line
DR, SPR0 = 0.42, 1.3                             # driver pin length, spring length at scale 1

brass, plugm = R.metal("#b08535", rough=0.3, name="housing"), R.metal("#c9a85a", rough=0.24, name="plug")
cutm, steel, nickel = R.metal("#a8813a", rough=0.5, lines="z", name="cutface"), R.metal("steel", lines="z"), R.metal("nickel", lines="x")
pinm = R.metal("#d8a03c", rough=0.2, lines="z", name="keypin")

# ---------------- the lock (cutaway) ----------------
def chambers(z0, z1):
    return [R.cyl(0.155, z1 - z0, (x, 0, (z0 + z1) / 2)) for x in XS]

house = R.join([R.cyl(HR, LEN, (LEN / 2, 0, 0), brass, axis="x"), R.box((LEN, 0.9, 1.5), (LEN / 2, 0, 1.45), brass)], "housing")
R.cut(house, [R.cyl(PR + 0.006, LEN + 1, (LEN / 2, 0, 0), axis="x")] + chambers(0, TOP), face=brass)
R.cut(house, R.box((10, 5, 10), (LEN / 2, -2.5, 0)), face=cutm)

plug = R.cyl(PR, LEN + 0.12, (LEN / 2 - 0.06, 0, 0), plugm, axis="x", name="plug")
R.cut(plug, chambers(REST, PR + 0.2) + [R.box((LEN + 1, 0.16, 0.87), (LEN / 2, 0, -0.115))], face=plugm)
R.cut(plug, R.box((10, 5, 10), (LEN / 2, -2.5, 0)), face=cutm)
P = R.empty((0, 0, 0), "plug_axis")
plug.parent = P

table = R.box((300, 300, 2), (0, 0, -2.6), R.pbr("wood_table_worn", scale=1.4), name="table")
cradle = R.box((2.2, 2.6, 0.9), (LEN / 2, 0, -1.2), R.metal("dark", lines="y"), name="cradle")

keypins, drivers, springs = [], [], []
for i, x in enumerate(XS):
    body = R.cyl(0.14, KP[i] - 0.1, (x, 0, 0), pinm, name=f"keypin{i}")
    tip = R.cyl(0.035, 0.1, (0, 0, 0), pinm, r2=0.14, name=f"tip{i}")
    tip.parent = body
    tip.location = (0, 0, -(KP[i] - 0.1) / 2 * U - 0.05 * U)
    body.parent = P
    keypins.append(body)
    drivers.append(R.cyl(0.14, DR, (x, 0, 0), steel, name=f"driver{i}"))
    springs.append(R.spring(0.1, 0.022, 7, SPR0, (x, 0, TOP), steel, name=f"spring{i}"))

# ---------------- keys ----------------
def profile(cuts):
    pts = [(0.0, 0.30), (0.36, 0.30)]
    for x, c in zip(XS, cuts):
        pts += [(x - 0.07, c), (x + 0.07, c)]
        pts.append((x + 0.225, min(0.30, c + 0.2)))
    pts[-1] = (XS[-1] + 0.2, 0.16)
    pts += [(2.85, -0.18)]
    return pts

def top_of(pts, xl):
    if xl < 0 or xl > pts[-1][0]:
        return None
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if x0 <= xl <= x1:
            return z0 + (z1 - z0) * (xl - x0) / max(x1 - x0, 1e-6)

def make_key(cuts, mat, name):
    pts = profile(cuts)
    bow = [(-1.5 + 1.15 * math.cos(a), -0.1 + 1.0 * math.sin(a)) for a in [math.radians(d) for d in range(35, 326, 10)]]
    outline = [(-0.55, 0.42)] + pts + [(2.7, -0.5), (-0.55, -0.5)] + bow[::-1]
    k = R.plate(outline, 0.12, (0, 0, 0), mat, name=name)
    R.cut(k, R.cyl(0.22, 1, (-1.9, 0, -0.1), axis="y"), face=mat)
    return k, pts

key1, P1 = make_key(CUTS, nickel, "key")
key2, P2 = make_key(WRONG, R.metal("#8f9296", rough=0.3, name="wrongkey"), "wrong_key")

# ---------------- the door (outside view and edge view) ----------------
oak = R.pbr("oak_veneer_01", scale=1.1)
door = R.box((4.4, 90, 210), (2.2, 37, -10), oak, name="door")
jamb = R.box((11, 7, 230), (2.2, -11.8, 0), R.pbr("dark_wood", scale=1.5), name="jamb")
wall = R.box((3, 160, 260), (3.5, -95, 0), R.pbr("beige_wall_001", scale=0.8), name="wall")
rose = R.cyl(2.3, 0.45, (-0.22, 0, 0), brass, axis="x", name="rosette")
R.cut(rose, R.cyl(PR + 0.02, 2, (0, 0, 0), axis="x"), face=brass)
face = R.cyl(PR, 0.5, (-0.25, 0, 0), plugm, axis="x", name="plug_face")
R.cut(face, R.box((2, 0.16, 0.87), (0, 0, -0.115)), face=R.plain("#0a0a0a", 0.6))
faceplate = R.box((2.6, 0.3, 6.5), (2.2, -8.1, 0), brass, name="faceplate")
bolt = R.box((1.5, 3.2, 2.4), (2.2, -9.4, 0), R.metal("steel", lines="y"), name="bolt")
PF = R.empty((0, 0, 0), "face_axis")
face.parent = PF

floor = R.box((600, 600, 2), (150, 0, -106), R.pbr("wood_table_worn", scale=0.5), name="floor")
back = R.box((2, 600, 300), (260, 0, 30), R.pbr("beige_wall_001", scale=0.6), name="backwall")
LOCK = [house, plug, table, cradle] + keypins + drivers + springs + [k.children[0] for k in keypins]
EXT = [door, jamb, wall, rose, face]
EDGE = [door, rose, face, faceplate, bolt]

# ---------------- times ----------------
T2, T3, T4, T5, T6, T7, T8, T9 = L(2), L(3), L(4), L(5), L(6), L(7), L(8), L(9)
TB = L(7, 0.56)                        # cut to the door edge (the bolt)
DROP = [L(3, 0.18) + 0.16 * i for i in range(5)]
IN0, IN1 = L(5, 0.10), L(5, 0.50)      # the right key goes in
TURN0, TURN1 = L(7, 0.22), L(7, 0.50)
W0, W1 = L(8, 0.05), L(8, 0.40)        # the wrong key goes in

def vis(objs, spans):
    for o in set(objs):
        state = None
        for f in sorted({R.f(0)} | {R.f(a) for a, b in spans} | {R.f(b) for a, b in spans}):
            on = any(R.f(a) <= f < R.f(b) for a, b in spans)
            o.hide_render = not on
            o.keyframe_insert("hide_render", frame=f)

lock_spans = [(T2, TB), (T8, END + 1)]
vis([house, plug, table, cradle], lock_spans)
for i in range(5):
    vis([drivers[i], springs[i]], [(DROP[i], TB), (T8, END + 1)])
    vis([keypins[i], keypins[i].children[0]], [(DROP[i], TB), (T8, END + 1)])
vis([jamb, wall], [(0, T2)])
vis([door, rose, face], [(0, T2), (TB, T8)])
vis([faceplate, bolt, floor, back], [(TB, T8)])
vis([key2], [(T8, END + 1)])

def ease(a):
    a = min(max(a, 0.0), 1.0)
    return a * a * (3 - 2 * a)

def key_x(t):
    """world x of the key shoulder. 0 = fully in."""
    if t < T2:                                   # outside view: the key comes to the door and goes in
        return -9 + 9 * ease((t - L(1, 0.45)) / (L(1, 0.92) - L(1, 0.45)))
    if t < T8:
        return -5.2 + 5.2 * ease((t - IN0) / (IN1 - IN0))
    return -5.2 + 5.2 * ease((t - W0) / (W1 - W0))

def tips(t):
    pts = P2 if t >= T8 else P1
    d = key_x(t)
    out = []
    for i, x in enumerate(XS):
        z = REST
        if T2 <= t:
            h = top_of(pts, x - d)
            if h is not None:
                z = max(REST, h)
        if t < DROP[i] + 0.22 and t < TB:        # the pins fall into the lock
            z += 3.0 * (1 - ease((t - DROP[i]) / 0.22))
        out.append(z)
    return out

def turn(t):
    if t < T8:
        return 90 * ease((t - TURN0) / (TURN1 - TURN0))
    return 0.0

f0, f1 = R.f(T2) - 1, R.f(END)
for f in range(1, f1 + 1):
    t = (f - 1) / R.fps
    kx = key_x(t)
    k = key2 if t >= T8 else key1
    a = turn(t)
    if t >= T9:                                   # the wrong key: the plug only wiggles
        a = 3.5 * math.sin((t - T9) * 22) * max(0.0, 1 - (t - T9) / 1.6) if (t - T9) < 1.6 else 0.0
    if T2 <= t < T3:                              # no pins yet: the plug turns freely
        a = 360 * ease((t - L(2, 0.35)) / (L(2, 1.0) - L(2, 0.35)))
    if T3 <= t < T4 and t > DROP[4] + 0.3:        # with the pins in: it only wiggles
        u = t - (DROP[4] + 0.3)
        a = 3.0 * math.sin(u * 20) * max(0.0, 1 - u / 0.9)
    if t < T2:
        a = 0.0
    outside = t < T2 or TB <= t < T8                 # door views: the key stops at the rosette, 0.5 cm in front of the lock face
    R.key(k, t, loc=(kx - (0.5 if outside else 0), 0, 0), rot=(a if (kx > -0.3 and t >= T2) else 0, 0, 0), interp="LINEAR")
    R.key(P, t, rot=(a, 0, 0), interp="LINEAR")
    if f < f0:
        continue
    for i, z in enumerate(tips(t)):
        R.key(keypins[i], t, loc=(XS[i], 0, z + 0.1 + (KP[i] - 0.1) / 2), interp="LINEAR")
        dz = z + KP[i]
        if a > 8 and t < TB:                      # the plug has turned away: the driver pin rests on the plug
            dz = SH
        R.key(drivers[i], t, loc=(XS[i], 0, dz + DR / 2), interp="LINEAR")
        drop = 3.0 * (1 - ease((t - DROP[i]) / 0.22)) if t < DROP[i] + 0.22 and t < TB else 0
        R.key(springs[i], t, loc=(XS[i], 0, TOP + drop), scale=(1, 1, max(0.2, (TOP + drop - (dz + DR)) / SPR0)), interp="LINEAR")

# the bolt slides back into the door
R.key(bolt, TB, loc=(2.2, -9.4, 0))
R.key(bolt, L(7, 0.70), loc=(2.2, -9.4, 0))
R.key(bolt, L(7, 0.92), loc=(2.2, -6.3, 0))
R.key(PF, 0, rot=(0, 0, 0)); R.key(PF, TB - 0.03, rot=(0, 0, 0)); R.key(PF, TB, rot=(90, 0, 0))
key1b = key1                                      # the right key stays in the door for the bolt shot
vis([key1], [(0, T8)])

# ---------------- marks ----------------
line = R.box((LEN - 0.3, 0.02, 0.03), (LEN / 2, -0.03, SH), R.glow("#39ff88", 14), name="shear")
vis([line], [(L(6, 0.30), TURN0)])
gaps = []
for i, x in enumerate(XS):
    g = R.box((0.46, 0.02, 0.03), (x, -0.16, REST + KP[i]), R.glow("#ffd23a", 12), name=f"gap{i}")
    vis([g], [(L(4, 0.25) + 0.14 * i, T5)])
    gaps.append(g)
bad = R.box((0.46, 0.02, 0.035), (XS[2], -0.16, SH), R.glow("#ff2d2d", 10), name="bad")
vis([bad], [(L(8, 0.62), END + 1)])

# ---------------- light ----------------
R.area((-6, -14, 10), (1.5, 0, 0.5), size=14, power=0.5, color="#fff1dc", name="key")
R.area((9, 6, 7), (1.5, 0, 0.5), size=8, power=0.5, color="#cfe0ff", name="rim")
R.area((-40, -60, 40), (0, 0, 0), size=60, power=22, color="#ffe9cf", name="door_key")

# ---------------- shots ----------------
def low(look, width, k=0.27):
    return (look[0], look[1], look[2] - k * width)

def fr(t, look, width, push=None, **kw):
    """Like R.frame, but the subject sits in the upper half so the captions (at 66% of the height) do not cover it."""
    if push:
        push = (low(push[0], push[1]),) + tuple(push[1:])
    return R.frame(t, low(look, width), width, push=push, focus=look, **kw)

C = (LEN / 2, 0, 0.5)
R.frame(0, (-1, 0.5, -3.2), 15, az=-52, el=-4, lens=85, push=((-0.5, 0, -1.6), 7.5), until=T2, fstop=2.8, focus=(-0.4, 0, 0))
fr(T2, C, 6.2, az=-28, el=18, push=(C, 5.4, -14, 12), until=T3, fstop=8)
fr(T3, (LEN / 2, 0, 0.9), 4.6, az=0, el=6, push=((LEN / 2, 0, 0.7), 4.0), until=T4, fstop=8)
fr(T4, (XS[2], 0, 0.55), 2.3, az=6, el=4, push=((XS[2] + 0.15, 0, 0.55), 2.0), until=T5, fstop=5.6)
fr(T5, (0.6, 0, 0.35), 5.6, az=-6, el=8, push=((LEN / 2, 0, 0.5), 4.2), until=T6, fstop=8)
fr(T6, (XS[1], 0, SH), 2.6, az=4, el=3, push=((XS[3], 0, SH), 2.2), until=T7, fstop=5.6)
fr(T7, C, 5.6, az=-32, el=22, push=(C, 4.8, -22, 18), until=TB, fstop=8)
R.frame(TB, (1.5, -7.5, 0), 17, az=-38, el=8, lens=70, push=((2.0, -8.5, 0), 12), until=T8, fstop=5.6)
fr(T8, (0.9, 0, 0.45), 5.4, az=-5, el=7, push=((XS[2], 0, 0.6), 3.0), until=T9, fstop=8)
fr(T9, (XS[2], 0, 0.6), 3.0, az=8, el=6, push=((XS[2], 0, 0.6), 3.6), until=END, fstop=5.6, shake=(T9 + 0.1, T9 + 1.2, 0.0004))

# ---------------- sound ----------------
R.sfx("zip", L(1, 0.6), -4); R.sfx("click", L(1, 0.93))
R.sfx("spin", L(2, 0.4), -6)
for i, t in enumerate(DROP):
    R.sfx("click", t + 0.2, -2)
R.sfx("ratchet", L(3, 0.8), -6)
for i in range(5):
    R.sfx("tick", L(4, 0.25) + 0.14 * i)
R.sfx("ratchet", IN0 + 0.1, -3); R.sfx("click", IN1)
R.sfx("ding", L(6, 0.30), -4)
R.sfx("switch", TURN0 + 0.1); R.sfx("slam", L(7, 0.9), -6)
R.sfx("ratchet", W0 + 0.1, -3); R.sfx("fail", L(8, 0.62), -3)
R.sfx("creak", T9 + 0.15); R.sfx("thud", T9 + 0.9, -4)

print("build seconds", round(time.time() - T00, 1))
R.run()
print("total seconds", round(time.time() - T00, 1))
