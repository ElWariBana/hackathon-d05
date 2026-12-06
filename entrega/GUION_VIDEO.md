# Guion del video · Yeraldis · D05 (máx. 2:00)

**Quién graba:** Bastian (pantalla y voz). **Duración objetivo: 1:55** (el límite es 2:00).
**Cifras verificadas en la app el 6-dic** (fecha de la demo: sábado 5-dic, clima real de Open-Meteo: día seco, 20 °C). Si en pantalla aparece otra cifra, **di la que ves**, no la del guion.

> Lectura calmada: ~2,2 palabras por segundo. El texto hablado tiene ~240 palabras. Si te pasas, borra las frases marcadas *(recortable)*.

---

## Preparación (antes de grabar)
1. Abrir una terminal en la carpeta `hackathon-d05` y correr: `.venv\Scripts\streamlit run app/main.py`
2. Abrir **http://localhost:8501** en el navegador, pantalla completa (**F11**), zoom **110 %** (Ctrl +).
3. Esperar a que carguen las tarjetas (la primera vez puede tardar 1-2 min; después ~4 s).
4. Revisar: barra lateral con **05/12/2026**, franja verde **"Día seco, 20 °C · pronóstico automático"**, lluvia en **0**, "Productos decididos **0 de 5**".
5. Si ya probaste la app antes: **F5** para empezar limpio (borra decisiones y cierre).
6. Silenciar notificaciones (Windows: modo "No molestar"). Cerrar pestañas con datos personales.
7. Grabar con **Clipchamp** (viene con Windows 11: *Grabar → Pantalla y cámara*, elegir la pestaña del navegador y el micrófono). Alternativa: **Win + Alt + R** (Xbox Game Bar).

---

## TOMA 1 · 0:00 – 1:12 (una sola grabación)

### 0:00 – 0:12 · Gancho
**Pantalla:** la app, pestaña "Hoy", sin tocar nada.
**Decir:**
> "Una panadería de barrio no puede volver a hornear a mediodía. Si el pan se acaba, esa venta se perdió. Y hoy, cuánto hacer… se decide a ojo."

### 0:12 – 0:25 · Problema
**Pantalla:** igual.
**Decir:**
> "Hablamos con tres negocios. Uno nos dijo: *siempre llegan vecinos a comprar más, y ya no queda*. En nuestro caso simulado, producir a ojo pierde el 9 % de la venta."

### 0:25 – 1:12 · Demo de "Hoy"
| # | Hacer en pantalla | Decir |
|---|---|---|
| 1 | Señalar con el mouse la **franja verde** "Día seco, 20 °C" | "Cada mañana, la app dice cuánto producir. Ya trae el pronóstico del tiempo: hoy, día seco." |
| 2 | Señalar la tarjeta **Marraqueta: 273**, luego "entre **242** y **289**" | "Marraquetas: 273. Se espera vender entre 242 y 289. El modelo pondera qué cuesta más: que falte o que sobre." |
| 3 | Activar **"¿Por qué?"** en Marraqueta (aparece el texto) | "Y explica por qué, con las cifras del modelo, sin inventar números." |
| 4 | En **Empanada**, cambiar la cantidad de **273 a 250** (escribir y Enter). Aparece el recuadro **rojo**: "Riesgo… **alto**" | "Si yo decido hacer solo 250 empanadas, me avisa: riesgo alto de quedarme sin." |
| 5 | Clic en **"✏️ Guardar ajuste"** de Empanada, luego **"✅ Aceptar todas las sugerencias"** (arriba). La barra lateral pasa a **5 de 5** | "Pero la decisión es mía." |
| 6 | Mover el control **Lluvia** a **15**. Marraqueta muestra **263 · −10 por lluvia** (azul) y Hallulla **171 · −9** | "¿Y si llueve? Recalcula: menos pan… *(recortable:)* y más empanadas." |

**Pausar o cortar la grabación aquí.**

---

## Entre tomas (sin grabar): llenar el cierre
Ir a la pestaña **"🌙 Cierre del día"** y llenar la tabla así (columna **Vendido**; en Empanada marcar también **¿Se agotó?** y la hora):

| Producto | Producido (ya viene) | **Vendido** | **¿Se agotó?** | **¿A qué hora?** |
|---|---|---|---|---|
| Marraqueta | 273 | **270** | — | — |
| Hallulla | 180 | **168** | — | — |
| Pan de molde | 50 | **50** | — | — |
| Empanada | 250 | **250** | ✅ | **13:00 a 17:00** |
| Torta | 14 | **14** | — | — |

Debe aparecer: **Ventas del día $865.500 · Sobró 15 u ($1.740) · Productos agotados 1 · Pérdida estimada $16.140**, y en rojo: *"Empanada: se agotó (13:00 a 17:00)… Se dejaron de ganar unos $14.400 (estimado)."*
Clic en **"💾 Guardar cierre del día"**.

---

## TOMA 2 · 1:12 – 1:55

### 1:12 – 1:30 · Cierre del día
**Pantalla:** pestaña "Cierre del día" ya llena; señalar la línea roja de Empanada y la métrica "Pérdida estimada".
**Decir:**
> "En la noche anoto lo vendido. Las empanadas se acabaron en la tarde: la app calcula que dejé de ganar unos catorce mil pesos. Ese registro diario es el que va afinando el pronóstico."

*(Opcional si sobra tiempo: pestaña "Preguntar" → botón "¿Cuánto perdí hoy?" → muestra el resumen.)*

### 1:30 – 1:48 · Impacto y piloto
**Pantalla:** pestaña **"📈 Impacto"** (cuatro métricas).
**Decir:**
> "Probado en 95 días que el modelo no vio: la venta perdida baja de 9,2 a 7,3 por ciento, la merma de 5,4 a 4,4, y la utilidad sube 4,7 por ciento. Son datos simulados: el piloto real es de dos semanas en un local."

### 1:48 – 1:55 · Equipo y cierre
**Pantalla:** volver a "Hoy" (o la última lámina del pitch).
**Decir:**
> "Somos el equipo Yeraldis: Christhian Sanhueza y Bastian González. La IA sugiere, tú decides."

---

## Después de grabar
1. En Clipchamp: unir Toma 1 + Toma 2, cortar silencios del inicio y del final.
2. Verificar en el reproductor: **dura menos de 2:00**.
3. Exportar en **1080p** como `Yeraldis_D05_Demo.mp4`. **No va al repo**: va al Drive y al formulario.

## Checklist
- [ ] Menos de 2:00.
- [ ] Se escucha claro, sin ruido de fondo.
- [ ] Se dice "caso simulado / datos simulados" al menos una vez (0:25 y 1:48).
- [ ] No aparece la clave de Gemini, correos, ni otras pestañas o ventanas personales.
- [ ] Se lee bien la pantalla (zoom 110-125 %).
- [ ] Hacer 2 intentos y quedarse con el mejor.

## Si algo falla
- **No aparece la franja verde del clima** (sin internet): no decir "ya trae el pronóstico"; decir "le indico si se espera lluvia".
- **"¿Por qué?" muestra otro texto** (con clave de Gemini la redacción cambia): está bien, las cifras son las mismas.
- **La app tarda en cargar:** esperar; la segunda carga es de ~4 s.
- **Plan B:** grabar la voz sobre las capturas de `entrega/capturas/`.
