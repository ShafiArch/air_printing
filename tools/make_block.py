"""Meshes for the six arm printer block: a hexagonal block of medium with a wedge cut toward the
camera, cells fully formed below, bubbles still growing at the front, solid medium on top.
Writes an npz with verts, faces, a material index per face (0 skin, 1 section, 2 air) and the
seed data so the arms can aim at the growing bubbles."""
import sys, time, json
import numpy as np
sys.path.insert(0, "/home/claude/work/tools")
import geom

def build(out, R=0.62, H=0.70, n=330, wall=0.011, step=0.0048, front=(0.60, 0.80), seed=7,
          wedge=(240, 300), stage=None, blur=0.7):
    t0 = time.time()
    hexf = lambda p: geom.sd_hexprism(p, R, H)
    rng = np.random.default_rng(seed)
    seeds = geom.cvt_seeds(hexf, (-R, -R, 0), (R, R, H), n, samples=80000, iters=35, rng=seed)
    sp = np.median(geom.neighbour_spacing(seeds))
    z = seeds[:, 2] / H
    lo, hi = front
    if stage is None:
        radii = np.where(z < lo, 1.15 * sp, np.where(z < hi, np.interp(z, [lo, hi], [0.62 * sp, 0.16 * sp]), 0.0))
    else:
        radii = stage(seeds, sp)
    keep = radii > 1e-6
    S, Rr = seeds[keep], radii[keep]
    pad = 0.02
    P, shape, origin = geom.grid((-R - pad, -R - pad, -pad), (R + pad, R + pad, H + pad), step)
    d_hex = geom.sd_hexprism(P, R, H)
    a0, a1 = np.radians(wedge[0]), np.radians(wedge[1])
    d_wedge = geom.sd_wedge(P, a0, a1) if wedge else np.full(len(P), 1e3, np.float32)
    v, owner = geom.void_sdf(P, S, Rr, wall, k=12, round_k=0.006)
    v = np.maximum(v, d_hex + wall * 0.9)          # keep a skin on the outer faces
    dom = np.maximum(d_hex, -d_wedge)
    mat = np.maximum(dom, -v).astype(np.float32)
    verts, faces = geom.mesh_from_sdf(mat, shape, origin, step, blur=blur)
    verts = geom.taubin(verts, faces, iters=3)
    c = verts[faces].mean(axis=1)
    dh = np.abs(geom.sd_hexprism(c, R, H))
    dw = np.abs(geom.sd_wedge(c, a0, a1)) if wedge else np.full(len(c), 1e3)
    vv, _ = geom.void_sdf(c, S, Rr, wall, k=12, round_k=0.006)
    vv = np.abs(np.maximum(vv, geom.sd_hexprism(c, R, H) + wall * 0.9))
    mi = np.full(len(faces), 2, np.int8)
    mi[(dh < vv) & (dh < dw)] = 0
    mi[(dw < vv) & (dw <= dh)] = 1
    np.savez_compressed(out, verts=verts, faces=faces, mat=mi, seeds=seeds, radii=radii, spacing=sp, R=R, H=H)
    print(f"{out}: {len(verts)} verts, {len(faces)} faces, seeds {keep.sum()}/{n}, spacing {sp:.3f}, {time.time()-t0:.1f}s")

def mesh_for(S, Rr, R, H, wall, step, wedge=(240, 300), blur=0.7, round_k=0.006, skin=True):
    """Mesh of the medium for bubbles S (n x 3) with radii Rr; material index 0 skin, 1 section, 2 air."""
    pad = 0.02
    P, shape, origin = geom.grid((-R - pad, -R - pad, -pad), (R + pad, R + pad, H + pad), step)
    d_hex = geom.sd_hexprism(P, R, H)
    a0, a1 = (np.radians(wedge[0]), np.radians(wedge[1])) if wedge else (0, 0)
    d_wedge = geom.sd_wedge(P, a0, a1) if wedge else np.full(len(P), 1e3, np.float32)
    dom = np.maximum(d_hex, -d_wedge)
    if len(S):
        v, _ = geom.void_sdf(P, S, Rr, wall, k=min(12, len(S)), round_k=round_k)
        if skin:
            v = np.maximum(v, d_hex + wall * 0.9)
        mat = np.maximum(dom, -v).astype(np.float32)
    else:
        mat = dom.astype(np.float32)
    verts, faces = geom.mesh_from_sdf(mat, shape, origin, step, blur=blur)
    verts = geom.taubin(verts, faces, iters=3)
    c = verts[faces].mean(axis=1)
    dh = np.abs(geom.sd_hexprism(c, R, H))
    dw = np.abs(geom.sd_wedge(c, a0, a1)) if wedge else np.full(len(c), 1e3)
    if len(S):
        vv, _ = geom.void_sdf(c, S, Rr, wall, k=min(12, len(S)), round_k=round_k)
        vv = np.abs(np.maximum(vv, geom.sd_hexprism(c, R, H) + wall * 0.9)) if skin else np.abs(vv)
    else:
        vv = np.full(len(c), 1e3)
    mi = np.full(len(faces), 2, np.int8)
    mi[(dh < vv) & (dh < dw)] = 0
    mi[(dw < vv) & (dw <= dh)] = 1
    return verts, faces, mi


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/cache/hero_block.npz")
