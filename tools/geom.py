"""Air Printing geometry: power diagram foams from injected air.

A medium fills a domain. Each injection is a seed with a bubble radius. A bubble
is a sphere clipped by the power bisectors to its neighbours, minus half a wall
thickness, so small bubbles stay round and large ones press into polyhedral cells
with thin walls between them (the way a foam forms). The material is what is left.
"""
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage
from skimage import measure


def smax(a, b, k):
    if k <= 0:
        return np.maximum(a, b)
    h = np.clip(0.5 - 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h + k * h * (1 - h)


def sd_hexprism(p, r, h):
    """Hexagonal prism, flat sides, circumradius r, from z=0 to z=h (p: N x 3)."""
    k = np.array([-0.8660254, 0.5, 0.57735])
    q = np.abs(p[:, :2])
    d = np.minimum(k[0] * q[:, 0] + k[1] * q[:, 1], 0.0)
    q = q - 2.0 * d[:, None] * k[:2]
    apo = r * 0.8660254
    cl = np.clip(q[:, 0], -k[2] * apo, k[2] * apo)
    dx = np.sqrt((q[:, 0] - cl) ** 2 + (q[:, 1] - apo) ** 2) * np.sign(q[:, 1] - apo)
    zc = h * 0.5
    dz = np.abs(p[:, 2] - zc) - zc
    return np.minimum(np.maximum(dx, dz), 0.0) + np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dz, 0) ** 2)


def sd_box(p, c, half):
    q = np.abs(p - c) - half
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(np.max(q, axis=1), 0)


def sd_wedge(p, a0, a1):
    """Region between two vertical half planes through the z axis, angles a0 < a1 (radians), span < pi."""
    n0 = np.array([-np.sin(a0), np.cos(a0)])     # points into the wedge from the a0 plane
    n1 = np.array([np.sin(a1), -np.cos(a1)])     # points into the wedge from the a1 plane
    d0 = -(p[:, :2] @ n0)
    d1 = -(p[:, :2] @ n1)
    return np.maximum(d0, d1)


def void_sdf(p, seeds, radii, wall, k=12, round_k=0.0, chunk=600000):
    """Signed distance to the air (negative inside a bubble)."""
    tree = cKDTree(seeds)
    k = min(k, len(seeds))
    out = np.empty(len(p), dtype=np.float32)
    owner = np.empty(len(p), dtype=np.int32)
    r2 = radii ** 2
    for s in range(0, len(p), chunk):
        q = p[s:s + chunk]
        _, idx = tree.query(q, k=k)
        if k == 1:
            idx = idx[:, None]
        S = seeds[idx]                                 # m x k x 3
        d2 = np.sum((q[:, None, :] - S) ** 2, axis=2)  # m x k
        pw = d2 - r2[idx]
        o = np.argmin(pw, axis=1)
        ar = np.arange(len(q))
        io = idx[ar, o]
        so = seeds[io]
        po = pw[ar, o]
        # distance to each power bisector, positive on the owner's side
        sep = np.linalg.norm(S - so[:, None, :], axis=2)
        sep[sep < 1e-9] = 1e9
        b = (pw - po[:, None]) / (2.0 * sep)
        b[ar, o] = 1e9
        bmin = np.min(b, axis=1)
        dsph = np.sqrt(d2[ar, o]) - radii[io]
        v = smax(dsph, 0.5 * wall - bmin, round_k)
        out[s:s + chunk] = v
        owner[s:s + chunk] = io
    return out, owner


def grid(bmin, bmax, step):
    xs = np.arange(bmin[0], bmax[0] + step, step)
    ys = np.arange(bmin[1], bmax[1] + step, step)
    zs = np.arange(bmin[2], bmax[2] + step, step)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    P = np.stack([X.ravel(), Y.ravel(), Z.ravel()], axis=1).astype(np.float32)
    return P, (len(xs), len(ys), len(zs)), np.array(bmin, dtype=np.float32)


def mesh_from_sdf(sdf, shape, origin, step, blur=0.6):
    vol = sdf.reshape(shape)
    if blur > 0:
        vol = ndimage.gaussian_filter(vol, blur)
    pad = np.pad(vol, 1, mode="constant", constant_values=1.0)
    verts, faces, normals, _ = measure.marching_cubes(pad, 0.0, spacing=(step, step, step), allow_degenerate=False)
    verts = verts - step + origin
    return verts.astype(np.float32), faces.astype(np.int32)


def cvt_seeds(domain_fn, bmin, bmax, n, density=None, samples=60000, iters=30, rng=None):
    """Roughly centroidal seeds inside a domain; density(p) > 0 makes cells smaller where it is high."""
    rng = np.random.default_rng(1 if rng is None else rng)
    bmin = np.asarray(bmin, float); bmax = np.asarray(bmax, float)
    pts = []
    need = samples
    while need > 0:
        c = rng.uniform(bmin, bmax, size=(need * 3, 3))
        c = c[domain_fn(c) < 0]
        if density is not None:
            w = density(c)
            c = c[rng.uniform(0, 1, len(c)) < w / w.max()]
        pts.append(c)
        need = samples - sum(len(x) for x in pts)
    pts = np.concatenate(pts)[:samples]
    seeds = pts[rng.choice(len(pts), n, replace=False)].copy()
    for _ in range(iters):
        _, lab = cKDTree(seeds).query(pts)
        cnt = np.bincount(lab, minlength=n)
        for d in range(3):
            s = np.bincount(lab, weights=pts[:, d], minlength=n)
            ok = cnt > 0
            seeds[ok, d] = s[ok] / cnt[ok]
    return seeds


def neighbour_spacing(seeds):
    d, _ = cKDTree(seeds).query(seeds, k=2)
    return d[:, 1]


def taubin(verts, faces, iters=4, lam=0.5, mu=-0.53):
    """Taubin smoothing on a triangle mesh (keeps volume)."""
    n = len(verts)
    e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    e = np.concatenate([e, e[:, ::-1]])
    import scipy.sparse as sp
    A = sp.coo_matrix((np.ones(len(e), np.float32), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr()
    A.data[:] = 1.0
    deg = np.asarray(A.sum(axis=1)).ravel()
    deg[deg == 0] = 1
    v = verts.astype(np.float64)
    for _ in range(iters):
        for f in (lam, mu):
            avg = (A @ v) / deg[:, None]
            v = v + f * (avg - v)
    return v.astype(np.float32)
