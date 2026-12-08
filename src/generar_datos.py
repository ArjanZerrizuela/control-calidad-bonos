"""
Genera un dataset SIMULADO de bonos (órdenes de prácticas) cargados por el equipo
administrativo de una guardia entre enero de 2024 y diciembre de 2025.

No contiene datos reales. Simula el circuito de autorización y prefacturación:
cada bono puede tener un error detectado en el control previo a facturar.
A partir de julio de 2024 se introduce una planilla de control con devoluciones
por colaborador, y la tasa de error baja de forma gradual.
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "data" / "raw"
SALIDA.mkdir(parents=True, exist_ok=True)

INICIO_CONTROL = pd.Timestamp("2024-07-01")
colaboradores = {  # nombre ficticio: (tasa de error base, bonos por día)
    "Admin A": (0.09, 14), "Admin B": (0.12, 12), "Admin C": (0.07, 15),
    "Admin D": (0.15, 10), "Admin E": (0.10, 13), "Admin F": (0.18, 9),
}
# Ingresos de personal nuevo (arrancan con más errores y aprenden con la capacitación)
ingresos = {"Admin G": pd.Timestamp("2024-10-01"), "Admin H": pd.Timestamp("2025-04-01"),
            "Admin I": pd.Timestamp("2025-09-01")}

coberturas = ["PAMI", "IOMA", "Prepaga", "Otra obra social"]
p_cob = [0.45, 0.15, 0.22, 0.18]
practicas = ["Consulta guardia", "Laboratorio", "Radiografía", "Tomografía", "Electrocardiograma"]
p_prac = [0.40, 0.22, 0.20, 0.08, 0.10]
tipos_error = ["Sin autorización", "Código de práctica incorrecto", "Datos del afiliado incompletos",
               "Afiliado sin cobertura vigente", "Falta firma o sello"]
p_err = [0.34, 0.24, 0.20, 0.12, 0.10]
# Multiplicador de error por cobertura (PAMI exige más pasos)
mult_cob = {"PAMI": 1.25, "IOMA": 1.15, "Prepaga": 0.80, "Otra obra social": 0.95}

dias = pd.date_range("2024-01-01", "2025-12-31", freq="D")
filas = []
for dia in dias:
    meses_control = max(0, (dia - INICIO_CONTROL).days / 30)
    # Efecto de la planilla: baja gradual hasta ~55 % menos de errores
    efecto = 1 - 0.55 * (1 - np.exp(-meses_control / 4)) if dia >= INICIO_CONTROL else 1.0
    equipo = dict(colaboradores)
    for nombre, alta in ingresos.items():
        if dia >= alta:
            semanas = (dia - alta).days / 7
            # Personal nuevo: arranca alto y converge en ~8 semanas gracias a la capacitación
            equipo[nombre] = (0.10 + 0.20 * np.exp(-semanas / 3), 11)
    for nombre, (tasa, por_dia) in equipo.items():
        n = rng.poisson(por_dia)
        for _ in range(n):
            cob = rng.choice(coberturas, p=p_cob)
            prac = rng.choice(practicas, p=p_prac)
            p = min(tasa * efecto * mult_cob[cob], 0.6)
            error = rng.random() < p
            filas.append({
                "fecha": dia.date(),
                "colaborador": nombre,
                "cobertura": cob,
                "practica": prac,
                "con_error": int(error),
                "tipo_error": rng.choice(tipos_error, p=p_err) if error else "",
            })

df = pd.DataFrame(filas)
df.insert(0, "id_bono", range(1, len(df) + 1))
df.to_csv(SALIDA / "bonos_2024_2025.csv", index=False)
print(f"Generados {len(df):,} bonos -> {SALIDA / 'bonos_2024_2025.csv'}")
