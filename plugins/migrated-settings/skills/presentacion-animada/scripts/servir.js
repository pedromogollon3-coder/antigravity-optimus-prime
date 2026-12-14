// Servidor estatico minimo para probar la presentacion (entrega cada archivo completo de una vez)
const http = require('http'), fs = require('fs'), path = require('path');
const raiz = process.argv[2], puerto = +process.argv[3];
const tipos = {'.html': 'text/html; charset=utf-8', '.png': 'image/png', '.js': 'text/javascript', '.css': 'text/css'};
http.createServer((req, res) => {
  const f = path.join(raiz, decodeURIComponent(req.url.split('?')[0].split('#')[0]));
  fs.readFile(f, (e, d) => {
    if (e) { res.writeHead(404); return res.end(); }
    res.writeHead(200, {'Content-Type': tipos[path.extname(f)] || 'application/octet-stream', 'Content-Length': d.length, 'Cache-Control': 'no-store'});
    res.end(d);
  });
}).listen(puerto, '127.0.0.1', () => console.log('listo ' + puerto));
