"""Contrato entre modelo (A) y app (B).

Mientras el modelo real no esté listo, devuelve valores simulados
para que la app pueda desarrollarse en paralelo. Reemplazar por el modelo real (T6-T8).
"""
from __future__ import annotations
from datetime import date

PRODUCTOS = ["Marraqueta", "Hallulla", "Pan de molde", "Empanada", "Torta", "Berlín"]


def sugerir_produccion(fecha: date, producto: str) -> dict:
    """Devuelve la sugerencia de producción para un día y producto.

    Retorno:
      demanda_p10 / p50 / p90 : unidades esperadas (rango de confianza)
      cantidad_sugerida       : unidades a producir (pondera merma vs venta perdida)
      factores                : dict con lo que influyó (feriado, lluvia, dia_semana, ...)
      simulado                : True mientras sea un stub
    """
    base = 100 + (hash(producto) % 40)
    es_finde = fecha.weekday() >= 5
    p50 = int(base * (1.3 if es_finde else 1.0))
    return {
        "fecha": fecha.isoformat(),
        "producto": producto,
        "demanda_p10": int(p50 * 0.8),
        "demanda_p50": p50,
        "demanda_p90": int(p50 * 1.2),
        "cantidad_sugerida": int(p50 * 1.05),
        "factores": {"dia_semana": fecha.strftime("%A"), "feriado": False, "lluvia": False},
        "simulado": True,
    }
