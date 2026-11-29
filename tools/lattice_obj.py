"""The printed part: a free form shell, waisted and twisted, with a scooped opening at the front,
made of an open cell lattice. Cells come from a Voronoi diagram of seeds inside the shell; seeds
are mirrored across the shell faces so the outer and inner faces carry their own net of struts.
Each seed is an injection: its time comes from its height, so the part can grow bottom up.
Writes an npz with the Voronoi vertices, strut edges, wall polygons and seed data.
usage: lattice_obj.py <out.npz>"""
import sys, math
import numpy as np
from scipy.spatial import Voronoi, cKDTree
from scipy.interpolate import CubicSpline
sys.path.insert(0, "/home/claude/work/tools")
import geom

HS = 1.25            # height of the part (m)
T = 0.075            # shell thickness
PHI_FRONT = math.radians(-132)
_zc = np.array([0.0, 0.25, 0.45, 0.70, 1.0])
_rc = np.array([0.47, 0.385, 0.29, 0.32, 0.42])
_R = CubicSpline(_zc, _rc, bc_type="natural")


def frame(z):
    zn = np.clip(z / HS, 0, 1)
    R = _R(zn)
    rx, ry = R * 1.08, R * 0.92
    th = 0.5 * zn
    bx = 0.05 * np.sin(np.pi * zn)
    by = 0.04 * zn - 0.02
    return rx, ry, th, bx, by


def d_outer(p):
    z = p[:, 2]
    rx, ry, th, bx, by = frame(z)
    x, y = p[:, 0] - bx, p[:, 1] - by
    c, s = np.cos(-th), np.sin(-th)
    qx, qy = c * x - s * y, s * x + c * y
    rn = np.sqrt((qx / rx) ** 2 + (qy / ry) ** 2)
    return (rn - 1.0) * np.sqrt(rx * ry)


def phi_world(p):
    rx, ry, th, bx, by = frame(p[:, 2])
    return np.arctan2(p[:, 1] - by, p[:, 0] - bx)


def z_cut(dphi):
    return 0.45 * HS + 0.30 * dphi ** 2


def scoop(p):
    """Negative inside the opening."""
    dphi = np.angle(np.exp(1j * (phi_world(p) - PHI_FRONT)))
    return z_cut(dphi) - p[:, 2]


def domain(p):
    d = d_outer(p)
    shell = np.abs(d + T / 2) - T / 2
    shell = np.maximum(shell, np.maximum(-p[:, 2], p[:, 2] - HS))
    return np.maximum(shell, -scoop(p))


def normal(p, eps=1e-3):
    g = np.zeros_like(p)
    for k in range(3):
        e = np.zeros(3); e[k] = eps
        g[:, k] = (d_outer(p + e) - d_outer(p - e)) / (2 * eps)
    g[:, 2] *= 0.0 + 1.0
    n = g / np.linalg.norm(g, axis=1, keepdims=True)
    return n


def mirror_scoop(p):
    """Reflect points across the rim of the opening, in the unrolled (arc, z) plane."""
    rx, ry, th, bx, by = frame(p[:, 2])
    rad = np.hypot(p[:, 0] - bx, p[:, 1] - by)
    dphi = np.angle(np.exp(1j * (phi_world(p) - PHI_FRONT)))
    ph = np.linspace(-1.6, 1.6, 2000)
    out = np.empty_like(p)
    for i in range(len(p)):
        sx = rad[i] * ph
        sz = z_cut(ph)
        k = np.argmin((sx - rad[i] * dphi[i]) ** 2 + (sz - p[i, 2]) ** 2)
        mx, mz = 2 * sx[k] - rad[i] * dphi[i], 2 * sz[k] - p[i, 2]
        nphi = PHI_FRONT + mx / max(rad[i], 1e-3)
        out[i] = [bx[i] + rad[i] * np.cos(nphi), by[i] + rad[i] * np.sin(nphi), mz]
    return out


