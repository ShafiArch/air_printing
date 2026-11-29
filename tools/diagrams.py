"""The Air Printing diagrams as SVG, in web and print modes.
python3 diagrams.py <outdir>  writes print SVGs (and web SVGs in <outdir>/web)."""
import math, os, sys
import numpy as np
from scipy.spatial import Voronoi
from shapely.geometry import Polygon, Point, LineString, box
from shapely import affinity
sys.path.insert(0, os.path.dirname(__file__))
from svg import SVG, wrap, poly_d, f
import content as C

RNG = np.random.default_rng(11)


# geometry helpers ---------------------------------------------------------------
def voronoi_cells(pts, clip):
    pts = np.asarray(pts, float)
    minx, miny, maxx, maxy = clip.bounds
    s = max(maxx - minx, maxy - miny) * 10
    cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
    far = np.array([[cx - s, cy - s], [cx + s, cy - s], [cx + s, cy + s], [cx - s, cy + s]])
    vor = Voronoi(np.vstack([pts, far]))
    cells = []
    for i in range(len(pts)):
        reg = vor.regions[vor.point_region[i]]
        if -1 in reg or not reg:
            cells.append(None)
            continue
        poly = Polygon(vor.vertices[reg])
        if not poly.is_valid:
            poly = poly.buffer(0)
        cells.append(poly.intersection(clip))
    return cells


def relax(pts, clip, iters=6, fixed=0):
    pts = np.asarray(pts, float).copy()
    for _ in range(iters):
        cells = voronoi_cells(pts, clip)
        for i, c in enumerate(cells):
            if i < fixed or c is None or c.is_empty:
                continue
            pts[i] = [c.centroid.x, c.centroid.y]
    return pts


def sample_in(clip, n, density=None, rng=RNG):
    minx, miny, maxx, maxy = clip.bounds
    out = []
    while len(out) < n:
        x, y = rng.uniform(minx, maxx), rng.uniform(miny, maxy)
        if not clip.contains(Point(x, y)):
            continue
        if density is not None and rng.uniform() > density(x, y):
            continue
        out.append((x, y))
    return np.array(out)


def foam(s, clip, n, wall=3.0, cls_cell="fal", cls_line="k", sw=1.0, density=None, iters=6, rng=RNG, seeds=None):
    pts = seeds if seeds is not None else relax(sample_in(clip, n, density, rng), clip, iters)
    cells = voronoi_cells(pts, clip)
    for c in cells:
        if c is None or c.is_empty:
            continue
        g = c.buffer(-wall / 2, join_style=1)
        if g.is_empty:
            continue
        geoms = getattr(g, "geoms", [g])
        for gg in geoms:
            gg = gg.simplify(0.3)
            s.path(poly_d(gg.exterior.coords), f"{cls_line} {cls_cell}".strip(), sw)
    return pts, cells


def arc(s, cx, cy, r, a0, a1, cls="a", sw=1.4):
    a0r, a1r = math.radians(a0), math.radians(a1)
    x0, y0 = cx + r * math.cos(a0r), cy - r * math.sin(a0r)
    x1, y1 = cx + r * math.cos(a1r), cy - r * math.sin(a1r)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    s.path(f"M{f(x0)},{f(y0)} A{f(r)},{f(r)} 0 {large} 0 {f(x1)},{f(y1)}", cls, sw)


def arrow(s, x1, y1, x2, y2, cls="k", sw=1.2, head=7, fillcls=None):
    s.line(x1, y1, x2, y2, cls, sw)
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - head * math.cos(a - 0.42), y2 - head * math.sin(a - 0.42))
    p2 = (x2 - head * math.cos(a + 0.42), y2 - head * math.sin(a + 0.42))
    fc = fillcls or ("fa" if cls == "a" else "fk")
    s.poly([(x2, y2), p1, p2], f"{cls} {fc}", sw * 0.8)


def iso(x, y, z, ox, oy, k=1.0):
    """Isometric projection, z up."""
    return (ox + (x - y) * 0.866 * k, oy + (x + y) * 0.5 * k - z * k)


