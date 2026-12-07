# PLAN D05 · "¿Cuánto producir hoy?" · Hackathon del Comercio 2026

> **Archivo maestro del equipo.** Si eres el Claude de alguno de los integrantes: lee la sección 0 completa antes de hacer nada, y actualiza la sección 9 (Tablero) y 10 (Bitácora) cuando termines una tarea.

---

## 0. Contexto para Claude (leer primero)

- **Evento:** Primer Hackathon del Comercio 2026 (Bicom / El Hub del Comercio, apoyo AWS).
- **Desafío elegido:** **D05 · Demanda y producción · "¿Cuánto producir hoy?"**
  Producir o pedir "a ojo" genera merma o venta perdida. Ideas oficiales: pronóstico por día, efecto de feriados y clima, sugerencia de producción.
- **Equipo:** 2 personas (Persona A, Persona B). Cada uno con su Claude.
- **Hoy:** sábado 5 dic 2026. **Entrega: domingo 6 dic 20:00 (Santiago)**. Sin prórroga. Meta interna: entregar a las 17:00.
- **Reglas duras (de las Bases):**
  - Solo datos **sintéticos**, públicos con licencia o autorizados. Nada de datos personales reales.
  - Declarar herramientas de IA, código y datos de terceros con sus licencias.
  - Revisión humana en decisiones importantes. La IA sugiere, la persona decide.
  - Un archivo con datos personales reales = riesgo de descalificación.
- **Pauta de evaluación (escala 1-5):** Relevancia comercial 30% · Viabilidad técnica 25% · Adopción y piloto 20% · Datos, seguridad y ética 15% · Demo y claridad 10%.
  Desempate: relevancia comercial → adopción/piloto → viabilidad técnica.
- **Lo que NO da puntos:** "usar IA" por sí solo. Debe resolver una necesidad real y demostrable.
- **Fuentes originales:** `Bases Primer Hackathon del Comercio 2026.pdf` y `Playbook Hackathon del Comercio 2026.pdf` en esta misma carpeta. Ante cualquier duda, las bases mandan.

---

## 1. Entregables (los 4 obligatorios)

| # | Entregable | Formato | Estado |
|---|-----------|---------|--------|
| 1 | Ficha del proyecto: problema, usuario, desafío, solución, uso de IA, datos, integrantes y roles | PDF, **máx. 2 páginas** | ☐ |
| 2 | Pitch | PDF, **máx. 5 diapositivas** | ☐ |
| 3 | Video demo | **máx. 2 min**, obligatorio (+ link al piloto con instrucciones en 3 pasos y acceso de prueba, si existe) | ☐ |
| 4 | Declaración de fuentes y herramientas (IA, código, datos, licencias) | 1 página / sección en la ficha | ☐ |

Nombres de archivo: `NombreEquipo_D05_Ficha.pdf`, `NombreEquipo_D05_Pitch.pdf`, `NombreEquipo_D05_Demo.mp4`, `NombreEquipo_D05_Fuentes.pdf`. Indicar **D05** en los tres materiales.
El formulario de entrega llega **por correo** a los inscritos. Revisar el correo hoy.

---

## 2. Acciones urgentes HOY (antes de las 23:59)

- [ ] **Inscripción cerrada hoy 23:59.** Ambos se inscriben con sus propios datos, **mismo RUT de equipo** (el de una persona natural sirve), y eligen **D05**. Un equipo por RUT, 2 a 5 integrantes. Definir quién es representante.
- [ ] Nombre del equipo (lo define quien se inscribe primero con ese RUT).
- [ ] Confirmar que llegó el ticket de confirmación por correo a ambos.
- [ ] Ver el Taller 2 grabado en YouTube @bicomerp (a 1.5x, mínimo una persona). Ya ocurrió el jueves 3.

---

## 3. La idea: qué construimos

**Propuesta de valor (una frase):**
Un asistente que cada mañana le dice al encargado de una panadería/pastelería (o minimarket con productos de producción diaria) **cuántas unidades de cada producto producir hoy**, explicando por qué, para bajar la merma y no quedarse sin stock.