def build(out, n=360, seed=4):
    bmin, bmax = (-0.72, -0.72, 0.0), (0.72, 0.72, HS)
    S = geom.cvt_seeds(domain, bmin, bmax, n, samples=140000, iters=28, rng=seed)
    sp = float(np.median(geom.neighbour_spacing(S)))
    d = d_outer(S)
    nrm = normal(S)
    ghosts = []
    near_out = d > -0.75 * sp
    ghosts.append(S[near_out] - 2 * d[near_out, None] * nrm[near_out])
    din = d + T
    near_in = din < 0.75 * sp
    ghosts.append(S[near_in] - 2 * din[near_in, None] * nrm[near_in])
    lo = S[:, 2] < 0.75 * sp
    ghosts.append(S[lo] * np.array([1, 1, -1]))
    hi = S[:, 2] > HS - 0.75 * sp
    g = S[hi].copy(); g[:, 2] = 2 * HS - g[:, 2]; ghosts.append(g)
    sc = scoop(S) < 0.9 * sp
    ghosts.append(mirror_scoop(S[sc]))
    G = np.concatenate(ghosts)
    # far points keep every real cell bounded
    far = np.random.default_rng(2).uniform([-1.4, -1.4, -0.5], [1.4, 1.4, HS + 0.5], size=(700, 3))
    far = far[np.abs(domain(far)) > 2.0 * sp]
    P = np.concatenate([S, G, far])
    nreal = len(S)
    vor = Voronoi(P)
    V = vor.vertices
    ridges, owners = [], []
    for (a, b), rv in zip(vor.ridge_points, vor.ridge_vertices):
        if -1 in rv or len(rv) < 3:
            continue
        if a >= nreal and b >= nreal:
            continue
        if a >= nreal:
            a, b = b, a
        poly = np.array(rv)
        pts = V[poly]
        if np.any(np.abs(pts).max(axis=1) > 3):
            continue
        # order the polygon around its centre, in the plane normal to a-b
        c = pts.mean(axis=0)
        ax = P[b] - P[a]; ax /= np.linalg.norm(ax)
        u = np.cross(ax, [0.3, 0.5, 0.8]); u /= np.linalg.norm(u)
        w = np.cross(ax, u)
        ang = np.arctan2((pts - c) @ w, (pts - c) @ u)
        poly = poly[np.argsort(ang)]
        ridges.append(poly)
        owners.append((a, b if b < nreal else -1))
    # keep walls whose corners sit in or on the shell
    dv = domain(V) if len(V) else np.zeros(0)
    keep = []
    for k, poly in enumerate(ridges):
        if np.all(dv[poly] < 0.35 * sp):
            keep.append(k)
    ridges = [ridges[k] for k in keep]
    owners = np.array([owners[k] for k in keep])
    edges = {}
    for k, poly in enumerate(ridges):
        a, b = owners[k]
        for i in range(len(poly)):
            e = tuple(sorted((int(poly[i]), int(poly[(i + 1) % len(poly)]))))
            edges.setdefault(e, set()).update([a] + ([b] if b >= 0 else []))
    E = np.array(list(edges.keys()), np.int32)
    L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
    ok = L < 1.8 * sp
    E = E[ok]
    cells = [sorted(edges[tuple(e)]) for e in E]
    maxc = max(len(c) for c in cells)
    C = np.full((len(E), maxc), -1, np.int32)
    for i, c in enumerate(cells):
        C[i, :len(c)] = c
    flat = np.concatenate([np.r_[len(p), p] for p in ridges]).astype(np.int32)
    np.savez_compressed(out, V=V, E=E, EC=C, R=flat, RO=owners.astype(np.int32), S=S, sp=sp, HS=HS)
    print(f"{out}: seeds {len(S)}, ghosts {len(G)}, walls {len(ridges)}, struts {len(E)}, spacing {sp:.3f}")


def load(path):
    d = np.load(path)
    flat, ridges, i = d["R"], [], 0
    while i < len(flat):
        n = flat[i]; ridges.append(flat[i + 1:i + 1 + n]); i += 1 + n
    return d, ridges


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/cache/lattice_obj.npz")