# 01 premise: from the atom to the lattice ---------------------------------------------
def _premise_icon(s, i, cx, cy):
    if i == 0:      # atom
        s.circle(cx, cy, 80, "k2", 0.9, dash="2 5")
        for rot in (0, 60, 120):
            s.ellipse(cx, cy, 70, 23, rot, "k", 1.0)
        for rot, t in ((0, 40), (60, 200), (120, 300)):
            a = math.radians(t)
            ex, ey = 70 * math.cos(a), 23 * math.sin(a)
            r = math.radians(rot)
            s.circle(cx + ex * math.cos(r) - ey * math.sin(r), cy + ex * math.sin(r) + ey * math.cos(r), 3.2, "k fk", 0.5)
        s.circle(cx, cy, 3.4, "a fa", 0.5)
    elif i == 1:    # methane
        v = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float) / math.sqrt(3)
        ax = np.array([1, 1, 1]) / math.sqrt(3)
        # rotate the first vertex to point up (y), then turn about y
        def rot_to_up(p):
            z = np.array([0, 1, 0.0]); a = ax; c = np.cross(a, z); sn = np.linalg.norm(c); cs = a @ z
            K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]]) / (sn if sn else 1)
            R = np.eye(3) + K * sn + K @ K * (1 - cs)
            return p @ R.T
        v = rot_to_up(v)
        t = math.radians(20)
        Ry = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])
        v = v @ Ry.T
        L = 78
        pts = [(cx + p[0] * L, cy - p[1] * L, p[2]) for p in v]
        order = np.argsort([p[2] for p in pts])
        for j in order:
            x, y, z = pts[j]
            s.line(cx, cy, x, y, "k2" if z < -0.3 else "k", 1.4, dash="4 4" if z < -0.3 else None)
        # angle between the two front bonds
        j1, j2 = order[-1], order[-2]
        a1 = math.degrees(math.atan2(-(pts[j1][1] - cy), pts[j1][0] - cx))
        a2 = math.degrees(math.atan2(-(pts[j2][1] - cy), pts[j2][0] - cx))
        lo, hi = sorted([a1, a2])
        if hi - lo > 180:
            lo, hi = hi, lo + 360
        arc(s, cx, cy, 34, lo, hi, "a", 1.6)
        mid = math.radians((lo + hi) / 2)
        s.text(cx + 66 * math.cos(mid), cy - 66 * math.sin(mid) + 4, "109.47°", 12.5, "ta", "middle")
        for j in order:
            x, y, z = pts[j]
            s.circle(x, y, 10, "k fp", 1.2)
            s.text(x, y + 4.5, "H", 12, "t", "middle")
        s.circle(cx, cy, 15, "k fp", 1.4)
        s.text(cx, cy + 5, "C", 14, "t", "middle", bold=True)
    elif i == 2:    # crystal lattice
        k = 50
        yaw, tilt = math.radians(28), math.radians(24)
        P, Z = {}, {}
        for a in range(3):
            for b in range(3):
                for c in range(3):
                    x, y, z = a - 1, b - 1, c - 1
                    x1, y1 = x * math.cos(yaw) - y * math.sin(yaw), x * math.sin(yaw) + y * math.cos(yaw)
                    y2, z2 = y1 * math.cos(tilt) - z * math.sin(tilt), y1 * math.sin(tilt) + z * math.cos(tilt)
                    P[(a, b, c)] = (cx + x1 * k, cy - 6 - z2 * k)
                    Z[(a, b, c)] = y2
        for (a, b, c), (x, y) in P.items():
            for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                q = (a + d[0], b + d[1], c + d[2])
                if q in P:
                    s.line(x, y, *P[q], "k2", 0.9)
        for key in sorted(P, key=lambda t: -Z[t]):
            x, y = P[key]
            s.circle(x, y, 5.5, "k fp", 1.1)
    elif i == 3:    # foam
        clip = Point(cx, cy).buffer(80, 64)
        pts = relax(sample_in(clip, 15, rng=np.random.default_rng(4)), clip, 10)
        cells = voronoi_cells(pts, clip)
        for c in cells:
            if c is not None and not c.is_empty:
                s.path(poly_d(c.exterior.coords), "k", 1.3)
        # mark an interior junction at 120 degrees
        from collections import Counter
        vv = Counter()
        for c in cells:
            for x, y in list(c.exterior.coords)[:-1]:
                vv[(round(x, 1), round(y, 1))] += 1
        inner = [p for p, n in vv.items() if n >= 3 and math.hypot(p[0] - cx, p[1] - cy) < 40]
        if inner:
            px, py = min(inner, key=lambda p: math.hypot(p[0] - cx, p[1] - cy))
            s.circle(px, py, 4, "a fa", 0.5)
            s.circle(px, py, 13, "a", 1.4)
            s.text(cx + 96, cy - 64, "120°", 12.5, "ta", "middle")
            s.line(px + 10, py - 9, cx + 86, cy - 60, "a", 0.8)
    elif i == 4:    # trabecular bone
        outer = Polygon([(cx + 72 * math.cos(t), cy + 84 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 80)])
        inner = outer.buffer(-9)
        s.path(poly_d(outer.exterior.coords), "k fm2", 1.2)
        s.path(poly_d(inner.exterior.coords), "k fp", 1.0)
        pts = relax(sample_in(inner, 26, rng=np.random.default_rng(9)), inner, 3)
        cells = voronoi_cells(pts, inner)
        rr = np.random.default_rng(3)
        for c in cells:
            if c is None or c.is_empty:
                continue
            cc = list(c.exterior.coords)
            for (x1, y1), (x2, y2) in zip(cc[:-1], cc[1:]):
                if inner.exterior.distance(Point((x1 + x2) / 2, (y1 + y2) / 2)) < 1:
                    continue
                s.line(x1, y1, x2, y2, "k", float(rr.uniform(1.6, 3.6)))
    else:           # air printed lattice block
        k = 47
        ox, oy = cx, cy - 10
        top = [iso(-1, -1, 1, ox, oy, k), iso(1, -1, 1, ox, oy, k), iso(1, 1, 1, ox, oy, k), iso(-1, 1, 1, ox, oy, k)]
        left = [iso(-1, 1, 1, ox, oy, k), iso(1, 1, 1, ox, oy, k), iso(1, 1, -1, ox, oy, k), iso(-1, 1, -1, ox, oy, k)]
        right = [iso(1, -1, 1, ox, oy, k), iso(1, 1, 1, ox, oy, k), iso(1, 1, -1, ox, oy, k), iso(1, -1, -1, ox, oy, k)]
        for face, seed in ((top, 1), (left, 2), (right, 3)):
            fp = Polygon(face)
            s.path(poly_d(fp.exterior.coords), "k fm", 1.4)
            foam(s, fp, 9, wall=4.0, sw=0.9, rng=np.random.default_rng(seed))
            s.path(poly_d(fp.exterior.coords), "k", 1.4)


