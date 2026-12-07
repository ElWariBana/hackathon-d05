"""App Streamlit: "¿Cuánto producir hoy?" · D05.

Pantalla para el encargado de la panadería: sugerencia por producto, rango esperado,
clima automático, explicación simple, cierre del día y un asistente que responde.
La IA sugiere, la persona decide.

Uso (desde la raíz del repo):  streamlit run app/main.py --server.headless true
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
import cierre_dia  # noqa: E402
import db  # noqa: E402
import llm  # noqa: E402
from cierre_dia import pesos  # noqa: E402

HOY = date(2026, 12, 5)        # día de la demo (el último dato de ventas es el 4-dic)
LLUVIA_ESCENARIO = 10.0        # mm para "¿qué pasa si llueve?" si hoy no se espera lluvia

st.set_page_config(page_title="¿Cuánto producir hoy?", page_icon="🥖", layout="wide")

st.markdown("""
<style>
  .block-container {padding-top: 2.2rem; max-width: 1280px;}
  header[data-testid="stHeader"] {background: transparent;}
  #MainMenu, footer, [data-testid="stDecoration"] {visibility: hidden;}
  h1 {font-weight: 800; letter-spacing: -.5px; margin-bottom: 0;}
  .fecha {font-size: 1.15rem; opacity: .75; margin: -4px 0 14px;}
  .stTabs [data-baseweb="tab-list"] {gap: 6px;}
  .stTabs [data-baseweb="tab"] {padding: 8px 16px; border-radius: 10px 10px 0 0; font-weight: 600;}
  [data-testid="stVerticalBlockBorderWrapper"] {border-radius: 16px;}
  .cifra {font-size: 3rem; font-weight: 800; line-height: 1; color: #1f2937;}
  .unid {font-size: .95rem; opacity: .65; margin-left: 6px; font-weight: 500;}
  .rango {margin: 6px 0 4px; font-size: .95rem; opacity: .8;}
  .chip {display:inline-block; padding: 2px 10px; margin: 2px 4px 2px 0; border-radius: 999px;
         background: rgba(180,83,9,.10); color: #92400e; font-size: .78rem; font-weight: 600;}
  .delta-up {color:#15803d; font-weight:700; font-size:1.05rem; margin-left:8px;}
  .delta-down {color:#1d4ed8; font-weight:700; font-size:1.05rem; margin-left:8px;}
  .clima {display:flex; align-items:center; gap:10px; padding:10px 14px; border-radius:12px;
          background: rgba(21,128,61,.09); font-size:.95rem; margin: 2px 0 8px;}
  .clima b {color:#15803d;}
  .riesgo {padding:8px 12px; border-radius:10px; font-size:.9rem; margin-top:6px;}
  .r-alto {background: rgba(220,38,38,.10);} .r-medio {background: rgba(217,119,6,.12);}
  .r-bajo {background: rgba(21,128,61,.10);}
  .plata {font-size:.82rem; opacity:.65; margin: 4px 0 12px;}
  [data-testid="stSidebar"] [data-testid="stAlert"] {background: rgba(180,83,9,.10); color: #92400e;}
  [data-testid="stSidebar"] [data-testid="stAlert"] p {color: #92400e;}
</style>
""", unsafe_allow_html=True)


# ---------- Login ----------
@st.cache_resource(show_spinner=False)
def _preparar_db() -> bool:
    db.iniciar()   # crea tablas y cuentas de prueba una sola vez por servidor
    return True


_preparar_db()


def pantalla_login() -> None:
    _, centro, _ = st.columns([1, 1.2, 1])
    with centro:
        st.title("🥖 ¿Cuánto producir hoy?")
        st.caption("Ingresa para ver y guardar la producción de tu local.")
        with st.form("login"):
            usuario = st.text_input("Usuario")
            clave = st.text_input("Contraseña", type="password")
            entrar = st.form_submit_button("Entrar", type="primary", width="stretch")
        if entrar:
            u = db.autenticar(usuario, clave)
            if u:
                st.session_state.user = u
                st.rerun()
            st.error("Usuario o contraseña incorrectos.")
        with st.expander("Cuentas de prueba (demo)"):
            for usr, clv, nombre, _local in db.USUARIOS_DEMO:
                st.markdown(f"- **{usr}** / `{clv}` · {nombre}")
            st.caption("Datos de ejemplo, sin personas reales.")


if "user" not in st.session_state:
    pantalla_login()
    st.stop()
USER = st.session_state.user
UID = USER["id"]


# ---------- Datos (todo viene de modelo/api.py) ----------
@st.cache_data(show_spinner=False, ttl=3 * 3600)
def obtener_clima(fecha: date) -> tuple[dict | None, str]:
    """Pronóstico real del día (solo días futuros); nunca rompe la app si falla."""
    try:
        return api.clima_pronosticado(fecha)
    except Exception:
        return None, "no disponible"


@st.cache_data(show_spinner=False)
def obtener_sugerencias(fecha: date, lluvia_mm: float) -> list[dict]:
    """Sugerencias del modelo; usa la temperatura real del pronóstico si existe."""
    clima_dia, _ = obtener_clima(fecha)
    temp = clima_dia["temp_c"] if clima_dia else None
    if lluvia_mm <= 0 and temp is None:
        return api.sugerir_dia(fecha)
    return [api.sugerir_produccion(fecha, p, lluvia_mm=float(lluvia_mm), temp_c=temp)
            for p in api.PRODUCTOS]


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


def riesgo_quiebre(q: int, s: dict) -> tuple[str, str, str, str]:
    """Riesgo de quedarse sin producto si se producen q unidades (compara con el rango)."""
    if q < s["demanda_p50"]:
        return "🔴", "alto", "r-alto", "lo más probable es que se acabe antes del cierre"
    if q < s["demanda_p90"]:
        return "🟡", "medio", "r-medio", "alcanza para un día normal; si viene más gente, se acaba"
    return "🟢", "bajo", "r-bajo", "alcanza incluso para un día bueno, pero puede sobrar"


def bloque_plata(q: int, s: dict) -> None:
    icono, nivel, clase, texto = riesgo_quiebre(q, s)
    st.markdown(f"<div class='riesgo {clase}'>{icono} <b>Riesgo de quedarte sin producto: "
                f"{nivel}</b><br>{texto}.</div>", unsafe_allow_html=True)
    pc = precios_costos().get(s["producto"])
    if pc:
        precio, costo = pc
        p50 = s["demanda_p50"]
        gan = (precio - costo) * min(q, p50) - costo * max(q - p50, 0)
        st.markdown(f"<div class='plata'>💰 Si se vende lo más probable ({p50}): ganancia "
                    f"≈ {pesos(gan)}. Cada unidad que falta deja de ganar {pesos(precio - costo)}; "
                    f"cada una que sobra pierde {pesos(costo)}.</div>", unsafe_allow_html=True)


# Lo guardado de este usuario se carga una vez por sesión y se escribe al instante.
if "decisiones" not in st.session_state:
    st.session_state.decisiones = db.cargar_decisiones(UID)  # (fecha, producto) -> dict
if "cierres" not in st.session_state:
    st.session_state.cierres = db.cargar_cierres(UID)        # fecha -> DataFrame del cierre
if "chat" not in st.session_state:
    st.session_state.chat = db.cargar_chat(UID)

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


# ---------- Barra lateral ----------
with st.sidebar:
    st.markdown(f"### 🥖 {USER['local']}")
    st.caption(f"👤 {USER['nombre']}")
    if st.button("Cerrar sesión", width="stretch"):
        st.session_state.clear()
        st.rerun()
    fecha = st.date_input("Día a planificar", value=HOY, min_value=date(2025, 6, 29),
                          max_value=HOY + timedelta(days=6), format="DD/MM/YYYY")
    st.divider()
    hechas = sum(1 for p in api.PRODUCTOS
                 if (fecha.isoformat(), p) in st.session_state.decisiones)
    st.metric("Productos decididos", f"{hechas} de {len(api.PRODUCTOS)}")
    st.progress(hechas / len(api.PRODUCTOS))
    st.divider()
    st.info("**Asistente automático.** Las cifras son sugerencias: la decisión final "
            "es tuya.", icon="🧑‍🍳")

st.title("¿Cuánto producir hoy?")
st.markdown(f"<div class='fecha'>{DIAS[fecha.weekday()].capitalize()} {fecha.day} de "
            f"{MESES[fecha.month - 1]} de {fecha.year}</div>", unsafe_allow_html=True)

tab_hoy, tab_cierre, tab_preg, tab_reg, tab_imp = st.tabs(
    ["📋 Hoy", "🌙 Cierre del día", "💬 Preguntar", "🗂️ Registro", "📈 Impacto"])


# ---------- Pestaña Hoy ----------
with tab_hoy:
    clima_dia, fuente_clima = obtener_clima(fecha)
    lluvia_auto = int(round(min(clima_dia["lluvia_mm"], 30))) if clima_dia else 0

    c_clima, c_lluvia = st.columns([3, 2], vertical_alignment="center")
    with c_clima:
        if clima_dia:
            if clima_dia["lluvia_mm"] < 0.5:
                msg = f"<b>Día seco</b>, {clima_dia['temp_c']:.0f} °C"
            else:
                msg = (f"<b>Lluvia esperada: {clima_dia['lluvia_mm']:.1f} mm</b>, "
                       f"{clima_dia['temp_c']:.0f} °C")
            st.markdown(f"<div class='clima'>☁️ <span>{msg} · pronóstico automático</span></div>",
                        unsafe_allow_html=True)
        elif fuente_clima == "no disponible":
            st.caption("⚠️ Sin conexión al pronóstico: ingresa la lluvia a mano.")
    lluvia = c_lluvia.slider("🌧️ Lluvia (mm)", 0, 30, lluvia_auto, 1, key=f"lluvia-{fecha}",
                             help="Se completa sola con el pronóstico. Cámbiala si sabes algo distinto.")

    with st.spinner("Preparando el modelo… la primera vez tarda ~40 segundos."):
        sugerencias = obtener_sugerencias(fecha, float(lluvia))
        base = obtener_sugerencias(fecha, 0.0) if lluvia > 0 else sugerencias
    base_por_prod = {s["producto"]: s for s in base}

    pendientes = [s for s in sugerencias
                  if (fecha.isoformat(), s["producto"]) not in st.session_state.decisiones]
    if pendientes and st.button("✅ Aceptar todas las sugerencias", type="primary"):
        for s in pendientes:
            escrito = int(st.session_state.get(f"cant-{fecha}-{lluvia}-{s['producto']}",
                                               s["cantidad_sugerida"]))
            d = dict(
                fecha=fecha.isoformat(), producto=s["producto"], lluvia_mm=lluvia,
                sugerida=s["cantidad_sugerida"], decidida=escrito,
                accion="aceptada" if escrito == s["cantidad_sugerida"] else "ajustada",
                hora=datetime.now().strftime("%H:%M"))
            st.session_state.decisiones[(fecha.isoformat(), s["producto"])] = d
            db.guardar_decision(UID, d)
        st.rerun()

    columnas = st.columns(3)
    for i, s in enumerate(sugerencias):
        prod = s["producto"]
        clave = (fecha.isoformat(), prod)
        decision = st.session_state.decisiones.get(clave)
        with columnas[i % 3]:
            with st.container(border=True):
                st.markdown(f"#### {prod}")
                dif = s["cantidad_sugerida"] - base_por_prod[prod]["cantidad_sugerida"]
                cambio = ""
                if lluvia > 0 and dif != 0:
                    clase = "delta-up" if dif > 0 else "delta-down"
                    cambio = f"<span class='{clase}'>{dif:+d} por lluvia</span>"
                st.markdown(
                    f"<div class='cifra'>{s['cantidad_sugerida']}"
                    f"<span class='unid'>unidades</span>{cambio}</div>"
                    f"<div class='rango'>Se espera vender entre <b>{s['demanda_p10']}</b> y "
                    f"<b>{s['demanda_p90']}</b> · lo más probable <b>{s['demanda_p50']}</b></div>",
                    unsafe_allow_html=True)
                chips = "".join(f"<span class='chip'>{f}</span>"
                                for f in llm.describir_factores(s.get("factores", {})))
                if chips:
                    st.markdown(chips, unsafe_allow_html=True)
                if s.get("produccion_ojo") is not None:
                    st.caption(f"Producido “a ojo” ese día: {s['produccion_ojo']}")
                    real = api.demanda_real(fecha, prod)
                    if real is not None:
                        if real > s["demanda_p90"]:
                            st.caption(f"📌 Ese día se pidió {real}: un evento puntual "
                                       "fuera del rango. Ahí el encargado ajusta a mano.")
                        else:
                            st.caption(f"📌 Ese día se pidió {real} (dentro de lo esperado).")

                if st.toggle("¿Por qué?", key=f"porque-{prod}"):
                    with st.spinner("Redactando…"):
                        texto, fuente = obtener_explicacion(s)
                    st.markdown(texto)

                if decision:
                    icono = "✅" if decision["accion"] == "aceptada" else "✏️"
                    st.success(f"{icono} {decision['accion'].capitalize()}: "
                               f"**{decision['decidida']}** unidades")
                    bloque_plata(int(decision["decidida"]), s)
                    if st.button("Cambiar", key=f"cambiar-{prod}"):
                        del st.session_state.decisiones[clave]
                        db.borrar_decision(UID, *clave)
                        st.rerun()
                else:
                    cantidad = st.number_input(
                        "Cantidad a producir", min_value=0,
                        value=int(s["cantidad_sugerida"]), step=1,
                        key=f"cant-{fecha}-{lluvia}-{prod}")
                    ajustada = cantidad != s["cantidad_sugerida"]
                    bloque_plata(int(cantidad), s)
                    a, b = st.columns([3, 2], vertical_alignment="center")
                    if a.button("✏️ Guardar ajuste" if ajustada else "✅ Aceptar",
                                key=f"ok-{prod}", type="primary", width="stretch"):
                        d = dict(
                            fecha=fecha.isoformat(), producto=prod, lluvia_mm=lluvia,
                            sugerida=s["cantidad_sugerida"], decidida=int(cantidad),
                            accion="ajustada" if ajustada else "aceptada",
                            hora=datetime.now().strftime("%H:%M"))
                        st.session_state.decisiones[clave] = d
                        db.guardar_decision(UID, d)
                        st.rerun()
                    if ajustada:
                        b.caption(f"{cantidad - s['cantidad_sugerida']:+d} vs. sugerido")


# ---------- Pestaña Cierre del día ----------
cierre_actual = None   # lo usa también el asistente
with tab_cierre:
    st.caption("Al cerrar el local, anota cuánto vendiste de cada producto y si se acabó. "
               "Toma un minuto y le enseña al asistente cómo fue el día real.")
    guardado = st.session_state.cierres.get(fecha.isoformat())
    guardado = guardado.set_index("Producto") if guardado is not None else pd.DataFrame()
    filas = []
    for s in base:
        dec = st.session_state.decisiones.get((fecha.isoformat(), s["producto"]))
        producido = int(dec["decidida"]) if dec else int(s["cantidad_sugerida"])
        fila = {"Producto": s["producto"], "Producido": producido,
                "Vendido": None, "¿Se agotó?": False, "¿A qué hora?": cierre_dia.SIN_HORA}
        if not guardado.empty and s["producto"] in guardado.index:   # cierre ya guardado
            g = guardado.loc[s["producto"]]
            fila.update({"Producido": int(g["Producido"]), "Vendido": int(g["Vendido"]),
                         "¿Se agotó?": bool(g["¿Se agotó?"]), "¿A qué hora?": g["¿A qué hora?"]})
        filas.append(fila)
    if not any((fecha.isoformat(), s["producto"]) in st.session_state.decisiones
               for s in base):
        st.info("Aún no decides la producción de hoy: se usa la cantidad sugerida como "
                "“Producido”. Puedes corregirla en la tabla.", icon="ℹ️")

    cierre = st.data_editor(
        pd.DataFrame(filas).astype({"Vendido": "Int64"}), key=f"cierre-{fecha}",
        hide_index=True, width="stretch", disabled=["Producto"],
        column_config={
            "Producido": st.column_config.NumberColumn(min_value=0, step=1),
            "Vendido": st.column_config.NumberColumn(min_value=0, step=1),
            "¿Se agotó?": st.column_config.CheckboxColumn(),
            "¿A qué hora?": st.column_config.SelectboxColumn(
                options=cierre_dia.HORAS, required=True,
                help="Si se agotó, ¿cuándo? Ayuda a estimar cuántos clientes se fueron."),
        })

    an = cierre_dia.analizar(cierre, base, precios_costos())
    cierre_actual = an

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Ventas del día", pesos(an["venta"]))
    m2.metric("Sobró (merma)", f"{an['sobra_u']:.0f} u", pesos(an["sobra_costo"]) + " en costo",
              delta_color="off")
    m3.metric("Productos agotados", an["agotados"])
    m4.metric("Pérdida estimada", pesos(an["perdida_total"]),
              help="Costo de lo que sobró + lo que se dejó de ganar por agotarse (estimado "
                   "contra lo más probable que pronosticó el modelo).")
    for icono, txt in an["mensajes"]:
        st.markdown(f"{icono} {txt}")

    if st.button("💾 Guardar cierre del día", type="primary", disabled=an["faltan"] > 0,
                 help="Anota lo vendido de todos los productos para guardar." if an["faltan"] else None):
        st.session_state.cierres[fecha.isoformat()] = cierre.assign(fecha=fecha.isoformat())
        db.guardar_cierre(UID, fecha.isoformat(), cierre)
        st.success("Cierre guardado. Lo encuentras en **Registro**.")
    st.caption("Pregúntale al asistente (pestaña **Preguntar**): “¿cuánto perdí hoy?”.")


# ---------- Pestaña Preguntar ----------
with tab_preg:
    st.caption("Pregunta en tus palabras. El asistente solo usa las cifras del modelo y "
               "lo que anotaste en el cierre.")
    ejemplos = ["¿Cuánto perdí hoy?", "¿Qué pasa si llueve?", "¿Qué producto tiene más incertidumbre?"]
    elegido = None
    for c, e in zip(st.columns(len(ejemplos)), ejemplos):
        if c.button(e, width="stretch"):
            elegido = e
    pregunta = st.chat_input("Escribe tu pregunta…") or elegido
    if pregunta:
        with st.spinner("Pensando…"):
            mm = float(lluvia) if lluvia > 0 else LLUVIA_ESCENARIO
            escenario = obtener_sugerencias(fecha, mm)
            resp, fuente = llm.responder(
                pregunta, base, escenario,
                cierre_llm=cierre_dia.texto_llm(an),
                cierre_resp=cierre_dia.texto_respuesta(an))
        st.session_state.chat += [("user", pregunta), ("assistant", resp)]
        db.guardar_mensaje(UID, "user", pregunta)
        db.guardar_mensaje(UID, "assistant", resp)
    for rol, txt in st.session_state.chat:
        with st.chat_message(rol):
            st.markdown(txt)


# ---------- Pestaña Registro ----------
with tab_reg:
    st.caption("Lo que decidió el encargado y los cierres de cada día.")
    st.markdown("**Decisiones de producción**")
    if st.session_state.decisiones:
        reg = pd.DataFrame(st.session_state.decisiones.values())
        st.dataframe(reg, hide_index=True, width="stretch")
        st.download_button("⬇️ Descargar decisiones (CSV)", reg.to_csv(index=False).encode("utf-8"),
                           "decisiones_d05.csv", "text/csv")
    else:
        st.info("Aún no hay decisiones. Acepta o ajusta en la pestaña **Hoy**.")

    st.markdown("**Cierres del día**")
    if st.session_state.cierres:
        cie = pd.concat(st.session_state.cierres.values(), ignore_index=True)
        cie = pd.DataFrame({
            "fecha": cie["fecha"], "producto": cie["Producto"],
            "produccion": cie["Producido"], "ventas": cie["Vendido"],
            "merma": (cie["Producido"] - cie["Vendido"]).clip(lower=0).where(
                ~cie["¿Se agotó?"], 0),
            "quiebre": cie["¿Se agotó?"].astype(int), "hora_quiebre": cie["¿A qué hora?"]})
        st.dataframe(cie, hide_index=True, width="stretch")
        st.download_button("⬇️ Descargar cierres (CSV)", cie.to_csv(index=False).encode("utf-8"),
                           "cierres_d05.csv", "text/csv")
    else:
        st.info("Aún no hay cierres. Regístralos en **Cierre del día**.")


# ---------- Pestaña Impacto ----------
with tab_imp:
    st.caption("Prueba con 95 días que el modelo no vio: ¿qué habría pasado produciendo con "
               "el asistente en vez de “a ojo”?")
    t = obtener_backtest()
    k = st.columns(4)
    for col, (nombre, clave) in zip(k, [("Venta perdida", "venta_perdida_%"),
                                        ("Merma", "merma_%"),
                                        ("Días con quiebre", "dias_con_quiebre_%")]):
        ojo, mod = t[f"{clave} ojo"], t[f"{clave} modelo"]
        col.metric(nombre, f"{mod:.1f} %".replace(".", ","),
                   f"{mod - ojo:+.1f} pts vs. a ojo ({ojo:.1f} %)".replace(".", ",")
                   .replace("vs,", "vs."),
                   delta_color="inverse")
    u_ojo, u_mod = t["utilidad ojo"], t["utilidad modelo"]
    k[3].metric("Utilidad del período", pesos(u_mod),
                f"{100 * (u_mod / u_ojo - 1):+.1f} % vs. a ojo".replace(".", ",")
                .replace("vs,", "vs."))
    st.caption("Resultados con datos de ventas simulados: sirven para demostrar el método, "
               "no son mediciones de un local real. Ningún modelo anticipa un encargo grande "
               "o un evento puntual: ahí el encargado ajusta a mano.")

st.divider()
st.caption("🥖 Hackathon del Comercio 2026 · D05 · La IA sugiere, tú decides.")
