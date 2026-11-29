"""Frames for the GIF: six arm injectors build a lattice inside a block of medium, bottom to top.
Opposite arms fire together. Each frame: bubble radii at that moment, a new mesh, arms posed
at their needle targets, Cycles render with a transparent background.
usage: gif_frames.py <outdir> [first] [last]"""
import sys, os, math, time, json
import numpy as np
sys.path.insert(0, "/home/claude/work/tools")
import geom, make_block
import bpy
from mathutils import Vector
import bl, scene_machine as sm

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
R, H = 0.62, 0.70
N = 120
WALL = 0.014
STEP = 0.0085
WEDGE = (240, 300)
W_PX, H_PX, SAMPLES = 960, 540, 16

INTRO, INJ, TAIL, HOLD = 6, 48, 9, 9
GROW = 9
TOTAL = INTRO + INJ + TAIL + HOLD

hexf = lambda p: geom.sd_hexprism(p, R, H)
seeds = geom.cvt_seeds(hexf, (-R, -R, 0), (R, R, H), N, samples=70000, iters=40, rng=3)
sp = float(np.median(geom.neighbour_spacing(seeds)))
ang = (np.degrees(np.arctan2(seeds[:, 1], seeds[:, 0])) + 360) % 360
rad = np.hypot(seeds[:, 0], seeds[:, 1])
hidden = (ang > WEDGE[0]) & (ang < WEDGE[1]) & (rad > 0.05)
sector = np.round(ang / 60).astype(int) % 6
pair_offset = {0: 0.0, 3: 0.0, 1: 1.0, 4: 1.0, 2: 2.0, 5: 2.0}

t_inj = np.zeros(len(seeds))
plan = {}
for k in range(6):
    idx = np.where((sector == k) & ~hidden)[0]
    idx = idx[np.lexsort((ang[idx], np.round(seeds[idx, 2] / (0.6 * sp))))]
    n = len(idx)
    step_f = (INJ - 3) / max(n, 1)
    times = INTRO + pair_offset[k] + np.arange(n) * step_f
    t_inj[idx] = times
    plan[k] = (idx, times)
hid = np.where(hidden)[0]
order = hid[np.argsort(seeds[hid, 2])]
t_inj[order] = INTRO + np.linspace(0, INJ - 4, len(order))
r_final = 1.15 * sp


def radii_at(t):
    x = np.clip((t - t_inj) / GROW, 0, 1)
    e = 1 - (1 - x) ** 2.2
    r = np.where(t >= t_inj, r_final * (0.12 + 0.88 * e), 0.0)
    return r


def park(k):
    a = math.radians(sm.ARM_ANGLES[k])
    return Vector((1.02 * math.cos(a), 1.02 * math.sin(a), sm.PLINTH_H + H + 0.10))


def tip_at(k, t):
    idx, times = plan[k]
    P = [Vector(seeds[i]) + Vector((0, 0, sm.PLINTH_H)) for i in idx]
    if len(P) == 0:
        return park(k), 0.0
    t0 = times[0]
    tl = times[-1] + 2
    if t <= t0 - INTRO:
        return park(k), 0.0
    if t < t0:
        u = (t - (t0 - INTRO)) / INTRO
        u = u * u * (3 - 2 * u)
        return park(k).lerp(P[0], u), 0.0
    if t >= tl:
        return P[-1], 0.0
    j = int(np.searchsorted(times, t, side="right") - 1)
    j = max(0, min(j, len(P) - 1))
    if j == len(P) - 1:
        return P[j], 0.0
    span = times[j + 1] - times[j]
    u = (t - times[j]) / span
    dwell = 0.38
    if u < dwell:
        return P[j], 0.0
    v = (u - dwell) / (1 - dwell)
    v = v * v * (3 - 2 * v)
    return P[j].lerp(P[j + 1], v), math.sin(math.pi * v)


first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
last = int(sys.argv[3]) if len(sys.argv) > 3 else INTRO + INJ + TAIL - 1
json.dump({"total": TOTAL, "spacing": sp, "n": N}, open(os.path.join(OUT, "info.json"), "w"))

for fr in range(first, last + 1):
    path = os.path.join(OUT, f"f{fr:03d}.png")
    if os.path.exists(path):
        continue
    t0 = time.time()
    t = min(fr, INTRO + INJ + TAIL - 1)
    r = radii_at(t)
    keep = r > 1e-6
    verts, faces, mi = make_block.mesh_for(seeds[keep], r[keep], R, H, WALL, STEP, WEDGE, blur=0.6)
    tm = time.time() - t0
    bl.reset()
    sc = bpy.context.scene
    sc.cycles.adaptive_threshold = 0.03
    M = bl.Mats()
    sm.build_frame(M)
    v = verts.copy(); v[:, 2] += sm.PLINTH_H
    bl.mesh_obj("block", v, faces, mats=sm.clay_mats(), mat_index=mi)
    for k, a in enumerate(sm.ARM_ANGLES):
        T, lift = tip_at(k, t)
        ap = sm.approach_for(a, T)
        T = T - ap * (0.22 * lift)
        th = math.radians(a)
        B = Vector((sm.RING_R * math.cos(th), sm.RING_R * math.sin(th), 0.0))
        bl.arm(B, T, ap, M, name=f"arm{k}")
        u = Vector((math.cos(th), math.sin(th), 0))
        bl.hose([u * 0.70 + Vector((0, 0, 0.06)), u * 0.86 + Vector((0, 0, 0.02)),
                 u * (sm.RING_R - 0.42) + Vector((0, 0, 0.02)), B + Vector((0, 0, 0.03)) - u * 0.19],
                0.0095, M.accent, name=f"floorhose{k}")
    sm.lights_studio()
    bl.catcher()
    bl.camera((0.2, -4.2, 3.05), (0.0, 0.0, 0.66), lens=40)
    bl.render(path, W_PX, H_PX, SAMPLES)
    print(f"frame {fr}/{TOTAL - 1}: mesh {tm:.1f}s, total {time.time() - t0:.1f}s, cells {keep.sum()}", flush=True)
