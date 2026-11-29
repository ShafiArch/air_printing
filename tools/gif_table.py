"""Frames for the GIF, second version: on the table, six arms follow the growth front while the
lattice rises; fresh cells show orange (air), wet walls drain into struts below the front.
usage: gif_table.py <outdir> [first] [last]"""
import sys, os, math, json, time
import numpy as np
sys.path.insert(0, "/home/claude/work/tools")
import bpy
from mathutils import Vector
import bl, scene_table as st, lattice_obj as LO

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
INTRO, INJ, TAIL, HOLD = 5.0, 50.0, 7, 12
TOTAL = int(INTRO + INJ) + TAIL
W_PX, H_PX, SAMPLES = 960, 540, 16

D, ridges = LO.load("/home/claude/work/cache/lattice_obj.npz")
ts = st.seed_times(D["S"], INTRO, INJ)
last_t = ts.max()

# raw targets for every frame, then smoothed so each arm sweeps along the front
frames = np.arange(TOTAL + 1)
raw = np.array([st.front_targets(D, ts, min(max(f, INTRO + 0.5), last_t), st.ARMS) for f in frames])   # F x 6 x 3
sm = raw.copy()
for k in range(raw.shape[1]):
    for c in range(3):
        sm[:, k, c] = np.convolve(np.pad(raw[:, k, c], 3, mode="edge"), np.ones(7) / 7, mode="valid")
rest = []
for (ax, ay) in st.ARMS:
    v = np.array([st.OBJ[0] - ax, st.OBJ[1] - ay]); v /= np.linalg.norm(v)
    rest.append(np.array([ax + v[0] * 0.45, ay + v[1] * 0.45, st.TOP + 0.75]))
rest = np.array(rest)


def tip(k, f):
    if f < INTRO:
        u = f / INTRO
        u = u * u * (3 - 2 * u)
        return rest[k] * (1 - u) + sm[int(INTRO), k] * u
    return sm[min(int(f), TOTAL), k]


first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
last = int(sys.argv[3]) if len(sys.argv) > 3 else TOTAL
json.dump({"total": TOTAL + 1 + HOLD, "rendered": TOTAL + 1}, open(os.path.join(OUT, "info.json"), "w"))
for fr in range(first, last + 1):
    path = os.path.join(OUT, f"f{fr:03d}.png")
    if os.path.exists(path):
        continue
    t0 = time.time()
    t = float(fr)
    bl.reset()
    sc = bpy.context.scene
    sc.cycles.adaptive_threshold = 0.03
    M = st.mats()
    st.table(M)
    (sv, sf, smat), (wv, wf), (av, af) = st.lattice_meshes(D, ridges, ts, t, offset=(st.OBJ[0], st.OBJ[1], st.TOP), intro=INTRO, inj=INJ)
    if len(sf):
        bl.mesh_obj("lattice", sv, sf, mats=[M.strut, M.strut_in], mat_index=smat)
    if len(wv):
        bl.mesh_obj("wet_walls", wv, wf, mats=[M.wet], smooth=False)
    if len(av):
        bl.mesh_obj("air_walls", av, af, mats=[M.air], smooth=False)
    for k, (ax, ay) in enumerate(st.ARMS):
        B = st.riser(Vector((ax, ay, st.TOP)), st.RISERS[k], M, name=f"riser{k}")
        Tv = Vector(tip(k, t))
        q = B.lerp(Vector((st.OBJ[0], st.OBJ[1], B.z)), 0.35)
        Q = Vector((q.x, q.y, Tv.z + 0.28))
        st.arm(B, Tv, (Tv - Q).normalized(), M, name=f"arm{k}")
    st.lights()
    bl.catcher()
    bl.camera((0.30, -3.95, st.TOP + 1.22), (0.04, 0.14, st.TOP + 0.64), lens=40)
    bl.render(path, W_PX, H_PX, SAMPLES)
    print(f"frame {fr}/{TOTAL}: {time.time() - t0:.1f}s", flush=True)
