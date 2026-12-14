import re, json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
t = open('pdf/texto.txt', encoding='utf-8').read()
P = re.split(r'\n\n######## PAGINA (\d+)\n', t); P = {int(P[i]): P[i+1] for i in range(1, len(P), 2)}
CONT = re.compile(r'^\d(\.\d){0,2}(\.\d\d){0,3}$')
PRES = re.compile(r'^\d\.\d\d\.\d\d\.\d\d\.\d\d$')
ECON = re.compile(r'^\d\.\d\.\d\.\d\.\d\.\d\.\d\d\.\d\d\.\d$')
def parse(pages, rxs, stop_words, keep_text):
    out = []
    for n in pages:
        L = [l.strip() for l in P[n].split('\n')]
        i = 0
        while i < len(L):
            l = L[i]
            if any(r.fullmatch(l) for r in rxs):
                name = L[i+1].strip() if i+1 < len(L) else ''; j = i + 2
                PREP = (' de', ' y', ' la', ' del', ' a', ' en', ' los', ' las', ' al', ' para', ' e', ' o', ',')
                while j < len(L) and L[j] and not any(r.fullmatch(L[j]) for r in rxs) and not L[j].startswith(('FORMULARIO', '(', 'TRIMESTR'))                         and (L[j][0].islower() or name.endswith(PREP) or (L[j].split()[0] in ('Pública', 'Plazo', 'Financieras', 'Devoluciones', 'Capital', 'Valores', 'Proceso', 'Institución)', 'taller', 'Bancarias'))):
                    name += ' ' + L[j]; j += 1
                out.append([l, name]); i = j; continue
            if any(l.upper().startswith(k) for k in keep_text):
                out.append(['', l])
            if any(l.startswith(s) for s in stop_words): break
            i += 1
    return out
bal = parse(range(83, 88), [CONT], ['B A L A N C E'], ['TOTAL', 'EDIFICIOS E', 'MAQUINARIA Y', 'EQUIPOS DE', 'EQUIPOS M', 'EQUIPOS C', 'MÁQUINAS', 'SEMOVIENTES -', 'OTROS BIENES DE USO -', 'MARCAS', 'DERECHOS', 'GASTOS DE ORG', 'PAQUETES', 'ESTUDIOS', 'OTROS ACTIVOS INTANGIBLES -', 'GASTOS CAPITALIZABLES', 'IMPUTACIÓN', '(8) TOTAL'])
er = parse([78], [CONT, ECON], ['(7) Resultado', 'FORMULARIO'], ['INGRESOS CORRIENTES', 'GASTOS CORRIENTES', 'VENTA DE BIENES Y SERVICIOS DE LA ADMINISTRACIÓN'])
caja = parse([81], [PRES], ['TRIMESTRE IV'], ['SALDO', 'INGRESOS', 'DISMINUCIÓN', 'INCREMENTO', 'GASTOS', 'OTROS GASTOS', 'TOTAL GASTOS', 'VENTA NETA'])
inv = parse([75, 76], [CONT, PRES, ECON], ['FORMULARIO 0415'], ['ADQUISICIÓN', 'CONSERVACIÓN', 'GASTOS CAPITALIZABLES', 'IMPUTACIÓN'])
for nm, x in (('balance', bal), ('resultados', er), ('caja', caja), ('inversiones', inv)):
    json.dump(x, open(f'{nm}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(nm, len(x))
    for r in x[:400]: print('   ', r[0], '|', r[1][:70])
