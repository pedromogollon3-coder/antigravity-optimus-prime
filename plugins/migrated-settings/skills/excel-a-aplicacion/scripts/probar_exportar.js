// Prueba la exportación sin abrir la app: escribe la captura del plano y los
// valores calculados por el motor sobre el .xlsx base.
// Uso: node probar_exportar.js plano.json base.xlsx salida.xlsx
const fs = require('fs');
const path = require('path');
const HF = require(path.join(__dirname, '..', 'assets', 'hyperformula.full.min.js'));
const crearMotor = require('./motor.js');
const { exportar } = require('./exportar.js');

(async () => {
  const [rutaPlano, rutaBase, salida] = process.argv.slice(2);
  const plano = JSON.parse(fs.readFileSync(rutaPlano, 'utf8'));
  const m = crearMotor(HF, plano);
  const datos = {};
  for (const h of plano.hojas) {
    const lista = [];
    for (const c of h.celdas) {
      if (c.in) lista.push([c.r, c.c, c.v === undefined ? null : c.v, false]);
      else if (c.f !== undefined) {
        let v = m.leer(h.nombre, c.r, c.c);
        if (v && typeof v === 'object') v = v.value;
        lista.push([c.r, c.c, v, true]);
      }
    }
    datos[h.nombre] = lista;
  }
  const { blob, faltan } = await exportar(new Uint8Array(fs.readFileSync(rutaBase)), datos);
  fs.writeFileSync(salida, Buffer.from(await blob.arrayBuffer()));
  console.log(`${salida}: ${blob.size} bytes; fórmulas que no estaban en el .xlsx base: ${faltan}`);
})();
