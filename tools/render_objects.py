"""Renders of released air printed objects.
usage: render_objects.py lattice|materials <out.png> <w> <h> <samples>"""
import sys, math
import numpy as np
sys.path.insert(0, "/home/claude/work/tools")
import geom, foamlib
import bpy
from mathutils import Vector
import bl

which, out, W, H, SAMPLES = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])


def graded_seeds(half, n, grade, rng):
    """Seeds in a cube of side 2*half (z from 0), denser toward the bottom when grade > 0."""
    dom = lambda p: geom.sd_box(p, np.array([0, 0, half]), np.array([half, half, half]))
    dens = (lambda p: 1.0 / (0.35 + grade * (p[:, 2] / (2 * half))) ** 3) if grade else None
    s = geom.cvt_seeds(dom, (-half, -half, 0), (half, half, 2 * half), n, density=dens, samples=60000, iters=30, rng=rng)
    from scipy.spatial import cKDTree
    d, _ = cKDTree(s).query(s, k=4)
    local = d[:, 1:].mean(axis=1)
    return dom, s, local


def block(half, n, grade, wall, step, rng, notch=None, zfrac=0.45, r_fac=None, skin=False):
    dom, s, local = graded_seeds(half, n, grade, rng)
    radii = np.full(len(s), 5.0) if r_fac is None else r_fac * local
    # remove the corner toward the camera (x < xc, y < xc, z > zc) to show the cells
    xc = -half + (notch or 0.5) * 2 * half
    zc = zfrac * 2 * half
    lo = np.array([-half - 0.05, -half - 0.05, zc])
    hi = np.array([xc, xc, 2 * half + 0.05])
    cut = (lambda p: geom.sd_box(p, (lo + hi) / 2, (hi - lo) / 2)) if notch else None
    v, f = foamlib.foam_mesh(dom, (-half - 0.01, -half - 0.01, -0.01), (half + 0.01, half + 0.01, 2 * half + 0.01), s, radii, wall, step,
                             skin=dom if skin else None, cut=cut, blur=0.7)
    return v, f


def earth_mat(name, hexcol, rough=0.85, bump=0.25, scale=60.0):
    m = bl.mat(name, bl.srgb(hexcol), rough=rough, spec=0.35)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    tex.inputs["Detail"].default_value = 8.0
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.002
    nt.links.new(tex.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    return m


def flecked_mat(name):
    m = bl.mat(name, bl.srgb("#9fb0b0"), rough=0.4, spec=0.5)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 140.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*bl.srgb("#9fb0b0"), 1)
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (*bl.srgb("#9fb0b0"), 1)
    e = ramp.color_ramp.elements.new(0.9)
    e.color = (*bl.srgb("#3f6f8c"), 1)
    e2 = ramp.color_ramp.elements.new(0.95)
    e2.color = (*bl.srgb("#e9e5d8"), 1)
    nt.links.new(vor.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return m


bl.reset()
if which == "lattice":
    v, f = block(0.25, 420, 1.5, 0.0055, 0.0021, rng=5, notch=0.5, zfrac=0.16, skin=True)
    m = earth_mat("earth", "#928271", rough=0.82, bump=0.3, scale=90)
    bl.mesh_obj("block", v, f, mats=[m])
    bl.world((0.62, 0.62, 0.64), 0.30)
    bl.area_light((-1.6, -1.2, 1.9), (0, 0, 0.25), 1.2, 125, "key")
    bl.area_light((1.4, -1.3, 0.8), (0, 0, 0.25), 1.5, 45, "fill")
    bl.area_light((0.6, 1.6, 1.4), (0, 0, 0.3), 1.0, 90, "rim")
    bl.catcher()
    bl.camera((-1.25, -1.55, 1.05), (0.0, 0.0, 0.235), lens=60)
elif which == "materials":
    specs = [
        ("mud", earth_mat("mud", "#6f5a47", rough=0.95, bump=0.5, scale=45), 90, 0.9, 0.0075, 0.5, 11),
        ("clay", earth_mat("clay", "#8e5a40", rough=0.72, bump=0.18, scale=120), 170, 1.2, 0.0045, 0.5, 12),
        ("plastic", flecked_mat("plastic"), 230, 0.0, 0.004, 0.5, 13),
        ("concrete", earth_mat("concrete", "#a4a29c", rough=0.88, bump=0.35, scale=70), 130, 1.0, 0.0055, 0.5, 14),
    ]
    half = 0.15
    gap = 0.43
    for i, (nm, m, n, grade, wall, notch, rng) in enumerate(specs):
        v, f = block(half, n, grade, wall, 0.0016, rng=rng, notch=notch, zfrac=0.2, skin=True)
        v[:, 0] += (i - 1.5) * gap
        bl.mesh_obj(nm, v, f, mats=[m])
    bl.world((0.62, 0.62, 0.64), 0.30)
    bl.area_light((-1.8, -2.2, 2.4), (0, 0, 0.15), 2.5, 175, "key")
    bl.area_light((2.2, -1.8, 1.0), (0, 0, 0.15), 2.5, 45, "fill")
    bl.area_light((0.4, 2.0, 1.6), (0, 0, 0.2), 2.0, 95, "rim")
    bl.catcher()
    bl.camera((-0.45, -4.6, 1.85), (0.0, 0.0, 0.12), lens=88)
bl.render(out, W, H, SAMPLES)
