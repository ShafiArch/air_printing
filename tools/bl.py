"""Blender helpers for the Air Printing renders: materials, meshes from numpy, the robotic
arm with a syringe like air injector, lights, camera and render settings."""
import math
import numpy as np
import bpy
from mathutils import Vector, Quaternion, Matrix

ACCENT = (0.552, 0.082, 0.028)      # #c4512f in linear RGB


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def reset(engine="CYCLES"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = engine
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.sample_clamp_indirect = 6.0
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "8"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.3
    return sc


def world(color=(0.62, 0.62, 0.62), strength=0.45):
    w = bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = w.node_tree.nodes.get("Background")
    if bg is None:
        bg = w.node_tree.nodes.new("ShaderNodeBackground")
        out = w.node_tree.nodes.new("ShaderNodeOutputWorld")
        w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength
    return w


def mat(name, color, rough=0.5, metal=0.0, coat=0.0, spec=0.5, alpha=1.0, transmission=0.0, ior=1.45, emit=None, emit_strength=0.0):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    for key in ("Coat Weight", "Coat"):
        if key in p.inputs:
            p.inputs[key].default_value = coat
            break
    for key in ("Specular IOR Level", "Specular"):
        if key in p.inputs:
            p.inputs[key].default_value = spec
            break
    if transmission:
        for key in ("Transmission Weight", "Transmission"):
            if key in p.inputs:
                p.inputs[key].default_value = transmission
                break
        p.inputs["IOR"].default_value = ior
    if alpha < 1.0:
        p.inputs["Alpha"].default_value = alpha
    if emit is not None:
        for key in ("Emission Color", "Emission"):
            if key in p.inputs:
                p.inputs[key].default_value = (*emit, 1)
                break
        p.inputs["Emission Strength"].default_value = emit_strength
    return m


def mesh_obj(name, verts, faces, mats=None, mat_index=None, smooth=True, location=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    nv, nf = len(verts), len(faces)
    me.vertices.add(nv)
    me.vertices.foreach_set("co", np.asarray(verts, np.float32).ravel())
    me.loops.add(nf * 3)
    me.loops.foreach_set("vertex_index", np.asarray(faces, np.int32).ravel())
    me.polygons.add(nf)
    me.polygons.foreach_set("loop_start", np.arange(0, nf * 3, 3, dtype=np.int32))
    if hasattr(me.polygons[0] if nf else None, "loop_total"):
        try:
            me.polygons.foreach_set("loop_total", np.full(nf, 3, np.int32))
        except Exception:
            pass
    me.update(calc_edges=True)
    me.validate(clean_customdata=False)
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(nf, bool))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mats:
        for m in mats:
            me.materials.append(m)
        if mat_index is not None:
            me.polygons.foreach_set("material_index", np.asarray(mat_index, np.int32))
    ob.location = location
    return ob


def _orient(ob, p1, p2):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    ob.location = (p1 + p2) / 2
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return d.length


def cyl(p1, p2, r, m, verts=48, r2=None, name="cyl"):
    d = (Vector(p2) - Vector(p1)).length
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=d)
    ob = bpy.context.active_object
    ob.name = name
    _orient(ob, p1, p2)
    ob.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    except Exception:
        pass
    return ob


def sphere(c, r, m, name="sph"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=c)
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return ob


def rbox(p1, p2, w, h, side, m, bevel=0.025, name="rbox"):
    """Rounded box from p1 to p2; w across (in the arm plane), h along the side axis."""
    p1, p2, side = Vector(p1), Vector(p2), Vector(side).normalized()
    d = p2 - p1
    L = d.length
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (w, h, L)
    zax = d.normalized()
    yax = side
    xax = yax.cross(zax).normalized()
    yax = zax.cross(xax).normalized()
    R = Matrix((xax, yax, zax)).transposed()
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = R.to_quaternion()
    ob.location = (p1 + p2) / 2
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = ob.modifiers.new("bev", "BEVEL")
    bv.width = bevel
    bv.segments = 5
    bv.limit_method = "NONE"
    ob.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return ob


def hose(points, r, m, name="hose"):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 4
    cu.resolution_u = 16
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(m)
    return ob


class Mats:
    def __init__(self):
        self.white = mat("robot_white", srgb("#eeeeeb"), rough=0.32, coat=0.25)
        self.dark = mat("robot_dark", srgb("#2a2b2d"), rough=0.42)
        self.steel = mat("steel", (0.78, 0.78, 0.78), rough=0.22, metal=1.0)
        self.needle = mat("needle", (0.9, 0.9, 0.9), rough=0.12, metal=1.0)
        self.accent = mat("accent", ACCENT, rough=0.42)
        self.graphite = mat("graphite", srgb("#3a3b3d"), rough=0.5)


