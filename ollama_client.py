"""Cliente de Ollama: habla con un modelo que se ejecuta en este ordenador."""

import json
import time
from urllib import error, request

from config import TEMPERATURE

URL = "http://localhost:11434/api/generate"
ESPERA_MAXIMA = 300  # segundos


def llamar_ollama(
    prompt: str, *, model: str, temperature: float = TEMPERATURE, json_mode: bool = False
) -> tuple[str, dict]:
    """Llama al modelo local y devuelve (texto, metricas), igual que llamar_llm."""
    datos = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperature, "num_ctx": 4096},
    }
    if json_mode:
        datos["format"] = "json"
    peticion = request.Request(
        URL, json.dumps(datos).encode(), {"Content-Type": "application/json"}
    )

    inicio = time.perf_counter()
    try:
        with request.urlopen(peticion, timeout=ESPERA_MAXIMA) as respuesta:
            resultado = json.load(respuesta)
    except error.HTTPError as fallo:
        raise RuntimeError(f"Ollama ha devuelto el error {fallo.code}.") from fallo
    except OSError as fallo:
        raise RuntimeError("Ollama no responde. Comprueba que está abierto.") from fallo
    elapsed_ms = round((time.perf_counter() - inicio) * 1000)

    entrada = resultado.get("prompt_eval_count", 0)
    salida = resultado.get("eval_count", 0)
    metricas = {
        "elapsed_ms": elapsed_ms,
        "prompt_tokens": entrada,
        "output_tokens": salida,
        "total_tokens": entrada + salida,
    }
    return resultado["response"], metricas
