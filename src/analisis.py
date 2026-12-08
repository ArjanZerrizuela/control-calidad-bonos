"""
Calcula los KPIs de calidad de bonos (consultas de sql/kpis_bonos.sql sobre SQLite
en memoria) y genera los gráficos de img/.
"""
from pathlib import Path
import re
import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
IMG = RAIZ / "img"; IMG.mkdir(exist_ok=True)
AZUL, CELESTE, ROJO, GRIS = "#1F3A5F", "#4F86C6", "#C0504D", "#8A8F98"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "figure.dpi": 120})


def kpis() -> dict[str, pd.DataFrame]:
    df = pd.read_csv(RAIZ / "data" / "raw" / "bonos_2024_2025.csv", keep_default_na=False)
    texto = (RAIZ / "sql" / "kpis_bonos.sql").read_text(encoding="utf-8")
    b = re.split(r"^-- name: (\w+)\s*$", texto, flags=re.M)[1:]
    with sqlite3.connect(":memory:") as con:
        df.to_sql("bonos", con, index=False)
        return {b[i]: pd.read_sql(b[i + 1], con) for i in range(0, len(b), 2)}


def main() -> None:
    r = kpis()
    for k, v in r.items():
        print(k, "\n", v.to_string(index=False), "\n")

    # 1) Evolución mensual de la tasa de error
    m = r["tasa_mensual"]
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(m["mes"], m["tasa_error_pct"], color=AZUL, marker="o", lw=2)
    i0 = m.index[m["mes"] == "2024-07"][0]
    ax.axvline(i0, color=ROJO, ls="--", lw=1.2)
    ax.text(i0 + 0.3, m["tasa_error_pct"].max(), "Inicio de la planilla\nde control (jul-2024)", color=ROJO, va="top")
    ax.set_xticks(range(0, len(m), 3), m["mes"].iloc[::3], rotation=0)
    ax.set_ylabel("% de bonos con error"); ax.set_ylim(0, None)
    ax.set_title("Tasa mensual de bonos con error")
    fig.tight_layout(); fig.savefig(IMG / "01_tasa_error_mensual.png"); plt.close(fig)

    # 2) Antes / después por colaborador (equipo original)
    c = r["por_colaborador"].dropna(subset=["tasa_antes_pct"])
    fig, ax = plt.subplots(figsize=(9, 4))
    x = range(len(c)); w = 0.38
    ax.bar([i - w / 2 for i in x], c["tasa_antes_pct"], w, color=GRIS, label="Antes (ene–jun 2024)")
    ax.bar([i + w / 2 for i in x], c["tasa_2025_pct"], w, color=AZUL, label="2025")
    ax.set_xticks(list(x), c["colaborador"])
    ax.set_ylabel("% de bonos con error"); ax.legend()
    ax.set_title("Todos los colaboradores bajaron su tasa de error")
    fig.tight_layout(); fig.savefig(IMG / "02_colaboradores_antes_despues.png"); plt.close(fig)

    # 3) Pareto de tipos de error
    t = r["por_tipo_error"]
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.barh(t["tipo_error"][::-1], t["pct_de_errores"][::-1], color=CELESTE)
    for y, v in enumerate(t["pct_de_errores"][::-1]):
        ax.text(v + 0.5, y, f"{v:.0f}%", va="center")
    ax.set_xlabel("% del total de errores")
    ax.set_title("Qué errores se repiten (Pareto)")
    fig.tight_layout(); fig.savefig(IMG / "03_tipos_de_error.png"); plt.close(fig)

    # 4) Curva de aprendizaje del personal nuevo (3 ingresantes juntos, en quincenas)
    df = pd.read_csv(RAIZ / "data" / "raw" / "bonos_2024_2025.csv", parse_dates=["fecha"], keep_default_na=False)
    nuevos = df[df["colaborador"].isin(["Admin G", "Admin H", "Admin I"])].copy()
    alta = nuevos.groupby("colaborador")["fecha"].transform("min")
    nuevos["quincena"] = (nuevos["fecha"] - alta).dt.days // 14 + 1
    curva = nuevos[nuevos["quincena"] <= 8].groupby("quincena")["con_error"].mean() * 100
    equipo_2025 = df[(df["fecha"] >= "2025-01-01") & ~df["colaborador"].isin(["Admin G", "Admin H", "Admin I"])]["con_error"].mean() * 100
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(curva.index * 2, curva.values, color=AZUL, marker="o", lw=2, label="Ingresantes (promedio de 3)")
    ax.axhline(equipo_2025, color=GRIS, ls="--", lw=1.2, label=f"Equipo con experiencia 2025 ({equipo_2025:.1f}%)")
    ax.set_xticks(curva.index * 2, [f"{int(q)*2}" for q in curva.index])
    ax.set_xlabel("Semanas desde el ingreso"); ax.set_ylabel("% de bonos con error"); ax.set_ylim(0, None)
    ax.set_title("Personal nuevo: reduce sus errores a la mitad en ~6 semanas")
    ax.legend()
    fig.tight_layout(); fig.savefig(IMG / "04_curva_aprendizaje_ingresantes.png"); plt.close(fig)
    print("Curva ingresantes por quincena\n", curva.round(2).to_string())

if __name__ == "__main__":
    main()
