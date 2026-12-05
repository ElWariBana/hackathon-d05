# PLAN D05 Â· "Â¿CuÃ¡nto producir hoy?" Â· Hackathon del Comercio 2026

> **Archivo maestro del equipo.** Si eres el Claude de alguno de los integrantes: lee la secciÃ³n 0 completa antes de hacer nada, y actualiza la secciÃ³n 9 (Tablero) y 10 (BitÃ¡cora) cuando termines una tarea.

---

## 0. Contexto para Claude (leer primero)

- **Evento:** Primer Hackathon del Comercio 2026 (Bicom / El Hub del Comercio, apoyo AWS).
- **DesafÃ­o elegido:** **D05 Â· Demanda y producciÃ³n Â· "Â¿CuÃ¡nto producir hoy?"**
  Producir o pedir "a ojo" genera merma o venta perdida. Ideas oficiales: pronÃ³stico por dÃ­a, efecto de feriados y clima, sugerencia de producciÃ³n.
- **Equipo:** 2 personas (Persona A, Persona B). Cada uno con su Claude.
- **Hoy:** sÃ¡bado 5 dic 2026. **Entrega: domingo 6 dic 20:00 (Santiago)**. Sin prÃ³rroga. Meta interna: entregar a las 17:00.
- **Reglas duras (de las Bases):**
  - Solo datos **sintÃ©ticos**, pÃºblicos con licencia o autorizados. Nada de datos personales reales.
  - Declarar herramientas de IA, cÃ³digo y datos de terceros con sus licencias.
  - RevisiÃ³n humana en decisiones importantes. La IA sugiere, la persona decide.
  - Un archivo con datos personales reales = riesgo de descalificaciÃ³n.
- **Pauta de evaluaciÃ³n (escala 1-5):** Relevancia comercial 30% Â· Viabilidad tÃ©cnica 25% Â· AdopciÃ³n y piloto 20% Â· Datos, seguridad y Ã©tica 15% Â· Demo y claridad 10%.
  Desempate: relevancia comercial â†’ adopciÃ³n/piloto â†’ viabilidad tÃ©cnica.
- **Lo que NO da puntos:** "usar IA" por sÃ­ solo. Debe resolver una necesidad real y demostrable.
- **Fuentes originales:** `Bases Primer Hackathon del Comercio 2026.pdf` y `Playbook Hackathon del Comercio 2026.pdf` en esta misma carpeta. Ante cualquier duda, las bases mandan.

---

## 1. Entregables (los 4 obligatorios)

| # | Entregable | Formato | Estado |
|---|-----------|---------|--------|
| 1 | Ficha del proyecto: problema, usuario, desafÃ­o, soluciÃ³n, uso de IA, datos, integrantes y roles | PDF, **mÃ¡x. 2 pÃ¡ginas** | â˜ |
| 2 | Pitch | PDF, **mÃ¡x. 5 diapositivas** | â˜ |
| 3 | Video demo | **mÃ¡x. 2 min**, obligatorio (+ link al piloto con instrucciones en 3 pasos y acceso de prueba, si existe) | â˜ |
| 4 | DeclaraciÃ³n de fuentes y herramientas (IA, cÃ³digo, datos, licencias) | 1 pÃ¡gina / secciÃ³n en la ficha | â˜ |

Nombres de archivo: `NombreEquipo_D05_Ficha.pdf`, `NombreEquipo_D05_Pitch.pdf`, `NombreEquipo_D05_Demo.mp4`, `NombreEquipo_D05_Fuentes.pdf`. Indicar **D05** en los tres materiales.
El formulario de entrega llega **por correo** a los inscritos. Revisar el correo hoy.

---

## 2. Acciones urgentes HOY (antes de las 23:59)

