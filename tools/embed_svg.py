"""Adds the vector drawing to every picture named "svg:<name>" in a .pptx: the SVG goes into
ppt/media, the picture's blip gets an svgBlip extension (Office 2016 and later show the vector,
older viewers the PNG), so a right click and Convert to Shape makes the drawing editable.
usage: embed_svg.py <in.pptx> <svg dir> <out.pptx>"""
import re, sys, os, zipfile

src, svg_dir, dst = sys.argv[1], sys.argv[2], sys.argv[3]
zin = zipfile.ZipFile(src)
files = {n: zin.read(n) for n in zin.namelist()}
zin.close()

SVG_EXT = '<a:extLst><a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}"><asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" r:embed="%s"/></a:ext></a:extLst>'
added = 0
for name in sorted(n for n in files if re.match(r"ppt/slides/slide\d+\.xml$", n)):
    xml = files[name].decode("utf8")
    rels_name = name.replace("slides/", "slides/_rels/") + ".rels"
    rels = files[rels_name].decode("utf8")
    ids = [int(x) for x in re.findall(r'Id="rId(\d+)"', rels)]
    nxt = max(ids) + 1 if ids else 1
    out, pos = [], 0
    for mpic in re.finditer(r"<p:pic>.*?</p:pic>", xml, flags=re.S):
        pic = mpic.group(0)
        mname = re.search(r'<p:cNvPr [^>]*name="svg:([^"]+)"', pic)
        if not mname:
            continue
        dgname = mname.group(1)
        svg_path = os.path.join(svg_dir, dgname + ".svg")
        if not os.path.exists(svg_path):
            print("missing svg", dgname)
            continue
        target = f"svg-{dgname}.svg"
        files["ppt/media/" + target] = open(svg_path, "rb").read()
        rid = f"rId{nxt}"
        nxt += 1
        rels = rels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/{target}"/></Relationships>')
        # the blip may be self closing or carry its own children
        b = re.search(r"<a:blip ([^>]*?)(/>|>(.*?)</a:blip>)", pic, flags=re.S)
        attrs, inner = b.group(1), b.group(3) or ""
        if "svgBlip" in inner:
            continue
        ext = SVG_EXT % rid
        if "<a:extLst>" in inner:
            inner = inner.replace("<a:extLst>", ext[:-len("</a:extLst>")], 1)
        else:
            inner = inner + ext
        newpic = pic[:b.start()] + f"<a:blip {attrs}>{inner}</a:blip>" + pic[b.end():]
        out.append((mpic.start(), mpic.end(), newpic))
        added += 1
    for a, e, new in reversed(out):
        xml = xml[:a] + new + xml[e:]
    files[name] = xml.encode("utf8")
    files[rels_name] = rels.encode("utf8")

ct = files["[Content_Types].xml"].decode("utf8")
if 'Extension="svg"' not in ct:
    ct = ct.replace("<Default ", '<Default Extension="svg" ContentType="image/svg+xml"/><Default ', 1)
    files["[Content_Types].xml"] = ct.encode("utf8")

with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
    # [Content_Types].xml first, as Office writes it
    z.writestr("[Content_Types].xml", files.pop("[Content_Types].xml"))
    for n, data in files.items():
        z.writestr(n, data)
print("svg drawings embedded:", added)
