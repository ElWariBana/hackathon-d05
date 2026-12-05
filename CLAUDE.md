# Reglas para Claude (equipo D05)

Lee primero `PLAN_D05.md` (sección 0). Hackathon del Comercio 2026, desafío D05. **Entrega: domingo 6-dic-2026 20:00 (meta 17:00).**

## Reglas duras
- Solo datos **sintéticos** o públicos con licencia. Jamás RUT, nombres, teléfonos, correos ni datos reales de personas, en código, commits, capturas ni entrevistas.
- Nunca commitear claves (`.env` está ignorado). La capa LLM usa **Gemini (Google AI Studio, plan gratuito)** con `GEMINI_API_KEY`; debe tener respaldo con plantillas si no hay clave o falla.
- El LLM **no inventa cifras**: solo explica números que entrega el modelo.
- Todo lo que se use (IA, librerías, datos) se anota en `entrega/FUENTES.md` con licencia.
- La IA sugiere, la persona decide: la app siempre permite ajustar y avisa que es un asistente automático.

## Convenciones
- Dueños por carpeta (ver README). No editar la carpeta del otro sin avisar en la bitácora.
- Antes de trabajar: `git pull --rebase`. Al terminar una tarea: actualizar Tablero (sec. 9) y Bitácora (sec. 10) de `PLAN_D05.md`.
- Contrato `modelo/api.py` → `sugerir_produccion(fecha, producto)`. No cambiar la forma sin acordarlo.
- Python 3, código simple y comentado en español. Priorizar que funcione la demo por sobre la perfección.

## Pauta del jurado (1-5)
Relevancia comercial 30% · Viabilidad técnica 25% · Adopción/piloto 20% · Datos/ética 15% · Demo 10%.
