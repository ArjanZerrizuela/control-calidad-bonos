"""
Genera el reporte mensual de control en Excel (como la planilla que se usa con el equipo):
- Datos del mes
- Control por colaborador con fórmulas (CONTAR.SI.CONJUNTO), formato condicional y gráfico
- Tipos de error con fórmulas
- Evolución mensual con gráfico de líneas

Uso: python src/reporte_excel.py 2025-11
"""
from pathlib import Path
import sys
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

RAIZ = Path(__file__).resolve().parents[1]
MES = sys.argv[1] if len(sys.argv) > 1 else "2025-11"

AZUL = "1F3A5F"
CAB = Font(bold=True, color="FFFFFF")
FONDO = PatternFill("solid", fgColor=AZUL)
BORDE = Border(bottom=Side(style="thin", color="D0D7E2"))


def encabezado(ws, fila, columnas):
    for i, c in enumerate(columnas, 1):
        cell = ws.cell(row=fila, column=i, value=c)
        cell.font, cell.fill = CAB, FONDO
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def anchos(ws, valores):
    for i, w in enumerate(valores, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


df = pd.read_csv(RAIZ / "data" / "raw" / "bonos_2024_2025.csv", keep_default_na=False)
mes = df[df["fecha"].str.startswith(MES)].copy()
if mes.empty:
    sys.exit(f"No hay bonos para {MES}")

wb = Workbook()

# --- Hoja 1: datos del mes
ws = wb.active; ws.title = "Datos"
cols = ["id_bono", "fecha", "colaborador", "cobertura", "practica", "con_error", "tipo_error"]
encabezado(ws, 1, ["ID bono", "Fecha", "Colaborador", "Cobertura", "Práctica", "Con error (1/0)", "Tipo de error"])
for fila in mes[cols].itertuples(index=False):
    ws.append(list(fila))
n = len(mes) + 1
ws.auto_filter.ref = f"A1:G{n}"; ws.freeze_panes = "A2"
anchos(ws, [10, 12, 14, 18, 20, 14, 32])
rango = lambda col: f"Datos!${col}$2:${col}${n}"

# --- Hoja 2: control por colaborador (todo con fórmulas)
wc = wb.create_sheet("Control por colaborador")
wc["A1"] = f"Control de bonos — {MES}"; wc["A1"].font = Font(bold=True, size=14, color=AZUL)
wc["A2"] = "Tasa de error = bonos con error / bonos cargados. Verde: mejor que el objetivo; rojo: a revisar."
wc["A2"].font = Font(italic=True, color="666666")
wc["F1"] = "Objetivo"; wc["G1"] = 0.05; wc["G1"].number_format = "0.0%"; wc["F1"].font = Font(bold=True)
encabezado(wc, 4, ["Colaborador", "Bonos cargados", "Bonos con error", "Tasa de error", "Diferencia vs objetivo"])
colabs = sorted(mes["colaborador"].unique())
for i, c in enumerate(colabs, start=5):
    wc.cell(row=i, column=1, value=c)
    wc.cell(row=i, column=2, value=f'=COUNTIFS({rango("C")},A{i})')
    wc.cell(row=i, column=3, value=f'=COUNTIFS({rango("C")},A{i},{rango("F")},1)')
    wc.cell(row=i, column=4, value=f"=IF(B{i}=0,0,C{i}/B{i})").number_format = "0.0%"
    wc.cell(row=i, column=5, value=f"=D{i}-$G$1").number_format = "+0.0%;-0.0%"
    for col in range(1, 6):
        wc.cell(row=i, column=col).border = BORDE
fin = 4 + len(colabs)
t = fin + 1
wc.cell(row=t, column=1, value="Total equipo").font = Font(bold=True)
wc.cell(row=t, column=2, value=f"=SUM(B5:B{fin})").font = Font(bold=True)
wc.cell(row=t, column=3, value=f"=SUM(C5:C{fin})").font = Font(bold=True)
c = wc.cell(row=t, column=4, value=f"=IF(B{t}=0,0,C{t}/B{t})"); c.number_format = "0.0%"; c.font = Font(bold=True)
wc.conditional_formatting.add(f"D5:D{fin}", ColorScaleRule(start_type="min", start_color="63BE7B",
                              mid_type="percentile", mid_value=50, mid_color="FFEB84",
                              end_type="max", end_color="F8696B"))
anchos(wc, [16, 16, 16, 14, 20, 10, 10])
graf = BarChart(); graf.type = "col"; graf.title = "Tasa de error por colaborador"
graf.y_axis.title = "% con error"; graf.y_axis.numFmt = "0%"; graf.legend = None
graf.add_data(Reference(wc, min_col=4, min_row=4, max_row=fin), titles_from_data=True)
graf.set_categories(Reference(wc, min_col=1, min_row=5, max_row=fin))
graf.height, graf.width = 8, 16
wc.add_chart(graf, "G4")

# --- Hoja 3: tipos de error (fórmulas)
wt = wb.create_sheet("Tipos de error")
encabezado(wt, 1, ["Tipo de error", "Casos", "% de errores"])
tipos = ["Sin autorización", "Código de práctica incorrecto", "Datos del afiliado incompletos",
         "Afiliado sin cobertura vigente", "Falta firma o sello"]
for i, tipo in enumerate(tipos, start=2):
    wt.cell(row=i, column=1, value=tipo)
    wt.cell(row=i, column=2, value=f'=COUNTIFS({rango("G")},A{i})')
    wt.cell(row=i, column=3, value=f"=IF(SUM($B$2:$B${len(tipos)+1})=0,0,B{i}/SUM($B$2:$B${len(tipos)+1}))").number_format = "0.0%"
anchos(wt, [34, 10, 14])
g2 = BarChart(); g2.type = "bar"; g2.title = "Errores por tipo"; g2.legend = None
g2.add_data(Reference(wt, min_col=2, min_row=1, max_row=len(tipos) + 1), titles_from_data=True)
g2.set_categories(Reference(wt, min_col=1, min_row=2, max_row=len(tipos) + 1))
g2.height, g2.width = 8, 16
wt.add_chart(g2, "E2")

# --- Hoja 4: evolución mensual (valores calculados con pandas)
we = wb.create_sheet("Evolución")
ev = (df.assign(mes=df["fecha"].str[:7]).groupby("mes")["con_error"].agg(["count", "sum"]).reset_index())
ev = ev[ev["mes"] <= MES]
encabezado(we, 1, ["Mes", "Bonos", "Con error", "Tasa de error"])
for i, fila in enumerate(ev.itertuples(index=False), start=2):
    we.cell(row=i, column=1, value=fila.mes)
    we.cell(row=i, column=2, value=int(fila.count))
    we.cell(row=i, column=3, value=int(fila.sum))
    we.cell(row=i, column=4, value=f"=C{i}/B{i}").number_format = "0.0%"
anchos(we, [10, 10, 10, 14])
g3 = LineChart(); g3.title = "Evolución de la tasa de error"; g3.legend = None
g3.y_axis.numFmt = "0%"
g3.add_data(Reference(we, min_col=4, min_row=1, max_row=len(ev) + 1), titles_from_data=True)
g3.set_categories(Reference(we, min_col=1, min_row=2, max_row=len(ev) + 1))
g3.height, g3.width = 8, 18
we.add_chart(g3, "F2")

wb.move_sheet("Control por colaborador", offset=-1)
wb.active = 0
salida = RAIZ / "reportes" / f"control_bonos_{MES}.xlsx"
salida.parent.mkdir(exist_ok=True)
wb.save(salida)
print(f"Reporte -> {salida} ({len(mes):,} bonos del mes)")
