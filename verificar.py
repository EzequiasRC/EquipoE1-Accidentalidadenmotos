"""Control local del corte de Medellín. Python 3.10+ y openpyxl."""
import csv, sys
from pathlib import Path
from collections import Counter
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from openpyxl import load_workbook

def control(nombre, esperado, observado):
    print('OK' if esperado == observado else 'FALLA', nombre, 'esperado', esperado, 'observado', observado)
    if esperado != observado:
        raise SystemExit(1)

archivo = Path(sys.argv[1] if len(sys.argv)>1 else 'AÑOS 2019 Y 2020.xlsx')
hoja = load_workbook(archivo, read_only=True, data_only=True).worksheets[0]
filas = iter(hoja.values)
print(next(filas))
datos = [r for r in filas if any(r)]
anios = (2019,2020)
control('filas de Excel por año', [35001,26271], [sum(r[1]==y for r in datos) for y in anios])
unicos=set(datos)
control('radicados vacíos',0,sum(not r[0] for r in datos))
control('filas distintas por radicado sin conflictos',len(unicos),len({r[0] for r in unicos}))
n,f,h=Counter(),Counter(),Counter()
for i,y,d,t,c,g,a,z,v in unicos:
    z=str(z or 'ZONA DESCONOCIDA').strip().upper()
    n[y,z]+=1
    f[y,z]+=str(g).strip().upper()=='MUERTO'
    h[y,z,t.hour]+=1
zonas={z for y,z in n}
tot=[sum(n[y,z] for z in zonas) for y in anios]
fat=[sum(f[y,z] for z in zonas) for y in anios]
control('casos', [26804,20150],tot)
control('fatales',[102,112],fat)
control('comunas 4 y 9 de 2020',[1223,1002],[n[2020,'COMUNA 4'],n[2020,'COMUNA 9']])
for y in anios:
    print(y,'meses',len({r[2].month for r in unicos if r[1]==y}),'pico',max((sum(h[y,z,k] for z in zonas),k) for k in range(24)))
def pct(a,b):
    return (Decimal(100*a)/b).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP) if b else ''
with open('comparativo_siniestros_2019_2020_final_v2.csv',encoding='utf-8-sig') as src:
    lector=csv.reader(src)
    campos=next(lector)
    salida=list(lector)
control('filas del CSV',43,len(salida))
control('zonas faltantes o adicionales',set(),zonas.symmetric_difference(r[0] for r in salida))
errores=[]
for fila in salida:
    z=fila[0]
    a,b=[n[y,z] for y in anios]
    esperado=[z,a,b,b-a,pct(b-a,a)]
    series=[]
    for j,y in enumerate(anios):
        k=n[y,z]
        m=f[y,z]
        pico=max(h[y,z,u] for u in range(24))
        horas=' / '.join(f'{u:02}:00' for u in range(24) if pico and h[y,z,u]==pico)
        series.append([pct(k,tot[j]),m,pct(m,fat[j]),pct(m,k),horas,pico or '',pct(pico,tot[j]) if pico else ''])
    esperado.extend(v for par in zip(*series) for v in par)
    for col,(x,v) in enumerate(zip(fila,esperado,strict=True)):
        if (x if isinstance(v,str) or not x else Decimal(x))!=v:
            errores.append((z,campos[col],x,v))
control('diferencias en 43 × 19 celdas',[],errores[:5])