def premise_scale(mode="print"):
    W, H = 1680, 390
    s = SVG(W, H, mode, "From the atom to the air printed lattice: matter is mostly void")
    cw = W / 6
    cy = 150
    scales = ["0.1 nm", "0.4 nm", "0.36 nm", "1 mm", "1 mm", "10 cm"]
    s.line(cw * 0.5, 268, cw * 5.5, 268, "k2", 0.8)
    for i, ((name, cap), sc) in enumerate(zip(C.PREMISE["scale"], scales)):
        cx = cw * (i + 0.5)
        s.line(cx, 262, cx, 274, "k2", 0.8)
        s.text(cx, 258, sc, 12, "tm", "middle")
        s.text(cx, 306, name, 16, "t", "middle", bold=True)
        s.lines(cx, 330, wrap(cap, 30), 12.5, 17, "tm", "middle")
        _premise_icon(s, i, cx, cy)
    return s.out()


def premise_icons(mode="web"):
    out = []
    for i, (name, cap) in enumerate(C.PREMISE["scale"]):
        s = SVG(280, 250, mode, name, fs=1.3 if mode == "print" else 1.0)
        _premise_icon(s, i, 140, 125)
        out.append(s.out())
    return out


# 02 inversion -------------------------------------------------------------------------
def inversion(mode="print"):
    W, H = 1500, 590
    s = SVG(W, H, mode, "Extrusion printing draws material along a path; air printing injects void into a medium", fs=1.25 if mode == "print" else 1.5)
    # left: extrusion
    x0, y0, bw, bh = 120, 150, 440, 250
    s.text(x0, 60, "Extrusion printing", 18, "t", bold=True)
    s.text(x0, 84, "material is drawn along a path", 13, "tm")
    s.rect(x0, y0, bw, bh, "k", 2.2)
    s.rect(x0 + 9, y0 + 9, bw - 18, bh - 18, "k", 1.2)
    # sparse infill drawn bead by bead (diagonal grid)
    clip = box(x0 + 9, y0 + 9, x0 + bw - 9, y0 + bh - 9)
    for t in range(-6, 14):
        for sign in (1, -1):
            xa = x0 + t * 42
            L = LineString([(xa, y0), (xa + sign * bh, y0 + bh)]) if sign > 0 else LineString([(xa, y0 + bh), (xa + bh, y0)])
            seg = L.intersection(clip)
            if not seg.is_empty and seg.geom_type == "LineString":
                (a1, b1), (a2, b2) = seg.coords[0], seg.coords[-1]
                s.line(a1, b1, a2, b2, "k", 1.0)
    # current bead and nozzle
    nx, ny = x0 + 300, y0 + 9
    s.line(x0 + 150, y0 + 9, nx, ny, "k", 4.0)
    s.poly([(nx - 16, ny - 46), (nx + 16, ny - 46), (nx + 5, ny - 6), (nx - 5, ny - 6)], "k fp", 1.6)
    s.rect(nx - 22, ny - 78, 44, 32, "k fp", 1.6)
    s.line(nx, ny - 78, nx, ny - 110, "k", 1.6)
    s.text(x0, y0 + bh + 34, "the printer draws every strut, one bead at a time", 13, "tm")

    # right: air printing
    x1 = 900
    s.text(x1, 60, "Air printing", 18, "t", bold=True)
    s.text(x1, 84, "void is injected into a medium", 13, "tm")
    s.poly([(x1, y0 - 10), (x1, y0 + bh), (x1 + bw, y0 + bh), (x1 + bw, y0 - 10)], "k", 2.2, close=False)
    med = box(x1 + 2, y0 + 8, x1 + bw - 2, y0 + bh - 2)
    s.path(poly_d(med.exterior.coords), "fm", 0)
    formed = box(x1 + 2, y0 + 92, x1 + bw - 2, y0 + bh - 2)
    rng = np.random.default_rng(21)
    pts = relax(sample_in(formed, 26, rng=rng), formed, 12)
    foam(s, formed, 0, wall=6, sw=1.0, seeds=pts)
    for (bx, by, r) in ((x1 + 120, y0 + 62, 20), (x1 + 248, y0 + 54, 13), (x1 + 352, y0 + 66, 24)):
        s.circle(bx, by, r, "k fal", 1.0)
    for (bx, by, ang) in ((x1 + 120, y0 + 62, 62), (x1 + 352, y0 + 66, 118)):
        a = math.radians(ang)
        s.line(bx, by, bx + 96 * math.cos(a), by - 96 * math.sin(a), "k", 2.0)
        s.circle(bx, by, 2.6, "a fa", 0.5)
    s.text(x1, y0 + bh + 34, "the air opens the cells; the walls are what is left", 13, "tm")

    # middle arrow
    arrow(s, 600, y0 + bh / 2, 852, y0 + bh / 2, "a", 1.8, 10)
    s.text(726, y0 + bh / 2 - 14, "figure and ground, reversed", 13, "ta", "middle")

    # bars
    by = 530
    s.text(x0, by - 14, "Material in a solid part", 13, "tm")
    s.rect(x0, by, bw, 26, "k fk", 1)
    s.text(x0 + bw + 14, by + 18, "100%", 14, "t", bold=True)
    s.text(x1, by - 14, "Material in the same part, air printed at 80 percent void", 13, "tm")
    s.rect(x1, by, bw * 0.2, 26, "k fk", 1)
    s.rect(x1 + bw * 0.2, by, bw * 0.8, 26, "a fal", 1)
    s.text(x1 + bw * 0.2 + 12, by + 18, "air", 13, "ta")
    s.text(x1 + bw + 14, by + 18, "20%", 14, "t", bold=True)
    return s.out()


