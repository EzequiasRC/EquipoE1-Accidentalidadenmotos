WITH origen AS (
  SELECT a_o_incidente AS anio, nro_radicado AS id,
    REPLACE(UPPER(TRIM(zona)), r'\XF3', 'Ó') AS lugar,
    SAFE_CAST(SPLIT(TRIM(hora_incidente), ':')[SAFE_OFFSET(0)] AS INT64) AS hora,
    UPPER(TRIM(gravedad_incidente)) = 'MUERTO' AS fatal
  FROM `estudia-datos-516413.bruto.incidentes_motos`
  WHERE a_o_incidente IN ('2019','2020')
), datos AS (
  SELECT anio, id, hora, fatal,
    CASE
      WHEN lugar = '.' AND anio = '2019' AND id = '1662738' THEN 'COMUNA 2'
      WHEN lugar = '.' AND anio = '2019' AND id = '1680672' THEN 'COMUNA 1'
      WHEN lugar = '.' AND anio = '2019' AND id = '1698088' THEN 'SAN ANTONIO DE PRADO JURISDICCIÓN'
      WHEN lugar = '.' AND anio = '2020' AND id = '1713133' THEN 'CORREGIMIENTO SAN CRISTOBAL JURISDICCIÓN'
      WHEN lugar = '.' AND anio = '2020' AND id = '1715547' THEN 'COMUNA 4'
      WHEN lugar = '.' AND anio = '2020' AND id = '1712406' THEN 'COMUNA 9'
      ELSE COALESCE(NULLIF(lugar,''),'ZONA DESCONOCIDA')
    END AS comuna
  FROM origen
), totales AS (
  SELECT anio, COUNT(DISTINCT id) AS total,
    COUNT(DISTINCT IF(fatal,id,NULL)) AS total_fatal
  FROM datos GROUP BY anio
), zonas AS (
  SELECT anio, comuna, COUNT(DISTINCT id) AS casos,
    COUNT(DISTINCT IF(fatal,id,NULL)) AS fatales
  FROM datos GROUP BY anio, comuna
), horas AS (
  SELECT anio, comuna, hora, COUNT(DISTINCT id) AS n
  FROM datos WHERE hora BETWEEN 0 AND 23
  GROUP BY anio, comuna, hora
  QUALIFY DENSE_RANK() OVER(PARTITION BY anio, comuna ORDER BY COUNT(DISTINCT id) DESC)=1
), picos AS (
  SELECT anio, comuna, MAX(n) AS pico,
    STRING_AGG(FORMAT('%02d:00',hora),' / ' ORDER BY hora) AS horas_pico
  FROM horas GROUP BY anio, comuna
), resumen AS (
  SELECT anio, comuna, casos, fatales, horas_pico, pico,
    ROUND(SAFE_DIVIDE(100*casos,total),2) AS pct,
    ROUND(SAFE_DIVIDE(100*fatales,total_fatal),2) AS pct_fatal,
    ROUND(SAFE_DIVIDE(100*fatales,casos),2) AS proporcion,
    ROUND(SAFE_DIVIDE(100*pico,total),2) AS pct_pico
  FROM zonas JOIN totales USING(anio) LEFT JOIN picos USING(anio,comuna)
)
SELECT comuna,
  IFNULL(a.casos,0) AS siniestros_2019, IFNULL(b.casos,0) AS siniestros_2020,
  IFNULL(b.casos,0)-IFNULL(a.casos,0) AS diferencia,
  ROUND(SAFE_DIVIDE(100*(IFNULL(b.casos,0)-a.casos),a.casos),2) AS variacion_porcentual,
  IFNULL(a.pct,0) AS porcentaje_2019, IFNULL(b.pct,0) AS porcentaje_2020,
  IFNULL(a.fatales,0) AS fatales_2019, IFNULL(b.fatales,0) AS fatales_2020,
  IFNULL(a.pct_fatal,0) AS porcentaje_fatales_2019, IFNULL(b.pct_fatal,0) AS porcentaje_fatales_2020,
  a.proporcion AS proporcion_fatal_2019, b.proporcion AS proporcion_fatal_2020,
  a.horas_pico AS hora_critica_2019, b.horas_pico AS hora_critica_2020,
  a.pico AS casos_pico_2019, b.pico AS casos_pico_2020,
  a.pct_pico AS porcentaje_pico_2019, b.pct_pico AS porcentaje_pico_2020
FROM (SELECT * FROM resumen WHERE anio='2019') a
FULL OUTER JOIN (SELECT * FROM resumen WHERE anio='2020') b USING(comuna)
ORDER BY siniestros_2020 DESC, comuna;
