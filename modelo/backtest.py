"""Backtest: modelo vs produccion "a ojo" en un periodo que el modelo NO vio.

Entrena con datos hasta CORTE y simula los dias siguientes. Como los datos son
sinteticos conocemos la demanda real, asi que podemos medir exactamente cuanta
venta se pierde y cuanto sobra con cada politica.

Limites (se declaran en la ficha): el clima se usa observado (pronostico
perfecto) y la demanda real es sintetica.

Uso:  python modelo/backtest.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pronostico import cargar, construir_features, entrenar_todo

CORTE = "2026-08-31"


def correr(corte: str = CORTE) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = cargar()
    modelos = entrenar_todo(df, hasta=corte)
    filas = []
    for prod, d in df.groupby("producto"):
        f = construir_features(d)
        d = d.set_index("fecha").asfreq("D")
        prueba = f.index > pd.Timestamp(corte)
        pred = modelos[prod].predecir(f[prueba])
        r = d[prueba].join(pred)
        r["producto"] = prod
        filas.append(r.reset_index())
    r = pd.concat(filas, ignore_index=True)

    # Resultado de cada politica contra la demanda real
    for nombre, prod_col in (("ojo", "produccion"), ("modelo", "sugerida")):
        q = r[prod_col]
        r[f"ventas_{nombre}"] = np.minimum(r["demanda_real"], q)
        r[f"merma_{nombre}"] = np.maximum(q - r["demanda_real"], 0)
        r[f"perdida_{nombre}"] = np.maximum(r["demanda_real"] - q, 0)
        r[f"utilidad_{nombre}"] = ((r["precio"] - r["costo"]) * r[f"ventas_{nombre}"]
                                   - r["costo"] * r[f"merma_{nombre}"])
    return r, df


def _resumen(g: pd.DataFrame) -> pd.Series:
    out = {}
    for n in ("ojo", "modelo"):
        prod = g["produccion"] if n == "ojo" else g["sugerida"]
        dem = g["demanda_real"].sum()
        out[f"merma_% {n}"] = 100 * g[f"merma_{n}"].sum() / prod.sum()
        out[f"venta_perdida_% {n}"] = 100 * g[f"perdida_{n}"].sum() / dem
        out[f"dias_con_quiebre_% {n}"] = 100 * (g[f"perdida_{n}"] > 0).mean()
        out[f"utilidad {n}"] = g[f"utilidad_{n}"].sum()
    return pd.Series(out)


def precision(r: pd.DataFrame) -> dict:
    """Calidad del pronostico contra la demanda real."""
    dem = r["demanda_real"]
    # pronostico "ingenuo" = promedio del mismo dia de las ultimas 4 semanas
    return {
        "WAPE modelo P50 %": 100 * (r["p50"] - dem).abs().sum() / dem.sum(),
        "WAPE a ojo %": 100 * (r["produccion"] - dem).abs().sum() / dem.sum(),
        "cobertura P10-P90 % (ideal 80)": 100 * ((dem >= r["p10"]) & (dem <= r["p90"])).mean(),
    }


if __name__ == "__main__":
    r, _ = correr()
    print(f"Periodo de prueba: {r.fecha.min().date()} a {r.fecha.max().date()} "
          f"({r.fecha.nunique()} dias, entrenado hasta {CORTE})\n")
    por = r.groupby("producto").apply(_resumen, include_groups=False)
    pd.set_option("display.width", 220)
    print(por.round(1).T.to_string(), "\n")
    tot = _resumen(r)
    print("TOTAL:")
    print(tot.round(1).to_string(), "\n")
    mej_u = 100 * (tot["utilidad modelo"] / tot["utilidad ojo"] - 1)
    print(f"Variacion de utilidad: {mej_u:+.1f} %  "
          f"(+{tot['utilidad modelo'] - tot['utilidad ojo']:,.0f} CLP en el periodo)")
    print("\nPRECISION:")
    for k, v in precision(r).items():
        print(f"  {k}: {v:.1f}")
    r.to_csv(Path(__file__).parent / "backtest_resultado.csv", index=False)
