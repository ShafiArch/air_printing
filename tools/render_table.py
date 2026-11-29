"""Renders the table printer at a moment of the print.
usage: render_table.py <out.png> <w> <h> <samples> <view: hero|detail|gif> [front 0..1]"""
import sys, math
import numpy as np
sys.path.insert(0, "/home/claude/work/tools")
import bpy
from mathutils import Vector
import bl, scene_table as st, lattice_obj as LO

out, W, H, SAMPLES, view = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
front = float(sys.argv[6]) if len(sys.argv) > 6 else 0.93
INTRO, INJ = 0.0, 50.0

D, ridges = LO.load("/home/claude/work/cache/lattice_obj.npz")
ts = st.seed_times(D["S"], INTRO, INJ)
t = INTRO + front * INJ

bl.reset()
M = st.mats()
st.table(M)
(sv, sf, sm_), (wv, wf), (av, af) = st.lattice_meshes(D, ridges, ts, t, offset=(st.OBJ[0], st.OBJ[1], st.TOP))
bl.mesh_obj("lattice", sv, sf, mats=[M.strut, M.strut_in], mat_index=sm_)
if len(wv):
    bl.mesh_obj("wet_walls", wv, wf, mats=[M.wet], smooth=False)
if len(av):
    bl.mesh_obj("air_walls", av, af, mats=[M.air], smooth=False)
targets = st.front_targets(D, ts, t, st.ARMS)
for k, ((ax, ay), T) in enumerate(zip(st.ARMS, targets)):
    B = st.riser(Vector((ax, ay, st.TOP)), st.RISERS[k], M, name=f"riser{k}")
    Tv = Vector(T)
    q = B.lerp(Vector((st.OBJ[0], st.OBJ[1], B.z)), 0.35)
    Q = Vector((q.x, q.y, Tv.z + 0.28))
    a = (Tv - Q).normalized()
    st.arm(B, Tv, a, M, name=f"arm{k}")
st.lights()
bl.catcher()
if view == "hero":
    bl.camera((0.30, -4.8, st.TOP + 1.32), (0.04, 0.14, st.TOP + 0.66), lens=40)
elif view == "detail":
    bl.camera((0.55, -1.75, st.TOP + 1.72), (0.0, 0.10, st.TOP + 0.95), lens=46)
else:
    bl.camera((0.30, -3.95, st.TOP + 1.22), (0.04, 0.14, st.TOP + 0.64), lens=40)
bl.render(out, W, H, SAMPLES)