# 03 machine plan: the print table from above ------------------------------------------------------
def machine_plan(mode="print", legend=True):
    import layout as LY
    import lattice_obj as LO
    W, H = (1000, 890) if legend else (1000, 800)
    s = SVG(W, H, mode, "Plan of the print table: six arms placed around the part, two at the front corners so the front stays open",
            fs=1.0 if legend else 1.45)
    k = 330.0
    cx, cy = W / 2, 380
    X = lambda x: cx + x * k
    Y = lambda y: cy - y * k
    tw, td = LY.TW, LY.TD
    s.rect(X(-tw / 2), Y(td / 2), tw * k, td * k, "k fp", 3.0, rx=4)
    s.rect(X(-tw / 2) + 9, Y(td / 2) + 9, tw * k - 18, td * k - 18, "k2", 0.8, rx=2)
    # controller
    c = LY.CONTROLLER
    s.rect(X(c[0] - 0.17), Y(c[1] + 0.11), 0.34 * k, 0.22 * k, "k fm", 1.2, rx=3)
    # the part: its base, waist and rim outlines, and the opening
    ox, oy = LY.OBJ
    for zf, cls, sw, dash in ((0.0, "k fm", 1.8, None), (0.45, "k2", 1.0, "3 5"), (1.0, "k2", 1.0, "8 5")):
        z = zf * LO.HS
        rx, ry, th, bx, by = LO.frame(np.array([z]))
        tt = np.linspace(0, 2 * np.pi, 120)
        px = rx[0] * np.cos(tt); py = ry[0] * np.sin(tt)
        c0, s0 = np.cos(th[0]), np.sin(th[0])
        wx = ox + bx[0] + c0 * px - s0 * py
        wy = oy + by[0] + s0 * px + c0 * py
        s.poly([(X(a), Y(b)) for a, b in zip(wx, wy)], cls, sw, dash=dash)
    # opening at the front left, drawn on the rim
    z = LO.HS
    rx, ry, th, bx, by = LO.frame(np.array([z]))
    half = np.sqrt((LO.HS - LO.z_cut(0)) / 0.30)
    tt = np.linspace(LO.PHI_FRONT - half, LO.PHI_FRONT + half, 60)
    rr = np.sqrt(rx[0] * ry[0])
    s.poly([(X(ox + bx[0] + (rr + 0.05) * np.cos(t)), Y(oy + by[0] + (rr + 0.05) * np.sin(t))) for t in tt], "a", 2.0, close=False)
    mid = LO.PHI_FRONT + half * 0.55
    s.text(X(ox + bx[0] + (rr + 0.16) * np.cos(mid)), Y(oy + by[0] + (rr + 0.16) * np.sin(mid)) + 6, "opening", 13, "ta", "middle")
    s.text(X(ox), Y(oy) + 5, "part", 14, "tm", "middle")
    # pairs that fire together
    for a, b in LY.PAIRS:
        (x1, y1), (x2, y2) = LY.ARMS[a], LY.ARMS[b]
        s.line(X(x1), Y(y1), X(x2), Y(y2), "a", 1.0, dash="7 6")
    # arms: riser, base, reach toward the part
    for i, (ax, ay) in enumerate(LY.ARMS):
        v = np.array([ox - ax, oy - ay]); d = np.linalg.norm(v); v = v / d
        tx, ty = ax + v[0] * (d - 0.36), ay + v[1] * (d - 0.36)
        n = np.array([-v[1], v[0]])
        s.poly([(X(ax + n[0] * 0.05), Y(ay + n[1] * 0.05)), (X(tx + n[0] * 0.03), Y(ty + n[1] * 0.03)),
                (X(tx - n[0] * 0.03), Y(ty - n[1] * 0.03)), (X(ax - n[0] * 0.05), Y(ay - n[1] * 0.05))], "k fp", 1.3)
        arrow(s, X(tx), Y(ty), X(tx + v[0] * 0.12), Y(ty + v[1] * 0.12), "a", 1.6, 8)
        s.rect(X(ax - 0.18), Y(ay + 0.18), 0.36 * k, 0.36 * k, "k fp", 1.4, rx=4)
        s.circle(X(ax), Y(ay), 0.135 * k, "k fp", 1.6)
        s.circle(X(ax), Y(ay), 0.07 * k, "k", 1.0)
        # label outside the table, on the line from the part through the arm
        dv = np.array([ax - ox, ay - oy]); dv = dv / np.linalg.norm(dv)
        tx_ = ((tw / 2) * np.sign(dv[0]) - ox) / dv[0] if abs(dv[0]) > 1e-6 else 1e9
        ty_ = ((td / 2) * np.sign(dv[1]) - oy) / dv[1] if abs(dv[1]) > 1e-6 else 1e9
        tb = min(tx_, ty_) + 0.15
        s.text(X(ox + dv[0] * tb), Y(oy + dv[1] * tb) + 6, f"A{i + 1}", 18, "t", "middle", bold=True)
    # the front stays open: a view cone from the front edge
    fy = Y(-td / 2)
    s.poly([(X(ox) - 70, fy + 70), (X(ox), fy - 14), (X(ox) + 70, fy + 70)], "k2", 1.0, close=False, dash="4 4")
    s.text(X(ox), fy + 92, "front, kept open", 13, "tm", "middle")
    if not legend:
        return s.out()
    yb = H - 40
    s.line(60, yb, 60 + k, yb, "k", 2.0)
    s.line(60, yb - 8, 60, yb + 8, "k", 1.2)
    s.line(60 + k, yb - 8, 60 + k, yb + 8, "k", 1.2)
    s.text(60, yb + 26, "0", 12, "tm")
    s.text(60 + k, yb + 26, "1 m", 12, "tm", "middle")
    s.line(600, yb - 4, 650, yb - 4, "a", 1.2, dash="7 6")
    s.text(660, yb + 1, "arms that fire together", 13, "tm")
    return s.out()


