"""Cliente de Cohere: solo se usa en la comparación de proveedores."""

import json
import os
import time
from urllib import error, request

from config import TEMPERATURE

URL = "https://api.cohere.com/v2/chat"
ESPERA_MAXIMA = 300  # segundos
AVISOS = {
    401: "Cohere no acepta la clave. Revisa COHERE_API_KEY en .env.",
    429: "Se ha alcanzado el límite de Cohere. Inténtalo más tarde.",
}


# Le doy la misma forma que a llamar_llm, para poder cambiar de modelo sin tocar el resto
def llamar_cohere(
    prompt: str, *, model: str, temperature: float = TEMPERATURE, json_mode: bool = False
) -> tuple[str, dict]:
    """Llama a un modelo de Cohere y devuelve (texto, metricas), igual que llamar_llm."""
    clave = os.getenv("COHERE_API_KEY", "").strip()
    if not clave:
        raise RuntimeError("Falta COHERE_API_KEY en .env.")

    datos = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
    }
    if json_mode:
        datos["response_format"] = {"type": "json_object"}
    cabeceras = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {clave}",
        "User-Agent": "onboarding-assistant",
    }
    peticion = request.Request(URL, json.dumps(datos).encode(), cabeceras)

    inicio = time.perf_counter()
    try:
        with request.urlopen(peticion, timeout=ESPERA_MAXIMA) as respuesta:
            resultado = json.load(respuesta)
    # Pongo HTTPError primero porque es un tipo de OSError: al revés, nunca llegaría aquí
    except error.HTTPError as fallo:
        aviso = AVISOS.get(fallo.code, f"Cohere ha devuelto el error {fallo.code}.")
        raise RuntimeError(aviso) from fallo
    except OSError as fallo:
        raise RuntimeError("No se puede conectar con Cohere.") from fallo
    elapsed_ms = round((time.perf_counter() - inicio) * 1000)

    # El modelo puede devolver también su razonamiento: me quedo solo con el texto final
    partes = [p["text"] for p in resultado["message"]["content"] if p["type"] == "text"]
    tokens = resultado["usage"]["tokens"]
    entrada, salida = int(tokens["input_tokens"]), int(tokens["output_tokens"])
    metricas = {
        "elapsed_ms": elapsed_ms,
        "prompt_tokens": entrada,
        "output_tokens": salida,
        "total_tokens": entrada + salida,
    }
    return "".join(partes), metricas