**Por qué este enfoque gana:**
- Foco en **un cliente concreto** (panadería de barrio / pastelería / cocinería de una pyme en Chile) → fuerte en relevancia comercial (30%).
- **No es "ChatGPT pegado"**: modelo de pronóstico real + IA que explica y conversa → fuerte en viabilidad (25%).
- Entrada simple (planilla / formulario de cierre diario) → fácil adopción, costo bajo, piloto de 2 semanas en 1 local (20%).
- Revisión humana + datos sintéticos + transparencia → 15% casi asegurado.
- Demo corta y visual → 10%.

**Flujo (entrada → IA → salida):**

```
Ventas diarias por producto (CSV/planilla sintética)
   + calendario (día de semana, feriados Chile, fin de mes/quincena)
   + clima (pronóstico, API pública Open-Meteo)
        │
        ▼
 [1] Modelo de pronóstico (baseline estadístico + efecto feriado/clima)
        │   → demanda esperada + rango (P10 / P50 / P90)
        ▼
 [2] Optimización simple de producción
        │   → cantidad sugerida según costo de merma vs. costo de venta perdida
        ▼
 [3] LLM (Claude) explica en lenguaje simple + responde preguntas
        │   "Mañana sábado y feriado, lluvia: producir 120 marraquetas, no 150, porque..."
        ▼
 Tablero para el encargado: sugerencia de hoy + botón "Aceptar / Ajustar"
 (el humano decide; se registra lo realmente producido y vendido → mejora el siguiente día)
```

**Dónde entra la IA, honestamente:**
- *IA predictiva:* modelo de demanda (esto es lo que sostiene la nota técnica).
- *IA generativa:* explicación en lenguaje natural, alertas, y respuestas tipo "¿qué pasa si llueve?". El LLM **no inventa números**: recibe las cifras del modelo y solo las explica.

**Diferenciadores para destacar en el pitch:**
1. Sugiere cantidad con la lógica del **costo asimétrico** (producto que se vence vs. venta perdida), no solo "el promedio".
2. Muestra **rango de confianza**, no un número mágico.
3. Aprende del **cierre diario** (lo que sobró/faltó).
4. **Línea base medible:** merma actual vs. con el sistema, mostrado en un backtest con los datos sintéticos.

---

## 4. Stack propuesto (simple, gratis, que corra en un fin de semana)

| Capa | Herramienta | Nota |
|------|-------------|------|
| Datos | CSV sintéticos generados con script Python | Realistas: estacionalidad semanal, feriados, lluvia, casos raros |
| Pronóstico | Python + pandas + statsmodels / scikit-learn (o LightGBM) | Empezar con baseline por día de semana; luego sumar feriado y clima |
| Calendario | librería `holidays` (Chile) | Feriados oficiales |
| Clima | Open-Meteo (API pública, sin clave) o clima sintético en backtest | Declarar en fuentes |
| IA generativa | Claude (API) o el asistente que tengan a mano | Solo explicación y Q&A; sin datos personales |
| Interfaz | **Streamlit** (rápido, se despliega gratis en Streamlit Community Cloud) | Si el despliegue falla, el video es el respaldo |
| Colaboración | Ver sección 6 | |

> Plan B si el tiempo aprieta: Google Sheets + Apps Script/Make con el prompt del playbook. Menos puntaje técnico, pero funciona. Decidirlo a las **14:00 del sábado** a más tardar.

---

## 5. Plan paso a paso (cronograma ajustado a las fechas reales)

Reparto sugerido: **A = Datos/Modelo (cerebro)** · **B = App/Demo/Pitch (cara)**. Se cruzan en revisión.

### Sábado 5 dic (HOY)

