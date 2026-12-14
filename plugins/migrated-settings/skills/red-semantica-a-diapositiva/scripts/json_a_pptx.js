// Uso: node json_a_pptx.js entrada.json salida.pptx [opciones.json]
// Lee una red semántica (nodos + relaciones) y genera UNA diapositiva editable.
// Modo "subred": 1 categoría principal + subcategorías + citas.
// Modo "meta": varias categorías principales (cadena causal que converge en un nodo hub).
//
// opciones.json (opcional), para encajar la red dentro de una lámina existente:
//   {"lienzo": [10, 7.5], "zona": [x, y, ancho, alto], "sinTitulo": true, "fondoBlanco": true}
//   Con "zona" la red se dibuja dentro de ese rectángulo (pulgadas), con letra algo mayor, y cada
//   forma lleva un nombre ("Red · sub 1A", "Red · cita 1A 2", "Red · relacion 1A-1B"...) para
//   trasplantarla a otra presentación y animarla por partes (ver scripts/trasplantar_red.py).
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const [, , inFile, outFile, optFile] = process.argv;
if (!inFile || !outFile) { console.error("Uso: node json_a_pptx.js entrada.json salida.pptx [opciones.json]"); process.exit(1); }
const data = JSON.parse(fs.readFileSync(inFile, "utf8"));
const OPT = optFile ? JSON.parse(fs.readFileSync(optFile, "utf8")) : {};
const srcName = require("path").basename(inFile);

const PRIMARY = "1E2761", SUB_FILL = "B9CFF2", ACCENT = "990011", ROSE_FILL = "F7E0E3", ROSE_TEXT = "7A1F2B";
const GRAY_FILL = "ECECEC", GRAY_BORDER = "9E9E9E", GRAY_TEXT = "3A3A3A", LINE_SOFT = "9AA5B5", GOLD = "C9A227";

const byId = Object.fromEntries(data.nodos.map((n) => [n.id, n]));
const rels = data.relaciones;

// Orden topológico por aristas dirigidas origen->destino (la causa va a la izquierda).
function topo(ids, edges) {
  const indeg = Object.fromEntries(ids.map((i) => [i, 0]));
  edges.forEach(([a, b]) => { indeg[b]++; });
  const out = [], left = new Set(ids);
  while (left.size) {
    const ready = [...left].filter((i) => indeg[i] === 0).sort();
    const pick = ready.length ? ready[0] : [...left].sort()[0];
    out.push(pick); left.delete(pick);
    edges.filter(([a]) => a === pick).forEach(([, b]) => { indeg[b]--; });
  }
  return out;
}

function connLine(slide, x1, y1, x2, y2, opts) {
  const x = Math.min(x1, x2), y = Math.min(y1, y2);
  const w = Math.max(Math.abs(x2 - x1), 0.001), h = Math.max(Math.abs(y2 - y1), 0.001);
  const left = x1 <= x2 ? { y: y1 } : { y: y2 }, right = x1 <= x2 ? { y: y2 } : { y: y1 };
  slide.addShape("line", Object.assign({ x, y, w, h, flipV: left.y > right.y }, opts));
}

const mains = data.nodos.filter((n) => n.nivel === "categoria_principal");
const pres = new pptxgen();
const [LW, LH] = OPT.lienzo || [13.333, 7.5];
pres.defineLayout({ name: "LIENZO", width: LW, height: LH });
pres.layout = "LIENZO";
const slide = pres.addSlide();
slide.background = { color: "FFFFFF" };
const SW = LW;
const Z = OPT.zona ? { x: OPT.zona[0], y: OPT.zona[1], w: OPT.zona[2], h: OPT.zona[3] } : null;
const F = Z ? 1.35 : 1;                                     // letra mayor cuando la red llena una lámina 4:3
const nm = (n, o) => (Z ? Object.assign({ objectName: n }, o) : o);  // nombres solo en modo zona
if (Z && OPT.fondoBlanco) {
  slide.addShape("roundRect", { x: Z.x, y: Z.y, w: Z.w, h: Z.h, rectRadius: 0.1, fill: { color: "FFFFFF" },
    line: { color: "DCE6F0", width: 0.75 }, objectName: "Red · fondo" });
}

