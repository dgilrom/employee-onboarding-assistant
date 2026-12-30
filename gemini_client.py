"""Cliente de Gemini: el único archivo que habla con el proveedor."""

import time

import httpx2  # viene con google-genai: es la librería con la que se conecta
from google import genai
from google.genai import errors, types

from config import MODEL, MODO_SIMULADO, TEMPERATURE
from gemini_auth import cargar_api_key

AVISOS = {
    429: "Se ha agotado la cuota de Gemini. Inténtalo más tarde.",
    503: "Gemini está saturado. Inténtalo dentro de unos minutos.",
}


def _respuesta_simulada(prompt: str, model: str, json_mode: bool) -> tuple[str, dict]:
    """Respuesta fija, sin usar la red ni gastar cuota."""
    metricas = {
        "elapsed_ms": 0,
        "prompt_tokens": None,
        "output_tokens": None,
        "total_tokens": None,
    }
    if json_mode:
        return "{}", metricas
    return f"[simulado {model}] Prompt de {len(prompt)} caracteres.", metricas


def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
) -> tuple[str, dict]:
    """Llama al modelo y devuelve (texto, metricas)."""
    if MODO_SIMULADO:
        return _respuesta_simulada(prompt, model, json_mode)

    # Guardo el cliente en una variable: si no, Python lo cierra antes de hacer la llamada
    cliente = genai.Client(api_key=cargar_api_key())
    ajustes = types.GenerateContentConfig(
        temperature=temperature,
        response_mime_type="application/json" if json_mode else "text/plain",
    )

    inicio = time.perf_counter()
    try:
        respuesta = cliente.models.generate_content(
            model=model, contents=prompt, config=ajustes
        )
    # Cambio el error de Google por un aviso que se entienda. Con «from error» conservo
    # el original, por si necesito investigarlo
    except errors.APIError as error:
        aviso = AVISOS.get(error.code, f"Gemini ha devuelto el error {error.code}.")
        raise RuntimeError(aviso) from error
    # Sin internet no hay respuesta de Google, así que el error es de otro tipo
    except httpx2.TransportError as error:
        raise RuntimeError("No se puede conectar con Gemini. Comprueba tu conexión.") from error
    elapsed_ms = round((time.perf_counter() - inicio) * 1000)

    # El total de Gemini es mayor que entrada + salida, así que guardo el que da Google.
    # Supongo que la diferencia es su razonamiento interno, pero no lo he comprobado
    uso = respuesta.usage_metadata
    metricas = {
        "elapsed_ms": elapsed_ms,
        "prompt_tokens": uso.prompt_token_count,
        "output_tokens": uso.candidates_token_count,
        "total_tokens": uso.total_token_count,
    }
    return respuesta.text or "", metricas