- [ ] **InscripciÃ³n cerrada hoy 23:59.** Ambos se inscriben con sus propios datos, **mismo RUT de equipo** (el de una persona natural sirve), y eligen **D05**. Un equipo por RUT, 2 a 5 integrantes. Definir quiÃ©n es representante.
- [ ] Nombre del equipo (lo define quien se inscribe primero con ese RUT).
- [ ] Confirmar que llegÃ³ el ticket de confirmaciÃ³n por correo a ambos.
- [ ] Ver el Taller 2 grabado en YouTube @bicomerp (a 1.5x, mÃ­nimo una persona). Ya ocurriÃ³ el jueves 3.

---

## 3. La idea: quÃ© construimos

**Propuesta de valor (una frase):**
Un asistente que cada maÃ±ana le dice al encargado de una panaderÃ­a/pastelerÃ­a (o minimarket con productos de producciÃ³n diaria) **cuÃ¡ntas unidades de cada producto producir hoy**, explicando por quÃ©, para bajar la merma y no quedarse sin stock.

**Por quÃ© este enfoque gana:**
- Foco en **un cliente concreto** (panaderÃ­a de barrio / pastelerÃ­a / cocinerÃ­a de una pyme en Chile) â†’ fuerte en relevancia comercial (30%).
- **No es "ChatGPT pegado"**: modelo de pronÃ³stico real + IA que explica y conversa â†’ fuerte en viabilidad (25%).
- Entrada simple (planilla / formulario de cierre diario) â†’ fÃ¡cil adopciÃ³n, costo bajo, piloto de 2 semanas en 1 local (20%).
- RevisiÃ³n humana + datos sintÃ©ticos + transparencia â†’ 15% casi asegurado.
- Demo corta y visual â†’ 10%.

**Flujo (entrada â†’ IA â†’ salida):**

```
Ventas diarias por producto (CSV/planilla sintÃ©tica)
   + calendario (dÃ­a de semana, feriados Chile, fin de mes/quincena)
   + clima (pronÃ³stico, API pÃºblica Open-Meteo)
        â”‚
        â–¼
 [1] Modelo de pronÃ³stico (baseline estadÃ­stico + efecto feriado/clima)
        â”‚   â†’ demanda esperada + rango (P10 / P50 / P90)
        â–¼
 [2] OptimizaciÃ³n simple de producciÃ³n
        â”‚   â†’ cantidad sugerida segÃºn costo de merma vs. costo de venta perdida
        â–¼
 [3] LLM (Claude) explica en lenguaje simple + responde preguntas
        â”‚   "MaÃ±ana sÃ¡bado y feriado, lluvia: producir 120 marraquetas, no 150, porque..."
        â–¼
 Tablero para el encargado: sugerencia de hoy + botÃ³n "Aceptar / Ajustar"
 (el humano decide; se registra lo realmente producido y vendido â†’ mejora el siguiente dÃ­a)
```

**DÃ³nde entra la IA, honestamente:**
- *IA predictiva:* modelo de demanda (esto es lo que sostiene la nota tÃ©cnica).
- *IA generativa:* explicaciÃ³n en lenguaje natural, alertas, y respuestas tipo "Â¿quÃ© pasa si llueve?". El LLM **no inventa nÃºmeros**: recibe las cifras del modelo y solo las explica.

**Diferenciadores para destacar en el pitch:**
1. Sugiere cantidad con la lÃ³gica del **costo asimÃ©trico** (producto que se vence vs. venta perdida), no solo "el promedio".
2. Muestra **rango de confianza**, no un nÃºmero mÃ¡gico.
3. Aprende del **cierre diario** (lo que sobrÃ³/faltÃ³).
4. **LÃ­nea base medible:** merma actual vs. con el sistema, mostrado en un backtest con los datos sintÃ©ticos.

---

## 4. Stack propuesto (simple, gratis, que corra en un fin de semana)

