"""Constantes del asistente (dueño: B). Los cambios se piden por PR a B."""

import os
from pathlib import Path

from dotenv import load_dotenv

MODEL = "gemini-3.6-flash"
MODELS = [
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
]

TEMPERATURE = 0.2
MAX_INPUT_CHARS = 2_000
DEPARTAMENTOS_COMUNES = {"people", "it"}  # sus documentos sirven a toda la plantilla
MAX_DOCS = 3
MAX_FAQ = 2
MAX_HISTORY = 8  # 4 turnos = 4 pares usuario/asistente = 8 mensajes

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

# Con MODO_SIMULADO=1 en .env no se llama a Gemini ni se gasta cuota
load_dotenv(BASE_DIR / ".env")
MODO_SIMULADO = os.getenv("MODO_SIMULADO", "0") == "1"
