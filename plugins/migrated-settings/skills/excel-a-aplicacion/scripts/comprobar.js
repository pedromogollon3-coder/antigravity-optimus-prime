// Recalcula todo el libro con el motor de la app y lo compara contra los
// valores que dejó Excel. La meta es 0 diferencias antes de construir la app.
// Uso: node comprobar.js plano.json [ejemplos por hoja]
const fs = require('fs');
const path = require('path');
const HF = require(path.join(__dirname, '..', 'assets', 'hyperformula.full.min.js'));
const crearMotor = require('./motor.js');

const plano = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const ejemplos = +(process.argv[3] || 3);
const t0 = Date.now();
const m = crearMotor(HF, plano);
console.log(`motor listo en ${((Date.now() - t0) / 1000).toFixed(1)} s`);

const letra = (c) => { let s = ''; c++; while (c) { const k = (c - 1) % 26; s = String.fromCharCode(65 + k) + s; c = (c - k - 1) / 26; } return s; };
const normal = (v) => {
  if (v === null || v === undefined) return '';
  if (typeof v === 'boolean') return v ? 1 : 0;
  if (typeof v === 'object' && v.value !== undefined) return String(v.value);
  return v;
};
const iguales = (a, b) => {
  a = normal(a); b = normal(b);
  if (typeof a === 'number' && typeof b === 'number') return Math.abs(a - b) <= 1e-6 * Math.max(1, Math.abs(b));
  if (typeof a === 'string' && typeof b === 'string' && a.startsWith('#') && b.startsWith('#')) return true;
  return String(a) === String(b);
};
let total = 0, malos = 0, sinValor = 0;
const porHoja = {}, porFuncion = {};
for (const h of plano.hojas) {
  for (const c of h.celdas) {
    if (c.f === undefined) continue;
    // Sin "x": el archivo no trae valor para esa fórmula (no se calculó en Excel)
    if (!('x' in c)) { sinValor++; continue; }
    total++;
    const v = m.leer(h.nombre, c.r, c.c);
    if (iguales(v, c.x)) continue;
    malos++;
    porHoja[h.nombre] = (porHoja[h.nombre] || 0) + 1;
    for (const f of new Set(c.f.match(/[A-Z][A-Z0-9.]*(?=\()/g) || [])) porFuncion[f] = (porFuncion[f] || 0) + 1;
    if (porHoja[h.nombre] <= ejemplos) {
      const app = v && typeof v === 'object' ? `#${v.type} ${v.message || ''}` : v;
      console.log(`${h.nombre}!${letra(c.c)}${c.r + 1}  app=${JSON.stringify(app)}  excel=${JSON.stringify(c.x)}  ${c.f.slice(0, 180)}`);
    }
  }
}
console.log(`\nfórmulas comparadas: ${total}, distintas a Excel: ${malos}`);
if (sinValor) console.log(`AVISO: ${sinValor} fórmulas sin valor guardado por Excel no se compararon. Para una comprobación completa, guarde el libro desde Excel y vuelva a extraer.`);
if (malos) {
  console.log('por hoja:', porHoja);
  console.log('funciones en las fórmulas distintas:', Object.entries(porFuncion).sort((a, b) => b[1] - a[1]).slice(0, 15));
}
process.exitCode = malos ? 1 : 0;
