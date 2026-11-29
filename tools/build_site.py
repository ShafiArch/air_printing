"""Writes index.html for the Air Printing site from content.py and the web drawings.
usage: build_site.py <site dir> <web drawings dir, normally <site dir>/images/drawings/web>
Every image the page shows is a single file in images/; replace a file, keep its name."""
import os, sys, re
from html import escape as E
sys.path.insert(0, os.path.dirname(__file__))
import content as C

SITE, DG = sys.argv[1], sys.argv[2]
V = "3"
BASE = "https://shafiarch.github.io/air_printing/"


def svg(name, cls=""):
    s = open(os.path.join(DG, name + ".svg")).read()
    s = re.sub(r' width="\d+" height="\d+"', "", s, count=1)
    if cls:
        s = s.replace('class="dg"', f'class="dg {cls}"', 1)
    return s


def dims(path, default):
    try:
        from PIL import Image
        with Image.open(os.path.join(SITE, path)) as im:
            return im.size
    except Exception:
        return default


def img(path, alt, default=(2400, 1350), cls="", eager=False):
    w, h = dims(path, default)
    lazy = "" if eager else ' loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="{path}" alt="{E(alt)}" width="{w}" height="{h}"{lazy}>'


def prose(blocks, cls="prose"):
    out = [f'<div class="{cls}">'] if cls else []
    for h, p in blocks:
        out.append(f"<h3>{E(h)}</h3><p>{E(p)}</p>")
    if cls:
        out.append("</div>")
    return "".join(out)


def head(num, label, d, extra=""):
    return (f'<header class="head">'
            f'<p class="kicker"><span>{num}</span> {E(label)}</p>'
            f'<h2>{E(d["h2"])}</h2><p class="sub">{E(d["sub"])}</p>{extra}</header>')


secs = C.SECTIONS
toc = "".join(f'<a href="#{i}"><span>{n}</span> {E(l)}</a>' for i, n, l, _ in secs)
index = "".join(f'<li><a href="#{i}"><span class="n">{n}</span><span class="t">{E(l)}</span><span class="m">{E(m)}</span></a></li>' for i, n, l, m in secs)
facts = "".join(f"<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>" for k, v in C.FACTS)

gw, gh = dims("images/hero.gif", (960, 540))
gif = (f'<img src="images/hero.gif" alt="Animation: six robotic arms around a table inject air at the top of a '
       f'growing lattice; it rises from the bottom up as the wet walls drain into struts" width="{gw}" height="{gh}">')

# 01 premise
P = C.PREMISE
scales = ["0.1 nm", "0.4 nm", "0.36 nm", "1 mm", "1 mm", "10 cm"]
scale_items = "".join(
    f'<li>{svg(f"premise-{i + 1}")}<span class="tag">{s}</span><b>{E(n)}</b><span class="c">{E(c)}</span></li>'
    for i, ((n, c), s) in enumerate(zip(P["scale"], scales)))
premise = f'''
    <section class="project" id="premise">
      <div class="board">
        <div class="span-5">{head("01", "Premise", P)}</div>
        <p class="question span-7 self-end">{E(P["question"])}</p>
        <ol class="scale full" aria-label="From the atom to the air printed lattice">{scale_items}</ol>
        {"".join(f'<div class="prose span-4 half-t"><h3>{E(h)}</h3><p>{E(p)}</p></div>' for h, p in P["blocks"])}
      </div>
    </section>'''

# 02 inversion
I = C.INVERSION
inversion = f'''
    <section class="project" id="inversion">
      <div class="board">
        <div class="span-4">{head("02", "Inversion", I)}{prose(I["blocks"])}</div>
        <figure class="span-8 self-center wide-dg">{svg("inversion")}<figcaption>Left, a printer that draws with matter; right, one that draws with air. The bars compare the material in the same part.</figcaption></figure>
      </div>
    </section>'''

# 03 machine
M = C.MACHINE
anat = "".join(f"<li><b>{E(n)}</b><span>{E(c)}</span></li>" for _, n, c in M["anatomy"])
mfacts = "".join(f"<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>" for k, v in M["facts"])
machine = f'''
    <section class="project" id="machine">
      <div class="board">
        <div class="span-4">{head("03", "Machine", M)}{prose(M["blocks"][:1])}</div>
        <figure class="span-8">{img("images/machine.webp", "Render of the air printer: six white industrial arms on risers around a rectangular table inject air into a free form lattice; the band at the top is wet foam with fresh orange cells")}<figcaption>Six arms around a rectangular table raise a free form lattice. The band at the top is wet foam, fresh cells in orange; below it the walls have drained into struts.</figcaption></figure>
        <figure class="span-5 half-t">{svg("machine-plan")}<figcaption class="legend"><span><i></i>arms that fire together</span><span>Table 2.6 by 1.8 m; the front stays open</span></figcaption></figure>
        <figure class="span-3 half-t">{svg("injector")}<figcaption>Section through an injector</figcaption></figure>
        <div class="span-4 self-center">{prose(M["blocks"][1:], "prose")}<ol class="anatomy">{anat}</ol></div>
        <dl class="facts machine-facts full">{mfacts}</dl>
      </div>
    </section>'''

