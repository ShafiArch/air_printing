// Air Printing: editable A3 double page spreads (84 x 29.7 cm, the flipbook's spread size).
// usage: node build_spreads.js <media dir> <content.json> <out.pptx>
// Diagrams go in as PNG pictures named "svg:<name>"; embed_svg.py then adds the SVG to each one,
// so PowerPoint shows the vector and "Convert to Shape" makes it editable.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const MEDIA = process.argv[2];
const T = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const OUTFILE = process.argv[4];
const m = (f) => path.join(MEDIA, f);

const THEME = {
  name: "Air Printing",
  headFontFace: "Century Gothic",
  bodyFontFace: "Century Gothic",
  colors: {
    dk1: "1D1D1B", lt1: "FFFFFF", dk2: "6F6F69", lt2: "ECE6DC",
    accent1: "C4512F", accent2: "F3CDB9", accent3: "8E5A40", accent4: "9A9A94", accent5: "3A3A38", accent6: "D9CFBF",
    hlink: "C4512F", folHlink: "8E5A40",
  },
};

const pres = new pptxgen();
const C = pres.SchemeColor;
const W = 33.0709, H = 11.6929, PG = W / 2;
const OUT = 0.75, GUT = 0.6;
const L0 = OUT, L1 = PG - GUT, R0 = PG + GUT, R1 = W - OUT;
const CW = L1 - L0, GAP = 0.35, COL = (CW - 2 * GAP) / 3;
const colX = (page, i) => (page === "L" ? L0 : R0) + i * (COL + GAP);
const RULE = "D3D1CB";

pres.defineLayout({ name: "A3_SPREAD", width: W, height: H });
pres.layout = "A3_SPREAD";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = "Shafiul Islam";
pres.title = "Air Printing: Printing the blank space";
pres.subject = "Speculative fabrication research, editable A3 spreads";

// ---------- layouts ----------
const footL = { text: { text: "AIR PRINTING", options: { x: L0, y: 11.05, w: 5, h: 0.28, fontSize: 10, color: C.text2, charSpacing: 2, margin: 0 } } };
const footR = { text: { text: "SHAFIUL ISLAM  ·  SPECULATIVE FABRICATION RESEARCH  ·  2026", options: { x: R1 - 9, y: 11.05, w: 9, h: 0.28, fontSize: 10, color: C.text2, charSpacing: 2, align: "right", margin: 0 } } };
function heads(side) {
  const x = side === "L" ? L0 : R0, s = side;
  return [
    { placeholder: { options: { name: "kicker" + s, type: "body", x, y: 0.7, w: 8.6, h: 0.32, fontSize: 12, bold: true, color: C.accent1, charSpacing: 2, margin: 0, valign: "top", align: "left" }, text: "" } },
    { placeholder: { options: { name: "title" + s, type: s === "L" ? "title" : "body", x, y: 1.02, w: 14.8, h: 0.7, fontSize: 32, color: C.text1, margin: 0, valign: "top", align: "left" }, text: "" } },
    { placeholder: { options: { name: "sub" + s, type: "body", x, y: 1.72, w: 8.6, h: 0.4, fontSize: 15, color: C.accent1, margin: 0, valign: "top", align: "left" }, text: "" } },
  ];
}
pres.defineSlideMaster({
  title: "COVER", background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "kicker", type: "body", x: L0, y: 0.85, w: 14.5, h: 0.35, fontSize: 12, bold: true, color: C.text2, charSpacing: 2, margin: 0, align: "left" }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: L0 - 0.05, y: 1.2, w: 15.3, h: 1.75, fontSize: 104, bold: true, color: C.text1, margin: 0, valign: "top", align: "left" }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: L0, y: 3.0, w: 15.2, h: 0.5, fontSize: 24, color: C.accent1, charSpacing: 3, margin: 0, align: "left" }, text: "" } },
    footR,
  ],
});
pres.defineSlideMaster({ title: "SECTION_L", background: { color: C.background1 }, objects: [...heads("L"), footL, footR] });
pres.defineSlideMaster({ title: "SECTION_LR", background: { color: C.background1 }, objects: [...heads("L"), ...heads("R"), footL, footR] });
pres.defineSlideMaster({ title: "SECTION_R", background: { color: C.background1 }, objects: [...heads("R"), footR] });

