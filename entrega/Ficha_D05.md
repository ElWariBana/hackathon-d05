# Ficha de problema y solución

**Equipo:** Yeraldis (Christhian Sanhueza, Bastian González) · **Primer Hackathon del Comercio 2026** · **Desafío elegido:** D05 · ¿Cuánto producir hoy? (Demanda y producción)

## 1. ¿Quién tiene el problema?
Panaderías, cocinerías y negocios de barrio de 1 a 5 personas en Santiago y regiones, que producen a diario y no pueden reponer durante el día. Usa la solución quien decide cada mañana cuánto hacer: el encargado o dueño del local.

## 2. El problema en una frase
Producen "a ojo" y por eso se quedan sin producto cuando llegan más clientes (venta perdida) o les sobra cuando baja la venta (merma). El dolor dominante es la venta perdida, más que la merma.

## 3. ¿Cómo se resuelve hoy y por qué no basta?
Estiman por memoria de la semana anterior, agregan un colchón informal (~25 % en eventos) y reservan más para el fin de semana. No consideran feriados, lluvia ni eventos puntuales, no entregan un rango de confianza y no aprenden de lo que sobró o faltó.

## 4. ¿Cuánto cuesta?
En un local simulado de 5 productos, producir "a ojo" cuesta **~$2,27 millones CLP al mes**: ~$1,62 M de margen perdido por quiebres y ~$0,65 M de merma. Con el modelo baja a ~$1,85 M (**~$0,42 M menos al mes**). *Fuente: estimación del equipo con datos sintéticos y precios y costos supuestos (docs/supuestos.md); no es una medición real. El productor "a ojo" simulado agrega un colchón de ~6 %, más cuidadoso que lo que contaron los entrevistados, por lo que la comparación es conservadora.*
Referencias reales de las entrevistas: 800-1.200 g de pérdida por posta de 8 kg; ~2 de 150 bandejas de empanadas; en eventos se produce ~25 % más que los inscritos.

## 5. Nuestra solución y dónde entra la IA
Un asistente que cada mañana entrega, por producto, la **cantidad sugerida a producir** con una zona probable de demanda y la razón en lenguaje simple.

- **Entrada:** ventas diarias por producto, si se agotó o no (cierre diario), calendario (día, feriados de Chile, quincena) y pronóstico del clima: la app lo consulta automáticamente (Open-Meteo, gratuito) y precarga la lluvia del día, que el encargado puede corregir. Sin conexión, la ingresa a mano.
- **IA predictiva:** modelo de pronóstico por cuantiles. La cantidad sugerida pondera el costo de quedarse sin producto contra el de que sobre, y por eso produce algo más que la mediana cuando agotarse sale más caro. Corrige el sesgo de los días en que se agotó el producto, donde la venta subestima la demanda.
- **IA generativa:** Gemini redacta la explicación ("sábado con 15 mm de lluvia: producir 264 marraquetas en vez de 274") usando **solo cifras que entrega el modelo**; si inventa un número, se descarta. Sin conexión, usa plantillas.
- **Salida:** tablero con la sugerencia del día. La persona acepta o ajusta, y la decisión queda registrada.

## 6. Datos que necesita y cómo los cuidamos
- **Solo datos sintéticos** generados por el equipo (552 días, 5 productos) y feriados públicos de Chile. Sin RUT, nombres, teléfonos ni datos de clientes.
- Minimización: solo necesita **ventas agregadas por producto y día**, no datos personales.
- Revisión humana: la IA sugiere, la persona decide. La app avisa que es un asistente automático. Si el modelo se equivoca, el encargado corrige el valor; el registro de lo vendido y de si se agotó permite reentrenar el modelo (en el piloto).
- Entrevistas anonimizadas, sin nombres.

## 7. Indicador de éxito
Reducir la **venta perdida** sin aumentar la merma. En un backtest de 95 días que el modelo no vio (datos sintéticos):

| | "A ojo" | Modelo |
|---|---|---|
| Venta perdida | 9,2 % | **7,3 %** |
| Merma | 5,4 % | **4,4 %** |
| Utilidad del período | — | **+4,7 %** |
| Error de pronóstico (WAPE) | 14,3 % | **11,9 %** |


La mejora se repite en otros dos cortes de fechas (utilidad +3,5 % y +4,0 %). Límite: la zona probable P10-P90 cubre ~54 % de los días, no el 80 % ideal. La medición real se hará en el piloto: venta perdida y merma antes y después, durante 2 semanas, en 1 local.

<div style="page-break-before:always"></div>

## 8. Evidencia
Entrevistamos a 3 negocios (sin datos personales):

- **Negocio de empanadas:** calcula por semana "a ojo" y reserva para el fin de semana. Pierde 800-1.200 g por posta de 8 kg y ~2 de 150 bandejas.
- **Venta de almuerzos de evento:** produce ~25 % más que los inscritos "porque siempre se compra más". Cuando falta, salen a comprar a toda prisa.
- **Negocio de vecindario (pan):** pide pan fijo por horario. "Casi nunca se bota, pero siempre vienen vecinos a comprar más y ya no queda."

**Aprendimos:** el dolor está en quedarse sin producto, y nadie tiene un método más allá de la intuición.

## Cómo se implementaría y qué costaría (plan del piloto)

*Estimaciones del equipo, aún no medidas en un local real.*

- **Costo para el negocio durante el piloto: $0 (objetivo).** El pronóstico corre en Python sin conexión; las explicaciones usan el plan gratuito de Gemini (estimamos ~18.000 tokens en 2 semanas) y la planilla de cierre sería Google Sheets. Si Gemini no responde, la app usa plantillas y funciona igual. Precio posterior: se define con el negocio tras medir resultados.
- **Trabajo diario del encargado (estimado):** al cierre anotar por producto lo producido, lo vendido y si se agotó; cada mañana revisar la sugerencia y aceptar o ajustar. La app ya tiene la pestaña "Cierre del día" donde se anota lo vendido, si se agotó y a qué hora, y muestra el riesgo de quedarse sin producto y la ganancia en juego de cada cantidad. Ese registro es el que se usaría para reentrenar el modelo en el piloto (aún no se reentrena solo).
- **Puesta en marcha (estimada):** unas horas el primer día para ordenar ventas anotadas, productos, costos y precios, y seguimiento semanal breve por parte del equipo. Un local sin historial necesitaría un período para afinar el modelo, que el piloto permitiría medir.
- **Si la IA se equivoca:** el modelo es una sugerencia, no una orden. El encargado puede cambiar cualquier cantidad (la app lo registra) y ajusta los eventos que el modelo no puede saber, como un encargo grande. No automatiza decisiones de dinero ni de precios.
- **Datos:** Gemini solo recibe cifras de ventas por producto y día para redactar la explicación. Ningún dato personal se envía.

---
**Integrantes y roles:** Christhian Sanhueza: datos, modelo de pronóstico, ficha y pitch. Bastian González: app, capa de IA generativa, demo y video.

**Herramientas de IA y fuentes:** Claude Code (Anthropic) como asistente de desarrollo; Gemini (Google AI Studio) para redactar explicaciones; Python con pandas, numpy, scikit-learn y scipy; `holidays` (MIT); Streamlit (Apache 2.0). Open-Meteo (CC BY 4.0) para el pronóstico del clima. Ventas y clima del historial 100 % simulados. Declaración completa en el documento de fuentes. El equipo verificó los resultados.