function title(text, sub) {
  if (OPT.sinTitulo) return;
  slide.addText(text, { x: 0.5, y: 0.3, w: SW - 1.03, h: 0.45, isTextBox: true, fontFace: "Cambria", fontSize: 26, bold: true,
    color: PRIMARY, margin: 0, wrap: false, shrinkText: true });
  slide.addText(sub, { x: 0.5, y: 0.78, w: SW - 1.03, h: 0.3, isTextBox: true, fontFace: "Calibri", fontSize: 13, italic: true,
    color: "666666", margin: 0 });
}
function legend(runs) {
  if (OPT.sinTitulo) return;
  slide.addText(runs, { x: 0.5, y: 1.15, w: SW - 1, h: 0.45, isTextBox: true, fontFace: "Calibri", fontSize: 10, margin: 0, valign: "top" });
}
const sw = (c, t) => [{ text: "■ ", options: { color: c, bold: true } }, { text: t + "      ", options: { color: "444444" } }];
function footer() {
  if (OPT.sinTitulo) return;
  slide.addText("Fuente: " + srcName, { x: 0.5, y: LH - 0.28, w: 6, h: 0.25, isTextBox: true, fontFace: "Calibri", fontSize: 8, italic: true, color: "999999", margin: 0 });
}

if (mains.length === 1) {
  // ---------------- MODO SUBRED ----------------
  const main = mains[0];
  const subs = data.nodos.filter((n) => n.nivel === "subcategoria");
  const subIds = subs.map((s) => s.id);
  const subEdges = rels.filter((r) => subIds.includes(r.origen) && subIds.includes(r.destino));
  const order = topo(subIds, subEdges.map((r) => [r.origen, r.destino]));
  const citasOf = (sid) => rels.filter((r) => r.destino === sid && byId[r.origen] && byId[r.origen].tipo.startsWith("cita"))
    .map((r) => byId[r.origen]).sort((a, b) => a.id.localeCompare(b.id));
  const allCitas = order.flatMap(citasOf);
  const hasVivo = allCitas.some((c) => c.tipo === "cita_in_vivo"), hasPlain = allCitas.some((c) => c.tipo !== "cita_in_vivo");
  const hasContra = subEdges.some((r) => r.tipo === "contradice");

  title(main.label, "Red semántica: categorías, subcategorías y citas");
  let lg = [...sw(PRIMARY, "Categoría principal"), ...sw("6E93C9", "Subcategoría")];
  if (hasPlain) lg = lg.concat(sw(GRAY_BORDER, "Cita"));
  if (hasVivo) lg = lg.concat(sw(ACCENT, "Cita textual (in vivo)"));
  lg.push({ text: "—— ", options: { color: LINE_SOFT, bold: true } }, { text: "es parte de / es propiedad de      ", options: { color: "444444" } },
    { text: "→ ", options: { color: PRIMARY, bold: true } }, { text: "es causa de      ", options: { color: "444444" } });
  if (hasContra) lg.push({ text: "⇢ ", options: { color: ACCENT, bold: true } }, { text: "contradice", options: { color: "444444" } });
  legend(lg);

  const N = order.length, gap = Z ? 0.85 : 0.5, colW = Z ? (Z.w - 0.3 - (N - 1) * gap) / N : 2.5;
  const totalW = N * colW + (N - 1) * gap, cx0 = Z ? Z.x + Z.w / 2 : SW / 2, startX = cx0 - totalW / 2;
  const Main = Z ? { w: Math.min(4.2, Z.w * 0.5), h: 0.8, y: Z.y + 0.15 } : { w: 3.6, h: 0.7, y: 1.9 };
  Main.x = cx0 - Main.w / 2;
  const subY = Z ? Main.y + Main.h + 0.45 : 3.05, subH = Z ? 1.1 : 0.85, subBottom = subY + subH;
  const cols = order.map((id, i) => ({ id, label: byId[id].label, x: startX + i * (colW + gap), citas: citasOf(id) }));
  cols.forEach((c) => (c.cx = c.x + colW / 2));

  // líneas "es parte de" (detrás de las cajas)
  cols.forEach((c) => connLine(slide, c.cx, subY, cx0, Main.y + Main.h, nm("Red · parte " + c.id, { line: { color: LINE_SOFT, width: 1.25 } })));
  // columnas de citas: eje y chips
  const maxC = Math.max(1, ...cols.map((c) => c.citas.length));
  const chipGap = 0.12, chipY0 = subBottom + 0.25, chipW = Z ? colW - 0.2 : 2.3;
  const chipH = Z ? Math.min(0.85, (Z.y + Z.h - 0.12 - chipY0 - (maxC - 1) * chipGap) / maxC) : 0.6;
  cols.forEach((c) => {
    if (c.citas.length) connLine(slide, c.cx, subBottom, c.cx, chipY0 + (c.citas.length - 1) * (chipH + chipGap) + chipH,
      nm("Red · eje " + c.id, { line: { color: LINE_SOFT, width: 1 } }));
  });
  // relaciones entre columnas vecinas
  const relY = subY + subH / 2;
  for (let i = 0; i < N - 1; i++) {
    const a = cols[i], b = cols[i + 1];
    const r = subEdges.find((e) => (e.origen === a.id && e.destino === b.id) || (e.origen === b.id && e.destino === a.id));
    if (!r) continue;
    const contra = r.tipo === "contradice";
    const x1 = a.x + colW, x2 = b.x, rn = "Red · relacion " + a.id + "-" + b.id;
    connLine(slide, x1, relY, x2, relY, nm(rn, { line: contra
      ? { color: ACCENT, width: 2, dashType: "dash", beginArrowType: "triangle", endArrowType: "triangle" }
      : { color: PRIMARY, width: 2, endArrowType: "triangle" } }));
    slide.addText(contra ? "contradice" : "es causa de", nm(rn + " texto", { x: x1 - (Z ? 0.1 : 0), y: contra ? relY + 0.1 : relY - 0.34,
      w: x2 - x1 + (Z ? 0.2 : 0), h: 0.24, isTextBox: true, fontFace: "Calibri", fontSize: 8, bold: true, color: contra ? ACCENT : PRIMARY,
      align: "center", margin: 0, wrap: false, shrinkText: true }));
  }
  // nodo principal
  slide.addShape("roundRect", nm("Red · principal", { x: Main.x, y: Main.y, w: Main.w, h: Main.h, rectRadius: 0.09, fill: { color: PRIMARY },
    line: { color: PRIMARY, width: 1 }, shadow: { type: "outer", color: "1E2761", opacity: 0.35, blur: 6, offset: 2, angle: 90 } }));
  slide.addText(main.label, nm("Red · principal texto", { x: Main.x + 0.1, y: Main.y, w: Main.w - 0.2, h: Main.h, isTextBox: true,
    fontFace: "Calibri", fontSize: 15 * F, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, wrap: true }));
  // subcategorías
  cols.forEach((c) => {
    slide.addShape("roundRect", nm("Red · sub " + c.id, { x: c.x, y: subY, w: colW, h: subH, rectRadius: 0.08, fill: { color: SUB_FILL },
      line: { color: PRIMARY, width: 1.25 }, shadow: { type: "outer", color: "1E2761", opacity: 0.2, blur: 4, offset: 1.5, angle: 90 } }));
    slide.addText(c.label, nm("Red · sub " + c.id + " texto", { x: c.x + 0.1, y: subY, w: colW - 0.2, h: subH, isTextBox: true,
      fontFace: "Calibri", fontSize: 11 * F, bold: true, color: PRIMARY, align: "center", valign: "middle", margin: 0, wrap: true }));
  });
  // chips
  cols.forEach((c) => c.citas.forEach((ct, i) => {
    const vivo = ct.tipo === "cita_in_vivo", x = c.cx - chipW / 2, y = chipY0 + i * (chipH + chipGap), cn = "Red · cita " + c.id + " " + (i + 1);
    slide.addShape("roundRect", nm(cn, { x, y, w: chipW, h: chipH, rectRadius: 0.07, fill: { color: vivo ? ROSE_FILL : GRAY_FILL },
      line: { color: vivo ? ACCENT : GRAY_BORDER, width: 1 } }));
    slide.addText(ct.label, nm(cn + " texto", { x: x + 0.08, y, w: chipW - 0.16, h: chipH, isTextBox: true, fontFace: "Calibri",
      fontSize: 9.5 * F, italic: vivo, color: vivo ? ROSE_TEXT : GRAY_TEXT, align: "center", valign: "middle", margin: 0, wrap: true }));
  }));
  footer();
} else {
  // ---------------- MODO META (varias categorías principales) ----------------
  const ids = mains.map((m) => m.id);
  const causal = rels.filter((r) => r.tipo === "es causa de" && ids.includes(r.origen) && ids.includes(r.destino));
  const assoc = rels.filter((r) => r.tipo !== "es causa de");
  const count = {}; assoc.forEach((r) => { count[r.destino] = (count[r.destino] || 0) + 1; });
  const hubId = Object.keys(count).sort((a, b) => count[b] - count[a])[0] || null;
  const rowIds = topo(ids.filter((i) => i !== hubId), causal.filter((r) => r.origen !== hubId && r.destino !== hubId).map((r) => [r.origen, r.destino]));
  const assocTipo = assoc.length ? assoc[0].tipo : "está asociado con";

  title(data.red_semantica, "Relaciones causales y de asociación entre las categorías principales");
  let lg = sw(PRIMARY, "Categoría principal");
  if (hubId) lg = lg.concat(sw(GOLD, "Categoría de convergencia"));
  lg.push({ text: "→ ", options: { color: PRIMARY, bold: true } }, { text: "es causa de      ", options: { color: "444444" } });
  if (hubId) lg.push({ text: "┄┄ ", options: { color: LINE_SOFT, bold: true } }, { text: assocTipo, options: { color: "444444" } });
  legend(lg);

  const AW = Z ? Z.w - 0.3 : 12.33, AX = Z ? Z.x + 0.15 : 0.5;
  const n = rowIds.length, gap = Z ? 0.3 : 0.35, rowW = (AW - (n - 1) * gap) / n, rowY = Z ? Z.y + Z.h * 0.18 : 2.1, rowH = Z ? 1.25 : 0.95;
  const startX = AX + (AW - (n * rowW + (n - 1) * gap)) / 2;
  const boxes = rowIds.map((id, i) => ({ id, label: byId[id].label, x: startX + i * (rowW + gap) }));
  const hub = Z ? { w: Math.min(7.5, AW * 0.8), h: 0.95, y: Z.y + Z.h * 0.66 } : { w: 5.0, h: 0.9, y: 4.7 };
  hub.x = (Z ? Z.x + Z.w / 2 : SW / 2) - hub.w / 2;
  // la relación causal no se rotula entre cajas (hueco estrecho); la explica la leyenda
  for (let i = 0; i < n - 1; i++) {
    connLine(slide, boxes[i].x + rowW, rowY + rowH / 2, boxes[i + 1].x, rowY + rowH / 2,
      nm("Red · causa " + boxes[i].id + "-" + boxes[i + 1].id, { line: { color: PRIMARY, width: 2, endArrowType: "triangle" } }));
  }
  if (hubId) boxes.forEach((b) => connLine(slide, b.x + rowW / 2, rowY + rowH, hub.x + hub.w / 2, hub.y,
    nm("Red · asocia " + b.id, { line: { color: LINE_SOFT, width: 1.25, dashType: "dash" } })));
  // la palabra más larga ("Institucionalización") debe caber entera en una línea de la caja:
  // ~0,52 em por carácter en Calibri negrita
  const maxWord = Math.max(...boxes.map((b) => Math.max(...b.label.split(/\s+/).map((w) => w.length))));
  const catPt = Math.min(10 * F, Math.floor((((rowW - 0.16) * 72) / (maxWord * 0.52)) * 2) / 2);
  boxes.forEach((b) => {
    slide.addShape("roundRect", nm("Red · cat " + b.id, { x: b.x, y: rowY, w: rowW, h: rowH, rectRadius: 0.08, fill: { color: PRIMARY },
      line: { color: PRIMARY, width: 1 }, shadow: { type: "outer", color: "1E2761", opacity: 0.3, blur: 5, offset: 2, angle: 90 } }));
    slide.addText(b.label, nm("Red · cat " + b.id + " texto", { x: b.x + 0.08, y: rowY, w: rowW - 0.16, h: rowH, isTextBox: true,
      fontFace: "Calibri", fontSize: catPt, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, wrap: true }));
  });
  if (hubId) {
    slide.addShape("roundRect", nm("Red · hub " + hubId, { x: hub.x, y: hub.y, w: hub.w, h: hub.h, rectRadius: 0.1, fill: { color: PRIMARY },
      line: { color: GOLD, width: 2.5 }, shadow: { type: "outer", color: "C9A227", opacity: 0.4, blur: 8, offset: 2, angle: 90 } }));
    slide.addText(byId[hubId].label, nm("Red · hub " + hubId + " texto", { x: hub.x + 0.15, y: hub.y, w: hub.w - 0.3, h: hub.h, isTextBox: true,
      fontFace: "Calibri", fontSize: 14 * F, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, wrap: true }));
  }
  footer();
}

pres.writeFile({ fileName: outFile }).then(() => console.log("OK:", outFile));
