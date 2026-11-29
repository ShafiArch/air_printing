# Tools

The scripts behind the placeholder images, the drawings, the page and the spreads. Nothing on the page needs them; they are here as a record and to rebuild the page from `content.py`. Python 3 with NumPy, SciPy, scikit-image, Pillow and Shapely; the renders need Blender as a Python module (`pip install bpy`); the spreads need Node with `pptxgenjs`.

| Script | Makes |
|:-|:-|
| `content.py` | Every text on the page and in the spreads, in one place |
| `geom.py` | Signed distance tools and the power diagram foam (bubbles that press into each other) |
| `foamlib.py` | Foam meshes for any shape: skins, cuts, open cells |
| `layout.py` | Where the table, the part, the six arms and their risers stand |
| `lattice_obj.py` | The printed part: a free form shell with an opening, as an open cell lattice (Voronoi cells of the injection points, mirrored at the faces so each face has its own net of struts) |
| `bl.py`, `scene_table.py` | Blender helpers: matte materials, the table, the six axis arm with its syringe injector, the lattice at any moment of the print (struts, wet walls, fresh air cells), lights |
| `render_table.py` | The printer, whole (`hero`) and close up (`detail`), at a chosen height of the growth front |
| `render_objects.py` | The released test block (`lattice`) and the four material samples (`materials`) |
| `render_pavilion.py` | The Void Pavilion |
| `gif_table.py`, `assemble_gif.py` | The animation frames (the arms follow the front as the lattice rises), then `images/hero.gif` and the six frames for the spreads |
| `svg.py`, `diagrams.py` | The drawings, in web mode (coloured by the page theme) and print mode |
| `shadowfade.py` | Fades a render's floor shadow toward its edges, so cutouts sit on any canvas without a visible frame |
| `export_web_images.py` | WebP copies of the renders and `social-preview.jpg`, written into `images/` |
| `build_site.py` | `index.html`, from `content.py` and the web drawings in `images/drawings/web/` |
| `prep_ppt_media.py`, `build_spreads.js`, `embed_svg.py` | The spreads: media, the deck, then the SVG drawings embedded in it |
| `flipbook_export.py` | The spreads as 9922 x 3508 WebP for the flipbook, from a PDF of the deck |

Order: `lattice_obj.py`, the renders, `gif_table.py` and `assemble_gif.py`, `diagrams.py`, `export_web_images.py`, `build_site.py`, then the spread scripts and `flipbook_export.py`. Paths at the top of each script point at the folders they were run in; change them to match your machine.
