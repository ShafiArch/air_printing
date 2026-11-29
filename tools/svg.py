"""A small SVG writer with two modes.
web: class names only, so the page colours the drawing with its theme (ink, accent, paper).
print: explicit colours and Century Gothic, for PowerPoint and the PNG copies."""
from xml.sax.saxutils import escape

PRINT = {
    "k": {"stroke": "#1d1d1b"}, "k2": {"stroke": "#9a9a94"}, "a": {"stroke": "#c4512f"},
    "fk": {"fill": "#1d1d1b"}, "fa": {"fill": "#c4512f"}, "fal": {"fill": "#f3cdb9"},
    "fp": {"fill": "#ffffff"}, "fm": {"fill": "#ece6dc"}, "fm2": {"fill": "#d9cfbf"}, "fg": {"fill": "#9a9a94"},
    "t": {"fill": "#1d1d1b"}, "tm": {"fill": "#6f6f69"}, "ta": {"fill": "#c4512f"},
}
FILL_CLASSES = {"fk", "fa", "fal", "fp", "fm", "fm2", "fg", "t", "tm", "ta"}
PRINT_FONT = "Century Gothic, URW Gothic, Avenir, sans-serif"


def f(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


class SVG:
    def __init__(self, w, h, mode="print", title="", fs=1.0):
        self.w, self.h, self.mode, self.title, self.fs = w, h, mode, title, fs
        self.el = []

    def _a(self, cls, sw=None, dash=None, cap=None, join=None, extra=None):
        parts = cls.split() if cls else []
        a = {}
        if self.mode == "web":
            if parts:
                a["class"] = " ".join(parts)
        else:
            for p in parts:
                a.update(PRINT[p])
        if not any(p in FILL_CLASSES for p in parts):
            a["fill"] = "none"
        if sw is not None:
            a["stroke-width"] = f(sw)
        if dash:
            a["stroke-dasharray"] = dash
        if cap:
            a["stroke-linecap"] = cap
        if join:
            a["stroke-linejoin"] = join
        if extra:
            a.update(extra)
        return " ".join(f'{k}="{v}"' for k, v in a.items())

    def line(self, x1, y1, x2, y2, cls="k", sw=1.2, dash=None, cap="round"):
        self.el.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" {self._a(cls, sw, dash, cap)}/>')

    def poly(self, pts, cls="k", sw=1.2, close=True, dash=None, join="round", cap="round"):
        tag = "polygon" if close else "polyline"
        p = " ".join(f"{f(x)},{f(y)}" for x, y in pts)
        self.el.append(f'<{tag} points="{p}" {self._a(cls, sw, dash, cap, join)}/>')

    def path(self, d, cls="k", sw=1.2, dash=None, join="round", cap="round"):
        self.el.append(f'<path d="{d}" {self._a(cls, sw, dash, cap, join)}/>')

    def circle(self, cx, cy, r, cls="k", sw=1.2, dash=None):
        self.el.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" {self._a(cls, sw, dash)}/>')

    def ellipse(self, cx, cy, rx, ry, rot=0, cls="k", sw=1.2, dash=None):
        tr = f' transform="rotate({f(rot)} {f(cx)} {f(cy)})"' if rot else ""
        self.el.append(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}"{tr} {self._a(cls, sw, dash)}/>')

    def rect(self, x, y, w, h, cls="k", sw=1.2, rx=0, dash=None):
        r = f' rx="{f(rx)}"' if rx else ""
        self.el.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"{r} {self._a(cls, sw, dash, None, "round")}/>')

    def text(self, x, y, s, size=13, cls="t", anchor="start", bold=False, ls=None, italic=False):
        extra = {"font-size": f(size * self.fs)}
        if anchor != "start":
            extra["text-anchor"] = anchor
        if bold:
            extra["font-weight"] = "700" if self.mode == "print" else "600"
        if italic:
            extra["font-style"] = "italic"
        if ls:
            extra["letter-spacing"] = f(ls)
        if self.mode == "print":
            extra["font-family"] = PRINT_FONT
        self.el.append(f'<text x="{f(x)}" y="{f(y)}" {self._a(cls, extra=extra)}>{escape(s)}</text>')

    def lines(self, x, y, rows, size=13, lh=None, cls="tm", anchor="start", bold=False):
        lh = (lh or size * 1.35) * self.fs
        for i, r in enumerate(rows):
            self.text(x, y + i * lh, r, size, cls, anchor, bold)

    def raw(self, s):
        self.el.append(s)

    def out(self):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}"')
        if self.mode == "web":
            head += ' class="dg" role="img"'
            if self.title:
                head += f' aria-label="{escape(self.title)}"'
        head += ">"
        t = f"<title>{escape(self.title)}</title>" if self.title and self.mode == "print" else ""
        return head + t + "".join(self.el) + "</svg>"


def wrap(text, width_chars):
    words, rows, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > width_chars:
            rows.append(cur)
            cur = w
        else:
            cur = (cur + " " + w) if cur else w
    if cur:
        rows.append(cur)
    return rows


def poly_d(coords):
    c = list(coords)
    if len(c) > 1 and c[0] == c[-1]:
        c = c[:-1]
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in c) + " Z"
