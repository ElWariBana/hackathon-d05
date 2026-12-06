"""Contrato entre modelo (A) y app (B).

La app solo debe usar estas funciones. La forma del resultado no cambia.

    from modelo.api import sugerir_produccion, sugerir_dia, PRODUCTOS, ultima_fecha

El modelo se entrena una vez (unos segundos) y queda en memoria.
Los datos son SINTETICOS (ver docs/supuestos.md).
"""
from __future__ import annotations

import sys
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pronostico import cargar, construir_features, entrenar_todo  # noqa: E402

PRODUCTOS = ["Marraqueta", "Hallulla", "Pan de molde", "Empanada", "Torta"]


RUTA_MODELOS = Path(__file__).resolve().parent / "modelos.pkl"


def _modelos_entrenados(df):
    """Usa el modelo guardado si esta al dia; si no, entrena (~40 s) y lo guarda."""
    import pickle
    csv = Path(__file__).resolve().parent.parent / "datos" / "ventas_sinteticas.csv"
    if RUTA_MODELOS.exists() and RUTA_MODELOS.stat().st_mtime >= csv.stat().st_mtime:
        try:
            with open(RUTA_MODELOS, "rb") as fh:
                return pickle.load(fh)
        except Exception:
            pass
    modelos = entrenar_todo(df)
    with open(RUTA_MODELOS, "wb") as fh:
        pickle.dump(modelos, fh)
    return modelos


@lru_cache(maxsize=1)
def _estado():
    """Carga datos, el modelo entrenado y las variables del calendario."""
    df = cargar()
    modelos = _modelos_entrenados(df)
    feats = {}
    for prod, d in df.groupby("producto"):
        feats[prod] = (construir_features(d), d.set_index("fecha"))
    return df, modelos, feats


def _fila_futura(prod: str, ts: pd.Timestamp, lluvia_mm: float | None, temp_c: float | None) -> pd.DataFrame:
    """Variables de un dia FUTURO: calendario real + clima dado (o el tipico del mes)."""
    import holidays
    df, _, feats = _estado()
    f, d = feats[prod]
    fer = holidays.Chile(years=[ts.year, ts.year + 1])
    hist = f[f.index.month == ts.month]
    # extiende la historia con el dia pedido para que los rezagos usen solo el pasado
    ext = d.reindex(pd.date_range(d.index.min(), ts, freq="D")).copy()
    ext.loc[ext.index > d.index.max(), ["ventas", "quiebre"]] = float("nan")
    ext["feriado"] = [int(x.date() in fer) for x in ext.index]
    ext["lluvia_mm"] = ext["lluvia_mm"].fillna(lluvia_mm if lluvia_mm is not None else 0.0)
    ext["temp_c"] = ext["temp_c"].fillna(temp_c if temp_c is not None else hist["temp_c"].mean())
    fut = construir_features(ext.reset_index().rename(columns={"index": "fecha"}))
    fila = fut.loc[[ts]].copy()
    # dias intermedios sin ventas: los rezagos quedan vacios, se usa el ultimo valor conocido
    ultimo = f.dropna().iloc[-1]
    for c in fila.columns[fila.iloc[0].isna()]:
        fila[c] = ultimo[c]
    return fila


def ultima_fecha() -> date:
    """Ultimo dia con datos de ventas (el dia siguiente es el que se pronostica)."""
    df, _, _ = _estado()
    return df["fecha"].max().date()


