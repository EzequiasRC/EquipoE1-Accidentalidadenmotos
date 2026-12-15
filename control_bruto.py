"""Compara una copia CSV local con el Excel corregido sin publicar registros."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime
import sys,re,csv,hashlib
from openpyxl import load_workbook
if len(sys.argv)!=3:
    sys.exit('Uso: python control_bruto.py archivo.csv consolidado.xlsx')
archivo,excel=map(Path,sys.argv[1:])
def limpiar(s):
    return re.sub(r'\\x([\da-fA-F]{2})',lambda m:chr(int(m[1],16)),str(s or '').replace(r'\r','').strip())
def normal(r):
    i,y,d,t,*resto=r
    if isinstance(d,str):
        d=datetime.strptime(d,'%d/%m/%Y' if len(d.split('/')[-1])==4 else '%d/%m/%y')
    if isinstance(t,str): t=datetime.strptime(t,'%H:%M:%S').time()
    resto[3]=limpiar(resto[3]).upper()
    return (str(i),int(y),d.strftime('%Y-%m-%d'),t.strftime('%H:%M:%S'),*map(limpiar,resto))
bruto=Counter()
literales=set()
total=0
with archivo.open(encoding='utf-8-sig',newline='') as f:
    lector=csv.reader(f,strict=True)
    campos=next(lector)
    for r in lector:
        if len(r)!=9: raise ValueError('Revisar fila '+str(lector.line_num))
        total+=1
        if r[1] in ('2019','2020'):
            bruto[normal(r)]+=1
            literales.add(tuple(r))
print('SHA256',hashlib.sha256(archivo.read_bytes()).hexdigest())
print('Filas del archivo',total,'distintas literales del corte',len(literales),'normalizadas',len(bruto))
hoja=load_workbook(excel,read_only=True,data_only=True).worksheets[0]
filas=iter(hoja.values)
if list(next(filas))!=campos: raise ValueError('Revisar encabezados del Excel')
libro=Counter(normal(r) for r in filas if any(r))
print('Diferencias antes de las asignaciones',sum((bruto-libro).values()))
zonas={'1662738':'COMUNA 2','1680672':'COMUNA 1','1698088':'SAN ANTONIO DE PRADO JURISDICCIÓN','1713133':'CORREGIMIENTO SAN CRISTOBAL JURISDICCIÓN','1715547':'COMUNA 4','1712406':'COMUNA 9'}
ajuste=Counter()
for r,n in bruto.items():
    if r[7]=='.' and r[0] in zonas and r[1]==(2019 if r[0].startswith('16') else 2020):
        r=(*r[:7],zonas[r[0]],r[8])
    ajuste[r]+=n
with open('conteos.csv','w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f)
    out.writerow(['anio','filas_csv_local','filas_excel','radicados_csv','radicados_excel','zonas_asignadas','diferencias_tras_ajuste','control_local'])
    for y in (2019,2020):
        a,b=({r:n for r,n in c.items() if r[1]==y} for c in (ajuste,libro))
        fila=[y,sum(a.values()),sum(b.values()),len({r[0] for r in a}),len({r[0] for r in b}),sum(n for r,n in bruto.items() if r[1]==y and r[7]=='.' and r[0] in zonas),max(sum((Counter(a)-Counter(b)).values()),sum((Counter(b)-Counter(a)).values())),'OK' if a==b else 'REVISAR']
        out.writerow(fila)
        print(*fila)
if ajuste!=libro: sys.exit('No coincide el contenido. Revisar el corte.')
