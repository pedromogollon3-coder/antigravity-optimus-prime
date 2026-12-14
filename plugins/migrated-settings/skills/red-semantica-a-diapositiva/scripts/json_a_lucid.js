// Uso: node json_a_lucid.js entrada.json salida_lucid.json
// Convierte la red semántica al formato "Standard Import" de Lucid. El resultado se pasa
// (como texto) a lucid_create_diagram_from_specification con use_assisted_layout=true y product="lucidchart".
// El layout lo hace Lucid; aquí solo importan tamaños de caja coherentes con su texto y la
// separación horizontal entre subcategorías (>=170 px) para que quepan las etiquetas de las flechas.
const fs = require("fs");
const [, , inFile, outFile] = process.argv;
if (!inFile || !outFile) { console.error("Uso: node json_a_lucid.js entrada.json salida_lucid.json"); process.exit(1); }
const data = JSON.parse(fs.readFileSync(inFile, "utf8"));

const PRIMARY = "#1E2761", SUB_FILL = "#B9CFF2", ACCENT = "#990011", ROSE_FILL = "#F7E0E3", ROSE_TEXT = "#7A1F2B";
const GRAY_FILL = "#ECECEC", GRAY_BORDER = "#9E9E9E", GRAY_TEXT = "#3A3A3A", LINE_SOFT = "#9AA5B5", GOLD = "#C9A227";
const byId = Object.fromEntries(data.nodos.map((n) => [n.id, n]));
const rels = data.relaciones;

// Alto mínimo según la regla de Lucid: 32 + 18 * líneas, con ~7 px por carácter y 16 px de margen por lado.
const fitH = (t, w) => Math.max(32 + 18 * Math.max(1, Math.ceil(t.length / Math.max(1, Math.floor((w - 32) / 7)))) + 14, 56);
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
function topo(ids, edges) {
  const indeg = Object.fromEntries(ids.map((i) => [i, 0])); edges.forEach(([, b]) => indeg[b]++);
  const out = [], left = new Set(ids);
  while (left.size) {
    const ready = [...left].filter((i) => indeg[i] === 0).sort();
    const pick = ready.length ? ready[0] : [...left].sort()[0];
    out.push(pick); left.delete(pick);
    edges.filter(([a]) => a === pick).forEach(([, b]) => indeg[b]--);
  }
  return out;
}
const box = (id, x, y, w, label, fill, stroke, textColor, strokeW, style) => ({
  id, type: "rectangle", boundingBox: { x, y, w, h: fitH(label, w) },
  text: `<p style="text-align:center">${style === "b" ? "<b>" : style === "i" ? "<i>" : ""}${esc(label)}${style === "b" ? "</b>" : style === "i" ? "</i>" : ""}</p>`,
  style: { fill: { type: "color", color: fill }, stroke: { color: stroke, width: strokeW || 1, style: "solid" }, textColor },
});
const line = (id, a, b, o) => ({
  id, lineType: "straight",
  endpoint1: { type: "shapeEndpoint", style: o.startArrow ? "arrow" : "none", shapeId: a },
  endpoint2: { type: "shapeEndpoint", style: o.arrow ? "arrow" : "none", shapeId: b },
  stroke: { color: o.color || LINE_SOFT, width: o.width || 1, style: o.dashed ? "dashed" : "solid" },
  ...(o.label ? { text: [{ text: o.label, position: 0.5, side: "top" }] } : {}),
});

const mains = data.nodos.filter((n) => n.nivel === "categoria_principal");
const shapes = [], lines = [];
let title;