def sugerir_produccion(fecha: date, producto: str, lluvia_mm: float | None = None,
                       temp_c: float | None = None) -> dict:
    """Sugerencia de produccion para un dia y producto.

    Retorno:
      demanda_p10 / p50 / p90 : unidades esperadas (zona probable)
      cantidad_sugerida       : unidades a producir (pondera faltar vs que sobre)
      produccion_ojo          : lo que se habria producido "a ojo" (solo dias con historia)
      factores                : lo que influyo (dia_semana, feriado, lluvia_mm, ...)
      simulado                : False (modelo real)
    Sirve para dias con historia y para dias futuros. En un dia futuro, lluvia_mm y temp_c
    son el pronostico del clima (si no se dan, se asume sin lluvia y temperatura tipica del mes).
    Sirve para hasta ~7 dias despues del ultimo dato (los rezagos se rellenan con promedios).
    """
    df, modelos, feats = _estado()
    if producto not in modelos:
        raise ValueError(f"Producto desconocido: {producto}. Opciones: {PRODUCTOS}")
    f, d = feats[producto]
    ts = pd.Timestamp(fecha)
    if ts < f.index.min():
        raise ValueError(f"Fecha anterior al inicio de la historia ({f.index.min().date()})")
    if ts in f.index:
        X = f.loc[[ts]]
        if lluvia_mm is not None or temp_c is not None:
            X = X.copy()
            if lluvia_mm is not None:
                X["lluvia_mm"] = lluvia_mm
            if temp_c is not None:
                X["temp_c"] = temp_c
    else:
        X = _fila_futura(producto, ts, lluvia_mm, temp_c)
    f = X  # las variables del dia pedido
    pred = modelos[producto].predecir(X).iloc[0]
    fila = d.loc[ts] if ts in d.index else None
    return {
        "fecha": ts.date().isoformat(),
        "producto": producto,
        "demanda_p10": int(pred["p10"]),
        "demanda_p50": int(pred["p50"]),
        "demanda_p90": int(pred["p90"]),
        "cantidad_sugerida": int(pred["sugerida"]),
        "produccion_ojo": int(fila["produccion"]) if fila is not None else None,
        "factores": {
            "dia_semana": ts.day_name(),
            "feriado": bool(f.loc[ts, "feriado"]),
            "vispera_feriado": bool(f.loc[ts, "vispera_feriado"]),
            "lluvia_mm": float(f.loc[ts, "lluvia_mm"]),
            "temp_c": float(f.loc[ts, "temp_c"]) if pd.notna(f.loc[ts, "temp_c"]) else None,
            "quincena": bool(f.loc[ts, "es_pago"]),
        },
        "precio": float(fila["precio"]) if fila is not None else None,
        "simulado": False,
    }


def demanda_real(fecha: date, producto: str) -> int | None:
    """Demanda real de un dia ya ocurrido (None si es un dia futuro)."""
    df, _, _ = _estado()
    fila = df[(df["producto"] == producto) & (df["fecha"] == pd.Timestamp(fecha))]
    return int(fila["demanda_real"].iloc[0]) if len(fila) else None


def clima_pronosticado(fecha: date) -> tuple[dict | None, str]:
    """Pronostico real (Open-Meteo) para un dia FUTURO: ({lluvia_mm, temp_c}, fuente).
    Para dias con historia devuelve (None, 'historial'): ahi el clima ya esta en los datos."""
    if pd.Timestamp(fecha) <= pd.Timestamp(ultima_fecha()):
        return None, "historial"
    import clima
    return clima.clima_del_dia(fecha)


def sugerir_dia(fecha: date) -> list[dict]:
    """Sugerencia de todos los productos para un dia."""
    return [sugerir_produccion(fecha, p) for p in PRODUCTOS]


def historial(producto: str, dias: int = 30) -> pd.DataFrame:
    """Ultimos 'dias' con ventas, demanda real y produccion (para graficos)."""
    df, _, _ = _estado()
    d = df[df["producto"] == producto].sort_values("fecha").tail(dias)
    return d[["fecha", "ventas", "demanda_real", "produccion", "merma", "venta_perdida"]]


RUTA_RESUMEN = Path(__file__).resolve().parent / "backtest_resumen.json"


def resultados_backtest(recalcular: bool = False) -> pd.DataFrame:
    """Resumen 'a ojo' vs modelo (para la lamina de impacto).

    Lee el resultado ya calculado (backtest_resumen.json, va en el repo) para que la demo
    sea instantanea. Con recalcular=True corre el backtest completo (~1 min) y lo guarda.
    """
    import json
    if RUTA_RESUMEN.exists() and not recalcular:
        return pd.DataFrame([json.loads(RUTA_RESUMEN.read_text(encoding="utf-8"))])
    import backtest
    r, _ = backtest.correr()
    res = backtest._resumen(r).astype(float).to_dict()
    RUTA_RESUMEN.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return pd.DataFrame([res])