// ---------- helpers ----------
function text(s, t, x, y, w, h, o = {}) {
  s.addText(t, Object.assign({ x, y, w, h, isTextBox: true, margin: 0, fontSize: 14, color: C.accent5, valign: "top", lineSpacingMultiple: 1.15 }, o));
}
function block(s, head, body, x, y, w, h, size = 14) {
  s.addText([
    { text: head.toUpperCase(), options: { fontSize: 11.5, bold: true, color: C.accent1, charSpacing: 1.5, breakLine: true, paraSpaceAfter: 5, lineSpacingMultiple: 1.0 } },
    { text: body, options: { fontSize: size, color: C.accent5, lineSpacingMultiple: 1.15 } },
  ], { x, y, w, h, isTextBox: true, margin: 0, valign: "top", objectName: "text: " + head });
}
function cap(s, t, x, y, w, h = 0.3, o = {}) {
  text(s, t, x, y, w, h, Object.assign({ fontSize: 10.5, color: C.text2, lineSpacingMultiple: 1.1 }, o));
}
function pic(s, file, x, y, w, h, alt, name, extra = {}) {
  s.addImage(Object.assign({ path: m(file), x, y, w, h, altText: alt, objectName: name || file }, extra));
}
function dg(s, name, x, y, w, h, alt) {
  pic(s, `dg-${name}.png`, x, y, w, h, alt, `svg:${name}`);
}
function rule(s, x, y, w, color = RULE, width = 0.75) {
  s.addShape(pres.shapes.LINE, { x, y, w, h: 0, line: { color, width } });
}
function facts(s, rows, x, y, w, labelW, size = 11.5, rowH = 0.42) {
  const body = rows.map(([k, v]) => [
    { text: k.toUpperCase(), options: { fontSize: 9.5, bold: true, color: C.text2, charSpacing: 1, valign: "middle", border: [{ type: "solid", pt: 0.75, color: RULE }, { type: "none" }, { type: "none" }, { type: "none" }] } },
    { text: v, options: { fontSize: size, color: C.accent5, valign: "middle", lineSpacingMultiple: 1.15, border: [{ type: "solid", pt: 0.75, color: RULE }, { type: "none" }, { type: "none" }, { type: "none" }] } },
  ]);
  s.addTable(body, { x, y, w, colW: [labelW, w - labelW], rowH, margin: [0.04, 0.06, 0.04, 0], fontFace: undefined });
}

// ---------- 1 cover ----------
pres.addSection({ title: "Cover" });
let s = pres.addSlide({ masterName: "COVER", sectionTitle: "Cover" });
s.addText(`${T.AUTHOR.toUpperCase()}  ·  SPECULATIVE FABRICATION RESEARCH  ·  2026`, { placeholder: "kicker" });
s.addText(T.TITLE.toUpperCase(), { placeholder: "title" });
s.addText(T.SUB.toUpperCase(), { placeholder: "sub" });
text(s, T.LEDE, L0, 4.0, 8.7, 2.6, { fontSize: 16, color: C.text1, lineSpacingMultiple: 1.2 });
facts(s, T.FACTS, L0, 6.95, 8.7, 1.5);
// contents, in the manner of the portfolio's index page
const ix = 10.0;
text(s, "CONTENTS", ix, 4.0, 5.9, 0.3, { fontSize: 11.5, bold: true, color: C.accent1, charSpacing: 1.5 });
T.SECTIONS.forEach(([id, n, label, line], i) => {
  const y = 4.45 + i * 0.78;
  text(s, n, ix, y - 0.06, 0.85, 0.6, { fontSize: 26, color: C.accent4, lineSpacingMultiple: 1.0 });
  text(s, label, ix + 0.95, y, 4.9, 0.3, { fontSize: 14, color: C.text1, bold: true, lineSpacingMultiple: 1.0 });
  text(s, line, ix + 0.95, y + 0.3, 4.9, 0.3, { fontSize: 11, color: C.text2, lineSpacingMultiple: 1.0 });
});
pic(s, "hero.png", R0 - 0.35, 0.95, 15.9, 15.9 * 1350 / 2400, "Render of the air printer: six white industrial arms on risers around a rectangular table inject air into a free form lattice; the band at the top is wet foam with fresh orange cells", "Render: six arm air printer");
cap(s, "Six arms around a rectangular table raise a free form lattice. The band at the top is wet foam, fresh cells in orange; below it the walls have drained into struts.", R0, 10.2, 12, 0.5);

