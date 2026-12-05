"""Generador de datos SINTETICOS de una panaderia de barrio (Chile).

Nada de esto es real: son ventas inventadas pero realistas, basadas en los
supuestos de docs/supuestos.md y en las 3 entrevistas (docs/entrevistas.md).

Salida: datos/ventas_sinteticas.csv  (una fila por dia y producto)

Idea clave: la gente produce "a ojo" (promedio de las ultimas semanas). Cuando
el producto se agota, las ventas quedan CENSURADAS (se vendio menos de lo que
se habria vendido). Por eso hay quiebres frecuentes y poca merma, como
contaron los entrevistados.

Uso:  python datos/generar_datos.py
"""
from __future__ import annotations

from pathlib import Path

import holidays
import numpy as np
import pandas as pd

SEMILLA = 42
INICIO = "2025-06-01"
FIN = "2026-12-04"  # ultimo dia con historia (hoy es 5-dic-2026)

# Supuestos por producto (ESTIMACION DEL EQUIPO).
#   base: demanda tipica de un dia de semana normal (unidades)
#   finde: multiplicador sabado/domingo
#   lluvia: multiplicador si llueve
#   precio / costo: CLP por unidad
PRODUCTOS = {
    "Marraqueta":   dict(base=210, finde=1.30, lluvia=0.92, precio=250,  costo=120),
    "Hallulla":     dict(base=140, finde=1.20, lluvia=0.93, precio=250,  costo=115),
    "Pan de molde": dict(base=45,  finde=1.10, lluvia=1.00, precio=2200, costo=1300),
    "Empanada":     dict(base=170, finde=1.45, lluvia=1.15, precio=1800, costo=900),
    "Torta":        dict(base=8,   finde=1.80, lluvia=1.00, precio=14000, costo=7000),
}

# Efecto quincena/fin de mes (dias 1-2, 15-16, 30-31)
EFECTO_PAGO = 1.08
# Efecto feriado: la gente compra mas (se junta familia)
EFECTO_FERIADO = {"Marraqueta": 1.10, "Hallulla": 1.05, "Pan de molde": 0.95,
                  "Empanada": 1.25, "Torta": 1.50}
# Probabilidad de lluvia por mes en Santiago (invierno lluvioso)
P_LLUVIA = {1: .01, 2: .01, 3: .03, 4: .08, 5: .18, 6: .25, 7: .22,
            8: .18, 9: .10, 10: .07, 11: .04, 12: .02}
TEMP_MEDIA = {1: 24, 2: 23, 3: 21, 4: 17, 5: 13, 6: 10, 7: 10,
              8: 12, 9: 15, 10: 18, 11: 21, 12: 23}


def clima(fechas: pd.DatetimeIndex, rng: np.random.Generator) -> pd.DataFrame:
    lluvia = np.array([rng.random() < P_LLUVIA[f.month] for f in fechas])
    mm = np.where(lluvia, np.round(rng.gamma(2.0, 4.0, len(fechas)), 1), 0.0)
    temp = np.array([TEMP_MEDIA[f.month] for f in fechas]) + rng.normal(0, 2.5, len(fechas))
    temp = temp - np.where(lluvia, 2, 0)
    return pd.DataFrame({"fecha": fechas, "lluvia_mm": mm, "temp_c": np.round(temp, 1)})


def multiplicador_especial(fecha: pd.Timestamp, producto: str) -> float:
    """Fechas con demanda especial (18 de septiembre, Navidad, etc.)."""
    m, d = fecha.month, fecha.day
    if producto == "Empanada" and m == 9 and d in (17, 18, 19):
        return 2.2  # Fiestas Patrias
    if producto == "Torta" and m == 12 and d in (23, 24, 31):
        return 2.5  # Navidad / Ano Nuevo
    if producto == "Pan de molde" and m == 12 and d in (23, 24):
        return 1.3
    return 1.0


def simular() -> pd.DataFrame:
    rng = np.random.default_rng(SEMILLA)
    fechas = pd.date_range(INICIO, FIN, freq="D")
    cl = clima(fechas, rng).set_index("fecha")
    feriados = holidays.Chile(years=sorted({f.year for f in fechas}))
    filas = []

    for prod, p in PRODUCTOS.items():
        ventas_hist: dict[pd.Timestamp, float] = {}
        # tendencia suave (el negocio crece ~5% en el periodo)
        tend = np.linspace(1.0, 1.05, len(fechas))
        for i, f in enumerate(fechas):
            es_finde = f.weekday() >= 5
            feriado = f.date() in feriados
            llueve = cl.loc[f, "lluvia_mm"] > 0.5
            mult = 1.0
            if es_finde:
                mult *= p["finde"]
            if feriado:
                mult *= EFECTO_FERIADO[prod]
            if llueve:
                mult *= p["lluvia"]
            if f.day in (1, 2, 15, 16, 30, 31):
                mult *= EFECTO_PAGO
            mult *= multiplicador_especial(f, prod)
            # evento puntual aleatorio (~2% de los dias): cumpleanos, encargo grande
            evento = rng.random() < 0.02
            if evento:
                mult *= rng.uniform(1.3, 1.8)
            lam = p["base"] * mult * tend[i]
            # ruido: Poisson mas variacion diaria multiplicativa
            demanda = int(rng.poisson(lam * rng.lognormal(0, 0.07)))

            # --- Produccion "a ojo": promedio del mismo dia de semana (ultimas 4 sem)
            previos = [ventas_hist[f - pd.Timedelta(days=7 * k)]
                       for k in range(1, 5)
                       if (f - pd.Timedelta(days=7 * k)) in ventas_hist]
            if previos:
                # colchon informal (~6%): "se hace un poco mas porque siempre se compra mas"
                ojo = np.mean(previos) * rng.normal(1.06, 0.07)
            else:
                ojo = p["base"] * (p["finde"] if es_finde else 1.0)
            produccion = max(1, int(round(ojo)))

            ventas = min(demanda, produccion)
            ventas_hist[f] = ventas
            merma = max(produccion - demanda, 0)
            venta_perdida = max(demanda - produccion, 0)
            filas.append(dict(
                fecha=f.date().isoformat(), producto=prod,
                dia_semana=f.day_name(), feriado=int(feriado),
                lluvia_mm=cl.loc[f, "lluvia_mm"], temp_c=cl.loc[f, "temp_c"],
                produccion=produccion, demanda_real=demanda, ventas=ventas,
                merma=merma, venta_perdida=venta_perdida,
                quiebre=int(venta_perdida > 0),
                precio=p["precio"], costo=p["costo"],
            ))
    return pd.DataFrame(filas)


def resumen(df: pd.DataFrame) -> None:
    print(f"Filas: {len(df)} | dias: {df.fecha.nunique()} | productos: {df.producto.nunique()}")
    g = df.groupby("producto").agg(
        produccion=("produccion", "sum"), ventas=("ventas", "sum"),
        merma=("merma", "sum"), perdida=("venta_perdida", "sum"),
        dias_quiebre=("quiebre", "mean"),
    )
    g["merma_%"] = (100 * g.merma / g.produccion).round(1)
    g["venta_perdida_%"] = (100 * g.perdida / (g.ventas + g.perdida)).round(1)
    g["dias_con_quiebre_%"] = (100 * g.dias_quiebre).round(0)
    print(g[["merma_%", "venta_perdida_%", "dias_con_quiebre_%"]].to_string())


if __name__ == "__main__":
    df = simular()
    salida = Path(__file__).parent / "ventas_sinteticas.csv"
    df.to_csv(salida, index=False)
    print(f"Guardado: {salida}")
    resumen(df)
