# Air Printing

Printing the blank space: a speculative six arm printer that injects air into a soft medium (mud, clay, molten plastic or concrete), so the void becomes the structure. A project by Shafiul Islam.

Live page, once GitHub Pages is on for this repository: https://shafiarch.github.io/air_printing/

## What is here

| Path | What it is |
| --- | --- |
| `index.html`, `assets/` | The project page: plain HTML, CSS and JavaScript, no build step |
| `img/air-printing.gif` | The animation: six injectors build a lattice from the bottom up. `air-printing-night.gif` and `air-printing-clay.gif` are the same loop on the Night and Clay canvases; the page picks the one that matches the theme |
| `img/*.webp`, `img/og.jpg` | Renders used on the page, and the preview image for links |
| `drawings/` | The drawings as SVG, in print colours and Century Gothic (the page draws the same ones inline, coloured by the theme) |
| `spreads/air-printing-spreads.pptx` | Seven editable A3 double page spreads (84 x 29.7 cm), the flipbook's spread size |
| `spreads/flipbook/` | The seven spreads exported at 9922 x 3508, ready for `works_flipbook/pages/` |
| `tools/` | The scripts that made the renders, the animation, the drawings, the page and the spreads |

## Deploy

1. Upload the contents of this folder to the root of the repository, keeping the folders (`.nojekyll` included).
2. On GitHub: Settings, Pages, Deploy from a branch, `main`, `/ (root)`.
3. About a minute later the page is at https://shafiarch.github.io/air_printing/

## Editing

- **Text:** edit `index.html`. All of it also lives in `tools/content.py`; `python3 tools/build_site.py . tools/drawings-web` rebuilds the page from it.
- **Images:** export a new file into `img/` with the same name. Renders are WebP with transparency, so they sit on any theme.
- **Themes:** Trace, Night and Clay, as on the works site; the choice carries over through the same `site-theme` key. One accent, orange red; in the drawings it always means air.
- **Spreads:** open the `.pptx` in PowerPoint. Text, tables, the timeline and the Grasshopper flow are native and editable. The drawings are SVG pictures: right click, Convert to Shape, and every line and label can be edited. Renders are ordinary pictures. Fonts: Century Gothic, as on the portfolio boards.
- **Flipbook:** the files in `spreads/flipbook/` follow the flipbook's naming; upload them to `works_flipbook/pages/` and add them with the page order tool. They are an export of the deck as delivered; after editing the deck, export again at 300 dpi (9922 x 3508).

## How the images were made

Generated with AI (Claude), in code. The geometry is a power diagram foam: each injection is a bubble with a centre and a size, small bubbles stay round, large ones press into their neighbours, and the medium is what is left between them. Meshes come from signed distance fields in Python (NumPy, SciPy, scikit-image) and are rendered with Blender Cycles; the drawings are generated SVG. `tools/README.md` lists the scripts.

## On the works site

To put the project on the shelf of `works_shafi`, add a website entry to `content/site.json`, for example:

```json
{ "id": "air-printing", "type": "website", "title": "Air Printing", "subtitle": "Printing the blank space",
  "category": "Website", "year": "2026", "url": "https://shafiarch.github.io/air_printing/", "open": "tab" }
```

Writing rule for everything here: no em dashes or en dashes; commas, semicolons, parentheses or periods.
