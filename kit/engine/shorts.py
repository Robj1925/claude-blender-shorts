"""claude-blender-shorts engine. Runs inside Blender (blender -b -P scene.py).

A scene file imports this module and calls a small API: Short, Actor, props, shots.
Everything is keyed in seconds; the engine converts to frames.
"""
import bpy, math, os, json, sys
from mathutils import Vector, Euler, Matrix

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(KIT)
PACKS = os.path.join(ROOT, "assets", "packs")
BASE = os.path.join(PACKS, "base", "Universal Base Characters[Standard]")
ANIM = os.path.join(PACKS, "anim", "Universal Animation Library[Standard]", "Unreal-Godot", "UAL1_Standard.glb")


def hexcol(h, a=1.0):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), a)


def mat(name, color, rough=0.75, metal=0.0, emit=0.0):
    key = f"{name}_{color}_{rough}_{metal}_{emit}"
    m = bpy.data.materials.get(key)
    if m:
        return m
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    c = hexcol(color) if isinstance(color, str) else color
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = emit
    return m


def _import_gltf(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):
        if o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o, do_unlink=True)
            new.remove(o)
    return new


def _fcurves(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return []
    try:
        return list(ad.action.fcurves)
    except Exception:
        return [fc for layer in ad.action.layers for st in layer.strips for cb in st.channelbags for fc in cb.fcurves]


_ACTIONS = {}


def load_actions():
    """Import the animation library once; keep its actions, drop its mannequin."""
    if _ACTIONS:
        return _ACTIONS
    before = set(bpy.data.actions)
    objs = _import_gltf(ANIM)
    for a in bpy.data.actions:
        if a not in before:
            a.use_fake_user = True
            _ACTIONS[a.name] = a
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    return _ACTIONS


SHIRT_SHORT = ("spine_01", "spine_02", "spine_03", "clavicle", "upperarm")
SHIRT_LONG = SHIRT_SHORT + ("lowerarm",)
PANTS_LONG = ("pelvis", "thigh", "calf")
PANTS_SHORT = ("pelvis", "thigh")
SHOES = ("foot", "ball")


def _cloth_group(body, name, bones, extra=None):
    """Vertex group whose weight = how much the vertex belongs to these bones (graded, for a smooth hem)."""
    vg = body.vertex_groups.new(name=name)
    idx = {g.index for g in body.vertex_groups if g.name.startswith(bones)}
    ext = {g.index: w for g in body.vertex_groups for k, w in (extra or {}).items() if g.name.startswith(k)}
    for v in body.data.vertices:
        w = sum(g.weight for g in v.groups if g.group in idx)
        w += sum(g.weight * ext[g.group] for g in v.groups if g.group in ext)
        if w > 0.01:
            vg.add([v.index], min(w, 1.0), "REPLACE")
    return vg


def _cloth_layer(body, name, bones, color, puff, thresh=0.5, smooth=6, extra=None):
    _cloth_group(body, "cl_" + name, bones, extra)
    o = body.copy()
    o.data = body.data.copy()
    o.name = body.name + "_" + name
    for c in body.users_collection:
        c.objects.link(o)
    o.data.materials.clear()
    o.data.materials.append(mat(name, color, rough=0.9))
    # the pack splits vertices on UV seams; weld them so smoothing does not open gaps
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bm.to_mesh(o.data)
    bm.free()
    for poly in o.data.polygons:
        poly.use_smooth = True
    m = o.modifiers.new("mask", "MASK")
    m.vertex_group = "cl_" + name
    m.threshold = thresh
    if hasattr(m, "use_smooth"):
        m.use_smooth = True
    order = ["mask"]
    if smooth:
        sm = o.modifiers.new("soft", "SMOOTH")
        sm.factor, sm.iterations = 0.6, smooth
        order.append("soft")
    d = o.modifiers.new("puff", "DISPLACE")
    d.strength = puff
    d.mid_level = 0.0
    order.append("puff")
    # these act on the rest shape, so they go before the armature
    for i, modname in enumerate(order):
        o.modifiers.move(list(o.modifiers).index(o.modifiers[modname]), i)
    return o


class Actor:
    def __init__(self, short, name, body="male", skin="light", hair="SimpleParted", hair_color="#3b2a1e",
                 shirt="#f4f4f4", pants="#2f5fb3", shoes="#222222", sleeves="short", legs="long", beard=False):
        self.short, self.name = short, name
        fn = "Superhero_Male_FullBody.gltf" if body == "male" else "Superhero_Female_FullBody.gltf"
        objs = _import_gltf(os.path.join(BASE, "Base Characters", "Godot - UE", fn))
        self.arm = next(o for o in objs if o.type == "ARMATURE")
        self.arm.name = name
        self.body = max((o for o in objs if o.type == "MESH"), key=lambda o: len(o.data.vertices))
        self.parts = [o for o in objs if o.type == "MESH"]
        self._skin(body, skin)
        self.parts.append(_cloth_layer(self.body, "pants", PANTS_LONG if legs == "long" else PANTS_SHORT, pants, 0.012,
                                       thresh=0.45, smooth=3, extra={"spine_01": 0.9}))
        self.parts.append(_cloth_layer(self.body, "shirt", SHIRT_LONG if sleeves == "long" else SHIRT_SHORT, shirt, 0.024,
                                       thresh=0.5, smooth=8, extra={"pelvis": 0.35}))
        self.parts.append(_cloth_layer(self.body, "shoes", SHOES, shoes, 0.014, thresh=0.4, smooth=2))
        for h in ([hair] if hair else []) + (["Beard"] if beard else []):
            self._hair(h, hair_color)
        for o in self.parts:
            if "Eyebrows" in o.name:
                o.data.materials.clear()
                o.data.materials.append(mat("hair", hair_color, rough=0.8))
        self.arm.animation_data_create()
        self.clips = []
        self.cuts = []
        short.actors.append(self)

    def _skin(self, body, skin):
        if skin == "light":
            want = "T_Superhero_Male_Ligh.png" if body == "male" else "T_Superhero_Female_Light_BaseColor.png"
        else:
            want = "T_Superhero_Male_Dark.png" if body == "male" else "T_Superhero_Female_Dark_BaseColor.png"
        path = os.path.join(BASE, "Base Characters", "Textures", want)
        for m in self.body.data.materials:
            if not m or not m.use_nodes:
                continue
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and bsdf and any(l.to_socket.name == "Base Color" for l in n.outputs[0].links):
                    n.image = bpy.data.images.load(path, check_existing=True)
            if bsdf:
                bsdf.inputs["Roughness"].default_value = 0.8
                for l in list(bsdf.inputs["Roughness"].links):
                    m.node_tree.links.remove(l)

    def _hair(self, style, color):
        p = os.path.join(BASE, "Hairstyles", "Rigged to Head Bone", "glTF (Godot -Unreal)", f"Hair_{style}.gltf")
        objs = _import_gltf(p)
        for o in objs:
            if o.type == "MESH":
                o.parent = self.arm
                for m in o.modifiers:
                    if m.type == "ARMATURE":
                        m.object = self.arm
                o.data.materials.clear()
                o.data.materials.append(mat("hair", color, rough=0.8))
                self.parts.append(o)
        for o in objs:
            if o.type == "ARMATURE":
                bpy.data.objects.remove(o, do_unlink=True)

    # ---- placement -------------------------------------------------
    def _fcurves(self):
        ad = self.arm.animation_data
        if not ad or not ad.action:
            return []
        try:
            return list(ad.action.fcurves)
        except Exception:
            return [fc for layer in ad.action.layers for st in layer.strips for cb in st.channelbags for fc in cb.fcurves]

    def _key(self, t, pos, face, interp):
        f = self.short.f(t)
        if interp == "CONSTANT":                      # a cut on the frame where a go() arrives: the travel ends one frame before
            for fc in self._fcurves():
                for k in fc.keyframe_points:
                    if abs(k.co[0] - f) < 0.5 and not any(abs(o.co[0] - (f - 1)) < 0.5 for o in fc.keyframe_points):
                        k.co[0] -= 1; k.handle_left[0] -= 1; k.handle_right[0] -= 1
                fc.update()
        for fc in self._fcurves():                    # how the previous key travels to this one
            pts = [k for k in fc.keyframe_points if k.co[0] < f]
            if pts:
                max(pts, key=lambda k: k.co[0]).interpolation = interp
        self.arm.location = (pos[0], pos[1], pos[2] if len(pos) > 2 else 0)
        self.arm.keyframe_insert("location", frame=f)
        if face is not None:
            self.arm.rotation_mode = "XYZ"
            self.arm.rotation_euler = (0, 0, math.radians(face))
        self.arm.keyframe_insert("rotation_euler", frame=f)
        return self

    def at(self, t, pos, face=None):
        """Be at pos (x, y[, z]) from time t on (a cut: no travel from the old place).
        face: 0 looks toward -Y, 90 toward +X, 180 toward +Y, -90 toward -X."""
        self.cuts.append(t)
        return self._key(t, pos, face, "CONSTANT")

    def go(self, t, pos, face=None, ease=False):
        """Arrive at pos at time t, travelling from the last at()/go() key."""
        return self._key(t, pos, face, "BEZIER" if ease else "LINEAR")

    def play(self, action, t, dur=None, speed=1.0, loop=True, blend=0.15):
        """Play a library action from time t. It runs until the next play() on this actor.
        dur caps a looping action; loop=False plays once and holds the last pose."""
        if action not in load_actions():
            raise KeyError(f"no action {action!r}. Actions: {sorted(load_actions())}")
        self.clips.append(dict(action=action, t=t, dur=dur, speed=speed, loop=loop, blend=blend))
        return self

    def _strip(self, track, a, f0, frames, speed, loop, hold_last=False):
        fps_scale = self.short.fps / 30.0
        try:
            st = track.strips.new(f"{a.name}@{f0:.0f}", int(round(f0)), a)
        except RuntimeError:
            print("NLA FAIL", self.name, a.name, f0, [(x.name, x.frame_start, x.frame_end) for x in track.strips])
            raise
        try:
            if hasattr(st, "action_slot") and a.slots:
                st.action_slot = a.slots[0]
        except Exception:
            pass
        st.use_auto_blend = False
        st.extrapolation = "NOTHING"
        st.blend_type = "REPLACE"
        a0, a1 = a.frame_range
        if hold_last:
            st.action_frame_start, st.action_frame_end = a1 - 1, a1
            st.scale = max(frames, 1)
            st.repeat = 1
        else:
            st.scale = fps_scale / speed
            one = (a1 - a0) * st.scale
            if loop:
                st.repeat = max(frames / one, 0.02)
            else:
                st.action_frame_end = a0 + min(a1 - a0, max(frames / st.scale, 1))
        return st

    def _build(self):
        """Turn the recorded clips into NLA strips on two tracks that crossfade."""
        acts = load_actions()
        S = self.short
        clips = sorted(self.clips, key=lambda c: c["t"])
        for c in clips:                                # an action that starts on a cut starts in full, no blend
            if any(abs(c["t"] - k) < 0.5 / S.fps for k in self.cuts):
                c["blend"] = 0.0
        segs = []
        for i, c in enumerate(clips):
            nxt = clips[i + 1]["t"] if i + 1 < len(clips) else S.duration + 1
            a = acts[c["action"]]
            one = (a.frame_range[1] - a.frame_range[0]) / 30.0 / c["speed"]
            end = nxt
            if c["loop"] and c["dur"] is not None:
                end = min(nxt, c["t"] + c["dur"])
            if not c["loop"]:
                end = min(nxt, c["t"] + (c["dur"] if c["dur"] else one))
            segs.append(dict(c, a=a, end=end, hold=False))
            if end < nxt - 1e-3:                       # keep the last pose until the next clip
                segs.append(dict(c, a=a, t=end, end=nxt, hold=True, blend=0.0))
        ad = self.arm.animation_data
        lower, upper = ad.nla_tracks.new(), ad.nla_tracks.new()
        lower.name, upper.name = "a", "b"
        prev = None
        for k, g in enumerate(segs):
            f0 = int(round(S.f(g["t"])))
            f1 = int(round(S.f(g["end"])))
            length = f1 - f0
            if length < 1:
                continue
            nxt_len = int(round(S.f(segs[k + 1]["end"]))) - f1 if k + 1 < len(segs) else 0
            tail = int(min(segs[k + 1]["blend"] * S.fps, nxt_len // 2)) if k + 1 < len(segs) else 0
            frames = length + tail - 0.01
            track = upper if k % 2 else lower
            st = self._strip(track, g["a"], f0, frames, g["speed"], g["loop"], g["hold"])
            bl = int(min(g["blend"] * S.fps, length // 2))
            if k % 2:                                  # new strip on top: it fades in over the old one
                st.blend_in = bl
            elif prev is not None:                     # new strip below: the old top strip fades out
                prev.blend_out = max(min(bl, int(prev.frame_end - prev.frame_start - prev.blend_in) - 1), 0)
            prev = st
        self.clips = []

    def bone_world(self, bone, t):
        self.short.scene.frame_set(self.short.f(t))
        pb = self.arm.pose.bones[bone]
        return self.arm.matrix_world @ pb.head


class Short:
    def __init__(self, slug, fps=30, size=(1080, 1920), duration=10.0):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.slug, self.fps = slug, fps
        self.scene = bpy.context.scene
        sc = self.scene
        sc.render.fps = fps
        sc.render.resolution_x, sc.render.resolution_y = size
        sc.frame_start = 1
        self.set_duration(duration)
        engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
        self.cams = []
        self.actors = []
        self._built = False
        self.events = []
        self.out = os.path.join(ROOT, "out", slug)
        self.lines = {}
        tp = os.path.join(self.out, "timings.json")
        if os.path.exists(tp):
            tm = json.load(open(tp))
            self.set_duration(tm["duration"])
            self.lines = {l["n"]: l for l in tm["lines"]}

    def L(self, n, frac=0.0):
        """Time of voice line n (1-based). frac 0 = its start, 1 = its end."""
        l = self.lines[n]
        return l["s"] + (l["e"] - l["s"]) * frac

    def sfx(self, name, t, gain=0.0):
        """Ask for a sound at time t. The finish step mixes it."""
        self.events.append({"sfx": name, "t": round(t, 3), "gain": gain})

    def run(self):
        """Call last. `-- stills` renders one check frame per shot, `-- render [scale]` the frames, nothing = save only."""
        a = args()
        os.makedirs(self.out, exist_ok=True)
        json.dump({"fps": self.fps, "events": sorted(self.events, key=lambda e: e["t"]),
                   "shots": [round(t, 3) for t, _ in self.cams]}, open(os.path.join(self.out, "events.json"), "w"), indent=1)
        mode = a[0] if a else "save"
        if mode == "stills":
            times = sorted({round(t + 0.05, 2) for t, _ in self.cams} | {round((t + n) / 2, 2) for (t, _), n in zip(self.cams, [c[0] for c in self.cams[1:]] + [self.duration])}
                           | {round(n - 0.08, 2) for n in [c[0] for c in self.cams[1:]] + [self.duration]})
            if len(a) > 1:
                times = [float(x) for x in a[1].split(",")]
            d = os.path.join(self.out, "stills")
            os.makedirs(d, exist_ok=True)
            for f in os.listdir(d):
                os.remove(os.path.join(d, f))
            for t in times:
                self.still(t, os.path.join(d, f"{t:06.2f}.jpg"), scale=int(a[2]) if len(a) > 2 else 33)
        elif mode == "render":
            d = os.path.join(self.out, getattr(self, "out_frames", "frames"))
            os.makedirs(d, exist_ok=True)
            self.render(d, scale=int(a[1]) if len(a) > 1 else 100,
                        start=float(a[2]) if len(a) > 2 else None, end=float(a[3]) if len(a) > 3 else None)
        else:
            self.save(os.path.join(self.out, self.slug + ".blend"))

    def set_duration(self, d):
        self.duration = d
        self.scene.frame_end = int(round(d * self.fps))

    def f(self, t):
        """Seconds -> frame number. Whole frames only, so a cut and what changes at the cut land on the same frame."""
        return 1 + int(round(t * self.fps))

    def _interp(self, obj, interp):
        ad = obj.animation_data
        if not ad or not ad.action:
            return
        try:
            fcs = ad.action.fcurves
        except Exception:
            fcs = []
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        fcs.extend(cb.fcurves)
        for fc in fcs:
            if fc.keyframe_points:
                fc.keyframe_points[-1].interpolation = interp
                if len(fc.keyframe_points) > 1:
                    fc.keyframe_points[-2].interpolation = interp

    # ---- world -----------------------------------------------------
    def sunny(self, sky="#8fc7ff", sun_deg=(52, 0, 35), strength=3.2, ambient=1.0):
        w = bpy.data.worlds.new("sky")
        w.use_nodes = True
        bg = w.node_tree.nodes["Background"]
        bg.inputs[0].default_value = hexcol(sky)
        bg.inputs[1].default_value = ambient
        self.scene.world = w
        d = bpy.data.lights.new("sun", "SUN")
        d.energy = strength
        d.angle = math.radians(1.5)
        o = bpy.data.objects.new("sun", d)
        o.rotation_euler = [math.radians(a) for a in sun_deg]
        self.scene.collection.objects.link(o)
        try:
            self.scene.view_settings.view_transform = "Standard"
            self.scene.view_settings.look = "None"
        except Exception:
            pass
        ee = getattr(self.scene, "eevee", None)
        for k, v in (("use_shadows", True), ("taa_render_samples", 32), ("use_raytracing", False)):
            if ee and hasattr(ee, k):
                try:
                    setattr(ee, k, v)
                except Exception:
                    pass
        return o

    def house(self, pos, width=5.5, wall="#f4e6c8", roof="#b5553f", depth=4.2, height=3.0):
        """A simple house. Its door and window are on the -Y side."""
        x, y = pos
        self.box((width, depth, height), (x, y, height / 2), wall)
        r = self.cone(width * 0.80, 1.7, (x, y, height + 0.85), roof, rot=(0, 0, 45))
        r.scale = (1.0, depth / width * 1.07, 1.0)
        self.box((0.95, 0.08, 1.95), (x - 1.3, y - depth / 2 - 0.02, 0.97), "#7a4a2b")
        self.box((1.3, 0.08, 1.0), (x + 1.0, y - depth / 2 - 0.02, 1.75), "#bfe6ff")

    def tree(self, pos, h=3.0):
        x, y = pos
        self.cyl(0.16, h * 0.5, (x, y, h * 0.25), "#7a5233", verts=10)
        self.ball(h * 0.33, (x, y, h * 0.72), "#3f9a4b", squash=(1, 1, 1.15))

    def neighborhood(self, track=True):
        """The standard set, the same in every Short: your yard is x > 0 with your house at (7, 7), the neighbor's yard is
        x < 0 with his house at (-9, 8). The property line runs along Y at x = 0. The middle (about 6 x 6 m around 0, 0) is free."""
        self.box((80, 80, 0.2), (0, 0, -0.1), "#69c264")
        self.box((40, 80, 0.02), (-20, 0, 0.0), "#5fb85b")
        if track:
            self.box((7.0, 0.55, 0.02), (1.2, 0.5, 0.012), "#a9b56a")       # the worn track where the neighbor cuts through
        self.box((1.0, 14, 0.03), (4.4, 1.5, 0.015), "#ded6c4")             # your garden path
        self.house((7.0, 7.0), 5.5, "#f4e6c8", "#b5553f")
        self.house((-9.0, 8.0), 5.0, "#dfe7f0", "#56617a")
        for x, y, h in [(-5.5, 6, 3.2), (10.5, 2.5, 2.8), (-13, 3, 3.5), (3.0, 10.5, 3.0), (-3.0, 11, 3.4), (12, 9, 3.3)]:
            self.tree((x, y), h)
        for x, y in [(5.6, 4.6), (8.6, 4.6), (-7.6, 5.6), (-10.6, 5.6)]:
            self.ball(0.45, (x, y, 0.3), "#3f9a4b", squash=(1.3, 1, 0.8))
        for x, y, z, r in [(-6, 26, 10, 2.2), (6, 30, 13, 2.8), (14, 24, 9, 1.8), (-16, 28, 12, 2.4), (30, 4, 11, 2.5), (28, -12, 9, 2.0)]:
            self.ball(r, (x, y, z), "#ffffff", squash=(1.8, 1.4, 0.55), rough=1.0)

    # ---- props -----------------------------------------------------
    def _add(self, o, color, rough=0.75, metal=0.0, name=None, parent=None):
        if name:
            o.name = name
        o.data.materials.append(mat("p", color, rough, metal))
        if parent:
            o.parent = parent
        return o

    def box(self, size, pos, color="#cccccc", rot=(0, 0, 0), bevel=0.0, **kw):
        bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=[math.radians(a) for a in rot])
        o = bpy.context.object
        o.scale = size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        if bevel:
            b = o.modifiers.new("bevel", "BEVEL")
            b.width, b.segments = bevel, 2
        return self._add(o, color, **kw)

    def cyl(self, r, h, pos, color="#cccccc", rot=(0, 0, 0), verts=24, **kw):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=pos, rotation=[math.radians(a) for a in rot])
        o = bpy.context.object
        bpy.ops.object.shade_smooth() if verts > 12 else None
        return self._add(o, color, **kw)

    def ball(self, r, pos, color="#cccccc", squash=(1, 1, 1), **kw):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=pos, segments=24, ring_count=12)
        o = bpy.context.object
        o.scale = squash
        bpy.ops.object.shade_smooth()
        return self._add(o, color, **kw)

    def cone(self, r, h, pos, color="#cccccc", rot=(0, 0, 0), verts=4, r2=0.0, **kw):
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, vertices=verts, location=pos, rotation=[math.radians(a) for a in rot])
        return self._add(bpy.context.object, color, **kw)

    def empty(self, pos=(0, 0, 0), name="grp"):
        o = bpy.data.objects.new(name, None)
        o.location = pos
        self.scene.collection.objects.link(o)
        return o

    def group(self, objs, name="grp", pivot=None):
        """Parent objs to an empty at pivot (keeps their world positions)."""
        if pivot is None:
            pivot = sum((o.location for o in objs), Vector()) / len(objs)
        e = self.empty(pivot, name)
        bpy.context.view_layer.update()
        for o in objs:
            mw = o.matrix_world.copy()
            o.parent = e
            o.matrix_world = mw
        return e

    def parent(self, child, parent):
        """Parent and keep the child where it is in the world."""
        bpy.context.view_layer.update()
        mw = child.matrix_world.copy()
        child.parent = parent
        child.matrix_world = mw
        bpy.context.view_layer.update()
        return child

    def steps(self, t0, t1, every=0.42, gain=-6.0):
        """Footstep sounds from t0 to t1."""
        t = t0 + every * 0.5
        while t < t1:
            self.sfx("step", t, gain)
            t += every

    # ---- prop animation ---------------------------------------------
    def key(self, o, t, loc=None, rot=None, scale=None, interp="BEZIER"):
        f = self.f(t)
        if loc is not None:
            o.location = loc
            o.keyframe_insert("location", frame=f)
        if rot is not None:
            o.rotation_euler = [math.radians(a) for a in rot]
            o.keyframe_insert("rotation_euler", frame=f)
        if scale is not None:
            o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
            o.keyframe_insert("scale", frame=f)
        self._interp(o, interp)

    def hide_until(self, o, t):
        """Object and its children are invisible before t. A later call for the same object replaces an earlier one."""
        f = self.f(t)
        for x in [o] + list(o.children_recursive):
            for fc in _fcurves(x):
                if fc.data_path == "hide_render":
                    for k in sorted(fc.keyframe_points, key=lambda k: -k.co[0]):
                        if k.co[0] <= f:
                            fc.keyframe_points.remove(k)
            x.hide_render = True
            x.keyframe_insert("hide_render", frame=1)
            x.hide_render = False
            x.keyframe_insert("hide_render", frame=f)

    def hide_from(self, o, t):
        f = self.f(t)
        for x in [o] + list(o.children_recursive):
            x.hide_render = False
            x.keyframe_insert("hide_render", frame=f - 1)
            x.hide_render = True
            x.keyframe_insert("hide_render", frame=f)

    def snap_in(self, o, t, dur=0.22, drop=0.35, base=None, sfx="pop"):
        """The part appears at t: drops a little, overshoots in scale, settles. The format's 'parts snap in'.
        base = where it ends (default: where it is now; for a child, in the parent's space)."""
        base = Vector(base if base is not None else o.location)
        own = Vector(o.scale)
        self.hide_until(o, t)
        self.key(o, t, loc=base + Vector((0, 0, drop)), scale=tuple(own * 0.6))
        self.key(o, t + dur * 0.6, loc=base, scale=tuple(own * 1.12))
        self.key(o, t + dur, loc=base, scale=tuple(own))
        if sfx:
            self.sfx(sfx, t + dur * 0.5)

    def snap_out(self, o, t, dur=0.15):
        self.key(o, t, scale=1.0)
        self.key(o, t + dur, scale=0.01)
        self.hide_from(o, t + dur)

    # ---- camera ------------------------------------------------------
    def frame(self, t, look, width, az=0, el=5, lens=40, push=None, until=None, shake=None):
        """Cut to a camera that shows `width` metres across, centred on `look` (the frame is 9:16, so 1.78 x width tall).
        az: where the camera stands around the subject. 0 = on the -Y side, -90 = on the -X side, 90 = on the +X side.
        el: degrees above the horizon. push = (look2, width2) reached at `until` (slow move / zoom)."""
        def pos(l, w):
            half = math.atan((36 * 9 / 16 / 2) / lens)
            d = (w / 2) / math.tan(half)
            a, e = math.radians(az), math.radians(el)
            return (l[0] + d * math.sin(a) * math.cos(e), l[1] - d * math.cos(a) * math.cos(e), l[2] + d * math.sin(e))
        p2 = (pos(push[0], push[1]), push[0]) if push else None
        return self.shot(t, pos(look, width), look, lens=lens, push=p2, until=until, shake=shake)

    def shot(self, t, pos, look, lens=35, push=None, until=None, shake=None):
        """Cut to a new camera at time t. push = (pos2, look2) reached at `until`."""
        cd = bpy.data.cameras.new(f"cam{len(self.cams)}")
        cd.lens = lens
        cam = bpy.data.objects.new(cd.name, cd)
        self.scene.collection.objects.link(cam)

        def aim(p, l, tt):
            cam.location = p
            d = Vector(l) - Vector(p)
            cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("location", frame=self.f(tt))
            cam.keyframe_insert("rotation_euler", frame=self.f(tt))
        aim(pos, look, t)
        if push and until:
            aim(push[0], push[1], until)
            self._interp(cam, "LINEAR")
        if shake:
            t0, t1, amp = shake
            n = int((t1 - t0) * self.fps)
            import random
            rnd = random.Random(7)
            base = Vector(cam.location)
            for i in range(n):
                tt = t0 + i / self.fps
                cam.location = base + Vector((rnd.uniform(-amp, amp), 0, rnd.uniform(-amp, amp)))
                cam.keyframe_insert("location", frame=self.f(tt))
            cam.location = base
            cam.keyframe_insert("location", frame=self.f(t1))
        m = self.scene.timeline_markers.new(f"c{len(self.cams)}", frame=int(round(self.f(t))))
        m.camera = cam
        if not self.cams:
            self.scene.camera = cam
        self.cams.append((t, cam))
        return cam

    # ---- output ------------------------------------------------------
    def _build(self):
        if not self._built:
            for a in self.actors:
                a._build()
            self._built = True

    def save(self, path):
        self._build()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=path)

    def still(self, t, path, scale=50):
        self._build()
        sc = self.scene
        sc.frame_set(int(round(self.f(t))))
        for m in sorted(sc.timeline_markers, key=lambda m: m.frame):
            if m.frame <= sc.frame_current and m.camera:
                sc.camera = m.camera
        sc.render.resolution_percentage = scale
        sc.render.image_settings.file_format = "JPEG"
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)

    def render(self, outdir, scale=100, start=None, end=None):
        self._build()
        sc = self.scene
        sc.render.resolution_percentage = scale
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 95
        sc.render.filepath = os.path.join(outdir, "f_")
        if start is not None:
            sc.frame_start = int(self.f(start))
        if end is not None:
            sc.frame_end = int(self.f(end))
        bpy.ops.render.render(animation=True)


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return a