# 03 injector anatomy -------------------------------------------------------------------
def injector(mode="print", labels=True):
    W, H = (780, 1180) if labels else (520, 1180)
    s = SVG(W, H, mode, "Section through the syringe like air injector")
    x = 250           # axis
    # servo
    s.rect(x - 62, 50, 124, 112, "k fp", 1.6, rx=6)
    for i in range(6):
        s.line(x - 50 + i * 20, 62, x - 50 + i * 20, 150, "k2", 0.9)
    s.rect(x - 14, 162, 28, 18, "k fp", 1.4)
    # lead screw and rod
    for y in range(184, 300, 9):
        s.line(x - 8, y, x + 8, y + 5, "k", 1.0)
    s.line(x - 8, 180, x - 8, 300, "k", 1.0)
    s.line(x + 8, 180, x + 8, 300, "k", 1.0)
    # barrel
    bt, bb = 296, 720
    s.rect(x - 48, bt, 96, bb - bt, "k fp", 2.0)
    s.rect(x - 41, bt + 6, 82, bb - bt - 6, "k", 0.9)
    s.line(x - 5, bt - 4, x - 5, 420, "k", 1.4)
    s.line(x + 5, bt - 4, x + 5, 420, "k", 1.4)
    s.rect(x - 40, 420, 80, 18, "k fk", 1.0)
    s.rect(x - 40, 438, 80, bb - 438, "a fal", 0.0)
    for (dx, dy) in ((-22, 480), (12, 520), (-8, 575), (22, 618), (-18, 660), (6, 690)):
        s.circle(x + dx, dy, 2.2, "a fa", 0.4)
    # air line and valve
    s.line(30, 655, x - 48, 655, "a", 3.0)
    s.poly([(118, 643), (118, 667), (142, 655)], "k fp", 1.2)
    s.poly([(166, 643), (166, 667), (142, 655)], "k fp", 1.2)
    s.text(30, 640, "air in", 13 if labels else 24, "ta")
    # pressure sensor
    s.rect(x + 48, 590, 44, 34, "k fp", 1.4, rx=3)
    s.line(x + 92, 607, x + 104, 607, "k", 1.2)
    s.circle(x + 70, 607, 7, "k", 1.0)
    # taper and check valve
    s.poly([(x - 48, bb), (x + 48, bb), (x + 12, bb + 40), (x - 12, bb + 40)], "k fp", 1.6)
    s.poly([(x - 14, bb + 40), (x, bb + 56), (x + 14, bb + 40)], "k fp", 1.3, close=False)
    s.circle(x, bb + 62, 9, "k fk", 1.0)
    s.line(x - 12, bb + 76, x + 12, bb + 76, "k", 1.4)
    # heater sleeve
    ht, hb = 820, 905
    s.rect(x - 18, ht, 36, hb - ht, "k fp", 1.6, rx=3)
    for y in range(ht + 8, hb - 4, 11):
        s.path(f"M{f(x - 18)},{f(y)} C{f(x - 6)},{f(y - 6)} {f(x + 6)},{f(y + 6)} {f(x + 18)},{f(y)}", "a", 1.3)
    s.line(x - 3, bb + 76, x - 3, ht, "k", 1.2)
    s.line(x + 3, bb + 76, x + 3, ht, "k", 1.2)
    # medium and needle
    mt = 990
    s.path(f"M{f(x - 190)},{f(mt)} C{f(x - 110)},{f(mt - 8)} {f(x - 40)},{f(mt + 6)} {f(x)},{f(mt)} S{f(x + 120)},{f(mt - 6)} {f(x + 190)},{f(mt + 2)} L{f(x + 190)},{f(H - 30)} L{f(x - 190)},{f(H - 30)} Z", "k2 fm", 1.0)
    tip = 1078
    s.line(x - 2.2, hb, x - 2.2, tip, "k", 1.0)
    s.line(x + 2.2, hb, x + 2.2, tip, "k", 1.0)
    s.circle(x, tip + 22, 34, "k fal", 1.2)
    s.circle(x, tip, 2.5, "a fa", 0.5)
    s.text(x - 180, H - 46, "medium", 13 if labels else 24, "tm")
    s.text(x + 44, tip + 30 + (0 if labels else 4), "a new cell", 13 if labels else 24, "ta")
    # labels
    lab_x = 470 if labels else 470
    targets = [(x + 62, 106), (x + 48, 360), (x + 40, 429), (x + 104, 607), (x + 14, bb + 62), (x + 18, 862), (x + 3, 1030)]
    ys = [106, 340, 430, 607, 782, 862, 1030]
    rr = 12 if labels else 22
    for (num, name, cap), (tx, ty), ly in zip(C.MACHINE["anatomy"], targets, ys):
        s.line(tx + 4, ty, lab_x - 18 - rr - 4, ly - 5, "k2", 0.8 if labels else 1.2)
        s.circle(lab_x - 18, ly - 5, rr, "a", 1.2 if labels else 1.8)
        s.text(lab_x - 18, ly - 5 + (4.5 if labels else 8.5) , num, 12.5 if labels else 24, "ta", "middle", bold=True)
        if labels:
            s.text(lab_x + 2, ly - 2, name, 15, "t", bold=True)
            s.text(lab_x + 2, ly + 18, cap, 12.5, "tm")
    return s.out()


