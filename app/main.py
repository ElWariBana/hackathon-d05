"""App Streamlit (T9): "¿Cuánto producir hoy?" · D05.

Pantalla para el encargado de la panadería: sugerencia por producto, rango de
confianza, control de lluvia, explicación simple y botón Aceptar / Ajustar.
La IA sugiere, la persona decide.

Uso (desde la raíz del repo):  streamlit run app/main.py
La primera ejecución tarda ~40 s (el modelo se entrena y queda guardado).
"""
from __future__ import annotations

import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "app"))

from modelo import api  # noqa: E402  (contrato con A: solo se usan sus funciones)
import llm  # noqa: E402

HOY = date(2026, 12, 5)        # día de la demo (el último dato de ventas es el 4-dic)
LLUVIA_ESCENARIO = 10.0        # mm usados para "¿qué pasa si llueve?" si no se eligió lluvia

st.set_page_config(page_title="¿Cuánto producir hoy? · D05", page_icon="🥖", layout="wide")

st.markdown("""
<style>
.cifra {font-size:2.6rem; font-weight:700; line-height:1.1;}
.rango {opacity:.75; font-size:.95rem;}
.chip {display:inline-block; padding:2px 10px; margin:2px 4px 2px 0; border-radius:999px;
       background:rgba(128,128,128,.15); font-size:.8rem;}
.delta-up {color:#1a7f37; font-weight:600; font-size:1.1rem;}
.delta-down {color:#1f6feb; font-weight:600; font-size:1.1rem;}
</style>
""", unsafe_allow_html=True)


# ---------- Datos (todo viene de modelo/api.py) ----------
@st.cache_data(show_spinner=False)
def obtener_sugerencias(fecha: date, lluvia_mm: float) -> list[dict]:
    """Sin lluvia elegida usa sugerir_dia; con lluvia, el modelo recalcula cada producto."""
    # temperatura real del pronóstico si existe (días futuros); si no, la típica del mes
    clima_dia, _ = obtener_clima(fecha)
    temp = clima_dia["temp_c"] if clima_dia else None
    if lluvia_mm <= 0 and temp is None:
        return api.sugerir_dia(fecha)
    return [api.sugerir_produccion(fecha, p, lluvia_mm=float(lluvia_mm), temp_c=temp)
            for p in api.PRODUCTOS]


@st.cache_data(show_spinner=False, ttl=3 * 3600)
def obtener_clima(fecha: date) -> tuple[dict | None, str]:
    """Pronóstico real del día (solo días futuros); nunca rompe la app si falla."""
    try:
        return api.clima_pronosticado(fecha)
    except Exception:
        return None, "no disponible"


@st.cache_data(show_spinner=False)
def obtener_explicacion(s: dict) -> tuple[str, str]:
    return llm.explicar(s)


@st.cache_data(show_spinner=False)
def obtener_backtest() -> pd.Series:
    return api.resultados_backtest().iloc[0]


@st.cache_data(show_spinner=False)
def precios_costos() -> dict[str, tuple[float, float]]:
    """Precio y costo por producto (supuestos del equipo, se leen del CSV sintético)."""
    d = pd.read_csv(RAIZ / "datos" / "ventas_sinteticas.csv",
                    usecols=["producto", "precio", "costo"])
    return {p: (float(g["precio"].iloc[-1]), float(g["costo"].iloc[-1]))
            for p, g in d.groupby("producto")}


def pesos(x: float) -> str:
    return f"${x:,.0f}".replace(",", ".")


def riesgo_quiebre(q: int, s: dict) -> tuple[str, str, str]:
    """Riesgo de quedarse sin producto si se producen q unidades.
    Solo compara q con el rango que entrega el modelo (no calcula probabilidades nuevas)."""
    if q < s["demanda_p50"]:
        return "🔴", "alto", "lo más probable es que se acabe antes del cierre"
    if q < s["demanda_p90"]:
        return "🟡", "medio", "alcanza para un día normal; si viene más gente, se acaba"
    return "🟢", "bajo", "alcanza incluso para un día bueno, pero es más probable que sobre"