| Hora aprox. | Tarea | Resp. |
|---|---|---|
| Ya | Inscripción de ambos con mismo RUT, desafío D05 | A+B |
| Ya | Crear carpeta compartida / repo (sección 6), pegar este archivo | A |
| +30 min | **Ficha de problema** (plantilla playbook sec. 06): quién, problema en una frase, costo, solución, datos, indicador, evidencia | A+B |
| +1 h | **Entrevistas (mínimo 3)**: 3 personas que produzcan a diario (panadero, pastelero, encargado de minimarket, cocinería). WhatsApp o llamada de 10 min. Preguntar: ¿cómo deciden cuánto producir?, ¿cuánto botan?, ¿cuándo se quedan sin nada? Anotar sin datos personales. | A+B |
| +1 h | Definir **supuestos de negocio**: productos (ej. 6-8), costo y precio unitario, % merma actual (de las entrevistas, o "estimación del equipo") | A+B |
| +2 h | **Generador de datos sintéticos** (≈ 12-18 meses diarios, 6-8 productos) con patrón semanal, feriados, lluvia, quincena, outliers | A |
| +2 h | Esqueleto de la app Streamlit (pantalla "Hoy" vacía con datos falsos) | B |
| +3 h | Modelo baseline + backtest (error MAPE/WAPE vs. "producir a ojo" = promedio simple) | A |
| Noche | **Punto de control 1:** ¿hay un número de pronóstico por producto? Si no, activar plan B | A+B |

### Domingo 6 dic

| Hora | Tarea | Resp. |
|---|---|---|
| 08:00-11:00 | Sumar feriados + clima al modelo; cálculo de cantidad sugerida con costo asimétrico; métricas de impacto (merma ↓, quiebres ↓) | A |
| 08:00-11:00 | App completa: sugerencia de hoy, rango, explicación del LLM, aceptar/ajustar, historial; mensaje "asistente automático, tú decides" | B |
| 11:00-12:00 | **Prueba con alguien externo** (idealmente uno de los entrevistados). Anotar dónde se confunde. | A+B |
| 12:00-13:00 | Correcciones + congelar el producto (no agregar nada más) | A+B |
| 13:00-14:30 | **Grabar video demo** (≤ 2 min, guion en sección 7). Mejor 2 tomas. | B (graba) A (revisa) |
| 13:00-15:00 | **Pitch 5 láminas** (Canva/Slides → exportar PDF) | B |
| 13:00-15:00 | **Ficha 2 páginas** + **declaración de fuentes** → PDF | A |
| 15:00-16:00 | **Revisión cruzada** con el checklist de la sección 8. Pedirle a Claude que actúe como "jurado exigente" y critique la ficha y el pitch con la pauta oficial. | A+B |
| 16:00-17:00 | Exportar, nombrar archivos, **subir por el formulario** (llega por correo). Verificar que los links abren sin permiso. | A+B |
| **17:00** | **ENTREGADO.** Colchón de 3 h antes del cierre de las 20:00. | |

### Lunes 7 y miércoles 9 (si hay finalistas)

- Lun 7, desde 18:00: correo de finalistas. **Confirmar asistencia presencial antes de las 23:00** (mín. 2 integrantes, o 1 si son 2 personas; datos para acceso a la sede).
- Preparar el pitch de **4 min + 2 min de preguntas del jurado**. Ensayar 3 veces. Preparar las 10 preguntas más probables (sección 11).
- Mié 9, 08:15-14:00, AWS piso 34, Gran Torre Costanera (Av. Andrés Bello 2457, Providencia). Pitch de finalistas 12:20-13:30.
- Llevar la demo **local y grabada** como respaldo si el internet falla.

---

## 6. Cómo trabajar colaborativamente (opciones)

Ya comparten OneDrive/Drive, así que hay cuatro caminos. Comparación:

| Opción | Ideal para | Pros | Contras |
|---|---|---|---|
| **A. Git + GitHub (repo privado)** ✅ recomendado para código | Código, datos sintéticos, app, este `.md` | Historial, ramas, cada Claude puede leer/commitear, sin pisarse | Requiere cuenta GitHub y disciplina de commits |
| **B. Carpeta compartida (OneDrive/Drive)** ✅ recomendado para documentos | Ficha, pitch, video, PDFs de entrega | Cero configuración, ya existe | Pisar archivos si editan a la vez; sincronización con retrasos; mal para código |
| **C. Google Docs/Slides/Sheets** | Ficha y pitch en edición simultánea | Edición en vivo, comentarios | Exportar a PDF al final |
| **D. Este `PLAN_D05.md` como fuente única de verdad** | Coordinación y contexto para los dos Claude | Ambos Claude leen lo mismo | Hay que mantenerlo actualizado |