# 04 process
PR = C.PROCESS
steps = "".join(f'<li>{svg(f"step-{i + 1}")}<b><span>{i + 1}</span>{E(n)}</b><p>{E(d)}</p></li>' for i, (n, d) in enumerate(PR["steps"]))
process = f'''
    <section class="project" id="process">
      <div class="board">
        <div class="span-4">{head("04", "Process", PR)}<div class="prose"><p>{E(PR["gif"])} The animation at the top of the page runs the steps on the table; below, each step on its own.</p></div></div>
        <figure class="span-8">{img("images/machine-detail.webp", "Close up render: syringe needles at the top of the lattice inject air into a wet band of foam; fresh cells are orange, the drained lattice below is brown", (2000, 1400))}<figcaption>Close up: needles at the growth front. Fresh cells show orange; below the wet band the walls drain into struts.</figcaption></figure>
        <ol class="steps full">{steps}</ol>
      </div>
    </section>'''

# 05 material
MA = C.MATERIAL
th = "".join(f"<th>{E(c)}</th>" for c in MA["cols"])
rows = "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in MA["rows"])
samples = "".join(f"<div><b>{E(s)}</b></div>" for s in MA["samples"])
material = f'''
    <section class="project" id="material">
      <div class="board">
        <div class="span-4">{head("05", "Material", MA, f"<p>{E(MA['body'])}</p>")}</div>
        <figure class="span-8">{img("images/materials.webp", "Four air printed test blocks: mud, fired clay, recycled plastic and concrete, each with a corner cut away to show its cells", (2400, 900))}<div class="samples">{samples}</div></figure>
        <div class="table-wrap full"><table class="matrix"><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div>
      </div>
    </section>'''

# 06 lattice
L = C.LATTICE
nodes = [("Boundary", "the part, as a closed volume"), ("Seed", "n void points inside"), ("Relax", "space them evenly"),
         ("Size field", "small where it carries load"), ("Sectors", "six of 60 degrees, one per arm"),
         ("Order", "bottom to top, core to skin"), ("Pulse", "air volume from cell size"), ("Score", "one program for six arms")]
flow = "".join(f'<li class="{"acc" if i >= 6 else ""}"><div class="node"><b>{E(t)}</b><i>{i + 1:02d}</i></div><p>{E(c)}</p></li>' for i, (t, c) in enumerate(nodes))
code = "\n".join((f'<span class="cm">{E(t)}</span>' if k == "cm" else t) for k, t in L["code"])
lattice = f'''
    <section class="project" id="lattice">
      <div class="board">
        <div class="span-4">{head("06", "Lattice", L)}{prose(L["blocks"][:1])}</div>
        <figure class="span-5">{img("images/lattice.webp", "Render of a released air printed block of earth with one corner cut away: small closed cells at the bottom, larger cells at the top", (1800, 1800))}<figcaption>A released test block, 500 mm; cells grade from small at the base to large at the top.</figcaption></figure>
        <div class="span-3 self-center">{prose(L["blocks"][1:])}</div>
        <figure class="span-6 half-t">{svg("plateau")}<figcaption>Plateau's laws, the rules a foam settles into</figcaption></figure>
        <div class="span-6 half-t"><p class="code-title">{E(L["code_title"])}</p><pre class="code">{code}</pre></div>
        <div class="full"><p class="label">Rhino and Grasshopper: the void map, from a boundary to the machine</p><ol class="flow">{flow}</ol></div>
      </div>
    </section>'''