def bloque_plata(q: int, s: dict) -> None:
    """Riesgo + plata en juego para la cantidad q (la sugerida o la que puso el encargado)."""
    icono, nivel, texto = riesgo_quiebre(q, s)
    st.markdown(f"{icono} **Riesgo de quedarte sin producto: {nivel}** · {texto}.")
    pc = precios_costos().get(s["producto"])
    if pc:
        precio, costo = pc
        margen = precio - costo
        p50 = s["demanda_p50"]
        gan = margen * min(q, p50) - costo * max(q - p50, 0)
        st.caption(f"💰 Si se vende lo más probable ({p50}): ganancia ≈ {pesos(gan)}. "
                   f"Cada unidad que falta deja de ganar {pesos(margen)}; "
                   f"cada una que sobra pierde {pesos(costo)}.")


HORAS_QUIEBRE = ["", "antes de las 10:00", "10:00 a 13:00", "13:00 a 17:00",
                 "después de las 17:00"]

if "decisiones" not in st.session_state:
    st.session_state.decisiones = {}  # (fecha, producto) -> dict
if "cierres" not in st.session_state:
    st.session_state.cierres = {}     # fecha -> DataFrame del cierre
if "chat" not in st.session_state:
    st.session_state.chat = []


# ---------- Barra lateral ----------
with st.sidebar:
    st.header("🥖 Panadería de barrio")
    st.caption("Caso ilustrativo con datos 100 % sintéticos.")
    fecha = st.date_input("Día a planificar", value=HOY, min_value=date(2025, 6, 29),
                          max_value=HOY + timedelta(days=6), format="DD/MM/YYYY")
    st.divider()
    st.warning("**Asistente automático.** Las cifras son sugerencias: "
               "la decisión final es del encargado.", icon="🧑‍🍳")
    if llm.hay_llm():
        st.success(f"Explicaciones con Gemini ({llm.MODELO}).", icon="✨")
    else:
        st.info("Explicaciones con plantilla (sin clave de Gemini).", icon="📝")

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]

st.title("¿Cuánto producir hoy?")
st.markdown(f"#### {DIAS[fecha.weekday()].capitalize()} {fecha.day} de "
            f"{MESES[fecha.month - 1]} de {fecha.year}")

tab_hoy, tab_cierre, tab_preg, tab_reg, tab_imp = st.tabs(
    ["📋 Hoy", "🌙 Cierre del día", "💬 Preguntar", "🗂️ Registro", "📈 Impacto"])


