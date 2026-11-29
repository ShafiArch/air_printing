"""The air printer, second version: a rectangular table, six industrial arms placed around it
(two at the front corners, so the part stays in view), matte materials, and the free form
lattice growing bottom up with a wet band of foam at its top."""
import sys, math
import numpy as np
sys.path.insert(0, "/home/claude/work/tools")
import bpy
from mathutils import Vector, Matrix
import bl
import lattice_obj as LO

from layout import TOP, TW, TD, ARMS, RISERS
import layout
OBJ = np.array(layout.OBJ)      # where the part stands on the table


def mats():
    M = type("M", (), {})()
    M.body = bl.mat("robot_body", bl.srgb("#dcdcd7"), rough=0.78, spec=0.22)
    M.joint = bl.mat("robot_joint", bl.srgb("#a3a49f"), rough=0.75, spec=0.2)
    M.dark = bl.mat("robot_dark", bl.srgb("#3c3d3f"), rough=0.75, spec=0.2)
    M.tool = bl.mat("tool_white", bl.srgb("#efeee9"), rough=0.75, spec=0.2)
    M.steel = bl.mat("steel_matte", bl.srgb("#9b9b97"), rough=0.6, spec=0.25)
    M.accent = bl.mat("accent_matte", bl.ACCENT, rough=0.72, spec=0.2)
    M.top = bl.mat("table_top", bl.srgb("#e9e7e2"), rough=0.85, spec=0.15)
    M.edge = bl.mat("table_edge", bl.srgb("#c9c6bf"), rough=0.85, spec=0.15)
    M.leg = bl.mat("table_leg", bl.srgb("#4a4b4d"), rough=0.75, spec=0.2)
    M.strut = bl.mat("lattice", bl.srgb("#8f6d55"), rough=0.85, spec=0.15)
    M.strut_in = bl.mat("lattice_inner", bl.srgb("#6a4f3e"), rough=0.85, spec=0.15)
    M.wet = bl.mat("wet_medium", bl.srgb("#c8b096"), rough=0.7, spec=0.2)
    M.air = bl.mat("air", bl.srgb("#e3825a"), rough=0.75, spec=0.15)
    return M


