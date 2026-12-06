"""Pronostico del clima para el modelo (Open-Meteo, gratis y sin clave).

Solo se envian las coordenadas de la ciudad (nada del negocio ni de personas).
Para que la demo no dependa de internet:
  - la respuesta se guarda en un cache local (modelo/clima_cache.json);
  - si la consulta falla, se usa el ultimo cache del mismo dia o None (el encargado
    puede ingresar la lluvia a mano, como antes).

Fuente: Open-Meteo (https://open-meteo.com), datos bajo CC BY 4.0.
Nota: el modelo aprendio el efecto de la lluvia desde clima SIMULADO; aqui solo se
alimenta con clima real para los dias futuros.
"""
from __future__ import annotations

import json
import time
from datetime import date
from pathlib import Path

import requests

# Santiago de Chile. Cambiar por las del local en un piloto real.
LATITUD, LONGITUD = -33.45, -70.67
CACHE = Path(__file__).resolve().parent / "clima_cache.json"
VIGENCIA_S = 3 * 3600  # un pronostico de hace menos de 3 h se reutiliza


def _leer_cache() -> dict:
    try:
        return json.loads(CACHE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _consultar() -> dict[str, dict]:
    r = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": LATITUD, "longitude": LONGITUD,
                "daily": "precipitation_sum,temperature_2m_mean",
                "past_days": 2, "forecast_days": 7, "timezone": "America/Santiago"},
        timeout=8)
    r.raise_for_status()
    d = r.json()["daily"]
    return {f: {"lluvia_mm": float(p or 0.0), "temp_c": float(t) if t is not None else None}
            for f, p, t in zip(d["time"], d["precipitation_sum"], d["temperature_2m_mean"])}


def pronostico() -> tuple[dict[str, dict], str]:
    """Devuelve ({fecha_iso: {lluvia_mm, temp_c}}, fuente).
    fuente = 'open-meteo' (consulta nueva), 'cache' o 'no disponible'."""
    c = _leer_cache()
    if c and time.time() - c.get("ts", 0) < VIGENCIA_S:
        return c["datos"], "cache"
    try:
        datos = _consultar()
        CACHE.write_text(json.dumps({"ts": time.time(), "datos": datos}, ensure_ascii=False),
                         encoding="utf-8")
        return datos, "open-meteo"
    except Exception:
        if c:  # sin conexion: se usa el ultimo pronostico guardado, aunque sea viejo
            return c["datos"], "cache"
        return {}, "no disponible"


def clima_del_dia(fecha: date) -> tuple[dict | None, str]:
    """Pronostico de un dia o (None, fuente) si no esta disponible."""
    datos, fuente = pronostico()
    return datos.get(fecha.isoformat()), fuente
