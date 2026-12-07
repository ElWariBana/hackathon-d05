# Despliegue en Streamlit Community Cloud (con datos que no se pierden)

La app usa SQLite en local y **Postgres** en la nube. Se elige sola: si existe `DATABASE_URL`, usa Postgres.
Streamlit Cloud tiene disco efímero, por eso en la nube los datos van a una base externa gratuita.

## 1. Crear la base (Neon, gratis)
1. Entra a neon.tech, crea un proyecto y copia la *connection string* (empieza con `postgresql://` y termina con `?sslmode=require`).
2. No la pegues en el repo, en chats ni en commits: es una clave.

## 2. Subir el código
Lleva la rama a `develop`/`main` en GitHub (el repo puede ser público o privado).

## 3. Crear la app
1. share.streamlit.io → *Create app* → elige el repo, la rama y el archivo `app/main.py`.
2. *Advanced settings* → versión de Python 3.12.
3. *Secrets* (formato TOML):
```toml
DATABASE_URL = "postgresql://usuario:clave@host/neondb?sslmode=require"
GEMINI_API_KEY = "tu-clave"   # opcional: sin ella la app usa plantillas
```
4. *Deploy*. La primera vez tarda varios minutos: instala dependencias y entrena el modelo (~2-3 min).

## 4. Antes de mandar el link
- Ábrela tú una vez y entra con `demo` / `demo1234` (así el modelo ya está entrenado).
- Acepta una producción, cierra sesión y vuelve a entrar: debe seguir ahí. Reinicia la app desde el panel y repite: sigue ahí.
- Si no se visita por unos días, Streamlit la duerme; al abrirla se despierta (tarda). Ábrela un rato antes de una demo.

## Cuentas de prueba (sintéticas)
`demo` / `demo1234` · `jurado` / `jurado2026`. La URL es pública: no subir datos reales de personas.
