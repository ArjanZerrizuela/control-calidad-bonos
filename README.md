# Control de calidad de autorizaciones y facturación (bonos)

Análisis del circuito de **autorización y prefacturación de bonos** en la guardia de un sanatorio: cuántos bonos llegan con errores, de qué tipo, en qué coberturas y por colaborador, y cómo evoluciona la calidad después de implementar una **planilla de control con devoluciones al equipo**.

> **Datos simulados.** El proyecto replica, con datos generados (`src/generar_datos.py`, semilla fija), una práctica que aplico en mi trabajo: medir los errores de bonos de cada compañero con planillas de Excel para darles devoluciones concretas y capacitar al personal nuevo. Los nombres, volúmenes y porcentajes son ficticios; no hay datos reales de pacientes ni de colaboradores.

## Herramientas
Python (Pandas, Matplotlib) · SQL (SQLite) · Excel generado con openpyxl (fórmulas `CONTAR.SI.CONJUNTO`, formato condicional y gráficos)

## Qué hace
1. **Genera** dos años de bonos (2024–2025, ~62.000 registros) con colaborador, cobertura, práctica y tipo de error.
2. **Calcula KPIs en SQL** (`sql/kpis_bonos.sql`): tasa de error mensual, antes/después del control, por colaborador, por tipo de error y por cobertura.
3. **Grafica** los resultados (`src/analisis.py` → `img/`).
4. **Arma el reporte mensual en Excel** (`src/reporte_excel.py` → `reportes/`), con las mismas fórmulas y gráficos que usaría el equipo día a día.

## Resultados principales

| Período | Bonos | Con error | Tasa de error |
|---|---:|---:|---:|
| Antes del control (ene–jun 2024) | 13.292 | 1.583 | 11,9 % |
| Primeros 6 meses (jul–dic 2024) | 14.398 | 1.295 | 9,0 % |
| Control consolidado (2025) | 34.720 | 1.987 | 5,7 % |

**1. La tasa de error bajó a la mitad** (de 11,9 % a 5,7 %) una vez que el control se volvió rutina.

![Tasa mensual](img/01_tasa_error_mensual.png)

**2. Mejoraron todos, y más los que más se equivocaban.** El colaborador con peor tasa pasó de 21 % a 8,6 %.

![Colaboradores](img/02_colaboradores_antes_despues.png)

**3. Tres tipos de error explican casi el 80 %**: falta de autorización (33 %), código de práctica incorrecto (25 %) y datos del afiliado incompletos (21 %). Ahí conviene enfocar la capacitación.

![Tipos de error](img/03_tipos_de_error.png)

**4. PAMI e IOMA concentran más errores** (≈9 % frente a 5,8 % en prepagas) porque sus circuitos de autorización tienen más pasos.

**5. La capacitación acorta la curva de aprendizaje**: el personal nuevo reduce sus errores a la mitad en unas 6 semanas.

![Ingresantes](img/04_curva_aprendizaje_ingresantes.png)

## Reporte en Excel
`reportes/control_bonos_2025-11.xlsx` tiene cuatro hojas:
- **Control por colaborador**: bonos cargados, bonos con error y tasa calculados con fórmulas, comparación contra un objetivo editable (5 %), semáforo con formato condicional y gráfico.
- **Datos**: los bonos del mes con filtros.
- **Tipos de error**: conteo con fórmulas y gráfico.
- **Evolución**: tasa mensual y gráfico de líneas.

Para otro mes: `python src/reporte_excel.py 2025-10`.

## Cómo ejecutarlo
```bash
pip install -r requirements.txt
python src/generar_datos.py
python src/analisis.py
python src/reporte_excel.py 2025-11
```

## Estructura
```
├── data/raw/bonos_2024_2025.csv     # datos simulados
├── img/                             # gráficos
├── reportes/                        # reporte mensual en Excel
├── sql/kpis_bonos.sql               # KPIs en SQL
└── src/
    ├── generar_datos.py
    ├── analisis.py
    └── reporte_excel.py
```

---
Autor: **Arian Zerrizuela** · Administrativo de salud y analista de datos
