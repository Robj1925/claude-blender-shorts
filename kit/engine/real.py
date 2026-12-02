"""Realistic mode: Cycles, real HDRI light, scanned CC0 textures, machined metal, depth of field.
For object explainers ("what happens inside a lock"). All sizes and positions are in CENTIMETRES.

    from real import *
    R = Real("lock")            # loads out/lock/timings.json
    R.studio()                  # Poly Haven studio HDRI + dark backdrop
    ...
    R.run()
"""
import os, sys, math, json
import bpy, bmesh
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from shorts import Short, hexcol, args, ROOT
import polyhaven

U = 0.01          # 1 unit of this API = 1 cm; Blender works in metres, so depth of field is physically right


def v(p):
    return Vector((p[0] * U, p[1] * U, p[2] * U))


class Real(Short):
    def __init__(self, slug, fps=30, size=(1080, 1920), samples=48, draft=False):
        super().__init__(slug, fps, size)
        sc = self.scene
        sc.render.engine = "CYCLES"
        try:
            pr = bpy.context.preferences.addons["cycles"].preferences
            for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
                try:
                    pr.compute_device_type = kind
                    break
                except Exception:
                    pass
            pr.get_devices()
            for d in pr.devices:
                d.use = True
            sc.cycles.device = "GPU"
        except Exception as e:
            print("GPU not set:", e)
        a = args()
        if len(a) > 0 and a[0] == "stills":
            samples = max(16, samples // 2)
        sc.cycles.samples = samples
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.adaptive_threshold = 0.03
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 6
        sc.cycles.glossy_bounces = 4
        sc.cycles.caustics_reflective = False
        sc.cycles.caustics_refractive = False
        sc.render.use_motion_blur = True
        sc.render.motion_blur_shutter = 0.4
        sc.render.use_persistent_data = True
        try:
            sc.view_settings.view_transform = "AgX"
            sc.view_settings.look = "AgX - Medium High Contrast"
        except Exception:
            pass
        self.mats = {}
        self.clay = os.environ.get("REAL_CLAY") == "1"      # grey blockout pass (Workbench): the same animation, no materials
        if self.clay:
            sc.render.engine = "BLENDER_WORKBENCH"
            sc.display.shading.light = "STUDIO"
            sc.display.shading.color_type = "SINGLE"
            sc.display.shading.single_color = (0.62, 0.62, 0.64)
            sc.display.shading.show_cavity = True
            sc.display.shading.show_shadows = True
            sc.display.shading.show_object_outline = True
            sc.render.use_motion_blur = False
            self.out_frames = "frames_clay"

    # ---- light ------------------------------------------------------
    def studio(self, hdri="studio_small_08", strength=1.0, rot=0, backdrop="#0d0f13", backdrop2=None):
        """Light from a real studio HDRI. The camera sees a dark backdrop, the metal reflects the real softboxes."""
        w = bpy.data.worlds.new("studio")
        w.use_nodes = True
        nt = w.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputWorld")
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(polyhaven.hdri_path(hdri))
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value[2] = math.radians(rot)
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        light = nt.nodes.new("ShaderNodeBackground")
        light.inputs[1].default_value = strength
        nt.links.new(env.outputs["Color"], light.inputs[0])
        back = nt.nodes.new("ShaderNodeBackground")
        back.inputs[0].default_value = hexcol(backdrop)
        lp = nt.nodes.new("ShaderNodeLightPath")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
        nt.links.new(light.outputs[0], mix.inputs[1])
        nt.links.new(back.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        self.scene.world = w

    def area(self, pos, look, size=20, power=30, color="#ffffff", name="area"):
        """A softbox. size in cm, power in watts."""
        d = bpy.data.lights.new(name, "AREA")
        d.size = size * U
        d.energy = power
        d.color = hexcol(color)[:3]
        o = bpy.data.objects.new(name, d)
        o.location = v(pos)
        o.rotation_euler = (v(look) - v(pos)).to_track_quat("-Z", "Y").to_euler()
        self.scene.collection.objects.link(o)
        return o

    # ---- materials --------------------------------------------------
    def metal(self, kind="brass", rough=None, lines="x", bevel=0.012, name=None):
        """Machined metal with fine turning lines, uneven polish and soft edges (shader bevel, in cm).
        kind: brass, steel, nickel, dark, cut (the bright sawn face of a cutaway) or a hex colour."""
        presets = {"brass": ("#c89b4a", 0.26), "steel": ("#b9bcc0", 0.22), "nickel": ("#cfc8b8", 0.2),
                   "dark": ("#3a3b3d", 0.4), "cut": ("#e0b765", 0.42), "red": ("#b3261e", 0.35)}
        col, r0 = presets.get(kind, (kind, 0.3))
        rough = r0 if rough is None else rough
        key = name or f"metal_{kind}_{rough}_{lines}"
        if key in self.mats:
            return self.mats[key]
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = hexcol(col)
        b.inputs["Metallic"].default_value = 1.0
        tc = nt.nodes.new("ShaderNodeTexCoord")
        # uneven polish: large soft noise on the roughness
        n1 = nt.nodes.new("ShaderNodeTexNoise")
        n1.inputs["Scale"].default_value = 90
        n1.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = rough * 0.75
        mr.inputs["To Max"].default_value = rough * 1.5
        nt.links.new(n1.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
        # turning lines: noise stretched along one axis, as a very small bump
        mp = nt.nodes.new("ShaderNodeMapping")
        s = {"x": (9000, 12, 12), "y": (12, 9000, 12), "z": (12, 12, 9000)}[lines]
        mp.inputs["Scale"].default_value = s
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        n2 = nt.nodes.new("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = 1.0
        n2.inputs["Detail"].default_value = 3
        nt.links.new(mp.outputs["Vector"], n2.inputs["Vector"])
        bv = nt.nodes.new("ShaderNodeBevel")
        bv.samples = 6
        bv.inputs["Radius"].default_value = bevel * U
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.06
        bump.inputs["Distance"].default_value = 0.0002
        nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bv.outputs["Normal"], bump.inputs["Normal"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        self.mats[key] = m
        return m

    def pbr(self, name, scale=1.0, res="2k"):
        """A scanned CC0 surface from Poly Haven (wood_table_worn, oak_veneer_01, beige_wall_001 ...). scale = repeats per metre."""
        key = f"pbr_{name}_{scale}"
        if key in self.mats:
            return self.mats[key]
        p = polyhaven.tex_paths(name, res)
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

        def img(path, data=False):
            n = nt.nodes.new("ShaderNodeTexImage")
            n.image = bpy.data.images.load(path)
            n.projection = "BOX"
            n.projection_blend = 0.2
            if data:
                n.image.colorspace_settings.name = "Non-Color"
            nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
            return n
        nt.links.new(img(p["diff"]).outputs["Color"], b.inputs["Base Color"])
        if "rough" in p:
            nt.links.new(img(p["rough"], True).outputs["Color"], b.inputs["Roughness"])
        elif "arm" in p:
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(img(p["arm"], True).outputs["Color"], sep.inputs[0])
            nt.links.new(sep.outputs[1], b.inputs["Roughness"])
        if "nor" in p:
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(img(p["nor"], True).outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
        self.mats[key] = m
        return m

    def glow(self, color="#ff3b30", strength=8.0):
        key = f"glow_{color}_{strength}"
        if key not in self.mats:
            m = bpy.data.materials.new(key)
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = hexcol(color)
            b.inputs["Emission Color"].default_value = hexcol(color)
            b.inputs["Emission Strength"].default_value = strength
            self.mats[key] = m
        return self.mats[key]

    def plain(self, color, rough=0.5):
        key = f"plain_{color}_{rough}"
        if key not in self.mats:
            m = bpy.data.materials.new(key)
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = hexcol(color)
            b.inputs["Roughness"].default_value = rough
            self.mats[key] = m
        return self.mats[key]

    # ---- parts (cm) -------------------------------------------------
    def _obj(self, bm, name, mat, pos, rot=(0, 0, 0), smooth=True):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
            try:
                me.set_sharp_from_angle(angle=math.radians(35))
            except Exception:
                pass
        o = bpy.data.objects.new(name, me)
        o.location = v(pos)
        o.rotation_euler = Euler([math.radians(a) for a in rot])
        if mat:
            me.materials.append(mat)
        self.scene.collection.objects.link(o)
        return o

    def cyl(self, r, h, pos, mat=None, axis="z", r2=None, verts=64, name="cyl"):
        """A cylinder (or a cone with r2) of length h along the axis x, y or z, centred on pos."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r * U, radius2=(r if r2 is None else r2) * U, depth=h * U)
        rot = {"z": (0, 0, 0), "x": (0, 90, 0), "y": (-90, 0, 0)}[axis]
        return self._obj(bm, name, mat, pos, rot)

    def box(self, size, pos, mat=None, rot=(0, 0, 0), name="box"):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for vt in bm.verts:
            vt.co = Vector((vt.co.x * size[0] * U, vt.co.y * size[1] * U, vt.co.z * size[2] * U))
        return self._obj(bm, name, mat, pos, rot, smooth=False)

    def plate(self, pts, thick, pos, mat=None, name="plate"):
        """A flat part cut from sheet: pts is the outline as (x, z) in cm, thick is its size in y. Used for keys."""
        bm = bmesh.new()
        vs = [bm.verts.new((x * U, -thick * U / 2, z * U)) for x, z in pts]
        f = bm.faces.new(vs)
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, verts=[e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)], vec=(0, thick * U, 0))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return self._obj(bm, name, mat, pos, smooth=False)

    def spring(self, r, wire, turns, length, pos, mat=None, name="spring"):
        """A coil spring that hangs down from pos (its top). Squeeze it with R.key(s, t, scale=(1, 1, k))."""
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions = "3D"
        sp = cu.splines.new("POLY")
        n = int(turns * 24)
        sp.points.add(n)
        for i in range(n + 1):
            a = i / 24 * 2 * math.pi
            sp.points[i].co = (r * U * math.cos(a), r * U * math.sin(a), -length * U * i / n, 1)
        cu.bevel_depth = wire * U
        cu.bevel_resolution = 4
        o = bpy.data.objects.new(name, cu)
        o.location = v(pos)
        if mat:
            cu.materials.append(mat)
        self.scene.collection.objects.link(o)
        return o

    def cut(self, obj, cutters, face=None):
        """Boolean: remove the cutter shapes from obj. face = material of the new cut faces. The cutters are deleted."""
        cutters = cutters if isinstance(cutters, (list, tuple)) else [cutters]
        if face and face.name not in [m.name for m in obj.data.materials]:
            obj.data.materials.append(face)
        for c in cutters:
            if face:
                c.data.materials.clear()
                c.data.materials.append(face)
            md = obj.modifiers.new("cut", "BOOLEAN")
            md.operation = "DIFFERENCE"
            md.object = c
            md.solver = "EXACT"
            try:
                md.material_mode = "TRANSFER"
            except Exception:
                pass
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
        obj.modifiers.clear()
        obj.data = me
        try:
            me.set_sharp_from_angle(angle=math.radians(35))
        except Exception:
            pass
        for c in cutters:
            bpy.data.objects.remove(c)
        return obj

    def join(self, objs, name="part"):
        """Boolean union of solid parts into the first one."""
        base = objs[0]
        for c in objs[1:]:
            md = base.modifiers.new("u", "BOOLEAN")
            md.operation = "UNION"
            md.object = c
            md.solver = "EXACT"
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        me = bpy.data.meshes.new_from_object(base.evaluated_get(dg))
        base.modifiers.clear()
        base.data = me
        base.name = name
        try:
            me.set_sharp_from_angle(angle=math.radians(35))
        except Exception:
            pass
        for c in objs[1:]:
            bpy.data.objects.remove(c)
        return base

    def empty(self, pos=(0, 0, 0), name="grp"):
        e = bpy.data.objects.new(name, None)
        e.location = v(pos)
        self.scene.collection.objects.link(e)
        return e

    # ---- animation (cm) ---------------------------------------------
    def key(self, o, t, loc=None, rot=None, scale=None, interp="BEZIER"):
        return super().key(o, t, loc=tuple(v(loc)) if loc is not None else None, rot=rot, scale=scale, interp=interp)

    def show(self, objs, t0, t1=None):
        """Visible only from t0 to t1 (render and viewport)."""
        for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
            def k(t, hide):
                o.hide_render = o.hide_viewport = hide
                o.keyframe_insert("hide_render", frame=self.f(t))
                o.keyframe_insert("hide_viewport", frame=self.f(t))
            if t0 > 0:
                k(0, True)
            k(t0, False)
            if t1 is not None:
                k(t1, True)

    # ---- camera (cm) ------------------------------------------------
    def frame(self, t, look, width, az=0, el=5, lens=85, push=None, until=None, shake=None, fstop=5.6, focus=None):
        """Cut to a camera that shows `width` cm across, centred on `look`. az 0 = camera on the -Y side, 90 = on the +X side.
        el = degrees above the horizon. push = (look2, width2[, az2, el2]) reached at `until`. fstop: small = more blur.
        focus = the point that is sharp (default: look)."""
        def pos(l, w, a_, e_):
            half = math.atan((36 * 9 / 16 / 2) / lens)
            d = (w * U / 2) / math.tan(half)
            a, e = math.radians(a_), math.radians(e_)
            return Vector((l[0] * U + d * math.sin(a) * math.cos(e), l[1] * U - d * math.cos(a) * math.cos(e), l[2] * U + d * math.sin(e)))
        p2 = None
        if push:
            az2 = push[2] if len(push) > 2 else az
            el2 = push[3] if len(push) > 3 else el
            p2 = (pos(push[0], push[1], az2, el2), v(push[0]))
        self.shot(t, pos(look, width, az, el), v(look), lens=lens, push=p2, until=until, shake=shake)
        cam = self.cams[-1][1]
        cam.data.clip_start = 0.002
        cam.data.clip_end = 50
        fo = bpy.data.objects.new("focus", None)
        fo.location = v(focus or look)
        self.scene.collection.objects.link(fo)
        if push and until and focus is None:
            fo.keyframe_insert("location", frame=self.f(t))
            fo.location = v(push[0])
            fo.keyframe_insert("location", frame=self.f(until))
            self._interp(fo, "LINEAR")
        cam.data.dof.use_dof = True
        cam.data.dof.focus_object = fo
        cam.data.dof.aperture_fstop = fstop
        return cam

    def _build(self):
        pass
