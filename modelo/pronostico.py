"""Modelo de pronostico de demanda + cantidad sugerida (T6-T8).

Por cada producto se entrenan modelos de CUANTILES (P10, P50, P90 y el cuantil
critico del "vendedor de diarios"). Asi se obtiene un rango de confianza y una
cantidad que pondera el costo de quedarse sin producto contra el de que sobre.

Entradas: dia de semana, mes, dia del mes, feriado, vispera de feriado, lluvia,
temperatura y rezagos de ventas observadas (solo del pasado).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.ensemble import GradientBoostingRegressor

RUTA_CSV = Path(__file__).resolve().parent.parent / "datos" / "ventas_sinteticas.csv"

# Un cliente que no encuentra producto puede no volver ("filas que se van"):
# se cuenta como 50 % extra del margen perdido. ESTIMACION DEL EQUIPO.
PENALIZACION_QUIEBRE = 0.5

FEATURES = ["dow", "mes", "dia_mes", "es_pago", "feriado", "vispera_feriado",
            "lluvia_mm", "temp_c", "lag_semana", "media_28",
            "quiebres_28", "quiebre_ayer", "quiebre_sem_ant"]
CUANTILES_FIJOS = (0.1, 0.5, 0.9)


def cuantil_critico(precio: float, costo: float) -> float:
    """Cuantil optimo: costo de faltar / (costo de faltar + costo de que sobre)."""
    cu = (precio - costo) * (1 + PENALIZACION_QUIEBRE)
    return cu / (cu + costo)


def cargar(ruta: Path = RUTA_CSV) -> pd.DataFrame:
    df = pd.read_csv(ruta, parse_dates=["fecha"])
    return df.sort_values(["producto", "fecha"]).reset_index(drop=True)


def construir_features(d: pd.DataFrame) -> pd.DataFrame:
    """d: una fila por dia (un solo producto) con fecha, ventas (NaN si se desconoce),
    feriado, lluvia_mm, temp_c. Los rezagos usan SOLO dias anteriores."""
    d = d.sort_values("fecha").set_index("fecha").asfreq("D")
    ventas = d["ventas"]
    media_28 = ventas.shift(1).rolling(28, min_periods=7).mean()
    lags = pd.concat([ventas.shift(7 * k) for k in range(1, 5)], axis=1).mean(axis=1)
    f = pd.DataFrame(index=d.index)
    f["dow"] = d.index.dayofweek
    f["mes"] = d.index.month
    f["dia_mes"] = d.index.day
    f["es_pago"] = d.index.day.isin([1, 2, 15, 16, 30, 31]).astype(int)
    f["feriado"] = d["feriado"].fillna(0).astype(int)
    f["vispera_feriado"] = f["feriado"].shift(-1).fillna(0).astype(int)
    f["lluvia_mm"] = d["lluvia_mm"].fillna(0.0)
    f["temp_c"] = d["temp_c"]
    f["lag_semana"] = lags.fillna(media_28)
    f["media_28"] = media_28
    # el cierre diario registra si se agoto: es informacion del pasado (sin fuga)
    q = d["quiebre"].astype(float)
    f["quiebres_28"] = q.shift(1).rolling(28, min_periods=7).mean()
    f["quiebre_ayer"] = q.shift(1)
    f["quiebre_sem_ant"] = q.shift(7)
    return f


class ModeloProducto:
    """Cuantiles de demanda de un producto."""

    def __init__(self, precio: float, costo: float):
        self.precio, self.costo = precio, costo
        self.q_crit = cuantil_critico(precio, costo)
        self.cuantiles = sorted(set(CUANTILES_FIJOS) | {round(self.q_crit, 3)})
        self.modelos: dict[float, GradientBoostingRegressor] = {}
        self.factor_rango = 1.0

    def calibrar(self, X: pd.DataFrame, y: pd.Series, objetivo: float = 0.8) -> None:
        """Ajusta el ancho del rango para que P10-P90 cubra ~80 % en datos de validacion
        (los dias agotados no se usan: ahi no se observa la demanda completa)."""
        self.factor_rango = 1.0
        mejor, dist = 1.0, 9
        for fr in np.arange(1.0, 4.01, 0.1):
            self.factor_rango = fr
            p = self.predecir(X)
            cob = ((y >= p["p10"]) & (y <= p["p90"])).mean()
            if abs(cob - objetivo) < dist:
                mejor, dist = fr, abs(cob - objetivo)
        self.factor_rango = float(mejor)

    def _ajustar(self, X: pd.DataFrame, y: pd.Series) -> None:
        for q in self.cuantiles:
            m = GradientBoostingRegressor(
                loss="quantile", alpha=q, n_estimators=150, max_depth=3,
                learning_rate=0.05, min_samples_leaf=10, subsample=0.8, random_state=0)
            self.modelos[q] = m.fit(X[FEATURES], y)

    def entrenar(self, X: pd.DataFrame, y: pd.Series,
                 agotado: pd.Series | None = None, iteraciones: int = 3) -> "ModeloProducto":
        """Si 'agotado' marca los dias en que se acabo el producto, las ventas de esos
        dias son solo un MINIMO de la demanda (censura). Se imputan de forma iterativa:
        demanda = max(ventas observadas, mediana pronosticada)."""
        y = y.astype(float)
        self._ajustar(X, y)
        if agotado is None or not agotado.any():
            return self
        cens = agotado.reindex(X.index).fillna(0).astype(bool)
        base = y.copy()
        for _ in range(iteraciones):
            mu = self.modelos[0.5].predict(X[FEATURES])
            sd = np.maximum((self.modelos[0.9].predict(X[FEATURES])
                             - self.modelos[0.1].predict(X[FEATURES])) / 2.56, 1.0)
            # en dias agotados: E[demanda | demanda > vendido] de una normal truncada
            a = (base.values - mu) / sd
            esperanza = mu + sd * norm.pdf(a) / np.maximum(1 - norm.cdf(a), 1e-3)
            y_imp = np.where(cens.values, np.maximum(base.values, esperanza), base.values)
            self._ajustar(X, pd.Series(y_imp, index=X.index))
        return self

    def predecir(self, X: pd.DataFrame) -> pd.DataFrame:
        sal = pd.DataFrame(index=X.index)
        # los cuantiles pueden cruzarse un poco: se ordenan
        mat = np.column_stack([self.modelos[q].predict(X[FEATURES]) for q in self.cuantiles])
        mat = np.maximum.accumulate(mat, axis=1)
        pos = {q: i for i, q in enumerate(self.cuantiles)}
        # calibracion: se abre/cierra el rango alrededor de la mediana (ver calibrar())
        med = mat[:, pos[0.5]][:, None]
        mat = med + (mat - med) * self.factor_rango
        sal["p10"] = mat[:, pos[0.1]]
        sal["p50"] = mat[:, pos[0.5]]
        sal["p90"] = mat[:, pos[0.9]]
        sal["sugerida"] = mat[:, pos[round(self.q_crit, 3)]]
        return sal.clip(lower=0).round(0)


def entrenar_todo(df: pd.DataFrame, hasta: str | pd.Timestamp | None = None) -> dict[str, ModeloProducto]:
    """Entrena un modelo por producto con datos hasta la fecha 'hasta' (inclusive)."""
    modelos = {}
    for prod, d in df.groupby("producto"):
        f = construir_features(d)
        y = d.set_index("fecha")["ventas"].asfreq("D")
        mask = f["media_28"].notna()
        if hasta is not None:
            mask &= f.index <= pd.Timestamp(hasta)
        precio, costo = d["precio"].iloc[0], d["costo"].iloc[0]
        agotado = d.set_index("fecha")["quiebre"].asfreq("D")
        # 1) entrena sin los ultimos 60 dias, 2) calibra el rango ahi, 3) reentrena con todo
        fm, ym, am = f[mask], y[mask], agotado[mask]
        corte_val = fm.index.max() - pd.Timedelta(days=60)
        tr, va = fm.index <= corte_val, fm.index > corte_val
        prov = ModeloProducto(precio, costo).entrenar(fm[tr], ym[tr], am[tr])
        # Se calibra con todos los dias de validacion. Usar solo los dias sin quiebre
        # sesgaria el rango a la baja (son los dias de menor demanda).
        prov.calibrar(fm[va], ym[va])
        final = ModeloProducto(precio, costo).entrenar(fm, ym, am)
        final.factor_rango = prov.factor_rango
        modelos[prod] = final
    return modelos