# ---------- Pestaña Hoy ----------
with tab_hoy:
    c_lluvia, c_info = st.columns([2, 3])
    # Pronóstico real (Open-Meteo) para días futuros: precarga el slider, pero el encargado
    # puede corregirlo. En días con historial el clima ya está en los datos (valor 0 = base).
    clima_dia, fuente_clima = obtener_clima(fecha)
    lluvia_auto = int(round(min(clima_dia["lluvia_mm"], 30))) if clima_dia else 0
    lluvia = c_lluvia.slider("🌧️ Lluvia pronosticada (mm)", 0, 30, lluvia_auto, 1,
                             key=f"lluvia-{fecha}",
                             help="Se precarga con el pronóstico real del día (Open-Meteo). "
                                  "Puedes corregirla. 0 = sin lluvia. El modelo recalcula la sugerencia.")
    if clima_dia:
        seco = clima_dia["lluvia_mm"] < 0.5
        estado = ("día seco: no se espera lluvia" if seco
                  else f"lluvia esperada: {clima_dia['lluvia_mm']:.1f} mm")
        c_lluvia.success(f"☁️ **Clima automático** (Open-Meteo, Santiago): {estado}, "
                         f"{clima_dia['temp_c']:.0f} °C. El modelo ya lo usa; "
                         f"puedes corregirlo con el control.", icon="✅")
    elif fuente_clima == "no disponible":
        c_lluvia.caption("⚠️ Sin conexión al pronóstico: ingresa la lluvia a mano.")
    c_info.caption("Revisa cada producto: acepta la sugerencia o ajústala según lo que "
                   "sabes del día (un encargo, un evento, etc.). El rango muestra entre "
                   "cuánto se espera vender.")

    with st.spinner("Preparando el modelo… la primera vez tarda ~40 segundos."):
        sugerencias = obtener_sugerencias(fecha, float(lluvia))
        base = obtener_sugerencias(fecha, 0.0) if lluvia > 0 else sugerencias
    base_por_prod = {s["producto"]: s for s in base}

    pendientes = [s for s in sugerencias
                  if (fecha.isoformat(), s["producto"]) not in st.session_state.decisiones]
    if pendientes and st.button("✅ Aceptar todas las sugerencias"):
        for s in pendientes:
            # respeta lo que el encargado ya escribió en la casilla (aunque no lo guardara)
            escrito = int(st.session_state.get(f"cant-{fecha}-{lluvia}-{s['producto']}",
                                               s["cantidad_sugerida"]))
            st.session_state.decisiones[(fecha.isoformat(), s["producto"])] = dict(
                fecha=fecha.isoformat(), producto=s["producto"], lluvia_mm=lluvia,
                sugerida=s["cantidad_sugerida"], decidida=escrito,
                accion="aceptada" if escrito == s["cantidad_sugerida"] else "ajustada",
                hora=datetime.now().strftime("%H:%M"))
        st.rerun()

    columnas = st.columns(3)
    for i, s in enumerate(sugerencias):
        prod = s["producto"]
        clave = (fecha.isoformat(), prod)
        decision = st.session_state.decisiones.get(clave)
        with columnas[i % 3]:
            with st.container(border=True):
                st.subheader(prod)
                # cambio por lluvia (ambas cifras salen del modelo)
                dif = s["cantidad_sugerida"] - base_por_prod[prod]["cantidad_sugerida"]
                cambio = ""
                if lluvia > 0 and dif != 0:
                    clase = "delta-up" if dif > 0 else "delta-down"
                    cambio = f" <span class='{clase}'>{dif:+d} por lluvia</span>"
                st.markdown(
                    f"<div class='cifra'>{s['cantidad_sugerida']}{cambio}</div>"
                    f"<div class='rango'>unidades sugeridas · se espera vender entre "
                    f"{s['demanda_p10']} y {s['demanda_p90']} (lo más probable "
                    f"{s['demanda_p50']})</div>", unsafe_allow_html=True)
                chips = "".join(f"<span class='chip'>{f}</span>"
                                for f in llm.describir_factores(s.get("factores", {})))
                if chips:
                    st.markdown(chips, unsafe_allow_html=True)
                if s.get("produccion_ojo") is not None:
                    st.caption(f"Producido “a ojo” ese día: {s['produccion_ojo']}")
                    # día ya ocurrido: se compara con lo que realmente se pidió
                    real = api.demanda_real(fecha, prod)
                    if real is not None:
                        if real > s["demanda_p90"]:
                            st.caption(f"📌 Ese día se pidió {real}: un evento puntual "
                                       "fuera del rango. Ahí el encargado ajusta a mano.")
                        else:
                            st.caption(f"📌 Ese día se pidió {real} (dentro de lo esperado).")

                # la explicación se pide solo al abrirla (ahorra llamadas a Gemini)
                if st.toggle("¿Por qué?", key=f"porque-{prod}"):
                    with st.spinner("Redactando…"):
                        texto, fuente = obtener_explicacion(s)
                    st.markdown(texto)
                    st.caption("✨ Redactado por Gemini con las cifras del modelo"
                               if fuente == "gemini" else "📝 Explicación automática")

                if decision:
                    icono = "✅" if decision["accion"] == "aceptada" else "✏️"
                    st.success(f"{icono} {decision['accion'].capitalize()}: "
                               f"**{decision['decidida']}** unidades")
                    bloque_plata(int(decision["decidida"]), s)
                    if st.button("Cambiar", key=f"cambiar-{prod}"):
                        del st.session_state.decisiones[clave]
                        st.rerun()
                else:
                    cantidad = st.number_input(
                        "Cantidad a producir", min_value=0,
                        value=int(s["cantidad_sugerida"]), step=1,
                        key=f"cant-{fecha}-{lluvia}-{prod}")
                    ajustada = cantidad != s["cantidad_sugerida"]
                    bloque_plata(int(cantidad), s)  # se actualiza al cambiar la cantidad
                    a, b = st.columns([3, 2])
                    if a.button("✏️ Guardar ajuste" if ajustada else "✅ Aceptar",
                                key=f"ok-{prod}", type="primary", width="stretch"):
                        st.session_state.decisiones[clave] = dict(
                            fecha=fecha.isoformat(), producto=prod, lluvia_mm=lluvia,
                            sugerida=s["cantidad_sugerida"], decidida=int(cantidad),
                            accion="ajustada" if ajustada else "aceptada",
                            hora=datetime.now().strftime("%H:%M"))
                        st.rerun()
                    if ajustada:
                        b.caption(f"{cantidad - s['cantidad_sugerida']:+d} vs. sugerido")

    hechas = sum(1 for s in sugerencias
                 if (fecha.isoformat(), s["producto"]) in st.session_state.decisiones)
    st.caption(f"Decididos: {hechas} de {len(sugerencias)} productos.")