// ---------- 2 premise | inversion ----------
pres.addSection({ title: "Premise and inversion" });
s = pres.addSlide({ masterName: "SECTION_LR", sectionTitle: "Premise and inversion" });
s.addText("01  PREMISE", { placeholder: "kickerL" });
s.addText(T.PREMISE.h2.toUpperCase(), { placeholder: "titleL" });
s.addText(T.PREMISE.sub, { placeholder: "subL" });
text(s, T.PREMISE.question, 9.55, 0.72, 6.38, 1.62, { fontSize: 15, color: C.text1, italic: true });
const cw6 = CW / 6, scales = ["0.1 nm", "0.4 nm", "0.36 nm", "1 mm", "1 mm", "10 cm"];
rule(s, L0 + cw6 / 2, 4.8, cw6 * 5, "9A9A94", 0.75);
T.PREMISE.scale.forEach(([name, c], i) => {
  const cx = L0 + i * cw6;
  dg(s, `premise-${i + 1}`, cx + (cw6 - 2.25) / 2, 2.6, 2.25, 2.25 * 250 / 280, `Icon: ${name}`);
  s.addShape(pres.shapes.LINE, { x: cx + cw6 / 2, y: 4.74, w: 0, h: 0.12, line: { color: "9A9A94", width: 0.75 } });
  text(s, scales[i], cx, 4.9, cw6, 0.25, { fontSize: 10, color: C.text2, align: "center" });
  text(s, name, cx, 5.17, cw6, 0.3, { fontSize: 13, bold: true, color: C.text1, align: "center" });
  text(s, c, cx + 0.12, 5.48, cw6 - 0.24, 0.62, { fontSize: 10.5, color: C.text2, align: "center", lineSpacingMultiple: 1.05 });
});
T.PREMISE.blocks.forEach(([h, b], i) => block(s, h, b, colX("L", i), 6.5, COL, 4.2));
s.addText("02  INVERSION", { placeholder: "kickerR" });
s.addText(T.INVERSION.h2.toUpperCase(), { placeholder: "titleR" });
s.addText(T.INVERSION.sub, { placeholder: "subR" });
dg(s, "inversion", R0 + 0.6, 2.4, 13.4, 13.4 * 590 / 1500, "Diagram: extrusion printing draws material along a path; air printing injects void into a medium. Bars compare material in a solid part and an air printed part.");
T.INVERSION.blocks.forEach(([h, b], i) => block(s, h, b, colX("R", i), 8.0, COL, 2.75));

