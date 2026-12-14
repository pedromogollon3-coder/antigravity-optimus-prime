// Motor de cálculo de la aplicación: carga el plano del libro en HyperFormula
// (las fórmulas de Excel se ejecutan tal cual) y agrega lo que le falta.
// Sirve igual en el navegador (window.Motor) y en Node (require).
(function (raiz, fabrica) {
  if (typeof module === 'object' && module.exports) module.exports = fabrica;
  else raiz.Motor = fabrica;
})(this, function crearMotor(HF, plano) {
  const { HyperFormula, FunctionPlugin, FunctionArgumentType, CellError, ErrorType, EmptyValue } = HF;

  // LOOKUP vectorial (HyperFormula no lo trae). Devuelve el último valor numérico
  // <= clave, que es lo que hace Excel en datos ordenados y en el truco
  // LOOKUP(2,1/(condición),resultado) para hallar la última coincidencia.
  class PluginLookup extends FunctionPlugin {
    lookup(ast, estado) {
      return this.runFunction(ast.args, estado, this.metadata('LOOKUP'), (clave, busqueda, resultado) => {
        const vb = busqueda.valuesFromTopLeftCorner();
        const vr = (resultado || busqueda).valuesFromTopLeftCorner();
        let pos = -1;
        for (let i = 0; i < vb.length; i++) {
          const v = vb[i];
          if (typeof v === 'number' && typeof clave === 'number' && v <= clave) pos = i;
          else if (typeof v === 'string' && typeof clave === 'string' && v.toUpperCase() <= clave.toUpperCase()) pos = i;
        }
        if (pos < 0 || pos >= vr.length) return new CellError(ErrorType.NA);
        return vr[pos] === EmptyValue ? 0 : vr[pos];
      });
    }
  }
  PluginLookup.implementedFunctions = {
    LOOKUP: {
      method: 'lookup',
      parameters: [
        { argumentType: FunctionArgumentType.NOERROR },
        { argumentType: FunctionArgumentType.RANGE },
        { argumentType: FunctionArgumentType.RANGE, optionalArg: true },
      ],
    },
  };
  if (!HyperFormula.getRegisteredFunctionNames('enGB').includes('LOOKUP')) {
    HyperFormula.registerFunctionPlugin(PluginLookup, { enGB: { LOOKUP: 'LOOKUP' } });
  }

  // COUNTIF con una lista de criterios (Excel devuelve un conteo por criterio,
  // HyperFormula no). Se usa en SUMPRODUCT((X<>"")*(COUNTIF(rango,X)=0)).
  // Compara por igualdad exacta sin distinguir mayúsculas.
  class PluginContarVector extends FunctionPlugin {
    countifvec(ast, estado) {
      return this.runFunction(ast.args, estado, this.metadata('COUNTIFVEC'), (rango, criterios) => {
        const conteo = new Map();
        for (const v of rango.valuesFromTopLeftCorner()) {
          if (v === EmptyValue || v instanceof CellError) continue;
          const k = typeof v === 'string' ? 's' + v.toUpperCase() : 'n' + v;
          conteo.set(k, (conteo.get(k) || 0) + 1);
        }
        return HF.SimpleRangeValue.onlyValues(criterios.rawData().map((fila) => fila.map((v) => {
          if (v === EmptyValue) return 0;
          return conteo.get(typeof v === 'string' ? 's' + v.toUpperCase() : 'n' + v) || 0;
        })));
      });
    }
    countifvecTamano(ast, estado) {
      return ast.args.length === 2 ? this.arraySizeForAst(ast.args[1], estado) : HF.ArraySize.error();
    }
  }
  PluginContarVector.implementedFunctions = {
    COUNTIFVEC: {
      method: 'countifvec',
      arraySizeMethod: 'countifvecTamano',
      parameters: [{ argumentType: FunctionArgumentType.RANGE }, { argumentType: FunctionArgumentType.RANGE }],
    },
  };
  if (!HyperFormula.getRegisteredFunctionNames('enGB').includes('COUNTIFVEC')) {
    HyperFormula.registerFunctionPlugin(PluginContarVector, { enGB: { COUNTIFVEC: 'COUNTIFVEC' } });
  }
  // Otras funciones de Excel que HyperFormula 2.7 no trae.
  // FIXED usa los separadores del Excel en español (1.234,50), como el de Pedro;
  // en un libro hecho en Excel en inglés, cambiar SEP_MILES y SEP_DECIMAL.
  const SEP_MILES = (plano.separadores || '.,')[0], SEP_DECIMAL = (plano.separadores || '.,')[1];
  const plano1 = (v) => (v instanceof HF.SimpleRangeValue ? v.valuesFromTopLeftCorner() : [v]);
  const comoTexto = (v) => (v === EmptyValue || v === null || v === undefined ? '' : typeof v === 'boolean' ? (v ? 'TRUE' : 'FALSE') : String(v));
  class PluginVarias extends FunctionPlugin {
    n(ast, estado) {
      return this.runFunction(ast.args, estado, this.metadata('N'), (v) => {
        const x = plano1(v)[0];
        return typeof x === 'number' ? x : typeof x === 'boolean' ? (x ? 1 : 0) : x instanceof CellError ? x : 0;
      });
    }
    fixed(ast, estado) {
      return this.runFunction(ast.args, estado, this.metadata('FIXED'), (num, dec, sinMiles) => {
        const d = Math.trunc(dec);
        const fact = Math.pow(10, d);
        const r = Math.round(Math.abs(num) * fact) / fact * Math.sign(num);
        let [ent, frac] = Math.abs(r).toFixed(Math.max(d, 0)).split('.');
        if (!sinMiles) ent = ent.replace(/\B(?=(\d{3})+(?!\d))/g, SEP_MILES);
        return (r < 0 ? '-' : '') + ent + (frac ? SEP_DECIMAL + frac : '');
      });
    }
    concat(ast, estado) {
      return this.runFunction(ast.args, estado, this.metadata('CONCAT'), (...args) =>
        args.flatMap(plano1).map(comoTexto).join(''));
    }
    textjoin(ast, estado) {
      return this.runFunction(ast.args, estado, this.metadata('TEXTJOIN'), (sep, ignorar, ...args) =>
        args.flatMap(plano1).map(comoTexto).filter((t) => !(ignorar && t === '')).join(comoTexto(sep)));
    }
  }
  PluginVarias.implementedFunctions = {
    N: { method: 'n', parameters: [{ argumentType: FunctionArgumentType.ANY }] },
    FIXED: { method: 'fixed', parameters: [
      { argumentType: FunctionArgumentType.NUMBER },
      { argumentType: FunctionArgumentType.NUMBER, defaultValue: 2 },
      { argumentType: FunctionArgumentType.BOOLEAN, defaultValue: false }] },
    CONCAT: { method: 'concat', parameters: [{ argumentType: FunctionArgumentType.ANY }], repeatLastArgs: 1 },
    TEXTJOIN: { method: 'textjoin', parameters: [
      { argumentType: FunctionArgumentType.STRING }, { argumentType: FunctionArgumentType.BOOLEAN },
      { argumentType: FunctionArgumentType.ANY }], repeatLastArgs: 1 },
  };
  const registradas = HyperFormula.getRegisteredFunctionNames('enGB');
  const faltantes = Object.keys(PluginVarias.implementedFunctions).filter((f) => !registradas.includes(f));
  if (faltantes.length) {
    for (const f of Object.keys(PluginVarias.implementedFunctions)) if (!faltantes.includes(f)) delete PluginVarias.implementedFunctions[f];
    HyperFormula.registerFunctionPlugin(PluginVarias, { enGB: Object.fromEntries(faltantes.map((f) => [f, f])) });
  }

  // SUMIFS/COUNTIFS/SUMIF/COUNTIF con criterio "" (vacío). En Excel ese criterio
  // cuenta las celdas en blanco Y las que tienen una fórmula que devuelve "";
  // HyperFormula solo cuenta las en blanco. Esas fórmulas pasan a versiones "X"
  // con la regla de criterios de Excel (operadores, comodines, sin mayúsculas).
  const comodin = (t) => new RegExp('^' + t.replace(/[.+^${}()|[\]\\]/g, '\\$&').replace(/~\*/g, '\u0001').replace(/~\?/g, '\u0002')
    .replace(/\*/g, '.*').replace(/\?/g, '.').replace(/\u0001/g, '\\*').replace(/\u0002/g, '\\?') + '$', 'i');
  function criterio(c) {
    if (typeof c === 'number' || typeof c === 'boolean') return (v) => v === c;
    if (c === EmptyValue || c === null || c === undefined) c = '';
    c = String(c);
    if (c === '') return (v) => v === EmptyValue || v === '';
    const m = /^(<=|>=|<>|<|>|=)?(.*)$/s.exec(c);
    const op = m[1] || '=', resto = m[2];
    const num = resto.trim() !== '' && !isNaN(Number(resto)) ? Number(resto) : null;
    if (resto === '') {
      if (op === '=') return (v) => v === EmptyValue;
      if (op === '<>') return (v) => v !== EmptyValue;
    }
    if (num !== null) {
      const cmp = { '=': (a) => a === num, '<>': (a) => a !== num, '<': (a) => a < num, '>': (a) => a > num, '<=': (a) => a <= num, '>=': (a) => a >= num }[op];
      return (v) => (typeof v === 'number' ? cmp(v) : op === '<>');
    }
    if (op === '=' || op === '<>') {
      const re = comodin(resto);
      return op === '=' ? (v) => typeof v === 'string' && re.test(v) : (v) => !(typeof v === 'string' && re.test(v));
    }
    const r = resto.toUpperCase();
    const cmp = { '<': (a) => a < r, '>': (a) => a > r, '<=': (a) => a <= r, '>=': (a) => a >= r }[op];
    return (v) => typeof v === 'string' && cmp(v.toUpperCase());
  }
  function filasQueCumplen(pares) {
    const listas = pares.map(([rango, c]) => [rango.valuesFromTopLeftCorner(), criterio(c)]);
    const n = listas[0][0].length;
    const ok = [];
    for (let i = 0; i < n; i++) if (listas.every(([vals, f]) => i < vals.length && f(vals[i]))) ok.push(i);
    return ok;
  }
  const sumar = (vals, filas) => filas.reduce((s, i) => s + (typeof vals[i] === 'number' ? vals[i] : 0), 0);
  class PluginCriterios extends FunctionPlugin {
    sumifsx(ast, estado) {
      return this.runFunction(ast.args, estado, this.metadata('SUMIFSX'), (suma, ...resto) => {
        const pares = []; for (let i = 0; i < resto.length; i += 2) pares.push([resto[i], resto[i + 1]]);
        return sumar(suma.valuesFromTopLeftCorner(), filasQueCumplen(pares));
      });
    }
    countifsx(ast, estado) {
      return this.runFunction(ast.args, estado, this.metadata('COUNTIFSX'), (...resto) => {
        const pares = []; for (let i = 0; i < resto.length; i += 2) pares.push([resto[i], resto[i + 1]]);
        return filasQueCumplen(pares).length;
      });
    }
    sumifx(ast, estado) {
      return this.runFunction(ast.args, estado, this.metadata('SUMIFX'), (rango, c, suma) =>
        sumar((suma || rango).valuesFromTopLeftCorner(), filasQueCumplen([[rango, c]])));
    }
    countifx(ast, estado) {
      return this.runFunction(ast.args, estado, this.metadata('COUNTIFX'), (rango, c) => filasQueCumplen([[rango, c]]).length);
    }
  }
  const R_ = { argumentType: FunctionArgumentType.RANGE }, A_ = { argumentType: FunctionArgumentType.NOERROR };
  PluginCriterios.implementedFunctions = {
    SUMIFSX: { method: 'sumifsx', parameters: [R_, R_, A_], repeatLastArgs: 2 },
    COUNTIFSX: { method: 'countifsx', parameters: [R_, A_], repeatLastArgs: 2 },
    SUMIFX: { method: 'sumifx', parameters: [R_, A_, { argumentType: FunctionArgumentType.RANGE, optionalArg: true }] },
    COUNTIFX: { method: 'countifx', parameters: [R_, A_] },
  };
  if (!HyperFormula.getRegisteredFunctionNames('enGB').includes('SUMIFSX')) {
    HyperFormula.registerFunctionPlugin(PluginCriterios, { enGB: { SUMIFSX: 'SUMIFSX', COUNTIFSX: 'COUNTIFSX', SUMIFX: 'SUMIFX', COUNTIFX: 'COUNTIFX' } });
  }
  // Argumentos de primer nivel de la llamada que abre en f[pos] (el paréntesis)
  function argumentos(f, pos) {
    const args = []; let prof = 0, ini = pos + 1;
    for (let i = pos + 1; i < f.length; i++) {
      const ch = f[i];
      if (ch === '"') { i = f.indexOf('"', i + 1); while (f[i + 1] === '"') i = f.indexOf('"', i + 2); continue; }
      if (ch === '(' || ch === '{') prof++;
      else if (ch === ')' || ch === '}') { if (prof === 0) { args.push(f.slice(ini, i).trim()); return { args, fin: i }; } prof--; }
      else if (ch === ',' && prof === 0) { args.push(f.slice(ini, i).trim()); ini = i + 1; }
    }
    return { args, fin: f.length };
  }
  const criterioVacio = (f) => !f.includes('""') ? f : f.replace(/(^|[^A-Z0-9_.])(SUMIFS|COUNTIFS|SUMIF|COUNTIF)\(/g, (m, antes, fn, pos) => {
    const { args } = argumentos(f, pos + m.length - 1);
    const criterios = { SUMIFS: args.filter((_, i) => i >= 2 && i % 2 === 0), COUNTIFS: args.filter((_, i) => i % 2 === 1), SUMIF: [args[1]], COUNTIF: [args[1]] }[fn];
    return criterios.includes('""') ? antes + fn + 'X(' : m;
  });

  // Cambia COUNTIF(rango, A1:A9) por COUNTIFVEC(...) cuando el criterio es un rango.
  const contarVector = (f) => f.replace(/COUNTIF\(/g, (m, pos) => {
    let prof = 0, coma = -1;
    for (let i = pos + 8; i < f.length; i++) {
      const ch = f[i];
      if (ch === '"') { i = f.indexOf('"', i + 1); continue; }
      if (ch === '(') prof++;
      else if (ch === ')') { if (prof === 0) return coma > 0 && /:/.test(f.slice(coma, i)) ? 'COUNTIFVEC(' : m; prof--; }
      else if (ch === ',' && prof === 0) coma = i;
    }
    return m;
  });

  // Los nombres definidos se sustituyen por su referencia dentro de cada fórmula:
  // HyperFormula no sigue las dependencias de un nombre que apunta a un rango.
  // TRUE y FALSE sueltos pasan a TRUE() y FALSE(), que es como los reconoce.
  const sustitutos = Object.assign({ TRUE: 'TRUE()', FALSE: 'FALSE()' }, plano.nombres);
  // También se quitan los prefijos _xlfn. / _xlws. que Excel pone a las funciones nuevas.
  const escapar = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const claves = Object.keys(sustitutos).sort((a, b) => b.length - a.length).map(escapar);
  const reNombre = new RegExp('(^|[^A-Za-z0-9_.!$\'])(' + claves.join('|') + ')(?![A-Za-z0-9_.(])', 'g');
  const sinNombres = (f) => f.split('"').map((trozo, i) =>
    i % 2 ? trozo : trozo.replace(/_xl(fn|ws)\./g, '').replace(reNombre, (_, antes, n) => antes + sustitutos[n])).join('"');

  // Un texto se guarda con apóstrofo para que HyperFormula no lo convierta en
  // número o fecha (códigos como "01" o "4.01.01.01.00" deben seguir siendo texto).
  const texto = (v) => (typeof v === 'string' ? "'" + v : v);

  const hojas = {};
  for (const h of plano.hojas) {
    const datos = Array.from({ length: h.filas }, () => new Array(h.columnas).fill(null));
    for (const c of h.celdas) {
      if (c.f !== undefined) datos[c.r][c.c] = contarVector(criterioVacio(sinNombres(c.f)));
      else if (c.v !== undefined) datos[c.r][c.c] = texto(c.v);
    }
    hojas[h.nombre] = datos;
  }
  const hf = HyperFormula.buildFromSheets(hojas, {
    licenseKey: 'gpl-v3',
    useArrayArithmetic: true,
    smartRounding: false,
    precisionRounding: 15,
    caseSensitive: false,
    accentSensitive: true,
    evaluateNullToZero: true,
  });

  const idHoja = {};
  for (const h of plano.hojas) idHoja[h.nombre] = hf.getSheetId(h.nombre);
  return {
    hf,
    leer: (hoja, r, c) => hf.getCellValue({ sheet: idHoja[hoja], row: r, col: c }),
    escribir: (hoja, r, c, v) => hf.setCellContents({ sheet: idHoja[hoja], row: r, col: c }, [[texto(v)]]),
    lote: (fn) => hf.batch(fn),
    idHoja,
  };
});
