"""Carga la clave de Gemini desde el archivo .env."""

import os

from dotenv import load_dotenv

from config import BASE_DIR


def cargar_api_key() -> str:
    """Devuelve la clave de Gemini o avisa si falta."""
    # Leo la clave de .env, que no se sube a GitHub; nunca la escribo en el código
    load_dotenv(BASE_DIR / ".env")
    clave = os.getenv("GEMINI_API_KEY", "").strip()
    if not clave:
        raise RuntimeError(
            "Falta GEMINI_API_KEY. Copia .env.example como .env y escribe tu clave."
        )
    return clave