| Capa | Herramienta | Nota |
|------|-------------|------|
| Datos | CSV sintÃ©ticos generados con script Python | Realistas: estacionalidad semanal, feriados, lluvia, casos raros |
| PronÃ³stico | Python + pandas + statsmodels / scikit-learn (o LightGBM) | Empezar con baseline por dÃ­a de semana; luego sumar feriado y clima |
| Calendario | librerÃ­a `holidays` (Chile) | Feriados oficiales |
| Clima | Open-Meteo (API pÃºblica, sin clave) o clima sintÃ©tico en backtest | Declarar en fuentes |
| IA generativa | Claude (API) o el asistente que tengan a mano | Solo explicaciÃ³n y Q&A; sin datos personales |
| Interfaz | **Streamlit** (rÃ¡pido, se despliega gratis en Streamlit Community Cloud) | Si el despliegue falla, el video es el respaldo |
| ColaboraciÃ³n | Ver secciÃ³n 6 | |

> Plan B si el tiempo aprieta: Google Sheets + Apps Script/Make con el prompt del playbook. Menos puntaje tÃ©cnico, pero funciona. Decidirlo a las **14:00 del sÃ¡bado** a mÃ¡s tardar.

---

## 5. Plan paso a paso (cronograma ajustado a las fechas reales)

Reparto sugerido: **A = Datos/Modelo (cerebro)** Â· **B = App/Demo/Pitch (cara)**. Se cruzan en revisiÃ³n.

### SÃ¡bado 5 dic (HOY)

| Hora aprox. | Tarea | Resp. |
|---|---|---|
| Ya | InscripciÃ³n de ambos con mismo RUT, desafÃ­o D05 | A+B |
| Ya | Crear carpeta compartida / repo (secciÃ³n 6), pegar este archivo | A |
| +30 min | **Ficha de problema** (plantilla playbook sec. 06): quiÃ©n, problema en una frase, costo, soluciÃ³n, datos, indicador, evidencia | A+B |
| +1 h | **Entrevistas (mÃ­nimo 3)**: 3 personas que produzcan a diario (panadero, pastelero, encargado de minimarket, cocinerÃ­a). WhatsApp o llamada de 10 min. Preguntar: Â¿cÃ³mo deciden cuÃ¡nto producir?, Â¿cuÃ¡nto botan?, Â¿cuÃ¡ndo se quedan sin nada? Anotar sin datos personales. | A+B |
| +1 h | Definir **supuestos de negocio**: productos (ej. 6-8), costo y precio unitario, % merma actual (de las entrevistas, o "estimaciÃ³n del equipo") | A+B |
| +2 h | **Generador de datos sintÃ©ticos** (â‰ˆ 12-18 meses diarios, 6-8 productos) con patrÃ³n semanal, feriados, lluvia, quincena, outliers | A |
| +2 h | Esqueleto de la app Streamlit (pantalla "Hoy" vacÃ­a con datos falsos) | B |
| +3 h | Modelo baseline + backtest (error MAPE/WAPE vs. "producir a ojo" = promedio simple) | A |
| Noche | **Punto de control 1:** Â¿hay un nÃºmero de pronÃ³stico por producto? Si no, activar plan B | A+B |

### Domingo 6 dic

| Hora | Tarea | Resp. |
|---|---|---|
| 08:00-11:00 | Sumar feriados + clima al modelo; cÃ¡lculo de cantidad sugerida con costo asimÃ©trico; mÃ©tricas de impacto (merma â†“, quiebres â†“) | A |
| 08:00-11:00 | App completa: sugerencia de hoy, rango, explicaciÃ³n del LLM, aceptar/ajustar, historial; mensaje "asistente automÃ¡tico, tÃº decides" | B |
| 11:00-12:00 | **Prueba con alguien externo** (idealmente uno de los entrevistados). Anotar dÃ³nde se confunde. | A+B |
| 12:00-13:00 | Correcciones + congelar el producto (no agregar nada mÃ¡s) | A+B |
| 13:00-14:30 | **Grabar video demo** (â‰¤ 2 min, guion en secciÃ³n 7). Mejor 2 tomas. | B (graba) A (revisa) |
| 13:00-15:00 | **Pitch 5 lÃ¡minas** (Canva/Slides â†’ exportar PDF) | B |
| 13:00-15:00 | **Ficha 2 pÃ¡ginas** + **declaraciÃ³n de fuentes** â†’ PDF | A |
| 15:00-16:00 | **RevisiÃ³n cruzada** con el checklist de la secciÃ³n 8. Pedirle a Claude que actÃºe como "jurado exigente" y critique la ficha y el pitch con la pauta oficial. | A+B |
| 16:00-17:00 | Exportar, nombrar archivos, **subir por el formulario** (llega por correo). Verificar que los links abren sin permiso. | A+B |
| **17:00** | **ENTREGADO.** ColchÃ³n de 3 h antes del cierre de las 20:00. | |

