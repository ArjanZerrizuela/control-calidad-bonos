-- KPIs de calidad de autorización y prefacturación (SQLite).
-- Tabla: bonos(id_bono, fecha, colaborador, cobertura, practica, con_error, tipo_error)

-- name: tasa_mensual
SELECT substr(fecha, 1, 7)                AS mes,
       COUNT(*)                           AS bonos,
       SUM(con_error)                     AS bonos_con_error,
       ROUND(100.0 * AVG(con_error), 2)   AS tasa_error_pct
FROM bonos
GROUP BY mes
ORDER BY mes;

-- name: antes_despues
SELECT CASE WHEN fecha < '2024-07-01' THEN '1. Antes (ene–jun 2024)'
            WHEN fecha < '2025-01-01' THEN '2. Primeros 6 meses (jul–dic 2024)'
            ELSE '3. Con control consolidado (2025)' END AS periodo,
       COUNT(*)                         AS bonos,
       SUM(con_error)                   AS bonos_con_error,
       ROUND(100.0 * AVG(con_error), 2) AS tasa_error_pct
FROM bonos
GROUP BY periodo
ORDER BY periodo;

-- name: por_colaborador
SELECT colaborador,
       COUNT(*)                                                     AS bonos,
       ROUND(100.0 * AVG(CASE WHEN fecha <  '2024-07-01' THEN con_error END), 2) AS tasa_antes_pct,
       ROUND(100.0 * AVG(CASE WHEN fecha >= '2025-01-01' THEN con_error END), 2) AS tasa_2025_pct
FROM bonos
GROUP BY colaborador
ORDER BY colaborador;

-- name: por_tipo_error
SELECT tipo_error,
       COUNT(*) AS casos,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM bonos WHERE con_error = 1), 1) AS pct_de_errores
FROM bonos
WHERE con_error = 1
GROUP BY tipo_error
ORDER BY casos DESC;

-- name: por_cobertura
SELECT cobertura,
       COUNT(*)                         AS bonos,
       ROUND(100.0 * AVG(con_error), 2) AS tasa_error_pct
FROM bonos
GROUP BY cobertura
ORDER BY tasa_error_pct DESC;