**Propuesta híbrida (la más simple y robusta):**
1. **Repo GitHub privado** `hackathon-d05` para todo el código y datos sintéticos (A).
2. **Google Slides + Google Docs** para pitch y ficha, en una carpeta compartida (B+C), exportando a PDF al final.
3. **Este `PLAN_D05.md` dentro del repo** (D) como el cerebro compartido, con Tablero y Bitácora.

**Reglas para no pisarse:**
- División por carpetas: A toca `/datos` y `/modelo`; B toca `/app` y `/entrega`. Nadie edita lo del otro sin avisar.
- Commits chicos y frecuentes (cada 30-45 min), `git pull` antes de empezar a trabajar.
- Una rama por persona (`dev-a`, `dev-b`) y se unen a `main` en los puntos de control. Si no manejan ramas, trabajar en `main` pero con carpetas separadas.
- **Contrato entre las dos mitades** (acordarlo en la primera hora): el modelo expone una función
  `sugerir_produccion(fecha, producto) -> {demanda_p10, demanda_p50, demanda_p90, cantidad_sugerida, factores}`
  y la app solo consume eso. Así B puede trabajar con datos falsos mientras A termina el modelo.
- Cada vez que un Claude termine algo: actualizar sección 9 y 10 de este archivo.
- **Nunca** commitear claves de API. Usar `.env` y `.gitignore`.
- Nada de datos personales reales en el repo (también va a ser revisado como "fuente").

**Mensaje para pegarle a tu compañero (para su Claude):**
> "Lee `PLAN_D05.md` completo. Somos el equipo D05 del Hackathon del Comercio. Yo soy [Persona A/B]; tú tomas las tareas marcadas con tu rol en la sección 9. Antes de editar, haz `git pull`. Al terminar una tarea, actualiza el Tablero y la Bitácora. Respeta las reglas de datos sintéticos de la sección 0."

---

## 7. Guion del video (≤ 2:00, ~260 palabras)

| Tiempo | Bloque | Qué mostrar / decir |
|---|---|---|
| 0:00-0:15 | Gancho | "Cada noche, la panadería de [barrio] bota pan. Y cada sábado, se queda sin él a las 11 de la mañana. Produce a ojo." *(indicar "caso ilustrativo" si no es real)* |
| 0:15-0:35 | Problema y costo | A quién le pasa, % de merma y venta perdida estimada, fuente (entrevistas / estimación del equipo) |
| 0:35-1:20 | Solución y demo | Pantalla real: sugerencia de hoy → rango → explicación de la IA → "ajustar" → ¿qué pasa si llueve? |
| 1:20-1:45 | Impacto y piloto | Backtest: merma −X %, quiebres −Y %. Piloto: 1 local, 2 semanas, medir merma y quiebres |
| 1:45-2:00 | Equipo y cierre | Quiénes somos, frase final, "la IA sugiere, tú decides" |

Grabar la pantalla, voz clara, sin acelerar. Si sobra tiempo, cortar texto.

---

## 8. Checklists antes de entregar

**Datos y privacidad (15%)**
- [ ] 100 % datos sintéticos/públicos, declarado en la ficha.
- [ ] Sin RUT, nombres, teléfonos, correos ni capturas con datos reales (incluidas las entrevistas: solo "Entrevistado 1: panadero, Maipú").
- [ ] Aviso en la app: "asistente automático; decisión final del encargado".
- [ ] Explicado: qué pasa si la IA se equivoca y cómo se corrige (el humano ajusta, el cierre diario recalibra).
- [ ] Claves de API fuera del repo.