### Lunes 7 y miÃ©rcoles 9 (si hay finalistas)

- Lun 7, desde 18:00: correo de finalistas. **Confirmar asistencia presencial antes de las 23:00** (mÃ­n. 2 integrantes, o 1 si son 2 personas; datos para acceso a la sede).
- Preparar el pitch de **4 min + 2 min de preguntas del jurado**. Ensayar 3 veces. Preparar las 10 preguntas mÃ¡s probables (secciÃ³n 11).
- MiÃ© 9, 08:15-14:00, AWS piso 34, Gran Torre Costanera (Av. AndrÃ©s Bello 2457, Providencia). Pitch de finalistas 12:20-13:30.
- Llevar la demo **local y grabada** como respaldo si el internet falla.

---

## 6. CÃ³mo trabajar colaborativamente (opciones)

Ya comparten OneDrive/Drive, asÃ­ que hay cuatro caminos. ComparaciÃ³n:

| OpciÃ³n | Ideal para | Pros | Contras |
|---|---|---|---|
| **A. Git + GitHub (repo privado)** âœ… recomendado para cÃ³digo | CÃ³digo, datos sintÃ©ticos, app, este `.md` | Historial, ramas, cada Claude puede leer/commitear, sin pisarse | Requiere cuenta GitHub y disciplina de commits |
| **B. Carpeta compartida (OneDrive/Drive)** âœ… recomendado para documentos | Ficha, pitch, video, PDFs de entrega | Cero configuraciÃ³n, ya existe | Pisar archivos si editan a la vez; sincronizaciÃ³n con retrasos; mal para cÃ³digo |
| **C. Google Docs/Slides/Sheets** | Ficha y pitch en ediciÃ³n simultÃ¡nea | EdiciÃ³n en vivo, comentarios | Exportar a PDF al final |
| **D. Este `PLAN_D05.md` como fuente Ãºnica de verdad** | CoordinaciÃ³n y contexto para los dos Claude | Ambos Claude leen lo mismo | Hay que mantenerlo actualizado |

**Propuesta hÃ­brida (la mÃ¡s simple y robusta):**
1. **Repo GitHub privado** `hackathon-d05` para todo el cÃ³digo y datos sintÃ©ticos (A).
2. **Google Slides + Google Docs** para pitch y ficha, en una carpeta compartida (B+C), exportando a PDF al final.
3. **Este `PLAN_D05.md` dentro del repo** (D) como el cerebro compartido, con Tablero y BitÃ¡cora.

**Reglas para no pisarse:**
- DivisiÃ³n por carpetas: A toca `/datos` y `/modelo`; B toca `/app` y `/entrega`. Nadie edita lo del otro sin avisar.
- Commits chicos y frecuentes (cada 30-45 min), `git pull` antes de empezar a trabajar.
- Una rama por persona (`dev-a`, `dev-b`) y se unen a `main` en los puntos de control. Si no manejan ramas, trabajar en `main` pero con carpetas separadas.
- **Contrato entre las dos mitades** (acordarlo en la primera hora): el modelo expone una funciÃ³n
  `sugerir_produccion(fecha, producto) -> {demanda_p10, demanda_p50, demanda_p90, cantidad_sugerida, factores}`
  y la app solo consume eso. AsÃ­ B puede trabajar con datos falsos mientras A termina el modelo.
