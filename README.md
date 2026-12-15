# Siniestros viales en Medellín, 2019 y 2020

Equipo E1 · Análisis de Datos Intermedio · Estud-IA (Capa 2)

**[Explorar el tablero interactivo](https://ezequiasrc.github.io/EquipoE1-Accidentalidadenmotos/)**

En 2020 Medellín registró 6.654 siniestros menos que en 2019, pero los siniestros fatales aumentaron de 102 a 112. La Candelaria y Castilla concentraron una cuarta parte de los casos de 2020. Selecciona una zona en el mapa para comparar sus cifras y horarios.

## Brief v1

| Campo | Respuesta |
|---|---|
| Usuario y decisión | Secretaría de Movilidad de Medellín. Priorizar zonas y horarios para el plan anual de prevención vial. |
| Pregunta | ¿Cómo variaron los siniestros entre 2019 y 2020 y qué medidas conviene evaluar en las zonas en rojo durante sus horas críticas? |
| Fuente con API | [Incidentes Viales con Motos, Datos Abiertos Colombia](https://www.datos.gov.co/dataset/Incidentes-Viales-con-Motos/6v9g-zujz/about_data) · [API en JSON](https://www.datos.gov.co/resource/6v9g-zujz.json) |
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

## Resultados

| Indicador | 2019 | 2020 | Cambio |
|---|---:|---:|---:|
| Siniestros únicos | 26.804 | 20.150 | −24,82 % |
| Siniestros fatales | 102 | 112 | +9,80 % |
| Proporción de siniestros fatales | 0,38 % | 0,56 % | +0,18 puntos porcentuales |
| Hora con más siniestros | 17:00–17:59 | 17:00–17:59 | Sin cambio |

La proporción fatal divide los siniestros clasificados como fatales entre todos los siniestros del mismo territorio y año. Un siniestro fatal puede involucrar a más de una víctima. Este indicador no mide las muertes por habitante.

### Propuesta de intervención

En el mapa de siniestros, el verde indica hasta 519 casos, el amarillo de 520 a 1.984 y el rojo 1.985 o más. Los colores representan cantidad de casos. Para estimar el riesgo por viaje harían falta datos de circulación.

La Candelaria y Castilla permanecieron en rojo ambos años. Juntas registraron 7.298 siniestros en 2019 y 5.126 en 2020. Antes de intervenir, proponemos confirmar con datos recientes si se mantienen los horarios críticos y verificar la participación de motocicletas.

- **La Candelaria, de 17:00 a 18:00.** Revisar cruces con alta concentración de casos y evaluar mejoras de señalización y visibilidad.
- **Castilla, de 06:00 a 08:00.** Medir velocidades en los corredores con más casos y evaluar controles en la franja de la mañana.

Para evaluar un piloto de 90 días, comparar los siniestros y su gravedad con un periodo equivalente, considerando los cambios en el volumen de tránsito.

## Archivos y reproducción del análisis

1. Consulta el [Excel consolidado](A%C3%91OS%202019%20Y%202020.xlsx) para revisar las filas de ambos años.
2. Abre la [consulta SQL](Comparativo_6_correcciones.sql) en BigQuery. La consulta requiere acceso a `estudia-datos-516413.bruto.incidentes_motos`. Si trabajas con otra copia de la fuente, ajusta la ruta y comprueba los nombres y tipos de las columnas.
3. Compara el resultado con el [CSV de 43 filas](comparativo_siniestros_2019_2020_final_v2.csv). Suma las columnas de siniestros y casos fatales de cada año para comprobar los cuatro totales anteriores. El CSV conserva etiquetas que el tablero agrupa para mostrar los corregimientos.
4. Abre el [tablero publicado](https://ezequiasrc.github.io/EquipoE1-Accidentalidadenmotos/) o descarga [index.html](index.html) y ábrelo en un navegador. El HTML incluye los datos. Cambiar el CSV por sí solo no actualiza el tablero.

## Reglas del repositorio

- El repositorio es público. No se deben publicar datos personales, contraseñas, tokens ni llaves.
- Las credenciales se guardan localmente en `.env`, archivo que Git ignora según [`.gitignore`](.gitignore). [`.env.example`](.env.example) indica las variables necesarias sin incluir sus valores.
- Cada mensaje de commit explica qué se decidió y por qué.