// ---------- 3 machine ----------
pres.addSection({ title: "Machine" });
s = pres.addSlide({ masterName: "SECTION_L", sectionTitle: "Machine" });
s.addText("03  MACHINE", { placeholder: "kickerL" });
s.addText(T.MACHINE.h2.toUpperCase(), { placeholder: "titleL" });
s.addText(T.MACHINE.sub, { placeholder: "subL" });
block(s, T.MACHINE.blocks[0][0], T.MACHINE.blocks[0][1], L0, 2.45, 4.4, 3.5);
block(s, T.MACHINE.blocks[1][0], T.MACHINE.blocks[1][1], L0, 6.1, 4.4, 4.6);
const px = 5.5, pw = 5.3;
dg(s, "machine-plan-big", px, 2.3, pw, pw * 800 / 1000, "Plan of the print table: six arms on risers placed around the part, two at the front corners so the front stays open; dashed lines join the arms that fire together");
s.addShape(pres.shapes.LINE, { x: px, y: 7.47, w: 0.45, h: 0, line: { color: THEME.colors.accent1, width: 1.25, dashType: "dash" } });
text(s, "arms that fire together", px + 0.55, 7.36, 2.1, 0.25, { fontSize: 10.5, color: C.text2 });
text(s, "Table 2.6 by 1.8 m", px + 2.9, 7.36, 2.4, 0.25, { fontSize: 10.5, color: C.text2 });
text(s, "INJECTOR, IN SECTION", px, 7.85, pw, 0.28, { fontSize: 11.5, bold: true, color: C.accent1, charSpacing: 1.5 });
T.MACHINE.anatomy.forEach(([n, name, c], i) => {
  const col = i < 4 ? 0 : 1, row = i < 4 ? i : i - 4;
  const x = px + col * 2.75, y = 8.25 + row * 0.62;
  s.addShape(pres.shapes.OVAL, { x, y: y + 0.02, w: 0.3, h: 0.3, fill: { color: C.background1 }, line: { color: THEME.colors.accent1, width: 1.25 } });
  text(s, n, x, y + 0.06, 0.3, 0.22, { fontSize: 10.5, bold: true, color: C.accent1, align: "center", lineSpacingMultiple: 1.0 });
  text(s, name, x + 0.42, y, 2.25, 0.25, { fontSize: 12, bold: true, color: C.text1, lineSpacingMultiple: 1.0 });
  text(s, c, x + 0.42, y + 0.25, 2.3, 0.3, { fontSize: 10.5, color: C.text2, lineSpacingMultiple: 1.0 });
});
const ih = 8.4, iw = ih * 520 / 1180;
dg(s, "injector-numbers", L1 - iw, 2.25, iw, ih, "Section through the syringe like injector, numbered: servo, barrel, plunger, pressure sensor, check valve, heater sleeve, needle");
pic(s, "detail.jpg", R0, 0.62, CW, 8.75, "Close up render: syringe needles at the top of the lattice inject air into a wet band of foam; fresh cells are orange, the drained lattice below is brown", "Render: machine detail", { sizing: { type: "cover", w: CW, h: 8.75 } });
const mf = T.MACHINE.facts;
mf.forEach(([k, v], i) => {
  const x = colX("R", i % 3), y = i < 3 ? 9.62 : 10.28;
  rule(s, x, y - 0.06, COL);
  text(s, k.toUpperCase(), x, y, COL, 0.2, { fontSize: 9.5, bold: true, color: C.text2, charSpacing: 1, lineSpacingMultiple: 1.0 });
  text(s, v, x, y + 0.2, COL, 0.42, { fontSize: 11, color: C.accent5, lineSpacingMultiple: 1.0 });
});

// ---------- 4 process ----------
pres.addSection({ title: "Process" });
s = pres.addSlide({ masterName: "SECTION_L", sectionTitle: "Process" });
s.addText("04  PROCESS", { placeholder: "kickerL" });
s.addText(T.PROCESS.h2.toUpperCase(), { placeholder: "titleL" });
s.addText(T.PROCESS.sub, { placeholder: "subL" });
T.PROCESS.steps.forEach(([name, d], i) => {
  const c = i % 3, r = Math.floor(i / 3), x = colX("L", c), y = r === 0 ? 2.35 : 6.6, iw = 3.0;
  dg(s, `step-${i + 1}`, x, y, iw, iw * 282 / 280, `Step ${i + 1}, ${name}`);
  s.addText([{ text: `${i + 1}  `, options: { color: C.accent1, bold: true } }, { text: name, options: { color: C.text1, bold: true } }],
    { x, y: y + 3.08, w: COL, h: 0.3, fontSize: 14, margin: 0, isTextBox: true });
  text(s, d, x, y + 3.42, COL - 0.6, 0.62, { fontSize: 12, color: C.text2, lineSpacingMultiple: 1.1 });
});
text(s, "THE TABLE AT WORK", R0, 0.7, 8, 0.32, { fontSize: 12, bold: true, color: C.accent1, charSpacing: 2 });
text(s, "Six moments from the animation", R0, 1.02, 14, 0.5, { fontSize: 20, color: C.text1 });
const stillCaps = ["The arms reach the first points", "First cells at the base", "The front climbs; walls drain below",
  "The opening takes shape", "The last cells near the top", "The walls drain; the lattice stands"];
for (let i = 0; i < 6; i++) {
  const c = i % 3, r = Math.floor(i / 3), x = colX("R", c), y = r === 0 ? 1.85 : 5.3;
  pic(s, `frame-${i + 1}.jpg`, x, y, COL, COL * 540 / 960, `Animation frame ${i + 1}: ${stillCaps[i]}`, `Frame ${i + 1}`);
  s.addText([{ text: `${i + 1}  `, options: { color: C.accent1, bold: true } }, { text: stillCaps[i], options: { color: C.text2 } }],
    { x, y: y + COL * 540 / 960 + 0.08, w: COL, h: 0.28, fontSize: 10.5, margin: 0, isTextBox: true });
}
text(s, T.PROCESS.gif + " The full loop is in the repository as img/air-printing.gif.", R0, 8.95, 10.2, 0.9, { fontSize: 14 });