# 07 architecture
A = C.ARCHITECTURE
nums = "".join(f"<div><b>{E(n)}</b><span>{E(t)}</span></div>" for n, t in A["numbers"])
architecture = f'''
    <section class="project" id="architecture">
      <div class="board">
        <div class="span-4">{head("07", "Architecture", A)}{prose(A["blocks"][:1])}</div>
        <figure class="span-8 pavilion">{img("images/pavilion.webp", "Render of the Void Pavilion: a vault of air printed earth blocks; light falls through the open cells at the crown")}<figcaption>The Void Pavilion, a 6 m vault of air printed earth blocks</figcaption></figure>
        <figure class="span-7">{svg("vault")}<figcaption>Elevation: cell size follows the thrust</figcaption></figure>
        <div class="span-5 self-center">{prose(A["blocks"][1:])}<div class="numbers">{nums}</div></div>
      </div>
    </section>'''

# 08 lineage
LI = C.LINEAGE
lin = "".join(f"<li><b>{E(t)}</b><span>{E(d)}</span></li>" for t, d in LI["items"])
nxt = "".join(f"<li><b>{E(t)}</b><span>{E(d)}</span></li>" for t, d in LI["next"])
lineage = f'''
    <section class="project" id="lineage">
      <div class="board">
        <div class="span-4">{head("08", "Lineage", LI)}</div>
        <div class="span-8"><p class="label">Shaping with air, before this</p><ol class="lineage">{lin}</ol>
          <p class="label" style="margin-top:34px">Next steps</p><ol class="next">{nxt}</ol></div>
      </div>
    </section>'''

html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{E(C.TITLE)} · {E(C.AUTHOR)}</title>
  <meta name="description" content="{E(C.TITLE)}, {E(C.SUB.lower())}: a speculative six arm printer that injects air into mud, clay, molten plastic or concrete, so the void becomes the structure. By {E(C.AUTHOR)}.">
  <meta property="og:title" content="{E(C.TITLE)} · {E(C.AUTHOR)}">
  <meta property="og:description" content="Printing the blank space: six robotic injectors push air into a soft medium until only thin walls remain.">
  <meta property="og:image" content="{BASE}images/social-preview.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath d='M16 3.5 26.8 9.75v12.5L16 28.5 5.2 22.25V9.75z' fill='none' stroke='%23111' stroke-width='2'/%3E%3Ccircle cx='16' cy='16' r='5' fill='none' stroke='%23c4512f' stroke-width='2.4'/%3E%3C/svg%3E">
  <script>
    (function () {{ var t = "trace", q = new URLSearchParams(location.search).get("theme");
      try {{ t = localStorage.getItem("site-theme") || t; }} catch (e) {{}}
      if (/^(trace|night|clay)$/.test(q || "")) t = q;
      if (!/^(trace|night|clay)$/.test(t)) t = "trace";
      document.documentElement.dataset.theme = t; }})();
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&family=JetBrains+Mono:wght@400;500&display=swap">
  <link rel="stylesheet" href="assets/style.css?v={V}">
</head>
<body>
  <header class="top">
    <a class="name" href="#top">{E(C.TITLE)}</a>
    <nav class="toc" aria-label="Sections">{toc}</nav>
    <div class="themes" role="group" aria-label="Theme">
      <button type="button" data-theme="trace">Trace</button><button type="button" data-theme="night">Night</button><button type="button" data-theme="clay">Clay</button>
    </div>
    <a class="home" href="https://shafiarch.github.io/works_shafi/">{E(C.AUTHOR)}</a>
  </header>

  <main id="top">
    <section class="intro">
      <div>
        <p class="kicker">{E(C.AUTHOR)} · {E(C.KICKER)}</p>
        <h1>{E(C.TITLE)}</h1>
        <p class="sub">{E(C.SUB)}</p>
        <p class="lede">{E(C.LEDE)}</p>
      </div>
      <figure class="hero-gif">{gif}<figcaption>{E(C.PROCESS["gif"])}</figcaption></figure>
      <ol class="index">{index}</ol>
      <dl class="facts">{facts}</dl>
    </section>
{premise}
{inversion}
{machine}
{process}
{material}
{lattice}
{architecture}
{lineage}
  </main>

  <footer class="foot">
    <span>© 2026 {E(C.AUTHOR)}</span>
    <a href="https://shafiarch.github.io/works_shafi/">All works</a>
    <a href="https://shafiarch.github.io/works_fabrications/">Fabrication works</a>
    <a href="https://shafiarch.github.io/works_flipbook/">Portfolio book</a>
  </footer>

  <div class="lb" hidden><div class="lb-in"></div><button type="button" aria-label="Close">&#215;</button></div>
  <script src="assets/site.js?v={V}"></script>
</body>
</html>
'''
open(os.path.join(SITE, "index.html"), "w").write(html)
bad = [ch for ch in ("\u2014", "\u2013") if ch in html]
print("index.html written", len(html), "bytes; long dashes:", bad)
