"""Foam meshes for any domain: material = domain minus air cells (power diagram bubbles),
optionally with a skin on some faces and cuts (section notches, block joints)."""
import sys, time
import numpy as np
sys.path.insert(0, "/home/claude/work/tools")
import geom


def foam_mesh(domain, bmin, bmax, seeds, radii, wall, step, skin=None, cut=None, band=None, blur=0.6,
              round_k=0.006, smooth=3, chunk=600000, skin_cells=None, open_r=None, open_rim=None):
    """domain(P) and cut(P) return SDFs (cut is removed from the material); skin(P) is an SDF whose
    surface keeps a skin of one wall; band limits the air computation to |domain| < band."""
    t0 = time.time()
    P, shape, origin = geom.grid(bmin, bmax, step)
    d = domain(P).astype(np.float32)
    mat = d.copy()
    idx = np.arange(len(P)) if band is None else np.where(d < band)[0]
    if len(seeds) and len(idx):
        v, own = geom.void_sdf(P[idx], seeds, radii, wall, k=min(12, len(seeds)), round_k=round_k, chunk=chunk)
        v_raw = v.copy()
        if skin is not None:
            sk = skin(P[idx]) + wall * 0.9
            if skin_cells is not None:
                sk = np.where(skin_cells[own], sk, -1e3)
            v = np.maximum(v, sk)
        if open_rim is not None:
            rr = open_rim[own]
            v = np.where(np.isfinite(rr), np.minimum(v, v_raw + np.where(np.isfinite(rr), rr, 0)), v)
        if open_r is not None:
            dist = np.linalg.norm(P[idx] - seeds[own], axis=1)
            ro = open_r[own]
            v = np.where(ro > 0, np.minimum(v, dist - ro), v)
        mat[idx] = np.maximum(d[idx], -v)
    if cut is not None:
        mat = np.maximum(mat, -cut(P).astype(np.float32))
    verts, faces = geom.mesh_from_sdf(mat, shape, origin, step, blur=blur)
    if smooth:
        verts = geom.taubin(verts, faces, iters=smooth)
    print(f"foam mesh: {len(faces)} faces, {time.time() - t0:.1f}s", flush=True)
    return verts, faces


def classify(verts, faces, fns, default=0, tol=None):
    """Material index per face: index of the first SDF in fns whose surface is nearest to the face."""
    c = verts[faces].mean(axis=1)
    ds = np.stack([np.abs(fn(c)) for fn in fns], axis=1)
    return np.argmin(ds, axis=1).astype(np.int32)