// ---------- 5 material | lattice ----------
pres.addSection({ title: "Material and lattice" });
s = pres.addSlide({ masterName: "SECTION_LR", sectionTitle: "Material and lattice" });
s.addText("05  MATERIAL", { placeholder: "kickerL" });
s.addText(T.MATERIAL.h2.toUpperCase(), { placeholder: "titleL" });
s.addText(T.MATERIAL.sub, { placeholder: "subL" });
text(s, T.MATERIAL.body, 9.55, 0.72, 6.38, 1.6, { fontSize: 14 });
pic(s, "materials.png", L0, 2.4, CW, CW * 900 / 2400, "Render of four air printed test blocks with a corner cut away: mud, fired clay, recycled plastic and concrete", "Render: material samples");
const sampleX = JSON.parse(process.env.SAMPLE_X || "[0.177,0.395,0.609,0.818]");
T.MATERIAL.samples.forEach((n, i) => text(s, n, L0 + sampleX[i] * CW - 1.5, 7.85, 3.0, 0.3, { fontSize: 13, bold: true, color: C.text1, align: "center" }));
const hdr = T.MATERIAL.cols.map((c) => ({ text: c.toUpperCase(), options: { fontSize: 9.5, bold: true, color: C.accent1, charSpacing: 1, valign: "bottom", border: [{ type: "none" }, { type: "none" }, { type: "none" }, { type: "none" }] } }));
const trs = T.MATERIAL.rows.map((r) => r.map((c, j) => ({ text: c, options: { fontSize: 12, bold: j === 0, color: j === 0 ? C.text1 : C.accent5, valign: "middle", border: [{ type: "solid", pt: 0.75, color: RULE }, { type: "none" }, { type: "none" }, { type: "none" }] } })));
s.addTable([hdr, ...trs], { x: L0, y: 8.4, w: CW, colW: [4.1, 2.3, 2.9, 2.9, CW - 12.2], rowH: [0.36, 0.44, 0.44, 0.44, 0.44], margin: [0.03, 0.08, 0.03, 0] });
s.addText("06  LATTICE", { placeholder: "kickerR" });
s.addText(T.LATTICE.h2.toUpperCase(), { placeholder: "titleR" });
s.addText(T.LATTICE.sub, { placeholder: "subR" });
block(s, T.LATTICE.blocks[0][0], T.LATTICE.blocks[0][1], colX("R", 0), 2.45, COL, 3.3);
block(s, T.LATTICE.blocks[2][0], T.LATTICE.blocks[2][1], colX("R", 0), 5.85, COL, 1.6);
block(s, T.LATTICE.blocks[1][0], T.LATTICE.blocks[1][1], colX("R", 1), 2.45, COL, 2.6);
dg(s, "plateau-bare", colX("R", 1), 4.75, COL, COL * 330 / 980, "Plateau's laws: three walls meet at 120 degrees; four edges meet at 109.47 degrees");
text(s, "Three walls meet along an edge at 120 degrees", colX("R", 1), 6.5, 2.25, 0.62, { fontSize: 10.5, color: C.text2, align: "center", lineSpacingMultiple: 1.05 });
text(s, "Four edges meet at a node at 109.47 degrees", colX("R", 1) + 2.45, 6.5, 2.38, 0.62, { fontSize: 10.5, color: C.text2, align: "center", lineSpacingMultiple: 1.05 });
text(s, T.LATTICE.code_title.toUpperCase(), colX("R", 2), 2.45, COL, 0.3, { fontSize: 11.5, bold: true, color: C.accent1, charSpacing: 1.5 });
const codeRuns = T.LATTICE.code.map(([k, t], i, a) => ({
  text: t.replace(/<\/?b>/g, ""),
  options: { color: k === "cm" ? C.text2 : C.text1, breakLine: i < a.length - 1 },
}));
s.addShape(pres.shapes.RECTANGLE, { x: colX("R", 2), y: 2.85, w: COL, h: 4.55, fill: { color: C.background2, transparency: 55 }, line: { type: "none" } });
s.addText(codeRuns, { x: colX("R", 2) + 0.2, y: 3.0, w: COL - 0.3, h: 4.3, fontFace: "Courier New", fontSize: 11, margin: 0, valign: "top", lineSpacingMultiple: 1.12, isTextBox: true, objectName: "Pseudo code" });
// the void map as a Grasshopper canvas: native shapes, so every node and wire can be edited
text(s, "RHINO AND GRASSHOPPER: THE VOID MAP, FROM A BOUNDARY TO THE MACHINE", R0, 7.75, CW, 0.3, { fontSize: 11.5, bold: true, color: C.accent1, charSpacing: 1.5 });
const nodes = [["Boundary", "the part, as a closed volume"], ["Seed", "n void points inside"], ["Relax", "space them evenly"],
  ["Size field", "small where it carries load"], ["Sectors", "six of 60 degrees, one per arm"], ["Order", "bottom to top, core to skin"],
  ["Pulse", "air volume from cell size"], ["Score", "one program for six arms"]];