# ---------- Pestaña Cierre del día ----------
with tab_cierre:
    st.caption("Al cerrar el local, anota cuánto vendiste de cada producto y si se acabó. "
               "Toma un minuto y es lo que le enseña al asistente cómo fue el día real: "
               "si se agotó, la demanda fue mayor que lo vendido.")
    filas = []
    for s in base:
        dec = st.session_state.decisiones.get((fecha.isoformat(), s["producto"]))
        producido = int(dec["decidida"]) if dec else int(s["cantidad_sugerida"])
        filas.append({"Producto": s["producto"], "Producido": producido,
                      "Vendido": None, "¿Se agotó?": False, "¿A qué hora?": ""})
    if not any((fecha.isoformat(), s["producto"]) in st.session_state.decisiones
               for s in base):
        st.info("Aún no decides la producción de hoy: se usa la cantidad sugerida como "
                "“Producido”. Puedes corregirla en la tabla.", icon="ℹ️")

    cierre = st.data_editor(
        pd.DataFrame(filas).astype({"Vendido": "Int64"}), key=f"cierre-{fecha}", hide_index=True, width="stretch",
        disabled=["Producto"],
        column_config={
            "Producido": st.column_config.NumberColumn(min_value=0, step=1),
            "Vendido": st.column_config.NumberColumn(min_value=0, step=1),
            "¿Se agotó?": st.column_config.CheckboxColumn(),
            "¿A qué hora?": st.column_config.SelectboxColumn(
                options=HORAS_QUIEBRE, help="Si se agotó, ¿cuándo? Ayuda a estimar "
                                            "cuántos clientes se fueron sin comprar."),
        })

    # Resultado del día (solo aritmética con lo que anotó el encargado)
    pc = precios_costos()
    total_sobra = total_costo_sobra = total_venta = 0.0
    mensajes = []
    for _, f in cierre.iterrows():
        prod, hecho = f["Producto"], int(f["Producido"])
        if pd.isna(f["Vendido"]):
            mensajes.append(("⏳", f"**{prod}**: falta anotar cuánto se vendió."))
            continue
        vend = int(f["Vendido"])
        precio, costo = pc.get(prod, (0.0, 0.0))
        total_venta += vend * precio
        if vend > hecho:
            mensajes.append(("⚠️", f"**{prod}**: vendido ({vend}) es mayor que lo "
                                   f"producido ({hecho}). Revisa los números."))
            continue
        sobra = hecho - vend
        if f["¿Se agotó?"]:
            cuando = f" ({f['¿A qué hora?']})" if f["¿A qué hora?"] else ""
            nota = (f" Ojo: anotaste que se agotó pero sobraron {sobra}."
                    if sobra > 0 else "")
            mensajes.append(("🔴", f"**{prod}**: se agotó{cuando}. Hubo clientes que se "
                                   f"fueron sin comprar: se registra que la demanda fue "
                                   f"mayor a {vend}.{nota}"))
        elif sobra > 0:
            total_sobra += sobra
            total_costo_sobra += sobra * costo
            mensajes.append(("🟡", f"**{prod}**: sobraron {sobra} "
                                   f"(≈ {pesos(sobra * costo)} en costo)."))
        else:
            mensajes.append(("🟢", f"**{prod}**: se vendió todo justo, sin agotarse."))

    m1, m2, m3 = st.columns(3)
    m1.metric("Ventas del día", pesos(total_venta))
    m2.metric("Sobró (merma)", f"{total_sobra:.0f} u", pesos(total_costo_sobra) + " en costo",
              delta_color="off")
    m3.metric("Productos que se agotaron", int(cierre["¿Se agotó?"].sum()))
    for icono, txt in mensajes:
        st.markdown(f"{icono} {txt}")

    faltan = int(cierre["Vendido"].isna().sum())
    if st.button("💾 Guardar cierre del día", type="primary", disabled=faltan > 0,
                 help="Anota lo vendido de todos los productos para guardar." if faltan else None):
        st.session_state.cierres[fecha.isoformat()] = cierre.assign(fecha=fecha.isoformat())
        st.success("Cierre guardado. Lo encuentras en **Registro**.")
    st.caption("En el piloto, este registro diario (con los días en que se agotó) es el que "
               "se usa para reentrenar el modelo y medir merma y venta perdida antes/después.")


