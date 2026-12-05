"""Prueba rápida: ¿funciona la clave de Gemini (Google AI Studio)?

Uso (desde la raíz del repo, con el venv activo):
    python app/probar_gemini.py

No imprime la clave. Si falla, muestra el motivo.
"""
import os
import sys

from dotenv import load_dotenv

load_dotenv()
clave = os.getenv("GEMINI_API_KEY", "").strip()
if not clave:
    sys.exit("FALTA: no hay GEMINI_API_KEY en .env")

from google import genai

modelo = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
try:
    cliente = genai.Client(api_key=clave)
    r = cliente.models.generate_content(
        model=modelo,
        contents="Responde solo con la palabra: OK",
    )
    print(f"CLAVE VALIDA. Modelo {modelo} respondio: {r.text.strip()[:50]}")
except Exception as e:
    print(f"ERROR con el modelo {modelo}: {type(e).__name__}: {str(e)[:300]}")
    try:
        nombres = [m.name for m in cliente.models.list()][:15]
        print("Modelos disponibles (pon uno en GEMINI_MODEL del .env):", nombres)
    except Exception:
        pass
    sys.exit(1)