const nw = 1.62, ng = (CW - 8 * nw) / 7, ny = 8.2, nh = 0.62;
nodes.forEach(([t, c], i) => {
  const x = R0 + i * (nw + ng), acc = i >= 6;
  if (i < 7) s.addShape(pres.shapes.LINE, { x: x + nw, y: ny + nh / 2, w: ng, h: 0, line: { color: acc || i === 5 ? THEME.colors.accent1 : "9A9A94", width: 1.25 } });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: ny, w: nw, h: nh, rectRadius: 0.09, fill: { color: C.background1 }, line: { color: acc ? THEME.colors.accent1 : THEME.colors.dk1, width: 1.25 }, objectName: `node: ${t}` });
  s.addShape(pres.shapes.RECTANGLE, { x: x + 0.09, y: ny + 0.1, w: 0.16, h: nh - 0.2, fill: { color: acc ? C.accent2 : C.background2 }, line: { color: acc ? THEME.colors.accent1 : THEME.colors.dk1, width: 0.75 } });
  text(s, t, x + 0.33, ny + 0.1, nw - 0.38, 0.28, { fontSize: 12, bold: true, color: acc ? C.accent1 : C.text1, lineSpacingMultiple: 1.0, fit: "shrink" });
  text(s, String(i + 1).padStart(2, "0"), x + 0.33, ny + 0.36, 0.6, 0.2, { fontSize: 9, color: C.text2, lineSpacingMultiple: 1.0 });
  text(s, c, x, ny + nh + 0.1, nw + (i < 7 ? ng * 0.6 : 0), 0.62, { fontSize: 10.5, color: C.text2, lineSpacingMultiple: 1.05 });
});

// ---------- 6 architecture ----------
pres.addSection({ title: "Architecture" });
s = pres.addSlide({ masterName: "SECTION_R", sectionTitle: "Architecture" });
pic(s, "pavilion.jpg", 0, 0, PG, H, "Render of the Void Pavilion: a catenary vault of air printed earth blocks; cells open toward the crown and cast dappled light on the ground", "Render: Void Pavilion", { sizing: { type: "cover", w: PG, h: H } });
cap(s, "The Void Pavilion: a 6 m vault of air printed earth blocks. Light falls through the open cells at the crown.", L0, 10.95, 11, 0.3, { color: C.text1 });
s.addText("07  ARCHITECTURE", { placeholder: "kickerR" });
s.addText(T.ARCHITECTURE.h2.toUpperCase(), { placeholder: "titleR" });
s.addText(T.ARCHITECTURE.sub, { placeholder: "subR" });
block(s, T.ARCHITECTURE.blocks[0][0], T.ARCHITECTURE.blocks[0][1], colX("R", 0), 2.45, COL, 3.6);
block(s, T.ARCHITECTURE.blocks[1][0], T.ARCHITECTURE.blocks[1][1], colX("R", 0), 6.3, COL, 3.9);
dg(s, "vault", colX("R", 1), 2.3, CW - COL - GAP, (CW - COL - GAP) * 700 / 1300, "Elevation of the vault: small closed cells at the springing, where the thrust gathers, open cells at the crown");
const nx0 = colX("R", 1), nwid = (CW - COL - GAP - 2 * GAP) / 3;
T.ARCHITECTURE.numbers.forEach(([n, t], i) => {
  const x = nx0 + i * (nwid + GAP);
  rule(s, x, 8.45, nwid);
  text(s, n, x, 8.6, nwid, 0.65, { fontSize: 34, color: i === 1 ? C.accent1 : C.text1, lineSpacingMultiple: 1.0 });
  text(s, t, x, 9.32, nwid, 0.9, { fontSize: 12, color: C.text2, lineSpacingMultiple: 1.1 });
});