# 04 process steps -----------------------------------------------------------------------
def process_steps(mode="print", labels=True, only=None):
    W, H = (1680, 430) if only is None else (280, 282)
    title = "Six steps: fill, plunge, inject, pack, set, release" if only is None else C.PROCESS["steps"][only][0]
    s = SVG(W, H, mode, title)
    pw = 1680 / 6
    bw, bh, top = 168, 168, 70
    rng = np.random.default_rng(5)
    formed_pts = None
    formed_rel = None
    for i, (name, desc) in enumerate(C.PROCESS["steps"]):
        if only is not None and i != only:
            continue
        cx = pw * (i + 0.5) if only is None else 140
        x0, x1, y0, y1 = cx - bw / 2, cx + bw / 2, top, top + bh
        level = y0 + (0.38 * bh if i == 0 else 10)
        med = box(x0 + 2, level, x1 - 2, y1 - 2)
        if i < 5:
            s.path(poly_d(med.exterior.coords), "fm", 0)
        if i == 0:
            s.line(x0 + 10, level, x1 - 10, level, "k2", 0.8, dash="3 4")
            s.poly([(cx + 30, y0 - 32), (cx + 70, y0 - 32), (cx + 56, y0 - 18), (cx + 44, y0 - 18)], "k fp", 1.3)
            s.path(f"M{f(cx + 50)},{f(y0 - 18)} C{f(cx + 50)},{f(y0 + 20)} {f(cx + 44)},{f(level - 20)} {f(cx + 44)},{f(level)}", "k2", 6.0)
        if i in (3, 4, 5):
            region = box(x0 + 2, y0 + 48, x1 - 2, y1 - 2)
            if formed_rel is None:
                formed_rel = relax(sample_in(region, 13, rng=rng), region, 12) - np.array([cx, 0])
            formed_pts = formed_rel + np.array([cx, 0])
            if i == 5:
                s.path(poly_d(region.exterior.coords), "fm2" if mode == "print" else "fm", 0)
            foam(s, region, 0, wall=5, sw=0.9, seeds=formed_pts, cls_cell="fal")
            if i == 3:
                s.circle(cx + 30, y0 + 30, 13, "k fal", 0.9)
                s.circle(cx - 36, y0 + 28, 8, "k fal", 0.9)
            if i == 4:
                for j in range(3):
                    xx = cx - 30 + j * 30
                    s.path(f"M{f(xx)},{f(y0 + 40)} c6,-7 -6,-13 0,-20 c6,-7 -6,-13 0,-20", "a", 1.4)
        if i == 1:
            tx, ty = cx - 18, y0 + 104
            s.line(tx + 110 * math.cos(math.radians(60)), ty - 110 * math.sin(math.radians(60)) - 40, tx, ty, "k", 2.0)
            s.circle(tx, ty, 9, "a", 1.2, dash="3 3")
            arrow(s, tx + 78, ty - 118, tx + 58, ty - 84, "a", 1.2, 7)
        if i == 2:
            tx, ty = cx - 10, y0 + 100
            s.line(tx + 120 * math.cos(math.radians(62)), ty - 120 * math.sin(math.radians(62)) - 40, tx, ty, "k", 2.0)
            s.circle(tx, ty + 6, 22, "k fal", 1.0)
            s.circle(tx, ty, 2.4, "a fa", 0.5)
            for r in (30, 38):
                arc(s, tx, ty + 6, r, 200, 340, "a", 1.0)
        # mold
        if i < 5:
            s.poly([(x0, y0 - 6), (x0, y1), (x1, y1), (x1, y0 - 6)], "k", 2.0, close=False)
        else:
            s.line(x0 - 6, y1, x1 + 6, y1, "k", 2.0)
            s.poly([(x0 - 10, y1 - 6), (x0 - 10 - 34, y1 - 6 - bh * 0.7)], "k", 2.0, close=False)
            s.poly([(x1 + 10, y1 - 6), (x1 + 10 + 34, y1 - 6 - bh * 0.7)], "k", 2.0, close=False)
            for j, dx in enumerate((-40, 0, 40)):
                s.path(f"M{f(cx + dx)},{f(y1 + 14)} q-5,9 0,13 q5,-4 0,-13 Z", "k2 fm2" if mode == "print" else "k2 fm", 0.9)
        # labels
        if not labels:
            continue
        s.text(x0, 290, f"{i + 1}", 15, "ta", bold=True)
        s.text(x0 + 20, 290, name, 15, "t", bold=True)
        s.lines(x0, 314, wrap(desc, 28), 12.5, 17.5, "tm")
    return s.out()