**Entrega**
- [ ] Ficha ≤ 2 páginas. Pitch ≤ 5 láminas en PDF. Video ≤ 2:00 y se escucha bien.
- [ ] "D05" en los tres materiales. Nombres de archivo claros.
- [ ] Declaración de fuentes con licencias (Claude/otras IA, `holidays`, Open-Meteo, Streamlit, etc.).
- [ ] Link al piloto (si existe) + 3 pasos de prueba + acceso de prueba.
- [ ] Ambos revisaron todo. **Subido antes de las 17:00.**

---

## 9. Tablero de tareas

Estados: ☐ pendiente · ◐ en curso · ☑ listo

| ID | Tarea | Resp. | Estado |
|----|-------|-------|--------|
| T0 | Inscripción de ambos, mismo RUT, D05 | A+B | ☑ |
| T1 | Repo/carpeta compartida + este archivo | A | ☑ |
| T2 | Ficha de problema (borrador) | A+B | ☑ |
| T3 | 3 entrevistas, notas anónimas (ver docs/entrevistas.md) | A+B | ☑ |
| T4 | Supuestos de negocio (ver docs/supuestos.md) | A+B | ☑ |
| T5 | Generador de datos sintéticos (datos/generar_datos.py → ventas_sinteticas.csv) | A | ☑ |
| T6 | Modelo baseline + backtest vs. "a ojo" (modelo/pronostico.py, modelo/backtest.py) | A | ☑ |
| T7 | + feriados y clima | A | ☑ |
| T8 | Cantidad sugerida con costo asimétrico | A | ☑ |
| T8b | `modelo/api.py` conectado al modelo real (pronostica hasta 7 días adelante) | A | ☑ |
| T9 | App Streamlit (pantalla Hoy) (app/main.py) | B | ☑ |
| T10 | Capa LLM (explicación + Q&A, sin inventar números) (app/llm.py) | B | ☑ |
| T11 | Prueba con usuario externo | A+B | ☐ |
| T12 | Video demo (guion listo en entrega/GUION_VIDEO.md; falta grabar) | B | ◐ |
| T13 | Pitch 5 láminas (PDF) (entrega/pitch/Yeraldis_D05_Pitch.pdf; falta revisión conjunta) | A | ☑ |
| T14 | Ficha final 2 páginas (PDF) (entrega/Yeraldis_D05_Ficha.pdf) | A | ☑ |
| T15 | Declaración de fuentes (entrega/Yeraldis_D05_Fuentes.pdf) | A | ☑ |
| T16 | Revisión cruzada con "jurado exigente" | A+B | ☐ |
| T18 | Login con cuentas de prueba + datos guardados por usuario (app/db.py, SQLite) | B | ☑ |
| T17 | **Subir entrega (meta 17:00 dom)** | A+B | ☐ |

---

## 10. Bitácora (agregar al final, más reciente abajo)

```
[fecha hora] [A/B] qué se hizo · qué falta · decisiones tomadas
```

