# ¿Dónde y a qué hora se concentraron los siniestros viales de Medellín en 2019 y 2020?

> **Para quién** · Secretaría de Movilidad de Medellín, al priorizar acciones de prevención.  
> **Pregunta** · ¿Qué zonas siguieron en rojo y en qué horarios conviene intervenir?  
> **Datos** · Incidentes Viales con Motos (`6v9g-zujz`). El corte tiene 61.272 filas y 46.954 siniestros únicos.  
> **Hallazgo** · Hubo 6.654 siniestros menos en 2020 y 10 eventos fatales más. La Candelaria y Castilla siguieron en rojo.  
> **Límite** · Los campos disponibles no permiten verificar la participación de una moto en cada caso ni estimar el riesgo por viaje.

**[Abrir el tablero interactivo](https://ezequiasrc.github.io/EquipoE1-Accidentalidadenmotos/)** · Equipo E1 · Análisis de Datos Intermedio · Estud-IA (Capa 2)

## 1. El problema

Al preparar el plan anual, la Secretaría debe decidir dónde y cuándo evaluar acciones de prevención. Estudiamos los siniestros registrados en Medellín entre enero y diciembre de cada año. Comparamos frecuencia, gravedad y concentración horaria. Quedan fuera las marcas de vehículos, las causas del cambio y el conteo de personas fallecidas.

## 2. La fuente

[Datos Abiertos Colombia](https://www.datos.gov.co/d/6v9g-zujz) · [API de metadatos](https://www.datos.gov.co/api/views/6v9g-zujz)

Una fila de origen registra un incidente y puede repetirse. Para contar un siniestro usamos año y número de radicado. Ningún radicado del corte corregido aparece con dos registros distintos. No identificamos una llave única para cada copia de origen.

**Control del corte revisado el 15/12/2026.** Comparamos los registros del consolidado con los resultados de BigQuery. Ambos años contienen los doce meses completos. La fuente tiene una periodicidad de actualización anual. La fecha de extracción original queda pendiente de comprobación.

| Año | Filas del Excel | Copias adicionales | Siniestros únicos |
|---|---:|---:|---:|
| 2019 | 35.001 | 8.197 | 26.804 |
| 2020 | 26.271 | 6.121 | 20.150 |
| Total | 61.272 | 14.318 | 46.954 |

**Control de carga local, 15/12/2026.** El archivo recibido contiene 223.439 registros de 2015 a 2021. Para 2019 y 2020 se esperaban 35.001 y 26.271 filas según esa copia y se encontraron exactamente esas cantidades en el Excel. [Conteos por año](conteos.csv) · [Huella y contraste](contraste.txt). El archivo tiene extensión temporal .crdownload. La ficha respondió sin columnas y no se obtuvo un conteo independiente del portal. La cobertura externa queda abierta.

Las 14.318 repeticiones se reconocen tras unificar formatos, entre ellos fechas con año de dos y cuatro dígitos. En el texto bruto las filas difieren. El Excel revisado recupera «Pontón» en tres filas de Diseño Vía, además de conservar las seis asignaciones territoriales. Diseño Vía no interviene en los indicadores.

## 3. Cómo repetirlo y qué debería salir

**Ruta local.** Usar Python 3.10 o superior desde la carpeta que contiene el comparativo y los dos scripts. Conservar fuera del repositorio el Excel revisado y el archivo bruto. Estos comandos de Windows suponen que ambos están en la carpeta superior. Ajustar las rutas según la ubicación real.

```powershell
python -m pip install openpyxl
python control_bruto.py "../incidentes_viales_motos.csv.crdownload" "../Consolidado_61272_revisado.xlsx"
python verificar.py "../Consolidado_61272_revisado.xlsx"
```

1. [control_bruto.py](control_bruto.py) compara las nueve columnas, incluidas las repeticiones, tras normalizar formatos y aplicar las seis reglas. Genera conteos.csv. Se esperan dos OK y cero diferencias. Con el Excel anterior quedan tres diferencias en Diseño Vía.
2. [verificar.py](verificar.py) recalcula el [comparativo](comparativo_siniestros_2019_2020_final_v2.csv). Se esperan cero diferencias en 43 × 19 celdas. [Resultado](control_interno.txt).
3. Abrir [index.html](index.html) y seleccionar La Candelaria. Comprobar 4.579 y 3.141 casos.

**Ruta de BigQuery usada en el proyecto.** Con acceso a `estudia-datos-516413.bruto.incidentes_motos`, abrir [Comparativo_6_correcciones.sql](Comparativo_6_correcciones.sql), ejecutar el texto completo y comparar las 43 filas con el CSV. Para usar otra tabla hay que adaptar la ruta y conservar los nombres y tipos de entrada. El SQL lee la tabla cargada. No ejecuta la descarga de la API. La verificación local permite contrastar resultados sin acceso al proyecto de Google.

## 4. Capas y diccionario del hecho

| Etapa | Filas | Archivo o paso |
|---|---:|---|
| Corte del archivo recibido | 61.272 | Copia local filtrada por 2019 y 2020 |
| Copia de trabajo corregida | 61.272 | Excel consolidado, con repeticiones |
| Preparación | Una salida por fila filtrada | Bloques `origen` y `datos` del SQL. Normalización y seis asignaciones de zona |
| Hecho analítico | 46.954 | Una combinación de año y radicado. SQL cuenta distintos por grupo. El verificador elimina copias exactas |
| Indicador | 43 etiquetas × 19 campos | Bloques `zonas`, `horas`, `picos` y `resumen` y CSV final |
| Visualización | 16 comunas en el mapa inicial | HTML con datos integrados. Agrupa algunas etiquetas de corregimientos |

La preparación usa pasos dentro de una consulta. El hecho es la unidad que contamos, sin requerir una tabla física separada.

| Campo de la consulta | Tipo | Significado y unidad |
|---|---|---|
| `a_o_incidente → anio` | STRING | Año calendario, parte de la llave |
| `nro_radicado → id` | STRING | Identificador del evento, parte de la llave. No se suma |
| `zona → comuna` | STRING | Etiqueta territorial corregida, puede designar un corregimiento |
| `hora_incidente → hora` | STRING → INT64 | Hora local de inicio de franja, de 0 a 23 |
| `gravedad_incidente → fatal` | STRING → BOOL | Verdadero cuando el registro indica MUERTO |
| `casos`, `fatales`, `pico` | INT64 | Eventos distintos del grupo, fatales y casos en la hora máxima |
| `pct`, `pct_fatal`, `proporcion`, `pct_pico` | FLOAT64 | Porcentajes de casos anuales, de fatales anuales, de casos locales fatales y de casos anuales en el pico |

## 5. Controles de calidad

| Prueba | De dónde sale el esperado | Observado | Estado |
|---|---|---|---|
| Comunas 4 y 9 en 2020 | Excel corregido, 1.223 y 1.002 | Primera consulta, 1.222 y 1.001. Tras revisar los radicados, 1.223 y 1.002 | Falló y pasó |
| Unicidad | Una descripción por radicado tras quitar copias | 46.954 filas distintas y 46.954 radicados, cero vacíos | OK |
| Totales anuales | Conteo de radicados del Excel por año | Suma territorial del CSV, 26.804 y 20.150 | OK |
| Eventos fatales | Radicados del Excel con gravedad MUERTO | CSV, 102 y 112 | OK |
| Carga local | CSV bruto filtrado, 61.272 | Excel revisado, 61.272 y cero diferencias tras las seis reglas | OK |
| Cobertura de extracción | Conteo independiente de la API por año | Falta cotejar con 35.001 y 26.271 filas | Pendiente |

El primer fallo permitió localizar dos casos con zona registrada como punto. La revisión se amplió a otros cuatro. Documentamos las seis asignaciones en el anexo. La corrección territorial redistribuye casos sin aumentar el total anual.

Un mes de otro año queda fuera del filtro. Si se corrige un mes del periodo, repetir el conteo de fuente, actualizar la carga y el Excel, ejecutar el SQL, exportar el CSV y volver a verificar. Regenerar los datos integrados del HTML antes de publicarlo. El tablero no se actualiza solo.

## 6. Conclusión y decisión

**Hallazgo 1.** En [totales y zonas](Comparativo_6_correcciones.sql), los siniestros bajaron de 26.804 a 20.150 (−24,82 %). Los eventos fatales pasaron de 102 a 112 (+9,80 %). Su proporción pasó de 0,38 % a 0,56 % de los siniestros. Un evento fatal puede involucrar a más de una víctima.

**Hallazgo 2.** Según [zonas y picos](Comparativo_6_correcciones.sql), La Candelaria y Castilla sumaron 7.298 casos en 2019 y 5.126 en 2020. En 2020 representaron el 25,44 % del total. De las 32 observaciones de comuna y año, las ocho de mayor frecuencia se marcaron en rojo (1.985 o más), las ocho menores en verde (hasta 519) y las demás en amarillo.

| Prioridad | Pico 2019 | Pico 2020 | Medida que proponemos evaluar |
|---|---|---|---|
| La Candelaria | 17 h, 370 casos | 17 h, 247 casos | Revisar visibilidad y señalización en cruces de 17 a 18 h |
| Castilla | 06 h, 262 casos | 07 h, 149 casos | Medir velocidad y evaluar controles de 06 a 08 h |

**Confianza y límite.** El Excel y el CSV coinciden en las 817 celdas recalculadas. Esto respalda la consistencia del cálculo para el corte disponible. Sin datos de viajes, cambios en el registro y vehículos involucrados, no podemos atribuir causas ni afirmar cuáles zonas son más peligrosas por viaje.

## 7. Qué sigue

Antes de iniciar un piloto de 90 días, verificar la cobertura de la API, el filtro de motos y la persistencia de los horarios en datos recientes. Comparar frecuencia y gravedad con un periodo equivalente y tener en cuenta el flujo vehicular.

**Lo que no alcanzamos.** No quedó demostrada la extracción completa desde la API ni automatizada la actualización del tablero. El piloto es una propuesta y no hay resultados de intervención. El control local es una comprobación adicional del corte ya procesado.

**Datos y permisos.** Evitar publicar credenciales o registros que permitan identificar personas. Mantener fuera de Git los archivos privados, `.env` y `data/`. Revisar los permisos para divulgar el detalle de incidentes. Los controles funcionan también con el Excel local.

## Anexo · Camino del curso

El planteamiento inicial preguntaba por la cantidad de accidentes de motociclistas en 2021. Se cambió al comparativo de 2019 y 2020. El trabajo se resume por etapa porque no contamos con actas separadas de cada sesión.

- **Preparación y calidad.** Conservamos el detalle original y distinguimos filas de siniestros. Investigamos el descuadre territorial antes de cerrar el comparativo.
- **Hecho y territorio.** Separamos la llave del evento de la etiqueta de zona. Para agrupar etiquetas hay que contar primero por hora y después elegir el máximo.
- **Indicadores y comunicación.** Mantuvimos los empates horarios y publicamos la comparación en un tablero con filtros.

<details>
<summary>Brief, contrato, seis asignaciones, bitácora y reglas de la versión anterior</summary>

## Brief v1

| Campo | Respuesta |
|---|---|
| Usuario y decisión | Secretaría de Movilidad de Medellín. Priorizar zonas y horarios para el plan anual de prevención vial. |
| Pregunta | ¿Cómo variaron los siniestros entre 2019 y 2020 y qué medidas conviene evaluar en las zonas en rojo durante sus horas críticas? |
| Fuente con API | [Incidentes Viales con Motos, Datos Abiertos Colombia](https://www.datos.gov.co/dataset/Incidentes-Viales-con-Motos/6v9g-zujz/about_data) · [API de metadatos](https://www.datos.gov.co/api/views/6v9g-zujz) |
| Qué representa una fila | En el Excel, un registro de un incidente que puede aparecer repetido. En el CSV comparativo, una etiqueta territorial con cifras de ambos años. |
| Campo que la identifica | El número de radicado (`nro_radicado`) identifica el siniestro dentro de cada año. El CSV agrupa por `comuna`. |
| Cada cuánto se actualiza | El análisis compara años completos. El tablero contiene una copia fija de 2019 y 2020. La frecuencia de actualización de la fuente queda por verificar. |
| Dato a confirmar | Aunque la fuente menciona motos, los campos analizados no permiten comprobar qué vehículos participaron en cada caso. |
| Tres indicadores | Siniestros únicos por zona, proporción de siniestros fatales y hora con mayor número de casos. |
| Terminó bien si… | El comparativo y el tablero coinciden en los totales anuales y permiten identificar las zonas y horas que requieren atención. |
| No vamos a construir | Un inventario de marcas o modelos de motocicletas ni una explicación causal de los cambios observados. |

## Contrato de datos

- **Una fila** del consolidado conserva un registro de la fuente, con su fecha, hora, ubicación y gravedad.
- **La identifica** el radicado para efectos del conteo por año. Varias filas pueden corresponder al mismo siniestro.
- **Si llega una fila repetida**, se conserva en el Excel y se cuenta el radicado una sola vez en cada grupo analizado.
- **Si falta un campo**, se conserva el registro. Las zonas vacías o nulas se agrupan como zona desconocida. Solo las horas de 0 a 23 entran en el análisis horario. Un radicado nulo queda fuera del conteo de casos únicos.

### Correcciones territoriales

La consulta asigna una zona a seis radicados cuyo campo de zona contenía un punto. Aplica la regla únicamente si coinciden el año, el radicado y ese valor. La tabla de origen en BigQuery permanece intacta.

| Año | Radicado | Zona asignada |
|---|---|---|
| 2019 | 1662738 | Comuna 2 |
| 2019 | 1680672 | Comuna 1 |
| 2019 | 1698088 | San Antonio de Prado |
| 2020 | 1713133 | San Cristóbal |
| 2020 | 1715547 | Comuna 4 |
| 2020 | 1712406 | Comuna 9 |

## Bitácora de decisiones

Las fechas corresponden a la documentación de las decisiones.

| Fecha | Decisión | Por qué |
|---|---|---|
| 15/12/2026 | Cambiar el alcance inicial de 2021 a 2019 y 2020. | Comparar dos años completos por zona y hora. |
| 15/12/2026 | Conservar 61.272 filas en Excel y calcular los indicadores sobre 46.954 siniestros. | Mantener el detalle sin contar varias veces un mismo caso. |
| 15/12/2026 | Registrar las seis asignaciones territoriales en SQL. | Permitir que otra persona revise qué casos cambiaron de zona. |
| 15/12/2026 | Usar los mismos umbrales de color en ambos mapas de frecuencia. | Comparar las comunas con una escala común. |
| 15/12/2026 | Publicar el tablero en GitHub Pages. | Facilitar la consulta sin necesidad de acceder a BigQuery. |

## Reglas del repositorio

- El repositorio es público. No se deben publicar datos personales, contraseñas, tokens ni llaves.
- Las credenciales se guardan localmente en `.env`, archivo que Git ignora según [`.gitignore`](.gitignore). [`.env.example`](.env.example) indica las variables necesarias sin incluir sus valores.
- Cada mensaje de commit explica qué se decidió y por qué.

</details>