def process_panels(mode="web"):
    return [process_steps(mode, labels=False, only=i) for i in range(6)]


# 06 toolpath logic, drawn like a Grasshopper canvas ------------------------------------------
def toolpath(mode="print"):
    W, H = 1680, 300
    s = SVG(W, H, mode, "From the void map to one score for six arms")
    nodes = [("Boundary", "the part, as a closed volume"), ("Seed", "n void points inside"), ("Relax", "space them evenly"),
             ("Size field", "small where it carries load"), ("Sectors", "six of 60 degrees, one per arm"),
             ("Order", "bottom to top, core to skin"), ("Pulse", "air volume from cell size"), ("Score", "one program for six arms")]
    nw, nh, gap = 168, 64, (W - 60 - 8 * 168) / 7
    y = 110
    xs = [30 + i * (nw + gap) for i in range(8)]
    for i in range(7):
        xa, xb = xs[i] + nw + 6, xs[i + 1] - 6
        ym = y + nh / 2
        s.path(f"M{f(xa)},{f(ym)} C{f(xa + gap * 0.5)},{f(ym)} {f(xb - gap * 0.5)},{f(ym)} {f(xb)},{f(ym)}", "a" if i >= 5 else "k2", 1.6)
    for i, (t, c) in enumerate(nodes):
        x = xs[i]
        acc = i >= 6
        s.rect(x, y, nw, nh, ("a" if acc else "k") + " fp", 1.5, rx=8)
        s.rect(x + 8, y + 8, 22, nh - 16, ("a fal" if acc else "k fm"), 1.0, rx=3)
        s.text(x + 40, y + 28, t, 15, "ta" if acc else "t", bold=True)
        s.text(x + 40, y + 47, f"{i + 1:02d}", 11, "tm")
        s.circle(x, y + nh / 2, 4.5, "k fp", 1.2)
        s.circle(x + nw, y + nh / 2, 4.5, "k fp", 1.2)
        s.lines(x + 4, y + nh + 30, wrap(c, 29), 12.5, 17, "tm")
    s.text(30, 60, "Rhino and Grasshopper", 13, "tm")
    s.text(30, 82, "The void map, from a boundary to the machine", 16, "t", bold=True)
    return s.out()


# 06 Plateau's laws ------------------------------------------------------------------------
def plateau(mode="print", bare=False):
    W, H = (980, 330) if bare else (980, 430)
    s = SVG(W, H, mode, "Plateau's laws: walls meet at 120 degrees, edges at 109.47 degrees", fs=2.1 if bare else (1.0 if mode == "print" else 1.3))
    # left: three walls at 120 degrees
    cx, cy = 200, 190
    for a in (90, 210, 330):
        ar = math.radians(a)
        s.line(cx, cy, cx + 130 * math.cos(ar), cy - 130 * math.sin(ar), "k", 2.4)
    arc(s, cx, cy, 34, 210, 330, "a", 1.6)
    s.text(cx, cy + (72 if bare else 58), "120°", 14, "ta", "middle")
    s.circle(cx, cy, 4, "a fa", 0.5)
    if not bare:
        s.text(cx, 360, "Three walls meet along an edge", 15, "t", "middle", bold=True)
        s.text(cx, 382, "at 120 degrees", 13, "tm", "middle")
    # right: four edges at 109.47 degrees, inside a tetrahedron
    cx, cy, L = 690, 200, 120
    th = math.acos(-1 / 3)
    v = [np.array([0, 1.0, 0])]
    for k in range(3):
        ph = math.radians(18 + 120 * k)
        v.append(np.array([math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)]))
    tilt = math.radians(14)
    Rx = np.array([[1, 0, 0], [0, math.cos(tilt), -math.sin(tilt)], [0, math.sin(tilt), math.cos(tilt)]])
    v = np.array(v) @ Rx.T
    P = [(cx + p[0] * L, cy - p[1] * L, p[2]) for p in v]
    for i in range(4):
        for j in range(i + 1, 4):
            s.line(P[i][0], P[i][1], P[j][0], P[j][1], "k2", 0.9, dash="3 5")
    order = np.argsort([p[2] for p in P])
    for j in order:
        x, y, z = P[j]
        s.line(cx, cy, x, y, "k", 2.4 if z > -0.2 else 1.6)
    j1 = 0
    j2 = max(range(1, 4), key=lambda j: P[j][2])
    a1 = math.degrees(math.atan2(-(P[j1][1] - cy), P[j1][0] - cx))
    a2 = math.degrees(math.atan2(-(P[j2][1] - cy), P[j2][0] - cx))
    lo, hi = sorted([a1, a2])
    if hi - lo > 180:
        lo, hi = hi, lo + 360
    arc(s, cx, cy, 38, lo, hi, "a", 1.6)
    mid = math.radians((lo + hi) / 2)
    rr = 96 if bare else 70
    s.text(cx + rr * math.cos(mid) - (18 if bare else 0), cy - rr * math.sin(mid) + 5, "109.47°", 14, "ta", "middle")
    s.circle(cx, cy, 4.5, "a fa", 0.5)
    if not bare:
        s.text(cx, 360, "Four edges meet at a node", 15, "t", "middle", bold=True)
        s.text(cx, 382, "at 109.47 degrees, the angle of carbon's bonds", 13, "tm", "middle")
    return s.out()


