"""The Void Pavilion: a catenary vault of air printed earth blocks. Cells are small and closed at the
springing and open toward the crown; joints show the blocks.
usage: render_pavilion.py <out.png> <w> <h> <samples> [step]"""
import sys, math, os
import numpy as np
sys.path.insert(0, "/home/claude/work/tools")
import geom, foamlib
from scipy.spatial import cKDTree
from scipy.optimize import brentq

out, W, H, SAMPLES = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
STEP = float(sys.argv[5]) if len(sys.argv) > 5 else 0.016
CACHE = f"/home/claude/work/cache/pavilion_{STEP:.3f}.npz"

S, HC, T, L = 6.0, 3.6, 0.42, 4.2
a = brentq(lambda a: a * (math.cosh(S / (2 * a)) - 1) - HC, 0.5, 10)
xs = np.linspace(-S / 2 - 0.3, S / 2 + 0.3, 6000)
zs = HC - a * (np.cosh(xs / a) - 1)
curve = np.stack([xs, zs], 1)
tree = cKDTree(curve)
seglen = np.hypot(np.diff(xs), np.diff(zs))
arc = np.concatenate([[0], np.cumsum(seglen)])


def shell(P):
    d, _ = tree.query(P[:, [0, 2]], workers=-1)
    d = d - T / 2
    d = np.maximum(d, -P[:, 2])
    d = np.maximum(d, np.abs(P[:, 1] - L / 2) - L / 2)
    return d.astype(np.float32)


def joints(P):
    """Thin cuts between the blocks: across the arch every 1.1 m of arc, and along the vault every 1.05 m."""
    out = np.full(len(P), 1e3, np.float32)
    total = arc[-1]
    for s0 in np.arange(0.9, total - 0.5, 1.1):
        i = int(np.searchsorted(arc, s0))
        c = curve[i]
        t = curve[min(i + 1, len(curve) - 1)] - curve[max(i - 1, 0)]
        t = t / np.linalg.norm(t)
        dp = np.abs((P[:, 0] - c[0]) * t[0] + (P[:, 2] - c[1]) * t[1]) - 0.011
        near = np.hypot(P[:, 0] - c[0], P[:, 2] - c[1]) - (T * 0.9)
        out = np.minimum(out, np.maximum(dp, near))
    for y0 in np.arange(1.05, L - 0.1, 1.05):
        out = np.minimum(out, np.abs(P[:, 1] - y0) - 0.011)
    return out


if os.path.exists(CACHE):
    d = np.load(CACHE)
    verts, faces, mi = d["verts"], d["faces"], d["mi"]
else:
    bmin, bmax = (-S / 2 - 0.35, -0.04, -0.03), (S / 2 + 0.35, L + 0.04, HC + T / 2 + 0.05)
    dens = lambda p: 1.0 / (0.30 + 1.15 * np.clip(p[:, 2] / HC, 0, 1)) ** 3
    seeds = geom.cvt_seeds(shell, bmin, bmax, 1250, density=dens, samples=160000, iters=25, rng=21)
    radii = np.full(len(seeds), 5.0)
    dd, _ = cKDTree(seeds).query(seeds, k=5)
    local = dd[:, 1:].mean(axis=1)
    f = np.clip((seeds[:, 2] - 1.1) / (HC - 1.1), 0, 1) ** 0.8
    rim = np.where(f > 0, 0.13 - 0.10 * f, np.inf)
    verts, faces = foamlib.foam_mesh(shell, bmin, bmax, seeds, radii, 0.034, STEP, skin=shell, cut=joints, band=0.06,
                                     blur=0.6, round_k=0.02, smooth=2, open_rim=rim)
    mi = np.zeros(len(faces), np.int32)
    np.savez_compressed(CACHE, verts=verts, faces=faces, mi=mi)

import bpy
from mathutils import Vector
import bl

bl.reset()
sc = bpy.context.scene
sc.render.film_transparent = False
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
sc.view_settings.exposure = 0.0
sc.cycles.diffuse_bounces = 4
earth = bl.mat("earth", bl.srgb("#b49a7e"), rough=0.9, spec=0.3)
nt = earth.node_tree
p = nt.nodes.get("Principled BSDF")
tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = 18.0; tex.inputs["Detail"].default_value = 10.0
bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.25; bmp.inputs["Distance"].default_value = 0.004
nt.links.new(tex.outputs["Fac"], bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
bl.mesh_obj("vault", verts, faces, mats=[earth])
ground = bl.mat("ground", bl.srgb("#d6d0c6"), rough=0.95, spec=0.2)
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
bpy.context.active_object.data.materials.append(ground)
white = bl.mat("figure", bl.srgb("#f2f1ec"), rough=0.6)


def figure(x, y, rot=0.0, h=1.75):
    u = h / 1.75
    c, s = math.cos(rot), math.sin(rot)
    def P(dx, dy, z):
        return Vector((x + dx * c - dy * s, y + dx * s + dy * c, z * u))
    for side in (-1, 1):
        bl.cyl(P(0.0, side * 0.09, 0.0), P(0.02, side * 0.085, 0.86), 0.055 * u, white, verts=16)
        bl.cyl(P(0.0, side * 0.21, 1.42), P(0.03, side * 0.24, 0.88), 0.04 * u, white, verts=16)
    bl.cyl(P(0, 0, 0.86), P(0, 0, 1.45), 0.15 * u, white, verts=24, r2=0.17 * u)
    bl.sphere(P(0, 0, 1.62), 0.105 * u, white)


figure(-0.7, 2.3, 0.4)
figure(3.6, 0.6, 2.4, 1.70)
bl.world((0.56, 0.64, 0.76), 0.9)
bl.sun((-0.55, -0.30, -0.78), energy=4.2, angle=1.2)
bl.camera((5.3, -5.9, 1.45), (-0.5, 1.9, 1.8), lens=25)
bl.render(out, W, H, SAMPLES)
