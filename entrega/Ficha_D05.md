# Ficha del proyecto · D05 ¿Cuánto producir hoy?

**Equipo:** Yeraldis · **Desafío:** D05 Demanda y producción · **Primer Hackathon del Comercio 2026**

## 1. Problema y usuario
**Quién lo sufre:** panaderías, cocinerías y negocios de barrio de 1 a 5 personas que producen a diario y no pueden reponer durante el día (Santiago y regiones). El usuario es la persona encargada de decidir cada mañana cuánto hacer.

**El problema en una frase:** producen "a ojo", con un promedio mental y un colchón informal, y por eso se quedan sin producto cuando llegan más clientes (venta perdida) o les sobra cuando baja la venta (merma).

**Cómo se resuelve hoy y por qué no basta:** se estima por memoria de la semana anterior y se reserva más para el fin de semana. No considera feriados, lluvia ni eventos, no entrega un rango de confianza y no aprende de lo que sobró o faltó.

## 2. Evidencia y costo
Entrevistamos a 3 negocios (sin datos personales):
- **Empanadas:** calcula por semana "a ojo". Pierde 800-1.200 g de una posta de 8 kg, y ~2 de 150 bandejas (24 empanadas c/u).
- **Almuerzos de evento:** produce ~25 % más que los inscritos "porque siempre se compra más". Cuando falta, salen a comprar a toda prisa.
- **Pan de vecindario:** casi nunca se bota, pero "siempre vienen vecinos a comprar más y ya no queda".

**Hallazgo:** el dolor dominante es la **venta perdida por quiebre**, más que la merma. Con datos simulados por el equipo (estimación del equipo, no medición real), producir "a ojo" deja una merma de ~6 %, una venta perdida de 6 a 11 % y algún quiebre en ~50 % de los días.

## 3. Solución y dónde entra la IA
Asistente que cada mañana entrega, por producto, la **cantidad sugerida a producir**, con un rango (P10/P50/P90) y la razón en lenguaje simple.

**Entrada → IA → salida**
1. **Entrada:** ventas diarias por producto, calendario (día, feriados de Chile, quincena) y clima.
2. **Modelo de pronóstico (IA predictiva):** estima la demanda y su incertidumbre. La cantidad sugerida pondera el costo de quedarse sin producto contra el de que sobre, y por eso produce algo más que la mediana cuando agotarse sale más caro.
3. **Gemini (IA generativa):** redacta la explicación ("mañana es sábado con lluvia, producir 138 en vez de 150") usando **solo cifras que le entrega el modelo**. No inventa números. Si no hay conexión, usa plantillas.
4. **Salida:** tablero con la sugerencia del día; la persona **acepta o ajusta**, y registra lo producido y vendido para mejorar el día siguiente.

## 4. Datos y cuidado
- **Solo datos sintéticos** generados por el equipo (552 días, 5 productos) más feriados públicos de Chile. Sin RUT, nombres, teléfonos ni datos de clientes.
- La solución solo necesita **ventas agregadas por producto y día**, no datos personales (minimización).
- La IA no decide: la persona revisa y ajusta. La app avisa que es un asistente automático.
- Si el modelo se equivoca, el encargado corrige el valor y el cierre diario recalibra.

## 5. Indicador de éxito y piloto
- **Indicador principal:** reducir la **venta perdida** sin aumentar la merma. Backtest con datos sintéticos, en 95 días que el modelo no vio: venta perdida de **9,2 % a 7,3 %** y merma de **5,4 % a 4,4 %** frente a producir "a ojo". En otros dos cortes de fechas (142 y 187 días) la mejora se repite.
- **Indicador secundario:** utilidad del período **+4,7 %** y error de pronóstico (WAPE) de 14,3 % a 11,9 %.
- **Límite:** son resultados sobre datos simulados por el equipo, no una medición real. El rango P10-P90 cubre ~54 % de los días y no el 80 % ideal. Por eso la app lo presenta como "zona probable", y el piloto real servirá para validar y recalibrar.
- **Piloto propuesto:** 1 local, 2 semanas, 3 a 5 productos; medir quiebres y merma antes y después con una planilla simple. Costo para el negocio: bajo, sin instalación (planilla o app web).

## 6. Integrantes y roles
| Integrante | Rol |
|---|---|
| Christhian Sanhueza | [CONFIRMAR: datos y modelo / app y pitch] |
| Bastian González | [CONFIRMAR: datos y modelo / app y pitch] |

## 7. Uso de IA, herramientas y fuentes
Claude (Anthropic) como asistente de desarrollo; Gemini (Google AI Studio) para redactar explicaciones; Python con pandas, numpy, scikit-learn, statsmodels; `holidays` (MIT) para feriados; Streamlit (Apache 2.0). Declaración completa en `FUENTES.md`. Todos los resultados fueron verificados por el equipo.