def box(c, size, m, name="box", bevel=0.0, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    if rot is not None:
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        bv = ob.modifiers.new("bev", "BEVEL"); bv.width = bevel; bv.segments = 4; bv.limit_method = "NONE"
    ob.data.materials.append(m)
    return ob


def table(M):
    t = 0.05
    box((0, 0, TOP - t / 2), (TW, TD, t), M.top, "tabletop", bevel=0.006)
    box((0, -TD / 2 + 0.004, TOP - t / 2 - 0.001), (TW - 0.01, 0.01, t - 0.004), M.edge, "edge_front")
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((sx * (TW / 2 - 0.09), sy * (TD / 2 - 0.09), (TOP - t) / 2), (0.06, 0.06, TOP - t), M.leg, "leg")
    for sy in (-1, 1):
        box((0, sy * (TD / 2 - 0.09), TOP - t - 0.05), (TW - 0.18, 0.05, 0.08), M.leg, "apron")
    for sx in (-1, 1):
        box((sx * (TW / 2 - 0.09), 0, TOP - t - 0.05), (0.05, TD - 0.18, 0.08), M.leg, "apron")
    # a small controller on the table, as in a working cell
    box((-1.05, 0.72, TOP + 0.11), (0.34, 0.22, 0.22), M.joint, "controller", bevel=0.012)
    box((-1.05, 0.605, TOP + 0.15), (0.24, 0.01, 0.08), M.dark, "controller_panel")


# ---- the arm, in the manner of a compact industrial six axis robot ----
def _frame_quat(xax, yax, zax):
    R = Matrix((xax, yax, zax)).transposed()
    return R.to_quaternion()


def rbox_axis(p1, p2, w, h, side, m, bevel=0.03, name="link"):
    return bl.rbox(p1, p2, w, h, side, m, bevel=bevel, name=name)


def arm(base, target, approach, M, name="arm", L1=0.60, L2=0.56, hose=True):
    B, T, a = Vector(base), Vector(target), Vector(approach).normalized()
    tool = (0.05, 0.20, 0.17)            # flange, injector body, needle
    W = T - a * sum(tool)
    S = B + Vector((0, 0, 0.42))
    v = W - S
    u = Vector((v.x, v.y, 0)).normalized()
    S = S + u * 0.07                     # shoulder axis sits ahead of the turret axis
    v = W - S
    side = Vector((0, 0, 1)).cross(u).normalized()
    dr, dz = v.dot(u), v.z
    d = min(math.hypot(dr, dz), L1 + L2 - 1e-3)
    th = math.atan2(dz, dr)
    al = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    t1 = th + al
    E = S + u * (L1 * math.cos(t1)) + Vector((0, 0, L1 * math.sin(t1)))
    f = (W - E).normalized()
    q = _frame_quat(u, side, Vector((0, 0, 1)))
    # base plate and turret
    box(B + Vector((0, 0, 0.025)), (0.34, 0.34, 0.05), M.dark, name + "_plate", bevel=0.015, rot=q)
    bl.cyl(B + Vector((0, 0, 0.05)), B + Vector((0, 0, 0.17)), 0.135, M.body, name=name + "_turret")
    bl.cyl(B + Vector((0, 0, 0.05)), B + Vector((0, 0, 0.075)), 0.142, M.joint, name=name + "_turret_ring")
    # carousel carrying the shoulder
    car = B + Vector((0, 0, 0.17)) + u * 0.035
    rbox_axis(car, S + Vector((0, 0, 0.02)), 0.21, 0.23, side, M.body, bevel=0.05, name=name + "_carousel")
    bl.cyl(S - side * 0.15, S + side * 0.09, 0.105, M.body, name=name + "_shoulder")
    bl.cyl(S - side * 0.165, S - side * 0.15, 0.085, M.joint, name=name + "_shoulder_cap")
    # upper arm, beside the shoulder motor
    off = -side * 0.035
    rbox_axis(S + off, E + off, 0.125, 0.115, side, M.body, bevel=0.04, name=name + "_upper")
    bl.cyl(E - side * 0.10, E + side * 0.06, 0.085, M.body, name=name + "_elbow")
    bl.cyl(E - side * 0.115, E - side * 0.10, 0.068, M.joint, name=name + "_elbow_cap")
    # the motor housing behind the elbow, then the forearm
    rbox_axis(E - f * 0.17 + Vector((0, 0, 0.0)), E + f * 0.08, 0.13, 0.14, side, M.body, bevel=0.045, name=name + "_a4")
    bl.cyl(E + f * 0.08, W - f * 0.05, 0.056, M.body, r2=0.047, name=name + "_fore")
    bl.cyl(W - f * 0.05, W - f * 0.03, 0.05, M.joint, name=name + "_fore_ring")
    bl.cyl(W - side * 0.055, W + side * 0.055, 0.048, M.body, name=name + "_wrist")
    bl.cyl(W - side * 0.062, W - side * 0.055, 0.036, M.joint, name=name + "_wrist_cap")
    # flange and the syringe like injector
    f0, f1 = W + a * 0.01, W + a * tool[0]
    bl.cyl(f0, f1, 0.038, M.dark, name=name + "_flange")
    b1 = f1 + a * tool[1]
    bl.cyl(f1, b1, 0.034, M.tool, name=name + "_injector")
    bl.cyl(f1 + a * 0.035, f1 + a * 0.06, 0.0365, M.accent, name=name + "_band")
    box(f1 + a * 0.11 + side * 0.04, (0.03, 0.035, 0.06), M.dark, name + "_valve", bevel=0.006,
        rot=_frame_quat(side, a.cross(side).normalized(), a) if abs(a.dot(side)) < 0.99 else None)
    bl.cyl(b1, b1 + a * 0.03, 0.026, M.steel, r2=0.006, name=name + "_hub")
    bl.cyl(b1 + a * 0.025, T, 0.003, M.steel, verts=12, name=name + "_needle")
    if hose:
        up_f = side.cross(f).normalized()
        if up_f.z < 0:
            up_f = -up_f
        pts = [f1 + a * 0.10 + side * 0.055,
               W + side * 0.065 + up_f * 0.03,
               E.lerp(W, 0.5) + up_f * 0.062 + side * 0.03,
               E + up_f * 0.06 + side * 0.06 - f * 0.05]
        bl.hose(pts, 0.008, M.accent, name=name + "_hose")
    return W, E, S


# ---- the lattice at a moment of the print ----
_ico = None


def _icosphere():
    global _ico
    if _ico is None:
        t = (1 + 5 ** 0.5) / 2
        v = np.array([[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t],
                      [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]], float)
        f = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6],
                      [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        # one subdivision
        mid = {}
        verts = list(v)
        def m(i, j):
            k = (min(i, j), max(i, j))
            if k not in mid:
                p = (verts[i] + verts[j]) / 2
                verts.append(p / np.linalg.norm(p))
                mid[k] = len(verts) - 1
            return mid[k]
        nf = []
        for a, b, c in f:
            ab, bc, ca = m(a, b), m(b, c), m(c, a)
            nf += [[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]]
        _ico = (np.array(verts), np.array(nf))
    return _ico


def tubes(P0, P1, r, sides=8):
    d = P1 - P0
    L = np.linalg.norm(d, axis=1, keepdims=True)
    d = d / np.maximum(L, 1e-9)
    ref = np.where(np.abs(d[:, 2:3]) < 0.9, np.array([[0, 0, 1.0]]), np.array([[1.0, 0, 0]]))
    u = np.cross(d, ref); u /= np.linalg.norm(u, axis=1, keepdims=True)
    w = np.cross(d, u)
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ring = np.cos(ang)[None, :, None] * u[:, None, :] + np.sin(ang)[None, :, None] * w[:, None, :]
    rr = r[:, None, None]
    v0 = P0[:, None, :] + rr * ring
    v1 = P1[:, None, :] + rr * ring
    V = np.concatenate([v0, v1], axis=1).reshape(-1, 3)
    n = len(P0)
    base = (np.arange(n) * 2 * sides)[:, None]
    k = np.arange(sides)[None, :]
    a = base + k; b = base + (k + 1) % sides; c = b + sides; dd = a + sides
    F = np.concatenate([np.stack([a, b, c], -1), np.stack([a, c, dd], -1)], axis=1).reshape(-1, 3)
    return V, F


def nodes(C, r):
    iv, if_ = _icosphere()
    V = (C[:, None, :] + r[:, None, None] * iv[None, :, :]).reshape(-1, 3)
    F = (if_[None, :, :] + (np.arange(len(C)) * len(iv))[:, None, None]).reshape(-1, 3)
    return V, F


def seed_times(S, intro, inj, rng=7):
    z = S[:, 2] / LO.HS
    jit = np.random.default_rng(rng).uniform(-0.6, 0.6, len(S))
    return intro + z * inj + jit


def lattice_meshes(D, ridges, t_seed, t, wet=6.0, airt=2.2, offset=(0, 0, 0), intro=0.0, inj=50.0):
    """Struts (set and wet), wet walls and fresh air walls at time t. Nothing rises above the front."""
    V, E, EC, RO, S = D["V"], D["E"], D["EC"], D["RO"], D["S"]
    off = np.array(offset)
    tc = np.where(EC >= 0, t_seed[np.clip(EC, 0, None)], -1e9)
    et = tc.max(axis=1)
    zmax = np.maximum(V[E[:, 0], 2], V[E[:, 1], 2])
    et = np.maximum(et, intro + (zmax / LO.HS) * inj - 0.6)
    on = et <= t
    Ein = E[on]
    P0, P1 = V[Ein[:, 0]] + off, V[Ein[:, 1]] + off
    zmid = (P0[:, 2] + P1[:, 2]) / 2 - off[2]
    r = 0.0062 - 0.0020 * np.clip(zmid / LO.HS, 0, 1)
    mid = (P0 + P1) / 2 - off
    sp = float(D["sp"])
    edge = (mid[:, 2] < 0.03) | (np.abs(LO.scoop(mid)) < 0.2 * sp) & (LO.d_outer(mid) > -LO.T * 0.45)
    r = np.where(edge, r * 1.9, r)
    tv, tf = tubes(P0, P1, r)
    inner = LO.d_outer(mid) < -LO.T * 0.55
    fm = np.repeat(inner.astype(np.int32), 16)
    used = np.unique(Ein.ravel())
    zc = V[used, 2]
    nv, nf = nodes(V[used] + off, (0.0070 - 0.0022 * np.clip(zc / LO.HS, 0, 1)))
    nin = LO.d_outer(V[used]) < -LO.T * 0.55
    strut_v = np.concatenate([tv, nv]); strut_f = np.concatenate([tf, nf + len(tv)])
    strut_m = np.concatenate([fm, np.repeat(nin.astype(np.int32), 80)])
    # walls: present from the moment both cells exist until they drain
    wet_v, wet_f, air_v, air_f = [], [], [], []
    nw = na = 0
    for k, poly in enumerate(ridges):
        a, b = RO[k]
        ta = t_seed[a]
        tb = t_seed[b] if b >= 0 else ta
        born = max(ta, tb, intro + (V[poly, 2].max() / LO.HS) * inj - 0.6)
        if born > t or t - born > wet:
            continue
        pts = V[poly] + off
        c = pts.mean(axis=0)
        n = len(pts)
        tri = np.array([[n, i, (i + 1) % n] for i in range(n)])
        if t - born < airt:
            air_v.append(np.vstack([pts, c])); air_f.append(tri + na); na += n + 1
        else:
            wet_v.append(np.vstack([pts, c])); wet_f.append(tri + nw); nw += n + 1
    cat = lambda L, d: np.concatenate(L) if L else np.zeros((0, d))
    return (strut_v, strut_f, strut_m), (cat(wet_v, 3), cat(wet_f, 3).astype(int)), (cat(air_v, 3), cat(air_f, 3).astype(int))


def front_targets(D, t_seed, t, arms, window=1.4):
    """For each arm, a point on the growth front on its side of the part."""
    S = D["S"]
    c = OBJ
    out = []
    recent = np.abs(t_seed - t) < window
    for (ax, ay) in arms:
        dirv = np.array([ax, ay]) - c
        ang_arm = math.atan2(dirv[1], dirv[0])
        idx = np.where(recent)[0]
        if len(idx) == 0:
            idx = np.argsort(np.abs(t_seed - t))[:20]
        sp = S[idx]
        ang = np.arctan2(sp[:, 1] + c[1] - c[1], sp[:, 0])
        ang = np.arctan2(sp[:, 1], sp[:, 0])
        da = np.abs(np.angle(np.exp(1j * (ang - ang_arm))))
        k = idx[np.argmin(da + 0.0 * sp[:, 2])]
        p = S[k]
        out.append(np.array([p[0] + c[0], p[1] + c[1], p[2] + TOP]))
    return out


def riser(B, h, M, name="riser"):
    if h <= 0:
        return B
    box(Vector((B.x, B.y, B.z + h / 2)), (0.36, 0.36, h), M.leg, name, bevel=0.01)
    return Vector((B.x, B.y, B.z + h))


def lights():
    bl.world((0.66, 0.66, 0.67), 0.42)
    bl.area_light((-2.6, -3.0, 4.0), (0, 0.1, TOP + 0.4), 3.2, 560, "key")
    bl.area_light((3.4, -2.4, 2.4), (0, 0.1, TOP + 0.5), 3.5, 190, "fill")
    bl.area_light((0.6, 3.4, 3.6), (0, 0.1, TOP + 0.6), 2.6, 380, "rim")
