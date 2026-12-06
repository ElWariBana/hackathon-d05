"""Capa LLM (T10): explica en lenguaje simple las cifras que entrega el modelo.

Reglas:
- El LLM NO calcula ni inventa cifras: recibe los números del modelo y solo los explica.
- Si la respuesta trae un número que no venía en los datos, se descarta y se usa la plantilla.
- Si no hay GEMINI_API_KEY o la llamada falla, se usa una plantilla (la app funciona igual).
"""
from __future__ import annotations

import os
import re

from dotenv import load_dotenv

load_dotenv()

MODELO = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

DIAS_ES = {"Monday": "lunes", "Tuesday": "martes", "Wednesday": "miércoles",
           "Thursday": "jueves", "Friday": "viernes", "Saturday": "sábado",
           "Sunday": "domingo"}

INSTRUCCIONES = (
    "Eres el asistente de una panadería de barrio en Chile. Hablas en español de Chile, "
    "simple, claro y breve (máximo 3 oraciones). Explicas al encargado cuánto producir hoy. "
    "No saludes ni uses exclamaciones; empieza directo con la recomendación y trata de tú. "
    "No llames 'jefe' a nadie. "
    "REGLA ESTRICTA: usa SOLO los números que aparecen en los datos; no calcules ni inventes "
    "cifras nuevas (ni porcentajes, ni dinero). Si algo no está en los datos, dilo. "
    "Recuerda que la decisión final es del encargado."
)


def _cliente():
    clave = os.getenv("GEMINI_API_KEY", "").strip()
    if not clave:
        return None
    try:
        from google import genai
        return genai.Client(api_key=clave)
    except Exception:
        return None


def hay_llm() -> bool:
    return _cliente() is not None


def _numeros(texto: str) -> set[float]:
    """Números de un texto como valores (1.200 = 1200; 4,5 = 4.5)."""
    out = set()
    for n in re.findall(r"\d+(?:[.,]\d+)*", texto):
        if re.fullmatch(r"\d{1,3}(\.\d{3})+", n):  # separador de miles chileno
            n = n.replace(".", "")
        try:
            out.add(round(float(n.replace(",", ".")), 1))
        except ValueError:
            pass
    return out


def _respeta_cifras(respuesta: str, datos: str) -> bool:
    """True si todos los números de la respuesta estaban en los datos."""
    return _numeros(respuesta) <= _numeros(datos)


def _num(x: float) -> str:
    """4.0 -> '4' ; 4.5 -> '4,5' (formato chileno)."""
    return f"{x:.0f}" if float(x).is_integer() else f"{x:.1f}".replace(".", ",")


def describir_factores(factores: dict) -> list[str]:
    """Factores del modelo en frases cortas (para chips y plantilla)."""
    out = []
    dia = factores.get("dia_semana")
    if dia:
        out.append(DIAS_ES.get(dia, dia))
    if factores.get("feriado"):
        out.append("feriado")
    if factores.get("vispera_feriado"):
        out.append("víspera de feriado")
    mm = factores.get("lluvia_mm") or 0
    if mm > 0.5:
        out.append(f"lluvia {_num(mm)} mm")
    if factores.get("temp_c") is not None:
        out.append(f"{_num(round(factores['temp_c']))} °C")
    if factores.get("quincena"):
        out.append("día de pago")
    return out


def _datos_texto(s: dict, titulo: str = "") -> str:
    fac = ", ".join(describir_factores(s.get("factores", {}))) or "sin factores especiales"
    ojo = (f" A ojo se habrían producido {s['produccion_ojo']}."
           if s.get("produccion_ojo") is not None else "")
    return (f"{titulo}Producto: {s['producto']}. Fecha: {s['fecha']}. "
            f"Demanda esperada: entre {s['demanda_p10']} y {s['demanda_p90']} unidades, "
            f"lo más probable {s['demanda_p50']}. "
            f"Cantidad sugerida a producir: {s['cantidad_sugerida']}. Factores: {fac}.{ojo}")


def plantilla(s: dict) -> str:
    """Explicación sin LLM (respaldo)."""
    fac = describir_factores(s.get("factores", {}))
    porque = f" Hoy influye: {', '.join(fac)}." if fac else ""
    extra = ""
    if s["cantidad_sugerida"] > s["demanda_p50"]:
        extra = (" Se sugiere un poco más que lo más probable porque quedarse sin "
                 "producto cuesta más que lo que sobra.")
    return (f"Sugerencia: producir **{s['cantidad_sugerida']}** de {s['producto'].lower()}. "
            f"Lo más probable es vender {s['demanda_p50']} (entre {s['demanda_p10']} "
            f"y {s['demanda_p90']}).{porque}{extra}")


def _preguntar(prompt: str) -> str | None:
    cli = _cliente()
    if cli is None:
        return None
    try:
        from google.genai import types
        r = cli.models.generate_content(
            model=MODELO, contents=prompt,
            config=types.GenerateContentConfig(system_instruction=INSTRUCCIONES,
                                               temperature=0.3))
        return (r.text or "").strip() or None
    except Exception:
        return None


def explicar(s: dict) -> tuple[str, str]:
    """Devuelve (texto, fuente). fuente = 'gemini' o 'plantilla'."""
    datos = _datos_texto(s)
    txt = _preguntar(f"Datos del modelo:\n{datos}\n\nExplica la sugerencia al encargado.")
    if txt and _respeta_cifras(txt, datos):
        return txt, "gemini"
    return plantilla(s), "plantilla"


def responder(pregunta: str, sugerencias: list[dict],
              escenario_lluvia: list[dict] | None = None) -> tuple[str, str]:
    """Q&A sobre las sugerencias del día. Sin LLM, responde con los datos tal cual.
    escenario_lluvia: las mismas sugerencias recalculadas POR EL MODELO con lluvia."""
    datos = "\n".join(_datos_texto(s) for s in sugerencias)
    if escenario_lluvia:
        datos += "\n" + "\n".join(_datos_texto(s, "ESCENARIO SI LLUEVE. ")
                                  for s in escenario_lluvia)
    txt = _preguntar(f"Datos del modelo para hoy:\n{datos}\n\nPregunta del encargado: "
                     f"{pregunta}\nSi la pregunta pide una cifra que no está en los datos, "
                     "explica que el modelo no la entregó y sugiere ajustar a mano.")
    if txt and _respeta_cifras(txt, datos + pregunta):
        return txt, "gemini"
    lineas = [f"- {plantilla(s)}" for s in sugerencias]
    if escenario_lluvia and "llu" in pregunta.lower():
        lineas = [f"- **{s['producto']}**: {s['cantidad_sugerida']} sin lluvia → "
                  f"{e['cantidad_sugerida']} con {_num(e['factores']['lluvia_mm'])} mm"
                  for s, e in zip(sugerencias, escenario_lluvia)]
        return "Según el modelo, si llueve conviene producir:\n\n" + "\n".join(lineas), "plantilla"
    return ("El asistente de texto no está disponible ahora. Estas son las cifras del "
            "modelo para hoy:\n\n" + "\n".join(lineas), "plantilla")
