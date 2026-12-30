"""Estado de la conversación: empleado, día de onboarding e historial."""

from config import MAX_HISTORY


def inicializar_estado(empleado: dict, dia_onboarding: int = 1) -> dict:
    """Prepara una conversación nueva, con el historial vacío."""
    return {
        "empleado": empleado,
        "dia_onboarding": dia_onboarding,
        "messages": [],
    }


def guardar_turno(state: dict, pregunta: str, respuesta: str) -> None:
    """Añade un turno a la conversación y conserva solo los últimos."""
    state["messages"].append({"role": "user", "text": pregunta})
    state["messages"].append({"role": "assistant", "text": respuesta})
    # El signo menos cuenta desde el final: me quedo con los 8 últimos mensajes
    state["messages"] = state["messages"][-MAX_HISTORY:]
