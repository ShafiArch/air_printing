# Air Printing

Printing the blank space: a speculative six arm printer that injects air into a soft medium (mud, clay, molten plastic or concrete), so the void becomes the structure. A project by Shafiul Islam.

Live page, once GitHub Pages is on for this repository: https://shafiarch.github.io/air_printing/

## What is here

| Path | What it is |
|:-|:-|
| `index.html`, `assets/` | The project page: plain HTML, CSS and JavaScript, no build step |
| `images/` | Every image of the project: the animation, the renders, the link preview, the frames used in the spreads, the drawings (`images/drawings/`) and the flipbook pages (`images/flipbook/`). `images/README.md` lists each file and where it appears |
| `spreads/air-printing-spreads.pptx` | Seven editable A3 double page spreads (84 x 29.7 cm), the flipbook's spread size |
| `tools/` | The scripts that made the placeholder images, the drawings, the page and the spreads (optional; nothing on the page needs them) |

## Deploy

1. Upload the contents of this folder to the root of the repository, keeping the folders (`.nojekyll` included).
2. On GitHub: Settings, Pages, Deploy from a branch, `main`, `/ (root)`.
3. About a minute later the page is at https://shafiarch.github.io/air_printing/

## Editing

- **Text:** edit `index.html`. All of it also lives in `tools/content.py`; `python3 tools/build_site.py . images/drawings/web` rebuilds the page from it.
- **Images:** save the new image into `images/` with the same name as the one it replaces. The page shows each image at its own proportions, so the size can change. One file per image, the same on every theme.
- **Themes:** Trace, Night and Clay, as on the works site; the choice carries over through the same `site-theme` key. One accent, orange red; in the drawings it always means air.
- **Spreads:** open the `.pptx` in PowerPoint. Text, tables, the timeline and the Grasshopper flow are native and editable. The drawings are SVG pictures: right click, Convert to Shape, and every line and label can be edited. Renders are ordinary pictures. Fonts: Century Gothic, as on the portfolio boards.
- **Flipbook:** the files in `images/flipbook/` follow the flipbook's naming; upload them to `works_flipbook/pages/` and add them with the page order tool. They are an export of the deck as delivered; after editing the deck, export again at 300 dpi (9922 x 3508).

## About the images

The images in `images/` are placeholders, generated with AI (Claude) in code (Blender renders and generated SVG drawings), to be replaced. `images/README.md` lists every slot.

## On the works site

To put the project on the shelf of `works_shafi`, add a website entry to `content/site.json`, for example:

```json
{ "id": "air-printing", "type": "website", "title": "Air Printing", "subtitle": "Printing the blank space",
  "category": "Website", "year": "2026", "url": "https://shafiarch.github.io/air_printing/", "open": "tab" }
```

Writing rule for everything here: no em dashes or en dashes; commas, semicolons, parentheses or periods.