if (mains.length === 1) {
  const main = mains[0]; title = data.red_semantica;
  const subs = data.nodos.filter((n) => n.nivel === "subcategoria"), subIds = subs.map((s) => s.id);
  const subEdges = rels.filter((r) => subIds.includes(r.origen) && subIds.includes(r.destino));
  const order = topo(subIds, subEdges.map((r) => [r.origen, r.destino]));
  const subW = 260, gap = 170, chipW = 240, canvasW = 1400, total = order.length * subW + (order.length - 1) * gap, x0 = (canvasW - total) / 2;
  shapes.push(box("main", (canvasW - 340) / 2, 40, 340, main.label, PRIMARY, PRIMARY, "#FFFFFF", 1, "b"));
  const mainH = shapes[0].boundingBox.h, subY = 40 + mainH + 90;
  order.forEach((sid, i) => {
    const x = x0 + i * (subW + gap), s = box("sub_" + sid, x, subY, subW, byId[sid].label, SUB_FILL, PRIMARY, PRIMARY, 1, "b");
    shapes.push(s); lines.push(line("l_main_" + sid, "sub_" + sid, "main", { width: 1.5 }));
    let y = subY + s.boundingBox.h + 70;
    rels.filter((r) => r.destino === sid && byId[r.origen] && byId[r.origen].tipo.startsWith("cita")).map((r) => byId[r.origen])
      .sort((a, b) => a.id.localeCompare(b.id)).forEach((c) => {
        const vivo = c.tipo === "cita_in_vivo";
        const chip = box("c_" + c.id, x + (subW - chipW) / 2, y, chipW, c.label, vivo ? ROSE_FILL : GRAY_FILL, vivo ? ACCENT : GRAY_BORDER, vivo ? ROSE_TEXT : GRAY_TEXT, 1, vivo ? "i" : "");
        shapes.push(chip); lines.push(line("l_" + c.id, "c_" + c.id, "sub_" + sid, {})); y += chip.boundingBox.h + 22;
      });
  });
  subEdges.forEach((r, i) => {
    const contra = r.tipo === "contradice";
    lines.push(line("rel" + i, "sub_" + r.origen, "sub_" + r.destino, { arrow: true, startArrow: false, color: contra ? ACCENT : PRIMARY, width: 2, dashed: contra, label: r.tipo }));
  });
} else {
  // Meta-red: cadena causal en fila y nodo de convergencia. Sin etiquetas en las flechas (hueco estrecho; las explica la leyenda del PPT).
  title = data.red_semantica;
  const ids = mains.map((m) => m.id);
  const causal = rels.filter((r) => r.tipo === "es causa de");
  const assoc = rels.filter((r) => r.tipo !== "es causa de"), cnt = {};
  assoc.forEach((r) => (cnt[r.destino] = (cnt[r.destino] || 0) + 1));
  const hubId = Object.keys(cnt).sort((a, b) => cnt[b] - cnt[a])[0];
  const row = topo(ids.filter((i) => i !== hubId), causal.filter((r) => r.origen !== hubId && r.destino !== hubId).map((r) => [r.origen, r.destino]));
  const w = 240, gap = 40, canvasW = 1500, x0 = (canvasW - (row.length * w + (row.length - 1) * gap)) / 2;
  row.forEach((id, i) => shapes.push(box("n_" + id, x0 + i * (w + gap), 60, w, byId[id].label, PRIMARY, PRIMARY, "#FFFFFF", 1, "b")));
  causal.filter((r) => row.includes(r.origen) && row.includes(r.destino)).forEach((r, i) => lines.push(line("cz" + i, "n_" + r.origen, "n_" + r.destino, { arrow: true, color: PRIMARY, width: 2 })));
  if (hubId) {
    shapes.push(box("n_" + hubId, (canvasW - 460) / 2, 300, 460, byId[hubId].label, PRIMARY, GOLD, "#FFFFFF", 3, "b"));
    row.forEach((id) => lines.push(line("as_" + id, "n_" + id, "n_" + hubId, { color: LINE_SOFT, width: 1.5, dashed: true })));
  }
}

fs.writeFileSync(outFile, JSON.stringify({ version: 1, pages: [{ id: "page1", title, shapes, lines }] }));
console.log("OK:", outFile, `(${shapes.length} formas, ${lines.length} líneas)`);
