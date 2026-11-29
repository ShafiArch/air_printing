# Tools

The scripts behind the images, the page and the spreads. Python 3 with NumPy, SciPy, scikit-image, Pillow and Shapely; the renders need Blender as a Python module (`pip install bpy`); the spreads need Node with `pptxgenjs`.

| Script | Makes |
| --- | --- |
| `content.py` | Every text on the page and in the spreads, in one place |
| `geom.py` | Signed distance tools and the power diagram foam (bubbles that press into each other) |
| `foamlib.py` | Foam meshes for any shape: skins, cuts, open cells |
| `make_block.py` | The hexagonal block of medium in the printer, cells formed below and growing at the front |
| `bl.py`, `scene_machine.py` | Blender helpers: materials, the six axis arm with its syringe injector, lights, camera |
| `render_hero.py` | The printer, whole (`front`) and close up (`detail`) |
| `render_objects.py` | The released test block (`lattice`) and the four material samples (`materials`) |
| `render_pavilion.py` | The Void Pavilion |
| `gif_frames.py`, `assemble_gif.py` | The animation frames, then the three GIFs and the stills for the spreads |
| `svg.py`, `diagrams.py` | The drawings, in web mode (coloured by the page theme) and print mode |
| `shadowfade.py` | Fades a render's floor shadow toward its edges, so cutouts sit on any canvas without a visible frame |
| `export_web_images.py` | WebP copies of the renders and `og.jpg` |
| `build_site.py` | `index.html`, from `content.py` and the web drawings |
| `prep_ppt_media.py`, `build_spreads.js`, `embed_svg.py` | The spreads: media, the deck, then the SVG drawings embedded in it |
| `flipbook_export.py` | The spreads as 9922 x 3508 WebP for the flipbook, from a PDF of the deck |
| `drawings-web/` | The drawings in web mode, which `build_site.py` writes inline into the page |

Order: `make_block.py`, the renders, `gif_frames.py` and `assemble_gif.py`, `diagrams.py`, `export_web_images.py`, `build_site.py`, then the spread scripts and `flipbook_export.py`. Paths at the top of each script point at the folders they were run in; change them to match your machine.
