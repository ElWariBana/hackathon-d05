# hackathon-d05 · ¿Cuánto producir hoy?

Primer Hackathon del Comercio 2026 · Desafío **D05 Demanda y producción**.
Asistente que sugiere cuánto producir de cada producto cada día, con pronóstico (día de semana, feriados, clima), rango de confianza y explicación en lenguaje simple. La IA sugiere, la persona decide.

**Plan maestro:** [PLAN_D05.md](PLAN_D05.md) · **Reglas para Claude:** [CLAUDE.md](CLAUDE.md)

## Estructura
| Carpeta | Dueño | Contenido |
|---|---|---|
| `datos/` | A | Generador de datos sintéticos y CSV |
| `modelo/` | A | Pronóstico + cantidad sugerida (`api.py` = contrato) |
| `app/` | B | App Streamlit y capa LLM |
| `entrega/` | B | Ficha, pitch, fuentes (PDF). El video va al Drive |
| `docs/` | ambos | Notas de entrevistas (anónimas), supuestos |

## Arranque rápido
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env   # y poner GEMINI_API_KEY (gratis en aistudio.google.com; nunca se sube)
streamlit run app/main.py
```

## Flujo de ramas
`develop` es la rama de trabajo común. Cada uno trabaja en su carpeta, hace `git pull --rebase` antes de empezar y commits chicos cada 30-45 min. `main` solo recibe lo que está probado.
