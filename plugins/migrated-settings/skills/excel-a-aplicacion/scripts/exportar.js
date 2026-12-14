// Exporta los datos de la aplicación al libro de Excel original: toma el .xlsx
// en blanco, escribe las celdas de captura y los valores calculados, y marca el
// libro para que Excel recalcule al abrirlo. No usa librerías: lee y escribe el
// ZIP con CompressionStream/DecompressionStream del navegador (o de Node 18+).
(function (raiz, fabrica) {
  if (typeof module === 'object' && module.exports) module.exports = fabrica();
  else raiz.ExportarExcel = fabrica();
})(this, function () {
  const TABLA_CRC = (() => {
    const t = new Uint32Array(256);
    for (let n = 0; n < 256; n++) {
      let c = n;
      for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
      t[n] = c >>> 0;
    }
    return t;
  })();
  const crc32 = (datos) => {
    let c = 0xffffffff;
    for (let i = 0; i < datos.length; i++) c = TABLA_CRC[(c ^ datos[i]) & 0xff] ^ (c >>> 8);
    return (c ^ 0xffffffff) >>> 0;
  };
  const pasar = async (datos, flujo) => new Uint8Array(await new Response(new Blob([datos]).stream().pipeThrough(flujo)).arrayBuffer());

  function leerZip(buf) {
    const dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
    let fin = buf.length - 22;
    while (fin >= 0 && dv.getUint32(fin, true) !== 0x06054b50) fin--;
    if (fin < 0) throw new Error('El archivo base no es un .xlsx válido');
    const n = dv.getUint16(fin + 10, true);
    let p = dv.getUint32(fin + 16, true);
    const entradas = [];
    const dec = new TextDecoder();
    for (let i = 0; i < n; i++) {
      const metodo = dv.getUint16(p + 10, true);
      const crc = dv.getUint32(p + 16, true);
      const tamComp = dv.getUint32(p + 20, true);
      const tam = dv.getUint32(p + 24, true);
      const lNombre = dv.getUint16(p + 28, true), lExtra = dv.getUint16(p + 30, true), lCom = dv.getUint16(p + 32, true);
      const local = dv.getUint32(p + 42, true);
      const nombre = dec.decode(buf.subarray(p + 46, p + 46 + lNombre));
      const ini = local + 30 + dv.getUint16(local + 26, true) + dv.getUint16(local + 28, true);
      entradas.push({ nombre, metodo, crc, tam, comp: buf.subarray(ini, ini + tamComp) });
      p += 46 + lNombre + lExtra + lCom;
    }
    return entradas;
  }

  async function texto(e) {
    const crudo = e.metodo === 0 ? e.comp : await pasar(e.comp, new DecompressionStream('deflate-raw'));
    return new TextDecoder().decode(crudo);
  }

  async function escribirZip(entradas) {
    const enc = new TextEncoder();
    const partes = [], central = [];
    let pos = 0;
    for (const e of entradas) {
      if (e.nuevo !== undefined) {
        const crudo = enc.encode(e.nuevo);
        e.crc = crc32(crudo);
        e.tam = crudo.length;
        e.comp = await pasar(crudo, new CompressionStream('deflate-raw'));
        e.metodo = 8;
      }
      const nombre = enc.encode(e.nombre);
      const cab = new DataView(new ArrayBuffer(30));
      cab.setUint32(0, 0x04034b50, true); cab.setUint16(4, 20, true); cab.setUint16(6, 0x0800, true);
      cab.setUint16(8, e.metodo, true); cab.setUint32(14, e.crc, true);
      cab.setUint32(18, e.comp.length, true); cab.setUint32(22, e.tam, true); cab.setUint16(26, nombre.length, true);
      const cd = new DataView(new ArrayBuffer(46));
      cd.setUint32(0, 0x02014b50, true); cd.setUint16(4, 20, true); cd.setUint16(6, 20, true); cd.setUint16(8, 0x0800, true);
      cd.setUint16(10, e.metodo, true); cd.setUint32(16, e.crc, true); cd.setUint32(20, e.comp.length, true);
      cd.setUint32(24, e.tam, true); cd.setUint16(28, nombre.length, true); cd.setUint32(42, pos, true);
      partes.push(new Uint8Array(cab.buffer), nombre, e.comp);
      central.push(new Uint8Array(cd.buffer), nombre);
      pos += 30 + nombre.length + e.comp.length;
    }
    const tamCentral = central.reduce((s, x) => s + x.length, 0);
    const eocd = new DataView(new ArrayBuffer(22));
    eocd.setUint32(0, 0x06054b50, true); eocd.setUint16(8, entradas.length, true); eocd.setUint16(10, entradas.length, true);
    eocd.setUint32(12, tamCentral, true); eocd.setUint32(16, pos, true);
    return new Blob([...partes, ...central, new Uint8Array(eocd.buffer)], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
  }

  const letras = (c) => { let s = ''; c++; while (c) { const m = (c - 1) % 26; s = String.fromCharCode(65 + m) + s; c = (c - m - 1) / 26; } return s; };
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

  // celdas: { hoja: Map("A1" -> {v, f?}) } donde f indica celda con fórmula
  const colDe = (ref) => [...ref.match(/^[A-Z]+/)[0]].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
  const celdaNueva = (ref, v) => {
    if (v === null || v === undefined || v === '') return '';
    if (typeof v === 'number') return `<c r="${ref}"><v>${v}</v></c>`;
    return `<c r="${ref}" t="inlineStr"><is><t xml:space="preserve">${esc(v)}</t></is></c>`;
  };
  // Agrega celdas de captura que el archivo base no trae (Excel omite celdas vacías sin formato)
  function insertarFaltantes(xml, faltantes) {
    const porFila = new Map();
    for (const [ref, d] of faltantes) {
      if (d.f || d.v === null || d.v === undefined || d.v === '') continue;
      const r = +ref.match(/\d+$/)[0];
      if (!porFila.has(r)) porFila.set(r, []);
      porFila.get(r).push([ref, d.v]);
    }
    let insertadas = 0;
    for (const [r, lista] of [...porFila].sort((a, b) => a[0] - b[0])) {
      lista.sort((a, b) => colDe(a[0]) - colDe(b[0]));
      const reFila = new RegExp(`<row r="${r}"([^>]*?)(/>|>([\\s\\S]*?)</row>)`);
      const m = reFila.exec(xml);
      if (m) {
        const celdasFila = (m[3] || '').match(/<c r="[A-Z]+\d+"[^>]*?(?:\/>|>[\s\S]*?<\/c>)/g) || [];
        const todas = celdasFila.concat(lista.map(([ref, v]) => celdaNueva(ref, v)))
          .sort((a, b) => colDe(a.match(/r="([A-Z]+)/)[1]) - colDe(b.match(/r="([A-Z]+)/)[1]));
        const attrs = m[1].replace(/\s+spans="[^"]*"/, '');
        xml = xml.slice(0, m.index) + `<row r="${r}"${attrs}>${todas.join('')}</row>` + xml.slice(m.index + m[0].length);
      } else {
        const nueva = `<row r="${r}">${lista.map(([ref, v]) => celdaNueva(ref, v)).join('')}</row>`;
        // Antes de la primera fila con número mayor, o al final de sheetData
        let pos = -1;
        for (const f of xml.matchAll(/<row r="(\d+)"/g)) if (+f[1] > r) { pos = f.index; break; }
        if (pos < 0) {
          if (xml.includes('</sheetData>')) pos = xml.indexOf('</sheetData>');
          else { xml = xml.replace('<sheetData/>', '<sheetData></sheetData>'); pos = xml.indexOf('</sheetData>'); }
        }
        xml = xml.slice(0, pos) + nueva + xml.slice(pos);
      }
      insertadas += lista.length;
    }
    return { xml, insertadas };
  }

  function parchearHoja(xml, celdas) {
    let tocadas = 0;
    const vistas = new Set();
    let salida = xml.replace(/<c r="([A-Z]+\d+)"([^>]*?)(\/>|>([\s\S]*?)<\/c>)/g, (todo, ref, attrs, _cierre, dentro) => {
      const d = celdas.get(ref);
      if (!d) return todo;
      tocadas++;
      vistas.add(ref);
      const base = attrs.replace(/\s+t="[^"]*"/, '');
      const v = d.v;
      if (d.f) {
        const f = (dentro || '').match(/<f[^>]*\/>|<f[^>]*>[\s\S]*?<\/f>/);
        const ft = f ? f[0] : '';
        if (v === null || v === undefined || v === '') return `<c r="${ref}"${base} t="str">${ft}<v></v></c>`;
        if (typeof v === 'number') return `<c r="${ref}"${base}>${ft}<v>${v}</v></c>`;
        if (typeof v === 'boolean') return `<c r="${ref}"${base} t="b">${ft}<v>${v ? 1 : 0}</v></c>`;
        if (String(v).startsWith('#')) return `<c r="${ref}"${base} t="e">${ft}<v>${esc(v)}</v></c>`;
        return `<c r="${ref}"${base} t="str">${ft}<v>${esc(v)}</v></c>`;
      }
      if (v === null || v === undefined || v === '') return `<c r="${ref}"${base}/>`;
      if (typeof v === 'number') return `<c r="${ref}"${base}><v>${v}</v></c>`;
      return `<c r="${ref}"${base} t="inlineStr"><is><t xml:space="preserve">${esc(v)}</t></is></c>`;
    });
    const faltantes = [...celdas].filter(([ref]) => !vistas.has(ref));
    const { xml: conNuevas, insertadas } = insertarFaltantes(salida, faltantes);
    return { xml: conNuevas, tocadas: tocadas + insertadas, sinLugar: faltantes.filter(([, d]) => d.f).length };
  }

  // base: Uint8Array del .xlsx en blanco; datos: { hoja: [[r, c, valor, esFormula], ...] }
  async function exportar(base, datos) {
    const entradas = leerZip(base);
    const porNombre = Object.fromEntries(entradas.map((e) => [e.nombre, e]));
    const libro = await texto(porNombre['xl/workbook.xml']);
    const rels = await texto(porNombre['xl/_rels/workbook.xml.rels']);
    const destino = {};
    for (const m of rels.matchAll(/<Relationship\b[^>]*>/g)) {
      const id = m[0].match(/Id="([^"]+)"/), t = m[0].match(/Target="([^"]+)"/);
      if (id && t) destino[id[1]] = t[1].replace(/^\/?(xl\/)?/, 'xl/');
    }
    const rutaHoja = {};
    for (const m of libro.matchAll(/<sheet\b[^>]*>/g)) {
      const nom = m[0].match(/name="([^"]+)"/), id = m[0].match(/r:id="([^"]+)"/);
      const desc = (s) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&amp;/g, '&');
      if (nom && id) rutaHoja[desc(nom[1])] = destino[id[1]];
    }
    // faltan = fórmulas que no se encontraron en el archivo base (no debería pasar)
    let faltan = 0;
    for (const [hoja, lista] of Object.entries(datos)) {
      const e = porNombre[rutaHoja[hoja]];
      if (!e) { faltan += lista.length; continue; }
      const mapa = new Map(lista.map(([r, c, v, f]) => [letras(c) + (r + 1), { v, f }]));
      const { xml, sinLugar } = parchearHoja(await texto(e), mapa);
      faltan += sinLugar;
      e.nuevo = xml;
    }
    // Que Excel recalcule todo al abrir
    let wb = libro.replace(/<calcPr\b[^>]*\/>/, '');
    const calc = '<calcPr calcId="191029" fullCalcOnLoad="1"/>';
    wb = wb.includes('</definedNames>') ? wb.replace('</definedNames>', '</definedNames>' + calc) : wb.replace('</sheets>', '</sheets>' + calc);
    porNombre['xl/workbook.xml'].nuevo = wb;
    return { blob: await escribirZip(entradas), faltan };
  }

  return { exportar, letras };
});