- Cada vez que un Claude termine algo: actualizar secciÃ³n 9 y 10 de este archivo.
- **Nunca** commitear claves de API. Usar `.env` y `.gitignore`.
- Nada de datos personales reales en el repo (tambiÃ©n va a ser revisado como "fuente").

**Mensaje para pegarle a tu compaÃ±ero (para su Claude):**
> "Lee `PLAN_D05.md` completo. Somos el equipo D05 del Hackathon del Comercio. Yo soy [Persona A/B]; tÃº tomas las tareas marcadas con tu rol en la secciÃ³n 9. Antes de editar, haz `git pull`. Al terminar una tarea, actualiza el Tablero y la BitÃ¡cora. Respeta las reglas de datos sintÃ©ticos de la secciÃ³n 0."

---

## 7. Guion del video (â‰¤ 2:00, ~260 palabras)

| Tiempo | Bloque | QuÃ© mostrar / decir |
|---|---|---|
| 0:00-0:15 | Gancho | "Cada noche, la panaderÃ­a de [barrio] bota pan. Y cada sÃ¡bado, se queda sin Ã©l a las 11 de la maÃ±ana. Produce a ojo." *(indicar "caso ilustrativo" si no es real)* |
| 0:15-0:35 | Problema y costo | A quiÃ©n le pasa, % de merma y venta perdida estimada, fuente (entrevistas / estimaciÃ³n del equipo) |
| 0:35-1:20 | SoluciÃ³n y demo | Pantalla real: sugerencia de hoy â†’ rango â†’ explicaciÃ³n de la IA â†’ "ajustar" â†’ Â¿quÃ© pasa si llueve? |
| 1:20-1:45 | Impacto y piloto | Backtest: merma âˆ’X %, quiebres âˆ’Y %. Piloto: 1 local, 2 semanas, medir merma y quiebres |
| 1:45-2:00 | Equipo y cierre | QuiÃ©nes somos, frase final, "la IA sugiere, tÃº decides" |

Grabar la pantalla, voz clara, sin acelerar. Si sobra tiempo, cortar texto.

---

## 8. Checklists antes de entregar

**Datos y privacidad (15%)**
- [ ] 100 % datos sintÃ©ticos/pÃºblicos, declarado en la ficha.
- [ ] Sin RUT, nombres, telÃ©fonos, correos ni capturas con datos reales (incluidas las entrevistas: solo "Entrevistado 1: panadero, MaipÃº").
- [ ] Aviso en la app: "asistente automÃ¡tico; decisiÃ³n final del encargado".
- [ ] Explicado: quÃ© pasa si la IA se equivoca y cÃ³mo se corrige (el humano ajusta, el cierre diario recalibra).
- [ ] Claves de API fuera del repo.

**Entrega**
- [ ] Ficha â‰¤ 2 pÃ¡ginas. Pitch â‰¤ 5 lÃ¡minas en PDF. Video â‰¤ 2:00 y se escucha bien.
- [ ] "D05" en los tres materiales. Nombres de archivo claros.
- [ ] DeclaraciÃ³n de fuentes con licencias (Claude/otras IA, `holidays`, Open-Meteo, Streamlit, etc.).
- [ ] Link al piloto (si existe) + 3 pasos de prueba + acceso de prueba.
- [ ] Ambos revisaron todo. **Subido antes de las 17:00.**

---

## 9. Tablero de tareas

Estados: â˜ pendiente Â· â— en curso Â· â˜‘ listo