# ---------- Pestaña Preguntar ----------
with tab_preg:
    st.caption("Pregunta en tus palabras. El asistente solo usa las cifras del modelo; "
               "no inventa números.")
    ejemplos = ["¿Por qué tengo que hacer más empanadas hoy?",
                "¿Qué producto tiene más incertidumbre hoy?",
                "¿Qué pasa si llueve?"]
    elegido = None
    for c, e in zip(st.columns(len(ejemplos)), ejemplos):
        if c.button(e, width="stretch"):
            elegido = e
    pregunta = st.chat_input("Escribe tu pregunta…") or elegido
    if pregunta:
        with st.spinner("Pensando…"):
            mm = float(lluvia) if lluvia > 0 else LLUVIA_ESCENARIO
            escenario = obtener_sugerencias(fecha, mm)
            resp, fuente = llm.responder(pregunta, base, escenario)
        st.session_state.chat += [("user", pregunta), ("assistant", resp)]
    for rol, txt in st.session_state.chat:
        with st.chat_message(rol):
            st.markdown(txt)


# ---------- Pestaña Registro ----------
with tab_reg:
    st.caption("Lo que decidió el encargado. Al cierre del día se anota lo vendido y "
               "lo que sobró: con eso el modelo se recalibra.")
    if st.session_state.decisiones:
        reg = pd.DataFrame(st.session_state.decisiones.values())
        st.dataframe(reg, hide_index=True, width="stretch")
        st.download_button("⬇️ Descargar CSV", reg.to_csv(index=False).encode("utf-8"),
                           "decisiones_d05.csv", "text/csv")
    else:
        st.info("Aún no hay decisiones. Acepta o ajusta en la pestaña **Hoy**.")

    st.markdown("**Cierres del día**")
    if st.session_state.cierres:
        cie = pd.concat(st.session_state.cierres.values(), ignore_index=True)
        # mismo formato que los datos del modelo: produccion, ventas, merma, quiebre
        cie = pd.DataFrame({
            "fecha": cie["fecha"], "producto": cie["Producto"],
            "produccion": cie["Producido"], "ventas": cie["Vendido"],
            "merma": (cie["Producido"] - cie["Vendido"]).clip(lower=0).where(
                ~cie["¿Se agotó?"], 0),
            "quiebre": cie["¿Se agotó?"].astype(int), "hora_quiebre": cie["¿A qué hora?"]})
        st.dataframe(cie, hide_index=True, width="stretch")
        st.download_button("⬇️ Descargar cierres (CSV)",
                           cie.to_csv(index=False).encode("utf-8"),
                           "cierres_d05.csv", "text/csv")
    else:
        st.info("Aún no hay cierres. Regístralos en **Cierre del día**.")


# ---------- Pestaña Impacto ----------
with tab_imp:
    st.caption("Prueba con datos sintéticos que el modelo no vio: ¿qué habría pasado "
               "produciendo con el asistente en vez de “a ojo”?")
    if True:  # el resultado está precalculado (modelo/backtest_resumen.json): es instantáneo
        t = obtener_backtest()
        k = st.columns(4)
        for col, (nombre, clave) in zip(k, [("Venta perdida", "venta_perdida_%"),
                                            ("Merma", "merma_%"),
                                            ("Días con quiebre", "dias_con_quiebre_%")]):
            ojo, mod = t[f"{clave} ojo"], t[f"{clave} modelo"]
            col.metric(nombre, f"{mod:.1f} %", f"{mod - ojo:+.1f} pts vs. a ojo ({ojo:.1f} %)",
                       delta_color="inverse")
        u_ojo, u_mod = t["utilidad ojo"], t["utilidad modelo"]
        k[3].metric("Utilidad del período", f"${u_mod:,.0f}".replace(",", "."),
                    f"{100 * (u_mod / u_ojo - 1):+.1f} % vs. a ojo")
        st.caption("Período de prueba: 95 días (1-sep a 4-dic-2026) que el modelo no vio. "
                   "Datos inventados para demostrar el método; no son resultados reales. "
                   "El clima se usa observado (pronóstico perfecto). "
                   "Ningún modelo anticipa eventos puntuales (un encargo grande): ahí el "
                   "encargado ajusta a mano.")

st.divider()
st.caption("D05 · Hackathon del Comercio 2026 · Asistente automático: la IA sugiere, "
           "tú decides. Datos 100 % sintéticos.")