// ---------- 7 lineage ----------
pres.addSection({ title: "Lineage" });
s = pres.addSlide({ masterName: "SECTION_L", sectionTitle: "Lineage" });
s.addText("08  LINEAGE", { placeholder: "kickerL" });
s.addText(T.LINEAGE.h2.toUpperCase(), { placeholder: "titleL" });
s.addText(T.LINEAGE.sub, { placeholder: "subL" });
const tl = [
  ["About 2,000 years ago", "Glassblowing", T.LINEAGE.items[0][1]],
  ["1920s", "Aerated concrete", T.LINEAGE.items[1][1]],
  ["1960s", "Binishells", T.LINEAGE.items[2][1]],
  ["1960s to 2008", "Soap films and foams", T.LINEAGE.items[3][1]],
  ["2026", "Air Printing", "Six injectors print the void; the material is only what is left between the cells."],
];
const ty = 3.35, tw = CW / 5;
rule(s, L0, ty, CW, "9A9A94", 1);
tl.forEach(([when, t, d], i) => {
  const x = L0 + i * tw, last = i === tl.length - 1;
  text(s, when, x, ty - 0.55, tw - 0.2, 0.3, { fontSize: 13, bold: true, color: last ? C.accent1 : C.text2 });
  s.addShape(pres.shapes.OVAL, { x: x - 0.0, y: ty - 0.09, w: 0.18, h: 0.18, fill: { color: last ? C.accent1 : C.background1 }, line: { color: last ? THEME.colors.accent1 : THEME.colors.dk1, width: 1.25 } });
  text(s, t, x, ty + 0.3, tw - 0.3, 0.3, { fontSize: 14, bold: true, color: last ? C.accent1 : C.text1 });
  text(s, d, x, ty + 0.66, tw - 0.35, 1.8, { fontSize: 12, color: C.text2, lineSpacingMultiple: 1.12 });
});
text(s, "NEXT STEPS", L0, 6.5, 6, 0.3, { fontSize: 11.5, bold: true, color: C.accent1, charSpacing: 1.5 });
T.LINEAGE.next.forEach(([t, d], i) => {
  const x = colX("L", i);
  rule(s, x, 6.95, COL);
  text(s, String(i + 1), x, 7.1, 0.8, 0.9, { fontSize: 44, color: C.accent1, lineSpacingMultiple: 1.0 });
  text(s, t, x + 0.85, 7.25, COL - 0.85, 0.35, { fontSize: 16, bold: true, color: C.text1 });
  text(s, d, x + 0.85, 7.68, COL - 0.85, 2.5, { fontSize: 14 });
});
pic(s, "lattice.png", R0 - 0.3, 0.7, 10.0, 10.0, "Render of a released air printed earth block, 500 mm, with one corner cut away: small cells at the base, large cells at the top", "Render: lattice test block");
const cx3 = 27.35, cw3 = R1 - cx3;
text(s, "TEST BLOCK, 500 MM", cx3, 1.0, cw3, 0.3, { fontSize: 11.5, bold: true, color: C.accent1, charSpacing: 1.5 });
text(s, "A released block of earth with one corner cut away. Cells grade from small at the base, where the block carries load, to large at the top.", cx3, 1.4, cw3, 2.2, { fontSize: 14 });
text(s, "CREDITS", cx3, 6.85, cw3, 0.3, { fontSize: 11.5, bold: true, color: C.accent1, charSpacing: 1.5 });
facts(s, T.FACTS, cx3, 7.25, cw3, 1.05, 10.5, 0.62);

(async () => {
  await pres.writeFile({ fileName: OUTFILE });
  await applyTheme(OUTFILE, THEME);
  console.log("wrote", OUTFILE);
})();
