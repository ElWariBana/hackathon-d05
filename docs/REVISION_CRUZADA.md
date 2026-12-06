# Revisión cruzada final · Yeraldis · D05

Fecha: domingo 6-dic-2026. Revisión de los archivos finales (no de borradores) contra la pauta oficial de las Bases (punto 11) y el checklist del Playbook (sección 10).
**Autoevaluación en escala 1-5.** Es una opinión del equipo; un puntaje alto no equivale a certificación.

## 1. Checklist de entrega (Playbook §10)
| Ítem | Estado | Evidencia |
|---|---|---|
| Ficha de 1 a 2 páginas | ✅ | `Yeraldis_D05_Ficha.pdf`, 2 páginas, 8 apartados del playbook en orden |
| Pitch de hasta 5 diapositivas en PDF | ✅ | `Yeraldis_D05_Pitch.pdf`, 5 páginas |
| Video de hasta 2 min, se escucha claro | ❌ **FALTA** | Guion listo (`GUION_VIDEO.md`, ~1:50). Sin grabar |
| Nombres de archivo claros | ✅ | `Yeraldis_D05_*` |
| "D05" indicado en los tres materiales | ✅ | Ficha, pitch y fuentes lo contienen (video: pendiente) |
| Ningún dato personal real | ✅ | Revisado: sin RUT, correos, teléfonos ni claves en PDFs ni repo; `.env` ignorado |
| Todo el equipo revisó la entrega | ⏳ | Pendiente de Bastian |
| Entregar con tiempo (no a las 19:55) | ⏳ | Meta 17:00 |
| Declaración de fuentes y herramientas (Bases §9) | ✅ | `Yeraldis_D05_Fuentes.pdf`, solo lo realmente usado |

## 2. Coherencia entre documentos (verificada)
Las cifras 9,2 % → 7,3 % (venta perdida), 5,4 % → 4,4 % (merma) y +4,7 % (utilidad) coinciden en ficha, pitch, fuentes, guion y `modelo/backtest_resumen.json`. La app muestra las mismas. El guion promete 274 → 264 marraquetas con 15 mm de lluvia y rango 244-290: la app lo reproduce exactamente.

## 3. Pauta oficial
| Criterio (peso) | Nota | Por qué | Lo que más sube la nota |
|---|---|---|---|
| **Relevancia comercial (30 %)** | 4 | Problema confirmado en 3 entrevistas; dolor correcto (venta perdida); costo cuantificado y declarado como estimación | Una cifra real de un negocio entrevistado en vez de solo simulada |
| **Viabilidad técnica (25 %)** | 4 | Modelo propio con backtest sobre datos no vistos; la app funciona de punta a punta; trata la demanda censurada | Un enlace probable para el jurado (hoy se evalúa con el video) |
| **Adopción y piloto (20 %)** | 3 | Piloto definido y costo del piloto declarado; faltan datos reales de uso y el registro del cierre no está en la app | Probar con una persona real del rubro; pantalla de cierre diario |
| **Datos, seguridad y ética (15 %)** | 5 | Solo datos sintéticos, declarados; Gemini sin datos personales; revisión humana; filtro anti-cifras inventadas | — |
| **Demo y claridad (10 %)** | 3 → 4 | App clara y pitch ordenado; **depende de que el video exista y salga bien** | Grabar con calma, dos tomas |

**Puntaje estimado ponderado ≈ 3,7 / 5** (sin video, la demo no se puede evaluar).

## 4. Debilidades que el jurado puede encontrar (y cómo responder)
1. **"Los resultados son de datos que ustedes inventaron."** Es cierto y está dicho en ficha, pitch, app y guion. Respuesta: sirve para demostrar el método contra producir "a ojo"; el piloto de 2 semanas es lo que lo valida con datos reales.
2. **La mejora total es moderada (+4,7 % de utilidad).** Es honesto: el productor simulado ya es razonable. La mejora principal es menos venta perdida sin subir la merma.
3. **La torta explica buena parte de la mejora** (+11 % por sí sola; hallulla +1,8 %, marraqueta +3,2 %, empanada +3,6 %). Vende ~8 unidades/día y no representa a una panadería típica. Si preguntan, decirlo.
4. **El rango P10-P90 cubre ~54 %, no el 80 % ideal.** Declarado en la ficha. Se probó calibración conforme: solo funciona conociendo la demanda real, imposible en un local, así que se descartó.
5. **El clima no viene de un pronóstico real:** el encargado ingresa la lluvia a mano. Ya está dicho en la ficha.
6. **El colchón del productor "a ojo" simulado es ~6 %, no el ~25 % que contó un entrevistado.** Es más cuidadoso que la realidad, así que la comparación es conservadora. Aclarado en la ficha.
7. **El cierre diario aún no está en la app.** La ficha dice "se haría en la planilla durante el piloto" y no promete que el modelo se reentrene solo.
8. **Si el jurado intenta probar la app no podrá**: solo corre en un computador del equipo. Las bases aceptan evaluar con el video.
9. **Gemini en plan gratuito:** límites vigentes no verificados. Confirmarlo antes de afirmar "gratis" de viva voz.

## 5. Preguntas probables del jurado (preparar respuestas)
- ¿Por qué no usan ChatGPT directo? → El número lo calcula un modelo con backtest; el LLM solo explica y no puede inventar cifras (se descarta si añade un número).
- ¿Funciona con un local nuevo? → Necesitaría un período para afinar; el piloto lo mide. No lo hemos probado.
- ¿Y si llueve y el pronóstico falla? → El encargado ajusta; la app lo registra.
- ¿Cuánto cuesta? → Piloto gratuito; precio posterior a definir con el negocio.
- ¿Qué hacen con los datos? → Solo ventas por producto y día; nada personal.

## 6. Pendientes antes de subir (en orden)
1. **Grabar el video** (Bastian) y verificar: <2:00, audio claro, "datos simulados" dicho en voz alta, sin claves ni datos personales a la vista.
2. **Que Bastian lea la ficha, el pitch y las fuentes** (marcar "todo el equipo revisó").
3. **Confirmar el plan gratuito de Gemini** en aistudio.google.com.
4. **Subir los 4 archivos** por el formulario que llega por correo, antes de las 17:00. Verificar que abra sin pedir permisos.
5. Opcional: llamada de 10 min a un entrevistado para sumar evidencia de adopción.
