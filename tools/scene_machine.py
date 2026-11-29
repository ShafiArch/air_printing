"""The six arm air printer: hexagonal block of medium on a plinth, six arms on a hexagonal
ring, needles in the growing bubbles. Used for the hero render and the GIF frames."""
import sys, math
import numpy as np
sys.path.insert(0, "/home/claude/work/tools")
import bpy
from mathutils import Vector
import bl

PLINTH_H = 0.34
RING_R = 1.60
ARM_ANGLES = [0, 60, 120, 180, 240, 300]


def hex_verts(r, z0, z1, rot=0.0):
    a = np.radians(np.arange(6) * 60 + rot)
    v = [(r * math.cos(t), r * math.sin(t), z0) for t in a] + [(r * math.cos(t), r * math.sin(t), z1) for t in a]
    f = [[0, 2, 1], [0, 3, 2], [0, 4, 3], [0, 5, 4], [6, 7, 8], [6, 8, 9], [6, 9, 10], [6, 10, 11]]
    for i in range(6):
        j = (i + 1) % 6
        f += [[i, j, 6 + j], [i, 6 + j, 6 + i]]
    return np.array(v, np.float32), np.array(f, np.int32)


def clay_mats():
    skin = bl.mat("clay_skin", bl.srgb("#b7a084"), rough=0.5, coat=0.12, spec=0.45)
    section = bl.mat("clay_section", bl.srgb("#ddd0bd"), rough=0.85, spec=0.3)
    air = bl.mat("air_cells", bl.srgb("#e48a62"), rough=0.6, spec=0.35)
    return [skin, section, air]


def build_frame(M):
    v, f = hex_verts(0.69, 0.0, PLINTH_H)
    pl = bl.mesh_obj("plinth", v, f, mats=[M.graphite], smooth=False)
    bv = pl.modifiers.new("bev", "BEVEL"); bv.width = 0.008; bv.segments = 3
    v, f = hex_verts(0.697, PLINTH_H - 0.04, PLINTH_H - 0.024)
    bl.mesh_obj("plinth_edge", v, f, mats=[M.accent], smooth=False)
    pts = [Vector((RING_R * math.cos(math.radians(a)), RING_R * math.sin(math.radians(a)), 0.035)) for a in ARM_ANGLES]
    for i in range(6):
        p, q = pts[i], pts[(i + 1) % 6]
        bl.rbox(p, q, 0.10, 0.07, Vector((0, 0, 1)), M.graphite, bevel=0.012, name=f"ring{i}")
    return pts


def load_block(npz, z0=PLINTH_H, mats=None):
    d = np.load(npz)
    v = d["verts"].copy()
    v[:, 2] += z0
    ob = bl.mesh_obj("block", v, d["faces"], mats=mats, mat_index=d["mat"])
    return ob, d


def pick_targets(d, z0=PLINTH_H, wedge=(240, 300), margin=10):
    seeds, radii, sp = d["seeds"], d["radii"], float(d["spacing"])
    ang = (np.degrees(np.arctan2(seeds[:, 1], seeds[:, 0])) + 360) % 360
    rad = np.hypot(seeds[:, 0], seeds[:, 1])
    out = []
    for a in ARM_ANGLES:
        da = (ang - a + 180) % 360 - 180
        cand = (np.abs(da) < 30) & (radii > 0) & (radii < 0.7 * sp) & (rad > 0.16) & (rad < 0.50)
        if wedge:
            inw = (ang > wedge[0] - margin) & (ang < wedge[1] + margin)
            cand &= ~inw
        idx = np.where(cand)[0]
        if len(idx) == 0:
            out.append(None)
            continue
        i = idx[np.argmin(radii[idx])]
        p = seeds[i].copy(); p[2] += z0
        out.append(p)
    return out


def approach_for(a_deg, T, z0=PLINTH_H):
    t = math.radians(a_deg)
    Q = Vector((1.15 * math.cos(t), 1.15 * math.sin(t), z0 + 1.30))
    return (Vector(T) - Q).normalized()


def build_arms(M, targets, park=None):
    for k, a in enumerate(ARM_ANGLES):
        t = math.radians(a)
        B = Vector((RING_R * math.cos(t), RING_R * math.sin(t), 0.0))
        T = targets[k]
        if T is None:
            T = Vector((0.75 * math.cos(t), 0.75 * math.sin(t), PLINTH_H + 0.85))
        T = Vector(T)
        ap = approach_for(a, T)
        bl.arm(B, T, ap, M, name=f"arm{k}")
        # air supply hose on the floor, from the plinth to the arm
        u = Vector((math.cos(t), math.sin(t), 0))
        sd = Vector((-math.sin(t), math.cos(t), 0))
        bl.hose([u * 0.70 + Vector((0, 0, 0.06)), u * 0.86 + Vector((0, 0, 0.02)),
                 u * (RING_R - 0.42) + Vector((0, 0, 0.02)), B + Vector((0, 0, 0.03)) - u * 0.19],
                0.0095, M.accent, name=f"floorhose{k}")


def lights_studio():
    bl.world((0.62, 0.62, 0.64), 0.22)
    bl.area_light((-2.8, -3.2, 4.4), (0, 0, 0.6), 3.0, 500, "key")
    bl.area_light((3.6, -2.2, 2.3), (0, 0, 0.7), 3.5, 200, "fill")
    bl.area_light((0.8, 3.6, 3.8), (0, 0, 0.8), 2.5, 420, "rim")
