# Images

Every image of the project lives in this folder. The ones here now are placeholders.

**To replace an image:** save the new file over the old one, with the same name. The page shows each image at its own proportions, so a new image does not have to match the old size. If you change the file type (for example `machine.webp` to `machine.jpg`), also change that name in `index.html`; each image is named there once.

## On the page

| File | Where | Now |
|:-|:-|:-|
| `hero.gif` | Top of the page, beside the title (the animation) | 960 x 540 |
| `machine.webp` | 03 Machine | 2400 x 1350, transparent background |
| `machine-detail.webp` | 04 Process, the close up | 2000 x 1400 |
| `materials.webp` | 05 Material. The four labels under it (Mud, Clay, Recycled plastic, Concrete) are page text, set for four samples left to right | 2400 x 900, transparent background |
| `lattice.webp` | 06 Lattice | 1600 x 1600, transparent background |
| `pavilion.webp` | 07 Architecture | 2400 x 1700 |
| `social-preview.jpg` | The preview card when the link is shared (not shown on the page) | 1200 x 630 |

## In the spreads only

| File | Where |
|:-|:-|
| `process-1.jpg` to `process-6.jpg` | Spread 07 to 08, the six frames under "The table at work" |

The spreads (`spreads/air-printing-spreads.pptx`) hold their own copies of the images. To swap one there, right click it in PowerPoint and choose Change Picture; it keeps its place and size. The cover uses `machine.webp`, spread 05 to 06 `machine-detail.webp`, 09 to 10 `materials.webp`, 11 to 12 `pavilion.webp` and 13 to 14 `lattice.webp`.

## Folders

| Folder | What |
|:-|:-|
| `drawings/` | The drawings as SVG in print colours, the versions used in the spreads |
| `drawings/web/` | The same drawings for the page. They are drawn inline in `index.html`, coloured by the theme; `tools/build_site.py` reads them from here when it rebuilds the page |
| `flipbook/` | The seven spreads as 9922 x 3508 images, for `works_flipbook/pages/`. After editing the spreads, export them again at that size |