# 07 graded vault ------------------------------------------------------------------------------
def vault(mode="print"):
    W, H = 1300, 700
    s = SVG(W, H, mode, "Elevation of the vault: dense cells at the springing, open cells at the crown", fs=1.45 if mode == "print" else 1.35)
    cx, base = 650, 600
    span, rise, th = 840, 504, 72
    def cat(xn, r):
        a = 0.35
        y = (np.cosh((xn) / a) - 1) / (np.cosh(1 / a) - 1)
        return y
    xs = np.linspace(-1, 1, 160)
    outer = [(cx + x * (span / 2 + th / 2), base - rise * (1 - cat(x, 0)) - 0) for x in xs]
    inner = [(cx + x * (span / 2 - th / 2), base - (rise - th) * (1 - cat(x, 0))) for x in xs]
    band = Polygon(outer + inner[::-1]).buffer(0)
    # graded density: high near the ground, low at the crown
    dens = lambda x, y: 0.22 + 0.78 * ((y - (base - rise)) / rise) ** 1.5
    pts = sample_in(band, 170, density=dens, rng=np.random.default_rng(8))
    pts = relax(pts, band, 1)
    s.path(poly_d(band.exterior.coords), "k fm", 1.6)
    cells = voronoi_cells(pts, band)
    for c, p in zip(cells, pts):
        if c is None or c.is_empty:
            continue
        h = (p[1] - (base - rise)) / rise
        wall = 3.0 + 3.5 * h
        g = c.buffer(-wall / 2, join_style=1)
        for gg in getattr(g, "geoms", [g]):
            if gg.is_empty:
                continue
            open_cell = h < 0.35
            s.path(poly_d(gg.simplify(0.3).exterior.coords), "k fp" if open_cell else "k fal", 0.9)
    s.path(poly_d(band.exterior.coords), "k", 1.6)
    s.line(60, base, W - 60, base, "k", 1.6)
    # figure for scale (about 1.75 m; the span is 6 m)
    m = span / 6.0
    fx = cx + 120
    hgt = 1.75 * m
    u = hgt / 1.75
    s.circle(fx, base - hgt + 0.11 * u, 0.11 * u, "fg", 0)
    body = [(-0.21, 1.47), (0.21, 1.47), (0.25, 1.40), (0.24, 0.92), (0.19, 0.90), (0.18, 1.22), (0.16, 0.86),
            (0.14, 0.0), (0.03, 0.0), (0.0, 0.80), (-0.03, 0.0), (-0.14, 0.0), (-0.16, 0.86), (-0.18, 1.22),
            (-0.19, 0.90), (-0.24, 0.92), (-0.25, 1.40)]
    s.poly([(fx + x * u, base - y * u) for x, y in body], "fg", 0)
    # notes
    s.line(cx, base - rise - 20, cx, base - rise - 62, "k2", 0.8)
    s.text(cx, base - rise - 72, "open cells at the crown let light through", 13, "tm", "middle")
    s.line(cx - span / 2 - 10, base - 60, cx - span / 2 - 70, base - 150, "k2", 0.8)
    s.text(cx - span / 2 - 70, base - 186, "small, closed cells", 13, "tm", "middle")
    s.text(cx - span / 2 - 70, base - 162, "at the springing", 13, "tm", "middle")
    s.line(cx + span / 2 + 10, base - 60, cx + span / 2 + 70, base - 150, "k2", 0.8)
    s.text(cx + span / 2 + 70, base - 186, "where the thrust", 13, "tm", "middle")
    s.text(cx + span / 2 + 70, base - 162, "gathers", 13, "tm", "middle")
    s.line(cx - span / 2, base + 30, cx + span / 2, base + 30, "k2", 0.8)
    s.line(cx - span / 2, base + 22, cx - span / 2, base + 38, "k2", 0.8)
    s.line(cx + span / 2, base + 22, cx + span / 2, base + 38, "k2", 0.8)
    s.text(cx, base + 56, "6 m", 13, "tm", "middle")
    return s.out()


ALL = {
    "premise-scale": premise_scale, "inversion": inversion, "machine-plan": machine_plan,
    "injector": injector, "process-steps": process_steps, "toolpath": toolpath, "plateau": plateau, "vault": vault,
}

def web_set():
    d = {
        "inversion": inversion("web"), "machine-plan": machine_plan("web", legend=False),
        "injector": injector("web", labels=False), "plateau": plateau("web"), "vault": vault("web"),
    }
    for i, x in enumerate(premise_icons("web")):
        d[f"premise-{i + 1}"] = x
    for i, x in enumerate(process_panels("web")):
        d[f"step-{i + 1}"] = x
    return d


def print_set():
    d = {name: fn("print") for name, fn in ALL.items()}
    for i, x in enumerate(premise_icons("print")):
        d[f"premise-{i + 1}"] = x
    for i, x in enumerate(process_panels("print")):
        d[f"step-{i + 1}"] = x
    d["injector-numbers"] = injector("print", labels=False)
    d["machine-plan-big"] = machine_plan("print", legend=False)
    d["plateau-bare"] = plateau("print", bare=True)
    return d


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    os.makedirs(os.path.join(out, "web"), exist_ok=True)
    for name, svg in print_set().items():
        open(os.path.join(out, name + ".svg"), "w").write(svg)
    for name, svg in web_set().items():
        open(os.path.join(out, "web", name + ".svg"), "w").write(svg)
    print("wrote", len(print_set()), "print and", len(web_set()), "web drawings")