- [2026-12-05] [A] Se revisaron bases y playbook, se armó este plan.
- [2026-12-05] [A] Repo y Drive creados, estructura y contrato en modelo/api.py. Inscripción lista. Rubro: panadería/empanadas. 3 entrevistas en docs/entrevistas.md. Hallazgo: el dolor principal es la venta perdida (quiebre), más que la merma. Decisión: la capa LLM será opcional, con respaldo sin API.
- [2026-12-05] [A] LLM = Gemini (modelo gemini-3.5-flash-lite), clave probada OK. Datos sintéticos listos: 5 productos, 552 días. Línea base "a ojo": merma ~6 %, venta perdida 6-11 %, quiebre ~50 % de los días. Siguiente: T6 modelo y backtest.
- [2026-12-05] [A] Modelo listo. Backtest 95 días: venta perdida 9,2→7,3 %, merma 5,4→4,4 %, utilidad +4,7 %. Rango P10-P90 cubre ~54 % (no 80 %): se declara. `modelo/api.py` ya usa el modelo real: `sugerir_produccion(fecha, producto, lluvia_mm=None, temp_c=None)`, `sugerir_dia(fecha)`, `historial(producto, dias)`. Primera llamada tarda ~40 s (entrena y guarda modelo/modelos.pkl); después ~2 s. **B: ya puedes conectar la app a esto.** (B ya lo hizo, ver abajo.)
- [2026-12-06] [A] Investigación de mejoras del modelo (sin acceso a la web en la sesión). Probé calibración conforme: sube la cobertura del rango a 75 % solo si se conoce la demanda real, imposible en un local; con demanda estimada llega a ~55 %. Calibrar la cantidad sugerida empeora la utilidad (+3,6 % vs +4,7 %). Reentrenar cada 2 semanas no aporta. **Se descartó todo: el modelo queda igual y las cifras publicadas (7,3 % / 4,4 % / +4,7 %) siguen vigentes.** Guion del video en entrega/GUION_VIDEO.md (~1:50).
- [2026-12-05] [A] Revisé la app de B: funciona de punta a punta (probada con AppTest y navegador). Cambios míos en `app/` (avisar a B): (1) `app/llm.py`: prompt de Gemini sin saludos ni "jefe", trato de tú; (2) `app/main.py`: delta por lluvia en azul (en rojo parecía error), pestaña Impacto sin espera, nota "📌 Ese día se pidió N" en días pasados; (3) `modelo/api.py`: `resultados_backtest()` lee `modelo/backtest_resumen.json` (instantáneo) y `demanda_real()`. Capturas en `entrega/capturas/` y lámina 3 del pitch con capturas reales. Ficha reescrita con los 8 apartados del playbook.
- [2026-12-05] [B] App lista (`streamlit run app/main.py`): pestañas Hoy (sugerir_dia del 5-dic, control de lluvia en mm que recalcula con sugerir_produccion, Aceptar/Ajustar por producto y "Aceptar todas"), Preguntar (Q&A con escenario de lluvia calculado por el modelo), Registro (CSV de decisiones) e Impacto (resultados_backtest, botón ~1 min). Gemini solo redacta; si su respuesta trae un número que no venía del modelo se descarta y se usa plantilla (también sin clave). Ojo A: el primer entrenamiento tardó ~150 s en el PC de B, no 40 s: abrir la app una vez antes de grabar la demo. Siguiente: capturas para el pitch y video (T12).
- [2026-12-06] [B] App: nueva pestaña **Cierre del día** (por producto: producido, vendido, ¿se agotó?, hora; muestra ventas, merma en $ y productos agotados; se guarda en Registro y se descarga en CSV con el formato de los datos) y en **Hoy** cada tarjeta muestra el riesgo de quedarse sin producto (compara la cantidad con P50/P90 del modelo) y la plata en juego (precio/costo de los supuestos). **Para A:** (1) la ficha dice que el cierre "se haría en la planilla": ahora está en la app; (2) el backtest muestra que el modelo NO anticipa Fiestas Patrias (empanadas 17-19 sep 2026: pedidas 433/487/718, sugeridas 184/197/277) porque trata todos los feriados igual y vio solo una; propuesta: calendario de fechas especiales chilenas (paso siguiente, no hoy) y decirlo en el pitch; (3) idea para el pitch: sopaipillas en días de lluvia como siguiente producto del piloto.
- [2026-12-06] [B] Cifras de la demo alineadas con la app actual (clima real de Open-Meteo: día seco, 20 °C): marraqueta **273 → 263** con 15 mm (antes 274 → 264). **Avisado a A, toqué sus archivos:** lámina 3 del pitch (texto + capturas nuevas de 2 tarjetas; pie "explicado con las cifras del modelo", porque sin clave de Gemini sale la plantilla) y la frase de la ficha (md y PDF: solo se cambiaron esos dos números, el resto del PDF queda igual). Guion del video reescrito en entrega/GUION_VIDEO.md (2 tomas, cifras verificadas) y fix "vs. a ojo" en Impacto.

---

## 11. Preguntas probables del jurado (para el pitch de finalistas)