def arm(base, target, approach, M, L1=0.74, L2=0.68, sh=0.42, tool=(0.06, 0.22, 0.30), name="arm", hose_on=True):
    """A six axis arm on a base point, its needle tip on target, the needle along approach.
    tool = (flange, barrel, needle) lengths. Returns the wrist, elbow and shoulder points."""
    B, T, a = Vector(base), Vector(target), Vector(approach).normalized()
    fl, ba, ne = tool
    W = T - a * (fl + ba + ne)
    S = B + Vector((0, 0, sh))
    v = W - S
    u = Vector((v.x, v.y, 0)).normalized()
    dr, dz = v.dot(u), v.z
    d = math.hypot(dr, dz)
    d = min(d, L1 + L2 - 1e-3)
    th = math.atan2(dz, dr)
    al = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    t1 = th + al
    E = S + u * (L1 * math.cos(t1)) + Vector((0, 0, L1 * math.sin(t1)))
    side = Vector((0, 0, 1)).cross(u).normalized()
    cyl(B, B + Vector((0, 0, 0.07)), 0.165, M.dark, name=name + "_base")
    cyl(B + Vector((0, 0, 0.07)), B + Vector((0, 0, 0.30)), 0.115, M.white, name=name + "_turret")
    cyl(B + Vector((0, 0, 0.29)), B + Vector((0, 0, 0.325)), 0.12, M.accent, name=name + "_band")
    cyl(B + Vector((0, 0, 0.32)), S, 0.095, M.white, name=name + "_neck")
    cyl(S - side * 0.135, S + side * 0.135, 0.105, M.dark, name=name + "_shoulder")
    rbox(S, E, 0.125, 0.14, side, M.white, bevel=0.03, name=name + "_upper")
    cyl(E - side * 0.11, E + side * 0.11, 0.082, M.dark, name=name + "_elbow")
    cyl(E, W, 0.064, M.white, r2=0.048, name=name + "_fore")
    sphere(W, 0.057, M.dark, name=name + "_wrist")
    f0 = W + a * 0.015
    f1 = W + a * fl
    cyl(f0, f1, 0.048, M.dark, name=name + "_flange")
    b1 = f1 + a * ba
    cyl(f1, b1, 0.032, M.steel, name=name + "_barrel")
    cyl(f1 + a * (ba * 0.16), f1 + a * (ba * 0.25), 0.035, M.accent, name=name + "_ring")
    cyl(b1, b1 + a * 0.032, 0.027, M.accent, r2=0.007, name=name + "_hub")
    cyl(b1 + a * 0.028, T, 0.0038, M.needle, verts=16, name=name + "_needle")
    if hose_on:
        def up(p, q):
            dd = (q - p).normalized()
            n = side.cross(dd).normalized()
            return n if n.z >= 0 else -n
        uf, uu = up(E, W), up(S, E)
        ue = (uf + uu).normalized()
        p = [f1 + up(W, b1) * 0.042 + a * 0.03,
             W + uf * 0.066,
             E.lerp(W, 0.5) + uf * 0.062,
             E + ue * 0.092,
             S.lerp(E, 0.5) + uu * 0.080,
             S + uu * 0.112 - u * 0.02,
             B + Vector((0, 0, 0.25)) - u * 0.125,
             B + Vector((0, 0, 0.03)) - u * 0.185]
        hose(p, 0.0095, M.accent, name=name + "_hose")
    return W, E, S


def area_light(loc, target, size, energy, name="L", color=(1, 1, 1)):
    l = bpy.data.lights.new(name, "AREA")
    l.size = size
    l.energy = energy
    l.color = color
    ob = bpy.data.objects.new(name, l)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("-Z", "Y")
    return ob


def sun(direction, energy=3.0, angle=2.0, name="Sun"):
    l = bpy.data.lights.new(name, "SUN")
    l.energy = energy
    l.angle = math.radians(angle)
    ob = bpy.data.objects.new(name, l)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector(direction).to_track_quat("-Z", "Y")
    return ob


def camera(loc, target, lens=45, name="Cam", ortho=None, shift=(0, 0)):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.sensor_width = 36
    if ortho:
        cam.type = "ORTHO"
        cam.ortho_scale = ortho
    cam.shift_x, cam.shift_y = shift
    cam.clip_end = 200
    ob = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("-Z", "Y")
    bpy.context.scene.camera = ob
    return ob


def catcher(size=40, z=0.0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    ob = bpy.context.active_object
    ob.name = "catcher"
    ob.is_shadow_catcher = True
    return ob


def hexprism(r, h, m, z0=0.0, name="hex", bevel=0.006):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=h, location=(0, 0, z0 + h / 2))
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(m)
    if bevel:
        bv = ob.modifiers.new("bev", "BEVEL")
        bv.width = bevel
        bv.segments = 3
    return ob


def render(path, w, h, samples=96, pct=100):
    sc = bpy.context.scene
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = pct
    sc.cycles.samples = samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