| ID | Tarea | Resp. | Estado |
|----|-------|-------|--------|
| T0 | InscripciÃ³n de ambos, mismo RUT, D05 | A+B | â˜ |
| T1 | Repo/carpeta compartida + este archivo | A | â˜ |
| T2 | Ficha de problema (borrador) | A+B | â˜ |
| T3 | 3 entrevistas, notas anÃ³nimas | A+B | â˜ |
| T4 | Supuestos de negocio (productos, costos, merma) | A+B | â˜ |
| T5 | Generador de datos sintÃ©ticos | A | â˜ |
| T6 | Modelo baseline + backtest vs. "a ojo" | A | â˜ |
| T7 | + feriados y clima | A | â˜ |
| T8 | Cantidad sugerida con costo asimÃ©trico | A | â˜ |
| T9 | App Streamlit (pantalla Hoy) | B | â˜ |
| T10 | Capa LLM (explicaciÃ³n + Q&A, sin inventar nÃºmeros) | B | â˜ |
| T11 | Prueba con usuario externo | A+B | â˜ |
| T12 | Video demo | B | â˜ |
| T13 | Pitch 5 lÃ¡minas (PDF) | B | â˜ |
| T14 | Ficha final 2 pÃ¡ginas (PDF) | A | â˜ |
| T15 | DeclaraciÃ³n de fuentes | A | â˜ |
| T16 | RevisiÃ³n cruzada con "jurado exigente" | A+B | â˜ |
| T17 | **Subir entrega (meta 17:00 dom)** | A+B | â˜ |

---

## 10. BitÃ¡cora (agregar al final, mÃ¡s reciente abajo)

```
[fecha hora] [A/B] quÃ© se hizo Â· quÃ© falta Â· decisiones tomadas
```

- [2026-12-05] [A] Se revisaron bases y playbook, se armÃ³ este plan.

---

## 11. Preguntas probables del jurado (para el pitch de finalistas)

1. Â¿De dÃ³nde sacaron los datos? Â¿Funciona con datos reales de un comercio?
2. Â¿QuÃ© pasa con un local nuevo sin historial? *(respuesta: arranca con promedio por categorÃ­a y se afina en 2-3 semanas)*
3. Â¿QuÃ© pasa si el modelo se equivoca? *(rango + ajuste manual + recalibraciÃ³n con cierre diario)*
4. Â¿CuÃ¡nto cuesta para el comercio y cuÃ¡nto se demora en implementar?
5. Â¿QuÃ© mejora en nÃºmeros y cÃ³mo lo midieron? Â¿Contra quÃ© lÃ­nea base?
6. Â¿Por quÃ© usar IA y no una planilla con promedios? *(demostrar la mejora del backtest)*
7. Â¿CÃ³mo manejan datos personales? *(no se usan; solo ventas agregadas por producto)*
8. Â¿QuÃ© hace el LLM y quÃ© hace el modelo? Â¿Puede el LLM alucinar cifras? *(no: recibe cifras del modelo)*
9. Â¿CuÃ¡l serÃ­a el piloto? *(1 local, 2 semanas, medir merma y quiebres antes/despuÃ©s)*
10. Â¿CÃ³mo escalan a otros rubros? *(cocinerÃ­as, pastelerÃ­as, minimarkets con frescos, flores)*

---

## 12. Riesgos y mitigaciÃ³n

| Riesgo | MitigaciÃ³n |
|---|---|
| Se agota el tiempo | Punto de control sÃ¡bado noche y plan B (Sheets + prompt) decidido a las 14:00 |
| El despliegue de la app falla | Video grabado desde local; evaluaciÃ³n con video estÃ¡ permitida por las bases |
| "Es solo un ChatGPT" | Backtest real vs. "a ojo" + modelo de pronÃ³stico visible |
| Datos sintÃ©ticos "demasiado perfectos" | Incluir ruido, dÃ­as raros, un feriado inesperado y un dÃ­a de lluvia fuerte |
| Se pisan al editar | Carpetas por rol, `git pull` antes de trabajar, contrato de funciÃ³n |
| Entregar tarde | Meta 17:00; no se aceptan entregas fuera de plazo |
| Dato personal accidental | RevisiÃ³n cruzada final de todos los archivos |

