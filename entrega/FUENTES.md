# Declaración de fuentes y herramientas

**Equipo:** Yeraldis · **Desafío:** D05 ¿Cuánto producir hoy? · Primer Hackathon del Comercio 2026

## 1. Herramientas de IA
| Herramienta | Para qué se usó | Cómo se verificó |
|---|---|---|
| **Claude Code** (Anthropic) | Asistente de desarrollo: escritura del código del modelo, de la app y de los documentos de entrega | El equipo revisó el código, ejecutó las pruebas y midió los resultados |
| **Gemini** `gemini-3.5-flash-lite` (Google AI Studio, plan gratuito) | Dentro de la app: redacta en lenguaje simple la explicación de cada sugerencia y responde preguntas del encargado | Solo recibe cifras ya calculadas por el modelo. Si su respuesta contiene un número que no estaba en esos datos, se descarta y se usa una plantilla. Sin clave o sin conexión, la app funciona con plantillas |

## 2. Datos
| Dato | Origen | Condición |
|---|---|---|
| Ventas, producción, quiebres y mermas | **100 % sintéticos**, generados por el equipo con `datos/generar_datos.py` (552 días, 5 productos) | Propios del equipo. No hay datos reales de ningún comercio |
| Clima del historial (lluvia y temperatura) | **Simulado** por el equipo con estacionalidad típica de Santiago | El modelo se entrenó con este clima simulado |
| Pronóstico del clima de días futuros | **Open-Meteo** (open-meteo.com), consulta por coordenadas de Santiago; no se envía ningún dato del negocio ni de personas | CC BY 4.0. Solo alimenta la lluvia y temperatura del día a planificar; el encargado puede corregirla |
| Precios, costos y demandas base | **Estimación del equipo** (ver `docs/supuestos.md`) | No son cifras de un comercio real |
| Feriados de Chile | Librería `holidays` | MIT |
| Entrevistas (3 negocios) | Notas del equipo, **anonimizadas** (`docs/entrevistas.md`) | Sin nombres ni datos personales |

No se usaron datos personales de clientes, ni de terceros, ni información confidencial.

## 3. Código y bibliotecas de terceros
| Biblioteca | Versión | Uso | Licencia |
|---|---|---|---|
| pandas | 3.1 | Manejo de datos | BSD-3 |
| numpy | 2.5 | Cálculo | BSD-3 |
| scikit-learn | 1.9 | Modelos de pronóstico por cuantiles | BSD-3 |
| scipy | 1.18 | Distribución normal para estimar la demanda no observada | BSD-3 |
| holidays | 0.110 | Feriados de Chile | MIT |
| Streamlit | 1.68 | Interfaz web de la app | Apache 2.0 |
| google-genai | 3.7 | Conexión con Gemini | Apache 2.0 |
| python-dotenv | 1.2 | Lectura de la clave desde `.env` | BSD-3 |
| sqlite3 / hashlib (biblioteca estándar de Python) | — | Login con cuentas de prueba y guardado de decisiones y cierres (contraseñas con hash PBKDF2) | PSF |
| psycopg2-binary | — | Conexión a la base Postgres cuando la app corre en la nube | LGPL-3.0 con excepción |
| requests | — | Consulta del pronóstico del clima | Apache 2.0 |
| Playwright / Pillow | — | Solo para tomar y recortar las capturas del pitch | Apache 2.0 / HPND |

## 4. Código y materiales propios
Todo el código del repositorio (`datos/`, `modelo/`, `app/`) y los documentos de `entrega/` fueron creados por el equipo durante el hackatón, con ayuda de Claude Code. No se reutilizó trabajo previo.

## 5. Límites declarados
- Los resultados del backtest (venta perdida 9,2 % → 7,3 %, merma 5,4 % → 4,4 %, utilidad +4,7 %) provienen de **datos simulados** y sirven para demostrar el método, no como medición real.
- La zona probable del pronóstico (P10-P90) cubre ~54 % de los días, no el 80 % ideal.
- Una persona revisa y decide cada sugerencia; la app indica que es un asistente automático.
