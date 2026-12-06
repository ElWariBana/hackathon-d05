"""Análisis del cierre del día: solo aritmética con lo que anota el encargado.

Lo usan la pestaña "Cierre del día" y el asistente de preguntas, para que ambos den
las mismas cifras. Aquí no hay IA: el asistente solo redacta lo que este módulo calcula.

Definiciones (todas con los precios y costos de docs/supuestos.md):
- Sobró: unidades producidas que no se vendieron. Se pierde su costo.
- Venta perdida estimada: si se agotó, lo que faltó para llegar a lo más probable que
  pronosticó el modelo, por el margen de cada unidad. Es una estimación conservadora.
- Pérdida del día = costo de lo que sobró + venta perdida estimada.
"""
from __future__ import annotations

import pandas as pd

SIN_HORA = "—"
HORAS = [SIN_HORA, "antes de las 10:00", "10:00 a 13:00", "13:00 a 17:00",
         "después de las 17:00"]


def pesos(x: float) -> str:
    return f"${x:,.0f}".replace(",", ".")


def _hora(valor) -> str:
    return valor if isinstance(valor, str) and valor not in ("", SIN_HORA) else ""


def analizar(cierre: pd.DataFrame, sugerencias: list[dict],
             precios: dict[str, tuple[float, float]]) -> dict:
    """cierre: tabla de la pestaña (Producto, Producido, Vendido, ¿Se agotó?, ¿A qué hora?)."""
    p50 = {s["producto"]: s["demanda_p50"] for s in sugerencias}
    filas, mensajes = [], []
    venta = sobra_u = agotados = faltan = 0
    sobra_costo = perdida_venta = 0.0

    for _, f in cierre.iterrows():
        prod, hecho = f["Producto"], int(f["Producido"])
        precio, costo = precios.get(prod, (0.0, 0.0))
        fila = {"producto": prod, "producido": hecho}

        if pd.isna(f["Vendido"]):
            faltan += 1
            fila["estado"] = "falta"
            mensajes.append(("⏳", f"**{prod}**: falta anotar cuánto se vendió."))
            filas.append(fila)
            continue

        vend = int(f["Vendido"])
        fila["vendido"] = vend
        if vend > hecho:
            fila["estado"] = "error"
            mensajes.append(("⚠️", f"**{prod}**: lo vendido ({vend}) es mayor que lo "
                                   f"producido ({hecho}). Revisa los números."))
            filas.append(fila)
            continue

        venta += vend * precio
        sobra = hecho - vend

        if bool(f["¿Se agotó?"]):
            agotados += 1
            hora = _hora(f["¿A qué hora?"])
            faltaron = max(p50.get(prod, 0) - vend, 0)
            perdida = faltaron * (precio - costo)
            perdida_venta += perdida
            fila.update(estado="agotado", hora=hora, faltaron=faltaron, perdida=perdida)
            cuando = f" ({hora})" if hora else ""
            est = (f" Se dejaron de ganar unos {pesos(perdida)} (estimado)." if faltaron > 0
                   else " Se perdieron ventas que no se pueden estimar con precisión.")
            nota = f" Ojo: anotaste que se agotó pero sobraron {sobra}." if sobra > 0 else ""
            mensajes.append(("🔴", f"**{prod}**: se agotó{cuando}. Hubo clientes que se "
                                   f"fueron sin comprar.{est}{nota}"))
        elif sobra > 0:
            sobra_u += sobra
            sobra_costo += sobra * costo
            fila.update(estado="sobra", sobra=sobra, sobra_costo=sobra * costo)
            mensajes.append(("🟡", f"**{prod}**: sobraron {sobra} "
                                   f"(≈ {pesos(sobra * costo)} en costo)."))
        else:
            fila["estado"] = "justo"
            mensajes.append(("🟢", f"**{prod}**: se vendió todo justo, sin agotarse."))
        filas.append(fila)

    return {"filas": filas, "mensajes": mensajes, "n": len(cierre), "faltan": faltan,
            "venta": venta, "sobra_u": sobra_u, "sobra_costo": sobra_costo,
            "agotados": agotados, "perdida_venta": perdida_venta,
            "perdida_total": sobra_costo + perdida_venta}


def texto_llm(an: dict) -> str:
    """Resumen del cierre para el asistente (ya calculado: él no debe sumar nada)."""
    if an["faltan"] == an["n"]:
        return "CIERRE DEL DÍA: el encargado aún no anotó lo vendido hoy."
    lineas = ["CIERRE DEL DÍA (lo que anotó el encargado hoy):"]
    for f in an["filas"]:
        base = f"- {f['producto']}: producido {f['producido']}"
        est = f.get("estado")
        if est == "falta":
            lineas.append(f"{base}, falta anotar lo vendido.")
        elif est == "error":
            lineas.append(f"{base}, lo anotado como vendido es inconsistente.")
        elif est == "agotado":
            hora = f" ({f['hora']})" if f.get("hora") else ""
            perd = (f"; venta perdida estimada {pesos(f['perdida'])}" if f["faltaron"] > 0
                    else "; hubo ventas perdidas que no se pueden estimar")
            lineas.append(f"{base}, vendido {f['vendido']}, se agotó{hora}{perd}.")
        elif est == "sobra":
            lineas.append(f"{base}, vendido {f['vendido']}, sobraron {f['sobra']} "
                          f"(costo {pesos(f['sobra_costo'])}).")
        else:
            lineas.append(f"{base}, vendido {f['vendido']}, sin sobrante.")
    lineas.append(
        f"TOTAL DEL DÍA: ventas {pesos(an['venta'])}; sobraron {an['sobra_u']} unidades "
        f"con costo {pesos(an['sobra_costo'])}; productos agotados {an['agotados']}; "
        f"venta perdida estimada por agotarse {pesos(an['perdida_venta'])} "
        "(es un mínimo: si se agotó, hubo clientes que se fueron aunque la estimación sea 0); "
        f"pérdida total estimada del día {pesos(an['perdida_total'])}.")
    return "\n".join(lineas)


def texto_respuesta(an: dict) -> str:
    """Respuesta directa (sin IA) sobre cómo fue el día. Respaldo del asistente."""
    if an["faltan"] == an["n"]:
        return ("Aún no anotas lo vendido hoy. Complétalo en la pestaña **Cierre del día** "
                "y te cuento cuánto se perdió.")
    lineas = ["**Así fue el cierre de hoy**", ""]
    lineas += [f"- {ic} {tx}" for ic, tx in an["mensajes"]]
    partes = []
    if an["sobra_u"]:
        partes.append(f"sobraron **{an['sobra_u']} unidades** que costaron "
                      f"**{pesos(an['sobra_costo'])}**")
    if an["agotados"]:
        if an["perdida_venta"] > 0:
            partes.append(f"se agotaron **{an['agotados']}** producto(s), con ventas perdidas "
                          f"estimadas en **{pesos(an['perdida_venta'])}** (como mínimo)")
        else:
            partes.append(f"se agotaron **{an['agotados']}** producto(s): hubo clientes que "
                          "se fueron sin comprar, pero no hay cómo estimar cuánto")
    if partes:
        lineas += ["", "**Lo que se perdió hoy:** " + " y ".join(partes) + ". "
                   f"Pérdida total estimada: **{pesos(an['perdida_total'])}**."]
    else:
        lineas += ["", "Hoy no sobró nada ni se agotó nada: no hubo pérdidas."]
    if an["faltan"]:
        lineas.append(f"\n_Faltan {an['faltan']} producto(s) por anotar._")
    return "\n".join(lineas)