1. ¿De dónde sacaron los datos? ¿Funciona con datos reales de un comercio?
2. ¿Qué pasa con un local nuevo sin historial? *(respuesta: arranca con promedio por categoría y se afina en 2-3 semanas)*
3. ¿Qué pasa si el modelo se equivoca? *(rango + ajuste manual + recalibración con cierre diario)*
4. ¿Cuánto cuesta para el comercio y cuánto se demora en implementar?
5. ¿Qué mejora en números y cómo lo midieron? ¿Contra qué línea base?
6. ¿Por qué usar IA y no una planilla con promedios? *(demostrar la mejora del backtest)*
7. ¿Cómo manejan datos personales? *(no se usan; solo ventas agregadas por producto)*
8. ¿Qué hace el LLM y qué hace el modelo? ¿Puede el LLM alucinar cifras? *(no: recibe cifras del modelo)*
9. ¿Cuál sería el piloto? *(1 local, 2 semanas, medir merma y quiebres antes/después)*
10. ¿Cómo escalan a otros rubros? *(cocinerías, pastelerías, minimarkets con frescos, flores)*

---

## 12. Riesgos y mitigación

| Riesgo | Mitigación |
|---|---|
| Se agota el tiempo | Punto de control sábado noche y plan B (Sheets + prompt) decidido a las 14:00 |
| El despliegue de la app falla | Video grabado desde local; evaluación con video está permitida por las bases |
| "Es solo un ChatGPT" | Backtest real vs. "a ojo" + modelo de pronóstico visible |
| Datos sintéticos "demasiado perfectos" | Incluir ruido, días raros, un feriado inesperado y un día de lluvia fuerte |
| Se pisan al editar | Carpetas por rol, `git pull` antes de trabajar, contrato de función |
| Entregar tarde | Meta 17:00; no se aceptan entregas fuera de plazo |
| Dato personal accidental | Revisión cruzada final de todos los archivos |
- [2026-12-07] [B] **Login y persistencia.** Archivos: `app/db.py` (nuevo: SQLite con usuarios, decisiones, cierres y chat; contraseñas con PBKDF2+sal), `app/main.py` (pantalla de login, «Cerrar sesión», guarda al aceptar/ajustar/cambiar, al guardar el cierre y en cada mensaje del chat; al entrar recarga lo del usuario y el cierre guardado reaparece al abrir ese día), `.gitignore` (`datos/app.db`). Cuentas de prueba sintéticas: `demo`/`demo1234` y `jurado`/`jurado2026` (se muestran en la pantalla de login). La base queda en `datos/app.db` (o la ruta de `D05_DB`) y no se sube al repo. No se tocó `modelo/` ni el contrato. Validación: prueba con `AppTest` (clave mala rechazada, clave buena entra, sin excepciones), decisiones persisten en una sesión nueva y el otro usuario no las ve; la app levantó con `streamlit run` (HTTP 200, health ok). **Límite:** es un login de demo, sin registro de usuarios ni recuperación de clave; en Streamlit Cloud el disco es efímero, la base se pierde al reiniciar el servicio.
- [2026-12-07] [B] **Preparado para la nube.** `app/db.py` usa Postgres si existe `DATABASE_URL` (si no, SQLite como antes); `app/main.py` crea las tablas una sola vez por servidor (`cache_resource`); `requirements.txt` suma `psycopg2-binary`; guía en `docs/DESPLIEGUE.md` (Neon + Streamlit Cloud + Secrets). Validación: la prueba de persistencia con SQLite sigue pasando tras el cambio. **Sin validar:** el camino Postgres no se ejecutó contra un servidor real (no hubo Postgres disponible en el equipo); la primera vez en la nube hay que revisarlo.
- [2026-12-07] [B] **Postgres validado.** Se probó contra Supabase (Session pooler): crear tablas dos veces sin error, login, guardar/actualizar decisiones, cierres y chat, y la app completa con sesión nueva (los datos persisten y cada usuario ve solo lo suyo). `app/db.py` ahora lee `.env`. Falta solo el despliegue en Streamlit Cloud (docs/DESPLIEGUE.md; con Supabase usar el Session pooler y poner `DATABASE_URL` en Secrets).
